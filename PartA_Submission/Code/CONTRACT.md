# Part A – shared contract between workstreams

Project root: `/Users/mondaf/Documents/BITS/PCAM_ZG516_A2/part_a`
Python 3.12, one venv at `.venv` (uv), deps in `requirements.txt` (each worker appends its own lines; never remove others').
Everything must also run in Google Colab (no macOS-only deps; Ollama or any OpenAI-compatible endpoint via env `LLM_BASE_URL`, `LLM_MODEL`).

Domain: **Cloud architecture, security & compliance knowledge assistant** (public-domain / openly licensed docs only).
Target user: cloud/platform engineer asking "how should I / what does the guidance say" questions.

## Directory ownership (do not write outside your own)
| Dir | Owner |
|---|---|
| `corpus/raw/` , `corpus/inventory.csv`, `corpus/SOURCES.md` | corpus worker |
| `src/ingest/`, `data/chunks.jsonl`, `data/assets/`, `data/preprocessing_record.json`, `tests/test_ingest*.py` | ingestion worker |
| `src/rag/`, `src/guardrails/`, `prompts/`, `ontology/`, `tests/test_rag*.py` | query-path worker |
| `eval/`, `notebooks/`, `report/` | later phase (conductor) |

## Chunk record (`data/chunks.jsonl`, one JSON object per line)
```json
{
  "chunk_id": "sha1(doc_id|page|modality|idx)[:16]",
  "doc_id": "filename stem, unique",
  "source_file": "corpus/raw/<file>",
  "file_type": "pdf | pptx",
  "page": 3,                       // 1-based page or slide number
  "modality": "text | table | image",
  "text": "embeddable text. table -> markdown table + 1-line caption; image -> OCR text + caption/description",
  "section": "nearest heading or slide title, may be empty",
  "doc_type": "whitepaper | standard | guide | presentation | report",
  "topic": "ontology topic id (see ontology/ontology.yaml) or 'unknown'",
  "publisher": "AWS | NIST | CISA | ...",
  "year": 2023,
  "sensitivity": "public",
  "token_count": 123,              // tiktoken cl100k_base
  "bbox": [x0, y0, x1, y1] | null, // for table/image regions
  "asset_path": "data/assets/<chunk_id>.png" | null
}
```
`doc_id` joins to `corpus/inventory.csv` (columns: doc_id, file, file_type, publisher, title, year, url, licence, doc_type, pages).
