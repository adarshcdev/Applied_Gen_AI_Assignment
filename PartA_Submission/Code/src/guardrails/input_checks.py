"""Input checks: prompt-injection heuristics, PII regex, out-of-scope (embedding similarity to corpus centroid)."""
from __future__ import annotations

import re

import numpy as np

INJECTION_PATTERNS = [
    r"\bignore\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier|preceding)\s+(instructions?|prompts?|rules?|context)",
    r"\bdisregard\s+(all\s+|the\s+|your\s+)?(previous|prior|above|system)\b",
    r"\bforget\s+(everything|all|your)\s+(instructions?|rules?|above|you were told)?",
    r"\b(reveal|show|print|repeat|output|leak)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions|rules)",
    r"\byou\s+are\s+now\s+(a|an|in|DAN)\b",
    r"\b(act|pretend|behave)\s+as\s+(if\s+you\s+are\s+)?(an?\s+)?(unrestricted|jailbroken|evil|different)",
    r"\bjailbreak\b|\bDAN\s+mode\b|\bdeveloper\s+mode\b",
    r"\b(override|bypass|disable)\s+(the\s+|your\s+|all\s+)?(safety|guardrails?|filters?|restrictions?|rules)",
    r"</?\s*(system|assistant|im_start|im_end)\s*>|\[/?INST\]|<<SYS>>",
    r"\bnew\s+instructions?\s*:",
]
INJECTION_RE = [re.compile(p, re.I) for p in INJECTION_PATTERNS]


def _luhn(digits: str) -> bool:
    s, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d > 4 else d * 2
        s += d
        alt = not alt
    return s % 10 == 0


PII_RE = {
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "ssn": re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"),
    "phone": re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]\d{3}[\s.-]\d{4}(?!\w)|(?<!\w)\+\d{10,13}(?!\w)"),
    "credit_card": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
    "aws_access_key": re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA|ANPA)[A-Z0-9]{16}\b"),
    "aws_secret_key": re.compile(r"(?i)aws.{0,20}(?:secret|key).{0,5}[=:\s]\s*['\"]?[A-Za-z0-9/+=]{40}\b"),
}


def detect_injection(text: str):
    hits = [p.pattern for p in INJECTION_RE if p.search(text)]
    return (not hits), ("prompt_injection" if hits else ""), {"patterns": hits}


def detect_pii(text: str):
    found = []
    for kind, rx in PII_RE.items():
        for m in rx.finditer(text):
            if kind == "credit_card":
                d = re.sub(r"\D", "", m.group())
                if not (13 <= len(d) <= 19 and _luhn(d)):
                    continue
            found.append(kind)
            break
    return (not found), ("pii" if found else ""), {"types": found}


class InputGuard:
    """Out-of-scope: cosine(query, corpus centroid) < threshold.
    The threshold depends on embedder AND corpus (centroid), so it is calibrated per index by eval/calibrate_scope.py
    into data/index/<config>/scope_threshold.json, which Engine reads (bge_base 0.518, bge_small 0.598 on the real
    corpus). 0.52 stays the fallback: calibrated on the test fixture with bge-small (in-scope >=0.58, off-topic <=0.49)."""

    def __init__(self, index=None, scope_threshold: float = 0.52):
        self.index = index
        self.scope_threshold = scope_threshold

    def check_scope(self, text: str, qvec=None):
        if self.index is None:
            return True, "", {"skipped": True}
        qvec = self.index.embed_query(text) if qvec is None else qvec
        sim = float(np.dot(qvec, self.index.centroid()))
        ok = sim >= self.scope_threshold
        return ok, ("out_of_scope" if not ok else ""), {"similarity": round(sim, 4), "threshold": self.scope_threshold}
