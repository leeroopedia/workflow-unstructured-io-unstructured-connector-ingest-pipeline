"""Tests for source and destination connector argument builders."""

from src.connectors.destinations import build_destination_args
from src.connectors.sources import build_source_args


def test_local_source():
    """Local source should build correct arguments."""
    args = build_source_args({
        "type": "local",
        "input_path": "/data/docs",
        "file_glob": "*.html",
    })
    assert args[0] == "local"
    assert "--input-path" in args
    assert "/data/docs" in args
    assert "--file-glob" in args
    assert "*.html" in args


def test_s3_source():
    """S3 source should build correct arguments."""
    args = build_source_args({
        "type": "s3",
        "remote_url": "s3://bucket/prefix/",
        "anonymous": True,
    })
    assert args[0] == "s3"
    assert "--remote-url" in args
    assert "s3://bucket/prefix/" in args
    assert "--anonymous" in args


def test_elasticsearch_source():
    """Elasticsearch source should build correct arguments."""
    args = build_source_args({
        "type": "elasticsearch",
        "hosts": "http://localhost:9200",
        "index_name": "test-index",
        "username": "elastic",
        "password": "changeme",
    })
    assert args[0] == "elasticsearch"
    assert "--hosts" in args
    assert "--index-name" in args


def test_generic_source():
    """Unknown source types should use generic builder."""
    args = build_source_args({
        "type": "confluence",
        "url": "https://example.atlassian.net",
        "user_email": "user@example.com",
    })
    assert args[0] == "confluence"
    assert "--url" in args
    assert "--user-email" in args


def test_local_destination():
    """Local destination should build correct arguments."""
    args = build_destination_args({
        "type": "local",
        "output_dir": "/tmp/output",
    })
    assert args[0] == "local"
    assert "--output-dir" in args
    assert "/tmp/output" in args


def test_elasticsearch_destination():
    """Elasticsearch destination should build correct arguments."""
    args = build_destination_args({
        "type": "elasticsearch",
        "hosts": "http://localhost:9200",
        "index_name": "documents",
    })
    assert args[0] == "elasticsearch"
    assert "--hosts" in args
    assert "--index-name" in args


def test_missing_source_type():
    """Missing source type should raise ValueError."""
    try:
        build_source_args({})
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


def test_missing_destination_type():
    """Missing destination type should raise ValueError."""
    try:
        build_destination_args({})
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
