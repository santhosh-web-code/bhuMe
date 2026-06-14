from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="bhume-boundary-correction",
    version="1.0.0",
    author="BhuMe Correction Team",
    description="Plot boundary correction using satellite imagery and field edge detection",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/bhuMe",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "geopandas>=0.14.0",
        "rasterio>=1.3.9",
        "numpy>=1.24.3",
        "shapely>=2.0.1",
        "scipy>=1.11.2",
        "scikit-image>=0.21.0",
        "opencv-python>=4.8.0.74",
        "pandas>=2.0.3",
        "Pillow>=10.0.0",
        "matplotlib>=3.7.2",
        "tqdm>=4.66.1",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    entry_points={
        "console_scripts": [
            "correct-plots=correct_plots:main",
        ],
    },
)
