# BITS PCAM ZG516 – Assignment 2, Part A: Multimodal RAG submission

A knowledge assistant for cloud security and compliance documents. It retrieves text, tables and images (OCR) with a
hybrid dense + BM25 index and answers with `[doc_id p.N]` citations, conversation memory and input/output guardrails.

## What each folder is

| Folder | Contents |
|---|---|
| `code/` | The source tree, the same file set as `notebooks/make_repo_zip.sh`: `src/`, `prompts/`, `ontology/`, `tests/`, `eval/` (scripts, golden set, `results/`), `corpus/` (fetch script, inventory, SOURCES.md), prebuilt `data/chunks*.jsonl`, `requirements.txt`, `CONTRACT.md`. Left out: raw corpus, vector index, image assets, venv and caches. |
| `notebook/` | `PartA_Multimodal_RAG.ipynb` (saved with outputs, run locally with `RUN_EXPERIMENTS=False`) and `part_a_repo.zip`, the code bundle the notebook's setup cell unzips in Colab. |
| `report/` | `REPORT_DRAFT.md`, `REPORT_DRAFT.pdf` (made from the markdown with the six HLD/LLD figures embedded) and `CONTRIBUTION_STATEMENT_TEMPLATE.md`. |
| `docs/` | `HLD.md`, `LLD.md` and `img/` (Mermaid sources and rendered PNGs). |
| `results/` | `SUMMARY.md` (every experiment number with FR/NFR verdicts) and `FOLLOWUPS_DONE.md`. Both are also in `code/eval/results/`. |

## Running it in Colab

1. Open `notebook/PartA_Multimodal_RAG.ipynb` in Colab and set **Runtime → Change runtime type → T4 GPU**.
2. Upload `notebook/part_a_repo.zip` to `/content/` (or run the setup cell, which asks you to upload it). It is unzipped to `/content/part_a`.
3. Leave the flags in the first code cell at their defaults:
   - `FAST_DEMO = True` skips corpus download and ingestion and uses the prebuilt `data/chunks*.jsonl`.
   - `RUN_EXPERIMENTS = False` shows the saved results instead of re-running the experiments (they take hours on a T4).
   - `REBUILD_INDEX = False` builds the chosen index only if it is missing. In Colab it is always missing on first run, so it is built on the GPU.
4. Run all cells. The LLM cell installs Ollama and pulls the model.

To rebuild the corpus from scratch, set `FAST_DEMO = False`. `corpus/fetch_corpus.py` then downloads the documents again.

## Model used

- **Saved numbers** (notebook outputs, `SUMMARY.md`, report): **Qwen2.5-Coder-32B**, run locally through Ollama. The corporate proxy blocked pulling `qwen3:8b` on the development machine.
- **Colab default**: `qwen3:8b` through Ollama (`LLM_MODEL` env var, default in `src/rag/llm.py`). Numbers from a Colab run can differ from the saved ones.

## Corpus

150 public documents (121 PDF and 29 PPTX from NIST, AWS, CISA, NSA, CNCF, OWASP, GAO and OMB). They are not shipped. `code/corpus/fetch_corpus.py` downloads them again from the URLs in `code/corpus/inventory.csv`. Sources and licences are in `code/corpus/SOURCES.md`.

## AI-assistance declaration

<<GROUP TO WRITE: which AI tools were used, for which parts (code, experiments, report drafting), and how the output was checked by group members.>>

## Still to do before submitting (group)

- [ ] Write the report abstract, conclusion and lessons learned (`<<GROUP TO WRITE>>` markers in `REPORT_DRAFT.md`).
- [ ] Check the golden set (`code/eval/golden_set.jsonl`, marked DRAFT-NEEDS-HUMAN-CHECK) and the 21 manual labels against the source documents.
- [ ] Resolve the reranker `<<TODO>>` row in the report (needs a Colab run).
- [ ] Fill in member details and sign the contribution statement (`CONTRIBUTION_STATEMENT_TEMPLATE.md`).
- [ ] Fill in the AI-assistance declaration above.
- [ ] Convert the final report to PDF again after editing (the PDF here is a draft made from `REPORT_DRAFT.md`).
- [ ] Run the notebook once in real Colab on a T4. This has not been done yet.
- [ ] Record the 8–10 minute demo video.
