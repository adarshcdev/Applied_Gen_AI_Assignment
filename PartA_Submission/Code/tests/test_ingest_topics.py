"""Chunk `topic` must be an ontology/ontology.yaml topic id (what the retriever routes on) or 'unknown'."""
import json
from pathlib import Path

import pytest
import yaml

from src.ingest.pipeline import TOPIC_PATTERNS, topic_of

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY_IDS = set(yaml.safe_load((ROOT / "ontology" / "ontology.yaml").read_text())["topics"])


def test_topic_map_is_the_ontology():
    assert set(TOPIC_PATTERNS) == ONTOLOGY_IDS


def test_topic_of_emits_ontology_ids():
    assert topic_of("Rotate IAM access keys and enforce MFA for privileged roles") == "iam"
    assert topic_of("Encrypt data at rest with KMS key rotation") == "encryption"
    assert topic_of("lorem ipsum dolor") == "unknown"


@pytest.mark.parametrize("name", ["chunks.jsonl", "chunks_fixed.jsonl"])
def test_every_chunk_topic_is_ontology_id(name):
    path = ROOT / "data" / name
    if not path.exists():
        pytest.skip(f"{name} not built")
    bad = {}
    with open(path) as f:
        for line in f:
            t = json.loads(line)["topic"]
            if t not in ONTOLOGY_IDS and t != "unknown":
                bad[t] = bad.get(t, 0) + 1
    assert not bad, f"non-ontology topics in {name}: {bad}"
