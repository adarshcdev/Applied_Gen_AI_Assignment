"""Notebook helper: make a local Ollama server + model available (Colab/Linux installs it; macOS only checks)."""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import time
import urllib.request
from urllib.parse import urlparse

INSTALL_URL = "https://ollama.com/install.sh"


def _host() -> str:
    """Server root derived from $LLM_BASE_URL (default http://127.0.0.1:11434/v1)."""
    u = urlparse(os.environ.get("LLM_BASE_URL", "http://127.0.0.1:11434/v1"))
    return f"{u.scheme}://{u.netloc}"


def _up(host: str) -> bool:
    try:
        with urllib.request.urlopen(f"{host}/api/version", timeout=2) as r:
            return r.status == 200
    except OSError:
        return False


def _models(host: str) -> list[str]:
    with urllib.request.urlopen(f"{host}/api/tags", timeout=10) as r:
        return [m["name"] for m in json.load(r).get("models", [])]


def _has(model: str, names: list[str]) -> bool:
    return model in names or (":" not in model and f"{model}:latest" in names)


def ensure_ollama(model: str = "qwen3:8b", timeout: float = 120, pull: bool = True) -> dict:
    """Linux/Colab: install Ollama if missing, start `ollama serve` in the background, wait for the port, pull `model`.
    macOS (and any other OS): only check the server is reachable and the model is present; raise if not.
    Sets LLM_MODEL so rag.llm.LLM() picks the model up. Returns a status dict."""
    host = _host()
    is_linux = platform.system() == "Linux"
    started = False
    if not _up(host):
        if not is_linux:
            raise RuntimeError(f"Ollama is not reachable at {host}. Start it with `ollama serve`.")
        if shutil.which("ollama") is None:
            # Official installer; Colab needs zstd to unpack the release tarball.
            if shutil.which("zstd") is None and shutil.which("apt-get"):
                subprocess.run("apt-get -qq update && apt-get -qq install -y zstd", shell=True, check=False)
            subprocess.run(f"curl -fsSL {INSTALL_URL} | sh", shell=True, check=True)
        env = {**os.environ, "OLLAMA_HOST": urlparse(host).netloc}
        log = open("/tmp/ollama_serve.log", "ab")
        subprocess.Popen(["ollama", "serve"], stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        started = True
        deadline = time.time() + timeout
        while not _up(host):
            if time.time() > deadline:
                raise TimeoutError(f"ollama serve did not answer on {host} within {timeout}s (see /tmp/ollama_serve.log)")
            time.sleep(1)
    names = _models(host)
    pulled = False
    if not _has(model, names):
        if not (pull and is_linux):
            raise RuntimeError(f"Model {model!r} not present on {host}; run `ollama pull {model}`. Have: {names}")
        env = {**os.environ, "OLLAMA_HOST": urlparse(host).netloc}
        subprocess.run(["ollama", "pull", model], check=True, env=env)
        pulled = True
    os.environ["LLM_MODEL"] = model
    return {"host": host, "model": model, "started": started, "pulled": pulled, "models": _models(host)}
