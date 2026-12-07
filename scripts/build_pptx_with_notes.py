#!/usr/bin/env python3
"""
Build the High-Fidelity 16:9 PowerPoint Deck with Stage-Ready Speaker Notes
for BOTH the Formal Defense (Slides 1..102) AND the Visual Q&A Appendix (Slides 103..132):
  Output: presentation/final_defense/final_defense_slides.pptx

Design:
  1. Visuals: Rasterizes final_defense_slides.pdf via pdftocairo at exact 4K UHD
     (3840 x 2160 px, ~610 DPI on 160x90mm Beamer canvas) and embeds each slide
     full-bleed on a native 16:9 Widescreen PowerPoint canvas (13.333" x 7.5").
     Guarantees 100% font, math, TikZ, and Matplotlib fidelity on every podium PC.
  2. Native Outline & Stage Slide-Jump Support: Uses PowerPoint's 'Title Only'
     layout (slide_layouts[5]) with each slide's numbered title placed behind the
     opaque full-bleed 4K image (z-order 0 behind z-order 1 picture), so PowerPoint
     Outline View, Ctrl+F Find, and Presenter View's Ctrl+S Go-To-Slide dialog show
     human-readable titles for all 102 formal slides + 30 Appendix Q&A slides.
  3. Transcript / Stage Notes (PPT 演讲者模式):
     - Formal Slides (1..102): Compact slide counter, chapter tag, 1X clock window,
       numbered 1-sentence-per-beat verbatim transcript (14 pt Calibri), and next-slide cue.
     - Appendix Q&A Slides (103..132): Appendix code & part tag, prominent
       "Committee Question:" callout block, numbered plain-English stage answer beats
       (14 pt Calibri), and quick-jump cue back to Slide 104 (Master Index).

Run via:
  uv run --with python-pptx --with pillow python3 scripts/build_pptx_with_notes.py
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Emu, Inches, Pt

FINAL_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = FINAL_ROOT / "final_defense_slides.pdf"
FORMAL_TRANSCRIPT_MD = FINAL_ROOT / "final_defense_transcript_en.md"
APPENDIX_TRANSCRIPT_MD = FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md"
OUT_PPTX = FINAL_ROOT / "final_defense_slides.pptx"
CACHE_4K_DIR = FINAL_ROOT / "slides" / "preview_4k"

# Exact 16:9 Widescreen PowerPoint canvas (13.3333" x 7.5")
SLIDE_W_EMU = Emu(12192000)
SLIDE_H_EMU = Emu(6858000)

# HKUST / MICS Academic Palette for Notes Page / Presenter View
NAVY = RGBColor(0x00, 0x33, 0x66)
ORANGE = RGBColor(0xD9, 0x5F, 0x0E)
INK = RGBColor(0x0F, 0x17, 0x2A)
TEAL = RGBColor(0x0D, 0x8A, 0x72)

FORMAL_HEADER_RE = re.compile(
    r"^PDF Page\s+(?P<page>\d+)\s+\((?P<part>.+)\)\s+—\s+"
    r"(?P<raw_title>.+?)\s+\[`(?P<ts>[^`]+)`,\s*`(?P<dur>[^`]+)`\]$"
)

APPENDIX_HEADER_RE = re.compile(
    r"^PDF Page\s+(?P<page>\d+)\s+\((?P<part>[^)]+)\)\s+[—–-]\s+(?P<raw_title>.+)$"
)

SENT_SPLIT_RE = re.compile(
    r"(?<!\bProf)(?<!\bDr)(?<!\bvs)(?<!\bFig)(?<!\bEq)(?<!\bCh)(?<!\bSec)(?<!\bNo)(?<=[.!?])\s+"
)


def clean_slide_title(raw_title: str) -> str:
    """Strip redundant 'Slide X / 101: ' or 'Title Cover — ' prefixes and clean LaTeX math tokens."""
    title = raw_title.strip()
    if title.startswith("Title Cover — "):
        title = title[len("Title Cover — ") :].strip()
    elif title.startswith("Title Cover: "):
        title = title[len("Title Cover: ") :].strip()
    elif ":" in title:
        prefix, rest = title.split(":", 1)
        if "Slide" in prefix or "PDF p." in prefix:
            title = rest.strip()
    title = title.replace("---", "—").replace("--", "–")
    title = title.replace("F_2", "F₂")
    title = title.replace("<1.08x", "< 1.08×")
    title = title.replace("`", "")
    if title == "Chapter 4 Section Cover":
        title = "Intra-Region CPU Trace Pruning (VitaBeta)"
    return title


def clean_spoken_markdown(text: str) -> str:
    """Convert inline markdown code/bold markers into clean readable stage text for PPT Presenter View."""
    text = text.replace("`", "")
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = text.replace("---", "—").replace("--", "–")
    text = text.replace("VitaBeta-alpha", "VitaBeta-α").replace("VitaBeta-beta", "VitaBeta-β")
    text = text.replace("F_2", "F₂")
    return re.sub(r"\s+", " ", text).strip()


def shorten_part(part: str) -> str:
    part = part.replace(" (Tab-RD)", ": Tab-RD")
    part = part.replace(" (VitaBeta)", ": VitaBeta")
    part = part.replace(" (GPUsim)", ": GPUsim")
    return part


def parse_formal_transcript(md_path: Path) -> list[dict]:
    text = md_path.read_text(encoding="utf-8")
    _, rest = text.split("\n---\n", 1)
    blocks = re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE)[1:]
    entries: list[dict] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        m = FORMAL_HEADER_RE.match(lines[0])
        if not m:
            raise ValueError(f"Unrecognized formal transcript header: {lines[0]}")
        body = " ".join(lines[1:]).strip()
        sentences = [s.strip() for s in SENT_SPLIT_RE.split(body) if s.strip()]
        dur_sec = round(float(m.group("dur").rstrip("s")))
        entries.append(
            {
                "is_appendix": False,
                "page": int(m.group("page")),
                "part": shorten_part(m.group("part")),
                "title": clean_slide_title(m.group("raw_title")),
                "ts": m.group("ts").replace(" - ", "–"),
                "dur_s": dur_sec,
                "question": None,
                "body": body,
                "sentences": sentences,
            }
        )
    return entries


def parse_appendix_transcript(md_path: Path) -> list[dict]:
    text = md_path.read_text(encoding="utf-8")
    _, rest = text.split("\n---\n", 1)
    blocks = re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE)[1:]
    entries: list[dict] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        m = APPENDIX_HEADER_RE.match(lines[0])
        if not m:
            raise ValueError(f"Unrecognized appendix transcript header: {lines[0]}")
        question = ""
        ans_lines = lines[1:]
        if ans_lines and ans_lines[0].startswith("**Committee Question:**"):
            q_raw = ans_lines[0][len("**Committee Question:**") :].strip()
            question = clean_spoken_markdown(q_raw)
            ans_lines = ans_lines[1:]
        body = clean_spoken_markdown(" ".join(ans_lines))
        sentences = [s.strip() for s in SENT_SPLIT_RE.split(body) if s.strip()]
        entries.append(
            {
                "is_appendix": True,
                "page": int(m.group("page")),
                "part": shorten_part(m.group("part").strip()),
                "title": clean_slide_title(m.group("raw_title")),
                "ts": "Q&A Appendix",
                "dur_s": 0,
                "question": question,
                "body": body,
                "sentences": sentences,
            }
        )
    return entries


def ensure_4k_pngs(pdf_path: Path, expected_pages: int) -> list[Path]:
    CACHE_4K_DIR.mkdir(parents=True, exist_ok=True)
    existing = sorted(CACHE_4K_DIR.glob("page-*.png"))
    pdf_mtime = pdf_path.stat().st_mtime
    if (
        len(existing) == expected_pages
        and all(p.stat().st_mtime >= pdf_mtime for p in existing)
    ):
        with Image.open(existing[0]) as im0, Image.open(existing[-1]) as im1:
            if im0.size == (3840, 2160) and im1.size == (3840, 2160):
                print(
                    f"[2/4] Reusing cached 4K UHD (3840x2160) PNGs from {CACHE_4K_DIR.relative_to(FINAL_ROOT)}..."
                )
                return existing

    print(f"[2/4] Rendering {expected_pages} PDF pages at 4K UHD (3840x2160) via pdftocairo...")
    for old_p in CACHE_4K_DIR.glob("page*.png"):
        old_p.unlink()
    subprocess.run(
        [
            "pdftocairo",
            "-png",
            "-scale-to-x",
            "3840",
            "-scale-to-y",
            "2160",
            str(pdf_path),
            str(CACHE_4K_DIR / "page"),
        ],
        check=True,
    )
    png_paths = sorted(CACHE_4K_DIR.glob("page-*.png"))
    if len(png_paths) != expected_pages:
        raise RuntimeError(
            f"Page count mismatch: rendered {len(png_paths)} PNGs vs {expected_pages} expected!"
        )
    for check_p in (png_paths[0], png_paths[-1]):
        with Image.open(check_p) as im:
            if im.size != (3840, 2160):
                raise RuntimeError(f"Unexpected raster size {im.size} on {check_p.name}")
    return png_paths


def configure_notes_geometry(container) -> None:
    """Adjust Notes Master / Notes Slide placeholders to clean 16:9 proportions."""
    for ph in container.placeholders:
        ptype = ph.placeholder_format.type
        if ptype == PP_PLACEHOLDER.SLIDE_IMAGE:
            ph.left = Inches(0.75)
            ph.top = Inches(0.50)
            ph.width = Inches(6.00)
            ph.height = Inches(3.375)  # exact 16:9
        elif ptype == PP_PLACEHOLDER.BODY:
            ph.left = Inches(0.55)
            ph.top = Inches(4.05)
            ph.width = Inches(6.40)
            ph.height = Inches(5.35)


def set_hidden_outline_title(slide, page: int, formal_total: int, part: str, title: str, is_appendix: bool) -> None:
    """
    Populate the native Title placeholder behind the opaque full-bleed 4K image
    so PowerPoint Outline View, Ctrl+F, and Presenter View Ctrl+S navigation
    display every slide's exact number, section/appendix code, and title cleanly.
    """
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
    if is_appendix:
        run.text = f"[Slide {page} · {part}] {title}"
    else:
        run.text = f"[{page}/{formal_total} · {part}] {title}"
    run.font.name = "Calibri"
    run.font.size = Pt(9)


def populate_speaker_notes(
    slide, item: dict, formal_total: int, total_slides: int, next_title: str | None
) -> None:
    notes_slide = slide.notes_slide
    configure_notes_geometry(notes_slide)
    tf = notes_slide.notes_text_frame
    tf.clear()
    tf.word_wrap = True

    # 1. Compact Header Bar
    p_hdr = tf.paragraphs[0]
    p_hdr.space_before = Pt(0)
    p_hdr.space_after = Pt(6 if item["is_appendix"] else 8)
    r_meta = p_hdr.add_run()
    if item["is_appendix"]:
        r_meta.text = f"[Slide {item['page']}/{total_slides} · {item['part']}]  "
    else:
        r_meta.text = (
            f"[{item['page']}/{formal_total} · {item['part']} · "
            f"{item['ts']} ({item['dur_s']}s)]  "
        )
    r_meta.font.name = "Calibri"
    r_meta.font.size = Pt(11.5)
    r_meta.font.bold = True
    r_meta.font.color.rgb = NAVY

    r_title = p_hdr.add_run()
    r_title.text = item["title"]
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(11.5)
    r_title.font.bold = True
    r_title.font.color.rgb = ORANGE

    # 1b. For Appendix Q&A Slides: Prominent Committee Question Callout in Presenter View
    if item["is_appendix"] and item.get("question"):
        p_q = tf.add_paragraph()
        p_q.space_before = Pt(0)
        p_q.space_after = Pt(7)
        p_q.line_spacing = 1.18

        r_qlbl = p_q.add_run()
        r_qlbl.text = "Committee Question: "
        r_qlbl.font.name = "Calibri"
        r_qlbl.font.size = Pt(13)
        r_qlbl.font.bold = True
        r_qlbl.font.color.rgb = TEAL

        r_qtxt = p_q.add_run()
        r_qtxt.text = item["question"]
        r_qtxt.font.name = "Calibri"
        r_qtxt.font.size = Pt(13)
        r_qtxt.font.bold = True
        r_qtxt.font.color.rgb = NAVY

    # 2. Numbered Verbatim Spoken Sentences (1 sentence per spaced beat, 14 pt stage font)
    for idx, sent in enumerate(item["sentences"], start=1):
        p = tf.add_paragraph()
        p.space_before = Pt(0)
        p.space_after = Pt(6)
        p.line_spacing = 1.22

        r_num = p.add_run()
        r_num.text = f"{idx}.  "
        r_num.font.name = "Calibri"
        r_num.font.size = Pt(14)
        r_num.font.bold = True
        r_num.font.color.rgb = ORANGE

        r_txt = p.add_run()
        r_txt.text = sent
        r_txt.font.name = "Calibri"
        r_txt.font.size = Pt(14)
        r_txt.font.bold = False
        r_txt.font.color.rgb = INK

    # 3. Bottom Transition / Navigation Cue
    p_next = tf.add_paragraph()
    p_next.space_before = Pt(5)
    p_next.space_after = Pt(0)
    r_next = p_next.add_run()
    if item["page"] == formal_total:
        r_next.text = (
            "▸ End of Formal Presentation — Open Floor for Committee Questions "
            "(Master Q&A Index on Slide 104)"
        )
    elif item["is_appendix"]:
        if next_title is not None:
            r_next.text = (
                f"▸ Master Q&A Index: Slide 104 (Ctrl+S → 104)  |  "
                f"Next ({item['page'] + 1}/{total_slides}): {next_title}"
            )
        else:
            r_next.text = "▸ Master Q&A Index: Slide 104 (Ctrl+S → 104)  |  End of Visual Appendix"
    else:
        r_next.text = f"▸ Next ({item['page'] + 1}/{formal_total}): {next_title}"
    r_next.font.name = "Calibri"
    r_next.font.size = Pt(11.5)
    r_next.font.bold = True
    r_next.font.color.rgb = TEAL


def build_pptx() -> None:
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Missing {PDF_PATH}")
    if not FORMAL_TRANSCRIPT_MD.exists():
        raise FileNotFoundError(f"Missing {FORMAL_TRANSCRIPT_MD}")
    if not APPENDIX_TRANSCRIPT_MD.exists():
        raise FileNotFoundError(f"Missing {APPENDIX_TRANSCRIPT_MD}")

    formal_entries = parse_formal_transcript(FORMAL_TRANSCRIPT_MD)
    appendix_entries = parse_appendix_transcript(APPENDIX_TRANSCRIPT_MD)
    formal_total = len(formal_entries)
    assert formal_total == 102, f"Expected 102 formal entries, got {formal_total}"

    entries = formal_entries + appendix_entries
    total = len(entries)
    for expected_pg, ent in enumerate(entries, start=1):
        if ent["page"] != expected_pg:
            raise ValueError(f"Transcript page sequence break: expected {expected_pg}, got {ent['page']}")

    print(
        f"[1/4] Parsed {formal_total} formal slides + {len(appendix_entries)} Appendix Q&A slides "
        f"= {total} total slides."
    )

    png_paths = ensure_4k_pngs(PDF_PATH, total)

    print(f"[3/4] Assembling 16:9 PowerPoint deck ({OUT_PPTX.name}) with Outline Titles + Presenter View Notes...")
    prs = Presentation()
    prs.slide_width = SLIDE_W_EMU
    prs.slide_height = SLIDE_H_EMU
    configure_notes_geometry(prs.notes_master)

    prs.core_properties.title = (
        "Locality-Driven Workload Synthesis and Trace Acceleration "
        "for Accurate and Fast Architectural Simulation"
    )
    prs.core_properties.author = "Chengao SHI"
    prs.core_properties.subject = (
        "HKUST & HKUST(GZ) PhD Thesis Defense (102 Formal Slides + 30 Visual Q&A Appendix Slides)"
    )
    prs.core_properties.comments = (
        f"{total}-slide 4K UHD (3840x2160) presentation with Outline navigation titles "
        "and verbatim stage + Q&A Speaker Notes in PowerPoint Presenter View."
    )

    title_only_layout = prs.slide_layouts[5]
    for idx, (png_p, item) in enumerate(zip(png_paths, entries)):
        slide = prs.slides.add_slide(title_only_layout)
        # z-order 0: native PowerPoint Title placeholder (for Outline / Ctrl+F / Ctrl+S jump)
        set_hidden_outline_title(
            slide, item["page"], formal_total, item["part"], item["title"], item["is_appendix"]
        )
        # z-order 1: opaque full-bleed 4K UHD raster covering 100% of the 16:9 canvas
        slide.shapes.add_picture(
            str(png_p),
            left=Emu(0),
            top=Emu(0),
            width=SLIDE_W_EMU,
            height=SLIDE_H_EMU,
        )
        next_title = entries[idx + 1]["title"] if idx + 1 < total else None
        populate_speaker_notes(slide, item, formal_total, total, next_title)

    prs.save(str(OUT_PPTX))

    # [4/4] Independent round-trip verification of the saved .pptx
    print(f"[4/4] Verifying saved {OUT_PPTX.name}...")
    check_prs = Presentation(str(OUT_PPTX))
    assert len(check_prs.slides) == total, f"Expected {total} slides, got {len(check_prs.slides)}"
    assert check_prs.slide_width == SLIDE_W_EMU and check_prs.slide_height == SLIDE_H_EMU
    for idx, (sld, item) in enumerate(zip(check_prs.slides, entries), start=1):
        assert len(sld.shapes) == 2, f"Slide {idx} expected 2 shapes (title + 4K picture), found {len(sld.shapes)}"
        assert sld.shapes.title is not None and item["title"] in sld.shapes.title.text
        pic = sld.shapes[-1]
        assert pic.left == 0 and pic.top == 0 and pic.width == SLIDE_W_EMU and pic.height == SLIDE_H_EMU
        notes_txt = sld.notes_slide.notes_text_frame.text
        assert "00:00–00:00" not in notes_txt, f"Slide {idx} has unsynced 00:00–00:00 timestamp in Speaker Notes"
        assert "VitaBeta-alpha" not in notes_txt and "VitaBeta-beta" not in notes_txt
        assert "--" not in notes_txt and "F_2" not in notes_txt
        if item["is_appendix"] and item.get("question"):
            assert item["question"] in notes_txt, f"Appendix Slide {idx} missing Committee Question in Speaker Notes"
        for sent in item["sentences"]:
            if sent not in notes_txt:
                raise AssertionError(f"Slide {idx} missing sentence in Speaker Notes: {sent}")

    size_mb = OUT_PPTX.stat().st_size / (1024 * 1024)
    print(
        f"      Verified {OUT_PPTX.name}: {total} slides ({formal_total} formal + {len(appendix_entries)} Appendix, "
        f"3840x2160 16:9), Outline titles + Presenter View Speaker Notes intact, {size_mb:.1f} MB."
    )


if __name__ == "__main__":
    build_pptx()
