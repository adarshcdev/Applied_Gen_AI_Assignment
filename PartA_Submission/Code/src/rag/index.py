"""Dense (sentence-transformers + ChromaDB) and sparse (BM25) indexes over data/chunks.jsonl."""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHUNKS = ROOT / "data" / "chunks.jsonl"
INDEX_ROOT = ROOT / "data" / "index"
DEFAULT_EMBED_MODEL = "BAAI/bge-small-en-v1.5"
# BGE v1.5 retrieval instruction, applied to queries only.
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
META_FIELDS = ["chunk_id", "doc_id", "source_file", "file_type", "page", "modality", "section",
               "doc_type", "topic", "publisher", "year", "sensitivity", "token_count", "bbox", "asset_path"]


def resolve_model(name: str) -> str:
    """Use a local copy at $RAG_MODEL_DIR/<basename> when present (offline/proxy hosts), else the HF id (Colab)."""
    local = Path(os.environ.get("RAG_MODEL_DIR", "~/.cache/pcam_models")).expanduser() / name.split("/")[-1]
    return str(local) if local.exists() else name


def device() -> str:
    """cuda on Colab T4, else cpu (MPS skipped: keeps local runs deterministic). Override with $RAG_DEVICE."""
    import torch
    return os.environ.get("RAG_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")


@lru_cache(maxsize=4)
def get_embedder(name: str = DEFAULT_EMBED_MODEL):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(resolve_model(name), device=device())


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:[-_./][a-z0-9]+)*", text.lower())


def load_chunks(path: str | Path = DEFAULT_CHUNKS) -> list[dict]:
    with open(path) as f:
        chunks = [json.loads(line) for line in f if line.strip()]
    return sorted(chunks, key=lambda c: c["chunk_id"])  # fixed order -> deterministic BM25 / ties


def _to_meta(c: dict) -> dict:
    # Chroma metadata accepts only str/int/float/bool: encode lists as JSON, None as "".
    out = {}
    for k in META_FIELDS:
        v = c.get(k)
        out[k] = "" if v is None else json.dumps(v) if isinstance(v, (list, dict)) else v
    return out


def _match(meta: dict, where: dict | None) -> bool:
    return not where or all(meta.get(k) == v for k, v in where.items())


class Index:
    def __init__(self, chunks: list[dict], collection, model_name: str, config_name: str):
        from rank_bm25 import BM25Okapi
        self.chunks = chunks
        self.by_id = {c["chunk_id"]: c for c in chunks}
        self.ids = [c["chunk_id"] for c in chunks]
        self.collection = collection
        self.model_name = model_name
        self.config_name = config_name
        self.bm25 = BM25Okapi([tokenize(c.get("section", "") + " " + c["text"]) for c in chunks])
        self._centroid = None

    @classmethod
    def build(cls, chunks_path: str | Path = DEFAULT_CHUNKS, config_name: str = "bge_small",
              model_name: str = DEFAULT_EMBED_MODEL, index_root: str | Path = INDEX_ROOT,
              rebuild: bool = False, batch_size: int = 64) -> "Index":
        import chromadb
        from chromadb.config import Settings
        chunks = load_chunks(chunks_path)
        client = chromadb.PersistentClient(path=str(Path(index_root) / config_name),
                                           settings=Settings(anonymized_telemetry=False))
        if rebuild:
            try:
                client.delete_collection("chunks")
            except Exception:
                pass
        col = client.get_or_create_collection("chunks", metadata={"hnsw:space": "cosine", "embed_model": model_name})
        existing = set(col.get(include=[])["ids"]) if col.count() else set()
        stale = existing - {c["chunk_id"] for c in chunks}  # chunks.jsonl changed: drop ids no longer present
        if stale:
            col.delete(ids=sorted(stale))
        todo = [c for c in chunks if c["chunk_id"] not in existing]
        if todo:
            emb = get_embedder(model_name)
            for i in range(0, len(todo), batch_size):
                b = todo[i:i + batch_size]
                vecs = emb.encode([c["text"] for c in b], normalize_embeddings=True, batch_size=batch_size)
                col.add(ids=[c["chunk_id"] for c in b], embeddings=vecs.tolist(),
                        documents=[c["text"] for c in b], metadatas=[_to_meta(c) for c in b])
        return cls(chunks, col, model_name, config_name)

    def embed_query(self, q: str) -> np.ndarray:
        prefix = BGE_QUERY_PREFIX if "bge" in self.model_name.lower() else ""
        return get_embedder(self.model_name).encode([prefix + q], normalize_embeddings=True)[0]

    def dense(self, query: str, k: int, where: dict | None = None, qvec=None) -> list[tuple[str, float]]:
        qvec = self.embed_query(query) if qvec is None else qvec
        n = min(k, self.collection.count())
        if n == 0:
            return []
        w = None
        if where:
            w = where if len(where) == 1 else {"$and": [{k_: v} for k_, v in where.items()]}
        try:
            r = self.collection.query(query_embeddings=[qvec.tolist()], n_results=n, where=w, include=["distances"])
        except Exception:  # filter matched nothing
            return []
        hits = [(cid, round(1.0 - d, 6)) for cid, d in zip(r["ids"][0], r["distances"][0])]
        return sorted(hits, key=lambda h: (-h[1], h[0]))

    def sparse(self, query: str, k: int, where: dict | None = None) -> list[tuple[str, float]]:
        scores = self.bm25.get_scores(tokenize(query))
        hits = [(cid, round(float(s), 6)) for cid, s in zip(self.ids, scores)
                if s > 0 and _match(self.by_id[cid], where)]
        return sorted(hits, key=lambda h: (-h[1], h[0]))[:k]

    def centroid(self) -> np.ndarray:
        """Mean of all chunk embeddings (normalised): the out-of-scope guard compares queries against it."""
        if self._centroid is None:
            embs = np.asarray(self.collection.get(include=["embeddings"])["embeddings"], dtype=np.float32)
            c = embs.mean(axis=0)
            self._centroid = c / np.linalg.norm(c)
        return self._centroid


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunks", default=str(DEFAULT_CHUNKS))
    ap.add_argument("--config", default="bge_small")
    ap.add_argument("--model", default=DEFAULT_EMBED_MODEL)
    ap.add_argument("--rebuild", action="store_true")
    a = ap.parse_args()
    idx = Index.build(a.chunks, a.config, a.model, rebuild=a.rebuild)
    print(f"indexed {idx.collection.count()} chunks -> {INDEX_ROOT / a.config}")
