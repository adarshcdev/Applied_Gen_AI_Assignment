"""Per-file extraction: PDF (PyMuPDF) and PPTX (python-pptx) -> list of elements.

An element is a dict: page, modality (text|table|image), text, section, bbox, png (bytes, images only).
Chunking/metadata live in pipeline.py.
"""
import base64
import hashlib
import io
import json
import os
import re
import urllib.request
from collections import Counter

import numpy as np
import pymupdf
from PIL import Image

# pymupdf-layout (pulled in by pymupdf4llm) runs an ONNX layout model on every page inside find_tables: 2-3x
# slower for about the same tables. Same switch pymupdf4llm.use_layout(False) flips.
pymupdf._layout_enabled = False

OCR_MAX_SIDE = 1600
MIN_IMG_PX = 150        # skip images smaller than this on either side
LOGO_REPEAT_PAGES = 3   # same image bytes on >= this many pages => logo/decoration
TOC_RE = re.compile(r"(\.\s?){5,}\s*[\divxlc]+\s*$", re.I)  # table-of-contents dot leaders
CAPTION_RE = re.compile(r"^\s*(figure|fig\.|table|exhibit|chart)\s*\d*", re.I)

_ocr = None
OCR_CACHE = {}  # md5(png) -> text; pipeline.run loads/saves it as data/ocr_cache.json


def ocr_png(png: bytes, stats: Counter = None) -> str:
    key = hashlib.md5(png).hexdigest()
    if key in OCR_CACHE:
        if stats is not None:
            stats["ocr_cache_hits"] += 1
        return OCR_CACHE[key]
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    img = Image.open(io.BytesIO(png)).convert("RGB")
    img.thumbnail((OCR_MAX_SIDE, OCR_MAX_SIDE))  # ~35% faster OCR on big scans, <1% text lost
    img = np.array(img)
    result, _ = _ocr(img)
    OCR_CACHE[key] = " ".join(r[1] for r in (result or []) if r[2] >= 0.5).strip()
    return OCR_CACHE[key]


def vlm_caption(png: bytes) -> str:
    """Optional: describe an image with a VLM on an OpenAI-compatible endpoint. Off unless VLM_MODEL is set."""
    model = os.getenv("VLM_MODEL")
    if not model:
        return ""
    base = os.getenv("VLM_BASE_URL") or os.getenv("LLM_BASE_URL") or "http://localhost:11434/v1"
    body = {"model": model, "max_tokens": 200, "messages": [{"role": "user", "content": [
        {"type": "text", "text": "Describe this figure from a cloud security document in 2-3 factual sentences."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png).decode()}}]}]}
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json",
                                  "Authorization": "Bearer " + os.getenv("LLM_API_KEY", "none")})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()


def describe_image(png: bytes, caption: str, stats: Counter, errors: list) -> str:
    try:
        ocr = ocr_png(png, stats)
        stats["ocr_images"] += 1
    except Exception as e:  # OCR failure must not drop the doc
        ocr, _ = "", errors.append(f"ocr: {e}")
    try:
        desc = vlm_caption(png)
    except Exception as e:
        desc, _ = "", errors.append(f"vlm: {e}")
    parts = [caption, f"Description: {desc}" if desc else "", f"OCR text: {ocr}" if ocr else ""]
    return "\n".join(p for p in parts if p)


def rows_to_markdown(rows) -> str:
    rows = [[re.sub(r"\s+", " ", str(c or "")).strip().replace("|", "\\|") for c in r] for r in rows]
    if not rows:
        return ""
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * n]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows[1:]])


# ---------------------------------------------------------------- PDF

def _overlap(a, b) -> float:
    """Fraction of rect a covered by rect b."""
    a, b = pymupdf.Rect(a), pymupdf.Rect(b)
    return (a & b).get_area() / a.get_area() if a.get_area() else 0.0


def _caption_near(blocks, rect, page_no, kind, section):
    """Nearest 'Figure n'/'Table n' text block within 60pt above/below rect, else a generic caption."""
    best = None
    for b in blocks:
        txt = b["text"]
        if not CAPTION_RE.match(txt):
            continue
        dist = min(abs(b["bbox"][1] - rect[3]), abs(rect[1] - b["bbox"][3]))
        if dist < 60 and (best is None or dist < best[0]):
            best = (dist, txt)
    return best[1][:300] if best else f"{kind} on page {page_no}" + (f" ({section})" if section else "")


