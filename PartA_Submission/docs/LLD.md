# Low-Level Design – modules, interfaces, schema, sequence (Part A)

Signatures below are copied from `src/` (imports assume `src/` on `sys.path`, as the notebook and `eval/common.py` do).

## 1. Modules and classes

```mermaid
classDiagram
  direction LR
  class Engine {
    +Index index
    +Retriever retriever
    +LLM llm
    +ConversationMemory memory
    +AnswerCache cache
    +DoSGuard dos
    +InputGuard input_guard
    +__init__(chunks_path, config_name, embed_model, index_root, llm, cache_path, memory_turns=5, dos, scope_threshold=0.52, llm_rewrite=True)
    +guard_input(query, session_id, checks, scope_only) (ok, reason, checks)
    +answer(query, session_id, variant="jinja2", retrieval="hybrid", k=5, rerank=False, use_cache=True, max_tokens=512) dict
    +naive_baseline(query, unit="page", n=3, max_tokens=512) dict
  }
  class Index {
    +list chunks
    +dict by_id
    +collection
    +BM25Okapi bm25
    +build(chunks_path, config_name, model_name, index_root, rebuild=False, batch_size=64)$ Index
    +embed_query(q) ndarray
    +dense(query, k, where, qvec) list~(id, score)~
    +sparse(query, k, where) list~(id, score)~
    +centroid() ndarray
  }
  class Retriever {
    +Index index
    +dict ontology
    +retrieve(query, mode="hybrid", k=5, rerank=False, use_routing=True, candidates=20) (hits, route)
  }
  class ConversationMemory {
    +add(session_id, question, answer)
    +history(session_id) list
    +clear(session_id)
    +is_followup(question)$ bool
    +rewrite(session_id, question, llm) str
  }
  class AnswerCache {
    +key(query, **cfg)$ str
    +get(query, **cfg) dict
    +put(query, value, **cfg)
  }
  class LLM {
    +base_url
    +model
    +chat(prompt, system, max_tokens=512) (text, tokens)
  }
  class DoSGuard {
    +check(user, query) (ok, reason, detail)
    +slot() contextmanager~bool~
  }
  class InputGuard {
    +check_scope(text, qvec) (ok, reason, detail)
  }
  class prompts {
    <<module>>
    +VARIANTS
    +render(variant, question, chunks, route, ontology, history) str
    +extract_answer(variant, text) str
  }
  class input_checks {
    <<module>>
    +detect_injection(text)
    +detect_pii(text)
  }
  class output_checks {
    <<module>>
    +check_citations(answer, retrieved)
    +extract_citations(answer)
  }
  class ingest_pipeline {
    <<module>>
    +run(input_dir, out, chunking="both", inventory, limit) dict
  }
  class llm_setup {
    <<module>>
    +ensure_ollama(model="qwen3:8b", timeout=120, pull=True) dict
  }
  Engine --> Index
  Engine --> Retriever
  Engine --> ConversationMemory
  Engine --> AnswerCache
  Engine --> LLM
  Engine --> DoSGuard
  Engine --> InputGuard
  Engine ..> prompts
  Engine ..> input_checks
  Engine ..> output_checks
  Retriever --> Index
  InputGuard --> Index
  ingest_pipeline ..> Index : chunks.jsonl
```

| Module | File | Notes |
|---|---|---|
| ingestion | `src/ingest/extract.py`, `src/ingest/pipeline.py` | `run()` returns the preprocessing record and writes `data/preprocessing_record.json`; CLI `python -m src.ingest.pipeline --chunking both` (imports itself as `src.ingest.*`, so ROOT must be on `sys.path`) |
| index | `src/rag/index.py` | Chroma `PersistentClient(data/index/<config>)`, collection `chunks`, `hnsw:space=cosine`; BGE query prefix `"Represent this sentence for searching relevant passages: "`; `$RAG_MODEL_DIR` local model copies; `$RAG_DEVICE` / CUDA auto |
| retriever | `src/rag/retriever.py` | `MODES = ("dense_text_only", "dense", "hybrid")`, `RRF_K = 60`, reranker `BAAI/bge-reranker-base` |
| memory | `src/rag/memory.py` | deque of 5 turns per session; follow-up = regex cue or ≤ 3 words; LLM rewrite (96 tokens) else heuristic `"<q> (regarding: <last q>)"` |
| prompts | `src/rag/prompts.py`, `prompts/*` | `VARIANTS = ("zero_shot", "fstring", "three_shot", "jinja2", "react")` |
| LLM | `src/rag/llm.py`, `src/rag/llm_setup.py` | env `LLM_BASE_URL` (default `http://127.0.0.1:11434/v1`), `LLM_MODEL`, `LLM_API_KEY`; `/no_think` + `think: False` for Qwen3; `<think>` blocks stripped |
| guardrails | `src/guardrails/*` | every check returns `CheckResult(name, ok, reason, detail, ms)` via `timed()` |
| eval | `eval/common.py`, `eval/e2…e9_*.py` | `CONFIGS` = {bge_small, bge_base, fixed_bge_small, fixed_bge_base}; chosen config in `eval/results/chosen_config.json` |

