"""
Geometry correction and output utilities.
"""

import json
from shapely.affinity import translate
from shapely.geometry import mapping
import geopandas as gpd
from pathlib import Path
import warnings

warnings.filterwarnings('ignore')


def apply_correction(geometry, dx, dy):
    """
    Apply shift correction to geometry.
    
    Args:
        geometry: Shapely geometry
        dx: X offset in meters
        dy: Y offset in meters
    
    Returns:
        Corrected geometry
    """
    try:
        # Convert meters to degrees (approximate)
        # 1 degree ~= 111 km at equator
        dx_deg = dx / 111000
        dy_deg = dy / 111000
        
        corrected = translate(geometry, xoff=dx_deg, yoff=dy_deg)
        return corrected
    except Exception as e:
        print(f"Error applying correction: {e}")
        return geometry


def create_feature(plot_row, corrected_geom, status, confidence, shift_vector, method_note):
    """
    Create a GeoJSON feature with correction metadata.
    
    Args:
        plot_row: Original plot row
        corrected_geom: Corrected geometry
        status: 'corrected' or 'flagged'
        confidence: Confidence score (0-1)
        shift_vector: (dx, dy) tuple in meters
        method_note: Description of method used
    
    Returns:
        GeoJSON feature dict
    """
    try:
        dx, dy = shift_vector
        
        properties = {
            "plot_id": str(plot_row.get("id", plot_row.get("plot_id", "unknown"))),
            "original_geometry": mapping(plot_row.geometry),
            "status": status,
            "confidence": round(confidence, 4),
            "shift_meters": {
                "dx": round(dx, 2),
                "dy": round(dy, 2),
                "magnitude": round((dx**2 + dy**2)**0.5, 2)
            },
            "method": method_note,
        }
        
        # Preserve original properties
        for key in plot_row.index:
            if key != "geometry" and key not in properties:
                try:
                    properties[f"original_{key}"] = str(plot_row[key])
                except:
                    pass
        
        feature = {
            "type": "Feature",
            "properties": properties,
            "geometry": mapping(corrected_geom)
        }
        
        return feature
    except Exception as e:
        print(f"Error creating feature: {e}")
        return None


def write_predictions_geojson(features, output_path):
    """
    Write features to predictions.geojson.
    
    Args:
        features: List of GeoJSON features
        output_path: Path to output file
    
    Returns:
        bool: True if successful
    """
    try:
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(geojson, f, indent=2)
        
        print(f"✓ Written {len(features)} features to {output_path}")
        return True
    except Exception as e:
        print(f"Error writing GeoJSON: {e}")
        return False


def write_summary_stats(features, output_path):
    """
    Write summary statistics about corrections.
    
    Args:
        features: List of GeoJSON features
        output_path: Path to stats file
    
    Returns:
        dict: Statistics summary
    """
    try:
        corrected_count = sum(1 for f in features if f["properties"]["status"] == "corrected")
        flagged_count = sum(1 for f in features if f["properties"]["status"] == "flagged")
        
        confidences = [f["properties"]["confidence"] for f in features]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        shifts = [f["properties"]["shift_meters"]["magnitude"] for f in features]
        avg_shift = sum(shifts) / len(shifts) if shifts else 0
        
        stats = {
            "total_plots": len(features),
            "corrected": corrected_count,
            "flagged": flagged_count,
            "correction_rate": round(corrected_count / len(features), 3) if features else 0,
            "average_confidence": round(avg_confidence, 4),
            "average_shift_meters": round(avg_shift, 2),
            "min_confidence": round(min(confidences), 4) if confidences else 0,
            "max_confidence": round(max(confidences), 4) if confidences else 0,
        }
        
        # Write stats
        with open(output_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n📊 Summary Statistics:")
        print(f"   Total plots: {stats['total_plots']}")
        print(f"   Corrected: {stats['corrected']} ({stats['correction_rate']*100:.1f}%)")
        print(f"   Flagged: {stats['flagged']}")
        print(f"   Avg confidence: {stats['average_confidence']:.3f}")
        print(f"   Avg shift: {stats['average_shift_meters']:.1f}m")
        
        return stats
    except Exception as e:
        print(f"Error writing stats: {e}")
        return {}


def validate_output(features, min_features=1):
    """
    Validate output GeoJSON.
    
    Args:
        features: List of features
        min_features: Minimum expected features
    
    Returns:
        bool: True if valid
    """
    if not features or len(features) < min_features:
        print(f"❌ Validation failed: Expected at least {min_features} features, got {len(features)}")
        return False
    
    for i, feature in enumerate(features):
        if not isinstance(feature, dict):
            print(f"❌ Feature {i} is not a dict")
            return False
        
        if "type" not in feature or feature["type"] != "Feature":
            print(f"❌ Feature {i} missing 'type': 'Feature'")
            return False
        
        if "geometry" not in feature or "properties" not in feature:
            print(f"❌ Feature {i} missing geometry or properties")
            return False
        
        props = feature["properties"]
        if "status" not in props or props["status"] not in ["corrected", "flagged"]:
            print(f"❌ Feature {i} has invalid status: {props.get('status')}")
            return False
    
    print(f"✓ Validation passed: {len(features)} valid features")
    return True
