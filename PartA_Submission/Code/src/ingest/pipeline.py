"""Ingestion: corpus/raw/*.pdf|*.pptx -> data/chunks.jsonl (+ data/assets/*.png, data/preprocessing_record.json).

python -m src.ingest.pipeline --input corpus/raw --out data/chunks.jsonl [--chunking structural|fixed|both]
Notebook: from src.ingest.pipeline import run; run("corpus/raw", "data/chunks.jsonl", chunking="both")

structural -> --out as given; fixed -> <out stem>_fixed.jsonl. `both` (default) extracts once, writes both.
"""
import argparse
import csv
import hashlib
import json
import logging
import os
import re
import time
from collections import Counter
from pathlib import Path

import tiktoken
from tqdm.auto import tqdm

from src.ingest import extract
from src.ingest.extract import describe_image, extract_pdf, extract_pptx, vlm_caption

log = logging.getLogger("ingest")
ENC = tiktoken.get_encoding("cl100k_base")
FIXED_SIZE, FIXED_OVERLAP, STRUCT_MAX, MIN_TOK = 512, 64, 400, 50

ONTOLOGY = Path(__file__).resolve().parents[2] / "ontology" / "ontology.yaml"


def _topic_patterns() -> dict:
    """Topic ids + keywords come from ontology/ontology.yaml (single source of truth shared with the retriever's
    routing), matched case-insensitively on word boundaries like rag.retriever.route()."""
    import yaml
    topics = yaml.safe_load(ONTOLOGY.read_text())["topics"]
    return {tid: [re.compile(rf"\b{re.escape(kw.lower())}\b") for kw in v["keywords"]] for tid, v in topics.items()}


TOPIC_PATTERNS = _topic_patterns()


def ntok(s: str) -> int:
    return len(ENC.encode(s))


def topic_of(text: str) -> str:
    """Ontology topic id with the most keyword occurrences (ties -> ontology order), or 'unknown'."""
    t = text.lower()
    hits = {k: sum(len(p.findall(t)) for p in ps) for k, ps in TOPIC_PATTERNS.items()}
    best = max(hits, key=hits.get)
    return best if hits[best] else "unknown"


