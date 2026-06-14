"""
Shift calculation utilities for plot correction.
"""

import numpy as np
from scipy.ndimage import center_of_mass, distance_transform_edt
from shapely.geometry import shape, mapping, box
from shapely.affinity import translate
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_bounds
import warnings

warnings.filterwarnings('ignore')


def geometry_to_raster(geom, bounds, resolution=0.00001):
    """
    Convert shapely geometry to raster for analysis.
    
    Args:
        geom: Shapely geometry
        bounds: (minx, miny, maxx, maxy) bounds
        resolution: Pixel resolution in degrees
    
    Returns:
        tuple: (raster_array, transform)
    """
    try:
        minx, miny, maxx, maxy = bounds
        
        # Calculate dimensions
        width = int((maxx - minx) / resolution) + 1
        height = int((maxy - miny) / resolution) + 1
        
        # Create transform
        transform = from_bounds(minx, miny, maxx, maxy, width, height)
        
        # Rasterize geometry
        raster = rasterize(
            [(geom, 1)],
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8
        )
        
        return raster, transform
    except Exception as e:
        print(f"Error converting geometry to raster: {e}")
        return None, None


def calculate_pixel_offset(source_raster, target_data, max_offset=20):
    """
    Calculate pixel offset between two rasters using cross-correlation.
    
    Args:
        source_raster: Binary array of plot position
        target_data: Intensity array of field boundaries
        max_offset: Maximum search offset in pixels
    
    Returns:
        tuple: (best_dy, best_dx, correlation_score)
    """
    try:
        if source_raster is None or target_data is None:
            return 0, 0, 0.0
        
        # Pad source for shift operations
        padded = np.pad(source_raster, max_offset, mode='constant', constant_values=0)
        
        best_corr = 0
        best_dy, best_dx = 0, 0
        
        # Search for best alignment
        for dy in range(-max_offset, max_offset + 1):
            for dx in range(-max_offset, max_offset + 1):
                # Extract region
                y1 = max_offset + dy
                x1 = max_offset + dx
                y2 = y1 + target_data.shape[0]
                x2 = x1 + target_data.shape[1]
                
                region = padded[y1:y2, x1:x2]
                
                if region.shape != target_data.shape:
                    continue
                
                # Compute correlation
                corr = np.sum(region * (target_data > np.percentile(target_data, 50)))
                
                if corr > best_corr:
                    best_corr = corr
                    best_dy = dy
                    best_dx = dx
        
        # Normalize score
        score = best_corr / (np.sum(source_raster) + 1e-8)
        
        return best_dy, best_dx, float(score)
    except Exception as e:
        print(f"Error calculating pixel offset: {e}")
        return 0, 0, 0.0


def compute_geometric_shift(plot_geom, boundary_data, boundaries_raster, resolution=10):
    """
    Compute shift vector for a plot based on boundary alignment.
    
    Args:
        plot_geom: Shapely geometry of plot
        boundary_data: 2D array of field boundaries
        boundaries_raster: Open rasterio dataset
        resolution: Meter resolution for conversion
    
    Returns:
        tuple: (dx_meters, dy_meters, confidence_score)
    """
    try:
        if boundary_data is None or boundary_data.size == 0:
            return 0, 0, 0.0
        
        # Get bounds for rasterization
        minx, miny, maxx, maxy = plot_geom.bounds
        buffer = 0.0005
        bounds = (minx - buffer, miny - buffer, maxx + buffer, maxy + buffer)
        
        # Convert plot to raster
        plot_raster, _ = geometry_to_raster(plot_geom, bounds)
        
        if plot_raster is None:
            return 0, 0, 0.0
        
        # Ensure shapes match
        if plot_raster.shape != boundary_data.shape:
            # Resize boundary data
            h, w = plot_raster.shape
            boundary_data = boundary_data[:h, :w]
        
        # Calculate pixel offset
        dy_pix, dx_pix, score = calculate_pixel_offset(plot_raster, boundary_data)
        
        # Convert pixels to meters
        # Assuming ~0.00001 degrees = ~1 meter at equator
        dx_meters = dx_pix * resolution
        dy_meters = dy_pix * resolution
        
        # Confidence based on shift magnitude
        shift_magnitude = np.sqrt(dx_meters**2 + dy_meters**2)
        
        # High confidence if small shift and good alignment
        if shift_magnitude < 50:  # Less than 50m shift
            confidence = score * 0.8
        elif shift_magnitude < 100:
            confidence = score * 0.5
        else:
            confidence = score * 0.2
        
        return dx_meters, dy_meters, min(confidence, 1.0)
    except Exception as e:
        print(f"Error computing geometric shift: {e}")
        return 0, 0, 0.0


def estimate_shift_with_confidence(plot_geom, boundary_detector_result, 
                                   edge_quality, edge_center):
    """
    Estimate shift using multi-factor confidence.
    
    Args:
        plot_geom: Shapely geometry
        boundary_detector_result: Result from boundary detection
        edge_quality: Quality score of detected edges (0-1)
        edge_center: Tuple of edge center coordinates
    
    Returns:
        tuple: (dx, dy, confidence)
    """
    try:
        if edge_center is None or edge_center[0] is None:
            return 0, 0, 0.0
        
        # Get plot center
        plot_centroid = plot_geom.centroid
        
        # Compute shift (simplified for now)
        # In production, convert pixel coords properly
        dy = (edge_center[0] - plot_geom.bounds[1]) * 111000  # meters per degree
        dx = (edge_center[1] - plot_geom.bounds[0]) * 111000 * np.cos(np.radians(plot_centroid.y))
        
        # Confidence from edge quality
        confidence = edge_quality * 0.6
        
        # Penalize large shifts
        shift_magnitude = np.sqrt(dx**2 + dy**2)
        if shift_magnitude < 30:
            confidence *= 1.0
        elif shift_magnitude < 100:
            confidence *= 0.7
        else:
            confidence *= 0.3
        
        return dx, dy, float(min(confidence, 1.0))
    except Exception as e:
        print(f"Error estimating shift: {e}")
        return 0, 0, 0.0
