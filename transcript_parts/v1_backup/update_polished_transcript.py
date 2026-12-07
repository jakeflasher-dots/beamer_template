#!/usr/bin/env python3
"""
Assemble and lint all 113 formal slide transcripts in `final_defense_transcript_en.md`
for natural, connected, mentor-style English delivery calibrated to 1.3X defense speed
(~39:00-41:00 at 1.3X playback / ~52:00 at 1.0X base Edge-TTS rate):

  - Synchronized 1:1 with the unified 113-page formal Beamer deck (+ 68-page Appendix = 181 pages):
      * Section 1: Opening & Unified Locality Primer (Pages 1..12, Slides 0..11)
      * Section 2: Part I · Ch. 3: GPUsim (Pages 13..58, Slides 12..57)
      * Section 3: Part II · Ch. 4: Tab-RD (Pages 59..83, Slides 58..82)
      * Section 4: Part III · Ch. 5: VitaBeta (Pages 84..109, Slides 83..108)
      * Section 5: Trilogy Synthesis, Publications & References (Pages 110..113, Slides 109..112)
  - Enforces the Applied Chemistry Chairperson comprehension & Anti-Telegraphic rules (`AGENTS.md`):
      * Connected explanatory prose (mean sentence length >= 16 words; max <= 35 words)
      * Total spoken word budget inside 6,800..7,300 words
      * Projected 1.3X duration (`atempo=1.3` + 0.65s slide transitions) inside 39:00..41:00
      * Zero banned coined phrases, zero raw LaTeX/parentheticals, zero unexpanded `OoO`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from script_slice_01_44 import HEADERS_01_44, SCRIPTS_01_44
from script_slice_45_68 import HEADERS_45_68, SCRIPTS_45_68
from script_slice_69_102 import HEADERS_69_102, SCRIPTS_69_102

FINAL_ROOT = SCRIPT_DIR.parent
TRANSCRIPT_MD = FINAL_ROOT / "final_defense_transcript_en.md"

TOTAL_PAGES = 113
APPENDIX_PAGES = 68
UNIFIED_PAGES = TOTAL_PAGES + APPENDIX_PAGES  # 181
SLIDE_PAUSE_1_3X_SEC = 0.65

SLIDE_HEADERS: dict[int, tuple[str, str]] = (
    HEADERS_01_44 | HEADERS_45_68 | HEADERS_69_102
)

POLISHED_SCRIPTS: dict[int, str] = (
    SCRIPTS_01_44 | SCRIPTS_45_68 | SCRIPTS_69_102
)

BANNED_PATTERNS = [
    (r"\bfirewalls?\b", "banned 'firewall' term"),
    (r"\bfirewall-locked\b", "banned 'firewall-locked' term"),
    (r"\bair-gaps?\b", "banned 'air-gap' term"),
    (r"\bNDA\b", "banned 'NDA'"),
    (r"\bprivacy-safe\b", "banned 'privacy-safe'"),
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


def validate_all_scripts() -> None:
    expected_keys = list(range(1, TOTAL_PAGES + 1))
    assert sorted(POLISHED_SCRIPTS.keys()) == expected_keys, (
        f"Expected script keys 1..{TOTAL_PAGES}, got {sorted(POLISHED_SCRIPTS.keys())}"
    )
    assert sorted(SLIDE_HEADERS.keys()) == expected_keys, (
        f"Expected header keys 1..{TOTAL_PAGES}, got {sorted(SLIDE_HEADERS.keys())}"
    )

    max_sent_words = 0
    max_sent_loc = ""
    all_sent_lens: list[int] = []
    word_counts: list[int] = []

    for page in expected_keys:
        txt = POLISHED_SCRIPTS[page].strip()
        for pat, desc in BANNED_PATTERNS:
            flags = 0 if pat == r"\bOoO\b" else re.IGNORECASE
            m = re.search(pat, txt, flags=flags)
            if m:
                raise AssertionError(
                    f"Page {page} matched banned pattern ({desc}): '{m.group(0)}'"
                )

        sents = [s.strip() for s in SENT_SPLIT_RE.split(txt) if s.strip()]
        total_wc = len(txt.split())
        if total_wc < 22 or total_wc > 105:
            raise AssertionError(f"Page {page} word count {total_wc} out of bounds [22..105]")

        for s in sents:
            wc = len(s.split())
            all_sent_lens.append(wc)
            if wc > max_sent_words:
                max_sent_words = wc
                max_sent_loc = f"Page {page}: {s}"
            if wc > 36:
                raise AssertionError(
                    f"Page {page} sentence exceeds single-breath 36-word cap ({wc}w): {s}"
                )
        word_counts.append(total_wc)

    tot_words = sum(word_counts)
    mean_sent_w = sum(all_sent_lens) / len(all_sent_lens)
    assert 6800 <= tot_words <= 7300, (
        f"Total spoken words {tot_words} outside AGENTS.md 1.3x target [6800..7300]!"
    )
    assert mean_sent_w >= 16.0, (
        f"Mean sentence length {mean_sent_w:.1f}w too choppy (<16.0w telegraphic rule)!"
    )

    tot_1_3x = sum(estimate_1_3x_duration(POLISHED_SCRIPTS[p]) for p in expected_keys) + (
        (TOTAL_PAGES - 1) * SLIDE_PAUSE_1_3X_SEC
    )
    assert 39.0 * 60 <= tot_1_3x <= 41.0 * 60, (
        f"Projected 1.3X duration {format_mmss(tot_1_3x)} ({tot_1_3x:.1f}s) outside [39:00..41:00]!"
    )

    print(
        f"[Lint OK] {TOTAL_PAGES}/{TOTAL_PAGES} pages passed | "
        f"Total words={tot_words} | Sentences={len(all_sent_lens)} (avg={mean_sent_w:.1f}w, max={max_sent_words}w) | "
        f"1.3X Duration={format_mmss(tot_1_3x)} (1.0X={format_mmss(tot_1_3x * 1.30)})"
    )


def update_transcript_markdown() -> None:
    durs = [estimate_1_3x_duration(POLISHED_SCRIPTS[idx]) for idx in range(1, TOTAL_PAGES + 1)]
    tot_1_3x = sum(durs) + (TOTAL_PAGES - 1) * SLIDE_PAUSE_1_3X_SEC
    tot_1_0x = tot_1_3x * 1.30

    preamble = "\n".join(
        [
            "# Unified PhD Thesis Defense Verbatim Transcript (Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing)",
            "",
            f"- **Whole Final Slide PDF (`{TOTAL_PAGES}` formal + `{APPENDIX_PAGES}` appendix = `{UNIFIED_PAGES}` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)",
            "- **Target Defense Pacing (`1.3X` Speed)**: Calibrated to **`39–41 minutes` at `1.3X` (`atempo=1.3`)** inside the strict `45-minute` defense limit (`~52 minutes` at `1.0X` base Edge-TTS rate)",
            f"- **Analytical `1.3X` Duration (`{format_mmss(tot_1_3x)}`, `{tot_1_3x:.1f}s` | `1.0X` Base: `{format_mmss(tot_1_0x)}`)**: [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3) *(pending TTS synthesis upon request)*",
            "- **Additional Speed Targets**: [`final_defense_audio_1x_en.mp3`](./final_defense_audio_1x_en.mp3), [`final_defense_audio_1.5x_en.mp3`](./final_defense_audio_1.5x_en.mp3), [`final_defense_audio_2.5x_en.mp3`](./final_defense_audio_2.5x_en.mp3), [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)",
            f"- **Voice & Video Sync**: `en-US-BrianMultilingualNeural` calibrated at `1.3X` pace (`{SLIDE_PAUSE_1_3X_SEC:.2f}s` slide transitions; timestamps below reflect `1.3X` delivery)",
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
