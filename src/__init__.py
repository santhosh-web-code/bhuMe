"""
BhuMe Boundary Correction Package
"""

__version__ = "1.0.0"
__author__ = "BhuMe Correction Team"

from .processor import VillageProcessor, process_multiple_villages
from .boundary_detector import extract_boundary_region, find_strong_edges
from .shift_calculator import compute_geometric_shift
from .geometry_corrector import apply_correction, write_predictions_geojson

__all__ = [
    'VillageProcessor',
    'process_multiple_villages',
    'extract_boundary_region',
    'find_strong_edges',
    'compute_geometric_shift',
    'apply_correction',
    'write_predictions_geojson',
]
