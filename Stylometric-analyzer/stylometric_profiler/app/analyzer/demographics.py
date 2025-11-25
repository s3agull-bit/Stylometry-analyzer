import re
from typing import Dict, List, Tuple
from collections import Counter
import numpy as np

class DemographicsAnalyzer:
    """
    Analyzes text for demographic markers:
    - Gender Identification (Heuristic based on function words and sentiment)
    - Native Language (L1) Detection (Pattern matching for common errors)
    """
    
    def __init__(self):
        # Gender markers based on Argamon et al. and other stylometric research
        self.female_markers = {
            'pronouns': ['i', 'me', 'my', 'myself', 'we', 'us', 'our', 'ourselves'],
            'hedges': ['maybe', 'perhaps', 'might', 'could', 'sort of', 'kind of'],
            'emotion_words': ['love', 'hate', 'happy', 'sad', 'feel', 'feeling', 'excited'],
            'intensifiers': ['so', 'very', 'really', 'totally', 'absolutely']
        }
        
        self.male_markers = {
            'determiners': ['a', 'the', 'that', 'these', 'those'],
            'quantifiers': ['one', 'two', 'more', 'some'],
            'swear_words': ['damn', 'hell', 'shit', 'fuck'],  # Simplified list
            'object_refs': ['it', 'this', 'that', 'thing']
        }
        
        # L1 Interference Patterns (Simplified dictionary)
        self.l1_patterns = {
            'Russian/Slavic': [
                (r'\b(the|a|an)\s', -0.5), # Missing articles (negative weight for presence)
                (r'is\s+depend\s+on', 1.0), # "is depend on"
                (r'explain\s+me', 1.0), # "explain me"
            ],
            'Spanish/Romance': [
                (r'people\s+is', 1.0), # "people is"
                (r'have\s+\d+\s+years', 1.0), # "have X years" (age)
                (r'make\s+a\s+question', 1.0), # "make a question"
            ],
            'German': [
                (r'since\s+\d+\s+years', 1.0), # "since X years" (for/since confusion)
                (r'become\s+a\s+baby', 1.0), # "become" vs "get" (bekommen)
            ],
            'Chinese/Asian': [
                (r'\b(he|she)\b', 0.5), # Pronoun confusion (often inconsistent)
                (r'open\s+the\s+light', 1.0), # "open/close light"
                (r'play\s+phone', 1.0), # "play phone"
            ]
        }

    def analyze_gender(self, text: str) -> Dict:
        """
        Predict gender based on stylistic markers.
        Returns probabilities and confidence.
        """
        words = re.findall(r'\b\w+\b', text.lower())
        total_words = len(words)
        if total_words == 0:
            return {'gender': 'Unknown', 'confidence': 0.0}
        
        # Calculate frequencies
        f_score = 0
        m_score = 0
        
        for category, markers in self.female_markers.items():
            count = sum(text.lower().count(m) for m in markers)
            f_score += count
            
        for category, markers in self.male_markers.items():
            count = sum(text.lower().count(m) for m in markers)
            m_score += count
            
        # Normalize
        f_freq = f_score / total_words
        m_freq = m_score / total_words
        
        # Simple ratio logic (calibrated loosely)
        total_score = f_freq + m_freq
        if total_score == 0:
            return {'gender': 'Unknown', 'confidence': 0.0}
        
        f_prob = f_freq / total_score
        m_prob = m_freq / total_score
        
        gender = 'Female' if f_prob > 0.55 else 'Male' if m_prob > 0.55 else 'Neutral/Unknown'
        confidence = abs(f_prob - m_prob)
        
        return {
            'predicted_gender': gender,
            'confidence': float(confidence),
            'female_probability': float(f_prob),
            'male_probability': float(m_prob),
            'markers_found': {
                'female_count': f_score,
                'male_count': m_score
            }
        }

    def detect_l1(self, text: str) -> Dict:
        """
        Detect potential Native Language (L1) based on interference patterns.
        """
        scores = {lang: 0.0 for lang in self.l1_patterns}
        
        text_lower = text.lower()
        
        # Check for missing articles (heuristic)
        # This is hard to do with regex alone, so we use a proxy: ratio of 'the/a/an' to total words
        words = re.findall(r'\b\w+\b', text_lower)
        if words:
            articles = sum(1 for w in words if w in ['the', 'a', 'an'])
            article_ratio = articles / len(words)
            if article_ratio < 0.03: # Very low article usage
                scores['Russian/Slavic'] += 2.0
                scores['Chinese/Asian'] += 1.0
        
        # Check specific patterns
        for lang, patterns in self.l1_patterns.items():
            for pattern, weight in patterns:
                if weight > 0:
                    matches = len(re.findall(pattern, text_lower))
                    scores[lang] += matches * weight
        
        # Find top language
        predicted_l1 = max(scores, key=scores.get)
        max_score = scores[predicted_l1]
        
        # Confidence threshold
        if max_score < 1.0:
            predicted_l1 = "English (Native) or Undetected"
            confidence = 0.0
        else:
            confidence = min(max_score / 5.0, 1.0) # Cap at 1.0
            
        return {
            'predicted_l1': predicted_l1,
            'confidence': float(confidence),
            'scores': scores
        }
