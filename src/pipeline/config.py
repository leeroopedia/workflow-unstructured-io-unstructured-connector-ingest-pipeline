"""Pipeline configuration loader.

Loads and validates pipeline configuration from YAML files or dictionaries.
Configuration covers all six pipeline stages: source, processing, embedding,
destination, execution, and validation.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SourceConfig:
    """Configuration for the source connector."""

    type: str = "local"
    input_path: str = ""
    remote_url: str = ""
    file_glob: str = ""
    anonymous: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProcessingConfig:
    """Configuration for document processing."""

    strategy: str = "auto"
    num_processes: int = 0  # 0 = auto-detect CPU count
    metadata_exclude: str = ""
    reprocess: bool = False
    verbose: bool = True
    work_dir: str = ""
    download_dir: str = ""
    preserve_downloads: bool = False

    def __post_init__(self) -> None:
        if self.num_processes <= 0:
            self.num_processes = os.cpu_count() or 1


@dataclass
class EmbeddingConfig:
    """Configuration for optional embedding generation."""

    enabled: bool = False
    provider: str = ""
    api_key: str = ""
    model_name: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""


@dataclass
class DestinationConfig:
    """Configuration for the destination connector."""

    type: str = "local"
    output_dir: str = "structured-output"
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationConfig:
    """Configuration for output validation."""

    expected_file_count: int = 0
    expected_output_dir: str = ""
    overwrite_fixtures: bool = False


@dataclass
class PipelineConfig:
    """Complete pipeline configuration."""

    source: SourceConfig = field(default_factory=SourceConfig)
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    embedding: EmbeddingConfig = field(default_factory=EmbeddingConfig)
    destination: DestinationConfig = field(default_factory=DestinationConfig)
    validation: ValidationConfig = field(default_factory=ValidationConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> PipelineConfig:
        """Load pipeline configuration from a YAML file.

        Args:
            path: Path to the YAML configuration file.

        Returns:
            Populated PipelineConfig instance.
        """
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data or {})

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PipelineConfig:
        """Load pipeline configuration from a dictionary.

        Args:
            data: Configuration dictionary with optional top-level keys:
                source, processing, embedding, destination, validation.

        Returns:
            Populated PipelineConfig instance.
        """
        return cls(
            source=SourceConfig(**{
                k: v
                for k, v in data.get("source", {}).items()
                if k in SourceConfig.__dataclass_fields__
            }),
            processing=ProcessingConfig(**{
                k: v
                for k, v in data.get("processing", {}).items()
                if k in ProcessingConfig.__dataclass_fields__
            }),
            embedding=EmbeddingConfig(**{
                k: v
                for k, v in data.get("embedding", {}).items()
                if k in EmbeddingConfig.__dataclass_fields__
            }),
            destination=DestinationConfig(**{
                k: v
                for k, v in data.get("destination", {}).items()
                if k in DestinationConfig.__dataclass_fields__
            }),
            validation=ValidationConfig(**{
                k: v
                for k, v in data.get("validation", {}).items()
                if k in ValidationConfig.__dataclass_fields__
            }),
        )
