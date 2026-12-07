#!/usr/bin/env python3
"""
Multi-Source Speaker Transcript, Per-Slide Oral Q&A, 70 Basic Concepts & Session Store for HyprBeamer.

Automatically loads and unifies:
  1. Formal Defense Markdown Transcript (`final_defense_transcript_en.md`, Pages 1..120, native 1.3x base)
     + Visual Appendix Q&A Markdown Transcript (`final_defense_appendix_qa_transcript_en.md`, Pages 121..278)
  2. Per-Slide Oral Defense Q&A (`qa_defense/final_defense_qa_transcript_en.md`, mapped onto Formal Slides)
  3. 70 Basic Concepts Quick-Fire Bank (`qa_defense/final_defense_basic_qa_transcript_en.md` +
     `qa_defense/BASIC_CONCEPTS_QUICK_QA.md` sharp distinctions)
  4. Deep Unified Audit Q&As (`qa_unified/*.md`, cross-linked to formal slide ranges & Appendix S-01..S-04, A-01..A-49)
  5. Open-source `.pdfpc` v2 JSON sidecar fallback + persistent `.presenter_edits.json`, direct Markdown
     write-through persistence (`final_defense_transcript_en.md`, `transcript_parts/*.md`,
     `final_defense_appendix_qa_transcript_en.md`, `.pdfpc`), & `.presenter_session.json`.

Preserves live `thesis.tex` chapter alignment (`Ch. 5 = GPUsim`, `Ch. 3 = Tab-RD`, `Ch. 4 = VitaBeta`)
across formal transcripts, Appendix Q&As, `qa_defense/`, and `qa_unified/` (never modifying `qa_defense/`).
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
import math
import os
from pathlib import Path
import re
import time
from typing import Any

FORMAL_HEADER_RE = re.compile(
    r"^PDF Page\s+(?P<page>\d+)\s+\((?P<part>.+)\)\s+[—–-]\s+"
    r"(?P<raw_title>.+?)\s+\[`(?P<ts>[^`]+)`,\s*`(?P<dur>[^`]+)`\]$"
)

QA_PAGE_HEADER_RE = re.compile(
    r"^PDF Page\s+(?P<page>\d+)\s+\((?P<part>.+)\)\s+[—–-]\s+"
    r"(?P<raw_title>.+?)\s+\[(?P<speeds>.+)\]$"
)

GENERIC_MD_HEADER_RE = re.compile(
    r"^(?:PDF Page|Slide|Page)\s+(?P<page>\d+)(?:\s+\((?P<part>[^)]+)\))?\s*(?:[—–:-]\s*(?P<raw_title>.+))?$"
)

BASIC_QA_HEADER_RE = re.compile(
    r"^Q(?P<num>\d+)\s*[:.]\s*(?P<title>.+?)(?:\s+\[(?P<speeds>.+)\])?$"
)

UNIFIED_QA_HEADER_RE = re.compile(
    r"^(?P<id>(?:DQ|OQ|GPUsim Q|Tab-RD Q|VitaBeta Q)\s*-?\s*\d+)\s*(?:\((?P<meta>[^)]+)\))?\s*(?::\s*(?P<title>.+?))?(?:\s*\((?P<pages>`?Pages?\s+[^)]+)\))?$"
)

SENT_SPLIT_RE = re.compile(
    r"(?<!\bProf)(?<!\bDr)(?<!\bvs)(?<!\bFig)(?<!\bEq)(?<!\bCh)(?<!\bSec)(?<!\bNo)(?<=[.!?])\s+"
)

LEGACY_CH_MAP = {"5": "5", "3": "3", "4": "4"}


def normalize_legacy_chapter_refs(text: str) -> str:
    """
    Preserve live `thesis.tex` chapter numbers (`Ch. 5 = GPUsim`, `Ch. 3 = Tab-RD`,
    `Ch. 4 = VitaBeta`, `Ch. 1, 2, 6`) consistently in memory without modifying files on disk.
    """
    if not text:
        return ""
    return text.replace("formulated in Section 4 as an extension", "formulated in Chapter 4 as an extension")


def parse_mmss(ts_part: str) -> float:
    parts = [int(x) for x in ts_part.strip().split(":")]
    if len(parts) == 2:
        return float(parts[0] * 60 + parts[1])
    if len(parts) == 3:
        return float(parts[0] * 3600 + parts[1] * 60 + parts[2])
    return 0.0


def fmt_mmss(seconds: float) -> str:
    sec = max(0, int(round(seconds)))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


SLIDE_PAUSE_1_3X_SEC = 0.65

PART_MD_HEADER_RE = re.compile(
    r"^##\s+PDF Page\s+(?P<page>\d+)\s+[—–-]\s+(?P<title>.+?)\s+\[(?P<section>[^\]]+)\]\s*$"
)


def clean_spoken_markdown(text: str, preserve_newlines: bool = False) -> str:
    if not text:
        return ""
    if preserve_newlines and "\n" in text:
        cleaned_lines = [clean_spoken_markdown(ln, preserve_newlines=False) for ln in text.splitlines()]
        return "\n".join(ln for ln in cleaned_lines if ln)
    text = text.replace("`", "")
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = text.replace("---", "—").replace("--", "–")
    text = text.replace("VitaBeta-alpha", "VitaBeta-α").replace("VitaBeta-beta", "VitaBeta-β")
    text = text.replace("F_2", "F₂")
    return re.sub(r"\s+", " ", text).strip()


def clean_slide_title(raw_title: str) -> str:
    title = (raw_title or "").strip()
    for prefix in ("Title Cover — ", "Title Cover: "):
        if title.startswith(prefix):
            title = title[len(prefix) :].strip()
    if ":" in title:
        head, rest = title.split(":", 1)
        if "Slide" in head or "PDF p." in head:
            title = rest.strip()
    title = title.replace("---", "—").replace("--", "–").replace("`", "")
    title = title.replace("F_2", "F₂").replace("<1.08x", "< 1.08×")
    return title


def shorten_part(part: str) -> str:
    part = (part or "").strip()
    part = part.replace(" (Tab-RD)", ": Tab-RD")
    part = part.replace(" (VitaBeta)", ": VitaBeta")
    part = part.replace(" (GPUsim)", ": GPUsim")
    return part


def split_sentences(body: str, preserve_lines: bool = False) -> list[str]:
    """Split spoken text into rehearsal beats.

    When `body` contains explicit newlines (`\\n`) separating multiple non-empty lines (or when
    `preserve_lines=True`), each non-empty line is preserved 1-to-1 as its own exact rehearsal beat
    (so short clauses on one line such as `"Wait a second. Why does that happen?"` stay together as
    a single Down-arrow beat). When `body` is a single paragraph, falls back to `SENT_SPLIT_RE`.
    """
    if not body:
        return []
    raw_lines = [clean_spoken_markdown(ln) for ln in body.splitlines()]
    non_empty = [ln for ln in raw_lines if ln]
    if not non_empty:
        return []
    if preserve_lines or ("\n" in body.strip() and len(non_empty) >= 2):
        return non_empty
    return [s.strip() for s in SENT_SPLIT_RE.split(non_empty[0]) if s.strip()]


split_lines_or_sentences = split_sentences


def estimate_1_3x_duration(body: str) -> float:
    """Estimate spoken slide duration in seconds at 1.3x defense pace."""
    beats = split_sentences(body)
    words = sum(len(b.split()) for b in beats)
    if words == 0 and not beats:
        return 0.0
    dur_1x = words / 2.28 + 0.14 * len(beats)
    return round(dur_1x / 1.30, 1)


def parse_page_spec(spec: str, max_page: int = 500) -> list[int]:
    """Parse explicit `Page 8` / `Pages 6–7, 15` / `Slides 30–34 & 37` clauses without matching `SM130`!"""
    pages: set[int] = set()
    for clause in re.finditer(r"\b(?:Pages?|Slides?)\s+([0-9,\s&–-]+)", spec or ""):
         seg = clause.group(1)
         for m in re.finditer(r"(?<![A-Za-z])(\d+)\s*(?:[–-]\s*(\d+))?", seg):
             a = int(m.group(1))
             b = int(m.group(2)) if m.group(2) else a
             # Note: `Slides 30–34` in 0-indexed Beamer frame numbering = PDF Pages 31–35;
             # `Pages X–Y` are already 1-based PDF pages!
             offset = 1 if clause.group(0).lower().startswith("slide") else 0
             for p in range(min(a, b) + offset, max(a, b) + offset + 1):
                 if 1 <= p <= max_page:
                     pages.add(p)
    return sorted(pages)


@dataclass
class QAEntry:
    """Speaker-Only Q&A Bank entry (`Q1–Q70` Basic Concepts, `DQ-1`, or Deep Unified Modules)."""

    qid: str
    category: str  # "Basic Concepts" | "Deep Audit"
    domain: str
    title: str
    question: str
    body: str
    sentences: list[str] = field(default_factory=list)
    trap_note: str = ""
    related_pages: list[int] = field(default_factory=list)
    audio_path: Path | None = None


@dataclass
class SlideNote:
    page: int  # 1-based PDF page number
    part: str = "Presentation"
    title: str = ""
    code: str = ""  # e.g. "A-05" for Appendix slides
    is_appendix: bool = False
    question: str = ""  # Appendix on-slide Committee Question
    body: str = ""
    slide_text: str = ""
    sentences: list[str] = field(default_factory=list)
    # Raw timestamps from formal transcript (already at `transcript_base_speed`, i.e. the 1.3x render)
    raw_start_s: float = 0.0
    raw_end_s: float = 0.0
    raw_dur_s: float = 0.0
    base_speed: float = 1.3

    # Prepared Per-Slide Oral Q&A (Pages 1..102 from qa_defense/final_defense_qa_transcript_en.md)
    qa_question: str = ""
    qa_body: str = ""
    qa_sentences: list[str] = field(default_factory=list)
    qa_dur_15x_s: float = 0.0
    qa_audio_path: Path | None = None
    deep_qa_refs: list[QAEntry] = field(default_factory=list)

    def target_window(self, speed: float = 1.3) -> tuple[float, float, float]:
        """
        Compute slide window at `speed` without double-dividing when transcript timestamps
        are already synthesized at `base_speed` (1.3x = ~40:08)!
        """
        ratio = self.base_speed / max(speed, 0.1)
        return (self.raw_start_s * ratio, self.raw_end_s * ratio, self.raw_dur_s * ratio)

    def update_body(self, new_body: str, is_qa: bool = False) -> None:
        normalized = "\n".join(ln.strip() for ln in (new_body or "").splitlines() if ln.strip())
        if is_qa:
            self.qa_body = normalized
            self.qa_sentences = split_sentences(self.qa_body)
            self.qa_dur_15x_s = round(len(self.qa_body.split()) / 2.67, 1) if self.qa_body else 0.0
        else:
            self.body = normalized
            self.sentences = split_sentences(self.body)
            self.raw_dur_s = estimate_1_3x_duration(self.body)


@dataclass
class SearchHit:
    kind: str  # "slide" | "slide_qa" | "concept"
    score: int
    page: int | None
    badge: str
    header: str
    snippet: str
    qa_entry: QAEntry | None = None


# Keys are stable identifiers (CLI `--quota`, session checkpoints, tests). Static labels are
# short fallbacks; use `DeckTranscript.quota_display_label(mode)` for runtime-accurate labels.
QUOTA_MODES: dict[str, tuple[str, float | None]] = {
    "30m": ("30m Fast", 1800.0),       # Scales formal talk to a 30:00 finish
    "45m": ("45m Limit", 2700.0),      # Scales formal talk to the 45:00 hard defense limit
    "49m": ("Verbatim", None),         # 1:1 replay of the 1.3x transcript timestamps / slide MP3s
    "40m": ("40m Target", 2400.0),     # Scales formal talk to the 40:00 target (39-41 min budget)
}

QUOTA_DISPLAY_LABELS: dict[str, str] = {
    "40m": "40m Target",
    "45m": "45m Limit",
    "30m": "30m Fast",
}

FOOTER_RE = re.compile(r"\b(\d+)\s*/\s*(\d+)\s*$")
PDF_APPX_CODE_RE = re.compile(r"^\s*([ASM]-\d{2,3})\b")
PDF_INDEX_TITLE_RE = re.compile(r"Appendix Index\s*\(\s*(\d+)\s*/\s*(\d+)\s*\)")
CODE_QUERY_RE = re.compile(r"^([asm])\s*-?\s*0*(\d{1,3})$", re.IGNORECASE)
DRIFT_OVERLAP_MIN = 0.34
_DRIFT_STOP = {
    "the", "a", "an", "and", "or", "of", "in", "to", "for", "with", "vs", "from", "on", "by",
    "is", "are", "why", "how", "what", "at", "as", "its", "it", "we", "our", "not", "no",
}


def canonicalize_code_query(query: str) -> str | None:
    """Map `a14`, `A14`, `a-014`, `m43`, `s1` to `A-14`, `M-43`, `S-01`; else None."""
    m = CODE_QUERY_RE.match((query or "").strip())
    if not m:
        return None
    return f"{m.group(1).upper()}-{int(m.group(2)):02d}"


def code_aliases(code: str) -> str:
    """Search aliases for an appendix code: `A-01` -> `a-01 a01 a-1 a1`."""
    m = re.match(r"^([ASM])-(\d{2,3})$", code or "")
    if not m:
        return ""
    letter, digits = m.group(1).lower(), m.group(2)
    bare = str(int(digits))
    return " ".join(dict.fromkeys([f"{letter}-{digits}", f"{letter}{digits}", f"{letter}-{bare}", f"{letter}{bare}"]))


def _drift_tokens(text: str) -> set[str]:
    return {
        t for t in re.findall(r"[a-z0-9]+", (text or "").lower())
        if t not in _DRIFT_STOP and any(c.isalpha() for c in t)
    }


def probe_mp3_duration(path: Path) -> float | None:
    """Cheap MP3 duration probe (Xing/Info frame count, else CBR size estimate); None if unknown."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(64 * 1024)
        size = path.stat().st_size
    except OSError:
        return None
    off = 0
    if head[:3] == b"ID3" and len(head) >= 10:
        off = 10 + ((head[6] & 0x7F) << 21 | (head[7] & 0x7F) << 14 | (head[8] & 0x7F) << 7 | (head[9] & 0x7F))
    while off + 4 <= len(head):
        if head[off] == 0xFF and (head[off + 1] & 0xE0) == 0xE0:
            break
        off += 1
    else:
        return None
    b1, b2, b3 = head[off + 1], head[off + 2], head[off + 3]
    ver = (b1 >> 3) & 0x3  # 3 = MPEG1, 2 = MPEG2, 0 = MPEG2.5
    layer = (b1 >> 1) & 0x3  # 1 = Layer III
    br_idx, sr_idx = (b2 >> 4) & 0xF, (b2 >> 2) & 0x3
    if ver == 1 or layer != 1 or br_idx in (0, 15) or sr_idx == 3:
        return None
    mpeg1 = ver == 3
    br_tab = (
        (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)
        if mpeg1 else (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)
    )
    sr = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}[ver][sr_idx]
    mono = ((b3 >> 6) & 0x3) == 3
    side = (17 if mono else 32) if mpeg1 else (9 if mono else 17)
    spf = 1152 if mpeg1 else 576
    tag_at = off + 4 + side
    tag = head[tag_at : tag_at + 4]
    if tag in (b"Xing", b"Info") and tag_at + 12 <= len(head):
        flags = int.from_bytes(head[tag_at + 4 : tag_at + 8], "big")
        if flags & 0x1:
            frames = int.from_bytes(head[tag_at + 8 : tag_at + 12], "big")
            if frames > 0:
                return frames * spf / sr
    kbps = br_tab[br_idx]
    return (size - off) * 8.0 / (kbps * 1000.0) if kbps else None


