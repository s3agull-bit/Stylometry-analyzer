#!/bin/bash

# Navigate to script directory
cd "$(dirname "$0")"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "Downloading NLTK data..."
    python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger'); nltk.download('maxent_ne_chunker'); nltk.download('words'); nltk.download('punkt_tab'); nltk.download('averaged_perceptron_tagger_eng'); nltk.download('maxent_ne_chunker_tab')"
else
    source venv/bin/activate
fi

# Check for Tesseract
if ! command -v tesseract &> /dev/null; then
    echo "WARNING: Tesseract OCR is not installed. Image processing will not work."
    echo "Please install Tesseract (e.g., 'brew install tesseract' on macOS)."
fi

echo "Starting Stylometric Profiler..."
echo "Open http://127.0.0.1:8000 in your browser."

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
