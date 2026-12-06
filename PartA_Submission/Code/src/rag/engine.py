"""Query path: guard_in -> (rewrite, cache) -> retrieve -> prompt -> LLM -> guard_out (citation enforcement)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from guardrails import REFUSAL, DoSGuard, InputGuard, check_citations, timed
from guardrails.output_checks import redact_pii
from guardrails.input_checks import detect_injection, detect_pii
from rag.index import DEFAULT_CHUNKS, DEFAULT_EMBED_MODEL, INDEX_ROOT, Index
from rag.memory import AnswerCache, ConversationMemory
from rag.prompts import extract_answer, render
from rag.retriever import Retriever

INPUT_REFUSALS = {
    "prompt_injection": "This request looks like an attempt to override my instructions, so I can't process it.",
    "pii": "Your question contains personal or secret data (e.g. email, phone, SSN, card number, AWS key). "
           "Please remove it and ask again.",
    "out_of_scope": "That question is outside this assistant's scope (cloud architecture, security and compliance).",
    "rate_limited": "Too many requests; please wait a moment and try again.",
    "query_too_long": "Your question is too long; please shorten it.",
    "empty_query": "Please enter a question.",
    "busy": "The assistant is at capacity; please retry shortly.",
}
NOT_COVERED = "The documents do not cover this."


def _ms(t0: float) -> float:
    return round((time.perf_counter() - t0) * 1000, 3)


class Engine:
    def __init__(self, chunks_path: str | Path = DEFAULT_CHUNKS, config_name: str = "bge_small",
                 embed_model: str = DEFAULT_EMBED_MODEL, index_root: str | Path = INDEX_ROOT, llm=None,
                 cache_path: str | Path | None = "default", memory_turns: int = 5, dos: DoSGuard | None = None,
                 scope_threshold: float | None = None, llm_rewrite: bool = True):
        self.index = Index.build(chunks_path, config_name, embed_model, index_root)
        if scope_threshold is None:  # per-index calibration (embedder x corpus) from eval/calibrate_scope.py
            cal = Path(index_root) / config_name / "scope_threshold.json"
            scope_threshold = json.loads(cal.read_text())["threshold"] if cal.exists() else 0.52
        self.retriever = Retriever(self.index)
        if llm is None:
            from rag.llm import LLM
            llm = LLM()
        self.llm = llm
        self.memory = ConversationMemory(memory_turns)
        self.cache = AnswerCache(Path(index_root) / config_name / "answer_cache.json" if cache_path == "default" else cache_path)
        self.dos = dos or DoSGuard()
        self.input_guard = InputGuard(self.index, scope_threshold)
        self.llm_rewrite = llm_rewrite
        self.index.centroid(), self.index.embed_query("warm-up")  # keep one-off costs out of request timings

    def _result(self, query, standalone, **kw) -> dict:
        base = dict(query=query, standalone_query=standalone, answer="", citations=[], retrieved_chunk_ids=[],
                    timings={"guard_in": 0.0, "retrieve": 0.0, "llm": 0.0, "guard_out": 0.0, "total": 0.0},
                    tokens={"in": 0, "out": 0}, refused=False, reason="", cached=False, checks={}, route={})
        base.update(kw)
        return base

    def guard_input(self, query: str, session_id: str, checks: dict | None = None, scope_only: bool = False):
        """Run input checks in cost order; stop at the first failure. Returns (ok, reason, per-check results).
        Scope runs separately on the rewritten standalone query so short follow-ups are not rejected."""
        checks = {} if checks is None else checks
        steps = (("scope", self.input_guard.check_scope, (query,)),) if scope_only else \
                (("dos", self.dos.check, (session_id, query)), ("injection", detect_injection, (query,)),
                 ("pii", detect_pii, (query,)))
        for name, fn, args in steps:
            r = timed(name, fn, *args)
            checks[name] = {"ok": r.ok, "ms": r.ms, **r.detail}
            if not r.ok:
                return False, r.reason, checks
        return True, "", checks

    def answer(self, query: str, session_id: str = "default", variant: str = "jinja2", retrieval: str = "hybrid",
               k: int = 5, rerank: bool = False, use_cache: bool = True, max_tokens: int = 512) -> dict:
        t_total = time.perf_counter()
        with self.dos.slot() as got:
            if not got:
                return self._result(query, query, answer=INPUT_REFUSALS["busy"], refused=True, reason="busy")
            t = time.perf_counter()
            ok, reason, checks = self.guard_input(query, session_id)
            guard_in = _ms(t)
            if not ok:
                res = self._result(query, query, answer=INPUT_REFUSALS[reason], refused=True, reason=reason, checks=checks)
                res["timings"].update(guard_in=guard_in, total=_ms(t_total))
                return res

            t = time.perf_counter()
            standalone = self.memory.rewrite(session_id, query, self.llm if self.llm_rewrite else None)
            t_rewrite = _ms(t)
            t = time.perf_counter()
            ok, reason, checks = self.guard_input(standalone, session_id, checks, scope_only=True)
            guard_in += _ms(t)
            if not ok:
                res = self._result(query, standalone, answer=INPUT_REFUSALS[reason], refused=True, reason=reason,
                                   checks=checks)
                res["timings"].update(guard_in=guard_in, total=_ms(t_total))
                return res

            t = time.perf_counter()
            cfg =dict(variant=variant, retrieval=retrieval, k=k, rerank=rerank, model=getattr(self.llm, "model", ""),
                       index=self.index.config_name)
            if use_cache and (hit := self.cache.get(standalone, **cfg)):
                res = {**hit, "query": query, "standalone_query": standalone, "cached": True, "checks": checks,
                       "timings": {"guard_in": guard_in, "retrieve": 0.0, "llm": 0.0, "guard_out": 0.0,
                                   "cache_lookup": _ms(t), "total": _ms(t_total)},
                       "tokens": {"in": 0, "out": 0}}
                self.memory.add(session_id, query, res["answer"])
                return res
            hits, route = self.retriever.retrieve(standalone, retrieval, k, rerank)
            t_retrieve = _ms(t)

            t = time.perf_counter()
            prompt = render(variant, standalone, hits, route, self.retriever.ontology, self.memory.history(session_id))
            raw, tokens = self.llm.chat(prompt, max_tokens=max_tokens)
            text = extract_answer(variant, raw)
            t_llm = _ms(t)

            t = time.perf_counter()
            out = timed("citations", check_citations, text, hits)
            checks["citations"] = {"ok": out.ok, "ms": out.ms, **out.detail}
            pii = timed("pii_out", redact_pii, text)  # mask PII copied from the documents before it leaves
            checks["pii_out"] = {"ok": True, "ms": pii.ms, "types": pii.detail["types"]}
            text = pii.detail["text"]
            t_out = _ms(t)

            refused = not out.ok
            reason = ("not_covered" if NOT_COVERED.lower().rstrip(".") in text.lower() else out.reason) if refused else ""
            res = self._result(
                query, standalone, answer=REFUSAL if refused else text, raw_answer=text,
                citations=[f"[{d} p.{p}]" for d, p in out.detail.get("citations", [])] if not refused else [],
                retrieved_chunk_ids=[h["chunk_id"] for h in hits], tokens=tokens, refused=refused, reason=reason,
                checks=checks, route=route, prompt_chars=len(prompt))
            res["timings"].update(guard_in=guard_in, retrieve=t_retrieve, llm=t_llm, guard_out=t_out,
                                  rewrite=t_rewrite, total=_ms(t_total))
            if not refused:
                self.memory.add(session_id, query, text)
                if use_cache:
                    self.cache.put(standalone, {k_: res[k_] for k_ in ("answer", "citations", "retrieved_chunk_ids",
                                                                         "refused", "reason", "route")}, **cfg)
            return res

    def naive_baseline(self, query: str, unit: str = "page", n: int = 3, max_tokens: int = 512) -> dict:
        """NFR2 token baseline: stuff every chunk of the top-n retrieved pages (or whole documents) into the prompt."""
        t0 = time.perf_counter()
        hits, _ = self.retriever.retrieve(query, "hybrid", k=20)
        keys = []
        for h in hits:
            key = (h["doc_id"], h["page"]) if unit == "page" else (h["doc_id"],)
            if key not in keys:
                keys.append(key)
            if len(keys) == n:
                break
        chunks = [c for c in self.index.chunks
                  if ((c["doc_id"], c["page"]) if unit == "page" else (c["doc_id"],)) in keys]
        chunks.sort(key=lambda c: (c["doc_id"], c["page"], c["chunk_id"]))
        prompt = render("zero_shot", query, chunks)
        text, tokens = self.llm.chat(prompt, max_tokens=max_tokens)
        return {"answer": text, "units": [list(k_) for k_ in keys], "n_chunks": len(chunks), "tokens": tokens,
                "prompt_chars": len(prompt), "timings": {"total": _ms(t0)}}


_ENGINE: Engine | None = None


def get_engine(**kw) -> Engine:
    global _ENGINE
    if _ENGINE is None or kw:
        _ENGINE = Engine(**kw)
    return _ENGINE


def answer(query: str, session_id: str = "default", variant: str = "jinja2", retrieval: str = "hybrid", k: int = 5,
           **kw) -> dict:
    return get_engine().answer(query, session_id, variant, retrieval, k, **kw)


def naive_baseline(query: str, **kw) -> dict:
    return get_engine().naive_baseline(query, **kw)


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(answer(" ".join(sys.argv[1:]) or "How should IAM access keys be rotated?"), indent=2))