def extract_match_snippet(query: str, candidates: list[tuple[str, str]], max_len: int = 138) -> str:
    """Return a match-centered plain snippet from the first candidate containing query tokens."""
    tokens = [t for t in query.strip().lower().split() if t]
    if not tokens:
        for prefix, txt in candidates:
            if txt:
                s = f"{prefix}{txt}"
                return s[:max_len] + ("…" if len(s) > max_len else "")
        return ""

    for prefix, txt in candidates:
        if not txt:
            continue
        low = txt.lower()
        pos = -1
        for tok in tokens:
            idx = low.find(tok)
            if idx != -1:
                pos = idx
                break
        if pos != -1:
            start = max(0, pos - 38)
            end = min(len(txt), start + max_len)
            sub = txt[start:end].strip()
            lead = "…" if start > 0 else ""
            tail = "…" if end < len(txt) else ""
            return f"{prefix}{lead}{sub}{tail}"

    for prefix, txt in candidates:
        if txt:
            s = f"{prefix}{txt}"
            return s[:max_len] + ("…" if len(s) > max_len else "")
    return ""


class DeckTranscript:
    """Unified per-page Speech + Slide Q&A + 70-Concept Bank + Session Checkpoint store."""

    def __init__(
        self,
        pdf_path: Path,
        total_pages: int,
        pdf_page_texts: dict[int, str] | None = None,
    ) -> None:
        self.pdf_path = Path(os.path.abspath(os.path.expanduser(str(pdf_path))))
        self.resolved_pdf_path = self.pdf_path.resolve()
        self.total_pages = total_pages
        self.formal_count = total_pages
        self.transcript_base_speed: float = 1.3
        self.formal_speech_end_s: float = 2408.0
        self.master_index_page: int | None = None
        self.sources_loaded: list[str] = []
        self.edits_path = self.pdf_path.with_suffix(".presenter_edits.json")
        self.session_path = self.pdf_path.with_suffix(".presenter_session.json")

        self.slides: dict[int, SlideNote] = {
            pg: SlideNote(page=pg, title=f"Slide {pg}")
            for pg in range(1, total_pages + 1)
        }
        self.qa_bank: list[QAEntry] = []

        # Footer numbering (audience-visible "N / 121") <-> 1-based PDF page
        self.page_to_footer: dict[int, tuple[int, int]] = {}
        self.footer_to_page: dict[int, int] = {}
        # Landmarks
        self.index_pages: list[int] = []
        self.thank_you_page: int = max(1, self.formal_count - 1)
        self.code_to_page: dict[str, int] = {}
        # Transcript <-> PDF drift audit (filled only when `pdf_page_texts` is given)
        self.drift_summary: str = ""
        self.drifted_pages: set[int] = set()
        self.pages_without_notes: list[int] = []
        self.title_overlap: dict[int, float] = {}
        self.pdf_codes_fixed: dict[int, tuple[str, str]] = {}  # page -> (transcript code, PDF code)
        # Session-checkpoint fingerprint of the deck version
        self.pdf_fingerprint: str = str(total_pages)
        try:
            self.pdf_fingerprint = f"{total_pages}:{int(self.resolved_pdf_path.stat().st_mtime)}"
        except OSError:
            pass
        self._audio_probe_cache: dict[tuple[str, int, int], float | None] = {}

        self._discover_and_load()
        if pdf_page_texts:
            for pg, stxt in pdf_page_texts.items():
                if pg in self.slides:
                    self.slides[pg].slide_text = stxt
            self._apply_pdf_truth_codes(pdf_page_texts)
        self._build_footer_maps(pdf_page_texts)
        self._detect_landmarks(pdf_page_texts)
        self._rebuild_code_index()
        if pdf_page_texts:
            self._audit_drift(pdf_page_texts)

    def quota_window(self, page: int, quota_mode: str = "45m") -> tuple[float, float, float]:
        """Return `(start_s, end_s, dur_s)` for `page` under `45m`, `49m`, or `40m` defense quota."""
        sn = self.slides[page]
        if sn.is_appendix or page > self.formal_count:
            return (0.0, 0.0, sn.raw_dur_s)
        _, target_total = QUOTA_MODES.get(quota_mode, ("45m Quota", 2700.0))
        if target_total is None or self.formal_speech_end_s <= 60.0:
            scale = 1.0
        else:
            scale = target_total / self.formal_speech_end_s
        return (sn.raw_start_s * scale, sn.raw_end_s * scale, sn.raw_dur_s * scale)

    def audio_playback_speed(self, quota_mode: str = "45m") -> float:
        """
        Return `mpv --speed` multiplier relative to `audio/slides/slide_XXX.mp3`
        (already rendered at the 1.3x transcript pace, whose total is `formal_speech_end_s`).
        """
        _, target_total = QUOTA_MODES.get(quota_mode, ("45m Quota", 2700.0))
        if target_total is None or self.formal_speech_end_s <= 60.0:
            return 1.0
        return max(0.75, min(2.00, self.formal_speech_end_s / target_total))

    def quota_display_label(self, mode: str) -> str:
        """Runtime label for a quota key, e.g. `Verbatim (42:13)` for the 1:1 transcript replay."""
        if mode == "49m":
            return f"Verbatim ({fmt_mmss(self.formal_speech_end_s)})"
        if mode in QUOTA_DISPLAY_LABELS:
            return QUOTA_DISPLAY_LABELS[mode]
        return QUOTA_MODES.get(mode, (mode, None))[0]

    # -------------------------------------------------------------------------
    # PDF-truth landmarks: footer numbers, appendix codes, index pages, drift
    # -------------------------------------------------------------------------
    def _apply_pdf_truth_codes(self, pdf_page_texts: dict[int, str]) -> None:
        """Take appendix codes (`A-14 · ...` on the first two lines) from the PDF itself."""
        for pg in range(self.formal_count + 1, self.total_pages + 1):
            txt = pdf_page_texts.get(pg) or ""
            code = ""
            for ln in txt.splitlines()[:2]:
                m = PDF_APPX_CODE_RE.match(ln)
                if m:
                    code = m.group(1)
                    break
            if not code:
                continue
            sn = self.slides[pg]
            if sn.code != code:
                if sn.code:
                    self.pdf_codes_fixed[pg] = (sn.code, code)
                sn.code = code
            sn.is_appendix = True

    def _build_footer_maps(self, pdf_page_texts: dict[int, str] | None) -> None:
        """Map audience-visible footer `N / D` to PDF pages (cover has no footer)."""
        self.page_to_footer = {}
        self.footer_to_page = {}
        if pdf_page_texts:
            cands: dict[int, tuple[int, int]] = {}
            for pg in sorted(pdf_page_texts):
                m = FOOTER_RE.search((pdf_page_texts[pg] or "").rstrip())
                if m:
                    cands[pg] = (int(m.group(1)), int(m.group(2)))
            if cands:
                den, n_den = Counter(d for _, d in cands.values()).most_common(1)[0]
                if n_den >= 3:
                    for pg, (num, d) in cands.items():
                        if d == den and 1 <= num <= d and num not in self.footer_to_page:
                            self.page_to_footer[pg] = (num, d)
                            self.footer_to_page[num] = pg
        if not self.page_to_footer and self.formal_count < self.total_pages:
            den = self.formal_count - 1
            for pg in range(2, self.formal_count + 1):
                if pg <= self.total_pages and den >= 1:
                    self.page_to_footer[pg] = (pg - 1, den)
                    self.footer_to_page[pg - 1] = pg

    def _detect_landmarks(self, pdf_page_texts: dict[int, str] | None) -> None:
        """Find all Appendix Index pages (1/5..5/5) and the Thank-You slide."""
        idx: list[int] = []
        if pdf_page_texts:
            for pg in range(1, self.total_pages + 1):
                first = (pdf_page_texts.get(pg) or "").lstrip().split("\n", 1)[0]
                if PDF_INDEX_TITLE_RE.search(first):
                    idx.append(pg)
        if not idx:
            for pg, sn in self.slides.items():
                if "Appendix Index" in sn.part or "Navigation Index" in sn.title or "Appendix Index" in sn.title:
                    idx.append(pg)
        self.index_pages = sorted(set(idx))
        if self.index_pages:
            self.master_index_page = self.index_pages[0]

        if pdf_page_texts and "thank you" not in self.slides.get(self.thank_you_page, SlideNote(page=0)).title.lower():
            for pg in range(self.formal_count, 0, -1):
                head = " ".join((pdf_page_texts.get(pg) or "").splitlines()[:3]).lower()
                if "thank you" in head:
                    self.thank_you_page = pg
                    break

    def _rebuild_code_index(self) -> None:
        self.code_to_page = {}
        for pg in range(1, self.total_pages + 1):
            code = self.slides[pg].code
            if code and code not in self.code_to_page:
                self.code_to_page[code] = pg

    def _audit_drift(self, pdf_page_texts: dict[int, str]) -> None:
        """Flag pages whose notes do not match the PDF (coverage, title tokens, appendix code)."""
        self.pages_without_notes = [
            pg for pg in range(1, self.total_pages + 1)
            if not (self.slides[pg].body or self.slides[pg].question)
        ]
        drifted: set[int] = set(self.pdf_codes_fixed)
        for pg in range(2, self.total_pages + 1):
            sn = self.slides[pg]
            title = re.sub(r"^\s*[ASM]-\d{2,3}\s*[·:—–-]?\s*", "", sn.title or "")
            if not title or title == f"Slide {pg}":
                continue
            ttok = _drift_tokens(title)
            if not ttok:
                continue
            ptok = _drift_tokens(pdf_page_texts.get(pg) or "")
            ratio = len(ttok & ptok) / len(ttok)
            self.title_overlap[pg] = ratio
            if ratio < DRIFT_OVERLAP_MIN:
                drifted.add(pg)
        self.drifted_pages = drifted
        parts: list[str] = []
        if drifted:
            parts.append(
                f"⚠ Notes drift: {len(drifted)}/{self.total_pages} pages mismatch from p.{min(drifted)}"
                " — regenerate transcript"
            )
        missing_tail = [pg for pg in self.pages_without_notes if pg > 1]
        if missing_tail:
            shown = ", ".join(f"p.{p}" for p in missing_tail[:4]) + ("…" if len(missing_tail) > 4 else "")
            parts.append(f"⚠ {len(missing_tail)} page(s) without notes ({shown})")
        self.drift_summary = " · ".join(parts)

    def is_page_drifted(self, page: int) -> bool:
        return page in self.drifted_pages

    def resolve_slide_number(self, num: int) -> int:
        """Audience slide number (footer `N / 121`) -> PDF page; raw page clamp otherwise."""
        return self.footer_to_page.get(num, min(max(1, num), self.total_pages))

    def format_page_badge(self, page: int) -> str:
        """`Cover · p.1`, `37 / 121 · p.38`, `A-14 · p.149`, `Index 2/5 · p.128`, or `p.123`."""
        if page == 1:
            return "Cover · p.1"
        if page in self.page_to_footer:
            num, den = self.page_to_footer[page]
            return f"{num} / {den} · p.{page}"
        sn = self.slides.get(page)
        if sn is not None and sn.code:
            return f"{sn.code} · p.{page}"
        if page in self.index_pages:
            return f"Index {self.index_pages.index(page) + 1}/{len(self.index_pages)} · p.{page}"
        return f"p.{page}"

    # -------------------------------------------------------------------------
    # Rehearsal audio freshness
    # -------------------------------------------------------------------------
    def slide_audio_path(self, page: int) -> Path | None:
        name = f"slide_{page:03d}.mp3"
        for root in dict.fromkeys([self.pdf_path.parent, self.resolved_pdf_path.parent]):
            cand = root / "audio" / "slides" / name
            if cand.is_file():
                return cand
        return None

    def is_slide_audio_usable(self, page: int) -> tuple[bool, Path | None, str]:
        """Return `(usable, mp3_path, reason)` for `audio/slides/slide_XXX.mp3`.

        Stale = MP3 duration differs from the transcript slide duration by more than
        max(1.5 s, 25 %). Reasons: `ok …`, `missing`, `stale audio …`, `unverified`.
        """
        path = self.slide_audio_path(page)
        if path is None:
            return (False, None, "missing")
        try:
            st = path.stat()
            ck = (str(path), st.st_mtime_ns, st.st_size)
        except OSError:
            return (False, None, "missing")
        if ck not in self._audio_probe_cache:
            self._audio_probe_cache[ck] = probe_mp3_duration(path)
        dur = self._audio_probe_cache[ck]
        sn = self.slides.get(page)
        expected = sn.raw_dur_s if sn is not None else 0.0
        if dur is None:
            return (True, path, "unverified (unreadable MP3 header)")
        if expected <= 0.0:
            return (True, path, f"unverified ({dur:.1f}s, no script timing)")
        if abs(dur - expected) > max(1.5, 0.25 * expected):
            return (False, path, f"stale audio: {dur:.1f}s vs script {expected:.1f}s")
        return (True, path, f"ok ({dur:.1f}s vs script {expected:.1f}s)")

    def _discover_and_load(self) -> None:
        search_dirs: list[Path] = [self.pdf_path.parent]
        if self.resolved_pdf_path.parent not in search_dirs:
            search_dirs.append(self.resolved_pdf_path.parent)
        stem = self.pdf_path.stem

        loaded_md = False
        # 1. Check sibling directory first; only fall back to resolved target dir if no local sidecar exists
        local_pdfpc = self.pdf_path.with_suffix(".pdfpc")
        for idx_dir, parent in enumerate(search_dirs):
            if idx_dir > 0 and local_pdfpc.is_file():
                break
            formal_candidates = [
                parent / "final_defense_transcript_en.md",
                parent / f"{stem}_transcript_en.md",
                parent / f"{stem}_transcript.md",
                parent / f"{stem}.md",
            ]
            for fc in formal_candidates:
                if fc.is_file():
                    n_formal = self._load_markdown_file(fc, default_appendix=False)
                    if n_formal > 0:
                        self.formal_count = n_formal
                        self.sources_loaded.append(fc.name)
                        loaded_md = True
                        break
            if loaded_md:
                appendix_candidates = [
                    parent / "final_defense_appendix_qa_transcript_en.md",
                    parent / f"{stem}_appendix_qa_transcript_en.md",
                    parent / f"{stem}_appendix.md",
                ]
                for ac in appendix_candidates:
                    if ac.is_file():
                        if self._load_markdown_file(ac, default_appendix=True) > 0:
                            self.sources_loaded.append(ac.name)
                            break
                # Load companion Q&A repositories from this root (falling back to resolved PDF root if symlinked)
                qa_root = parent if (parent / "qa_defense").is_dir() else self.resolved_pdf_path.parent
                unified_root = parent if (parent / "qa_unified").is_dir() else self.resolved_pdf_path.parent
                self._load_slide_qa_file(qa_root / "qa_defense" / "final_defense_qa_transcript_en.md")
                self._load_basic_concepts_bank(
                    qa_root / "qa_defense" / "final_defense_basic_qa_transcript_en.md",
                    qa_root / "qa_defense" / "BASIC_CONCEPTS_QUICK_QA.md",
                    qa_root / "qa_defense" / "audio" / "basic_items",
                )
                self._load_unified_deep_qa(unified_root / "qa_unified")
                break

        # 2. Fallback to open-source .pdfpc v2 JSON sidecar if no Markdown loaded
        if not loaded_md:
            for pdfpc_cand in (local_pdfpc, self.resolved_pdf_path.with_suffix(".pdfpc")):
                if pdfpc_cand.is_file():
                    if self._load_pdfpc_file(pdfpc_cand) > 0:
                        self.sources_loaded.append(pdfpc_cand.name)
                        break

        # 3. Compute formal speech end timestamp (Thank You slide or last formal slide)
        thank_pg = next(
            (
                pg
                for pg in range(self.formal_count, 0, -1)
                if pg in self.slides and "thank you" in self.slides[pg].title.lower()
            ),
            max(1, self.formal_count - 1),
        )
        self.thank_you_page = thank_pg
        if thank_pg in self.slides and self.slides[thank_pg].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[thank_pg].raw_end_s
        elif self.formal_count in self.slides and self.slides[self.formal_count].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[self.formal_count].raw_end_s

        # 4. Detect Master Index page (e.g., Page 127)
        for pg, sn in self.slides.items():
            if "Navigation Index" in sn.title or "Appendix Index" in sn.part:
                self.master_index_page = pg
                break
        if self.master_index_page is None and self.total_pages >= self.formal_count + 2:
            self.master_index_page = self.formal_count + 2

        # 5. Apply any saved user rehearsal inline edits
        self._load_rehearsal_edits()

    def _load_markdown_file(self, md_path: Path, default_appendix: bool) -> int:
        text = md_path.read_text(encoding="utf-8")
        preamble, rest = text.split("\n---\n", 1) if "\n---\n" in text else ("", text)
        if not default_appendix:
            p_low = preamble.replace("`", "").lower()
            if "1.3x pace" in p_low or "1.3x speed" in p_low or "1.3x audio" in p_low:
                self.transcript_base_speed = 1.3
            elif "1.5x pace" in p_low or "1.5x speed" in p_low or "1.5x audio" in p_low:
                self.transcript_base_speed = 1.5
            else:
                self.transcript_base_speed = 1.0

        blocks = re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE)[1:]
        count = 0
        for blk in blocks:
            lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
            if not lines:
                continue
            header = lines[0]
            m_formal = FORMAL_HEADER_RE.match(header)
            if m_formal:
                pg = int(m_formal.group("page"))
                if not (1 <= pg <= self.total_pages):
                    continue
                part = shorten_part(m_formal.group("part"))
                title = clean_slide_title(m_formal.group("raw_title"))
                ts_str = m_formal.group("ts")
                dur_s = float(m_formal.group("dur").rstrip("s"))
                s_start, s_end = 0.0, 0.0
                if "-" in ts_str:
                    a, b = ts_str.split("-", 1)
                    s_start, s_end = parse_mmss(a), parse_mmss(b)
                body_lines = lines[1:]
                question = ""
                if body_lines and (
                    body_lines[0].startswith("**Question:**")
                    or body_lines[0].startswith("**Committee Question:**")
                ):
                    q_pfx = "**Question:**" if body_lines[0].startswith("**Question:**") else "**Committee Question:**"
                    question = clean_spoken_markdown(body_lines[0][len(q_pfx) :])
                    body_lines = body_lines[1:]
                body = clean_spoken_markdown("\n".join(body_lines), preserve_newlines=True)
                self.slides[pg] = SlideNote(
                    page=pg,
                    part=part,
                    title=title,
                    is_appendix=default_appendix,
                    question=question,
                    body=body,
                    sentences=split_sentences(body),
                    raw_start_s=s_start,
                    raw_end_s=s_end,
                    raw_dur_s=dur_s,
                    base_speed=self.transcript_base_speed,
                )
                count += 1
                continue

            m_gen = GENERIC_MD_HEADER_RE.match(header)
            if m_gen:
                pg = int(m_gen.group("page"))
                if not (1 <= pg <= self.total_pages):
                    continue
                part = shorten_part(m_gen.group("part") or ("Appendix Q&A" if default_appendix else "Presentation"))
                title = clean_slide_title(m_gen.group("raw_title") or f"Slide {pg}")
                code_match = re.search(r"\b([ASM]-\d{2,3})\b", part)
                code = code_match.group(1) if code_match else ""
                body_lines = lines[1:]
                question = ""
                if body_lines and (
                    body_lines[0].startswith("**Question:**")
                    or body_lines[0].startswith("**Committee Question:**")
                ):
                    q_pfx = "**Question:**" if body_lines[0].startswith("**Question:**") else "**Committee Question:**"
                    question = clean_spoken_markdown(body_lines[0][len(q_pfx) :])
                    body_lines = body_lines[1:]
                body = clean_spoken_markdown("\n".join(body_lines), preserve_newlines=True)
                # Estimate spoken pace at 1.3x (~172 WPM = 2.86 words/s)
                est_dur = round(len(body.split()) / 2.86, 1) if body else 0.0
                self.slides[pg] = SlideNote(
                    page=pg,
                    part=part,
                    title=title,
                    code=code,
                    is_appendix=default_appendix or ("Appendix" in part) or bool(code),
                    question=question,
                    body=body,
                    sentences=split_sentences(body),
                    raw_dur_s=est_dur,
                    base_speed=1.3,
                )
                count += 1
        return count

    def _load_slide_qa_file(self, qa_md_path: Path) -> int:
        """Load per-page Examiner Questions & Candidate Answers (`qa_defense/final_defense_qa_transcript_en.md`)."""
        if not qa_md_path.is_file():
            return 0
        text = qa_md_path.read_text(encoding="utf-8")
        rest = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
        blocks = re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE)[1:]
        audio_dir = qa_md_path.parent / "audio" / "pages"

        qa_records: list[dict[str, Any]] = []
        for blk in blocks:
            lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
            if not lines:
                continue
            m = QA_PAGE_HEADER_RE.match(lines[0])
            if not m:
                continue
            pg = int(m.group("page"))
            part = shorten_part(normalize_legacy_chapter_refs(m.group("part")))
            title = clean_slide_title(normalize_legacy_chapter_refs(m.group("raw_title")))

            dur_15x = 0.0
            m_15 = re.search(r"1\.5X:\s*(\d+:\d+)\s*-\s*(\d+:\d+)", m.group("speeds"))
            if m_15:
                dur_15x = max(0.0, parse_mmss(m_15.group(2)) - parse_mmss(m_15.group(1)))

            ex_q = ""
            cand_lines: list[str] = []
            for ln in lines[1:]:
                if ln.startswith("**Examiner Question:**"):
                    ex_q = ln[len("**Examiner Question:**") :].strip()
                elif ln.startswith("**Candidate Answer:**"):
                    cand_lines.append(ln[len("**Candidate Answer:**") :].strip())
                else:
                    cand_lines.append(ln)

            ex_q_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(ex_q))
            cand_norm = clean_spoken_markdown(
                normalize_legacy_chapter_refs("\n".join(cand_lines)),
                preserve_newlines=True,
            )
            if not (ex_q_norm or cand_norm):
                continue

            mp3_cand = audio_dir / f"page_{pg:03d}_qa.mp3"
            qa_records.append(
                {
                    "qa_pg": pg,
                    "part": part,
                    "title": title,
                    "qa_question": ex_q_norm,
                    "qa_body": cand_norm,
                    "qa_sentences": split_sentences(cand_norm),
                    "qa_dur_15x_s": dur_15x if dur_15x > 0 else round(len(cand_norm.split()) / 2.67, 1),
                    "qa_audio_path": mp3_cand if mp3_cand.is_file() else None,
                }
            )

        if not qa_records:
            return 0

        def _assign_qa(slide_pg: int, rec: dict[str, Any]) -> None:
            sn = self.slides[slide_pg]
            sn.qa_question = rec["qa_question"]
            sn.qa_body = rec["qa_body"]
            sn.qa_sentences = list(rec["qa_sentences"])
            sn.qa_dur_15x_s = rec["qa_dur_15x_s"]
            sn.qa_audio_path = rec["qa_audio_path"]

        loaded = 0
        if self.formal_count == 102:
            for rec in qa_records:
                pg = rec["qa_pg"]
                if pg in self.slides:
                    _assign_qa(pg, rec)
                    loaded += 1
        else:
            loaded = self._match_archival_qa_to_formal_slides(qa_records, _assign_qa)

        if loaded > 0:
            self.sources_loaded.append(qa_md_path.name)
        return loaded

    @staticmethod
    def _norm_qa_base_title(title: str) -> str:
        t = re.sub(r"^(?:Slide|PDF\s*p\.?)\s*\d+(?:\s*/\s*\d+)?\s*[:—–-]\s*", "", title or "", flags=re.I)
        t = re.sub(r"\(\s*\d+\s*/\s*\d+\s*\)", "", t)
        t = re.sub(r"\s*:\s*", ": ", t)
        return re.sub(r"\s+", " ", t).strip().lower()

    @staticmethod
    def _norm_qa_prefix(title: str) -> tuple[str, str]:
        t = re.sub(r"^(?:Slide|PDF\s*p\.?)\s*\d+(?:\s*/\s*\d+)?\s*[:—–-]\s*", "", title or "", flags=re.I)
        head = re.sub(r"\s+", " ", t.split(":", 1)[0].strip().lower())
        bare = re.sub(r"\s*\(\s*\d+\s*/\s*\d+\s*\)", "", head).strip()
        return head, bare

    @staticmethod
    def _qa_tokens(text: str) -> set[str]:
        stop = {
            "the", "a", "an", "and", "or", "of", "in", "to", "for", "with", "vs",
            "from", "on", "by", "is", "are", "why", "how", "what", "1", "2", "3", "4", "5", "6",
        }
        return set(re.findall(r"[a-z0-9]+", (text or "").lower())) - stop

    def _match_archival_qa_to_formal_slides(
        self,
        qa_records: list[dict[str, Any]],
        assign_fn: Any,
    ) -> int:
        """
        Match archival 102-page QA entries onto `self.slides[1..self.formal_count]` by
        normalized base title, chapter prefix, and anchor-bounded chapter+keyword alignment.
        """
        qa_by_pg: dict[int, dict[str, Any]] = {}
        qa_by_title: dict[tuple[str, str], dict[str, Any]] = {}
        qa_by_prefix: dict[tuple[str, str], list[dict[str, Any]]] = {}
        df: Counter[str] = Counter()

        for rec in qa_records:
            nt = self._norm_qa_base_title(rec["title"])
            pfx, bare_pfx = self._norm_qa_prefix(rec["title"])
            tt = self._qa_tokens(rec["title"])
            bt = self._qa_tokens(f"{rec['qa_question']} {rec['qa_body']}")
            rec["_norm_title"] = nt
            rec["_ttok"] = tt
            rec["_btok"] = bt
            for w in (tt | bt):
                df[w] += 1
            qa_by_pg[rec["qa_pg"]] = rec
            qa_by_title.setdefault((rec["part"], nt), rec)
            qa_by_prefix.setdefault((rec["part"], pfx), []).append(rec)
            qa_by_prefix.setdefault((rec["part"], bare_pfx), []).append(rec)

        n_qa = max(1, len(qa_records))
        idf = {w: math.log((n_qa + 1) / (c + 1)) + 1.0 for w, c in df.items()}

        matched: dict[int, int] = {}
        # 1. Exact normalized base title within the same chapter/part
        for pg in range(1, self.formal_count + 1):
            sn = self.slides[pg]
            nt = self._norm_qa_base_title(sn.title)
            if (sn.part, nt) in qa_by_title:
                matched[pg] = qa_by_title[(sn.part, nt)]["qa_pg"]

        # 2. Unique title prefix within chapter
        for pg in range(1, self.formal_count + 1):
            if pg in matched:
                continue
            sn = self.slides[pg]
            pfx, bare_pfx = self._norm_qa_prefix(sn.title)
            cands = qa_by_prefix.get((sn.part, pfx), [])
            if len(cands) == 1:
                matched[pg] = cands[0]["qa_pg"]
            else:
                bare_cands = qa_by_prefix.get((sn.part, bare_pfx), [])
                if len(bare_cands) == 1:
                    matched[pg] = bare_cands[0]["qa_pg"]

        # 3. Anchor-bounded monotonic DP on remaining unmatched runs (chapter + IDF keywords + neighbor proximity)
        def _sim(slide_pg: int, rec: dict[str, Any]) -> float:
            sn = self.slides[slide_pg]
            nt = self._norm_qa_base_title(sn.title)
            s_prefix = nt.split(":", 1)[0].strip()
            q_prefix = rec["_norm_title"].split(":", 1)[0].strip()
            s_tt = self._qa_tokens(nt)
            s_bt = self._qa_tokens(sn.body)
            sc = 30.0 if (s_prefix and s_prefix == q_prefix) else 0.0
            sc += sum(2.5 * idf.get(w, 1.0) for w in (s_tt & rec["_ttok"]))
            sc += sum(1.5 * idf.get(w, 1.0) for w in (s_tt & (rec["_btok"] - rec["_ttok"])))
            sc += sum(1.0 * idf.get(w, 1.0) for w in (s_bt & rec["_btok"]))
            return sc

        pg = 1
        while pg <= self.formal_count:
            if pg in matched:
                pg += 1
                continue
            run_start = pg
            part0 = self.slides[run_start].part
            while pg <= self.formal_count and pg not in matched and self.slides[pg].part == part0:
                pg += 1
            run_end = pg - 1
            run_pages = list(range(run_start, run_end + 1))

            part_qas = [r["qa_pg"] for r in qa_records if r["part"] == part0]
            min_part_qa = min(part_qas) if part_qas else 1
            max_part_qa = max(part_qas) if part_qas else max(qa_by_pg)
            lo_anchor = max(
                [matched[p] for p in range(1, run_start) if p in matched and self.slides[p].part == part0]
                or [min_part_qa]
            )
            hi_anchor = min(
                [matched[p] for p in range(run_end + 1, self.formal_count + 1) if p in matched and self.slides[p].part == part0]
                or [max_part_qa]
            )
            interior_lo = (
                lo_anchor + 1
                if (hi_anchor - lo_anchor > 1 and any(matched.get(p) == lo_anchor for p in range(1, run_start)))
                else lo_anchor
            )
            interior_hi = (
                hi_anchor - 1
                if (hi_anchor - lo_anchor > 1 and any(matched.get(p) == hi_anchor for p in range(run_end + 1, self.formal_count + 1)))
                else hi_anchor
            )
            cands = [r for r in qa_records if r["part"] == part0 and interior_lo <= r["qa_pg"] <= interior_hi]
            if not cands:
                cands = [r for r in qa_records if r["part"] == part0] or qa_records

            m_len, k_len = len(run_pages), len(cands)
            dp = [[-1e9] * k_len for _ in range(m_len)]
            prv = [[-1] * k_len for _ in range(m_len)]
            for j in range(k_len):
                dp[0][j] = _sim(run_pages[0], cands[j]) - 3.0 * j
            for i in range(1, m_len):
                for j in range(k_len):
                    s_ij = _sim(run_pages[i], cands[j])
                    for pj in range(j + 1):
                        val = dp[i - 1][pj] + s_ij + (18.0 if pj < j else 0.0)
                        if val > dp[i][j]:
                            dp[i][j] = val
                            prv[i][j] = pj
            best_j = max(range(k_len), key=lambda j: dp[m_len - 1][j])
            cur = best_j
            assign = [0] * m_len
            for i in range(m_len - 1, -1, -1):
                assign[i] = cur
                cur = prv[i][cur]
            for i, spg in enumerate(run_pages):
                matched[spg] = cands[assign[i]]["qa_pg"]

        loaded = 0
        for spg in range(1, self.formal_count + 1):
            qpg = matched.get(spg)
            if qpg in qa_by_pg:
                assign_fn(spg, qa_by_pg[qpg])
                loaded += 1
        return loaded

    def _load_basic_concepts_bank(
        self,
        spoken_md_path: Path,
        quick_md_path: Path,
        audio_dir: Path,
    ) -> int:
        if not spoken_md_path.is_file():
            return 0

        # Extract sharp distinctions / thesis links from BASIC_CONCEPTS_QUICK_QA.md
        trap_by_qnum: dict[int, str] = {}
        if quick_md_path.is_file():
            qtxt = quick_md_path.read_text(encoding="utf-8")
            for qblk in re.split(r"^###\s+", qtxt, flags=re.MULTILINE)[1:]:
                qlines = [ln.strip() for ln in qblk.strip().splitlines() if ln.strip()]
                if not qlines:
                    continue
                mq = re.match(r"^Q(\d+)\.\s+", qlines[0])
                if not mq:
                    continue
                qnum = int(mq.group(1))
                notes: list[str] = []
                for ln in qlines[1:]:
                    if ln.startswith("- **") and not ln.startswith("- **Stage Answer"):
                        cleaned_ln = re.sub(r"^-\s*\*\*([^*]+)\*\*\s*", r"\1 ", ln)
                        notes.append(clean_spoken_markdown(normalize_legacy_chapter_refs(cleaned_ln)))
                if notes:
                    trap_by_qnum[qnum] = " ".join(notes)

        text = spoken_md_path.read_text(encoding="utf-8")
        rest = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
        current_domain = "Foundations"
        count = 0

        for section in re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE):
            sec_strip = section.strip()
            if not sec_strip:
                continue
            parts = re.split(r"^###\s+", sec_strip, flags=re.MULTILINE)
            dom_line = parts[0].splitlines()[0].strip() if parts[0].strip() else ""
            if dom_line and not dom_line.startswith("Q"):
                current_domain = re.sub(r"^\d+\.\s*", "", dom_line).strip()
                q_chunks = parts[1:]
            else:
                q_chunks = parts

            for qc in q_chunks:
                lines = [ln.strip() for ln in qc.strip().splitlines() if ln.strip()]
                if not lines:
                    continue
                mh = BASIC_QA_HEADER_RE.match(lines[0])
                if not mh:
                    continue
                qnum = int(mh.group("num"))
                qid = f"Q{qnum}"
                title = clean_spoken_markdown(normalize_legacy_chapter_refs(mh.group("title")))
                ex_q = ""
                cand_lines: list[str] = []
                for ln in lines[1:]:
                    if ln.startswith("**Examiner:**"):
                        ex_q = ln[len("**Examiner:**") :].strip()
                    elif ln.startswith("**Candidate:**"):
                        cand_lines.append(ln[len("**Candidate:**") :].strip())
                    else:
                        cand_lines.append(ln)
                q_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(ex_q))
                a_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(" ".join(cand_lines)))
                mp3_p = audio_dir / f"basic_q{qnum:02d}.mp3"
                self.qa_bank.append(
                    QAEntry(
                        qid=qid,
                        category="Basic Concepts",
                        domain=current_domain,
                        title=title,
                        question=q_norm,
                        body=a_norm,
                        sentences=split_sentences(a_norm),
                        trap_note=trap_by_qnum.get(qnum, ""),
                        audio_path=mp3_p if mp3_p.is_file() else None,
                    )
                )
                count += 1

        if count > 0:
            self.sources_loaded.append(spoken_md_path.name)
        return count

    def _load_unified_deep_qa(self, unified_dir: Path) -> int:
        if not unified_dir.is_dir():
            return 0
        files = [
            ("Human Determined", "01_HUMAN_DETERMINED_QA.md"),
            ("Opening & Synthesis", "02_OPENING_AND_SYNTHESIS_SELF_QA.md"),
            ("Ch. 5: GPUsim", "02a_GPUSIM_DEFENSE_QA.md"),
            ("Ch. 3: Tab-RD", "02b_TABRD_DEFENSE_QA.md"),
            ("Ch. 4: VitaBeta", "02c_VITABETA_DEFENSE_QA.md"),
        ]
        count = 0
        for domain, fname in files:
            fpath = unified_dir / fname
            if not fpath.is_file():
                continue
            txt = fpath.read_text(encoding="utf-8")
            for blk in re.split(r"^##\s+", txt, flags=re.MULTILINE)[1:]:
                raw_lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
                if not raw_lines:
                    continue
                mh = UNIFIED_QA_HEADER_RE.match(raw_lines[0])
                if not mh:
                    continue
                qid = re.sub(r"\s+", " ", mh.group("id")).strip()
                meta_str = mh.group("meta") or ""
                raw_title = mh.group("title") or meta_str
                if "·" in meta_str and not mh.group("title"):
                    raw_title = meta_str.split("·", 1)[1].strip()
                title = clean_spoken_markdown(normalize_legacy_chapter_refs(raw_title))
                page_source = (mh.group("pages") or "") + " " + meta_str
                rel_pages = parse_page_spec(page_source.replace("`", ""), self.total_pages)
                if qid.upper().replace(" ", "") in ("DQ-1", "DQ1"):
                    dq1_pg = next(
                        (
                            pg
                            for pg, sn in self.slides.items()
                            if "Locality Baseline Fairness" in sn.title or sn.code == "A-08"
                        ),
                        144 if self.total_pages >= 144 else 109,
                    )
                    extra_pages = (
                        (42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 57, dq1_pg)
                        if self.formal_count >= 126
                        else (
                            (42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 56, dq1_pg)
                            if self.formal_count >= 125
                            else (
                                (45, 46, 47, 48, 49, 50, 51, 52, 53, dq1_pg)
                                if self.formal_count >= 121
                                else (
                                    (43, 44, 45, 46, 47, 48, 49, 50, 51, dq1_pg)
                                    if self.formal_count != 102
                                    else (31, 32, 33, 34, 35, 38, dq1_pg)
                                )
                            )
                        )
                    )
                    for dp in extra_pages:
                        if dp <= self.total_pages and dp not in rel_pages:
                            rel_pages.append(dp)
                    rel_pages.sort()

                comm_q = ""
                takeaway = ""
                verbal_lines: list[str] = []
                in_q_sec = False
                in_verbal = False
                for ln in raw_lines[1:]:
                    if ln.startswith("---") or ln.startswith("|"):
                        continue
                    if ln.startswith("### "):
                        low_h = ln.lower()
                        if "committee question" in low_h:
                            in_q_sec = True
                            in_verbal = False
                        elif "verbal" in low_h:
                            in_verbal = True
                            in_q_sec = False
                        else:
                            in_q_sec = False
                            in_verbal = False
                        continue
                    if ln.startswith("**Committee Question:**"):
                        comm_q = ln[len("**Committee Question:**") :].strip()
                        in_q_sec = False
                        in_verbal = False
                    elif in_q_sec and ln.startswith(">"):
                        comm_q = (comm_q + " " + ln.lstrip("> ").strip()).strip()
                    elif ln.startswith("**Key Visual Takeaway:**") or ln.startswith("**Visual Takeaway:**"):
                        takeaway = ln.split(":**", 1)[1].strip()
                        in_verbal = False
                    elif ln.startswith("**Verbal Stage Answer") or ln.startswith("**Verbal Defense Response"):
                        after = ln.split(":**", 1)[1].strip() if ":**" in ln else ""
                        if after:
                            verbal_lines.append(after)
                        in_verbal = True
                    elif in_verbal:
                        verbal_lines.append(ln)

                q_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(comm_q))
                v_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(" ".join(verbal_lines)))
                tk_norm = clean_spoken_markdown(normalize_legacy_chapter_refs(takeaway))
                if not v_norm:
                    continue

                entry = QAEntry(
                    qid=qid,
                    category="Deep Audit",
                    domain=domain,
                    title=title,
                    question=q_norm,
                    body=v_norm,
                    sentences=split_sentences(v_norm),
                    trap_note=tk_norm,
                    related_pages=rel_pages,
                )
                self.qa_bank.append(entry)
                for p in rel_pages:
                    if p in self.slides:
                        self.slides[p].deep_qa_refs.append(entry)
                count += 1
        return count

    def _load_pdfpc_file(self, pdfpc_path: Path) -> int:
        try:
            data = json.loads(pdfpc_path.read_text(encoding="utf-8"))
        except Exception:
            return 0
        pages = data.get("pages", [])
        count = 0
        for item in pages:
            idx = int(item.get("idx", -1))
            pg = idx + 1
            if not (1 <= pg <= self.total_pages):
                continue
            note_raw = str(item.get("note", "")).strip()
            if not note_raw:
                continue
            lines = [ln.strip() for ln in note_raw.splitlines() if ln.strip()]
            title = f"Slide {pg}"
            question = ""
            body_lines = []
            for ln in lines:
                if ln.startswith("### "):
                    title = clean_slide_title(ln[4:])
                elif re.match(r"^>?\s*\*\*(?:Committee )?Question:\*\*", ln):
                    q_txt = re.sub(r"^>?\s*\*\*(?:Committee )?Question:\*\*\s*", "", ln)
                    question = clean_spoken_markdown(q_txt)
                else:
                    ln_clean = re.sub(r"^\d+\.\s+", "", ln)
                    body_lines.append(ln_clean)
            body = clean_spoken_markdown("\n".join(body_lines), preserve_newlines=True)
            self.slides[pg] = SlideNote(
                page=pg,
                part="Presentation",
                title=title,
                is_appendix=bool(question),
                question=question,
                body=body,
                sentences=split_sentences(body),
            )
            count += 1
        return count

    def _load_rehearsal_edits(self) -> None:
        if not self.edits_path.is_file():
            return
        formal_body_changed = False
        try:
            edits = json.loads(self.edits_path.read_text(encoding="utf-8"))
            for pg_str, payload in edits.items():
                pg = int(pg_str)
                if pg in self.slides and isinstance(payload, dict):
                    if "body" in payload:
                        self.slides[pg].update_body(str(payload["body"]), is_qa=False)
                        if 1 <= pg <= self.formal_count:
                            formal_body_changed = True
                    if "qa_body" in payload:
                        self.slides[pg].update_body(str(payload["qa_body"]), is_qa=True)
                    if "title" in payload:
                        self.slides[pg].title = str(payload["title"]).strip()
                    if "question" in payload:
                        self.slides[pg].question = str(payload["question"]).strip()
                    if "qa_question" in payload:
                        self.slides[pg].qa_question = str(payload["qa_question"]).strip()
        except Exception:
            pass
        if formal_body_changed:
            self._recompute_formal_timings_in_memory()

    @staticmethod
    def _atomic_write_text(target: Path, content: str) -> bool:
        """Atomically replace `target` on disk (refusing to write through symlinks)."""
        if target.is_symlink():
            return False
        tmp_p = target.with_name(f".{target.name}.{os.getpid()}.tmp")
        tmp_p.write_text(content, encoding="utf-8")
        os.replace(tmp_p, target)
        return True

    def _recompute_formal_timings_in_memory(self) -> None:
        """Recompute 1.3x start/end/duration windows across `1..self.formal_count` in memory."""
        n_f = max(0, min(self.formal_count, self.total_pages))
        if n_f <= 0:
            return
        cur_t = 0.0
        for idx in range(1, n_f + 1):
            sn = self.slides.get(idx)
            if sn is None:
                continue
            dur = estimate_1_3x_duration(sn.body) if sn.body else sn.raw_dur_s
            start_str = fmt_mmss(cur_t)
            end_str = fmt_mmss(cur_t + dur)
            sn.raw_start_s = parse_mmss(start_str)
            sn.raw_end_s = parse_mmss(end_str)
            sn.raw_dur_s = dur
            cur_t += dur + (SLIDE_PAUSE_1_3X_SEC if idx < n_f else 0.0)

        thank_pg = self.thank_you_page
        if thank_pg in self.slides and self.slides[thank_pg].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[thank_pg].raw_end_s
        elif n_f in self.slides and self.slides[n_f].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[n_f].raw_end_s

    def _write_through_formal_markdown(
        self,
        md_path: Path,
        page: int,
        formatted_body: str,
        new_title: str | None,
    ) -> bool:
        if not md_path.is_file() or md_path.is_symlink():
            return False
        text = md_path.read_text(encoding="utf-8")
        has_sep = "\n---\n" in text
        preamble, rest = text.split("\n---\n", 1) if has_sep else ("", text)
        raw_blocks = re.split(r"^##\s+", rest.lstrip(), flags=re.MULTILINE)
        if len(raw_blocks) <= 1:
            return False
        lead = raw_blocks[0].strip()

        parsed: list[dict[str, Any]] = []
        found_target = False
        for blk in raw_blocks[1:]:
            raw_lns = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
            if not raw_lns:
                continue
            hdr = raw_lns[0]
            m_formal = FORMAL_HEADER_RE.match(hdr)
            if not m_formal:
                parsed.append({"formal": False, "raw": blk.strip()})
                continue
            pg = int(m_formal.group("page"))
            part_str = m_formal.group("part")
            raw_title = m_formal.group("raw_title")
            b_lines = raw_lns[1:]
            q_line = ""
            if b_lines and (
                b_lines[0].startswith("**Question:**") or b_lines[0].startswith("**Committee Question:**")
            ):
                q_line = b_lines[0]
                b_lines = b_lines[1:]
            if pg == page:
                found_target = True
                b_lines = [ln.strip() for ln in formatted_body.splitlines() if ln.strip()]
                if new_title is not None and new_title.strip() and new_title.strip() != clean_slide_title(raw_title):
                    if ":" in raw_title and (
                        "Slide" in raw_title.split(":", 1)[0] or "PDF p." in raw_title.split(":", 1)[0]
                    ):
                        raw_title = f"{raw_title.split(':', 1)[0]}: {new_title.strip()}"
                    else:
                        raw_title = new_title.strip()
            body_joined = "\n".join(b_lines)
            parsed.append(
                {
                    "formal": True,
                    "page": pg,
                    "part": part_str,
                    "raw_title": raw_title,
                    "q_line": q_line,
                    "body": body_joined,
                }
            )

        if not found_target:
            return False

        formal_items = [it for it in parsed if it["formal"]]
        cur_t = 0.0
        tot_words = 0
        for i, it in enumerate(formal_items):
            dur = estimate_1_3x_duration(it["body"])
            start_str = fmt_mmss(cur_t)
            end_str = fmt_mmss(cur_t + dur)
            it["hdr"] = f"PDF Page {it['page']} ({it['part']}) — {it['raw_title']} [`{start_str} - {end_str}`, `{dur:.1f}s`]"
            pg = it["page"]
            if pg in self.slides:
                self.slides[pg].raw_start_s = parse_mmss(start_str)
                self.slides[pg].raw_end_s = parse_mmss(end_str)
                self.slides[pg].raw_dur_s = dur
            tot_words += len(it["body"].split())
            cur_t += dur + (SLIDE_PAUSE_1_3X_SEC if i < len(formal_items) - 1 else 0.0)

        thank_pg = self.thank_you_page
        if thank_pg in self.slides and self.slides[thank_pg].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[thank_pg].raw_end_s
        elif self.formal_count in self.slides and self.slides[self.formal_count].raw_end_s > 60.0:
            self.formal_speech_end_s = self.slides[self.formal_count].raw_end_s

        if has_sep and preamble:
            preamble = re.sub(
                r"(- \*\*Primary Defense Audio — `1\.3X` Speed \(`)[^`]+(`, `)[^`]+(` analytical \| `1\.0X` Base: `)[^`]+(` \| `)\d+(` spoken words\)\*\*)",
                rf"\g<1>{fmt_mmss(cur_t)}\g<2>{cur_t:.1f}s\g<3>{fmt_mmss(cur_t * 1.30)}\g<4>{tot_words}\g<5>",
                preamble,
            )

        out_lines: list[str] = []
        if has_sep:
            out_lines.extend([preamble, "---", ""])
        elif lead:
            out_lines.extend([lead, ""])
        for it in parsed:
            if not it["formal"]:
                out_lines.extend([f"## {it['raw']}", ""])
                continue
            out_lines.append(f"## {it['hdr']}")
            out_lines.append("")
            if it["q_line"]:
                out_lines.append(it["q_line"])
                out_lines.append("")
            out_lines.append(it["body"])
            out_lines.append("")

        return self._atomic_write_text(md_path, "\n".join(out_lines).rstrip() + "\n")

    def _write_through_transcript_parts(self, parts_dir: Path, page: int, formatted_body: str) -> str | None:
        """Update `## PDF Page {page} — ...` inside `transcript_parts/*.md` so rebuild scripts keep edits."""
        if not parts_dir.is_dir() or parts_dir.is_symlink():
            return None
        body_lines = [ln.strip() for ln in formatted_body.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
        for part_file in sorted(parts_dir.glob("*.md")):
            if not part_file.is_file() or part_file.is_symlink():
                continue
            orig_lines = part_file.read_text(encoding="utf-8").splitlines()
            target_idx = -1
            end_idx = len(orig_lines)
            for i, ln in enumerate(orig_lines):
                m = PART_MD_HEADER_RE.match(ln)
                if m and int(m.group("page")) == page:
                    target_idx = i
                    for j in range(i + 1, len(orig_lines)):
                        if orig_lines[j].startswith("## "):
                            end_idx = j
                            break
                    break
            if target_idx >= 0:
                new_section = [orig_lines[target_idx], "", *body_lines, ""]
                rebuilt = orig_lines[:target_idx] + new_section + orig_lines[end_idx:]
                if self._atomic_write_text(part_file, "\n".join(rebuilt).rstrip() + "\n"):
                    return part_file.name
        return None

    def _write_through_appendix_markdown(
        self,
        app_md_path: Path,
        page: int,
        formatted_body: str,
        new_title: str | None,
    ) -> bool:
        if not app_md_path.is_file() or app_md_path.is_symlink():
            return False
        orig_lines = app_md_path.read_text(encoding="utf-8").splitlines()
        hdr_re = re.compile(rf"^##\s+PDF Page\s+{page}\b(.*)$")
        target_idx = -1
        end_idx = len(orig_lines)
        for i, ln in enumerate(orig_lines):
            if hdr_re.match(ln):
                target_idx = i
                for j in range(i + 1, len(orig_lines)):
                    if orig_lines[j].startswith("## "):
                        end_idx = j
                        break
                break
        if target_idx < 0:
            return False

        hdr_line = orig_lines[target_idx]
        if new_title is not None and new_title.strip() and " — " in hdr_line:
            head_left, head_right = hdr_line.split(" — ", 1)
            if new_title.strip() != clean_slide_title(head_right):
                hdr_line = f"{head_left} — {new_title.strip()}"

        q_txt = self.slides[page].question.strip()
        body_lines = [ln.strip() for ln in formatted_body.splitlines() if ln.strip()]
        section_lines = [hdr_line, ""]
        if q_txt:
            section_lines.extend([f"**Question:** {q_txt}", ""])
        section_lines.extend([*body_lines, ""])

        rebuilt = orig_lines[:target_idx] + section_lines + orig_lines[end_idx:]
        return self._atomic_write_text(app_md_path, "\n".join(rebuilt).rstrip() + "\n")

    def _write_through_pdfpc(self, pdfpc_path: Path, page: int) -> bool:
        if not pdfpc_path.is_file() or pdfpc_path.is_symlink():
            return False
        try:
            data = json.loads(pdfpc_path.read_text(encoding="utf-8"))
        except Exception:
            return False
        pages_list = data.get("pages")
        if not isinstance(pages_list, list):
            return False

        sn = self.slides[page]
        target_idx = page - 1
        target_item: dict[str, Any] | None = None
        for item in pages_list:
            if isinstance(item, dict) and int(item.get("idx", -1)) == target_idx:
                target_item = item
                break
        if target_item is None:
            target_item = {
                "idx": target_idx,
                "label": str(page),
                "overlay": 0,
                "forcedOverlay": False,
                "hidden": page > self.formal_count,
                "note": "",
            }
            pages_list.append(target_item)

        old_note = str(target_item.get("note", "")).strip()
        hdr_line = f"### [{page}/{self.total_pages} · {sn.part}] {sn.title}"
        if old_note.startswith("### [") and "]" in old_note.splitlines()[0]:
            bracket_part = old_note.splitlines()[0].split("]", 1)[0] + "]"
            hdr_line = f"{bracket_part} {sn.title}"

        note_parts = [hdr_line, ""]
        if sn.question:
            note_parts.extend([f"**Question:** {sn.question}", ""])
        for i, sent in enumerate(sn.sentences):
            note_parts.append(f"{i + 1}. {sent}")
        target_item["note"] = "\n".join(note_parts).strip()

        return self._atomic_write_text(pdfpc_path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    def has_slide_edit_override(self, page: int) -> bool:
        if not self.edits_path.is_file():
            return False
        try:
            edits = json.loads(self.edits_path.read_text(encoding="utf-8"))
            return str(page) in edits
        except Exception:
            return False

    def revert_slide_edit(self, page: int, is_qa: bool | None = None) -> bool:
        """Remove `.presenter_edits.json` override for `page` and reload its baseline disk note."""
        if not self.edits_path.is_file():
            return False
        try:
            existing = json.loads(self.edits_path.read_text(encoding="utf-8"))
        except Exception:
            return False
        key = str(page)
        if key not in existing:
            return False
        if is_qa is None:
            existing.pop(key, None)
        else:
            entry = existing.get(key, {})
            if isinstance(entry, dict):
                for k_rm in (("qa_body", "qa_question") if is_qa else ("body", "question")):
                    entry.pop(k_rm, None)
                if not any(k in entry for k in ("body", "question", "qa_body", "qa_question")):
                    existing.pop(key, None)
                else:
                    existing[key] = entry
        if existing:
            self._atomic_write_text(self.edits_path, json.dumps(existing, indent=2, ensure_ascii=False))
        else:
            try:
                self.edits_path.unlink()
            except OSError:
                pass

        saved_texts = {pg: sn.slide_text for pg, sn in self.slides.items() if sn.slide_text}
        saved_codes = {pg: sn.code for pg, sn in self.slides.items() if sn.code}
        self.sources_loaded.clear()
        self.qa_bank.clear()
        for sn in self.slides.values():
            sn.deep_qa_refs.clear()
        self._discover_and_load()
        for pg, stxt in saved_texts.items():
            if pg in self.slides:
                self.slides[pg].slide_text = stxt
        for pg, cd in saved_codes.items():
            if pg in self.slides and not self.slides[pg].code:
                self.slides[pg].code = cd
        self._rebuild_code_index()
        return True

    def save_slide_edit(
        self,
        page: int,
        new_body: str,
        is_qa: bool = False,
        new_title: str | None = None,
        new_question: str | None = None,
        write_through: bool = True,
    ) -> list[str]:
        if page not in self.slides:
            return []
        self.slides[page].update_body(new_body, is_qa=is_qa)
        if new_title is not None and new_title.strip():
            self.slides[page].title = new_title.strip()
        if new_question is not None:
            if is_qa:
                self.slides[page].qa_question = new_question.strip()
            else:
                self.slides[page].question = new_question.strip()

        if not is_qa and 1 <= page <= self.formal_count:
            self._recompute_formal_timings_in_memory()

        written_files: list[str] = []
        existing: dict[str, dict[str, str]] = {}
        if self.edits_path.is_file():
            try:
                existing = json.loads(self.edits_path.read_text(encoding="utf-8"))
            except Exception:
                existing = {}
        entry = existing.get(str(page), {})
        if not isinstance(entry, dict):
            entry = {}
        entry["title"] = self.slides[page].title
        if is_qa:
            entry["qa_body"] = self.slides[page].qa_body
            entry["qa_question"] = self.slides[page].qa_question
        else:
            entry["body"] = self.slides[page].body
            entry["question"] = self.slides[page].question
        existing[str(page)] = entry
        if self._atomic_write_text(self.edits_path, json.dumps(existing, indent=2, ensure_ascii=False)):
            written_files.append(self.edits_path.name)

        # Direct atomic write-through to real transcript Markdown & .pdfpc files in `self.pdf_path.parent`
        # (strictly scoped to `self.pdf_path.parent` so symlinked temp-dir tests never touch repo files).
        if write_through and not is_qa:
            local_root = self.pdf_path.parent
            stem = self.pdf_path.stem
            formatted_body = self.slides[page].body
            if 1 <= page <= self.formal_count:
                for fc in (
                    local_root / "final_defense_transcript_en.md",
                    local_root / f"{stem}_transcript_en.md",
                    local_root / f"{stem}_transcript.md",
                    local_root / f"{stem}.md",
                ):
                    if fc.is_file() and not fc.is_symlink():
                        if self._write_through_formal_markdown(fc, page, formatted_body, new_title):
                            written_files.append(fc.name)
                        break
                part_written = self._write_through_transcript_parts(
                    local_root / "transcript_parts", page, formatted_body
                )
                if part_written:
                    written_files.append(part_written)
            else:
                for ac in (
                    local_root / "final_defense_appendix_qa_transcript_en.md",
                    local_root / f"{stem}_appendix_qa_transcript_en.md",
                    local_root / f"{stem}_appendix.md",
                ):
                    if ac.is_file() and not ac.is_symlink():
                        if self._write_through_appendix_markdown(ac, page, formatted_body, new_title):
                            written_files.append(ac.name)
                        break

            seen_pdfpc: set[Path] = set()
            for pc in (self.pdf_path.with_suffix(".pdfpc"), local_root / "final_defense_slides.pdfpc"):
                if pc not in seen_pdfpc and pc.is_file() and not pc.is_symlink():
                    seen_pdfpc.add(pc)
                    if self._write_through_pdfpc(pc, page):
                        written_files.append(pc.name)

        return written_files

    # -------------------------------------------------------------------------
    # Atomic Session Checkpoint Persistence (`--resume` & Crash Recovery)
    # -------------------------------------------------------------------------
    def save_session_checkpoint(self, state_dict: dict[str, Any]) -> None:
        payload = dict(state_dict)
        payload["saved_at_epoch"] = time.time()
        payload["pdf_name"] = self.pdf_path.name
        try:
            tmp_p = self.session_path.with_suffix(".presenter_session.json.tmp")
            tmp_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_p, self.session_path)
        except Exception:
            pass

    def load_session_checkpoint(self, max_age_hours: float = 12.0) -> dict[str, Any] | None:
        if not self.session_path.is_file():
            return None
        try:
            data = json.loads(self.session_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return None
            saved_at = float(data.get("saved_at_epoch", 0.0))
            if max_age_hours > 0 and (time.time() - saved_at) > max_age_hours * 3600.0:
                return None
            return data
        except Exception:
            return None

    def clear_session_checkpoint(self) -> None:
        try:
            if self.session_path.is_file():
                self.session_path.unlink()
        except Exception:
            pass

    # -------------------------------------------------------------------------
    # Fuzzy Search Across Slides, Per-Slide Q&As & 70 Basic Concepts
    # -------------------------------------------------------------------------
    def search(self, query: str) -> list[SlideNote]:
        """Slide-level fuzzy search across 1..total_pages.

        Appendix codes are case/format-insensitive (`a14`, `A14`, `a-014` -> `A-14`). A digits-only
        query `N` ranks footer slide `N / 121` first, then raw PDF page `N`, then `A-N`, `M-N`, `S-N`.
        """
        q = query.strip().lower()
        if not q:
            return [self.slides[pg] for pg in range(1, self.total_pages + 1)]
        code_q = canonicalize_code_query(q)
        if code_q:
            q = code_q.lower()

        best: dict[int, int] = {}

        def _offer(pg: int, score: int) -> None:
            if 1 <= pg <= self.total_pages and score > best.get(pg, 0):
                best[pg] = score

        if code_q and code_q in self.code_to_page:
            _offer(self.code_to_page[code_q], 5000)  # exact appendix code always wins

        if q.isdigit():
            num = int(q)
            fp = self.footer_to_page.get(num)
            if fp is not None:
                _offer(fp, 1100)
            _offer(num, 1000)
            for letter, sc in (("A", 990), ("M", 985), ("S", 980)):
                cpg = self.code_to_page.get(f"{letter}-{num:02d}")
                if cpg is not None:
                    _offer(cpg, sc)

        tokens = [t for t in q.split() if t]
        for pg in range(1, self.total_pages + 1):
            sn = self.slides[pg]
            is_dq1 = "Locality Baseline Fairness" in sn.title
            aliases = "dq-1 dq1" if is_dq1 else ""
            footer = self.page_to_footer.get(pg)
            footer_tag = f"slide {footer[0]}" if footer else ""
            hay_code = f"{sn.code} {code_aliases(sn.code)} {aliases} {footer_tag} slide {pg} p{pg}".lower()
            hay_title = f"{sn.part} {sn.title}".lower()
            hay_q = f"{sn.question} {sn.qa_question}".lower()
            hay_body = f"{sn.body} {sn.qa_body}".lower()
            hay_pdf = sn.slide_text.lower()
            full_hay = f"{hay_code} {hay_title} {hay_q} {hay_body} {hay_pdf}"
            if not all(tok in full_hay for tok in tokens):
                continue
            score = 0
            if q == sn.code.lower() or (is_dq1 and q in ("dq-1", "dq1")):
                score += 950
            elif q in hay_code:
                score += 500
            if q in hay_title:
                score += 300
            if q in hay_q:
                score += 200
            score += sum(40 for tok in tokens if tok in hay_title)
            score += sum(25 for tok in tokens if tok in hay_q)
            score += sum(12 for tok in tokens if tok in hay_pdf)
            score += sum(10 for tok in tokens if tok in hay_body)
            if (pg == self.master_index_page or "Appendix Index" in sn.part) and q != str(pg) and "index" not in q:
                score = max(1, score - 25)
            if score > 0:
                # Digits-only: keep fuzzy hits below the explicit footer/page/code hits (>= 980)
                _offer(pg, min(score, 900) if q.isdigit() else score)

        ranked = sorted(best.items(), key=lambda kv: (kv[1], -kv[0]), reverse=True)
        return [self.slides[pg] for pg, _ in ranked]

    def search_qa_bank(self, query: str, domain_filter: str = "All") -> list[QAEntry]:
        q = query.strip().lower()
        results: list[tuple[int, int, QAEntry]] = []
        tokens = [t for t in q.split() if t]
        for idx, qa in enumerate(self.qa_bank):
            if domain_filter != "All":
                if domain_filter == "Basic Concepts" and qa.category != "Basic Concepts":
                    continue
                elif domain_filter == "Deep Audit" and qa.category != "Deep Audit":
                    continue
                elif domain_filter not in ("Basic Concepts", "Deep Audit") and domain_filter.lower() not in qa.domain.lower():
                    continue
            if not tokens:
                results.append((100, -idx, qa))
                continue
            hay = f"{qa.qid} {qa.domain} {qa.title} {qa.question} {qa.body} {qa.trap_note}".lower()
            if not all(tok in hay for tok in tokens):
                continue
            score = 0
            if q == qa.qid.lower():
                score += 980
            elif q in qa.qid.lower():
                score += 480
            if q in qa.title.lower():
                score += 320
            score += sum(45 for tok in tokens if tok in qa.title.lower())
            score += sum(25 for tok in tokens if tok in qa.question.lower())
            score += sum(12 for tok in tokens if tok in qa.body.lower() or tok in qa.trap_note.lower())
            results.append((score, -idx, qa))

        results.sort(reverse=True)
        return [r[2] for r in results]

    def search_unified_palette(self, query: str, mode_filter: str = "all", limit: int = 320) -> list[SearchHit]:
        """Unified command-palette search across Slides, Per-Slide Q&As, and the full Q&A Bank.

        Every Q&A Bank entry (70 Basic + all Deep Audit) and every per-slide Q&A can be listed;
        slide hits are capped at 60 in `all` mode (uncapped in `slides` mode) and the total at `limit`.
        """
        hits: list[SearchHit] = []
        q = query.strip()
        q_code = canonicalize_code_query(q)
        slide_cap = limit if mode_filter == "slides" else 60

        if mode_filter in ("all", "slides"):
            for i, sn in enumerate(self.search(q)[:slide_cap]):
                badge = f"[{self.format_page_badge(sn.page)}]"
                snip = extract_match_snippet(
                    q_code or q,
                    [
                        ("Q: ", sn.question),
                        ("", sn.body),
                        ("Slide Q&A: ", sn.qa_question),
                        ("[On-Slide] ", re.sub(r"\s+", " ", sn.slide_text)),
                    ],
                )
                hits.append(
                    SearchHit(
                        kind="slide",
                        score=900 - i * 5,
                        page=sn.page,
                        badge=badge,
                        header=f"{sn.part} — {sn.title}",
                        snippet=snip,
                    )
                )

        if mode_filter in ("all", "slide_qa"):
            tokens = [t for t in q.lower().split() if t]
            for pg in range(1, self.formal_count + 1):
                sn = self.slides[pg]
                if not sn.qa_question and not sn.qa_body:
                    continue
                footer = self.page_to_footer.get(pg)
                footer_tag = f"slide {footer[0]}" if footer else ""
                hay = f"p{pg} slide {pg} {footer_tag} {sn.title} {sn.qa_question} {sn.qa_body}".lower()
                if tokens and not all(tok in hay for tok in tokens):
                    continue
                sc = 720 - pg if not tokens else (
                    sum(45 for t in tokens if t in sn.qa_question.lower())
                    + sum(20 for t in tokens if t in sn.qa_body.lower())
                    + 200
                )
                snip = extract_match_snippet(q, [("Examiner: ", sn.qa_question), ("Answer: ", sn.qa_body)])
                hits.append(
                    SearchHit(
                        kind="slide_qa",
                        score=sc,
                        page=pg,
                        badge=(
                            f"[{self.page_to_footer[pg][0]} / {self.page_to_footer[pg][1]} Q&A · p.{pg}]"
                            if pg in self.page_to_footer
                            else f"[p.{pg} Q&A]"
                        ),
                        header=f"{sn.part} — {sn.title}",
                        snippet=snip,
                    )
                )

        if mode_filter in ("all", "concepts"):
            for j, qa in enumerate(self.search_qa_bank(q)):
                sc = (880 - j * 4) if q else (500 - j)
                snip = extract_match_snippet(q, [("Q: ", qa.question), ("A: ", qa.body), ("Note: ", qa.trap_note)])
                hits.append(
                    SearchHit(
                        kind="concept",
                        score=sc,
                        page=qa.related_pages[0] if qa.related_pages else None,
                        badge=f"[{qa.qid}]",
                        header=f"{qa.domain} — {qa.title}",
                        snippet=snip,
                        qa_entry=qa,
                    )
                )

        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[: max(1, limit)]
