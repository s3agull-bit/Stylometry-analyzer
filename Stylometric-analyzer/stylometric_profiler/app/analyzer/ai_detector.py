import re
import numpy as np
from typing import Dict
from dataclasses import dataclass
from collections import Counter

@dataclass
class AIDetectionResult:
    """Result of AI-generated text detection."""
    is_ai_generated: bool
    confidence: float
    perplexity_score: float
    burstiness_score: float
    pattern_score: float
    explanation: str

class AITextDetector:
    """
    Detect AI-generated text using multiple heuristics:
    - Perplexity analysis (simplified)
    - Burstiness (variation in sentence complexity)
    - Pattern detection (LLM-specific patterns)
    """
    
    def __init__(self):
        # Thresholds (tuned empirically)
        self.perplexity_threshold = 50
        self.burstiness_threshold = 0.3
        self.pattern_threshold = 0.6
        
    def analyze(self, text: str) -> AIDetectionResult:
        """
        Analyze text to determine if it's AI-generated.
        """
        perplexity = self.calculate_perplexity(text)
        burstiness = self.burstiness_score(text)
        patterns = self.detect_llm_patterns(text)
        
        # Combine scores (weighted)
        ai_score = (
            0.3 * (1 - min(perplexity / 100, 1)) +  # Lower perplexity = more AI-like
            0.4 * (1 - burstiness) +  # Lower burstiness = more AI-like
            0.3 * patterns['overall_score']
        )
        
        is_ai = ai_score > 0.5
        
        # Generate explanation
        explanation = self._generate_explanation(perplexity, burstiness, patterns, ai_score)
        
        return AIDetectionResult(
            is_ai_generated=is_ai,
            confidence=ai_score if is_ai else (1 - ai_score),
            perplexity_score=perplexity,
            burstiness_score=burstiness,
            pattern_score=patterns['overall_score'],
            explanation=explanation
        )
    
    def calculate_perplexity(self, text: str) -> float:
        """
        Simplified perplexity calculation using word frequency.
        Real perplexity requires a language model, this is an approximation.
        """
        words = re.findall(r'\b\w+\b', text.lower())
        if len(words) < 10:
            return 50.0  # Default for short texts
        
        # Calculate word frequency distribution
        word_freq = Counter(words)
        total_words = len(words)
        
        # Calculate entropy
        entropy = 0
        for count in word_freq.values():
            prob = count / total_words
            entropy -= prob * np.log2(prob)
        
        # Approximate perplexity
        perplexity = 2 ** entropy
        
        return float(perplexity)
    
    def burstiness_score(self, text: str) -> float:
        """
        Calculate burstiness: variation in sentence complexity.
        Human writing tends to be more "bursty" (varied).
        AI writing tends to be more uniform.
        """
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) < 3:
            return 0.5  # Not enough data
        
        # Calculate sentence lengths
        lengths = [len(s.split()) for s in sentences]
        
        # Calculate coefficient of variation (std / mean)
        mean_length = np.mean(lengths)
        std_length = np.std(lengths)
        
        if mean_length == 0:
            return 0.0
        
        burstiness = std_length / mean_length
        
        return float(min(burstiness, 1.0))
    
    def detect_llm_patterns(self, text: str) -> Dict:
        """
        Detect patterns common in LLM-generated text.
        """
        patterns = {}
        
        # 1. Repetitive sentence starters
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if sentences:
            starters = [s.split()[0].lower() if s.split() else '' for s in sentences]
            starter_freq = Counter(starters)
            most_common_ratio = max(starter_freq.values()) / len(sentences) if sentences else 0
            patterns['repetitive_starters'] = most_common_ratio
        else:
            patterns['repetitive_starters'] = 0
        
        # 2. Overly formal language
        formal_words = ['furthermore', 'moreover', 'additionally', 'consequently', 
                       'therefore', 'thus', 'hence', 'indeed', 'notably']
        words = re.findall(r'\b\w+\b', text.lower())
        formal_count = sum(1 for w in words if w in formal_words)
        patterns['formality_score'] = formal_count / len(words) if words else 0
        
        # 3. Lack of errors (AI text is usually perfect)
        # Check for common human errors
        has_typos = bool(re.search(r'\b(teh|recieve|occured|seperate)\b', text.lower()))
        has_informal = bool(re.search(r'\b(gonna|wanna|kinda|yeah|ok)\b', text.lower()))
        patterns['has_human_errors'] = 1.0 if (has_typos or has_informal) else 0.0
        
        # 4. Uniform sentence length (AI tends to be more consistent)
        if sentences:
            lengths = [len(s.split()) for s in sentences]
            length_variance = np.std(lengths) / np.mean(lengths) if np.mean(lengths) > 0 else 0
            patterns['length_uniformity'] = 1.0 - min(length_variance, 1.0)
        else:
            patterns['length_uniformity'] = 0.5
        
        # 5. Hedging language (AI often uses hedging)
        hedging_words = ['may', 'might', 'could', 'possibly', 'perhaps', 'likely', 'probably']
        hedging_count = sum(1 for w in words if w in hedging_words)
        patterns['hedging_score'] = hedging_count / len(words) if words else 0
        
        # Overall pattern score
        patterns['overall_score'] = (
            0.2 * patterns['repetitive_starters'] +
            0.2 * patterns['formality_score'] +
            0.2 * (1 - patterns['has_human_errors']) +
            0.2 * patterns['length_uniformity'] +
            0.2 * min(patterns['hedging_score'] * 10, 1.0)
        )
        
        return patterns
    
    def _generate_explanation(self, perplexity: float, burstiness: float, 
                             patterns: Dict, ai_score: float) -> str:
        """Generate human-readable explanation of the detection."""
        explanations = []
        
        if perplexity < 30:
            explanations.append("Low perplexity suggests predictable, AI-like text")
        elif perplexity > 70:
            explanations.append("High perplexity indicates more varied, human-like vocabulary")
        
        if burstiness < 0.3:
            explanations.append("Low burstiness (uniform sentence structure) is typical of AI")
        elif burstiness > 0.6:
            explanations.append("High burstiness (varied sentence structure) suggests human writing")
        
        if patterns['has_human_errors'] == 0:
            explanations.append("No typical human errors detected")
        
        if patterns['formality_score'] > 0.02:
            explanations.append("High use of formal transition words")
        
        if patterns['length_uniformity'] > 0.7:
            explanations.append("Sentences are unusually uniform in length")
        
        if not explanations:
            explanations.append("Mixed signals - inconclusive")
        
        return "; ".join(explanations)
