import re
from collections import Counter, defaultdict
from typing import Dict, List, Tuple
import numpy as np
from itertools import islice

class AdvancedFeatureExtractor:
    """
    Advanced stylometric feature extraction for authorship analysis.
    """
    
    def __init__(self, text: str):
        self.text = text
        self.words = self._tokenize_words(text)
        self.sentences = self._tokenize_sentences(text)
        
    def _tokenize_words(self, text: str) -> List[str]:
        """Tokenize text into words."""
        return re.findall(r'\b\w+\b', text.lower())
    
    def _tokenize_sentences(self, text: str) -> List[str]:
        """Simple sentence tokenization."""
        return re.split(r'[.!?]+', text)
    
    def extract_all_features(self) -> Dict:
        """Extract all advanced features."""
        return {
            'ngrams': self.extract_ngrams(),
            'punctuation': self.extract_punctuation_patterns(),
            'lexical': self.extract_lexical_diversity(),
            'syntactic': self.extract_syntactic_features(),
            'errors': self.extract_error_patterns()
        }
    
    def extract_ngrams(self, n_range=(1, 4)) -> Dict:
        """
        Extract character and word n-grams.
        Returns frequency distributions for different n-gram sizes.
        """
        char_ngrams = {}
        word_ngrams = {}
        
        # Character n-grams
        text_clean = re.sub(r'\s+', ' ', self.text.lower())
        for n in range(n_range[0], n_range[1] + 1):
            ngrams = [text_clean[i:i+n] for i in range(len(text_clean) - n + 1)]
            char_ngrams[f'{n}gram'] = dict(Counter(ngrams).most_common(20))
        
        # Word n-grams
        for n in range(n_range[0], min(n_range[1], 4) + 1):
            ngrams = [' '.join(self.words[i:i+n]) for i in range(len(self.words) - n + 1)]
            word_ngrams[f'{n}gram'] = dict(Counter(ngrams).most_common(20))
        
        return {
            'character_ngrams': char_ngrams,
            'word_ngrams': word_ngrams
        }
    
    def extract_punctuation_patterns(self) -> Dict:
        """
        Analyze punctuation usage patterns.
        """
        punctuation = re.findall(r'[.,!?;:\-—()"\']', self.text)
        
        # Count each punctuation mark
        punct_freq = Counter(punctuation)
        
        # Punctuation density
        total_chars = len(self.text)
        punct_density = len(punctuation) / total_chars if total_chars > 0 else 0
        
        # Sentence ending patterns
        sentence_endings = re.findall(r'[.!?]+', self.text)
        ending_patterns = Counter(sentence_endings)
        
        # Comma usage
        comma_count = punct_freq.get(',', 0)
        word_count = len(self.words)
        comma_per_word = comma_count / word_count if word_count > 0 else 0
        
        return {
            'frequency': dict(punct_freq),
            'density': punct_density,
            'sentence_endings': dict(ending_patterns),
            'comma_per_word': comma_per_word,
            'total_punctuation': len(punctuation)
        }
    
    def extract_lexical_diversity(self) -> Dict:
        """
        Calculate various lexical diversity metrics.
        """
        if not self.words:
            return {}
        
        word_freq = Counter(self.words)
        unique_words = len(word_freq)
        total_words = len(self.words)
        
        # Type-Token Ratio (TTR)
        ttr = unique_words / total_words if total_words > 0 else 0
        
        # Hapax Legomena (words appearing once)
        hapax = sum(1 for count in word_freq.values() if count == 1)
        hapax_ratio = hapax / total_words if total_words > 0 else 0
        
        # Dis Legomena (words appearing twice)
        dis = sum(1 for count in word_freq.values() if count == 2)
        dis_ratio = dis / total_words if total_words > 0 else 0
        
        # Yule's K (vocabulary richness)
        if total_words > 0:
            freq_spectrum = Counter(word_freq.values())
            M1 = total_words
            M2 = sum(freq * (count ** 2) for count, freq in freq_spectrum.items())
            yules_k = 10000 * (M2 - M1) / (M1 ** 2) if M1 > 0 else 0
        else:
            yules_k = 0
        
        # Average word length
        avg_word_length = np.mean([len(w) for w in self.words]) if self.words else 0
        
        return {
            'ttr': ttr,
            'hapax_legomena': hapax_ratio,
            'dis_legomena': dis_ratio,
            'yules_k': yules_k,
            'unique_words': unique_words,
            'total_words': total_words,
            'avg_word_length': float(avg_word_length)
        }
    
    def extract_syntactic_features(self) -> Dict:
        """
        Extract syntactic patterns (simplified without full POS tagging).
        """
        # Sentence length statistics
        sentence_lengths = [len(s.split()) for s in self.sentences if s.strip()]
        
        if sentence_lengths:
            avg_sentence_length = np.mean(sentence_lengths)
            std_sentence_length = np.std(sentence_lengths)
            max_sentence_length = max(sentence_lengths)
            min_sentence_length = min(sentence_lengths)
        else:
            avg_sentence_length = std_sentence_length = max_sentence_length = min_sentence_length = 0
        
        # Function word usage (common function words)
        function_words = ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                         'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be']
        
        function_word_freq = {word: self.words.count(word) for word in function_words}
        total_function_words = sum(function_word_freq.values())
        function_word_ratio = total_function_words / len(self.words) if self.words else 0
        
        return {
            'avg_sentence_length': float(avg_sentence_length),
            'std_sentence_length': float(std_sentence_length),
            'max_sentence_length': int(max_sentence_length),
            'min_sentence_length': int(min_sentence_length),
            'sentence_count': len([s for s in self.sentences if s.strip()]),
            'function_word_ratio': function_word_ratio,
            'function_word_freq': function_word_freq
        }
    
    def extract_error_patterns(self) -> Dict:
        """
        Detect potential errors and inconsistencies.
        """
        # Capitalization patterns
        words_with_caps = [w for w in re.findall(r'\b\w+\b', self.text) if w[0].isupper()]
        cap_ratio = len(words_with_caps) / len(self.words) if self.words else 0
        
        # All caps words (potential shouting or emphasis)
        all_caps = [w for w in re.findall(r'\b\w+\b', self.text) if w.isupper() and len(w) > 1]
        all_caps_ratio = len(all_caps) / len(self.words) if self.words else 0
        
        # Repeated punctuation (e.g., "!!!", "???")
        repeated_punct = len(re.findall(r'([!?.])\1+', self.text))
        
        # Multiple spaces
        multiple_spaces = len(re.findall(r'  +', self.text))
        
        return {
            'capitalization_ratio': cap_ratio,
            'all_caps_ratio': all_caps_ratio,
            'repeated_punctuation': repeated_punct,
            'multiple_spaces': multiple_spaces
        }
    
    def get_feature_vector(self) -> np.ndarray:
        """
        Convert features to a numerical vector for ML algorithms.
        Returns a flattened feature vector.
        """
        features = self.extract_all_features()
        
        # Extract numerical features
        vector = [
            features['lexical']['ttr'],
            features['lexical']['hapax_legomena'],
            features['lexical']['yules_k'],
            features['lexical']['avg_word_length'],
            features['syntactic']['avg_sentence_length'],
            features['syntactic']['std_sentence_length'],
            features['syntactic']['function_word_ratio'],
            features['punctuation']['density'],
            features['punctuation']['comma_per_word'],
            features['errors']['capitalization_ratio'],
            features['errors']['all_caps_ratio'],
        ]
        
        return np.array(vector)
