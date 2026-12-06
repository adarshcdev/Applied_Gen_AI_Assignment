"""Retrieval modes: dense_text_only | dense | hybrid (RRF dense+BM25), optional cross-encoder rerank,
ontology-routed metadata pre-filter, modality-diversity fusion, deterministic ordering (ties -> chunk_id)."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from rag.index import Index, device, resolve_model

ONTOLOGY_PATH = Path(__file__).resolve().parents[2] / "ontology" / "ontology.yaml"
MODES = ("dense_text_only", "dense", "hybrid")
RRF_K = 60
DEFAULT_RERANKER = "BAAI/bge-reranker-base"


@lru_cache(maxsize=1)
def load_ontology(path: str = str(ONTOLOGY_PATH)) -> dict:
    return yaml.safe_load(Path(path).read_text())


def _hits(text: str, keywords: list[str]) -> int:
    return sum(1 for kw in keywords if re.search(rf"\b{re.escape(kw.lower())}\b", text))


def _argmax(scores: dict[str, int]) -> str | None:
    """Unique best label with >=1 keyword hit, else None (ambiguous queries are not filtered)."""
    best = max(scores.values(), default=0)
    top = [k for k, v in scores.items() if v == best]
    return top[0] if best > 0 and len(top) == 1 else None


def route(query: str, ontology: dict | None = None) -> dict:
    """Infer topic / doc_type / modality intent from ontology keyword lists."""
    ont = ontology or load_ontology()
    q = query.lower()
    topic = _argmax({t: _hits(q, v["keywords"]) for t, v in ont["topics"].items()})
    doc_type = _argmax({d: _hits(q, kws) for d, kws in ont["doc_type"].items()})
    modality = _argmax({m: _hits(q, kws) for m, kws in ont["modality"].items() if kws})
    return {"topic": topic, "doc_type": doc_type, "modality": modality}


def rrf(*rankings: list[tuple[str, float]], k: int = RRF_K) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, (cid, _) in enumerate(ranking, 1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return sorted(((c, round(s, 8)) for c, s in scores.items()), key=lambda h: (-h[1], h[0]))


@lru_cache(maxsize=2)
def get_reranker(name: str = DEFAULT_RERANKER):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(resolve_model(name), device=device())


class Retriever:
    def __init__(self, index: Index, ontology: dict | None = None, reranker: str = DEFAULT_RERANKER):
        self.index = index
        self.ontology = ontology or load_ontology()
        self.reranker_name = reranker

    def _rank(self, query: str, mode: str, n: int, where: dict | None, qvec) -> list[tuple[str, float]]:
        if mode == "dense_text_only":
            return self.index.dense(query, n, {**(where or {}), "modality": "text"}, qvec)
        dense = self.index.dense(query, n, where, qvec)
        if mode == "dense":
            return dense
        return rrf(dense, self.index.sparse(query, n, where))

    def retrieve(self, query: str, mode: str = "hybrid", k: int = 5, rerank: bool = False,
                 use_routing: bool = True, candidates: int = 20, prefilter: bool = False) -> tuple[list[dict], dict]:
        """Routing always feeds modality fusion + the prompt's routed topic. `prefilter` additionally hard-filters
        candidates on the routed topic/doc_type: off by default, because single-label keyword topic tags on chunks
        disagree with keyword routing of the query, so the filter drops the gold page (eval/results/routing_ablation.json:
        bge_base hybrid MRR 0.677 without vs 0.463 with, on dev and test)."""
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        r = route(query, self.ontology) if use_routing else {"topic": None, "doc_type": None, "modality": None}
        where = {f: r[f] for f in ("topic", "doc_type") if r[f]} if prefilter else {}
        n = max(candidates, k)
        qvec = self.index.embed_query(query)
        ranked = self._rank(query, mode, n, where, qvec) if where else []
        if len(ranked) < n:  # pre-filter too narrow (or no route): backfill from the unfiltered ranking
            seen = {c for c, _ in ranked}
            ranked += [h for h in self._rank(query, mode, n, None, qvec) if h[0] not in seen]
        if rerank and ranked:
            ce = get_reranker(self.reranker_name)
            pool = ranked[:n]
            scores = ce.predict([(query, self.index.by_id[c]["text"]) for c, _ in pool])
            ranked = sorted(((c, round(float(s), 6)) for (c, _), s in zip(pool, scores)), key=lambda h: (-h[1], h[0]))
        top = ranked[:k]
        # Multimodal fusion: a table/figure-intent query always gets >=1 chunk of that modality.
        want = r["modality"]
        if want and mode != "dense_text_only" and top and not any(self.index.by_id[c]["modality"] == want for c, _ in top):
            extra = [h for h in ranked if self.index.by_id[h[0]]["modality"] == want] or \
                    self.index.dense(query, 1, {"modality": want}, qvec)
            if extra:
                top = top[:-1] + [extra[0]] if len(top) >= k else top + [extra[0]]
        hits = [{**self.index.by_id[c], "score": s, "rank": i} for i, (c, s) in enumerate(top, 1)]
        return hits, {**r, "filter": where}
