"""
Test suite for boundary correction modules.
"""

import unittest
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from boundary_detector import find_strong_edges, enhance_boundaries
from geometry_corrector import validate_output, create_feature


class TestBoundaryDetector(unittest.TestCase):
    """Tests for boundary detection."""
    
    def test_find_strong_edges_basic(self):
        """Test edge finding with simple data."""
        data = np.array([
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
        ], dtype=float)
        
        edges = find_strong_edges(data, percentile=50)
        
        self.assertIsNotNone(edges)
        self.assertEqual(edges.shape, data.shape)
        self.assertTrue(edges.sum() > 0)
    
    def test_find_strong_edges_empty(self):
        """Test with empty data."""
        data = np.zeros((5, 5), dtype=float)
        edges = find_strong_edges(data)
        
        self.assertIsNone(edges)
    
    def test_enhance_boundaries(self):
        """Test boundary enhancement."""
        data = np.random.rand(10, 10)
        enhanced = enhance_boundaries(data)
        
        self.assertEqual(enhanced.shape, data.shape)
        self.assertIsNotNone(enhanced)


class TestGeometryCorrector(unittest.TestCase):
    """Tests for geometry correction."""
    
    def test_validate_output_empty(self):
        """Test validation with empty features."""
        result = validate_output([], min_features=1)
        self.assertFalse(result)
    
    def test_validate_output_valid(self):
        """Test validation with valid features."""
        features = [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [0, 0]},
                "properties": {"status": "corrected"}
            }
        ]
        
        result = validate_output(features, min_features=1)
        self.assertTrue(result)


if __name__ == "__main__":
    unittest.main()
