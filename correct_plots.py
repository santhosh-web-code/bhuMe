#!/usr/bin/env python3
"""
BhuMe Boundary Correction - Main Entry Point

Usage:
    python correct_plots.py <village_dir> [--output OUTPUT_DIR]
    python correct_plots.py --all [--output OUTPUT_DIR]
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from processor import VillageProcessor, process_multiple_villages


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="BhuMe Plot Boundary Correction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python correct_plots.py data/village1
  python correct_plots.py data/village1 --output output/
  python correct_plots.py --all
        """
    )
    
    parser.add_argument(
        "village_dir",
        nargs="?",
        help="Path to village data directory"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Process all villages in data/ directory"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="output",
        help="Output directory (default: output)"
    )
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress verbose output"
    )
    
    args = parser.parse_args()
    
    verbose = not args.quiet
    
    try:
        if args.all:
            # Process all villages
            data_dir = Path("data")
            if not data_dir.exists():
                print(f"❌ Data directory not found: {data_dir}")
                return 1
            
            village_dirs = [d for d in data_dir.iterdir() if d.is_dir()]
            
            if not village_dirs:
                print(f"❌ No village directories found in {data_dir}")
                return 1
            
            print(f"🏘️  Found {len(village_dirs)} villages to process")
            results = process_multiple_villages(
                [str(d) for d in village_dirs],
                output_dir=args.output,
                verbose=verbose
            )
            
            print(f"\n✅ Processed {len(results)} villages")
            for village, output_file in results.items():
                print(f"   {village}: {output_file}")
        else:
            # Process single village
            if not args.village_dir:
                parser.print_help()
                return 1
            
            village_path = Path(args.village_dir)
            if not village_path.exists():
                print(f"❌ Village directory not found: {village_path}")
                return 1
            
            if verbose:
                print(f"🏘️  Processing {village_path.name}...")
            
            processor = VillageProcessor(str(village_path), verbose=verbose)
            features = processor.process()
            processor.cleanup()
            
            if features:
                from geometry_corrector import write_predictions_geojson, write_summary_stats
                
                output_dir = Path(args.output)
                output_dir.mkdir(parents=True, exist_ok=True)
                
                predictions_file = output_dir / f"{village_path.name}_predictions.geojson"
                write_predictions_geojson(features, predictions_file)
                
                stats_file = output_dir / f"{village_path.name}_stats.json"
                write_summary_stats(features, stats_file)
                
                print(f"\n✅ Processing complete!")
                print(f"   Output: {predictions_file}")
            else:
                print(f"❌ Failed to process village")
                return 1
        
        return 0
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
