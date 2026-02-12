#!/usr/bin/env python3
"""Validate pipeline output.

Checks that the pipeline produced the expected output by verifying file counts,
JSON structure, and optionally comparing against a baseline directory.

Usage:
    python scripts/validate_output.py --output-dir structured-output/default
    python scripts/validate_output.py --output-dir structured-output/s3 --expected-count 3
    python scripts/validate_output.py --output-dir structured-output/s3 --expected-dir expected-output/s3
    python scripts/validate_output.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.validation.validators import (
    diff_against_expected,
    validate_file_count,
    validate_output_structure,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        required=True,
        help="Path to the pipeline output directory to validate",
    )
    parser.add_argument(
        "--expected-count",
        type=int,
        default=0,
        help="Expected number of output JSON files (0 = skip count check)",
    )
    parser.add_argument(
        "--expected-dir",
        type=str,
        default="",
        help="Path to expected baseline output directory for diff comparison",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    if not output_dir.exists():
        logger.error("Output directory does not exist: %s", output_dir)
        return 1

    passed = True

    # Structure validation
    logger.info("Validating output structure...")
    if not validate_output_structure(output_dir):
        passed = False

    # File count validation
    if args.expected_count > 0:
        logger.info("Validating file count (expected: %d)...", args.expected_count)
        if not validate_file_count(output_dir, args.expected_count):
            passed = False

    # Diff against expected baseline
    if args.expected_dir:
        logger.info("Comparing against expected baseline: %s", args.expected_dir)
        diffs = diff_against_expected(output_dir, args.expected_dir)
        if diffs:
            passed = False
            for diff in diffs:
                logger.error("  %s", diff)

    if passed:
        logger.info("All validations passed.")
        return 0
    else:
        logger.error("Validation failed. See errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
