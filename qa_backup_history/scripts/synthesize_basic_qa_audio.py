#!/usr/bin/env python3
"""
Synthesize the Separate 70-Gem Foundational Basic Concepts Quick-Fire Q&A
Transcript and Three-Speed Audio Package (1X, 1.5X, 2.5X) inside qa_defense/:

  - final_defense_basic_qa_transcript_en.md
  - final_defense_basic_qa_audio_1x_en.mp3
  - final_defense_basic_qa_audio_1.5x_en.mp3
  - final_defense_basic_qa_audio_2.5x_en.mp3
"""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
import sys
from pathlib import Path

QA_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(QA_ROOT))
sys.path.insert(0, str(QA_ROOT / "scripts"))

from basic_qa_data import BASIC_QA_ENTRIES  # noqa: E402
from synthesize_qa_audio import (  # noqa: E402
    ALLOWED_UPPER_LEXICON,
    AUDIO_DIR,
    BANNED_SPOKEN_PATTERNS,
    CANDIDATE_VOICE,
    EXAMINER_VOICE,
    TTS_CACHE_DIR,
    build_speed_variant,
    clean_for_tts as base_clean_for_tts,
    format_mmss,
    get_audio_duration,
    make_silence_mp3,
    split_sentences,
    synth_one_clip,
)

BASIC_AUDIO_DIR = AUDIO_DIR / "basic_items"
OUT_BASIC_MD = QA_ROOT / "final_defense_basic_qa_transcript_en.md"
OUT_BASIC_1X = QA_ROOT / "final_defense_basic_qa_audio_1x_en.mp3"
OUT_BASIC_1_5X = QA_ROOT / "final_defense_basic_qa_audio_1.5x_en.mp3"
OUT_BASIC_2_5X = QA_ROOT / "final_defense_basic_qa_audio_2.5x_en.mp3"
OUT_BASIC_JSON = AUDIO_DIR / "basic_qa_timing_metadata.json"

QA_PAUSE_SEC = 0.40
ITEM_PAUSE_SEC = 0.75

EXTRA_BASIC_FIXES = [
    (r"\bx86-64\b", "X eighty-six sixty-four"),
    (r"\b1D\b", "one-D"),
    (r"\bPCIe\b", "P C I E"),
    (r"\bQEMU\b", "Kemu"),
    (r"\bcuobjdump\b", "C U object dump"),
    (r"\bTAGE\b", "tage"),
    (r"\bBTB\b", "B T B"),
    (r"\bCTAs\b", "C T As"),
    (r"\bCTA\b", "C T A"),
    (r"\bSMSPs\b", "S M S Ps"),
    (r"\bSMSP\b", "S M S P"),
    (r"\bRAW\b", "R A W"),
    (r"\bWAR\b", "W A R"),
    (r"\bWAW\b", "W A W"),
    (r"\bDBI\b", "D B I"),
    (r"\bVIPT\b", "V I P T"),
    (r"\bRFO\b", "R F O"),
    (r"\bDVFS\b", "D V F S"),
    (r"\bFP32\b", "F P thirty-two"),
    (r"\bWMAPE\b", "W M A P E"),
    (r"\bP50\b", "P fifty"),
    (r"\bP90\b", "P ninety"),
    (r"\bLA57\b", "L A fifty-seven"),
    (r"\bHRD\b", "H R D"),
    (r"\bBIC\b", "B I C"),
]


def clean_basic_for_tts(raw_sentence: str) -> str:
    txt = raw_sentence
    for pat, rep in EXTRA_BASIC_FIXES:
        txt = re.sub(pat, rep, txt)
    return base_clean_for_tts(txt)


