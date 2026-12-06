"""Ingestion smoke test: builds one PDF + one PPTX (+ one corrupt file), runs both chunking modes, checks the schema."""
import io
import json
import os

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches

from src.ingest.pipeline import RECORD_KEYS, run


def _text_png(text):
    img = Image.new("RGB", (900, 220), "white")
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 48)
    except OSError:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 48)
        except OSError:
            font = ImageFont.load_default(size=48)
    ImageDraw.Draw(img).text((30, 80), text, fill="black", font=font)
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def _make_pdf(path):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "1 Zero Trust Basics", fontsize=18)
    page.insert_textbox(pymupdf.Rect(72, 90, 520, 200),
                        "Zero trust assumes no implicit trust is granted to assets based on network location. " * 4,
                        fontsize=10)
    x0, y0, cw, rh = 72, 220, 150, 20  # 3x2 ruled table
    for i in range(4):
        page.draw_line((x0, y0 + i * rh), (x0 + 2 * cw, y0 + i * rh))
    for j in range(3):
        page.draw_line((x0 + j * cw, y0), (x0 + j * cw, y0 + 3 * rh))
    for i, row in enumerate([["Control", "Owner"], ["MFA", "IAM team"], ["Logging", "SecOps"]]):
        for j, v in enumerate(row):
            page.insert_text((x0 + j * cw + 4, y0 + i * rh + 14), v, fontsize=10)
    page.insert_image(pymupdf.Rect(72, 320, 522, 430), stream=_text_png("Policy Decision Point"))
    doc.save(path)


def _make_pptx(path):
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Least Privilege"
    s.placeholders[1].text = "Grant only the access needed."
    s.notes_slide.notes_text_frame.text = "Mention MFA."
    t = s.shapes.add_table(2, 2, Inches(1), Inches(4), Inches(4), Inches(1)).table
    for (r, c), v in zip([(0, 0), (0, 1), (1, 0), (1, 1)], ["Role", "Scope", "Admin", "Account"]):
        t.cell(r, c).text = v
    s.shapes.add_picture(io.BytesIO(_text_png("Access Review")), Inches(5), Inches(4), Inches(4))
    prs.save(path)


def test_pipeline(tmp_path):
    raw = tmp_path / "corpus" / "raw"
    raw.mkdir(parents=True)
    _make_pdf(raw / "sample_nist.pdf")
    _make_pptx(raw / "sample_deck.pptx")
    (raw / "broken.pdf").write_bytes(b"not a pdf")
    img_only = Presentation()  # no text at all: must not crash the fixed chunker
    img_only.slides.add_slide(img_only.slide_layouts[6]).shapes.add_picture(io.BytesIO(_text_png("Firewall")), 0, 0)
    img_only.save(raw / "image_only.pptx")
    out = tmp_path / "data" / "chunks.jsonl"

    os.environ.pop("VLM_MODEL", None)
    rec = run(raw, out)

    assert "fatal" in rec["docs"]["broken"]["errors"][0]  # bad file logged, run continued
    assert rec["docs"]["image_only"]["errors"] == [] and rec["docs"]["image_only"]["chunks_fixed"] == {"image": 1}
    for path in (out, out.with_name("chunks_fixed.jsonl")):
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        assert all(list(r) == RECORD_KEYS for r in rows)
        assert len({r["chunk_id"] for r in rows}) == len(rows)
        by = {(r["file_type"], r["modality"]) for r in rows}
        assert by >= {("pdf", "text"), ("pdf", "table"), ("pdf", "image"),
                      ("pptx", "text"), ("pptx", "table"), ("pptx", "image")}, by
        pdf_text = " ".join(r["text"] for r in rows if r["file_type"] == "pdf" and r["modality"] == "text")
        assert "IAM team" not in pdf_text  # table text not double counted
        table = next(r for r in rows if r["file_type"] == "pdf" and r["modality"] == "table")
        assert "| MFA | IAM team |" in table["text"]
        img = next(r for r in rows if r["file_type"] == "pdf" and r["modality"] == "image")
        assert "Policy" in img["text"]
        assert (out.parent / "assets" / f"{img['chunk_id']}.png").exists()
        deck = [r for r in rows if r["doc_id"] == "sample_deck"]
        assert all(r["section"] == "Least Privilege" and r["page"] == 1 for r in deck)
        assert any("Speaker notes: Mention MFA." in r["text"] for r in deck)
        assert any("Access" in r["text"] for r in deck if r["modality"] == "image")
        assert next(r for r in rows if r["file_type"] == "pdf" and r["modality"] == "text")["section"] == "1 Zero Trust Basics"
    assert rec["totals"]["ocr_images"] + rec["totals"]["ocr_cache_hits"] == 3
    assert (out.parent / "preprocessing_record.json").exists()
