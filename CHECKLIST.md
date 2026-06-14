# BhuMe Project Checklist

## Before First Run

- [ ] Python 3.8+ installed
- [ ] Git installed and configured
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Data downloaded from hiring.bhume.in/start
- [ ] Data extracted to `data/village1/` and `data/village2/`
- [ ] Verify structure: `ls data/village1/` shows 4 files

## Testing Locally

- [ ] Run single village: `python correct_plots.py data/village1`
- [ ] Check output exists: `output/village1_predictions.geojson`
- [ ] Verify JSON: `python -m json.tool output/village1_predictions.geojson | head`
- [ ] Check stats: `cat output/village1_stats.json`
- [ ] Run all villages: `python correct_plots.py --all`

## Code Quality

- [ ] No syntax errors: `python -m py_compile src/*.py`
- [ ] No unused imports
- [ ] Docstrings present for functions
- [ ] Type hints added where applicable

## Submission Preparation

- [ ] Test runs without errors
- [ ] Output files generated successfully
- [ ] Confidence scores meaningful (not all 0.5)
- [ ] Corrections applied to some plots
- [ ] Stats file generated with proper format

## GitHub Setup

- [ ] Create GitHub repository
- [ ] Add git remote: `git remote add origin <url>`
- [ ] Commit all files: `git add . && git commit -m "Initial commit"`
- [ ] Push to GitHub: `git push -u origin main`
- [ ] Verify files visible on GitHub

## Final Submission

- [ ] Video recorded (5 min walkthrough)
- [ ] Repository URL saved
- [ ] Form submitted at hiring.bhume.in
- [ ] Confirmation email received

## Troubleshooting

- **Import errors**: Check PYTHONPATH, verify src/ structure
- **Data not found**: Verify paths are correct, use absolute paths
- **No corrections**: Check boundaries.tif quality, try lowering threshold
- **Git issues**: Run `git status`, check remote: `git remote -v`

## Performance Targets

| Tier | Target | Notes |
|------|--------|-------|
| Bronze | Working end-to-end | Basic corrections, all plots processed |
| Silver | >0.5 avg confidence | Meaningful confidence variation |
| Gold | >0.7 avg confidence | High AUC, well-calibrated scores |
