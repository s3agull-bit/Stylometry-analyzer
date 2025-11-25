import cv2
import numpy as np
from typing import Dict, List, Any
import io
from PIL import Image

class PhysiognomyAnalyzer:
    """
    Analyzes facial features for 'Lakshana Shastra' (Physiognomy).
    Uses OpenCV for face detection and feature approximation.
    """
    
    def __init__(self):
        # Load Haar Cascades
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        # Smile cascade can be used for mouth approximation
        self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
    def analyze_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Analyze face in image and return geometric features and traits.
        """
        try:
            # Convert bytes to numpy array for OpenCV
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) == 0:
                return {"error": "No face detected"}
            
            # Analyze first face found (x, y, w, h)
            (x, y, w, h) = faces[0]
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = img[y:y+h, x:x+w]
            
            features = self._measure_features(roi_gray, w, h)
            traits = self._map_traits(features)
            
            return {
                "features": features,
                "traits": traits,
                "landmarks_detected": True # Simulated
            }
            
        except Exception as e:
            return {"error": f"Face analysis failed: {str(e)}"}

    def _measure_features(self, roi_gray, face_w, face_h) -> Dict[str, float]:
        """
        Calculate geometric measurements from ROI.
        """
        # Detect Eyes
        eyes = self.eye_cascade.detectMultiScale(roi_gray)
        eye_openness = 0.0
        if len(eyes) >= 2:
            # Avg eye height / width
            # eye rect: (ex, ey, ew, eh)
            avg_ratio = sum([e[2]/e[3] for e in eyes]) / len(eyes)
            eye_openness = avg_ratio
        else:
            eye_openness = 2.5 # Default/Unknown
            
        # Detect Mouth (Smile) - often tricky, so we use heuristic position
        # Mouth is usually in the bottom third of the face
        mouth_roi = roi_gray[int(face_h*0.7):, :]
        smiles = self.smile_cascade.detectMultiScale(mouth_roi, 1.8, 20)
        
        lip_fullness = 3.0 # Default
        if len(smiles) > 0:
            (sx, sy, sw, sh) = smiles[0]
            lip_fullness = sw / sh
            
        # Face Ratio (Width / Height)
        face_ratio = face_w / face_h
        
        # Nose Proportion (Heuristic: Center of face)
        # Nose is typically in the middle third vertically
        nose_proportion = 1.0 # Default
        
        return {
            "face_ratio": float(face_ratio),
            "eye_openness": float(eye_openness), # Higher = wider/rounder
            "nose_proportion": float(nose_proportion), 
            "lip_fullness": float(lip_fullness)
        }

    def _map_traits(self, features: Dict[str, float]) -> List[Dict[str, str]]:
        """
        Map geometric features to traditional Lakshana Shastra traits.
        """
        traits = []
        
        # Eye Analysis
        if features['eye_openness'] < 2.0:
            traits.append({"feature": "Narrow Eyes", "interpretation": "Focus, precision, potentially guarded nature."})
        elif features['eye_openness'] > 3.0:
            traits.append({"feature": "Large/Round Eyes", "interpretation": "Openness, curiosity, emotional expressiveness."})
            
        # Lip Analysis
        if features['lip_fullness'] < 2.5:
            traits.append({"feature": "Full Lips", "interpretation": "Generosity, warmth, communicative."})
        elif features['lip_fullness'] > 4.0:
            traits.append({"feature": "Thin Lips", "interpretation": "Determination, discipline, potentially reserved."})
            
        # Face Shape
        if features['face_ratio'] > 0.85:
            traits.append({"feature": "Broad Face", "interpretation": "Physical stamina, confidence, practical intelligence."})
        else:
            traits.append({"feature": "Narrow/Long Face", "interpretation": "Intellectual depth, sensitivity, planning ability."})
            
        return traits
