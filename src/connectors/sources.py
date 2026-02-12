"""Source connector configuration builders.

Each function builds the CLI arguments for a specific source connector type.
The unstructured-ingest CLI follows the pattern:

    unstructured-ingest <source_type> [source_opts] <dest_type> [dest_opts]

Supported source connectors include: local, s3, azure, gcs, elasticsearch,
confluence, slack, sharepoint, mongodb, and many more.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

# Registry of all supported source connector types
SUPPORTED_SOURCES = [
    "local",
    "s3",
    "azure",
    "gcs",
    "elasticsearch",
    "confluence",
    "slack",
    "sharepoint",
    "mongodb",
    "astradb",
    "biomed",
    "box",
    "delta-table",
    "discord",
    "dropbox",
    "github",
    "gitlab",
    "google-drive",
    "hubspot",
    "jira",
    "notion",
    "onedrive",
    "opensearch",
    "outlook",
    "reddit",
    "salesforce",
    "sftp",
    "wikipedia",
]


def build_source_args(config: dict[str, Any]) -> list[str]:
    """Build CLI argument list for the source connector.

    Args:
        config: Source configuration dictionary containing 'type' and
            connector-specific parameters.

    Returns:
        List of CLI arguments for the source connector portion.

    Raises:
        ValueError: If source type is missing or unsupported.
    """
    source_type = config.get("type")
    if not source_type:
        raise ValueError("Source configuration must include a 'type' field")

    if source_type not in SUPPORTED_SOURCES:
        logger.warning(
            "Source type '%s' is not in the known list. "
            "It may still work if the unstructured-ingest package supports it.",
            source_type,
        )

    builder = _SOURCE_BUILDERS.get(source_type, _build_generic_source)
    return builder(config)


def _build_local_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for local filesystem source."""
    args = ["local"]
    if config.get("input_path"):
        args.extend(["--input-path", str(config["input_path"])])
    if config.get("file_glob"):
        args.extend(["--file-glob", config["file_glob"]])
    return args


def _build_s3_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for S3 source connector."""
    args = ["s3"]
    if config.get("remote_url"):
        args.extend(["--remote-url", config["remote_url"]])
    if config.get("anonymous", False):
        args.append("--anonymous")
    return args


def _build_azure_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for Azure Blob Storage source connector."""
    args = ["azure"]
    if config.get("remote_url"):
        args.extend(["--remote-url", config["remote_url"]])
    if config.get("account_name"):
        args.extend(["--account-name", config["account_name"]])
    return args


def _build_gcs_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for Google Cloud Storage source connector."""
    args = ["gcs"]
    if config.get("remote_url"):
        args.extend(["--remote-url", config["remote_url"]])
    if config.get("anonymous", False):
        args.append("--anonymous")
    return args


def _build_elasticsearch_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for Elasticsearch source connector."""
    args = ["elasticsearch"]
    if config.get("hosts"):
        args.extend(["--hosts", config["hosts"]])
    if config.get("index_name"):
        args.extend(["--index-name", config["index_name"]])
    if config.get("username"):
        args.extend(["--username", config["username"]])
    if config.get("password"):
        args.extend(["--password", config["password"]])
    if config.get("fields"):
        args.extend(["--fields", config["fields"]])
    if config.get("batch_size"):
        args.extend(["--batch-size", str(config["batch_size"])])
    return args


def _build_generic_source(config: dict[str, Any]) -> list[str]:
    """Build arguments for any source connector using generic key-value mapping.

    Converts dictionary keys from snake_case to --kebab-case CLI flags.
    """
    source_type = config["type"]
    args = [source_type]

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


_SOURCE_BUILDERS = {
    "local": _build_local_source,
    "s3": _build_s3_source,
    "azure": _build_azure_source,
    "gcs": _build_gcs_source,
    "elasticsearch": _build_elasticsearch_source,
}
