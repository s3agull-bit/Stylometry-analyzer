import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from app.analyzer.advanced_features import AdvancedFeatureExtractor

@dataclass
class AuthorSample:
    """Represents a known writing sample from an author."""
    author_name: str
    text: str
    features: np.ndarray = None

@dataclass
class AuthorshipResult:
    """Result of authorship attribution analysis."""
    predicted_author: str
    confidence: float
    probabilities: Dict[str, float]
    method: str
    feature_importance: Dict[str, float] = None

class AuthorshipAttributor:
    """
    Authorship attribution using multiple methods:
    - Burrows' Delta (distance-based)
    - Bayesian framework
    - SVM classification (when sufficient samples available)
    """
    
    def __init__(self):
        self.known_samples: List[AuthorSample] = []
        self.scaler = StandardScaler()
        self.svm_model = None
        self.is_trained = False
        
    def add_known_sample(self, author_name: str, text: str):
        """Add a known writing sample for an author."""
        extractor = AdvancedFeatureExtractor(text)
        features = extractor.get_feature_vector()
        
        sample = AuthorSample(
            author_name=author_name,
            text=text,
            features=features
        )
        self.known_samples.append(sample)
        
    def train(self, samples: List[AuthorSample] = None):
        """Train the attribution model on known samples."""
        if samples:
            self.known_samples = samples
            
        if len(self.known_samples) < 2:
            raise ValueError("Need at least 2 known samples to train")
        
        # Extract features and labels
        X = np.array([s.features for s in self.known_samples])
        y = [s.author_name for s in self.known_samples]
        
        # Normalize features
        self.scaler.fit(X)
        X_scaled = self.scaler.transform(X)
        
        # Train SVM if we have enough samples
        if len(self.known_samples) >= 5:
            self.svm_model = SVC(kernel='rbf', probability=True, random_state=42)
            self.svm_model.fit(X_scaled, y)
        
        self.is_trained = True
        
    def predict(self, unknown_text: str) -> AuthorshipResult:
        """
        Predict the author of unknown text using ensemble of methods.
        """
        if not self.is_trained:
            self.train()
        
        # Extract features from unknown text
        extractor = AdvancedFeatureExtractor(unknown_text)
        unknown_features = extractor.get_feature_vector()
        
        # Get predictions from multiple methods
        delta_result = self._burrows_delta(unknown_features)
        bayesian_result = self._bayesian_attribution(unknown_features)
        
        # Combine results (weighted average)
        combined_probs = {}
        for author in delta_result['probabilities'].keys():
            combined_probs[author] = (
                0.4 * delta_result['probabilities'][author] +
                0.6 * bayesian_result['probabilities'][author]
            )
        
        # Get best prediction
        predicted_author = max(combined_probs, key=combined_probs.get)
        confidence = combined_probs[predicted_author]
        
        return AuthorshipResult(
            predicted_author=predicted_author,
            confidence=confidence,
            probabilities=combined_probs,
            method="Ensemble (Burrows' Delta + Bayesian)"
        )
    
    def _burrows_delta(self, unknown_features: np.ndarray) -> Dict:
        """
        Burrows' Delta: distance-based attribution method.
        Lower delta = more similar to author's style.
        """
        if not self.known_samples:
            return {'probabilities': {}}
        
        # Calculate distances to each author
        distances = {}
        author_groups = {}
        
        # Group samples by author
        for sample in self.known_samples:
            if sample.author_name not in author_groups:
                author_groups[sample.author_name] = []
            author_groups[sample.author_name].append(sample.features)
        
        # Calculate mean features for each author
        for author, features_list in author_groups.items():
            mean_features = np.mean(features_list, axis=0)
            # Euclidean distance
            distance = np.linalg.norm(unknown_features - mean_features)
            distances[author] = distance
        
        # Convert distances to probabilities (inverse distance)
        total_inv_dist = sum(1 / (d + 1e-10) for d in distances.values())
        probabilities = {
            author: (1 / (dist + 1e-10)) / total_inv_dist
            for author, dist in distances.items()
        }
        
        return {
            'probabilities': probabilities,
            'distances': distances
        }
    
    def _bayesian_attribution(self, unknown_features: np.ndarray) -> Dict:
        """
        Bayesian framework for authorship attribution.
        P(Author|Text) ∝ P(Text|Author) * P(Author)
        """
        if not self.known_samples:
            return {'probabilities': {}}
        
        # Group samples by author
        author_groups = {}
        for sample in self.known_samples:
            if sample.author_name not in author_groups:
                author_groups[sample.author_name] = []
            author_groups[sample.author_name].append(sample.features)
        
        # Prior probabilities (uniform for now)
        n_authors = len(author_groups)
        prior = 1.0 / n_authors
        
        # Calculate likelihoods
        likelihoods = {}
        for author, features_list in author_groups.items():
            # Estimate likelihood using Gaussian assumption
            mean = np.mean(features_list, axis=0)
            std = np.std(features_list, axis=0) + 1e-10  # Avoid division by zero
            
            # Calculate probability density
            diff = unknown_features - mean
            exponent = -0.5 * np.sum((diff / std) ** 2)
            likelihood = np.exp(exponent)
            
            likelihoods[author] = likelihood
        
        # Calculate posterior probabilities
        total = sum(likelihoods.values())
        posteriors = {
            author: (likelihood * prior) / (total + 1e-10)
            for author, likelihood in likelihoods.items()
        }
        
        return {'probabilities': posteriors}
    
    def compare_samples(self, text1: str, text2: str) -> float:
        """
        Compare two text samples for stylistic similarity.
        Returns similarity score (0-1, higher = more similar).
        """
        extractor1 = AdvancedFeatureExtractor(text1)
        extractor2 = AdvancedFeatureExtractor(text2)
        
        features1 = extractor1.get_feature_vector().reshape(1, -1)
        features2 = extractor2.get_feature_vector().reshape(1, -1)
        
        # Cosine similarity
        similarity = cosine_similarity(features1, features2)[0][0]
        
        # Convert to 0-1 range (cosine is -1 to 1)
        similarity_score = (similarity + 1) / 2
        
        return float(similarity_score)
