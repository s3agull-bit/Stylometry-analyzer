import datetime
import hashlib
import json
from typing import Dict, Any
import uuid
import numpy as np

class NumpyEncoder(json.JSONEncoder):
    """Custom JSON encoder for NumPy types."""
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        return super(NumpyEncoder, self).default(obj)

class ForensicReporter:
    """
    Generates forensic-grade reports with chain of custody and evidence validation.
    """
    
    def __init__(self):
        self.report_id = str(uuid.uuid4())
        self.timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
    def generate_report(self, 
                       text_content: str, 
                       metadata: Dict[str, Any], 
                       analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compile all analysis data into a structured forensic report.
        """
        # Calculate checksums for evidence integrity
        content_hash = hashlib.sha256(text_content.encode('utf-8')).hexdigest()
        
        report = {
            "report_id": self.report_id,
            "timestamp": self.timestamp,
            "evidence": {
                "content_hash": content_hash,
                "content_length": len(text_content),
                "metadata": metadata
            },
            "analysis": analysis_results,
            "methodology": {
                "stylometry_version": "2.0.0",
                "modules_used": list(analysis_results.keys()),
                "calibration_date": self.timestamp
            },
            "chain_of_custody": [
                {
                    "action": "Analysis Started",
                    "timestamp": self.timestamp,
                    "agent": "Stylometric Profiler AI",
                    "details": f"Report ID {self.report_id} generated"
                }
            ]
        }
        
        return report

    def format_for_export(self, report: Dict[str, Any]) -> str:
        """
        Format the report as a JSON string for export.
        """
        return json.dumps(report, indent=2, cls=NumpyEncoder)
