"""
Boundary detection utilities for plot correction.
"""

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy.ndimage import center_of_mass, binary_dilation
from skimage.filters import sobel
import warnings

warnings.filterwarnings('ignore')


def extract_boundary_region(boundaries_raster, plot_geom, buffer_deg=0.001):
    """
    Extract boundary data in a region around the plot with buffer.
    
    Args:
        boundaries_raster: Open rasterio dataset of boundaries.tif
        plot_geom: Shapely geometry of the plot
        buffer_deg: Buffer in degrees (default ~100m)
    
    Returns:
        tuple: (boundary_data, window, transform)
    """
    try:
        # Get bounds with buffer
        minx, miny, maxx, maxy = plot_geom.bounds
        buffer = buffer_deg
        bounds = (minx - buffer, miny - buffer, maxx + buffer, maxy + buffer)
        
        # Get window
        window = from_bounds(*bounds, boundaries_raster.transform)
        
        # Read data
        data = boundaries_raster.read(1, window=window)
        
        # Normalize to 0-1
        if data.max() > 0:
            data = data.astype(float) / data.max()
        
        return data, window, boundaries_raster.transform
    except Exception as e:
        print(f"Error extracting boundary region: {e}")
        return None, None, None


def find_strong_edges(boundary_data, percentile=75):
    """
    Find strong edge pixels in boundary data.
    
    Args:
        boundary_data: 2D array from boundaries.tif
        percentile: Threshold percentile (default 75)
    
    Returns:
        Binary array of strong edges
    """
    if boundary_data is None or boundary_data.size == 0:
        return None
    
    try:
        # Apply threshold
        threshold = np.percentile(boundary_data, percentile)
        strong_edges = boundary_data > threshold
        
        # Dilate to connect nearby edges
        strong_edges = binary_dilation(strong_edges, iterations=2)
        
        return strong_edges
    except Exception as e:
        print(f"Error finding edges: {e}")
        return None


def compute_edge_center(strong_edges, boundary_data):
    """
    Compute center of mass of strong edges using intensity weighting.
    
    Args:
        strong_edges: Binary array of edges
        boundary_data: Original intensity data for weighting
    
    Returns:
        tuple: (row_center, col_center) in pixel coordinates
    """
    if strong_edges is None or strong_edges.sum() == 0:
        return None, None
    
    try:
        # Weight by intensity
        weighted = strong_edges.astype(float) * boundary_data
        
        # Find center of mass
        center = center_of_mass(weighted)
        
        return center
    except Exception as e:
        print(f"Error computing edge center: {e}")
        return None, None


def analyze_plot_boundary(plot_boundary, boundary_data):
    """
    Analyze how plot boundary aligns with detected field edges.
    
    Args:
        plot_boundary: Binary array marking plot position
        boundary_data: Intensity array of field edges
    
    Returns:
        float: Alignment score (0-1)
    """
    try:
        if plot_boundary is None or boundary_data is None:
            return 0.0
        
        # Find edges near plot boundary
        boundary_intensity = boundary_data[plot_boundary > 0]
        
        if boundary_intensity.size == 0:
            return 0.0
        
        # Score = fraction of plot boundary with high intensity
        score = np.mean(boundary_intensity > np.percentile(boundary_data, 50))
        return float(score)
    except Exception as e:
        print(f"Error analyzing boundary: {e}")
        return 0.0


def enhance_boundaries(boundary_data):
    """
    Enhance boundary signal using edge detection.
    
    Args:
        boundary_data: 2D array from boundaries.tif
    
    Returns:
        Enhanced boundary data
    """
    try:
        if boundary_data is None or boundary_data.size == 0:
            return boundary_data
        
        # Apply Sobel edge detection
        edges = sobel(boundary_data)
        
        # Combine with original
        enhanced = 0.6 * boundary_data + 0.4 * (edges / (edges.max() + 1e-8))
        
        return enhanced
    except Exception as e:
        print(f"Error enhancing boundaries: {e}")
        return boundary_data
