"""Pipeline runner that orchestrates the unstructured-ingest CLI execution.

Builds the complete CLI command from the pipeline configuration, executes it
as a subprocess, and captures output for logging and validation.
"""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

from src.connectors.destinations import build_destination_args
from src.connectors.sources import build_source_args
from src.pipeline.config import PipelineConfig

logger = logging.getLogger(__name__)


def build_command(config: PipelineConfig) -> list[str]:
    """Build the complete unstructured-ingest CLI command.

    The CLI follows the pattern:
        unstructured-ingest <source> [global-opts] <destination> [dest-opts]

    Args:
        config: Complete pipeline configuration.

    Returns:
        List of command-line arguments.
    """
    cmd: list[str] = ["unstructured-ingest"]

    # Source connector arguments
    source_dict: dict[str, Any] = {
        "type": config.source.type,
    }
    if config.source.input_path:
        source_dict["input_path"] = config.source.input_path
    if config.source.remote_url:
        source_dict["remote_url"] = config.source.remote_url
    if config.source.file_glob:
        source_dict["file_glob"] = config.source.file_glob
    if config.source.anonymous:
        source_dict["anonymous"] = True
    source_dict.update(config.source.extra)
    cmd.extend(build_source_args(source_dict))

    # Global processing arguments
    cmd.extend(["--num-processes", str(config.processing.num_processes)])
    cmd.extend(["--strategy", config.processing.strategy])

    if config.processing.metadata_exclude:
        cmd.extend(["--metadata-exclude", config.processing.metadata_exclude])
    if config.processing.download_dir:
        cmd.extend(["--download-dir", config.processing.download_dir])
    if config.processing.work_dir:
        cmd.extend(["--work-dir", config.processing.work_dir])
    if config.processing.reprocess:
        cmd.append("--reprocess")
    if config.processing.verbose:
        cmd.append("--verbose")
    if config.processing.preserve_downloads:
        cmd.append("--preserve-downloads")

    # Embedding arguments (optional)
    if config.embedding.enabled and config.embedding.provider:
        cmd.extend(["--embedding-provider", config.embedding.provider])
        if config.embedding.api_key:
            cmd.extend(["--embedding-api-key", config.embedding.api_key])
        if config.embedding.model_name:
            cmd.extend(["--embedding-model-name", config.embedding.model_name])
        if config.embedding.aws_access_key_id:
            cmd.extend([
                "--embedding-aws-access-key-id",
                config.embedding.aws_access_key_id,
            ])
        if config.embedding.aws_secret_access_key:
            cmd.extend([
                "--embedding-aws-secret-access-key",
                config.embedding.aws_secret_access_key,
            ])

    # Destination connector arguments
    dest_dict: dict[str, Any] = {
        "type": config.destination.type,
    }
    if config.destination.output_dir:
        dest_dict["output_dir"] = config.destination.output_dir
    dest_dict.update(config.destination.extra)
    cmd.extend(build_destination_args(dest_dict))

    return cmd


def run_pipeline(config: PipelineConfig) -> subprocess.CompletedProcess[str]:
    """Execute the ingest pipeline.

    Builds the CLI command from configuration and runs it as a subprocess.
    Output is streamed to the logger in real time.

    Args:
        config: Complete pipeline configuration.

    Returns:
        CompletedProcess with return code and captured output.

    Raises:
        FileNotFoundError: If unstructured-ingest CLI is not installed.
    """
    cmd = build_command(config)
    cmd_str = " ".join(cmd)
    logger.info("Executing pipeline: %s", cmd_str)

    # Ensure output directory exists for local destinations
    if config.destination.type == "local" and config.destination.output_dir:
        Path(config.destination.output_dir).mkdir(parents=True, exist_ok=True)
    if config.processing.work_dir:
        Path(config.processing.work_dir).mkdir(parents=True, exist_ok=True)
    if config.processing.download_dir:
        Path(config.processing.download_dir).mkdir(parents=True, exist_ok=True)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=None,  # inherit current environment
        )
    except FileNotFoundError:
        logger.error(
            "unstructured-ingest CLI not found. "
            "Install it with: pip install unstructured-ingest"
        )
        raise

    if result.stdout:
        for line in result.stdout.strip().splitlines():
            logger.info("[ingest] %s", line)
    if result.stderr:
        for line in result.stderr.strip().splitlines():
            if result.returncode == 0:
                logger.debug("[ingest] %s", line)
            else:
                logger.error("[ingest] %s", line)

    if result.returncode != 0:
        logger.error(
            "Pipeline exited with code %d. Check logs above for details.",
            result.returncode,
        )
    else:
        logger.info("Pipeline completed successfully.")

    return result
