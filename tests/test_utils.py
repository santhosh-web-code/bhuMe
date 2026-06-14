"""
Test utilities for boundary correction.
"""

import json
from pathlib import Path
import geopandas as gpd
from shapely.geometry import shape


def validate_predictions(predictions_file: str, ground_truth_file: str = None):
    """
    Validate predictions against ground truth if available.
    
    Args:
        predictions_file: Path to predictions.geojson
        ground_truth_file: Path to example_truths.geojson (optional)
    
    Returns:
        dict: Validation results
    """
    try:
        predictions = gpd.read_file(predictions_file)
        
        results = {
            "total_predictions": len(predictions),
            "corrected": len(predictions[predictions['status'] == 'corrected']),
            "flagged": len(predictions[predictions['status'] == 'flagged']),
        }
        
        if ground_truth_file:
            truth = gpd.read_file(ground_truth_file)
            
            # Calculate statistics
            iou_scores = []
            for _, pred in predictions.iterrows():
                best_iou = 0
                for _, true in truth.iterrows():
                    intersection = pred.geometry.intersection(true.geometry).area
                    union = pred.geometry.union(true.geometry).area
                    
                    if union > 0:
                        iou = intersection / union
                        best_iou = max(best_iou, iou)
                
                iou_scores.append(best_iou)
            
            results["mean_iou"] = sum(iou_scores) / len(iou_scores) if iou_scores else 0
            results["median_iou"] = sorted(iou_scores)[len(iou_scores)//2] if iou_scores else 0
        
        return results
    except Exception as e:
        print(f"Error validating: {e}")
        return {}


def print_confidence_histogram(predictions_file: str):
    """
    Print histogram of confidence scores.
    
    Args:
        predictions_file: Path to predictions.geojson
    """
    try:
        with open(predictions_file) as f:
            data = json.load(f)
        
        confidences = [f['properties']['confidence'] for f in data['features']]
        
        # Create histogram
        bins = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        counts = [0] * len(bins)
        
        for conf in confidences:
            for i in range(len(bins) - 1):
                if bins[i] <= conf < bins[i+1]:
                    counts[i] += 1
                    break
            else:
                if conf >= bins[-1]:
                    counts[-1] += 1
        
        print("\nConfidence Score Histogram:")
        print("=" * 40)
        for i in range(len(bins) - 1):
            pct = counts[i] / len(confidences) * 100 if confidences else 0
            bar = "█" * int(pct / 2)
            print(f"[{bins[i]:.1f}-{bins[i+1]:.1f}]: {bar} {pct:.1f}%")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_utils.py <predictions_file> [ground_truth_file]")
        sys.exit(1)
    
    pred_file = sys.argv[1]
    truth_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    results = validate_predictions(pred_file, truth_file)
    print(json.dumps(results, indent=2))
    
    print_confidence_histogram(pred_file)
