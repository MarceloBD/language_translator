"""
OCR Image Processing Use Case

This use case orchestrates the OCR and translation pipeline using LangGraph.
It follows Clean Architecture by depending on abstractions (LLM gateway interface)
rather than concrete implementations.

Pipeline flow:
1. OCR (Tesseract) -> quality check
2. Fallback OCR (LLM Vision if needed)
3. Clean OCR text
4. Detect language
5. Extract layout blocks
6. Translate blocks
7. Create word mappings
8. Evaluate translation
9. Retry if needed
10. Render HTML
"""

from typing import TypedDict, List, Optional
import base64
import re
import json

from langgraph.graph import StateGraph, END

from ...config import get_settings
from ...models import LayoutBlock, WordMapping
from ...utils import (
    tesseract_ocr,
    estimate_ocr_quality,
    extract_layout_blocks,
    render_html,
    get_language_name,
)
from ...infrastructure.interfaces.llm_gateway import (
    LLMGatewayInterface,
    LLMVisionMessage,
)


# ======================================================
# STATE DEFINITION
# ======================================================

class DocumentState(TypedDict):
    """State object passed through the LangGraph pipeline."""
    image_path: str
    target_language: str
    
    raw_text: str
    cleaned_text: str
    source_lang: str
    
    layout_blocks: List[dict]
    translated_blocks: List[dict]
    word_mappings: List[dict]
    
    ocr_quality: float
    confidence: float
    attempts: int
    
    html_output: str
    error: Optional[str]


# ======================================================
# GRAPH NODES (using dependency injection)
# ======================================================

