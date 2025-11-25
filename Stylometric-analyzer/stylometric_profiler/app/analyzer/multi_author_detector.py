import re
import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass
from sklearn.cluster import KMeans
from app.analyzer.advanced_features import AdvancedFeatureExtractor

@dataclass
class ChangePoint:
    """Represents a detected style shift in the document."""
    position: int  # Character position
    confidence: float
    before_features: np.ndarray
    after_features: np.ndarray

@dataclass
class Segment:
    """Represents a segment of text attributed to a single author."""
    start_pos: int
    end_pos: int
    text: str
    author_id: int  # Cluster ID
    features: np.ndarray

class MultiAuthorDetector:
    """
    Detect multiple authors within a single document using:
    - Sliding window analysis
    - Change point detection
    - Clustering of segments
    """
    
    def __init__(self, window_size: int = 500, step_size: int = 250):
        """
        Args:
            window_size: Number of characters per analysis window
            step_size: Number of characters to slide the window
        """
        self.window_size = window_size
        self.step_size = step_size
        
    def detect_style_shifts(self, text: str, threshold: float = 0.3) -> List[ChangePoint]:
        """
        Detect points where writing style changes significantly.
        
        Args:
            text: Input text to analyze
            threshold: Sensitivity threshold (0-1, lower = more sensitive)
        
        Returns:
            List of detected change points
        """
        if len(text) < self.window_size * 2:
            return []  # Text too short for analysis
        
        change_points = []
        
        # Sliding window analysis
        for i in range(0, len(text) - self.window_size * 2, self.step_size):
            # Extract two consecutive windows
            window1 = text[i:i + self.window_size]
            window2 = text[i + self.window_size:i + self.window_size * 2]
            
            # Extract features for each window
            try:
                features1 = AdvancedFeatureExtractor(window1).get_feature_vector()
                features2 = AdvancedFeatureExtractor(window2).get_feature_vector()
                
                # Calculate distance between feature vectors
                distance = np.linalg.norm(features1 - features2)
                
                # Normalize distance (approximate)
                normalized_distance = min(distance / 10, 1.0)
                
                # If distance exceeds threshold, mark as change point
                if normalized_distance > threshold:
                    change_point = ChangePoint(
                        position=i + self.window_size,
                        confidence=normalized_distance,
                        before_features=features1,
                        after_features=features2
                    )
                    change_points.append(change_point)
            except:
                continue  # Skip windows with insufficient text
        
        # Merge nearby change points
        change_points = self._merge_nearby_points(change_points, min_distance=self.window_size)
        
        return change_points
    
    def segment_by_author(self, text: str, n_authors: int = None) -> List[Segment]:
        """
        Segment document into parts likely written by different authors.
        
        Args:
            text: Input text
            n_authors: Expected number of authors (if None, will be estimated)
        
        Returns:
            List of segments with author assignments
        """
        # First detect change points
        change_points = self.detect_style_shifts(text, threshold=0.25)
        
        # Create segments based on change points
        segments = []
        positions = [0] + [cp.position for cp in change_points] + [len(text)]
        
        for i in range(len(positions) - 1):
            start = positions[i]
            end = positions[i + 1]
            segment_text = text[start:end]
            
            if len(segment_text.strip()) > 50:  # Minimum segment length
                try:
                    features = AdvancedFeatureExtractor(segment_text).get_feature_vector()
                    segment = Segment(
                        start_pos=start,
                        end_pos=end,
                        text=segment_text,
                        author_id=-1,  # Will be assigned by clustering
                        features=features
                    )
                    segments.append(segment)
                except:
                    continue
        
        # Cluster segments to identify distinct authors
        if segments:
            segments = self.cluster_segments(segments, n_authors)
        
        return segments
    
    def cluster_segments(self, segments: List[Segment], n_clusters: int = None) -> List[Segment]:
        """
        Cluster segments to identify distinct authors.
        """
        if len(segments) < 2:
            if segments:
                segments[0].author_id = 0
            return segments
        
        # Extract feature matrix
        X = np.array([s.features for s in segments])
        
        # Estimate number of clusters if not provided
        if n_clusters is None:
            # Use elbow method (simplified)
            n_clusters = min(3, len(segments))  # Default to 2-3 authors
        
        # Perform clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X)
        
        # Assign cluster labels to segments
        for i, segment in enumerate(segments):
            segment.author_id = int(labels[i])
        
        return segments
    
    def _merge_nearby_points(self, change_points: List[ChangePoint], 
                            min_distance: int) -> List[ChangePoint]:
        """
        Merge change points that are too close together.
        """
        if not change_points:
            return []
        
        # Sort by position
        sorted_points = sorted(change_points, key=lambda cp: cp.position)
        
        merged = [sorted_points[0]]
        
        for cp in sorted_points[1:]:
            if cp.position - merged[-1].position > min_distance:
                merged.append(cp)
            else:
                # Keep the one with higher confidence
                if cp.confidence > merged[-1].confidence:
                    merged[-1] = cp
        
        return merged
    
    def visualize_authorship(self, text: str, segments: List[Segment]) -> Dict:
        """
        Generate data for visualizing authorship distribution.
        Returns data suitable for plotting.
        """
        # Create a character-level authorship map
        author_map = np.zeros(len(text), dtype=int)
        
        for segment in segments:
            author_map[segment.start_pos:segment.end_pos] = segment.author_id
        
        # Calculate statistics
        author_stats = {}
        for segment in segments:
            author_id = segment.author_id
            if author_id not in author_stats:
                author_stats[author_id] = {
                    'char_count': 0,
                    'segment_count': 0,
                    'positions': []
                }
            
            author_stats[author_id]['char_count'] += len(segment.text)
            author_stats[author_id]['segment_count'] += 1
            author_stats[author_id]['positions'].append((segment.start_pos, segment.end_pos))
        
        # Calculate percentages
        total_chars = len(text)
        for author_id in author_stats:
            author_stats[author_id]['percentage'] = (
                author_stats[author_id]['char_count'] / total_chars * 100
            )
        
        # Prepare data for charts
        authors = [f"Author {aid}" for aid in sorted(author_stats.keys())]
        proportions = [author_stats[aid]['percentage'] for aid in sorted(author_stats.keys())]
        
        return {
            'author_map': author_map.tolist(),
            'author_stats': author_stats,
            'n_authors': len(author_stats),
            'authors': authors,  # For chart labels
            'proportions': proportions,  # For chart data
            'segments': [
                {
                    'start': s.start_pos,
                    'end': s.end_pos,
                    'author': s.author_id,
                    'preview': s.text[:100] + '...' if len(s.text) > 100 else s.text
                }
                for s in segments
            ]
        }
