"""
Example notebook for exploring BhuMe data and corrections.

Run this in Jupyter to interactively explore the boundary correction process.
"""

import geopandas as gpd
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd() / "src"))

# Load data
village_dir = Path("data/village1")

print("=" * 60)
print("BhuMe Boundary Correction - Data Exploration")
print("=" * 60)

# Load plots
print("\n1. Loading plots...")
try:
    plots = gpd.read_file(village_dir / "input.geojson")
    print(f"✓ Loaded {len(plots)} plots")
    print(f"  Columns: {list(plots.columns)}")
    print(f"  CRS: {plots.crs}")
    print(f"  Bounds: {plots.total_bounds}")
except Exception as e:
    print(f"✗ Error: {e}")

# Load rasters
print("\n2. Loading rasters...")
try:
    with rasterio.open(village_dir / "imagery.tif") as src:
        imagery = src.read()
        imagery_meta = src.meta
        print(f"✓ Imagery: shape={imagery.shape}, CRS={src.crs}")
except Exception as e:
    print(f"✗ Error loading imagery: {e}")

try:
    with rasterio.open(village_dir / "boundaries.tif") as src:
        boundaries = src.read(1)
        boundaries_meta = src.meta
        print(f"✓ Boundaries: shape={boundaries.shape}, range=[{boundaries.min()}, {boundaries.max()}]")
except Exception as e:
    print(f"✗ Error loading boundaries: {e}")

# Load ground truth if available
print("\n3. Loading ground truth...")
try:
    truth = gpd.read_file(village_dir / "example_truths.geojson")
    print(f"✓ Loaded {len(truth)} ground truth samples")
except FileNotFoundError:
    print("✗ Ground truth not found (optional)")

# Show sample data
print("\n4. Sample plots:")
try:
    print(plots.head(3))
except:
    pass

# Visualize
print("\n5. Creating visualization...")
try:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Plot imagery
    if len(imagery.shape) == 3 and imagery.shape[0] >= 3:
        im_rgb = np.transpose(imagery[:3], (1, 2, 0))
        # Normalize if needed
        if im_rgb.max() > 1:
            im_rgb = im_rgb / 255.0
        axes[0].imshow(im_rgb)
        axes[0].set_title("Satellite Imagery")
    else:
        axes[0].imshow(imagery if len(imagery.shape) == 2 else imagery[0], cmap='gray')
        axes[0].set_title("Imagery")
    
    # Plot boundaries
    axes[1].imshow(boundaries, cmap='hot')
    axes[1].set_title("Field Boundary Detection")
    
    for ax in axes:
        ax.set_xlabel("X (pixels)")
        ax.set_ylabel("Y (pixels)")
    
    plt.tight_layout()
    plt.savefig("notebooks/exploration.png", dpi=100, bbox_inches='tight')
    print("✓ Saved to notebooks/exploration.png")
    
except Exception as e:
    print(f"✗ Error visualizing: {e}")

print("\n" + "=" * 60)
print("Next: Run 'python correct_plots.py --all' to generate corrections")
print("=" * 60)
