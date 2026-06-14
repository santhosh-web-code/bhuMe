"""
Quick reference for BhuMe Boundary Correction
"""

# QUICK START
# ===========

# 1. Install dependencies
#    pip install -r requirements.txt

# 2. Download data
#    - Go to hiring.bhume.in/start
#    - Download input.geojson, imagery.tif, boundaries.tif for each village
#    - Extract to data/village1/ and data/village2/

# 3. Run correction
#    python correct_plots.py --all

# 4. Check output
#    - output/village1_predictions.geojson
#    - output/village1_stats.json


# KEY PARAMETERS TO TUNE
# ======================

# In boundary_detector.py:
percentile = 70  # Edge detection threshold (70-75 typical)
buffer_deg = 0.001  # Search buffer around plot (~100m)
dilation_iterations = 2  # Dilate edges to connect them

# In shift_calculator.py:
max_offset = 20  # Max pixel search range
shift_threshold_low = 30  # Confidence penalty threshold (meters)
shift_threshold_high = 100

# In processor.py:
confidence_threshold = 0.4  # Above this = "corrected", below = "flagged"


# CONFIDENCE SCORING STRATEGY
# ===========================

# Current approach:
# confidence = (edge_quality * alignment) * shift_penalty

# Edge quality:  How clear are the detected boundaries (0-1)
# Alignment:     How well does plot match detected edges (0-1)
# Shift penalty: Based on shift magnitude
#   <30m:   1.0x multiplier
#   30-100m: 0.7x multiplier  
#   >100m:   0.3x multiplier

# TIPS FOR GOLD TIER (High AUC)
# =============================

# 1. Vary confidence meaningfully
#    - Don't give all plots the same confidence
#    - High confidence: clear boundaries + small shift + good alignment
#    - Low confidence: weak signal OR large shift OR poor alignment

# 2. Trust the boundaries.tif signal
#    - If boundaries.tif shows no clear edges in a region, flag it
#    - Don't artificially inflate confidence

# 3. Use multi-factor approach
#    - Combine edge quality + alignment + shift magnitude
#    - Weight each factor appropriately

# 4. Test against example_truths.geojson
#    - Calculate IoU (Intersection over Union) with ground truth
#    - Adjust thresholds based on accuracy

# 5. Consider plot size/shape
#    - Small plots may have noisier signals
#    - Penalize corrections on small plots if signal is weak


# DEBUGGING TIPS
# ==============

# Check what a plot looks like:
import geopandas as gpd
plots = gpd.read_file("data/village1/input.geojson")
print(plots.head())
print(plots.geometry.bounds)

# Visualize in QGIS:
# 1. Load: data/village1/boundaries.tif (field edges)
# 2. Load: data/village1/imagery.tif (satellite image)
# 3. Load: data/village1/input.geojson (original plots)
# 4. Load: output/village1_predictions.geojson (corrected plots)
# 5. Compare with: data/village1/example_truths.geojson (ground truth)

# Check output stats:
import json
with open("output/village1_stats.json") as f:
    stats = json.load(f)
    print(f"Corrected: {stats['corrected']}/{stats['total_plots']}")
    print(f"Avg confidence: {stats['average_confidence']}")


# COMMON ISSUES
# =============

# Issue: Low correction rate (<50%)
#   Fix: Lower confidence_threshold from 0.4 to 0.3
#   OR: Increase percentile from 70 to 60 (more sensitive)
#   OR: Check if boundaries.tif is clear

# Issue: Too many flagged plots
#   Fix: Lower confidence_threshold
#   OR: Reduce shift_threshold_low from 30 to 20

# Issue: Low average confidence (<0.3)
#   Fix: Improve edge detection (percentile tuning)
#   OR: Improve alignment scoring
#   OR: Adjust shift penalties

# Issue: High shifts (>100m average)
#   Fix: Check if input.geojson is actually offset
#   OR: Verify boundaries.tif is registered correctly
#   OR: Data may be misaligned


# FILE STRUCTURE
# ==============

# bhuMe/
# ├── data/                     # Input data (download from hiring.bhume.in)
# │   ├── village1/
# │   │   ├── input.geojson          # Original plots
# │   │   ├── imagery.tif            # Satellite image
# │   │   ├── boundaries.tif         # Field edge detection
# │   │   └── example_truths.geojson # Ground truth (for testing)
# │   └── village2/
# ├── output/                   # Generated predictions
# │   ├── village1_predictions.geojson
# │   ├── village1_stats.json
# │   ├── village2_predictions.geojson
# │   └── village2_stats.json
# ├── src/
# │   ├── processor.py          # Main logic
# │   ├── boundary_detector.py  # Edge detection
# │   ├── shift_calculator.py   # Offset calculation
# │   └── geometry_corrector.py # Output & corrections
# ├── correct_plots.py          # CLI entry point
# ├── requirements.txt
# └── README.md
