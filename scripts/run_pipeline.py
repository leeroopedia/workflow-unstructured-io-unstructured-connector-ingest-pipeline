#!/usr/bin/env python3
"""Run the Unstructured connector ingest pipeline.

Loads a YAML configuration file and executes the full ingest pipeline:
source download -> document partitioning -> optional embedding -> destination write.

Usage:
    python scripts/run_pipeline.py --config config/default.yaml
    python scripts/run_pipeline.py --config config/examples/s3_to_local.yaml
    python scripts/run_pipeline.py --help

Examples:
    # Process local HTML files with default settings
    python scripts/run_pipeline.py --config config/default.yaml

    # Ingest from S3 with hi_res strategy
    python scripts/run_pipeline.py --config config/examples/s3_to_local.yaml

    # Override specific settings via CLI
    python scripts/run_pipeline.py --config config/default.yaml \\
        --source-type s3 --remote-url s3://my-bucket/docs/
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.pipeline.config import PipelineConfig
from src.pipeline.runner import build_command, run_pipeline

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
        "--config",
        type=str,
        required=True,
        help="Path to YAML pipeline configuration file",
    )
    parser.add_argument(
        "--source-type",
        type=str,
        help="Override source connector type (e.g., local, s3, azure)",
    )
    parser.add_argument(
        "--remote-url",
        type=str,
        help="Override source remote URL",
    )
    parser.add_argument(
        "--input-path",
        type=str,
        help="Override source input path (for local source)",
    )
    parser.add_argument(
        "--strategy",
        type=str,
        choices=["auto", "fast", "hi_res", "ocr_only"],
        help="Override processing strategy",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        help="Override destination output directory",
    )
    parser.add_argument(
        "--num-processes",
        type=int,
        help="Override number of parallel processes",
    )
    parser.add_argument(
        "--embedding-provider",
        type=str,
        help="Enable and set embedding provider (e.g., huggingface, openai)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the command that would be executed without running it",
    )
    args = parser.parse_args()

    # Load configuration
    config_path = Path(args.config)
    if not config_path.exists():
        logger.error("Configuration file not found: %s", config_path)
        return 1

    logger.info("Loading configuration from %s", config_path)
    config = PipelineConfig.from_yaml(config_path)

    # Apply CLI overrides
    if args.source_type:
        config.source.type = args.source_type
    if args.remote_url:
        config.source.remote_url = args.remote_url
    if args.input_path:
        config.source.input_path = args.input_path
    if args.strategy:
        config.processing.strategy = args.strategy
    if args.output_dir:
        config.destination.output_dir = args.output_dir
    if args.num_processes:
        config.processing.num_processes = args.num_processes
    if args.embedding_provider:
        config.embedding.enabled = True
        config.embedding.provider = args.embedding_provider

    # Build and optionally execute
    cmd = build_command(config)
    if args.dry_run:
        print(" ".join(cmd))
        return 0

    logger.info("Starting Unstructured Connector Ingest Pipeline")
    logger.info("Source: %s", config.source.type)
    logger.info("Strategy: %s", config.processing.strategy)
    logger.info("Destination: %s", config.destination.type)
    if config.embedding.enabled:
        logger.info("Embedding: %s", config.embedding.provider)

    result = run_pipeline(config)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
