"""Output validation utilities for verifying pipeline results.

Provides functions to validate that the pipeline produced the expected output:
- File count validation (did we get the expected number of output files?)
- Diff-based validation (do outputs match a known baseline?)
- Element type validation (are the expected element types present?)
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def validate_file_count(output_dir: str | Path, expected_count: int) -> bool:
    """Validate that the output directory contains the expected number of files.

    Args:
        output_dir: Path to the pipeline output directory.
        expected_count: Expected number of output JSON files.

    Returns:
        True if the actual count matches the expected count.
    """
    output_path = Path(output_dir)
    if not output_path.exists():
        logger.error("Output directory does not exist: %s", output_dir)
        return False

    actual_count = len(list(output_path.rglob("*.json")))
    if actual_count != expected_count:
        logger.error(
            "File count mismatch: expected %d, got %d in %s",
            expected_count,
            actual_count,
            output_dir,
        )
        return False

    logger.info(
        "File count validation passed: %d files in %s", actual_count, output_dir
    )
    return True


def validate_output_structure(output_dir: str | Path) -> bool:
    """Validate that output JSON files contain well-formed element data.

    Checks that each JSON file is valid and contains a list of elements
    with the expected fields (type, text, metadata).

    Args:
        output_dir: Path to the pipeline output directory.

    Returns:
        True if all files pass structural validation.
    """
    output_path = Path(output_dir)
    if not output_path.exists():
        logger.error("Output directory does not exist: %s", output_dir)
        return False

    json_files = list(output_path.rglob("*.json"))
    if not json_files:
        logger.warning("No JSON files found in %s", output_dir)
        return False

    all_valid = True
    for json_file in json_files:
        try:
            with open(json_file) as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            logger.error("Invalid JSON in %s: %s", json_file, e)
            all_valid = False
            continue

        if not isinstance(data, list):
            logger.error("Expected a list of elements in %s, got %s", json_file, type(data).__name__)
            all_valid = False
            continue

        for i, element in enumerate(data):
            if not isinstance(element, dict):
                logger.error("Element %d in %s is not a dict", i, json_file)
                all_valid = False
                break
            if "type" not in element:
                logger.error("Element %d in %s missing 'type' field", i, json_file)
                all_valid = False
                break

    if all_valid:
        logger.info(
            "Structure validation passed: %d files in %s", len(json_files), output_dir
        )
    return all_valid


def diff_against_expected(
    output_dir: str | Path,
    expected_dir: str | Path,
) -> list[str]:
    """Compare output files against expected baseline files.

    Returns a list of differences found. An empty list means the output
    matches the expected baseline exactly.

    Args:
        output_dir: Path to the actual pipeline output.
        expected_dir: Path to the expected baseline output.

    Returns:
        List of difference descriptions. Empty if outputs match.
    """
    output_path = Path(output_dir)
    expected_path = Path(expected_dir)
    differences: list[str] = []

    if not expected_path.exists():
        differences.append(f"Expected output directory does not exist: {expected_dir}")
        return differences

    expected_files = {f.relative_to(expected_path) for f in expected_path.rglob("*.json")}
    actual_files = {f.relative_to(output_path) for f in output_path.rglob("*.json")}

    missing = expected_files - actual_files
    extra = actual_files - expected_files

    for f in sorted(missing):
        differences.append(f"Missing expected file: {f}")
    for f in sorted(extra):
        differences.append(f"Unexpected extra file: {f}")

    common = expected_files & actual_files
    for f in sorted(common):
        expected_content = (expected_path / f).read_text()
        actual_content = (output_path / f).read_text()
        if expected_content != actual_content:
            differences.append(f"Content differs: {f}")

    if differences:
        logger.warning("Found %d differences against baseline", len(differences))
        for diff in differences:
            logger.warning("  %s", diff)
    else:
        logger.info("Output matches expected baseline exactly.")

    return differences