def lint_basic_entries(entries: list[dict]) -> None:
    if len(entries) != 70:
        raise AssertionError(f"Expected 70 basic Q&A entries, found {len(entries)}")
    ids = [e["id"] for e in entries]
    if ids != list(range(1, 71)):
        raise AssertionError(f"IDs must be 1..70 in order, got {ids}")

    unmapped: set[str] = set()
    max_q_wc = 0
    max_a_wc = 0
    q_totals = []
    a_totals = []

    for e in entries:
        i = e["id"]
        q = e["question"].strip()
        a = e["answer"].strip()

        for lbl, txt in (("Question", q), ("Answer", a)):
            for pat, desc in BANNED_SPOKEN_PATTERNS:
                m = re.search(pat, txt)
                if m:
                    raise AssertionError(f"Q{i} {lbl} matched banned pattern ({desc}): {m.group(0)}")

        q_sents = split_sentences(q)
        a_sents = split_sentences(a)
        if not (1 <= len(q_sents) <= 2) or not q_sents[-1].endswith("?"):
            raise AssertionError(f"Q{i} Question must be 1..2 sentences ending with '?': {q}")
        if not (2 <= len(a_sents) <= 4):
            raise AssertionError(f"Q{i} Answer must be 2..4 crisp sentences: {a}")

        for s in q_sents:
            wc = len(s.split())
            max_q_wc = max(max_q_wc, wc)
            if wc > 34:
                raise AssertionError(f"Q{i} Question sentence > 34 words ({wc}): {s}")

        for s in a_sents:
            wc = len(s.split())
            max_a_wc = max(max_a_wc, wc)
            if wc > 36:
                raise AssertionError(f"Q{i} Answer sentence > 36 words ({wc}): {s}")

        for s in q_sents + a_sents:
            cs = clean_basic_for_tts(s)
            for tok in re.findall(r"\b[A-Z]{2,}s?\b", cs):
                if tok not in ALLOWED_UPPER_LEXICON:
                    unmapped.add(f"Q{i}: {tok} (in '{cs}')")

        q_totals.append(len(q.split()))
        a_totals.append(len(a.split()))

    if unmapped:
        sample = "\n  ".join(sorted(unmapped)[:20])
        raise AssertionError(f"Unmapped uppercase acronyms in Basic Q&A:\n  {sample}")

    print(
        f"[Basic Q&A Lint OK] 70/70 foundational gems passed!\n"
        f"  Question words/item: min={min(q_totals)}, avg={sum(q_totals)/70:.1f}, max={max(q_totals)} (max sent={max_q_wc})\n"
        f"  Answer   words/item: min={min(a_totals)}, avg={sum(a_totals)/70:.1f}, max={max(a_totals)} (max sent={max_a_wc})",
        flush=True,
    )


