# OCR Translation Backend

Python FastAPI server with LangChain/LangGraph for intelligent OCR and translation processing.

## Features

- **Tesseract OCR** with automatic Vision AI fallback
- **LangGraph Pipeline** for structured processing
- **Multi-language Translation** using GPT-4o-mini
- **Word-level Translation Mapping** for interactive UX
- **Docker Support** with automatic Tesseract installation

## Quick Start

### Using Docker (Recommended)

```bash
# Create .env file
cp env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start the service
docker-compose up --build
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the server
uvicorn app.main:app --reload
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/api/health
```

### Get Languages
```bash
curl http://localhost:8000/api/languages
```

### Process Image
```bash
curl -X POST http://localhost:8000/api/ocr/process \
  -F "file=@image.jpg" \
  -F "target_language=es"
```

## Testing

Use the CLI test script:

```bash
# Check health
python test_api.py --health

# List languages
python test_api.py --languages

# Process an image
python test_api.py --image test_images/sample.jpg --lang pt
```

Or use the Swagger UI at `http://localhost:8000/docs`

## Architecture

The LangGraph pipeline processes images through these stages:

1. **OCR Node**: Extract text using Tesseract
2. **Quality Check**: Evaluate OCR quality
3. **Vision OCR** (fallback): Use GPT-4o Vision if quality is low
4. **Clean Node**: Fix OCR errors using LLM
5. **Detect Language**: Identify source language
6. **Layout Node**: Extract document structure (titles, paragraphs, lists)
7. **Translate Blocks**: Translate each block to target language
8. **Word Mapping**: Create word-level translations
9. **Evaluate**: Score translation quality
10. **Render HTML**: Generate HTML output

## Configuration

Environment variables (in `.env`):

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | (required) |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 8000 |
| `DEBUG` | Debug mode | false |
| `OCR_QUALITY_THRESHOLD` | OCR fallback threshold | 0.4 |
| `MAX_TRANSLATION_ATTEMPTS` | Max retry attempts | 2 |
| `TRANSLATION_CONFIDENCE_THRESHOLD` | Min confidence | 0.6 |

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── graph.py         # LangGraph pipeline
│   ├── models.py        # Pydantic models
│   ├── config.py        # Settings
│   └── utils/
│       ├── __init__.py
│       ├── ocr.py       # Tesseract functions
│       ├── layout.py    # Layout extraction
│       └── languages.py # Language definitions
├── test_api.py          # CLI test tool
├── test_images/         # Sample images
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Docker Details

The Dockerfile automatically installs:
- Python 3.11
- Tesseract OCR with language packs:
  - English, Spanish, Portuguese
  - French, German, Italian
  - Russian, Chinese (Simplified)
  - Japanese, Korean, Arabic

To add more languages, modify the Dockerfile:
```dockerfile
RUN apt-get install -y tesseract-ocr-[lang-code]
```

## Troubleshooting

### Tesseract Not Found
Install Tesseract OCR:
- **Windows**: [UB Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki)
- **macOS**: `brew install tesseract`
- **Linux**: `apt-get install tesseract-ocr`

### OpenAI API Errors
- Verify API key in `.env`
- Check OpenAI account credits
- Ensure model `gpt-4o-mini` access

### Memory Issues with Large Images
- Images are processed at original resolution
- Consider adding image resizing in `graph.py`

## License

MIT

