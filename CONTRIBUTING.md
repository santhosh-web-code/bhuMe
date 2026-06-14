# Contributing to BhuMe Boundary Correction

## Development Setup

1. **Fork and clone repository**
   ```bash
   git clone https://github.com/yourusername/bhuMe.git
   cd bhuMe
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dev dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pytest pylint black
   ```

## Code Style

- **Format**: Use `black` for code formatting
  ```bash
  make format
  ```

- **Linting**: Check with `pylint`
  ```bash
  make lint
  ```

- **Line length**: Max 100 characters

## Testing

Run tests before submitting PR:

```bash
make test
pytest tests/ -v
```

## Submitting Changes

1. Create feature branch: `git checkout -b feature/your-feature`
2. Make changes and test
3. Format code: `make format`
4. Commit with clear message: `git commit -m "Add feature description"`
5. Push to your fork: `git push origin feature/your-feature`
6. Open Pull Request with description of changes

## Adding New Features

### Add a new algorithm

1. Create new module in `src/`
2. Implement algorithm with docstrings
3. Add tests in `tests/`
4. Update `processor.py` to use it
5. Document in README.md

### Improve boundary detection

Edit `src/boundary_detector.py`:
- Keep function signatures consistent
- Add parameters to config.ini
- Document in docstrings

### Tune confidence scoring

Edit `src/shift_calculator.py` and `src/processor.py`:
- Adjust threshold constants
- Test against example_truths.geojson
- Document the rationale

## Performance Considerations

- Use NumPy operations for raster data
- Avoid loading entire large rasters into memory
- Use generator patterns for plot iteration
- Profile with `cProfile` for bottlenecks

## Documentation

- Update docstrings for new functions
- Add examples to README.md if adding commands
- Keep QUICKREF.md updated with new parameters

## Issues and Bugs

Found a bug? Open an issue with:
- Reproduction steps
- Error message/traceback
- Expected vs actual behavior
- Data samples (if possible)

## Questions?

- Check README.md and QUICKREF.md
- Review existing code and comments
- Check GitHub issues for similar questions
