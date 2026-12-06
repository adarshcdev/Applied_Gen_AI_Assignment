"""Prompt variants for the ablation. All require citations as [doc_id p.N]."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

PROMPT_DIR = Path(__file__).resolve().parents[2] / "prompts"
VARIANTS = ("zero_shot", "fstring", "three_shot", "jinja2", "react")


def format_context(chunks: list[dict]) -> str:
    return "\n\n".join(f"[{c['doc_id']} p.{c['page']}] ({c['modality']}) {c['text']}" for c in chunks)


@lru_cache(maxsize=None)
def _template(variant: str):
    if variant == "jinja2":
        from jinja2 import Environment, FileSystemLoader, StrictUndefined
        env = Environment(loader=FileSystemLoader(str(PROMPT_DIR)), undefined=StrictUndefined, trim_blocks=False)
        return env.get_template("jinja2.j2")
    return (PROMPT_DIR / f"{variant}.txt").read_text()


def render(variant: str, question: str, chunks: list[dict], route: dict | None = None,
           ontology: dict | None = None, history: list | None = None) -> str:
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    route = route or {"topic": None, "doc_type": None, "modality": None}
    t = _template(variant)
    if variant == "jinja2":
        from rag.retriever import load_ontology
        return t.render(question=question, chunks=chunks, route=route,
                        ontology=ontology or load_ontology(), history=history or [])
    return t.format(question=question, context=format_context(chunks),
                    topic=route.get("topic") or "general", doc_type=route.get("doc_type") or "any")


def extract_answer(variant: str, text: str) -> str:
    """ReAct output keeps only the Final Answer; other variants return the text as-is."""
    if variant == "react" and "Final Answer:" in text:
        return text.split("Final Answer:", 1)[1].strip()
    return text.strip()
