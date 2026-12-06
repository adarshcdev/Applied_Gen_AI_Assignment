"""Short-term conversation memory (last N turns + follow-up rewriting) and a long-term exact/normalised answer cache."""
from __future__ import annotations

import json
import re
import threading
from collections import deque
from pathlib import Path

FOLLOWUP_RE = re.compile(
    r"^(and|also|what about|how about|then|so|why|but)\b|\b(it|its|this|that|these|those|they|them|their|the same|above|previous|former|latter)\b",
    re.I)

REWRITE_PROMPT = """Rewrite the follow-up question as a single standalone question, using the conversation for missing context.
Return ONLY the rewritten question.

Conversation:
{history}

Follow-up question: {question}
Standalone question:"""


class ConversationMemory:
    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self._turns: dict[str, deque] = {}

    def add(self, session_id: str, question: str, answer: str) -> None:
        self._turns.setdefault(session_id, deque(maxlen=self.max_turns)).append((question, answer))

    def history(self, session_id: str) -> list[tuple[str, str]]:
        return list(self._turns.get(session_id, ()))

    def clear(self, session_id: str) -> None:
        self._turns.pop(session_id, None)

    @staticmethod
    def is_followup(question: str) -> bool:
        return bool(FOLLOWUP_RE.search(question)) or len(question.split()) <= 3

    def rewrite(self, session_id: str, question: str, llm=None) -> str:
        """Standalone form of a follow-up. With an LLM: model rewrite (temp 0); without: append the last question."""
        hist = self.history(session_id)
        if not hist or not self.is_followup(question):
            return question
        if llm is not None:
            h = "\n".join(f"User: {q}\nAssistant: {a[:300]}" for q, a in hist[-3:])
            out, _ = llm.chat(REWRITE_PROMPT.format(history=h, question=question), max_tokens=96)
            out = out.strip().splitlines()[0].strip().strip('"') if out.strip() else ""
            if out:
                return out
        return f"{question} (regarding: {hist[-1][0]})"


def normalise(q: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", q.lower())).strip()


class AnswerCache:
    """Key = normalised standalone query + pipeline config. Persisted as JSON when a path is given."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else None
        self._lock = threading.Lock()
        self._d: dict[str, dict] = {}
        if self.path and self.path.exists():
            self._d = json.loads(self.path.read_text())

    @staticmethod
    def key(query: str, **cfg) -> str:
        return normalise(query) + "||" + "|".join(f"{k}={cfg[k]}" for k in sorted(cfg))

    def get(self, query: str, **cfg) -> dict | None:
        return self._d.get(self.key(query, **cfg))

    def put(self, query: str, value: dict, **cfg) -> None:
        with self._lock:
            self._d[self.key(query, **cfg)] = value
            if self.path:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                self.path.write_text(json.dumps(self._d))

    def __len__(self) -> int:
        return len(self._d)
