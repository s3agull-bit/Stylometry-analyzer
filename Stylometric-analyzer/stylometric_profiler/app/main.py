from fastapi import FastAPI, Request, Form, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uvicorn
import os
import pytesseract
from PIL import Image
import io

from app.analyzer.stylometry import StylometryAnalyzer
from app.analyzer.headers import HeaderAnalyzer
from app.analyzer.profiler import AIProfiler
from app.analyzer.advanced_features import AdvancedFeatureExtractor
from app.analyzer.authorship_attribution import AuthorshipAttributor
from app.analyzer.ai_detector import AITextDetector
from app.analyzer.multi_author_detector import MultiAuthorDetector
from app.analyzer.forensic_reporter import ForensicReporter
from app.analyzer.demographics import DemographicsAnalyzer
from app.analyzer.network_forensics import NetworkForensics
from app.analyzer.physiognomy import PhysiognomyAnalyzer

app = FastAPI(title="Stylometric Profiler")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze", response_class=HTMLResponse)
async def analyze(
    request: Request,
    text_input: str = Form(None),
    email_file: UploadFile = File(None),
    api_key: str = Form(None)
):
    try:
        content = ""
        headers = ""
        physiognomy_result = None
        
        # Handle Input
        if email_file and email_file.filename:
            file_content = await email_file.read()
            
            # Check if image
            if email_file.content_type and email_file.content_type.startswith('image/') or email_file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
                # 1. OCR Processing
                try:
                    image = Image.open(io.BytesIO(file_content))
                    raw_text = pytesseract.image_to_string(image)
                except Exception as e:
                    raw_text = ""
                    print(f"OCR Failed: {e}")

                # 2. Physiognomy Analysis (Lakshana Shastra)
                try:
                    physiognomy = PhysiognomyAnalyzer()
                    # Reset pointer for face recognition
                    physiognomy_result = physiognomy.analyze_image(file_content)
                except Exception as e:
                    physiognomy_result = {"error": str(e)}
                    print(f"Physiognomy Failed: {e}")
            else:
                raw_text = file_content.decode('utf-8', errors='ignore')
            
            # Simple split for headers vs body (heuristic)
            if "\r\n\r\n" in raw_text:
                headers, content = raw_text.split("\r\n\r\n", 1)
            elif "\n\n" in raw_text:
                headers, content = raw_text.split("\n\n", 1)
            else:
                content = raw_text
        elif text_input:
            content = text_input
        else:
            return templates.TemplateResponse("index.html", {"request": request, "error": "No input provided"})

        # Analysis
        # 1. Basic Stylometry
        stylometry = StylometryAnalyzer(content)
        stylo_metrics = stylometry.analyze()
        
        # 2. Header Analysis & Network Forensics
        header_metrics = {}
        network_forensics = {}
        if headers:
            header_analyzer = HeaderAnalyzer(headers)
            header_metrics = header_analyzer.analyze()
            
            net_forensics = NetworkForensics()
            network_forensics = net_forensics.analyze_headers(headers)
            
        # 3. Advanced Feature Extraction
        advanced_extractor = AdvancedFeatureExtractor(content)
        advanced_features = advanced_extractor.extract_all_features()
        
        # 4. Demographics & L1 Detection
        demographics_analyzer = DemographicsAnalyzer()
        gender_result = demographics_analyzer.analyze_gender(content)
        l1_result = demographics_analyzer.detect_l1(content)
        
        # 5. AI Detection
        ai_detector = AITextDetector()
        ai_result = ai_detector.analyze(content)
        
        # 6. Multi-Author Detection
        multi_author_detector = MultiAuthorDetector()
        authorship_segments = multi_author_detector.segment_by_author(content)
        authorship_viz = multi_author_detector.visualize_authorship(content, authorship_segments)
        
        # 7. Authorship Attribution (Mocking known samples for demo)
        attributor = AuthorshipAttributor()
        # In a real app, we would load these from a database
        attributor.add_known_sample("Suspect A", "The quick brown fox jumps over the lazy dog. This is a sample text.")
        attributor.add_known_sample("Suspect B", "I am writing this to inform you about the meeting. Please be there.")
        attribution_result = attributor.predict(content)
        
        # 8. AI Profiling (LLM)
        profiler = AIProfiler(api_key)
        profile = profiler.profile(content, stylo_metrics, header_metrics)
        
        # 9. Forensic Report Generation
        reporter = ForensicReporter()
        metadata = {
            "filename": email_file.filename if email_file else "text_input",
            "content_type": email_file.content_type if email_file else "text/plain",
            "headers_present": bool(headers)
        }
        
        analysis_results = {
            "stylometry": stylo_metrics,
            "advanced_features": advanced_features,
            "ai_detection": {
                "is_ai": ai_result.is_ai_generated,
                "confidence": ai_result.confidence,
                "explanation": ai_result.explanation,
                "scores": {
                    "perplexity": ai_result.perplexity_score,
                    "burstiness": ai_result.burstiness_score,
                    "patterns": ai_result.pattern_score
                }
            },
            "authorship_attribution": {
                "predicted": attribution_result.predicted_author,
                "confidence": attribution_result.confidence,
                "probabilities": attribution_result.probabilities
            },
            "multi_author": authorship_viz,
            "demographics": {
                "gender": gender_result,
                "l1": l1_result
            },
            "network_forensics": network_forensics,
            "physiognomy": physiognomy_result
        }
        
        forensic_report = reporter.generate_report(content, metadata, analysis_results)
        
        return templates.TemplateResponse("report_enhanced.html", {
            "request": request,
            "content_snippet": content[:1000] + "..." if len(content) > 1000 else content,
            "stylo_metrics": stylo_metrics,
            "header_metrics": header_metrics,
            "profile": profile,
            "advanced_features": advanced_features,
            "ai_result": ai_result,
            "attribution_result": attribution_result,
            "authorship_viz": authorship_viz,
            "gender_result": gender_result,
            "l1_result": l1_result,
            "network_forensics": network_forensics,
            "physiognomy_result": physiognomy_result,
            "forensic_report": forensic_report,
            "full_report_json": reporter.format_for_export(forensic_report)
        })
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"ERROR: {error_details}")
        return templates.TemplateResponse("index.html", {
            "request": request, 
            "error": f"An error occurred during analysis: {str(e)}. Check server logs for details."
        })

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
