"""Tests for pipeline configuration loading."""

import tempfile
from pathlib import Path

import yaml

from src.pipeline.config import (
    DestinationConfig,
    EmbeddingConfig,
    PipelineConfig,
    ProcessingConfig,
    SourceConfig,
)


def test_default_config():
    """Default config should have sensible defaults."""
    config = PipelineConfig()
    assert config.source.type == "local"
    assert config.destination.type == "local"
    assert config.processing.strategy == "auto"
    assert config.processing.num_processes >= 1
    assert config.embedding.enabled is False


def test_from_dict():
    """Config should load from a dictionary."""
    data = {
        "source": {"type": "s3", "remote_url": "s3://bucket/path/"},
        "processing": {"strategy": "hi_res", "reprocess": True},
        "destination": {"type": "local", "output_dir": "/tmp/output"},
    }
    config = PipelineConfig.from_dict(data)
    assert config.source.type == "s3"
    assert config.source.remote_url == "s3://bucket/path/"
    assert config.processing.strategy == "hi_res"
    assert config.processing.reprocess is True
    assert config.destination.output_dir == "/tmp/output"


def test_from_yaml():
    """Config should load from a YAML file."""
    data = {
        "source": {"type": "azure", "remote_url": "abfs://container/"},
        "processing": {"strategy": "fast"},
        "embedding": {"enabled": True, "provider": "huggingface"},
        "destination": {"type": "local", "output_dir": "/tmp/azure-out"},
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(data, f)
        f.flush()
        config = PipelineConfig.from_yaml(f.name)

    assert config.source.type == "azure"
    assert config.processing.strategy == "fast"
    assert config.embedding.enabled is True
    assert config.embedding.provider == "huggingface"


def test_empty_yaml():
    """Empty YAML should produce default config."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("")
        f.flush()
        config = PipelineConfig.from_yaml(f.name)

    assert config.source.type == "local"
    assert config.destination.type == "local"


def test_unknown_fields_ignored():
    """Unknown fields in config should be silently ignored."""
    data = {
        "source": {"type": "s3", "unknown_field": "value"},
        "processing": {"strategy": "auto"},
    }
    config = PipelineConfig.from_dict(data)
    assert config.source.type == "s3"
