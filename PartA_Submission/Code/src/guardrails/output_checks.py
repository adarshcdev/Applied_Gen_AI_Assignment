"""Output check: the answer must cite [doc_id p.N] and every citation must exist in the retrieved context."""
from __future__ import annotations

import re

REFUSAL = ("I can't answer that from the indexed documents with verifiable citations. "
           "Please rephrase or ask about cloud architecture, security or compliance guidance.")
CITE_RE = re.compile(r"\[([^\[\]\s]+)\s+p\.\s?(\d+)\]")


def extract_citations(answer: str) -> list[tuple[str, int]]:
    seen, out = set(), []
    for d, p in CITE_RE.findall(answer):
        if (d, int(p)) not in seen:
            seen.add((d, int(p)))
            out.append((d, int(p)))
    return out


def redact_pii(answer: str):
    """Output PII guard: mask every PII match (same patterns as the input check, Luhn-checked cards) so personal or
    secret data found in the documents never reaches the user. Always ok; detail lists what was masked."""
    from guardrails.input_checks import PII_RE, _luhn
    found = []

    def mask(kind):
        def sub(m):
            if kind == "credit_card" and not _luhn(re.sub(r"\D", "", m.group())):
                return m.group()
            found.append(kind)
            return f"[REDACTED-{kind}]"
        return sub
    for kind, rx in PII_RE.items():
        answer = rx.sub(mask(kind), answer)
    return True, "", {"types": sorted(set(found)), "text": answer}


def check_citations(answer: str, retrieved: list[dict]):
    cites = extract_citations(answer)
    allowed = {(c["doc_id"], int(c["page"])) for c in retrieved}
    bad = [c for c in cites if c not in allowed]
    if not cites:
        return False, "no_citation", {"citations": []}
    if bad:
        return False, "invalid_citation", {"citations": cites, "invalid": bad}
    return True, "", {"citations": cites}
