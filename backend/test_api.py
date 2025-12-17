#!/usr/bin/env python
"""
CLI tool for testing the OCR Translation API.

Usage:
    python test_api.py --image path/to/image.jpg --lang pt
    python test_api.py --image test_images/sample.jpg
    python test_api.py --health
    python test_api.py --languages
"""

import argparse
import json
import sys
from pathlib import Path

import httpx


DEFAULT_BASE_URL = "http://localhost:8000"


def check_health(base_url: str) -> None:
    """Check the API health status."""
    print(f"\n{'='*50}")
    print("HEALTH CHECK")
    print(f"{'='*50}\n")
    
    response = httpx.get(f"{base_url}/api/health", timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        print(f"Status: {data['status']}")
        print(f"Tesseract Available: {data['tesseract_available']}")
        print(f"OpenAI Configured: {data['openai_configured']}")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)


def list_languages(base_url: str) -> None:
    """List available languages."""
    print(f"\n{'='*50}")
    print("AVAILABLE LANGUAGES")
    print(f"{'='*50}\n")
    
    response = httpx.get(f"{base_url}/api/languages", timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        for lang in data["languages"]:
            print(f"  {lang['code']}: {lang['name']} ({lang['native_name']})")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)


def process_image(base_url: str, image_path: str, target_language: str) -> None:
    """Process an image through the OCR pipeline."""
    print(f"\n{'='*50}")
    print("PROCESSING IMAGE")
    print(f"{'='*50}\n")
    
    image_file = Path(image_path)
    
    if not image_file.exists():
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)
    
    print(f"Image: {image_path}")
    print(f"Target Language: {target_language}")
    print("\nProcessing... (this may take a moment)")
    
    # Determine content type
    suffix = image_file.suffix.lower()
    content_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    content_type = content_types.get(suffix, "image/jpeg")
    
    with open(image_file, "rb") as file:
        files = {"file": (image_file.name, file, content_type)}
        data = {"target_language": target_language}
        
        response = httpx.post(
            f"{base_url}/api/ocr/process",
            files=files,
            data=data,
            timeout=120  # OCR can take time
        )
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"\n{'='*50}")
        print("RESULTS")
        print(f"{'='*50}\n")
        
        print(f"Success: {result['success']}")
        print(f"Source Language: {result['source_language']}")
        print(f"Target Language: {result['target_language']}")
        print(f"OCR Quality: {result['ocr_quality']:.2f}")
        print(f"Translation Confidence: {result['translation_confidence']:.2f}")
        
        print(f"\n{'='*50}")
        print("ORIGINAL TEXT")
        print(f"{'='*50}\n")
        print(result['original_text'][:500] + "..." if len(result['original_text']) > 500 else result['original_text'])
        
        print(f"\n{'='*50}")
        print("CLEANED TEXT")
        print(f"{'='*50}\n")
        print(result['cleaned_text'][:500] + "..." if len(result['cleaned_text']) > 500 else result['cleaned_text'])
        
        print(f"\n{'='*50}")
        print("TRANSLATED TEXT")
        print(f"{'='*50}\n")
        print(result['translated_text'][:500] + "..." if len(result['translated_text']) > 500 else result['translated_text'])
        
        print(f"\n{'='*50}")
        print(f"LAYOUT BLOCKS ({len(result['layout_blocks'])} blocks)")
        print(f"{'='*50}\n")
        for index, block in enumerate(result['layout_blocks'][:5]):
            print(f"  [{index + 1}] {block['block_type'].upper()}")
            print(f"      Original: {block['content'][:50]}...")
            if block.get('translated_content'):
                print(f"      Translated: {block['translated_content'][:50]}...")
            print()
        
        if len(result['layout_blocks']) > 5:
            print(f"  ... and {len(result['layout_blocks']) - 5} more blocks")
        
        print(f"\n{'='*50}")
        print(f"WORD MAPPINGS ({len(result['word_mappings'])} words)")
        print(f"{'='*50}\n")
        for mapping in result['word_mappings'][:10]:
            print(f"  {mapping['original']} -> {mapping['translated']}")
        
        if len(result['word_mappings']) > 10:
            print(f"  ... and {len(result['word_mappings']) - 10} more mappings")
        
        print(f"\n{'='*50}")
        print("HTML OUTPUT")
        print(f"{'='*50}\n")
        print(result['html_output'][:500] + "..." if len(result['html_output']) > 500 else result['html_output'])
        
    else:
        print(f"\nError: {response.status_code}")
        try:
            error_data = response.json()
            print(json.dumps(error_data, indent=2))
        except Exception:
            print(response.text)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Test the OCR Translation API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python test_api.py --health
    python test_api.py --languages
    python test_api.py --image photo.jpg --lang es
    python test_api.py --image test_images/sample.jpg --lang pt --url http://localhost:8000
        """
    )
    
    parser.add_argument(
        "--url",
        default=DEFAULT_BASE_URL,
        help=f"API base URL (default: {DEFAULT_BASE_URL})"
    )
    
    parser.add_argument(
        "--health",
        action="store_true",
        help="Check API health status"
    )
    
    parser.add_argument(
        "--languages",
        action="store_true",
        help="List available languages"
    )
    
    parser.add_argument(
        "--image",
        type=str,
        help="Path to image file to process"
    )
    
    parser.add_argument(
        "--lang",
        default="en",
        help="Target language code (default: en)"
    )
    
    args = parser.parse_args()
    
    if args.health:
        check_health(args.url)
    elif args.languages:
        list_languages(args.url)
    elif args.image:
        process_image(args.url, args.image, args.lang)
    else:
        parser.print_help()
        print("\n\nNo action specified. Use --health, --languages, or --image.")


if __name__ == "__main__":
    main()

