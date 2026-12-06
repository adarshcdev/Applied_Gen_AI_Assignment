# High-Level Design – Multimodal RAG knowledge assistant (Part A)

**Domain:** cloud architecture, security & compliance. **User:** a cloud/platform engineer asking "what does the
guidance say / how should I" questions. **Corpus:** 150 public PDF/PPTX documents (NIST, AWS, CISA, CNCF, OWASP,
GAO, OMB). **Runtime:** Python 3.12, local Ollama (Qwen3-8B on a Colab T4), no paid APIs.

## 1. Components

```mermaid
flowchart LR
  subgraph Offline["Offline (build once)"]
    INV[corpus/inventory.csv<br/>150 URLs + sha256] --> FETCH[corpus/fetch_corpus.py<br/>download + verify]
    FETCH --> RAW[(corpus/raw<br/>PDF / PPTX)]
    RAW --> ING[src/ingest/pipeline.py<br/>extract + OCR + chunk]
    ING --> CH[(data/chunks.jsonl<br/>structural)]
    ING --> CHF[(data/chunks_fixed.jsonl<br/>fixed 512/64)]
    ING --> AS[(data/assets<br/>image PNGs)]
    CH --> BI[eval/build_index.py<br/>bge embeddings]
    BI --> VS[(Chroma HNSW cosine<br/>data/index/&lt;config&gt;)]
  end
  subgraph Online["Online (per query)"]
    U[User / notebook] --> ENG[rag.engine.Engine.answer]
    ENG --> GIN[guardrails: DoS, injection,<br/>PII, out-of-scope]
    ENG --> MEM[rag.memory<br/>ConversationMemory + AnswerCache]
    ENG --> RET[rag.retriever.Retriever<br/>ontology route + hybrid RRF]
    RET --> VS
    RET --> BM[BM25Okapi<br/>in-memory]
    ENG --> PR[rag.prompts<br/>5 templates]
    ENG --> LLM[rag.llm.LLM<br/>OpenAI-compatible -> Ollama]
    ENG --> GOUT[guardrails.output_checks<br/>citation enforcement]
  end
  ONT[ontology/ontology.yaml] --> RET
  ONT --> PR
  CH --> BM
```

| Component | Responsibility | Tech |
|---|---|---|
| Corpus fetcher | Re-download every document from a direct link, check magic bytes + sha256 | stdlib `urllib` |
| Ingestion | Text with font-size heading detection, tables → markdown, embedded images → OCR text, two chunkings | PyMuPDF, python-pptx, RapidOCR (onnxruntime), tiktoken |
| Index | Dense vectors with metadata, BM25 over `section + text` | sentence-transformers (BGE), ChromaDB, rank_bm25 |
| Retriever | Ontology keyword routing → metadata pre-filter (with unfiltered backfill), dense / hybrid (RRF k=60), optional cross-encoder rerank, modality guarantee | numpy, PyYAML |
| Memory | Last 5 turns per session, LLM rewrite of follow-ups, answer cache keyed by normalised query + pipeline config | stdlib |
| Prompting | zero_shot, fstring, three_shot, jinja2 (production), react; all demand `[doc_id p.N]` citations | Jinja2 |
| LLM client | temperature 0, seed 42, thinking off, token usage captured | `openai` client → Ollama |
| Guardrails | Input: length / empty / token-bucket rate limit / concurrency slot, injection regexes, PII regex + Luhn, out-of-scope (cosine to corpus centroid < 0.52). Output: every citation must point to a retrieved chunk | stdlib, numpy |
| Evaluation | E2–E9 scripts, golden set (36 Q), LLM-as-judge, checkpointed overnight driver | `eval/` |

## 2. Ingestion path

```mermaid
flowchart TD
  A[PDF / PPTX file] --> B{file type}
  B -- PDF --> C[PyMuPDF: text spans + font sizes]
  B -- PPTX --> D[python-pptx: shapes, slide title]
  C --> E[heading = short line with size >= body+1.5pt or bold -> section]
  C --> F[find_tables on pages with vector drawings -> markdown + nearby caption]
  C --> G[embedded images: drop < 150 px and logos repeated on >= 3 pages -> RapidOCR, conf >= 0.5]
  D --> E
  D --> F2[table shapes -> markdown]
  D --> G
  E --> H[chunk_structural: <=400 tokens per section]
  E --> I[chunk_fixed: 512-token windows, 64 overlap]
  F --> J[table chunk, split if too long]
  F2 --> J
  G --> K[image chunk: OCR text + caption, PNG to data/assets]
  H & I & J & K --> L[record: doc metadata from inventory + topic tag + token_count + bbox]
  L --> M[(chunks.jsonl / chunks_fixed.jsonl)]
  L --> N[(preprocessing_record.json: per-doc counts, OCR, errors, seconds)]
```

A failing document is logged and skipped (never kills the run); OCR results are cached per image (md5 of the PNG) in
`data/ocr_cache.json`, written after every document so an interrupted run resumes.

## 3. Query path

```mermaid
flowchart TD
  Q[query + session_id] --> S{DoS slot free?}
  S -- no --> R0[refuse: busy]
  S -- yes --> G1[guard_in: length/empty/rate -> injection -> PII]
  G1 -- fail --> R1[refuse with reason]
  G1 -- ok --> MW[memory.rewrite: follow-up -> standalone query]
  MW --> G2[scope check on standalone query]
  G2 -- fail --> R2[refuse: out_of_scope]
  G2 -- ok --> C{answer cache hit?}
  C -- yes --> OUT[cached answer + citations]
  C -- no --> RT[route topic/doc_type/modality -> pre-filter]
  RT --> HY[dense top-20 + BM25 top-20 -> RRF -> top-k=5]
  HY --> MF[modality guarantee: table/figure intent keeps >=1 chunk of that modality]
  MF --> PR[render prompt: rules + history + context passages]
  PR --> L[LLM chat, temp 0]
  L --> GO[guard_out: citations must match retrieved doc_id+page]
  GO -- fail --> R3[refusal / not covered]
  GO -- ok --> W[memory.add + cache.put]
  W --> A[answer + citations + timings + tokens]
```

## 4. Deployment view

| Where | What runs |
|---|---|
| Author's Mac (dev) | ingestion, index build, E2/E3, overnight E4–E9 driver `eval/run_all.sh` (sequential, one Ollama caller) |
| Google Colab T4 (submission) | `notebooks/PartA_Multimodal_RAG.ipynb`: unzip code, `pip install -r requirements.txt`, optional corpus re-fetch + ingestion, index build on CUDA, `ensure_ollama("qwen3:8b")`, demo, saved-result rendering |

Detailed module/class design: [LLD.md](LLD.md).


Rendered PNGs (mermaid-cli): `img/hld_1.png` components, `img/hld_2.png` ingestion, `img/hld_3.png` query path.