def load_inventory(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as f:
        return {r["doc_id"]: r for r in csv.DictReader(f)}


def doc_meta(path: Path, file_type: str, inv: dict, pdf_meta: dict) -> dict:
    row = inv.get(path.stem, {})
    name = path.name.lower()
    publisher = row.get("publisher") or next((p for p in ("NIST", "AWS", "CISA", "NSA", "ENISA", "CSA")
                                              if p.lower() in name), "unknown")
    year = row.get("year") or (re.search(r"(19|20)\d\d", pdf_meta.get("creationDate", "")) or [None])[0]
    doc_type = row.get("doc_type") or ("presentation" if file_type == "pptx" else "guide")
    return {"doc_type": doc_type, "publisher": publisher, "year": int(year) if year else None, "sensitivity": "public"}


# ---------------------------------------------------------------- chunking (text modality only)

def _windows(tokens, size, step):
    for s in range(0, max(len(tokens) - (size - step), 1), step):
        yield s, tokens[s:s + size]


def chunk_fixed(texts):
    """Naive baseline: 512-token windows, 64 overlap, over the whole doc's text; page/section = window start."""
    toks, where = [], []
    for el in texts:
        t = ENC.encode(el["text"] + "\n")
        toks += t
        where += [(el["page"], el["section"])] * len(t)
    if not toks:  # e.g. an image-only deck
        return
    for s, w in _windows(toks, FIXED_SIZE, FIXED_SIZE - FIXED_OVERLAP):
        yield {"page": where[s][0], "section": where[s][1], "text": ENC.decode(w).strip()}


def chunk_structural(texts, file_type):
    """Blocks grouped by heading (PDF) or slide (PPTX), flushed before exceeding STRUCT_MAX tokens."""
    buf, buf_tok, key = [], 0, None

    def flush():
        if buf:
            yield {"page": buf[0]["page"], "section": buf[0]["section"], "text": "\n".join(b["text"] for b in buf)}

    for el in texts:
        k = (el["section"], el["page"] if file_type == "pptx" else None)
        n = ntok(el["text"])
        new_slide = key is not None and k[1] != key[1]
        # a heading-only buffer (<MIN_TOK) rides along into the next section instead of becoming a tiny chunk
        too_big = buf and ntok("\n".join([b["text"] for b in buf] + [el["text"]])) > STRUCT_MAX
        if new_slide or too_big or (k != key and buf_tok >= MIN_TOK):
            yield from flush()
            buf, buf_tok = [], 0
        key = k
        if n > STRUCT_MAX:  # one oversized block: hard split
            for _, w in _windows(ENC.encode(el["text"]), STRUCT_MAX, STRUCT_MAX):
                yield {"page": el["page"], "section": el["section"], "text": ENC.decode(w)}
            continue
        buf.append(el)
        buf_tok += n
    yield from flush()


def split_table(text, limit):
    """Tables over the limit are split by rows, repeating the caption + header rows."""
    if ntok(text) <= limit:
        return [text]
    lines = text.split("\n")
    head, rows = lines[:3], lines[3:]  # caption, header, separator
    parts, cur = [], []
    for r in rows:
        if cur and ntok("\n".join(head + cur + [r])) > limit:
            parts.append("\n".join(head + cur))
            cur = []
        cur.append(r)
    return parts + ["\n".join(head + cur)] if cur else parts


# ---------------------------------------------------------------- per doc

def extract_doc(path: Path, assets: Path, stats: Counter, errors: list):
    """Returns (doc_meta source dict, text elements, finished table/image items). Image text built once for all modes."""
    ft = path.suffix.lower().lstrip(".")
    elements, meta = (extract_pdf if ft == "pdf" else extract_pptx)(str(path), stats, errors)
    texts = [e for e in elements if e["modality"] == "text"]
    others, img_idx = [], 0
    for e in elements:
        if e["modality"] == "image":
            if "labels" in e:  # vector diagram: labels are exact text-layer text
                text = e["caption"] + (f"\nDiagram labels: {e['labels']}" if e["labels"] else "")
                try:
                    desc = vlm_caption(e["png"])
                    text += f"\nDescription: {desc}" if desc else ""
                except Exception as ex:
                    errors.append(f"vlm: {ex}")
            else:
                text = describe_image(e["png"], e["caption"], stats, errors)
            if text == e["caption"] and text.startswith(("Figure on page", "Picture on slide")):  # generic caption only, nothing to embed
                stats["skipped_images"] += 1
                continue
            cid = chunk_id(path.stem, e["page"], "image", img_idx)
            img_idx += 1
            (assets / f"{cid}.png").write_bytes(e["png"])
            others.append({**e, "text": text, "chunk_id": cid, "asset_path": f"data/assets/{cid}.png"})
        elif e["modality"] == "table":
            others.append(e)
    return ft, meta, texts, others


def chunk_id(doc_id, page, modality, idx):
    return hashlib.sha1(f"{doc_id}|{page}|{modality}|{idx}".encode()).hexdigest()[:16]


def build_records(path: Path, ft, meta_base, texts, others, mode, source_file):
    limit = FIXED_SIZE if mode == "fixed" else STRUCT_MAX
    chunks = chunk_fixed(texts) if mode == "fixed" else chunk_structural(texts, ft)
    idx = Counter()
    recs = []

    def rec(page, modality, text, section, bbox=None, cid=None, asset=None):
        if not text.strip():
            return
        cid = cid or chunk_id(path.stem, page, modality, idx[modality])
        idx[modality] += 1
        recs.append({"chunk_id": cid, "doc_id": path.stem, "source_file": source_file, "file_type": ft,
                     "page": page, "modality": modality, "text": text, "section": section, **meta_base,
                     "topic": topic_of(section + " " + text), "token_count": ntok(text),
                     "bbox": [round(v, 1) for v in bbox] if bbox else None, "asset_path": asset})
        recs[-1] = {k: recs[-1][k] for k in RECORD_KEYS}

    for c in chunks:
        rec(c["page"], "text", c["text"], c["section"])
    for e in others:
        if e["modality"] == "image":
            rec(e["page"], "image", e["text"], e["section"], e["bbox"], e["chunk_id"], e["asset_path"])
        else:
            for part in split_table(e["text"], limit):
                rec(e["page"], "table", part, e["section"], e["bbox"])
    return recs


RECORD_KEYS = ["chunk_id", "doc_id", "source_file", "file_type", "page", "modality", "text", "section", "doc_type",
               "topic", "publisher", "year", "sensitivity", "token_count", "bbox", "asset_path"]


def run(input_dir="corpus/raw", out="data/chunks.jsonl", chunking="both", inventory=None, limit=None):
    """Ingest every PDF/PPTX under input_dir. chunking: structural | fixed | both. Returns the preprocessing record."""
    if chunking not in ("structural", "fixed", "both"):
        raise ValueError(f"chunking must be structural|fixed|both, got {chunking!r}")
    modes = ("structural", "fixed") if chunking == "both" else (chunking,)
    input_dir, out = Path(input_dir), Path(out)
    assets = out.parent / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    inv = load_inventory(Path(inventory) if inventory else input_dir.parent / "inventory.csv")
    outs = {m: out if m == "structural" else out.with_name(f"{out.stem}_{m}{out.suffix}") for m in modes}
    files = sorted(p for p in input_dir.rglob("*") if p.suffix.lower() in (".pdf", ".pptx"))[:limit]
    record = {"config": {"input": str(input_dir), "outputs": {m: str(p) for m, p in outs.items()},
                         "fixed": [FIXED_SIZE, FIXED_OVERLAP], "structural_max": STRUCT_MAX,
                         "vlm_model": os.getenv("VLM_MODEL")}, "docs": {}}
    cache_path = out.parent / "ocr_cache.json"
    if cache_path.exists():
        extract.OCR_CACHE.update(json.loads(cache_path.read_text()))
    fhs = {m: p.open("w", encoding="utf-8") for m, p in outs.items()}
    bar = tqdm(files, desc="ingest", unit="doc")
    try:
        for path in bar:
            bar.set_postfix_str(path.name[:40])
            t0, stats, errors = time.time(), Counter(), []
            entry = {"file": str(path)}
            try:
                ft, meta, texts, others = extract_doc(path, assets, stats, errors)
                meta_base = doc_meta(path, ft, inv, meta)
                try:
                    source_file = str(path.resolve().relative_to(Path.cwd()))
                except ValueError:
                    source_file = str(path)
                # build every mode before writing any, so a failure never leaves a doc in one file only
                by_mode = {m: build_records(path, ft, meta_base, texts, others, m, source_file) for m in modes}
                for m, recs in by_mode.items():
                    for r in recs:
                        fhs[m].write(json.dumps(r, ensure_ascii=False) + "\n")
                    entry[f"chunks_{m}"] = dict(Counter(r["modality"] for r in recs))
            except Exception as e:  # a bad file is logged and skipped, never kills the run
                log.exception("failed %s", path)
                errors.append(f"fatal: {type(e).__name__}: {e}")
            entry.update(pages=stats["pages"], ocr_images=stats["ocr_images"], ocr_cache_hits=stats["ocr_cache_hits"],
                         skipped_images=stats["skipped_images"],
                         errors=errors, seconds=round(time.time() - t0, 2))
            record["docs"][path.stem] = entry
            cache_path.write_text(json.dumps(extract.OCR_CACHE))  # per doc, so an interrupted run keeps its OCR
            log.info("%s: %s", path.name, {k: v for k, v in entry.items() if k != "errors"} | {"errors": len(errors)})
    finally:
        for fh in fhs.values():
            fh.close()

    docs = record["docs"].values()
    totals = {"docs": len(record["docs"]), "docs_failed": sum(any(e.startswith("fatal") for e in d["errors"]) for d in docs),
              "pages": sum(d["pages"] for d in docs), "ocr_images": sum(d["ocr_images"] for d in docs),
              "ocr_cache_hits": sum(d["ocr_cache_hits"] for d in docs),
              "skipped_images": sum(d["skipped_images"] for d in docs), "errors": sum(len(d["errors"]) for d in docs),
              "seconds": round(sum(d["seconds"] for d in docs), 1)}
    for m in modes:
        c = Counter()
        for d in docs:
            c.update(d.get(f"chunks_{m}", {}))
        totals[f"chunks_{m}"] = dict(c)
    record["totals"] = totals
    (out.parent / "preprocessing_record.json").write_text(json.dumps(record, indent=2))
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default="corpus/raw")
    ap.add_argument("--out", default="data/chunks.jsonl")
    ap.add_argument("--chunking", choices=["structural", "fixed", "both"], default="both")
    ap.add_argument("--inventory", help="default: <input>/../inventory.csv")
    ap.add_argument("--limit", type=int, help="only the first N files (debug)")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    rec = run(a.input, a.out, a.chunking, a.inventory, a.limit)
    print(json.dumps(rec["totals"], indent=2))


if __name__ == "__main__":
    main()
