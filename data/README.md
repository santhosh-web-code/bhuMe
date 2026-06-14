# Data Directory

## Structure

```
data/
├── village1/
│   ├── input.geojson          # Original plot geometries
│   ├── imagery.tif            # Satellite/aerial imagery
│   ├── boundaries.tif         # Field boundary detection layer
│   └── example_truths.geojson # Ground truth for validation (optional)
└── village2/
    ├── input.geojson
    ├── imagery.tif
    ├── boundaries.tif
    └── example_truths.geojson
```

## How to Populate

### Step 1: Download from BhuMe

1. Go to [hiring.bhume.in/start](https://hiring.bhume.in/start)
2. For each village, download:
   - `input.geojson` - The plots with potential errors
   - `imagery.tif` - Satellite/aerial image for visual reference
   - `boundaries.tif` - Pre-computed field edge detection layer
   - `example_truths.geojson` - Ground truth (for testing/validation)

### Step 2: Extract Files

Extract downloaded files into appropriate village directories:

```bash
# For village 1
unzip village1.zip -d data/village1/

# For village 2
unzip village2.zip -d data/village2/
```

### Step 3: Verify Structure

Verify all files are in place:

```bash
ls -la data/village1/
# Should show: input.geojson, imagery.tif, boundaries.tif, example_truths.geojson
```

## File Descriptions

### input.geojson
- **Format**: GeoJSON FeatureCollection
- **Contents**: Plot polygons with potential boundary errors
- **Key Properties**:
  - `id` or `plot_id`: Unique plot identifier
  - `geometry`: Polygon coordinates (EPSG:4326)
  - Other properties: preserved through processing

### imagery.tif
- **Format**: GeoTIFF raster
- **Contents**: Satellite or aerial image
- **Purpose**: Visual reference (currently not used in boundary-match method)
- **Typical bands**: RGB (3 bands) or grayscale

### boundaries.tif
- **Format**: GeoTIFF raster
- **Contents**: Field boundary intensity values (0-255 or normalized)
- **Purpose**: Core signal for boundary detection
- **Key**: Shows where field edges are located
- **Used by**: `boundary_detector.py` for shift calculation

### example_truths.geojson
- **Format**: GeoJSON FeatureCollection
- **Contents**: Ground truth plot geometries
- **Purpose**: Validation and accuracy testing
- **Optional**: Only needed for evaluation

## Troubleshooting

### "Missing: input.geojson"
- Verify files were extracted to correct directory
- Check path: `data/village1/input.geojson`

### "Not a valid GeoJSON"
- Open file in text editor, verify JSON structure
- Use `python -m json.tool data/village1/input.geojson` to validate

### "Cannot open imagery as raster"
- Verify `.tif` files are valid GeoTIFF format
- Try: `gdalinfo data/village1/imagery.tif`

### File sizes
- Typical sizes: 100-500 MB per village (depending on resolution)
- If files are very small (<1 MB), they may be compressed or corrupted

## Notes

- All rasters should be georeferenced (have valid CRS)
- GeoJSON should use EPSG:4326 (WGS84) coordinates
- Data directory is in `.gitignore` (not committed to repository)
- Downloaded data is for local development/testing only
