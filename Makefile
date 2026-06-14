.PHONY: help install dev test run clean lint format docs

help:
	@echo "BhuMe Boundary Correction - Available Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          Install dependencies"
	@echo "  make dev              Install dev dependencies"
	@echo ""
	@echo "Running:"
	@echo "  make run              Process all villages"
	@echo "  make run-single       Process single village (VILLAGE=village1)"
	@echo ""
	@echo "Development:"
	@echo "  make test             Run tests"
	@echo "  make lint             Check code style"
	@echo "  make format           Auto-format code"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean            Remove generated files"
	@echo "  make docs             Generate documentation"

install:
	pip install -r requirements.txt

dev:
	pip install -r requirements.txt
	pip install pytest pytest-cov pylint black

run:
	python correct_plots.py --all

run-single:
	python correct_plots.py data/$(VILLAGE)

test:
	pytest tests/ -v --tb=short

lint:
	pylint src/ --disable=C0111,C0103,W0212

format:
	black src/ tests/ correct_plots.py --line-length=100

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/ dist/ build/ *.egg-info/
	rm -rf output/*.geojson output/*.json debug/

docs:
	@echo "Documentation available in README.md and QUICKREF.md"

.DEFAULT_GOAL := help
