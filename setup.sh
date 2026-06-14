#!/bin/bash
# Quick setup script for BhuMe project

set -e

echo "🏘️  BhuMe Boundary Correction - Quick Setup"
echo "==========================================="

# Check Python version
echo "Checking Python..."
python --version

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Create data directories if needed
echo "Setting up directories..."
mkdir -p data/village1
mkdir -p data/village2
mkdir -p output
mkdir -p notebooks

echo ""
echo "✓ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Download data from hiring.bhume.in/start"
echo "2. Extract to data/village1/ and data/village2/"
echo "3. Run: python correct_plots.py --all"
echo ""
