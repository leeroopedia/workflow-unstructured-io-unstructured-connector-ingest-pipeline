# Unstructured Connector Ingest Pipeline

> Ingest documents from 30+ data sources, partition them into structured elements, and deliver to any destination — all through a single configurable pipeline.

## Overview

### What is this?

This is a ready-to-use data ingestion pipeline that connects external document sources (cloud storage, SaaS platforms, databases) to downstream systems. It takes raw unstructured documents — PDFs, Word files, HTML pages, emails — and converts them into clean, structured JSON elements that machines can process.

### Why use this?

Without this pipeline, turning a folder of mixed-format documents into structured data requires writing custom parsers for each format, managing file downloads from various cloud providers, handling parallel processing, and wiring up output to your target system. This pipeline handles all of that through configuration, not code.

### When to use this?

Use this pipeline when you need to:

- Batch-process documents from an external data source (S3, Azure, GCS, SharePoint, etc.)
- Convert unstructured content into structured elements for indexing or analytics
- Build a RAG (Retrieval-Augmented Generation) pipeline that needs document ingestion
- Set up a recurring ETL job that transforms documents into searchable records

**Example use cases:**
- Ingest PDFs from an S3 bucket and write structured output to Elasticsearch for full-text search
- Process SharePoint documents with embeddings and load into a vector database (Pinecone, Weaviate, Chroma)
- Convert a local directory of HTML files into structured JSON for downstream NLP processing

---

## Quick Start

### Prerequisites

- Python 3.10+
- `unstructured-ingest` CLI (installed via pip)
- Source/destination-specific dependencies (e.g., `boto3` for S3, `elasticsearch` for ES)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-unstructured-io-unstructured-connector-ingest-pipeline.git
cd workflow-unstructured-io-unstructured-connector-ingest-pipeline
pip install -r requirements.txt
```

### Basic Usage

```bash
# Process local HTML files with default settings
python scripts/run_pipeline.py --config config/default.yaml

# Ingest from a public S3 bucket
python scripts/run_pipeline.py --config config/examples/s3_to_local.yaml

# Preview the command without executing
python scripts/run_pipeline.py --config config/default.yaml --dry-run
```

---

## Project Structure

```
workflow-unstructured-io-unstructured-connector-ingest-pipeline/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   ├── default.yaml                    # Default pipeline configuration
│   └── examples/
│       ├── s3_to_local.yaml            # S3 source → local output
│       ├── local_with_embeddings.yaml  # Local + HuggingFace embeddings
│       └── s3_to_elasticsearch.yaml    # S3 source → Elasticsearch
├── src/
│   ├── __init__.py
│   ├── connectors/
│   │   ├── __init__.py
│   │   ├── sources.py                  # Source connector argument builders
│   │   └── destinations.py             # Destination connector argument builders
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── config.py                   # YAML config loader and dataclasses
│   │   └── runner.py                   # Pipeline execution orchestrator
│   └── validation/
│       ├── __init__.py
│       └── validators.py               # Output validation (file count, structure, diff)
├── scripts/
│   ├── run_pipeline.py                 # Main entry point
│   └── validate_output.py             # Output validation script
└── tests/
    ├── test_config.py                  # Config loading tests
    ├── test_connectors.py              # Connector argument builder tests
    └── test_runner.py                  # Command building tests
```

**Why this structure?** This is an ETL/data pipeline project, so the code is organized around the pipeline stages: connectors (source/destination), pipeline orchestration, and validation. Configuration is separated from code so pipelines can be modified without touching Python files.

---

## Configuration

All pipeline behavior is controlled through YAML configuration files. Each config has five sections corresponding to the pipeline stages.

### Key Parameters

| Parameter | Section | Description | Default |
|-----------|---------|-------------|---------|
| `source.type` | source | Connector type (local, s3, azure, gcs, elasticsearch, ...) | `local` |
| `source.input_path` | source | Path for local source | `""` |
| `source.remote_url` | source | URL for remote sources | `""` |
| `processing.strategy` | processing | Partitioning strategy (auto, fast, hi_res, ocr_only) | `auto` |
| `processing.num_processes` | processing | Parallel workers (0 = auto-detect CPU count) | `0` |
| `processing.metadata_exclude` | processing | Comma-separated metadata fields to omit | `""` |
| `embedding.enabled` | embedding | Whether to generate embeddings | `false` |
| `embedding.provider` | embedding | Provider name (huggingface, openai, aws-bedrock, ...) | `""` |
| `destination.type` | destination | Destination connector type | `local` |
| `destination.output_dir` | destination | Output directory for local destination | `structured-output` |

### Processing Strategies

| Strategy | Description | Speed | Accuracy |
|----------|-------------|-------|----------|
| `auto` | Automatically selects best strategy per page | Medium | High |
| `fast` | Text extraction only, no layout analysis | Fast | Medium |
| `hi_res` | Full layout detection with ML models | Slow | Highest |
| `ocr_only` | OCR-based extraction (for scanned documents) | Slow | Varies |

---

## Detailed Usage

### Step-by-Step Guide

**1. Configure the source connector**

Edit the `source` section of your config file to point to your data:

```yaml
source:
  type: s3
  remote_url: "s3://my-bucket/documents/"
  anonymous: false  # set true for public buckets
```

**2. Set processing options**

Choose a strategy and parallelism level:

```yaml
processing:
  strategy: hi_res      # best accuracy for mixed-format documents
  num_processes: 0      # auto-detect CPU count
  reprocess: true       # force re-processing
```

**3. (Optional) Enable embeddings**

Add vector embeddings for RAG or similarity search:

```yaml
embedding:
  enabled: true
  provider: huggingface  # or: openai, aws-bedrock, voyageai, vertexai
```

**4. Configure the destination**

Write output to a local directory, database, or cloud storage:

```yaml
destination:
  type: local
  output_dir: structured-output/my-pipeline
```

**5. Run the pipeline**

```bash
python scripts/run_pipeline.py --config config/my_pipeline.yaml
```

**6. Validate the output**

```bash
python scripts/validate_output.py --output-dir structured-output/my-pipeline --expected-count 50
```

### CLI Overrides

Override any config value from the command line:

```bash
python scripts/run_pipeline.py \
  --config config/default.yaml \
  --source-type s3 \
  --remote-url s3://my-bucket/docs/ \
  --strategy fast \
  --output-dir /tmp/fast-output \
  --num-processes 8
```

### Supported Connectors

**Sources:** local, s3, azure, gcs, elasticsearch, confluence, slack, sharepoint, mongodb, astradb, biomed, box, delta-table, discord, dropbox, github, gitlab, google-drive, hubspot, jira, notion, onedrive, opensearch, outlook, reddit, salesforce, sftp, wikipedia

**Destinations:** local, s3, azure, gcs, elasticsearch, opensearch, chroma, pinecone, weaviate, qdrant, pgvector, mongodb, astradb, azure-cognitive-search, box, databricks-volumes, delta-table, dropbox, kafka, singlestore, sqlite, vectara

---

## Development

### Running Tests

```bash
pip install pytest pyyaml
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints on all function signatures.

---

## References

- [Unstructured open-source library](https://github.com/Unstructured-IO/unstructured)
- [Unstructured Ingest package](https://github.com/Unstructured-IO/unstructured-ingest)
- [Unstructured documentation](https://docs.unstructured.io)
- [Connectors guide](https://docs.unstructured.io/open-source/ingest/overview)

---

## License

MIT
