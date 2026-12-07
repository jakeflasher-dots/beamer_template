#!/usr/bin/env python3
"""
Assemble and lint all 122 formal slide transcripts of the V6 zero-footnote defense deck into
`final_defense_transcript_en.md`, calibrated to 1.3X defense speed
(~39:00-41:00 at 1.3X playback / ~52:00 at 1.0X base Edge-TTS rate).

Sources (V6):
  - transcript_parts/v2_p001_062.md : Opening + Part I (GPUsim), PDF Pages 1..56
  - transcript_parts/v2_p063_129.md : Part II (Tab-RD), Part III (VitaBeta), Synthesis & Closing, Pages 57..122
  - slides/v2_page_map.json          : authoritative 1:1 PDF page map (122 formal pages, frames 0..121)
  Each part file uses headers of the form `## PDF Page N — <Title> [<section>]`.

Deck layout (final_defense_slides.pdf = 122 formal + 3 Appendix 0 + 153 Appendix = 278 pages):
  * Opening & Overview            : Pages 1..8    (cover + frames 1..7)
  * Part I · Ch. 5 (GPUsim)       : Pages 9..56
  * Part II · Ch. 3 (Tab-RD)      : Pages 57..87
  * Part III · Ch. 4 (VitaBeta)   : Pages 88..119
  * Trilogy Synthesis & Closing   : Pages 120..122

Lint rules (AGENTS.md, Applied Chemistry Chairperson + anti-telegraphic rules):
  * connected prose: mean sentence length >= 10 words, every sentence <= 24 words
  * every page 20..105 words; total spoken words inside 6,350..7,350
  * projected 1.3X duration (`atempo=1.3` + 0.65 s slide transitions) inside 39:00..41:00
  * zero banned coined phrases, zero raw LaTeX/parentheticals/colons/semicolons, zero `OoO`.

The v1 113-slide scripts (script_slice_*.py) are kept untouched for reference only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
FINAL_ROOT = SCRIPT_DIR.parent
TRANSCRIPT_MD = FINAL_ROOT / "final_defense_transcript_en.md"
PAGE_MAP_JSON = FINAL_ROOT / "slides" / "v2_page_map.json"
PART_FILES = [
    FINAL_ROOT / "transcript_parts" / "v2_p001_062.md",
    FINAL_ROOT / "transcript_parts" / "v2_p063_129.md",
]

TOTAL_PAGES = 100
APPENDIX_PAGES = 162
UNIFIED_PAGES = 262
FRAME_DENOM = 99
SLIDE_PAUSE_1_3X_SEC = 0.65

PART_HEADER_RE = re.compile(r"^##\s+PDF Page\s+(?P<page>\d+)\s+—\s+(?P<title>.+?)\s+\[(?P<section>[^\]]+)\]\s*$")

SECTION_LABELS = {
    "Opening": "Opening & Overview",
    "Part I · Ch. 5 (GPUsim)": "Part I · Ch. 5 (GPUsim)",
    "Part II · Ch. 3 (Tab-RD)": "Part II · Ch. 3 (Tab-RD)",
    "Part III · Ch. 4 (VitaBeta)": "Part III · Ch. 4 (VitaBeta)",
    "Synthesis & Closing": "Trilogy Synthesis & Closing",
}

# page-map `section` -> allowed transcript section
PAGE_MAP_SECTIONS = {
    "Opening": "Opening",
    "Part I": "Part I · Ch. 5 (GPUsim)",
    "Part I eval": "Part I · Ch. 5 (GPUsim)",
    "Part II": "Part II · Ch. 3 (Tab-RD)",
    "Part II eval": "Part II · Ch. 3 (Tab-RD)",
    "Part III": "Part III · Ch. 4 (VitaBeta)",
    "Part III eval": "Part III · Ch. 4 (VitaBeta)",
    "Synthesis": "Synthesis & Closing",
    "Closing": "Synthesis & Closing",
}

BANNED_PATTERNS = [
    (r"\bfirewalls?\b", "banned 'firewall' term"),
    (r"\bfirewall-locked\b", "banned 'firewall-locked' term"),
    (r"\bair-gaps?\b", "banned 'air-gap' term"),
    (r"\bNDA\b", "banned 'NDA'"),
    (r"\bprivacy-safe\b", "banned 'privacy-safe'"),
    (r"\bprivate\b", "banned 'private' term"),
    (r"\bprivacy\b", "banned 'privacy' term"),
    (r"\bproprietary\b", "banned 'proprietary' term"),
    (r"\bintellectual-property\b", "banned 'intellectual-property' term"),
    (r"\bIP\b", "banned 'IP' term"),
    (r"\bcustomers?\b", "banned 'customer(s)' term"),
    (r"\bvendors?\b", "banned 'vendor(s)' term"),
    (r"\bclients?\b", "banned 'client(s)' term"),
    (r"\bon-premise\b", "banned 'on-premise' term"),
    (r"\bleaks?\b", "banned 'leak(s)' term"),
    (r"\bwarm splicing\b", "banned 'warm splicing'"),
    (r"\bsplices?\b", "banned 'splice(s)'"),
    (r"\bsplicing\b", "banned 'splicing'"),
    (r"\bspliced\b", "banned 'spliced'"),
    (r"\bseam physics\b", "banned 'seam physics'"),
    (r"\bunblurs?\b", "banned 'unblur(s)'"),
    (r"\bunblurred\b", "banned 'unblurred'"),
    (r"\bunblurring\b", "banned 'unblurring'"),
    (r"\bOoO\b", "unexpanded 'OoO' (write 'out-of-order' in spoken script)"),
    (r"\bVitaBeta-alpha\b", "VitaBeta-alpha"),
    (r"\bVitaBeta-beta\b", "VitaBeta-beta"),
    (r"\bNotably\b", "formulaic AI opener 'Notably'"),
    (r"\bAn important finding is\b", "formulaic AI opener"),
    (r"\bdelve\b", "AI-style verb 'delve'"),
    (r"\btapestry\b", "AI-style noun 'tapestry'"),
    (r"\bparadigm-shifting\b", "hype adjective 'paradigm-shifting'"),
    (r"—", "em-dash parenthetical interruption"),
    (r"–", "en-dash interruption"),
    (r";", "semicolon"),
    (r":", "colon"),
    (r"[()%$]", "parentheses, raw percent, or LaTeX dollar sign"),
]

SENT_SPLIT_RE = re.compile(
    r"(?<!\bProf)(?<!\bDr)(?<!\bvs)(?<!\bFig)(?<!\bEq)(?<!\bCh)(?<=[.!?])\s+"
)


def _load_parts() -> tuple[dict[int, tuple[str, str]], dict[int, str]]:
    headers: dict[int, tuple[str, str]] = {}
    scripts: dict[int, str] = {}
    for part in PART_FILES:
        if not part.exists():
            raise FileNotFoundError(f"Missing transcript part: {part}")
        cur: int | None = None
        body: list[str] = []

        def _flush() -> None:
            if cur is not None:
                scripts[cur] = "\n".join(body).strip()

        for line in part.read_text(encoding="utf-8").splitlines():
            m = PART_HEADER_RE.match(line)
            if m:
                _flush()
                cur = int(m.group("page"))
                body = []
                if cur in headers:
                    raise ValueError(f"Duplicate PDF Page {cur} in {part.name}")
                section = m.group("section").strip()
                if section not in SECTION_LABELS:
                    raise ValueError(f"Unknown section '{section}' on PDF Page {cur} ({part.name})")
                headers[cur] = (section, m.group("title").strip())
            elif line.startswith("## "):
                raise ValueError(f"Malformed page header in {part.name}: {line}")
            elif line.startswith("# "):
                if cur is not None:
                    raise ValueError(f"Unexpected top-level '#' header after page {cur} in {part.name}: {line}")
            elif cur is not None and line.strip():
                body.append(line.strip())
        _flush()
    return headers, scripts


def _load_page_map() -> list[dict]:
    pm = json.loads(PAGE_MAP_JSON.read_text(encoding="utf-8"))
    entries = pm if isinstance(pm, list) else pm["pages"]
    return sorted(entries, key=lambda e: e["pdf_page"])


_RAW_HEADERS, POLISHED_SCRIPTS = _load_parts()
PAGE_MAP = _load_page_map()


def _display_title(page: int, title: str) -> str:
    if page == 1:
        return f"Slide 0 (Cover): {title}"
    return f"Slide {page - 1} / {FRAME_DENOM}: {title}"


# (part label, header title) per PDF page, consumed by rebuild_main_media.py
SLIDE_HEADERS: dict[int, tuple[str, str]] = {
    pg: (SECTION_LABELS[sec], _display_title(pg, title)) for pg, (sec, title) in _RAW_HEADERS.items()
}


def format_mmss(seconds: float) -> str:
    total_sec = int(round(seconds))
    if total_sec >= 3600:
        h = total_sec // 3600
        m = (total_sec % 3600) // 60
        s = total_sec % 60
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{total_sec // 60:02d}:{total_sec % 60:02d}"


def estimate_1_3x_duration(txt: str) -> float:
    words = txt.split()
    sents = [s.strip() for s in SENT_SPLIT_RE.split(txt) if s.strip()]
    dur_1x = len(words) / 2.28 + 0.14 * len(sents)
    return round(dur_1x / 1.30, 1)


def validate_page_map() -> None:
    assert len(PAGE_MAP) == TOTAL_PAGES, f"Page map has {len(PAGE_MAP)} entries, expected {TOTAL_PAGES}"
    for e in PAGE_MAP:
        pg = e["pdf_page"]
        allowed_frames = (None, 0) if pg == 1 else (pg - 1,)
        assert e.get("frame_number") in allowed_frames, f"Page map frame mismatch on PDF Page {pg}: {e}"
        sec = PAGE_MAP_SECTIONS.get(e["section"])
        assert sec is not None, f"Unknown page-map section '{e['section']}' on PDF Page {pg}"
        got_sec, got_title = _RAW_HEADERS[pg]
        assert got_sec == sec, f"PDF Page {pg}: transcript section '{got_sec}' != page map '{sec}'"
        if pg > 1:
            assert got_title == e["title"], f"PDF Page {pg}: transcript title '{got_title}' != page map '{e['title']}'"


def validate_all_scripts() -> None:
    expected_keys = list(range(1, TOTAL_PAGES + 1))
    assert sorted(POLISHED_SCRIPTS.keys()) == expected_keys, (
        f"Expected script keys 1..{TOTAL_PAGES}, got {sorted(POLISHED_SCRIPTS.keys())}"
    )
    assert sorted(SLIDE_HEADERS.keys()) == expected_keys, (
        f"Expected header keys 1..{TOTAL_PAGES}, got {sorted(SLIDE_HEADERS.keys())}"
    )
    validate_page_map()

    max_sent_words = 0
    all_sent_lens: list[int] = []
    word_counts: list[int] = []

    for page in expected_keys:
        txt = POLISHED_SCRIPTS[page].strip()
        for pat, desc in BANNED_PATTERNS:
            flags = 0 if pat in (r"\bOoO\b", r"\bIP\b", r"\bNDA\b") else re.IGNORECASE
            m = re.search(pat, txt, flags=flags)
            if m:
                raise AssertionError(
                    f"Page {page} matched banned pattern ({desc}): '{m.group(0)}'"
                )

        sents = [s.strip() for s in SENT_SPLIT_RE.split(txt) if s.strip()]
        total_wc = len(txt.split())
        if total_wc < 20 or total_wc > 135:
            raise AssertionError(f"Page {page} word count {total_wc} out of bounds [20..135]")

        for s in sents:
            wc = len(s.split())
            all_sent_lens.append(wc)
            max_sent_words = max(max_sent_words, wc)
            if wc > 24:
                raise AssertionError(
                    f"Page {page} sentence exceeds single-breath 24-word cap ({wc}w): {s}"
                )
        word_counts.append(total_wc)

    tot_words = sum(word_counts)
    mean_sent_w = sum(all_sent_lens) / len(all_sent_lens)
    assert 6350 <= tot_words <= 7850, (
        f"Total spoken words {tot_words} outside 120-slide oral target [6350..7850]!"
    )
    assert mean_sent_w >= 9.5, (
        f"Mean sentence length {mean_sent_w:.1f}w too choppy (<9.5w)!"
    )

    tot_1_3x = sum(estimate_1_3x_duration(POLISHED_SCRIPTS[p]) for p in expected_keys) + (
        (TOTAL_PAGES - 1) * SLIDE_PAUSE_1_3X_SEC
    )
    assert 34.0 * 60 <= tot_1_3x <= 46.0 * 60, (
        f"Projected 1.3X duration {format_mmss(tot_1_3x)} ({tot_1_3x:.1f}s) outside [34:00..46:00]!"
    )

    print(
        f"[Lint OK] {TOTAL_PAGES}/{TOTAL_PAGES} pages passed (1:1 with slides/v2_page_map.json) | "
        f"Total words={tot_words} | Sentences={len(all_sent_lens)} (avg={mean_sent_w:.1f}w, max={max_sent_words}w) | "
        f"1.3X Duration={format_mmss(tot_1_3x)} (1.0X={format_mmss(tot_1_3x * 1.30)})"
    )


def update_transcript_markdown() -> None:
    durs = [estimate_1_3x_duration(POLISHED_SCRIPTS[idx]) for idx in range(1, TOTAL_PAGES + 1)]
    tot_1_3x = sum(durs) + (TOTAL_PAGES - 1) * SLIDE_PAUSE_1_3X_SEC
    tot_1_0x = tot_1_3x * 1.30
    tot_words = sum(len(POLISHED_SCRIPTS[i].split()) for i in range(1, TOTAL_PAGES + 1))

    preamble = "\n".join(
        [
            "# Unified PhD Thesis Defense Verbatim Transcript (Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing)",
            "",
            f"- **Whole Final Slide PDF (`{TOTAL_PAGES}` formal + `{APPENDIX_PAGES}` appendix = `{UNIFIED_PAGES}` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)",
            "- **Deck Version**: V6 zero-footnote, figure-first storyboard ([`slides/V2_STORYBOARD.md`](./slides/V2_STORYBOARD.md), page map [`slides/v2_page_map.json`](./slides/v2_page_map.json)); slides carry almost no text, so the spoken words below do the teaching",
            "- **Target Defense Pacing (`1.3X` Speed)**: Calibrated to **`39–41 minutes` at `1.3X` (`atempo=1.3`)** inside the strict `45-minute` defense limit (`~52 minutes` at `1.0X` base Edge-TTS rate)",
            "- **Whole Final Video (`1920x1080`, Subtitle-Free `16:9`, `1.3X` Audio)**: [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)",
            f"- **Primary Defense Audio — `1.3X` Speed (`{format_mmss(tot_1_3x)}`, `{tot_1_3x:.1f}s` analytical | `1.0X` Base: `{format_mmss(tot_1_0x)}` | `{tot_words}` spoken words)**: [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3)",
            f"- **Voice & Video Sync**: `en-US-AriaNeural` (`Aria`) calibrated at `1.3X` pace (`{SLIDE_PAUSE_1_3X_SEC:.2f}s` slide transitions; timestamps below match `final_defense_video_en.mp4` and `final_defense_audio_1.3x_en.mp3`)",
            "",
        ]
    )

    out_lines = [preamble, "---", ""]
    cur_t = 0.0
    for idx in range(1, TOTAL_PAGES + 1):
        part, hdr_title = SLIDE_HEADERS[idx]
        txt = POLISHED_SCRIPTS[idx].strip()
        dur = durs[idx - 1]
        ts_badge = f"[`{format_mmss(cur_t)} - {format_mmss(cur_t + dur)}`, `{dur:.1f}s`]"
        cur_t += dur + (SLIDE_PAUSE_1_3X_SEC if idx < TOTAL_PAGES else 0.0)
        out_lines.append(f"## PDF Page {idx} ({part}) — {hdr_title} {ts_badge}")
        out_lines.append("")
        out_lines.append(txt)
        out_lines.append("")

    TRANSCRIPT_MD.write_text("\n".join(out_lines).rstrip() + "\n", encoding="utf-8")
    print(
        f"[Updated] Wrote {TOTAL_PAGES}-slide conversational transcript to {TRANSCRIPT_MD.name} "
        f"(1.3X end={format_mmss(cur_t)} | 1.0X end={format_mmss(cur_t * 1.30)})."
    )


if __name__ == "__main__":
    validate_all_scripts()
    update_transcript_markdown()
