#!/usr/bin/env python3
"""
OPS Exporter CLI - Export AIpersona personas to OPS v1.0 format
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.ops import OPSConverter, OPSValidator


def main():
    parser = argparse.ArgumentParser(
        description="Export AIpersona personas to OPS v1.0 format"
    )

    parser.add_argument(
        "--input",
        type=str,
        default="data/personas",
        help="Directory containing AIpersona JSON files (default: data/personas)"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data/ops_personas",
        help="Directory to save OPS format files (default: data/ops_personas)"
    )

    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate OPS format after conversion"
    )

    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)

    if not input_dir.exists():
        print(f"❌ Error: Input directory not found: {input_dir}")
        sys.exit(1)

    print(f"\n🔄 Converting AIpersona → OPS v1.0")
    print(f"   Input:  {input_dir}")
    print(f"   Output: {output_dir}\n")

    try:
        count = OPSConverter.batch_convert(input_dir, output_dir)
        print(f"✅ Converted {count} personas to OPS v1.0 format")
        print(f"   Saved to: {output_dir}\n")

        if args.validate:
            print("🔍 Validating OPS format...")
            OPSValidator.validate_batch_and_report(output_dir)

    except Exception as e:
        print(f"❌ Error during conversion: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
