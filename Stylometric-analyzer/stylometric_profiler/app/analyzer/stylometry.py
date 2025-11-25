import textstat
import re
from collections import Counter
import math

class StylometryAnalyzer:
    def __init__(self, text: str):
        self.text = text
        self.metrics = {}

    def analyze(self) -> dict:
        self.metrics['flesch_reading_ease'] = textstat.flesch_reading_ease(self.text)
        self.metrics['smog_index'] = textstat.smog_index(self.text)
        self.metrics['flesch_kincaid_grade'] = textstat.flesch_kincaid_grade(self.text)
        self.metrics['sentence_count'] = textstat.sentence_count(self.text)
        self.metrics['lexicon_count'] = textstat.lexicon_count(self.text)
        
        # Derived metrics
        words = self._tokenize(self.text)
        self.metrics['word_count'] = len(words)
        if self.metrics['sentence_count'] > 0:
            self.metrics['avg_sentence_length'] = len(words) / self.metrics['sentence_count']
        else:
            self.metrics['avg_sentence_length'] = 0
            
        self.metrics['ttr'] = self._type_token_ratio(words)
        self.metrics['hapax_legomena'] = self._hapax_legomena(words)
        
        return self.metrics

    def _tokenize(self, text):
        # Simple regex tokenizer as fallback if NLTK fails
        return re.findall(r'\b\w+\b', text.lower())

    def _type_token_ratio(self, words):
        if not words:
            return 0
        return len(set(words)) / len(words)

    def _hapax_legomena(self, words):
        # Ratio of words appearing exactly once
        if not words:
            return 0
        counts = Counter(words)
        unique_once = sum(1 for word, count in counts.items() if count == 1)
        return unique_once / len(words)
