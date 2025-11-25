# Advanced Forensic Stylometry Analyzer

A full-stack forensic tool for advanced authorship analysis, demographics detection, network forensics, and physiognomy analysis.

## Features

### 🔍 Core Stylometric Analysis
- Advanced linguistic feature extraction
- Type-Token Ratio (TTR) and Yule's K vocabulary metrics
- Readability scoring (Flesch-Kincaid, SMOG)
- N-gram analysis (character and word level)
- Punctuation pattern analysis

### 👤 Authorship Analysis
- **Authorship Attribution**: Compare anonymous documents against known writing samples
- **Multi-Author Detection**: Identify style shifts and segment documents by author
- **Burrows' Delta**: Classic stylometric distance metric
- **Bayesian Framework**: Probabilistic authorship prediction

### 🤖 AI Detection
- LLM-generated text detection
- Perplexity and burstiness analysis
- Pattern recognition for AI writing signatures

### 👥 Demographics Analysis (Phase 2)
- **Gender Identification**: Heuristic-based gender prediction using function words and sentiment
- **Native Language (L1) Detection**: Identify mother tongue influences through grammatical patterns

### 🌐 Network Forensics (Phase 2)
- Deep IP geolocation and tracing
- ISP/ASN identification
- Email header routing analysis
- Security header detection (SPF, DKIM, DMARC)

### 👁️ Physiognomy Analysis (Phase 2)
- Facial feature detection using OpenCV
- Geometric measurements (face ratio, eye shape, nose proportion, lip fullness)
- Lakshana Shastra trait mapping

### 📊 Forensic Reporting
- Evidence-ready reports with chain of custody
- SHA-256 content hashing
- Comprehensive metadata tracking
- Interactive dashboard with visualizations

## Installation

### Prerequisites
- Python 3.8+
- Tesseract OCR (for image text extraction)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/s3agull-bit/Stylometry-analyzer.git
cd Stylometry-analyzer/stylometric_profiler
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Tesseract OCR:
- **macOS**: `brew install tesseract`
- **Ubuntu**: `sudo apt-get install tesseract-ocr`
- **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

## Usage

### Running the Application

```bash
./launch.sh
```

Or manually:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Access the application at: **http://localhost:8000**

### Analysis Options

1. **Text Input**: Paste text directly into the text area
2. **File Upload**: Upload `.txt`, `.eml` (email), or image files (`.png`, `.jpg`, `.jpeg`)
3. **API Key** (Optional): Add OpenAI API key for enhanced AI profiling

### Supported File Types
- Plain text (`.txt`)
- Email files (`.eml`)
- Images (`.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`) - OCR + Physiognomy analysis

## API Endpoints

- `GET /` - Main application interface
- `POST /analyze` - Submit text/file for analysis

## Technologies Used

- **Backend**: FastAPI, Uvicorn
- **NLP**: NLTK, TextStat, Scikit-learn
- **Computer Vision**: OpenCV, PIL
- **Network Analysis**: ipwhois, requests
- **Data Processing**: NumPy, Pandas
- **Visualization**: Chart.js, Matplotlib
- **Frontend**: Tailwind CSS, JavaScript

## Project Structure

```
stylometric_profiler/
├── app/
│   ├── analyzer/
│   │   ├── stylometry.py           # Core stylometric analysis
│   │   ├── advanced_features.py    # Advanced feature extraction
│   │   ├── authorship_attribution.py
│   │   ├── ai_detector.py
│   │   ├── multi_author_detector.py
│   │   ├── demographics.py         # Phase 2: Gender & L1 detection
│   │   ├── network_forensics.py    # Phase 2: IP tracing
│   │   ├── physiognomy.py          # Phase 2: Facial analysis
│   │   ├── forensic_reporter.py
│   │   └── profiler.py
│   ├── templates/
│   │   ├── index.html
│   │   └── report_enhanced.html
│   └── main.py
├── requirements.txt
├── launch.sh
└── README.md
```

## Example Output

The analysis provides:
- **Origin Detection**: AI vs Human classification
- **Authorship Confidence**: Match percentage with known samples
- **Demographics**: Predicted gender and native language
- **Network Trace**: IP routing and geolocation (for emails)
- **Physiognomy**: Facial trait analysis (for images)
- **Linguistic Fingerprint**: Radar chart visualization
- **Multi-Author Segments**: Document breakdown by writing style
- **Forensic Evidence**: Cryptographic hash and metadata

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is for educational and research purposes.

## Disclaimer

- **Physiognomy Analysis**: Based on traditional Lakshana Shastra principles, not scientific forensics
- **Demographics Detection**: Heuristic-based, not guaranteed accuracy
- **AI Detection**: Approximate scoring, should be used as one of multiple indicators
- **Legal Use**: This tool is intended for research and educational purposes. Always verify findings with additional evidence.

## Acknowledgments

- Stylometric research based on Burrows' Delta and modern NLP techniques
- Face detection using OpenCV Haar Cascades
- IP geolocation via ip-api.com

## Author

Developed with ❤️ for forensic text analysis

## Support

For issues or questions, please open an issue on GitHub.
