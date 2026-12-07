# Contribution statement – PCAM ZG516 Assignment 2, Part A

Group: <<group number>>  ·  Submission date: <<date>>

| # | Name | BITS ID | Main responsibilities (components / experiments / report sections) | Contribution % | Signature |
|---|---|---|---|---|---|
| 1 | Vijaya Kumar Nalla| 2025paml592| Corpus & preprocessing |20 | Vijay|
| 2 | Adarsh Chintapatlawar|2025paml597 | ingestion + OCR (src/ingest), E1, report | 20| Adarsh|
| 3 | Firos M| 2025paml595| e.g. index, retriever, memory (src/rag), E2–E4, report | 20|Firos |
| 4 | GM Chandra Kishore|2025paml592 | prompts, guardrails, E5–E9, report |20 | kishore|
| 5 |All | All| notebook, HLD/LLD, demo video, report editing | 20| All|

Contribution % must add up to 100.

Work-area map (for filling in the responsibilities column):

| Area | Paths |
|---|---|
| Corpus | `corpus/inventory.csv`, `corpus/SOURCES.md`, `corpus/fetch_corpus.py` |
| Ingestion | `src/ingest/`, `data/preprocessing_record.json` |
| Retrieval / memory / LLM | `src/rag/`, `ontology/` |
| Prompting | `prompts/`, E7, E8 |
| Guardrails | `src/guardrails/`, E9 |
| Evaluation | `eval/` (golden set, E2–E9, `run_all.sh`) |
| Packaging | `notebooks/`, `docs/`, `report/` |
| Demo video (8–10 min) | All |

Use of AI assistants: Microsoft Copilot was used to assist with Python code development, debugging, evaluation scripts, and report preparation. The generated code was reviewed and tested, and the reported results were verified against actual model execution logs.

We confirm that the information above is accurate.

