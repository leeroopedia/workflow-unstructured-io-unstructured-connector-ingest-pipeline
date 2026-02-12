"""Tests for pipeline command building."""

from src.pipeline.config import PipelineConfig
from src.pipeline.runner import build_command


def test_build_local_to_local_command():
    """Build a basic local-to-local pipeline command."""
    config = PipelineConfig.from_dict({
        "source": {"type": "local", "input_path": "/data/docs"},
        "processing": {"strategy": "fast", "num_processes": 4},
        "destination": {"type": "local", "output_dir": "/tmp/output"},
    })
    cmd = build_command(config)
    assert cmd[0] == "unstructured-ingest"
    assert "local" in cmd
    assert "--input-path" in cmd
    assert "--strategy" in cmd
    assert "fast" in cmd
    assert "--num-processes" in cmd
    assert "4" in cmd
    assert "--output-dir" in cmd


def test_build_s3_command_with_anonymous():
    """Build an S3 source command with anonymous access."""
    config = PipelineConfig.from_dict({
        "source": {
            "type": "s3",
            "remote_url": "s3://bucket/path/",
            "anonymous": True,
        },
        "processing": {"strategy": "hi_res"},
        "destination": {"type": "local", "output_dir": "/tmp/out"},
    })
    cmd = build_command(config)
    assert "s3" in cmd
    assert "--remote-url" in cmd
    assert "--anonymous" in cmd
    assert "hi_res" in cmd


def test_build_command_with_embedding():
    """Build a command with embedding enabled."""
    config = PipelineConfig.from_dict({
        "source": {"type": "local", "input_path": "/data"},
        "processing": {"strategy": "auto"},
        "embedding": {
            "enabled": True,
            "provider": "huggingface",
        },
        "destination": {"type": "local", "output_dir": "/tmp/out"},
    })
    cmd = build_command(config)
    assert "--embedding-provider" in cmd
    assert "huggingface" in cmd


def test_build_command_without_embedding():
    """Embedding flags should be absent when disabled."""
    config = PipelineConfig.from_dict({
        "source": {"type": "local", "input_path": "/data"},
        "processing": {"strategy": "auto"},
        "embedding": {"enabled": False},
        "destination": {"type": "local", "output_dir": "/tmp/out"},
    })
    cmd = build_command(config)
    assert "--embedding-provider" not in cmd


def test_build_command_with_reprocess_and_verbose():
    """Reprocess and verbose flags should be included."""
    config = PipelineConfig.from_dict({
        "source": {"type": "local", "input_path": "/data"},
        "processing": {"strategy": "auto", "reprocess": True, "verbose": True},
        "destination": {"type": "local", "output_dir": "/tmp/out"},
    })
    cmd = build_command(config)
    assert "--reprocess" in cmd
    assert "--verbose" in cmd
