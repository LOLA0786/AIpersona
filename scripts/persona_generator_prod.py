#!/usr/bin/env python3
"""
Production Persona Generator
High-quality, production-ready persona generation with comprehensive error handling

Usage:
    # Generate 1000 personas
    python3 scripts/persona_generator_prod.py --count 1000

    # With specific seed for reproducibility
    python3 scripts/persona_generator_prod.py --count 500 --seed 42

    # Custom output directory
    python3 scripts/persona_generator_prod.py --count 100 --output data/my_personas/
"""

import argparse
import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.persona_engine import PersonaEngine
from src.core.logger import get_logger
from src.core.exceptions import handle_error

logger = get_logger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Production-level persona generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 1000 personas with default settings
  python3 scripts/persona_generator_prod.py --count 1000

  # Generate with specific seed (reproducible)
  python3 scripts/persona_generator_prod.py --count 500 --seed 42

  # Custom output directory
  python3 scripts/persona_generator_prod.py --count 100 --output data/custom/

Features:
  ✓ Type-safe persona generation
  ✓ Data validation at every step
  ✓ Comprehensive error handling
  ✓ Detailed logging (logs/aipersona.log)
  ✓ DNA fingerprint uniqueness
  ✓ Quality scoring
  ✓ Configurable via config.yaml
        """
    )

    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Number of personas to generate (default: 100)"
    )

    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output directory (default: from config.yaml)"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility (default: random)"
    )

    parser.add_argument(
        "--start-id",
        type=int,
        default=1,
        help="Starting persona ID (default: 1)"
    )

    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to config.yaml (default: root/config.yaml)"
    )

    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress progress output"
    )

    args = parser.parse_args()

    try:
        # Initialize engine
        if not args.quiet:
            print(f"\n🚀 Initializing Persona Engine")
            print(f"   Count: {args.count}")
            if args.seed:
                print(f"   Seed: {args.seed} (reproducible)")
            print()

        engine = PersonaEngine(
            seed=args.seed,
            config_path=args.config
        )

        # Determine output directory
        if args.output:
            output_dir = args.output
        else:
            output_dir = engine.config.paths.personas

        # Generate personas
        if not args.quiet:
            print(f"⚙️  Generating {args.count} personas...")

        personas, stats = engine.generate_batch(
            count=args.count,
            start_id=args.start_id
        )

        # Save personas
        if not args.quiet:
            print(f"💾 Saving to {output_dir}...")

        engine.save_batch(personas, output_dir)

        # Print statistics
        print(f"\n{'='*70}")
        print(f"✅ GENERATION COMPLETE")
        print(f"{'='*70}\n")

        print(f"Requested:           {stats.total_requested}")
        print(f"Generated:           {stats.total_generated}")
        print(f"Success Rate:        {stats.total_generated/stats.total_requested*100:.1f}%")

        if stats.duplicates_rejected > 0:
            print(f"Duplicates Rejected: {stats.duplicates_rejected}")
        if stats.validation_failures > 0:
            print(f"Validation Failures: {stats.validation_failures}")

        print(f"\nQuality:")
        print(f"  Avg Score:         {stats.avg_quality_score:.3f}")

        print(f"\nPerformance:")
        print(f"  Total Time:        {stats.generation_time_seconds:.2f}s")
        if stats.total_generated > 0:
            print(f"  Per Persona:       {stats.generation_time_seconds/stats.total_generated*1000:.1f}ms")

        print(f"\nOutput:")
        print(f"  Directory:         {output_dir}")
        print(f"  Files:             {stats.total_generated + 1} (personas + summary)")

        print(f"\nLogs:")
        print(f"  Main Log:          logs/aipersona.log")
        print(f"  Error Log:         logs/errors.log")

        print()

    except KeyboardInterrupt:
        print("\n\n⚠️  Generation interrupted by user")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error("Persona generation failed", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