def create_ocr_pipeline(llm_gateway: LLMGatewayInterface) -> StateGraph:
    """
    Create the OCR processing pipeline with injected dependencies.
    
    Args:
        llm_gateway: LLM gateway for AI operations
        
    Returns:
        Compiled StateGraph pipeline
    """
    
    def ocr_node(state: DocumentState) -> DocumentState:
        """Extract text from image using Tesseract OCR."""
        try:
            text = tesseract_ocr(state["image_path"])
            quality = estimate_ocr_quality(text)
            
            return {
                **state,
                "raw_text": text.strip(),
                "ocr_quality": quality,
                "attempts": state.get("attempts", 0),
                "error": None
            }
        except Exception as exception:
            return {
                **state,
                "raw_text": "",
                "ocr_quality": 0.0,
                "attempts": state.get("attempts", 0),
                "error": f"Tesseract OCR failed: {str(exception)}"
            }
    
    def vision_ocr_node(state: DocumentState) -> DocumentState:
        """Fallback OCR using LLM Vision capabilities."""
        try:
            # Read and encode the image
            with open(state["image_path"], "rb") as image_file:
                image_data = base64.standard_b64encode(image_file.read()).decode("utf-8")
            
            # Determine image type
            image_path = state["image_path"].lower()
            if image_path.endswith(".png"):
                media_type = "image/png"
            elif image_path.endswith(".gif"):
                media_type = "image/gif"
            elif image_path.endswith(".webp"):
                media_type = "image/webp"
            else:
                media_type = "image/jpeg"
            
            message = LLMVisionMessage(
                text="Extract ALL readable text from this image. Preserve paragraphs and line breaks. Return only the extracted text, no explanations.",
                image_data=image_data,
                media_type=media_type
            )
            
            response = llm_gateway.invoke_vision(message)
            
            return {
                **state,
                "raw_text": response.content.strip(),
                "ocr_quality": 0.8,  # Vision OCR is generally good quality
                "error": None
            }
        except Exception as exception:
            return {
                **state,
                "raw_text": state.get("raw_text", ""),
                "error": f"Vision OCR failed: {str(exception)}"
            }
    
    def clean_node(state: DocumentState) -> DocumentState:
        """Clean OCR errors in the extracted text."""
        if not state.get("raw_text"):
            return {
                **state,
                "cleaned_text": "",
                "error": "No text to clean"
            }
        
        try:
            prompt = f"""Clean OCR errors in the text below.
Fix broken words, spacing, and line breaks.
DO NOT translate the text.
Return only the cleaned text.

Text:
{state["raw_text"]}"""
            
            response = llm_gateway.invoke_text(prompt)
            
            return {
                **state,
                "cleaned_text": response.content.strip(),
                "error": None
            }
        except Exception as exception:
            # Fallback to raw text if cleaning fails
            return {
                **state,
                "cleaned_text": state["raw_text"],
                "error": f"Text cleaning failed: {str(exception)}"
            }
    
    def detect_lang_node(state: DocumentState) -> DocumentState:
        """Detect the source language of the text."""
        if not state.get("cleaned_text"):
            return {
                **state,
                "source_lang": "unknown"
            }
        
        try:
            prompt = f"""Detect the language of the text below.
Return ONLY the ISO 639-1 code (e.g., en, es, pt, fr, de).

Text:
{state["cleaned_text"][:500]}"""  # Use first 500 chars for efficiency
            
            response = llm_gateway.invoke_text(prompt)
            detected_lang = response.content.strip().lower()
            
            # Validate it looks like an ISO code
            if len(detected_lang) == 2 and detected_lang.isalpha():
                return {
                    **state,
                    "source_lang": detected_lang
                }
            
            # Try to extract code from response
            words = detected_lang.split()
            for word in words:
                if len(word) == 2 and word.isalpha():
                    return {
                        **state,
                        "source_lang": word
                    }
            
            return {
                **state,
                "source_lang": "en"  # Default to English
            }
        except Exception:
            return {
                **state,
                "source_lang": "en"
            }
    
    def layout_node(state: DocumentState) -> DocumentState:
        """Extract layout blocks from the cleaned text."""
        blocks = extract_layout_blocks(state.get("cleaned_text", ""))
        
        return {
            **state,
            "layout_blocks": [block.model_dump() for block in blocks]
        }
    
    def translate_blocks_node(state: DocumentState) -> DocumentState:
        """Translate each layout block to the target language."""
        target_lang = state.get("target_language", "en")
        source_lang = state.get("source_lang", "")
        
        # Skip translation if source and target are the same
        if source_lang == target_lang:
            translated_blocks = []
            for block in state.get("layout_blocks", []):
                translated_blocks.append({
                    **block,
                    "translated_content": block["content"]
                })
            return {
                **state,
                "translated_blocks": translated_blocks,
                "attempts": state.get("attempts", 0) + 1
            }
        
        try:
            target_lang_name = get_language_name(target_lang)
            
            translated_blocks: List[dict] = []
            
            for block in state.get("layout_blocks", []):
                prompt = f"""Translate the text below to {target_lang_name}.
Preserve the original meaning and tone.
Return ONLY the translated text, no explanations.

Text:
{block['content']}"""
                
                response = llm_gateway.invoke_text(prompt)
                
                translated_blocks.append({
                    **block,
                    "translated_content": response.content.strip()
                })
            
            return {
                **state,
                "translated_blocks": translated_blocks,
                "attempts": state.get("attempts", 0) + 1
            }
        except Exception as exception:
            # Keep original content as fallback
            translated_blocks = []
            for block in state.get("layout_blocks", []):
                translated_blocks.append({
                    **block,
                    "translated_content": block["content"]
                })
            return {
                **state,
                "translated_blocks": translated_blocks,
                "attempts": state.get("attempts", 0) + 1,
                "error": f"Translation failed: {str(exception)}"
            }
    
    def word_mapping_node(state: DocumentState) -> DocumentState:
        """Create word-level translation mappings for the long-press feature."""
        target_lang = state.get("target_language", "en")
        source_lang = state.get("source_lang", "")
        
        # Skip if source and target are the same
        if source_lang == target_lang:
            return {
                **state,
                "word_mappings": []
            }
        
        try:
            target_lang_name = get_language_name(target_lang)
            
            # Extract unique words from cleaned text
            cleaned_text = state.get("cleaned_text", "")
            # Split by non-word characters and filter
            words = re.findall(r'\b\w+\b', cleaned_text)
            unique_words = list(dict.fromkeys(words))  # Preserve order, remove duplicates
            
            # Limit to first 100 unique words for efficiency
            unique_words = unique_words[:100]
            
            if not unique_words:
                return {
                    **state,
                    "word_mappings": []
                }
            
            # Batch translate words
            words_list = ", ".join(unique_words)
            prompt = f"""Translate each word below to {target_lang_name}.
Return a JSON array of objects with "original" and "translated" keys.
Only return the JSON array, no other text.

Words: {words_list}

Example format:
[{{"original": "hello", "translated": "hola"}}]"""
            
            response = llm_gateway.invoke_text(prompt)
            
            # Parse the response
            response_text = response.content.strip()
            
            # Try to extract JSON array
            # Find JSON array in response
            start_idx = response_text.find('[')
            end_idx = response_text.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                word_translations = json.loads(json_str)
                
                # Create word mappings with positions
                word_mappings: List[dict] = []
                for item in word_translations:
                    original = item.get("original", "")
                    translated = item.get("translated", "")
                    
                    # Find position of word in text
                    position = cleaned_text.lower().find(original.lower())
                    
                    word_mappings.append({
                        "original": original,
                        "translated": translated,
                        "position": position if position >= 0 else 0
                    })
                
                return {
                    **state,
                    "word_mappings": word_mappings
                }
            
            return {
                **state,
                "word_mappings": []
            }
        except Exception:
            return {
                **state,
                "word_mappings": []
            }
    
    def evaluate_node(state: DocumentState) -> DocumentState:
        """Evaluate the translation quality."""
        translated_blocks = state.get("translated_blocks", [])
        
        if not translated_blocks:
            return {
                **state,
                "confidence": 0.0
            }
        
        try:
            # Combine translated content for evaluation
            translated_text = "\n".join(
                block.get("translated_content", "") 
                for block in translated_blocks
            )
            
            prompt = f"""Evaluate the translation quality from 0 to 1.
Consider fluency, accuracy, and natural language.
Return ONLY a decimal number between 0 and 1.

Translation:
{translated_text[:1000]}"""  # Limit for efficiency
            
            response = llm_gateway.invoke_text(prompt)
            
            # Parse the score
            score_text = response.content.strip()
            
            # Try to extract number
            numbers = re.findall(r'[\d.]+', score_text)
            if numbers:
                score = float(numbers[0])
                score = max(0.0, min(1.0, score))  # Clamp to 0-1
                return {
                    **state,
                    "confidence": score
                }
            
            return {
                **state,
                "confidence": 0.7  # Default confidence
            }
        except Exception:
            return {
                **state,
                "confidence": 0.7
            }
    
    def html_node(state: DocumentState) -> DocumentState:
        """Render the final HTML output."""
        translated_blocks = state.get("translated_blocks", [])
        
        # Convert dicts back to LayoutBlock objects
        blocks = [
            LayoutBlock(
                block_type=block.get("block_type", "paragraph"),
                content=block.get("content", ""),
                translated_content=block.get("translated_content")
            )
            for block in translated_blocks
        ]
        
        html = render_html(blocks, use_translated=True)
        
        return {
            **state,
            "html_output": html
        }
    
    # ======================================================
    # CONDITIONAL ROUTING
    # ======================================================
    
    def should_use_vision_ocr(state: DocumentState) -> str:
        """Determine if we should fall back to vision OCR."""
        settings = get_settings()
        
        if state.get("ocr_quality", 0) < settings.ocr_quality_threshold:
            return "vision_ocr"
        return "clean"
    
    def should_retry_translation(state: DocumentState) -> str:
        """Determine if we should retry translation."""
        settings = get_settings()
        
        confidence = state.get("confidence", 0)
        attempts = state.get("attempts", 0)
        
        if confidence < settings.translation_confidence_threshold and attempts < settings.max_translation_attempts:
            return "translate_blocks"
        return "word_mapping"
    
    # ======================================================
    # GRAPH CONSTRUCTION
    # ======================================================
    
    graph = StateGraph(DocumentState)
    
    # Add nodes
    graph.add_node("ocr", ocr_node)
    graph.add_node("vision_ocr", vision_ocr_node)
    graph.add_node("clean", clean_node)
    graph.add_node("detect_lang", detect_lang_node)
    graph.add_node("layout", layout_node)
    graph.add_node("translate_blocks", translate_blocks_node)
    graph.add_node("evaluate", evaluate_node)
    graph.add_node("word_mapping", word_mapping_node)
    graph.add_node("render_html", html_node)
    
    # Set entry point
    graph.set_entry_point("ocr")
    
    # Add conditional edge for OCR quality check
    graph.add_conditional_edges(
        "ocr",
        should_use_vision_ocr,
        {
            "vision_ocr": "vision_ocr",
            "clean": "clean"
        }
    )
    
    # Linear edges
    graph.add_edge("vision_ocr", "clean")
    graph.add_edge("clean", "detect_lang")
    graph.add_edge("detect_lang", "layout")
    graph.add_edge("layout", "translate_blocks")
    graph.add_edge("translate_blocks", "evaluate")
    
    # Add conditional edge for translation retry
    graph.add_conditional_edges(
        "evaluate",
        should_retry_translation,
        {
            "translate_blocks": "translate_blocks",
            "word_mapping": "word_mapping"
        }
    )
    
    graph.add_edge("word_mapping", "render_html")
    graph.add_edge("render_html", END)
    
    return graph.compile()


def process_image(
    image_path: str,
    target_language: str,
    llm_gateway: LLMGatewayInterface
) -> DocumentState:
    """
    Process an image through the OCR pipeline.
    
    This is the main entry point for OCR processing. It creates a pipeline
    with the injected LLM gateway and processes the image through all stages.
    
    Args:
        image_path: Path to the image file
        target_language: Target language ISO code for translation
        llm_gateway: LLM gateway for AI operations (dependency injection)
        
    Returns:
        Final DocumentState with all processing results
    """
    # Create pipeline with injected dependencies
    pipeline = create_ocr_pipeline(llm_gateway)
    
    # Initial state
    initial_state: DocumentState = {
        "image_path": image_path,
        "target_language": target_language,
        "raw_text": "",
        "cleaned_text": "",
        "source_lang": "",
        "layout_blocks": [],
        "translated_blocks": [],
        "word_mappings": [],
        "ocr_quality": 0.0,
        "confidence": 0.0,
        "attempts": 0,
        "html_output": "",
        "error": None
    }
    
    # Run pipeline
    result = pipeline.invoke(initial_state)
    return result


