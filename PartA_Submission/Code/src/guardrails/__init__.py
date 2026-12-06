"""Input / output guardrails. Every check returns a CheckResult carrying its own timing in ms."""
from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class CheckResult:
    name: str
    ok: bool
    reason: str = ""
    detail: dict = field(default_factory=dict)
    ms: float = 0.0


def timed(name: str, fn, *args, **kwargs) -> CheckResult:
    t = time.perf_counter()
    ok, reason, detail = fn(*args, **kwargs)
    return CheckResult(name, ok, reason, detail, round((time.perf_counter() - t) * 1000, 3))


from guardrails.dos import DoSGuard  # noqa: E402
from guardrails.input_checks import InputGuard  # noqa: E402
from guardrails.output_checks import REFUSAL, check_citations  # noqa: E402

__all__ = ["CheckResult", "timed", "DoSGuard", "InputGuard", "check_citations", "REFUSAL"]
