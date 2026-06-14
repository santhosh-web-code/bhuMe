"""
BhuMe Boundary Correction - Main Processing Module
"""

import json
from pathlib import Path
from typing import Tuple, Optional, Dict, List

import geopandas as gpd
import rasterio
import numpy as np
from shapely.geometry import shape, mapping
from tqdm import tqdm
import warnings

from .boundary_detector import (
    extract_boundary_region,
    find_strong_edges,
    compute_edge_center,
    analyze_plot_boundary,
    enhance_boundaries
)
from .shift_calculator import compute_geometric_shift
from .geometry_corrector import (
    apply_correction,
    create_feature,
    write_predictions_geojson,
    write_summary_stats,
    validate_output
)

warnings.filterwarnings('ignore')


class VillageProcessor:
    """Process a single village dataset."""
    
    def __init__(self, village_dir: str, verbose: bool = True):
        """
        Initialize village processor.
        
        Args:
            village_dir: Path to village data directory
            verbose: Enable verbose output
        """
        self.village_dir = Path(village_dir)
        self.verbose = verbose
        
        self.plots = None
        self.imagery = None
        self.boundaries = None
        self.ground_truth = None
        
    def load_data(self) -> bool:
        """
        Load village data files.
        
        Returns:
            bool: True if all data loaded successfully
        """
        try:
            input_file = self.village_dir / "input.geojson"
            imagery_file = self.village_dir / "imagery.tif"
            boundaries_file = self.village_dir / "boundaries.tif"
            
            if not input_file.exists():
                raise FileNotFoundError(f"Missing: {input_file}")
            if not imagery_file.exists():
                raise FileNotFoundError(f"Missing: {imagery_file}")
            if not boundaries_file.exists():
                raise FileNotFoundError(f"Missing: {boundaries_file}")
            
            # Load plots
            self.plots = gpd.read_file(input_file)
            if self.verbose:
                print(f"✓ Loaded {len(self.plots)} plots from {input_file.name}")
            
            # Load rasters
            self.imagery = rasterio.open(imagery_file)
            self.boundaries = rasterio.open(boundaries_file)
            if self.verbose:
                print(f"✓ Loaded imagery: {self.imagery.shape}")
                print(f"✓ Loaded boundaries: {self.boundaries.shape}")
            
            # Try to load ground truth if available
            truth_file = self.village_dir / "example_truths.geojson"
            if truth_file.exists():
                self.ground_truth = gpd.read_file(truth_file)
                if self.verbose:
                    print(f"✓ Loaded {len(self.ground_truth)} ground truth samples")
            
            return True
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return False
    
    def compute_shift(self, plot_row) -> Tuple[float, float, float, Dict]:
        """
        Compute shift for a single plot.
        
        Args:
            plot_row: Row from plots GeoDataFrame
        
        Returns:
            tuple: (dx, dy, confidence, details_dict)
        """
        try:
            geometry = plot_row.geometry
            
            # Extract boundary region
            boundary_data, window, transform = extract_boundary_region(
                self.boundaries, geometry
            )
            
            if boundary_data is None:
                return 0, 0, 0.0, {"error": "Failed to extract boundary region"}
            
            # Enhance boundary signal
            enhanced_boundaries = enhance_boundaries(boundary_data)
            
            # Find strong edges
            strong_edges = find_strong_edges(enhanced_boundaries, percentile=70)
            
            if strong_edges is None or strong_edges.sum() == 0:
                return 0, 0, 0.1, {"error": "No strong edges found"}
            
            # Compute edge center
            edge_center = compute_edge_center(strong_edges, enhanced_boundaries)
            
            # Calculate shift
            dx, dy, confidence = compute_geometric_shift(
                geometry, enhanced_boundaries, self.boundaries
            )
            
            # Analyze plot boundary alignment
            alignment = analyze_plot_boundary(
                np.ones_like(boundary_data), enhanced_boundaries
            )
            
            # Adjust confidence based on alignment
            confidence = confidence * (0.5 + 0.5 * alignment)
            
            details = {
                "edge_count": int(strong_edges.sum()),
                "alignment_score": float(alignment),
                "boundary_intensity_mean": float(np.mean(enhanced_boundaries))
            }
            
            return dx, dy, confidence, details
        except Exception as e:
            print(f"  ⚠ Error processing plot: {e}")
            return 0, 0, 0.0, {"error": str(e)}
    
    def process(self) -> Optional[List[Dict]]:
        """
        Process all plots in village.
        
        Returns:
            list: GeoJSON features
        """
        if not self.load_data():
            return None
        
        features = []
        
        if self.verbose:
            iterator = tqdm(
                self.plots.iterrows(),
                total=len(self.plots),
                desc="Processing plots"
            )
        else:
            iterator = self.plots.iterrows()
        
        for idx, row in iterator:
            # Compute shift
            dx, dy, confidence, details = self.compute_shift(row)
            
            # Determine status
            if confidence > 0.4:
                status = "corrected"
                corrected_geom = apply_correction(row.geometry, dx, dy)
            else:
                status = "flagged"
                corrected_geom = row.geometry
            
            # Create feature
            method_note = f"boundary-match method | shift=({dx:.1f}m, {dy:.1f}m)"
            
            feature = create_feature(
                row,
                corrected_geom,
                status,
                confidence,
                (dx, dy),
                method_note
            )
            
            if feature:
                features.append(feature)
        
        return features
    
    def cleanup(self):
        """Close open files."""
        if self.imagery:
            self.imagery.close()
        if self.boundaries:
            self.boundaries.close()


def process_multiple_villages(
    village_dirs: List[str],
    output_dir: str = "output",
    verbose: bool = True
) -> Dict[str, str]:
    """
    Process multiple villages.
    
    Args:
        village_dirs: List of village directory paths
        output_dir: Output directory for results
        verbose: Enable verbose output
    
    Returns:
        dict: Mapping of village names to output files
    """
    results = {}
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    for village_dir in village_dirs:
        village_path = Path(village_dir)
        village_name = village_path.name
        
        if verbose:
            print(f"\n🏘️  Processing {village_name}...")
        
        processor = VillageProcessor(village_dir, verbose=verbose)
        features = processor.process()
        processor.cleanup()
        
        if features:
            # Write predictions
            predictions_file = output_path / f"{village_name}_predictions.geojson"
            write_predictions_geojson(features, predictions_file)
            
            # Write stats
            stats_file = output_path / f"{village_name}_stats.json"
            write_summary_stats(features, stats_file)
            
            results[village_name] = str(predictions_file)
        else:
            print(f"❌ Failed to process {village_name}")
    
    return results
