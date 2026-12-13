# chatlog-distill

Convert chat and agent transcripts into filtered instruction-tuning JSONL datasets with provenance and quality checks.

![CI](https://github.com/piolpro/chatlog-distill/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`chatlog-distill` extracts user/assistant exchanges from chat exports and agent transcripts, removes low-quality or sensitive examples and preserves source provenance so training data remains auditable.

## Features

- OpenAI-style chat JSON/JSONL ingestion
- User/assistant pair extraction
- Secret/PII and low-quality filtering
- Exact deduplication with provenance
- JSONL output ready for dataset-lint

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
chatlog-distill convert transcripts/ --output train.jsonl --report report.json
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
