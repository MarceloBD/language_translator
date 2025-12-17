from PIL import Image
import pytesseract
import subprocess


def check_tesseract_available() -> bool:
    """Check if Tesseract OCR is available on the system."""
    try:
        subprocess.run(
            ["tesseract", "--version"],
            capture_output=True,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def tesseract_ocr(image_path: str) -> str:
    """
    Extract text from an image using Tesseract OCR.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Extracted text from the image
    """
    image = Image.open(image_path)
    return pytesseract.image_to_string(image)


def estimate_ocr_quality(text: str) -> float:
    """
    Estimate the quality of OCR output using simple heuristics.
    
    A higher score indicates better quality text extraction.
    Short or empty text usually indicates poor OCR results.
    
    Args:
        text: The extracted text to evaluate
        
    Returns:
        Quality score between 0.0 and 1.0
    """
    if not text or not text.strip():
        return 0.0
    
    stripped_text = text.strip()
    
    # Base score from text length
    length_score = min(len(stripped_text) / 500.0, 1.0)
    
    # Penalize text with too many special characters (likely OCR errors)
    alphanumeric_count = sum(1 for char in stripped_text if char.isalnum() or char.isspace())
    if len(stripped_text) > 0:
        alphanumeric_ratio = alphanumeric_count / len(stripped_text)
    else:
        alphanumeric_ratio = 0
    
    # Penalize if ratio of alphanumeric characters is too low
    quality_penalty = max(0, (alphanumeric_ratio - 0.5) * 2) if alphanumeric_ratio < 0.8 else 1.0
    
    return length_score * quality_penalty

