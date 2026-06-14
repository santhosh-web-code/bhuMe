@echo off
REM Quick setup script for BhuMe project (Windows)

setlocal enabledelayedexpansion

echo.
echo BhuMe Boundary Correction - Quick Setup (Windows)
echo ===================================================
echo.

REM Check Python
echo Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.8+
    exit /b 1
)

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

REM Create directories
echo Setting up directories...
if not exist "data\village1" mkdir data\village1
if not exist "data\village2" mkdir data\village2
if not exist "output" mkdir output
if not exist "notebooks" mkdir notebooks

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Download data from hiring.bhume.in/start
echo 2. Extract to data\village1\ and data\village2\
echo 3. Run: python correct_plots.py --all
echo.
pause
