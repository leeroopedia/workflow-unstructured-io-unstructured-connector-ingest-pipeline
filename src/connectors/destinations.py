"""Destination connector configuration builders.

Each function builds the CLI arguments for a specific destination connector type.
The destination portion follows the source portion in the unstructured-ingest CLI:

    unstructured-ingest <source_type> [source_opts] <dest_type> [dest_opts]

The simplest destination is 'local', which writes JSON files to a directory.
Vector database destinations (chroma, pinecone, weaviate, qdrant) store elements
with their embeddings for similarity search.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

SUPPORTED_DESTINATIONS = [
    "local",
    "s3",
    "azure",
    "gcs",
    "astradb",
    "azure-cognitive-search",
    "box",
    "chroma",
    "databricks-volumes",
    "delta-table",
    "dropbox",
    "elasticsearch",
    "kafka",
    "mongodb",
    "opensearch",
    "pgvector",
    "pinecone",
    "qdrant",
    "s3",
    "singlestore",
    "sqlite",
    "vectara",
    "weaviate",
]


def build_destination_args(config: dict[str, Any]) -> list[str]:
    """Build CLI argument list for the destination connector.

    Args:
        config: Destination configuration dictionary containing 'type' and
            connector-specific parameters.

    Returns:
        List of CLI arguments for the destination connector portion.

    Raises:
        ValueError: If destination type is missing.
    """
    dest_type = config.get("type")
    if not dest_type:
        raise ValueError("Destination configuration must include a 'type' field")

    if dest_type not in SUPPORTED_DESTINATIONS:
        logger.warning(
            "Destination type '%s' is not in the known list. "
            "It may still work if the unstructured-ingest package supports it.",
            dest_type,
        )

    builder = _DEST_BUILDERS.get(dest_type, _build_generic_destination)
    return builder(config)


def _build_local_destination(config: dict[str, Any]) -> list[str]:
    """Build arguments for local filesystem destination."""
    args = ["local"]
    if config.get("output_dir"):
        args.extend(["--output-dir", str(config["output_dir"])])
    return args


def _build_elasticsearch_destination(config: dict[str, Any]) -> list[str]:
    """Build arguments for Elasticsearch destination."""
    args = ["elasticsearch"]
    if config.get("hosts"):
        args.extend(["--hosts", config["hosts"]])
    if config.get("index_name"):
        args.extend(["--index-name", config["index_name"]])
    if config.get("username"):
        args.extend(["--username", config["username"]])
    if config.get("password"):
        args.extend(["--password", config["password"]])
    return args


def _build_s3_destination(config: dict[str, Any]) -> list[str]:
    """Build arguments for S3 destination."""
    args = ["s3"]
    if config.get("remote_url"):
        args.extend(["--remote-url", config["remote_url"]])
    return args


def _build_generic_destination(config: dict[str, Any]) -> list[str]:
    """Build arguments for any destination connector using generic key-value mapping.

    Converts dictionary keys from snake_case to --kebab-case CLI flags.
    """
    dest_type = config["type"]
    args = [dest_type]

    for key, value in config.items():
        if key == "type":
            continue
        flag = f"--{key.replace('_', '-')}"
        if isinstance(value, bool):
            if value:
                args.append(flag)
        else:
            args.extend([flag, str(value)])

    return args


_DEST_BUILDERS = {
    "local": _build_local_destination,
    "elasticsearch": _build_elasticsearch_destination,
    "s3": _build_s3_destination,
}
