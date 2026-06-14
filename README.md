# BhuMe Plot Boundary Correction

A Python package for detecting and correcting plot boundary errors in satellite imagery using field edge detection.

## Overview

This project processes village plot datasets to identify and correct positional drift in plot boundaries. It uses a combination of:
- **Satellite imagery** (`imagery.tif`) for visual context
- **Field boundary signals** (`boundaries.tif`) to detect where actual field edges are
- **Plot geometries** (`input.geojson`) that may have errors

The system detects the offset between recorded plot positions and actual ground features, then outputs corrected boundaries with confidence scores.

## Project Structure

```
bhuMe/
├── data/                          # Input data (not in repo)
│   ├── village1/
│   │   ├── input.geojson
│   │   ├── imagery.tif
│   │   ├── boundaries.tif
│   │   └── example_truths.geojson
│   └── village2/
│       ├── input.geojson
│       ├── imagery.tif
│       ├── boundaries.tif
│       └── example_truths.geojson
├── output/                        # Generated predictions
│   ├── village1_predictions.geojson
│   ├── village1_stats.json
│   ├── village2_predictions.geojson
│   └── village2_stats.json
├── src/                          # Main package
│   ├── __init__.py
│   ├── processor.py              # Main processing logic
│   ├── boundary_detector.py      # Boundary detection algorithms
│   ├── shift_calculator.py       # Shift computation
│   └── geometry_corrector.py     # Correction application & output
├── tests/                        # Unit tests
├── notebooks/                    # Jupyter notebooks for analysis
├── correct_plots.py             # CLI entry point
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── setup.py                     # Package setup

```

## Installation

### Prerequisites
- Python 3.8+
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/bhuMe.git
   cd bhuMe
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download data**
   - Go to [hiring.bhume.in/start](https://hiring.bhume.in/start)
   - Download for each village:
     - `input.geojson`
     - `imagery.tif`
     - `boundaries.tif`
     - `example_truths.geojson`
   - Extract to `data/village1/` and `data/village2/`

## Usage

### Process a Single Village

```bash
python correct_plots.py data/village1
```

Output: `output/village1_predictions.geojson` + `output/village1_stats.json`

### Process All Villages

```bash
python correct_plots.py --all
```

### Custom Output Directory

```bash
python correct_plots.py data/village1 --output my_output/
```

### Quiet Mode

```bash
python correct_plots.py data/village1 --quiet
```

## Algorithm Overview

### 1. Boundary Detection

For each plot:
- Extract a region around the plot from `boundaries.tif`
- Enhance edge signals using Sobel filtering
- Identify strong edge pixels (top 25-30% intensity)
- Dilate to connect nearby edge segments

### 2. Shift Calculation

- Compute center-of-mass of detected field edges
- Compare to plot centroid
- Calculate 2D offset vector (dx, dy)
- Convert pixel offsets to meters

### 3. Confidence Scoring

Confidence is based on:
- **Edge quality**: How clear are the detected boundaries?
- **Boundary alignment**: Does the plot align well with detected edges?
- **Shift magnitude**: Small shifts are more reliable than large ones
  - <30m: confidence × 1.0
  - 30-100m: confidence × 0.7
  - >100m: confidence × 0.3

### 4. Decision Making

- **Corrected**: confidence > 0.4 → apply shift
- **Flagged**: confidence ≤ 0.4 → keep original, mark for manual review

## Output Format

### `predictions.geojson`

GeoJSON FeatureCollection with corrected/flagged plots:

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "plot_id": "001",
        "status": "corrected",
        "confidence": 0.6234,
        "shift_meters": {
          "dx": 15.4,
          "dy": -8.2,
          "magnitude": 17.6
        },
        "method": "boundary-match method | shift=(15.4m, -8.2m)",
        "original_geometry": { ... }
      },
      "geometry": { ... }
    }
  ]
}
```

### `stats.json`

Summary statistics:

```json
{
  "total_plots": 150,
  "corrected": 120,
  "flagged": 30,
  "correction_rate": 0.8,
  "average_confidence": 0.5678,
  "average_shift_meters": 22.3,
  "min_confidence": 0.1234,
  "max_confidence": 0.9876
}
```

## Performance Tuning

### Improve Correction Rate

1. **Adjust percentile thresholds** in `boundary_detector.py`:
   ```python
   percentile=70  # Lower = more sensitive (more noise)
   ```

2. **Tune shift magnitude penalties** in `shift_calculator.py`:
   ```python
   if shift_magnitude < 50:  # Increase if too strict
   ```

3. **Use example_truths for validation**:
   Run tests against ground truth data to evaluate accuracy

### Scoring Strategy (AUC Optimization)

The evaluation metric emphasizes **AUC of confidence scores**:

- **Vary confidence meaningfully**: Don't use flat values
- **High confidence only for clear cases**: Strong edges + small shift
- **Low confidence for ambiguous cases**: Weak signal or large shift
- **Flag uncertain plots**: Better to flag than guess wrong

## Testing

### Unit Tests

```bash
pytest tests/ -v
```

### Manual Validation

1. Open output GeoJSON in QGIS:
   ```bash
   qgis output/village1_predictions.geojson
   ```

2. Compare with `example_truths.geojson`:
   - View layer transparency
   - Check overlap with satellite imagery
   - Verify flagged plots are actually problematic

## Development

### Package Structure

- **`processor.py`**: Main orchestration (`VillageProcessor` class)
- **`boundary_detector.py`**: Edge detection algorithms
- **`shift_calculator.py`**: Geometric shift computation
- **`geometry_corrector.py`**: Corrections and output formatting

### Adding New Methods

To add a new correction method:

1. Implement in appropriate module
2. Update `processor.py` to use it
3. Add tests to `tests/`
4. Update confidence/status logic

## Troubleshooting

### "Missing: input.geojson"

- Ensure data is downloaded from hiring.bhume.in/start
- Check file structure: `data/village1/input.geojson`

### "No strong edges found"

- Plot may be in ambiguous area (flag it)
- Try adjusting percentile threshold
- Check if `boundaries.tif` covers this region

### Low correction rate

- Field boundaries may not be clear in `boundaries.tif`
- Plots may have large errors (>100m)
- Try lowering confidence threshold in `processor.py`

## Submission Checklist

- [ ] Data downloaded and in correct directories
- [ ] `python correct_plots.py --all` runs without errors
- [ ] Output files generated: `village1_predictions.geojson`, `village2_predictions.geojson`
- [ ] Verify output structure with: `python -m json.tool output/village1_predictions.geojson`
- [ ] Video recorded (5 min walkthrough)
- [ ] Repository pushed to GitHub
- [ ] Form submitted at hiring.bhume.in

## Performance Targets

- **Bronze**: End-to-end script working, basic corrections
- **Silver**: Improved confidence calibration, >0.5 average confidence
- **Gold**: High AUC, well-tuned confidence, >0.7 average confidence

## References

- [BhuMe Hiring Challenge](https://hiring.bhume.in)
- [GeoJSON Specification](https://geojson.org/)
- [Rasterio Documentation](https://rasterio.readthedocs.io/)
- [GeoPandas Documentation](https://geopandas.org/)

## License

MIT License - See LICENSE file

## Author

BhuMe Boundary Correction Team