## 2. Chunk + metadata schema (`data/chunks.jsonl`)

```mermaid
erDiagram
  INVENTORY ||--o{ CHUNK : "doc_id"
  CHUNK ||--o| ASSET : "asset_path (image chunks)"
  INVENTORY {
    string doc_id PK
    string file
    string file_type "pdf | pptx"
    string publisher
    string title
    int year
    string url "direct download"
    string licence
    string doc_type
    int pages
    string sha256
  }
  CHUNK {
    string chunk_id PK "sha1(doc_id|page|modality|idx)[:16]"
    string doc_id FK
    string source_file
    string file_type
    int page "1-based page / slide"
    string modality "text | table | image"
    string text "table: markdown + caption; image: OCR + caption"
    string section "nearest heading / slide title"
    string doc_type "whitepaper|standard|guide|presentation|report"
    string topic "keyword-tagged topic or unknown"
    string publisher
    int year
    string sensitivity "public"
    int token_count "tiktoken cl100k_base"
    json bbox "region or null"
    string asset_path "data/assets/<chunk_id>.png or null"
  }
  ASSET {
    string path PK
    png image
  }
```

Chroma stores `text` as the document and the metadata fields of `index.META_FIELDS` (None stored as `""`, lists such as `bbox` as JSON strings); filters use
`where` on `topic` / `doc_type` / `modality`. BM25 indexes `section + " " + text`, lower-cased word tokens.

**Engine.answer() result** (dict): `query, standalone_query, answer, raw_answer, citations ["[doc p.N]"],
retrieved_chunk_ids, timings {guard_in, rewrite, retrieve, llm, guard_out, total[, cache_lookup]} (ms),
tokens {in, out}, refused, reason, cached, checks {dos, injection, pii, scope, citations: {ok, ms, …}},
route {topic, doc_type, modality, filter}, prompt_chars`.

## 3. Sequence of one query

```mermaid
sequenceDiagram
  autonumber
  actor U as User
  participant E as Engine.answer
  participant D as DoSGuard
  participant G as input_checks / InputGuard
  participant M as ConversationMemory
  participant C as AnswerCache
  participant R as Retriever
  participant I as Index (Chroma + BM25)
  participant P as prompts.render
  participant L as LLM (Ollama)
  participant O as output_checks
  U->>E: answer(query, session_id)
  E->>D: slot() (max 4 concurrent)
  alt no slot
    E-->>U: refused "busy"
  end
  E->>D: check(session_id, query): length, empty, token bucket
  E->>G: detect_injection(query), detect_pii(query)
  alt any input check fails
    E-->>U: refused (reason, checks, guard_in ms)
  end
  E->>M: rewrite(session_id, query, llm)
  opt history exists and query is a follow-up
    M->>L: REWRITE_PROMPT (max 96 tokens)
    L-->>M: standalone question
  end
  E->>G: check_scope(standalone): cos(q, centroid) >= 0.52
  alt out of scope
    E-->>U: refused "out_of_scope"
  end
  E->>C: get(standalone, variant, retrieval, k, rerank, model, index)
  alt cache hit
    E->>M: add(turn)
    E-->>U: cached answer (cached=True)
  end
  E->>R: retrieve(standalone, "hybrid", k=5)
  R->>R: route(): ontology keywords -> topic / doc_type / modality
  R->>I: dense(q, 20, where) + sparse(q, 20, where)
  I-->>R: ranked ids
  R->>R: RRF fuse, backfill unfiltered if < 20, top-5, modality guarantee
  R-->>E: hits (chunk + score + rank), route
  E->>P: render(variant, standalone, hits, route, ontology, history)
  E->>L: chat(prompt, temp 0, seed 42)
  L-->>E: text, tokens
  E->>O: check_citations(text, hits)
  alt no / invalid citation
    E-->>U: refusal (reason no_citation | invalid_citation | not_covered)
  else valid
    E->>M: add(query, text)
    E->>C: put(standalone, answer, citations, ids, route)
    E-->>U: answer + citations + timings + tokens
  end
```

## 4. Error handling