def _norm(text):
    return re.sub(r"[\d\s]+", " ", text).strip().lower()


def _doc_stats(doc):
    """Text-only dict per page (reused by the main pass), body font size (most chars),
    and running headers/footers (block text, digits ignored, on >=30% of pages)."""
    sizes, seen, dicts = Counter(), Counter(), []
    for page in doc:
        texts = set()
        dicts.append(page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"])  # no image bytes
        for b in dicts[-1]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    sizes[round(s["size"])] += len(s["text"])
            texts.add(_norm(" ".join(s["text"] for line in b.get("lines", []) for s in line["spans"])))
        seen.update(texts)
    body = sizes.most_common(1)[0][0] if sizes else 10.0
    return dicts, body, {t for t, n in seen.items() if t and n >= 3 and n >= 0.3 * len(doc)}


def extract_pdf(path, stats: Counter, errors: list):
    doc = pymupdf.open(path)
    stats["pages"] = len(doc)
    page_blocks, body, running = _doc_stats(doc)

    # pass 1: raw image stream hash -> pages, to drop logos/decorations repeated across pages (no decoding)
    img_hash, img_pages = {}, {}
    for page in doc:
        for img in page.get_images(full=True):
            xref = img[0]
            if xref not in img_hash:
                img_hash[xref] = hashlib.md5(doc.xref_stream_raw(xref) or b"").hexdigest()
            img_pages.setdefault(img_hash[xref], set()).add(page.number)

    section, out = "", []
    for page in doc:
        p = page.number + 1
        page_area = page.rect.get_area()
        blocks = []
        for b in page_blocks[page.number]:
            if b["type"] != 0:
                continue
            spans = [s for line in b["lines"] for s in line["spans"] if s["text"].strip()]
            text = " ".join(" ".join(s["text"] for s in line["spans"]) for line in b["lines"]).strip()
            if spans and text and _norm(text) not in running and not TOC_RE.search(text):
                blocks.append({"bbox": b["bbox"], "text": re.sub(r"\s+", " ", text),
                               "size": max(s["size"] for s in spans), "bold": all(s["flags"] & 16 for s in spans)})

        taken = []  # rects whose text is represented by a table/figure chunk
        # ruled tables and vector diagrams need drawings; most prose pages have only a header/footer rule
        has_vectors = len(page.get_cdrawings()) >= 4
        try:
            for t in (page.find_tables().tables if has_vectors else []):
                if t.row_count < 2 or t.col_count < 2:
                    continue
                rows = t.extract()
                keep = [j for j in range(t.col_count) if any(r[j] for r in rows if j < len(r))]
                md = rows_to_markdown([[r[j] if j < len(r) else "" for j in keep] for r in rows])
                cap = _caption_near(blocks, t.bbox, p, "Table", section)
                out.append({"page": p, "modality": "table", "text": f"{cap}\n{md}", "section": section,
                            "bbox": list(t.bbox)})
                taken.append(t.bbox)
        except Exception as e:
            errors.append(f"p{p} tables: {e}")

        # raster images
        try:
            for img in page.get_images(full=True):
                xref, w, h = img[0], img[2], img[3]
                if w < MIN_IMG_PX or h < MIN_IMG_PX or len(img_pages[img_hash[xref]]) >= LOGO_REPEAT_PAGES:
                    stats["skipped_images"] += 1
                    continue
                rects = page.get_image_rects(xref)
                rect = rects[0] if rects else page.rect
                pix = pymupdf.Pixmap(doc, xref)
                if pix.colorspace is None:  # stencil mask, no picture of its own
                    stats["skipped_images"] += 1
                    continue
                if pix.n - pix.alpha >= 4 or pix.alpha:  # CMYK / alpha -> RGB for PNG
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                out.append({"page": p, "modality": "image", "png": pix.tobytes("png"), "section": section,
                            "bbox": list(rect), "caption": _caption_near(blocks, rect, p, "Figure", section)})
        except Exception as e:
            errors.append(f"p{p} images: {e}")

        # vector diagrams: render the drawing cluster, take its labels from the text layer (exact, no OCR)
        try:
            for r in (page.cluster_drawings() if has_vectors else []):
                if r.width < 100 or r.height < 100 or r.get_area() > 0.6 * page_area:
                    continue
                if any(_overlap(r, t) > 0.5 for t in taken):
                    continue
                labels = " ".join(b["text"] for b in blocks if _overlap(b["bbox"], r) > 0.7)
                png = page.get_pixmap(clip=r, dpi=150).tobytes("png")
                cap = _caption_near(blocks, r, p, "Figure", section)
                out.append({"page": p, "modality": "image", "png": png, "section": section, "bbox": list(r),
                            "caption": cap, "labels": labels})
                taken.append(r)
        except Exception as e:
            errors.append(f"p{p} drawings: {e}")

        for b in blocks:
            if any(_overlap(b["bbox"], t) > 0.5 for t in taken):
                continue  # already inside a table/diagram chunk
            if len(b["text"]) < 150 and (b["size"] >= body + 1.5 or b["bold"]) and not CAPTION_RE.match(b["text"]):
                section = b["text"]
            out.append({"page": p, "modality": "text", "text": b["text"], "section": section, "bbox": None})
    return out, doc.metadata or {}


# ---------------------------------------------------------------- PPTX

def _iter_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # GROUP
            yield from _iter_shapes(sh.shapes)
        else:
            yield sh


def _emu_bbox(sh):
    try:
        return [sh.left / 12700, sh.top / 12700, (sh.left + sh.width) / 12700, (sh.top + sh.height) / 12700]
    except TypeError:  # placeholders without explicit geometry
        return None


def extract_pptx(path, stats: Counter, errors: list):
    from pptx import Presentation
    prs = Presentation(path)
    stats["pages"] = len(prs.slides)

    blob_slides = Counter()
    for slide in prs.slides:
        for h in {hashlib.md5(sh.image.blob).hexdigest() for sh in _iter_shapes(slide.shapes)
                  if sh.shape_type == 13 and hasattr(sh, "image")}:
            blob_slides[h] += 1

    out = []
    for i, slide in enumerate(prs.slides, 1):
        try:
            title_sh = slide.shapes.title
            title = title_sh.text_frame.text.strip() if title_sh is not None and title_sh.has_text_frame else ""
            texts = []
            for sh in _iter_shapes(slide.shapes):
                if sh.has_text_frame and sh.text_frame.text.strip():
                    texts.append(sh.text_frame.text.strip())
                elif getattr(sh, "has_table", False) and sh.has_table:
                    rows = [[c.text for c in r.cells] for r in sh.table.rows]
                    out.append({"page": i, "modality": "table", "section": title, "bbox": _emu_bbox(sh),
                                "text": f"Table on slide {i}" + (f" ({title})" if title else "") + "\n" + rows_to_markdown(rows)})
                elif sh.shape_type == 13 and hasattr(sh, "image"):  # PICTURE
                    blob = sh.image.blob
                    w, h = Image.open(io.BytesIO(blob)).size
                    if w < MIN_IMG_PX or h < MIN_IMG_PX or blob_slides[hashlib.md5(blob).hexdigest()] >= LOGO_REPEAT_PAGES:
                        stats["skipped_images"] += 1
                        continue
                    buf = io.BytesIO()
                    Image.open(io.BytesIO(blob)).convert("RGB").save(buf, "PNG")
                    out.append({"page": i, "modality": "image", "png": buf.getvalue(), "section": title,
                                "bbox": _emu_bbox(sh), "caption": f"Picture on slide {i}" + (f" ({title})" if title else "")})
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
                texts.append("Speaker notes: " + slide.notes_slide.notes_text_frame.text.strip())
            if texts:
                text = "\n".join(texts).replace("\x0b", "\n")  # \x0b = PowerPoint soft line break
                out.append({"page": i, "modality": "text", "text": text, "section": title.replace("\x0b", " "),
                            "bbox": None})
        except Exception as e:
            errors.append(f"slide {i}: {e}")
    cp = prs.core_properties
    return out, {"title": cp.title or "", "creationDate": cp.created.isoformat() if cp.created else ""}
