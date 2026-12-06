from pathlib import Path
import re

PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
VERSION_PATTERN = re.compile(r"^v\d+\.\d+\.\d+$")


def list_prompts():
    return sorted(
        str(p.relative_to(PROMPT_DIR))
        for p in PROMPT_DIR.glob("*/*.txt")
    )


def get_prompt(name: str, version: str) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        raise ValueError("Invalid prompt name")

    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError("Invalid semantic version")

    path = PROMPT_DIR / name / f"{version}.txt"

    if not path.is_file():
        raise FileNotFoundError(path)

    return path.read_text(encoding="utf-8")


def latest_version(name: str) -> str:
    folder = PROMPT_DIR / name

    versions = [
        p.stem for p in folder.glob("v*.txt")
        if VERSION_PATTERN.fullmatch(p.stem)
    ]

    if not versions:
        raise FileNotFoundError(f"No versions found for {name}")

    return max(
        versions,
        key=lambda v: tuple(map(int, v[1:].split(".")))
    )
