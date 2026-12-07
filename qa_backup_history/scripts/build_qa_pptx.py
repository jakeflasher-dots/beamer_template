#!/usr/bin/env python3
"""
Build the Separate 102-Slide 4K PowerPoint Oral-Defense Q&A Deck:
  Output: presentation/final_defense/qa_defense/final_defense_qa_slides.pptx

Pairs every 4K UHD (3840 x 2160) defense slide with its anticipated
Adversarial Committee Question, Verbatim Spoken Candidate Answer, and
1X / 1.5X / 2.5X audio timestamps directly inside PowerPoint Speaker Notes
(Presenter View + Notes Pages), plus searchable Outline slide titles for
instant Ctrl+S / Ctrl+F jumping when a committee member asks about a page.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Emu, Inches, Pt

QA_ROOT = Path(__file__).resolve().parents[1]
FINAL_ROOT = QA_ROOT.parent
CACHE_4K_DIR = FINAL_ROOT / "slides" / "preview_4k"

SLIDE_W_EMU = Emu(12192000)
SLIDE_H_EMU = Emu(6858000)

NAVY = RGBColor(0x00, 0x33, 0x66)
ORANGE = RGBColor(0xD9, 0x5F, 0x0E)
INK = RGBColor(0x0F, 0x17, 0x2A)
TEAL = RGBColor(0x0D, 0x8A, 0x72)

SENT_SPLIT_RE = re.compile(
    r"(?<!\bProf)(?<!\bDr)(?<!\bvs)(?<!\bFig)(?<!\bEq)(?<!\bCh)(?<=[.!?])\s+"
)


def clean_slide_title(raw_title: str) -> str:
    """Strip redundant 'Slide X / 101: ' or 'Title Cover — ' prefixes and clean LaTeX math tokens."""
    title = raw_title.strip()
    if title.startswith("Title Cover — "):
        title = title[len("Title Cover — "):].strip()
    elif title.startswith("Title Cover: "):
        title = title[len("Title Cover: "):].strip()
    elif ":" in title:
        prefix, rest = title.split(":", 1)
        if "Slide" in prefix or "PDF p." in prefix:
            title = rest.strip()
    title = title.replace("--", "–")
    title = title.replace("F_2", "F₂")
    title = title.replace("<1.08x", "< 1.08×")
    if title == "Chapter 4 Section Cover":
        title = "Intra-Region CPU Trace Pruning (VitaBeta)"
    return title


def shorten_part(part: str) -> str:
    part = part.replace(" (Tab-RD)", ": Tab-RD")
    part = part.replace(" (VitaBeta)", ": VitaBeta")
    part = part.replace(" (GPUsim)", ": GPUsim")
    return part


def load_4k_pngs_readonly(expected_pages: int) -> list[Path]:
    existing = sorted(CACHE_4K_DIR.glob("page-*.png"))
    if len(existing) != expected_pages:
        raise RuntimeError(
            f"Expected {expected_pages} cached 4K PNGs in {CACHE_4K_DIR}, found {len(existing)}"
        )
    for check_p in (existing[0], existing[-1]):
        with Image.open(check_p) as im:
            if im.size != (3840, 2160):
                raise RuntimeError(f"Unexpected raster size {im.size} on {check_p.name}")
    print(f"[1b/3] Reusing {len(existing)} cached 4K UHD (3840x2160) PNGs read-only from {CACHE_4K_DIR.relative_to(FINAL_ROOT)}...")
    return existing


def configure_notes_geometry(container) -> None:
    for ph in container.placeholders:
        ptype = ph.placeholder_format.type
        if ptype == PP_PLACEHOLDER.SLIDE_IMAGE:
            ph.left = Inches(0.75)
            ph.top = Inches(0.50)
            ph.width = Inches(6.00)
            ph.height = Inches(3.375)
        elif ptype == PP_PLACEHOLDER.BODY:
            ph.left = Inches(0.55)
            ph.top = Inches(4.05)
            ph.width = Inches(6.40)
            ph.height = Inches(5.35)


def set_hidden_outline_title(slide, page: int, total: int, part: str, title: str) -> None:
    title_shape = slide.shapes.title
    if title_shape is None:
        return
    title_shape.left = Inches(0.50)
    title_shape.top = Inches(0.20)
    title_shape.width = Inches(10.00)
    title_shape.height = Inches(0.40)
    tf = title_shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = f"[{page}/{total} · {part}] {title}"
    run.font.name = "Calibri"
    run.font.size = Pt(9)


def format_mmss(seconds: float) -> str:
    total_sec = int(round(seconds))
    if total_sec >= 3600:
        h = total_sec // 3600
        m = (total_sec % 3600) // 60
        s = total_sec % 60
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{total_sec // 60:02d}:{total_sec % 60:02d}"

TIMING_JSON = QA_ROOT / "audio" / "qa_timing_metadata.json"
OUT_QA_PPTX = QA_ROOT / "final_defense_qa_slides.pptx"
CRIMSON = RGBColor(0x99, 0x1B, 0x1B)


def populate_qa_notes(slide, rec: dict, total: int, next_title: str | None) -> None:
    notes_slide = slide.notes_slide
    configure_notes_geometry(notes_slide)
    tf = notes_slide.notes_text_frame
    tf.clear()
    tf.word_wrap = True

    part = shorten_part(rec["part"])
    title = clean_slide_title(rec["slide_title"])
    s1 = rec["start_1x_sec"]
    e1 = rec["end_1x_sec"]
    ts_1x = f"{format_mmss(s1)}–{format_mmss(e1)}"
    ts_15x = f"{format_mmss(s1 / 1.5)}–{format_mmss(e1 / 1.5)}"
    ts_25x = f"{format_mmss(s1 / 2.5)}–{format_mmss(e1 / 2.5)}"

    # 1. Header Bar
    p_hdr = tf.paragraphs[0]
    p_hdr.space_before = Pt(0)
    p_hdr.space_after = Pt(6)
    r_meta = p_hdr.add_run()
    r_meta.text = f"[Q&A {rec['page']}/{total} · {part} · 1X {ts_1x} | 1.5X {ts_15x} | 2.5X {ts_25x}]  "
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(10.5)
    r_meta.font.bold = True
    r_meta.font.color.rgb = NAVY

    r_title = p_hdr.add_run()
    r_title.text = title
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(10.5)
    r_title.font.bold = True
    r_title.font.color.rgb = ORANGE

    # 2. Examiner Question
    p_q = tf.add_paragraph()
    p_q.space_before = Pt(2)
    p_q.space_after = Pt(7)
    p_q.line_spacing = 1.18

    r_qlbl = p_q.add_run()
    r_qlbl.text = "Q (Committee):  "
    r_qlbl.font.name = "Calibri"
    r_qlbl.font.size = Pt(12.5)
    r_qlbl.font.bold = True
    r_qlbl.font.color.rgb = CRIMSON

    r_qtxt = p_q.add_run()
    r_qtxt.text = rec["question"].strip()
    r_qtxt.font.name = "Calibri"
    r_qtxt.font.size = Pt(12.5)
    r_qtxt.font.bold = True
    r_qtxt.font.color.rgb = NAVY

    # 3. Numbered Candidate Answer Beats
    a_sents = [s.strip() for s in SENT_SPLIT_RE.split(rec["answer"].strip()) if s.strip()]
    for idx, sent in enumerate(a_sents, start=1):
        p_a = tf.add_paragraph()
        p_a.space_before = Pt(0)
        p_a.space_after = Pt(5)
        p_a.line_spacing = 1.20

        r_num = p_a.add_run()
        r_num.text = f"A{idx}.  "
        r_num.font.name = "Calibri"
        r_num.font.size = Pt(13)
        r_num.font.bold = True
        r_num.font.color.rgb = TEAL

        r_txt = p_a.add_run()
        r_txt.text = sent
        r_txt.font.name = "Calibri"
        r_txt.font.size = Pt(13)
        r_txt.font.bold = False
        r_txt.font.color.rgb = INK

    # 4. Next-Page Cue
    p_next = tf.add_paragraph()
    p_next.space_before = Pt(3)
    p_next.space_after = Pt(0)
    r_next = p_next.add_run()
    if next_title is not None:
        r_next.text = f"▸ Next Q&A ({rec['page'] + 1}/{total}): {next_title}"
    else:
        r_next.text = "▸ End of 102-Page Oral Defense Q&A Deck — Full Proofs & Citations in ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md"
    r_next.font.name = "Calibri"
    r_next.font.size = Pt(10.5)
    r_next.font.bold = True
    r_next.font.color.rgb = NAVY


def build_qa_pptx() -> None:
    if not TIMING_JSON.exists():
        raise FileNotFoundError(f"Missing {TIMING_JSON} — run synthesize_qa_audio.py first.")

    meta = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    pages = meta["pages"]
    total = len(pages)
    assert total == 102, f"Expected 102 Q&A records, got {total}"

    print(f"[1/3] Loaded {total} timestamped Q&A records from {TIMING_JSON.name}.")
    png_paths = load_4k_pngs_readonly(total)

    print(f"[2/3] Assembling 16:9 Q&A PowerPoint deck ({OUT_QA_PPTX.name})...")
    prs = Presentation()
    prs.slide_width = SLIDE_W_EMU
    prs.slide_height = SLIDE_H_EMU
    configure_notes_geometry(prs.notes_master)

    prs.core_properties.title = (
        "PhD Defense Oral Q&A Companion Deck (Pages 1–102) — Chengao SHI"
    )
    prs.core_properties.author = "Chengao SHI"
    prs.core_properties.subject = "HKUST & HKUST(GZ) PhD Thesis Defense — Adversarial Q&A Deck"
    prs.core_properties.comments = (
        "102-slide 4K UHD (3840x2160) Q&A deck with Examiner Question + "
        "Candidate Answer + 1X/1.5X/2.5X audio timestamps in Speaker Notes."
    )

    title_only_layout = prs.slide_layouts[5]
    cleaned_titles = [clean_slide_title(r["slide_title"]) for r in pages]

    for idx, (png_p, rec) in enumerate(zip(png_paths, pages)):
        slide = prs.slides.add_slide(title_only_layout)
        set_hidden_outline_title(
            slide,
            rec["page"],
            total,
            shorten_part(rec["part"]),
            cleaned_titles[idx],
        )
        slide.shapes.add_picture(
            str(png_p),
            left=Emu(0),
            top=Emu(0),
            width=SLIDE_W_EMU,
            height=SLIDE_H_EMU,
        )
        next_t = cleaned_titles[idx + 1] if idx + 1 < total else None
        populate_qa_notes(slide, rec, total, next_t)

    prs.save(str(OUT_QA_PPTX))

    print(f"[3/3] Verifying saved {OUT_QA_PPTX.name}...")
    check_prs = Presentation(str(OUT_QA_PPTX))
    assert len(check_prs.slides) == total
    for idx, (sld, rec, png_p) in enumerate(zip(check_prs.slides, pages, png_paths), start=1):
        assert len(sld.shapes) == 2
        pic = sld.shapes[-1]
        assert pic.left == 0 and pic.top == 0 and pic.width == SLIDE_W_EMU and pic.height == SLIDE_H_EMU
        assert hashlib.sha256(pic.image.blob).hexdigest() == hashlib.sha256(png_p.read_bytes()).hexdigest(), (
            f"Page {idx} embedded PNG SHA-256 mismatch!"
        )
        ntxt = sld.notes_slide.notes_text_frame.text
        assert "00:00–00:00" not in ntxt, f"Page {idx} has placeholder 00:00–00:00 timestamp!"
        assert rec["question"].strip() in ntxt, f"Page {idx} question missing from Q&A PPTX notes!"
        for sent in [s.strip() for s in SENT_SPLIT_RE.split(rec["answer"].strip()) if s.strip()]:
            assert sent in ntxt, f"Page {idx} answer sentence missing from Q&A PPTX notes: {sent}"
        assert "VitaBeta-alpha" not in ntxt and "VitaBeta-beta" not in ntxt

    size_mb = OUT_QA_PPTX.stat().st_size / (1024 * 1024)
    print(
        f"      Verified {OUT_QA_PPTX.name}: {total} slides (3840x2160 16:9), "
        f"100% Examiner Q + Candidate A Speaker Notes intact, {size_mb:.1f} MB."
    )


if __name__ == "__main__":
    build_qa_pptx()
