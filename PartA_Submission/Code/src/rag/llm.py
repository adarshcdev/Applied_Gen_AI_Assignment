"""OpenAI-compatible chat client (Ollama locally, any endpoint on Colab). temperature=0, fixed seed, thinking off."""
from __future__ import annotations

import os
import re

THINK_RE = re.compile(r"<think>.*?</think>\s*", re.S)


class LLM:
    def __init__(self, base_url: str | None = None, model: str | None = None, seed: int = 42, timeout: float = 600):
        from openai import OpenAI
        self.base_url = base_url or os.environ.get("LLM_BASE_URL", "http://127.0.0.1:11434/v1")
        self.model = model or os.environ.get("LLM_MODEL", "qwen3:8b")
        self.seed = seed
        self.client = OpenAI(base_url=self.base_url, api_key=os.environ.get("LLM_API_KEY", "ollama"), timeout=timeout)

    def chat(self, prompt: str, system: str | None = None, max_tokens: int = 512) -> tuple[str, dict]:
        if "qwen3" in self.model.lower():
            prompt += " /no_think"  # Qwen3 soft switch: disable thinking
        msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        r = self.client.chat.completions.create(
            model=self.model, messages=msgs, temperature=0, top_p=1, seed=self.seed, max_tokens=max_tokens,
            extra_body={"think": False, "reasoning_effort": "none"})  # Ollama: also turn thinking off server-side
        text = THINK_RE.sub("", r.choices[0].message.content or "").strip()
        u = r.usage
        return text, {"in": u.prompt_tokens if u else 0, "out": u.completion_tokens if u else 0}