| Where | Failure | Handling | User sees |
|---|---|---|---|
| fetch_corpus | HTTP error / wrong magic bytes / sha256 mismatch | 3 retries per file, continues with the rest, exit code 1 if any failed or mismatched | FAILED / MISMATCH lines |
| ingestion | corrupt / unparseable file | exception logged, doc recorded with `fatal:` error, run continues | `docs_failed` in preprocessing record |
| ingestion | interrupted run | OCR cache saved after every doc | re-run reuses OCR |
| index build | process killed mid-build | `build_index.py` skips ids already in Chroma | re-run resumes |
| Index.build | `chunks.jsonl` changed | stale ids deleted, new ones embedded | consistent index |
| Index.dense | metadata filter matches nothing | exception caught → `[]`, retriever backfills unfiltered | normal answer |
| Retriever | unknown mode | `ValueError` | programming error surfaced |
| DoSGuard | too long / empty / rate / concurrency | refusal with reason (`query_too_long`, `empty_query`, `rate_limited` + `retry_after_s`, `busy`) | fixed refusal text |
| input checks | injection / PII / out-of-scope | refusal before any retrieval or LLM call | fixed refusal text |
| LLM | answer without valid citations | output guard replaces answer with `REFUSAL`; "The documents do not cover this." tagged `not_covered` | refusal, not hallucinated text |
| LLM | Ollama unreachable / model missing | `ensure_ollama` raises with the fix command (`ollama serve`, `ollama pull`); notebook sets `LLM_READY=False` and still runs guardrail demo + saved results | message |
| eval | crash mid-experiment | per-question checkpoints in `eval/results/*.jsonl`; `run_all.sh` lock + resumable | re-run continues |

## 5. Constraint → design mapping

FR/NFR definitions are the assignment brief's. Grounded, cited answers and follow-up memory are not an FR here: they
belong to the A5 guardrails (output citation check, E9) and to A4 / E4 / E5 (quality, memory).

| Req | Constraint (brief) | Design decision | Evidence |
|---|---|---|---|
| FR1 | System ingests >= 100 PDFs + PPTs | PyMuPDF / python-pptx extraction, stdlib re-fetch with sha256 check, per-doc error isolation | `corpus/inventory.csv` (150 docs: PDF + PPTX) + `data/preprocessing_record.json` (150 ingested, 0 failed) |
| FR2 | Semantic content from text, tables AND images, all three searchable | tables → markdown, images → OCR text + caption, 3 modalities as first-class chunks in one embedding space, hybrid dense + BM25 RRF, modality guarantee for table/figure intent | E3: one worked example per modality with source, per-modality Recall/MRR |
| FR3 | P95 end-to-end < 90 s | small k (5), local LLM, temp 0, max 512 tokens, answer cache | E6 latency P50/P95 over all golden queries |
| FR4 | DoS protection + guardrail checks add < 6 s per query | token bucket + length cap + concurrency slots; cheap checks first (length, regex), single query embedding reused for scope, citation + PII checks are regex | E6: timing with vs without guards (real LLM, ABBA order) + DoS burst/concurrency test |
| FR5 | The prompts used by the system are self-improving | prompt registry (`prompts/`), dev-only optimisation loop (DSPy GEPA runs 1-2, critique-and-rewrite run 3 on the production jinja2 prompt) with a leak check | A5 / E8 `eval/results/self_improvement_log.json` |
| NFR1 | Consistency over >= 5 runs per query (share of identical retrieved items and identical answers) | temperature 0, seed 42, thinking off, deterministic tie-breaks on chunk_id, pinned index config | E6 consistency, per prompt variant (5 runs x 8 test questions) |
| NFR2 | Token-optimised vs a naive baseline | top-5 chunks instead of whole pages / documents | E7 naive-baseline token comparison |

## 6. Known design limits (from the code)

- `InputGuard` threshold 0.52 was calibrated on bge-small (`shortcut:` comment in `input_checks.py`); the chosen index is
  bge-base, and E9 records the re-calibration.
- Topic ids written by ingestion (`pipeline.TOPIC_KEYWORDS`: identity_access, governance_compliance, cloud_architecture,
  zero_trust, …) only partly match `ontology/ontology.yaml` topics (iam, encryption, compliance_frameworks, …). Only
  logging_monitoring, network_security, incident_response and data_protection overlap, so a route to any other topic
  filters to zero chunks and the retriever falls back to the unfiltered ranking (topic routing is then a no-op).
- Image understanding is OCR text + caption only (`VLM_MODEL` hook exists in `extract.vlm_caption`, unused:
  `vlm_model: null` in the preprocessing record).

Rendered PNGs (mermaid-cli): `img/lld_1.png` classes, `img/lld_2.png` schema, `img/lld_3.png` query sequence.