async def synthesize_basic_all(entries: list[dict]) -> None:
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    BASIC_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    qa_pause_mp3 = AUDIO_DIR / "_basic_pause_qa_040s.mp3"
    item_pause_mp3 = AUDIO_DIR / "_basic_pause_item_075s.mp3"
    make_silence_mp3(qa_pause_mp3, QA_PAUSE_SEC)
    item_pause_dur = make_silence_mp3(item_pause_mp3, ITEM_PAUSE_SEC)

    sem = asyncio.Semaphore(1)

    async def build_item_clip(entry: dict) -> dict:
        i = entry["id"]
        q_tts = " ".join(clean_basic_for_tts(s) for s in split_sentences(entry["question"]))
        a_tts = " ".join(clean_basic_for_tts(s) for s in split_sentences(entry["answer"]))

        q_mp3 = await synth_one_clip(EXAMINER_VOICE, q_tts, sem)
        a_mp3 = await synth_one_clip(CANDIDATE_VOICE, a_tts, sem)

        item_mp3 = BASIC_AUDIO_DIR / f"basic_q{i:02d}.mp3"
        concat_txt = BASIC_AUDIO_DIR / f"_concat_q{i:02d}.txt"
        concat_txt.write_text(
            f"file '{q_mp3}'\nfile '{qa_pause_mp3}'\nfile '{a_mp3}'\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                str(item_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        concat_txt.unlink(missing_ok=True)
        tot_dur = get_audio_duration(item_mp3)
        if i % 10 == 0 or i == 70:
            print(f"      Synthesized Basic Q{i:02d}/70 ({tot_dur:.1f}s)", flush=True)
        return {**entry, "duration_sec": tot_dur, "mp3": item_mp3}

    print("[1/4] Synthesizing 70 two-voice Basic Concepts Quick-Fire Q&A items...", flush=True)
    built = []
    for e in entries:
        built.append(await build_item_clip(e))
    built.sort(key=lambda x: x["id"])

    print(f"[2/4] Concatenating 70 items into {OUT_BASIC_1X.name} (1X)...", flush=True)
    full_concat = AUDIO_DIR / "_basic_full_concat.txt"
    fc_lines = []
    cur_t = 0.0
    for idx, item in enumerate(built):
        item["start_sec"] = cur_t
        item["end_sec"] = cur_t + item["duration_sec"]
        fc_lines.append(f"file '{item['mp3']}'")
        if idx + 1 < len(built):
            fc_lines.append(f"file '{item_pause_mp3}'")
            cur_t += item["duration_sec"] + item_pause_dur
        else:
            cur_t += item["duration_sec"]
    full_concat.write_text("\n".join(fc_lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(full_concat),
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(OUT_BASIC_1X),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    full_concat.unlink(missing_ok=True)
    qa_pause_mp3.unlink(missing_ok=True)
    item_pause_mp3.unlink(missing_ok=True)
    for tmp_f in AUDIO_DIR.rglob("*"):
        if tmp_f.is_file() and (
            "concat" in tmp_f.name
            or "pause" in tmp_f.name
            or tmp_f.name.endswith(".raw.mp3")
        ):
            tmp_f.unlink(missing_ok=True)

    dur_1x = get_audio_duration(OUT_BASIC_1X)
    print(f"      Built {OUT_BASIC_1X.name} (1X): {format_mmss(dur_1x)} ({dur_1x:.1f}s)", flush=True)

    print("[3/4] Generating pitch-preserving 1.5X and 2.5X Basic Q&A audio versions...", flush=True)
    dur_1_5x = build_speed_variant(OUT_BASIC_1X, OUT_BASIC_1_5X, "atempo=1.5", "1.5X")
    dur_2_5x = build_speed_variant(OUT_BASIC_1X, OUT_BASIC_2_5X, "atempo=2.0,atempo=1.25", "2.5X")

    print(f"[4/4] Writing timestamped Basic Concepts transcript {OUT_BASIC_MD.name}...", flush=True)
    md_lines = [
        "# PhD Oral Defense — 70 Basic Concepts Quick-Fire Spoken Transcript (`Q1–Q70`)",
        "",
        "- **Detailed Written Reference & Comparison Tables**: [`BASIC_CONCEPTS_QUICK_QA.md`](./BASIC_CONCEPTS_QUICK_QA.md)",
        f"- **Basic Concepts Audio — `1X` Speed (`{format_mmss(dur_1x)}`, `{dur_1x:.1f}s`)**: [`final_defense_basic_qa_audio_1x_en.mp3`](./final_defense_basic_qa_audio_1x_en.mp3)",
        f"- **Basic Concepts Audio — `1.5X` Speed (`{format_mmss(dur_1_5x)}`, `{dur_1_5x:.1f}s`)**: [`final_defense_basic_qa_audio_1.5x_en.mp3`](./final_defense_basic_qa_audio_1.5x_en.mp3)",
        f"- **Basic Concepts Audio — `2.5X` Speed (`{format_mmss(dur_2_5x)}`, `{dur_2_5x:.1f}s`)**: [`final_defense_basic_qa_audio_2.5x_en.mp3`](./final_defense_basic_qa_audio_2.5x_en.mp3)",
        f"- **Two-Voice Lightning Cadence**: Examiner (`{EXAMINER_VOICE}`) -> `{QA_PAUSE_SEC:.2f}s` pause -> Candidate (`{CANDIDATE_VOICE}`) -> `{ITEM_PAUSE_SEC:.2f}s` transition",
        "",
        "---",
        "",
    ]

    cur_dom = ""
    meta_items = []
    for item in built:
        if item["domain"] != cur_dom:
            cur_dom = item["domain"]
            md_lines.append(f"## {cur_dom}")
            md_lines.append("")
        ts1 = f"{format_mmss(item['start_sec'])} - {format_mmss(item['end_sec'])}"
        ts15 = f"{format_mmss(item['start_sec']/1.5)} - {format_mmss(item['end_sec']/1.5)}"
        ts25 = f"{format_mmss(item['start_sec']/2.5)} - {format_mmss(item['end_sec']/2.5)}"
        md_lines.append(
            f"### Q{item['id']}: {item['topic']} [`1X: {ts1}` | `1.5X: {ts15}` | `2.5X: {ts25}`]"
        )
        md_lines.append("")
        md_lines.append(f"**Examiner:** {item['question']}")
        md_lines.append("")
        md_lines.append(f"**Candidate:** {item['answer']}")
        md_lines.append("")

        meta_items.append(
            {
                "id": item["id"],
                "domain": item["domain"],
                "topic": item["topic"],
                "start_1x_sec": round(item["start_sec"], 2),
                "end_1x_sec": round(item["end_sec"], 2),
                "duration_1x_sec": round(item["duration_sec"], 2),
            }
        )

    OUT_BASIC_MD.write_text("\n".join(md_lines).rstrip() + "\n", encoding="utf-8")
    qa_readme = QA_ROOT / "README.md"
    if qa_readme.exists():
        qrm = qa_readme.read_text(encoding="utf-8")
        qrm = re.sub(
            r"\| \*\*Basic Concepts Audio \(`1X` Speed\)\*\* \| \[`final_defense_basic_qa_audio_1x_en\.mp3`\].*\|",
            f"| **Basic Concepts Audio (`1X` Speed)** | [`final_defense_basic_qa_audio_1x_en.mp3`](./final_defense_basic_qa_audio_1x_en.mp3) | `{format_mmss(dur_1x)}` (`{dur_1x:,.1f}s`), two-voice rapid-fire Q&A (`{EXAMINER_VOICE}` Examiner + `{CANDIDATE_VOICE}` Candidate). |",
            qrm,
        )
        qrm = re.sub(
            r"\| \*\*Basic Concepts Audio \(`1\.5X` Speed\)\*\* \| \[`final_defense_basic_qa_audio_1\.5x_en\.mp3`\].*\|",
            f"| **Basic Concepts Audio (`1.5X` Speed)** | [`final_defense_basic_qa_audio_1.5x_en.mp3`](./final_defense_basic_qa_audio_1.5x_en.mp3) | `{format_mmss(dur_1_5x)}` (`{dur_1_5x:,.1f}s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |",
            qrm,
        )
        qrm = re.sub(
            r"\| \*\*Basic Concepts Audio \(`2\.5X` Speed\)\*\* \| \[`final_defense_basic_qa_audio_2\.5x_en\.mp3`\].*\|",
            f"| **Basic Concepts Audio (`2.5X` Speed)** | [`final_defense_basic_qa_audio_2.5x_en.mp3`](./final_defense_basic_qa_audio_2.5x_en.mp3) | `{format_mmss(dur_2_5x)}` (`{dur_2_5x:,.1f}s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |",
            qrm,
        )
        qa_readme.write_text(qrm, encoding="utf-8")

    top_readme = QA_ROOT.parent / "README.md"
    if "--skip-top-readme" not in sys.argv and top_readme.exists():
        trm = top_readme.read_text(encoding="utf-8")
        trm = re.sub(
            r"\| \*\*Basic Concepts Spoken Transcript\*\* \| \[`qa_defense/final_defense_basic_qa_transcript_en\.md`\].*\|",
            f"| **Basic Concepts Spoken Transcript** | [`qa_defense/final_defense_basic_qa_transcript_en.md`](./qa_defense/final_defense_basic_qa_transcript_en.md) | Timestamped spoken script for all `70` foundational gems (`1X: {format_mmss(dur_1x)}` \\| `1.5X: {format_mmss(dur_1_5x)}` \\| `2.5X: {format_mmss(dur_2_5x)}`). |",
            trm,
        )
        trm = re.sub(
            r"\| \*\*Basic Concepts Audio \(`1X` / `1\.5X` / `2\.5X`\)\*\* \| \[`qa_defense/final_defense_basic_qa_audio_1x_en\.mp3`\].*\|",
            f"| **Basic Concepts Audio (`1X` / `1.5X` / `2.5X`)** | [`qa_defense/final_defense_basic_qa_audio_1x_en.mp3`](./qa_defense/final_defense_basic_qa_audio_1x_en.mp3) | `{format_mmss(dur_1x)}` (`1X`), [`{format_mmss(dur_1_5x)}` (`1.5X`)](./qa_defense/final_defense_basic_qa_audio_1.5x_en.mp3), and [`{format_mmss(dur_2_5x)}` (`2.5X`)](./qa_defense/final_defense_basic_qa_audio_2.5x_en.mp3) rapid-fire two-voice drills. |",
            trm,
        )
        top_readme.write_text(trm, encoding="utf-8")

    OUT_BASIC_JSON.write_text(
        json.dumps(
            {
                "total_1x_sec": round(dur_1x, 2),
                "total_1_5x_sec": round(dur_1_5x, 2),
                "total_2_5x_sec": round(dur_2_5x, 2),
                "items": meta_items,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"      Done! Wrote {OUT_BASIC_MD.name} and {OUT_BASIC_JSON.name}.", flush=True)


def main() -> None:
    lint_basic_entries(BASIC_QA_ENTRIES)
    if "--lint-only" in sys.argv:
        return
    asyncio.run(synthesize_basic_all(BASIC_QA_ENTRIES))


if __name__ == "__main__":
    main()
