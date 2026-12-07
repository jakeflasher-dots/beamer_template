#!/usr/bin/env python3
"""
Build the Complete Unified PhD Defense Deliverables inside presentation/final_defense/:
  1. final_defense_slides.pdf         (102-page whole Beamer PDF with continuous numbering & 3 logos)
  2. final_defense_audio_1x_en.mp3    (1.0X natural speaking cadence, +0%, 1.0s slide transitions)
  3. final_defense_audio_1.5x_en.mp3  (1.5X pitch-preserving accelerated audio via WSOLA atempo=1.5)
  4. final_defense_audio_2.5x_en.mp3  (2.5X pitch-preserving rapid-review audio via atempo=2.0,atempo=1.25)
  5. final_defense_video_en.mp4       (1920x1080 Full HD 16:9 subtitle-free walkthrough video, -sn)
  6. final_defense_transcript_en.md   (unified timestamped verbatim spoken defense script across all 102 slides)

Default: Merges all 3 dissertation modules + synthesis & two separate closing slides (102 slides total):
  - Opening & Unified Overview (Pages 1..5, Cover + Slides 1..4 / 101)
  - Part I / Ch. 5 GPUsim (gpusim_opening: 39 slides, Pages 6..44, Slides 5..43 / 101)
  - Part II / Ch. 3 Tab-RD (tabrd_opening: 24 slides, Pages 45..68, Slides 44..67 / 101)
  - Part III / Ch. 4 VitaBeta (vitabeta_opening: 31 slides, Pages 69..99, Slides 68..98 / 101)
  - Unified Synthesis + Two Closing Slides (Pages 100..102, Slides 99..101 / 101)

Pass --stage1-only to build only Opening + Part I (GPUsim) + Part II (Tab-RD) (68 slides).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FINAL_ROOT = Path(__file__).resolve().parents[1]
PRES_ROOT = FINAL_ROOT.parent
TABRD_ROOT = PRES_ROOT / "tabrd_opening"
VB_ROOT = PRES_ROOT / "vitabeta_opening"
GPUSIM_ROOT = PRES_ROOT / "gpusim_opening"

SLIDES_DIR = FINAL_ROOT / "slides"
PREVIEW_DIR = SLIDES_DIR / "preview"

OUT_PDF = FINAL_ROOT / "final_defense_slides.pdf"
OUT_MP3_1X = FINAL_ROOT / "final_defense_audio_1x_en.mp3"
OUT_MP3_1_3X = FINAL_ROOT / "final_defense_audio_1.3x_en.mp3"
OUT_MP3_1_5X = FINAL_ROOT / "final_defense_audio_1.5x_en.mp3"
OUT_MP3_2_5X = FINAL_ROOT / "final_defense_audio_2.5x_en.mp3"
LEGACY_MP3 = FINAL_ROOT / "final_defense_audio_en.mp3"
OUT_MP4 = FINAL_ROOT / "final_defense_video_en.mp4"
OUT_MD = FINAL_ROOT / "final_defense_transcript_en.md"

SLIDE_PAUSE_SEC = 1.0


def get_audio_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def format_mmss(seconds: float) -> str:
    total_sec = int(round(seconds))
    if total_sec >= 3600:
        h = total_sec // 3600
        m = (total_sec % 3600) // 60
        s = total_sec % 60
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{total_sec // 60:02d}:{total_sec % 60:02d}"


def compile_unified_pdf(with_all_parts: bool) -> int:
    env = os.environ.copy()
    env["TEXINPUTS"] = f".:{SLIDES_DIR}:{PRES_ROOT}:" + env.get("TEXINPUTS", "")

    cmd = ["latexmk", "-g", "-pdf", "-interaction=nonstopmode", "-halt-on-error"]
    if not with_all_parts:
        cmd.extend(["-usepretex=\\def\\StageOneOnly{1}"])
    cmd.append("final_defense_deck.tex")

    print(f"[1/5] Compiling unified Beamer PDF (with_all_parts={with_all_parts})...")
    subprocess.run(cmd, cwd=str(SLIDES_DIR), env=env, check=True)

    built_pdf = SLIDES_DIR / "final_defense_deck.pdf"
    shutil.copy2(built_pdf, OUT_PDF)

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in PREVIEW_DIR.glob("slide*.png"):
        old_png.unlink()

    print("[2/5] Rasterizing unified PDF pages at 305 DPI (Full HD 1920x1080 source)...")
    subprocess.run(
        ["pdftoppm", "-png", "-r", "305", str(OUT_PDF), str(PREVIEW_DIR / "slide")],
        check=True,
    )
    pngs = sorted(PREVIEW_DIR.glob("slide-*.png"))
    print(f"      Rendered {len(pngs)} unified slide PNGs.")
    return len(pngs)


def parse_transcript_entries(md_path: Path) -> list[tuple[str, str]]:
    """Extract [(heading_title, spoken_paragraph), ...] from chapter transcript MD."""
    if not md_path.exists():
        return []
    text = md_path.read_text(encoding="utf-8")
    blocks = re.split(r"^##\s+", text, flags=re.MULTILINE)[1:]
    entries: list[tuple[str, str]] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        header = re.sub(r"\s*\[`[^`]+`,\s*`[^`]+`\]\s*$", "", lines[0]).strip()
        body_lines = []
        for ln in lines[1:]:
            ln_clean = re.sub(r"^-\s+", "", ln).strip()
            body_lines.append(ln_clean)
        entries.append((header, " ".join(body_lines)))
    return entries


def collect_slide_audio_and_scripts(with_all_parts: bool) -> list[dict]:
    sys.path.insert(0, str(FINAL_ROOT / "scripts"))
    from update_polished_transcript import POLISHED_SCRIPTS, SLIDE_HEADERS

    total_pages = 129 if with_all_parts else 87
    slide_audio_dir = FINAL_ROOT / "audio" / "slides"
    items: list[dict] = []
    for page in range(1, total_pages + 1):
        mp3_p = slide_audio_dir / f"slide_{page:03d}.mp3"
        if not mp3_p.exists():
            raise FileNotFoundError(
                f"Missing {mp3_p}; run scripts/rebuild_main_media.py to synthesize 129 slide MP3s."
            )
        part_lbl, hdr_title = SLIDE_HEADERS[page]
        items.append(
            {
                "part": part_lbl,
                "mp3": mp3_p,
                "title": hdr_title,
                "script": POLISHED_SCRIPTS[page],
            }
        )
    return items


def build_speed_variant(src_mp3: Path, dst_mp3: Path, atempo_chain: str, speed_label: str) -> float:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src_mp3),
            "-filter:a", atempo_chain,
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(dst_mp3),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    dur = get_audio_duration(dst_mp3)
    print(f"      Built {dst_mp3.name} ({speed_label}): {format_mmss(dur)} ({dur:.1f}s)")
    return dur


def build_unified_audio_and_video(items: list[dict], png_count: int) -> dict[str, float]:
    if len(items) != png_count:
        raise RuntimeError(
            f"Slide count mismatch: unified PDF has {png_count} pages, "
            f"but collected {len(items)} per-slide audio tracks!"
        )

    pngs = sorted(PREVIEW_DIR.glob("slide-*.png"))

    pause_mp3 = FINAL_ROOT / "_pause_100s.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", f"{SLIDE_PAUSE_SEC:.2f}", "-c:a", "libmp3lame", "-b:a", "96k",
            str(pause_mp3),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    pause_dur = get_audio_duration(pause_mp3)

    print(f"[3/5] Concatenating {len(items)} slide MP3s into {OUT_MP3_1X.name} (1X)...")
    audio_concat = FINAL_ROOT / "_audio_concat.txt"
    ac_lines = []
    for i, item in enumerate(items):
        item["duration_sec"] = get_audio_duration(item["mp3"])
        ac_lines.append(f"file '{item['mp3']}'")
        if i + 1 < len(items):
            ac_lines.append(f"file '{pause_mp3}'")
    audio_concat.write_text("\n".join(ac_lines) + "\n", encoding="utf-8")

    # Encode 1X cleanly to uniform 24 kHz mono 96 kbps MP3
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(audio_concat),
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(OUT_MP3_1X),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    audio_concat.unlink(missing_ok=True)
    pause_mp3.unlink(missing_ok=True)
    LEGACY_MP3.unlink(missing_ok=True)

    dur_1x = get_audio_duration(OUT_MP3_1X)
    print(f"      Built {OUT_MP3_1X.name} (1X): {format_mmss(dur_1x)} ({dur_1x:.1f}s)")

    print("[4/5] Generating pitch-preserving 1.3X (~40m target), 1.5X, and 2.5X whole audio versions...")
    dur_1_3x = build_speed_variant(OUT_MP3_1X, OUT_MP3_1_3X, "atempo=1.3", "1.3X")
    dur_1_5x = build_speed_variant(OUT_MP3_1X, OUT_MP3_1_5X, "atempo=1.5", "1.5X")
    dur_2_5x = build_speed_variant(OUT_MP3_1X, OUT_MP3_2_5X, "atempo=2.0,atempo=1.25", "2.5X")

    print(f"[5/5] Muxing subtitle-free 1920x1080 16:9 video ({len(pngs)} slides) into {OUT_MP4.name}...")
    vid_concat = FINAL_ROOT / "_video_ffconcat.txt"
    vc_lines = ["ffconcat version 1.0"]
    cur_t = 0.0
    for idx, (item, png_p) in enumerate(zip(items, pngs)):
        item["start_sec"] = cur_t
        item["end_sec"] = cur_t + item["duration_sec"]
        seg_dur = item["duration_sec"] + (pause_dur if idx + 1 < len(items) else 0.0)
        vc_lines.append(f"file '{png_p}'")
        vc_lines.append(f"duration {seg_dur:.4f}")
        cur_t += seg_dur
    vc_lines.append(f"file '{pngs[-1]}'")
    vid_concat.write_text("\n".join(vc_lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(vid_concat),
            "-i", str(OUT_MP3_1X),
            "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
            "-r", "24",
            "-c:v", "libx264", "-preset", "fast", "-tune", "stillimage", "-crf", "19",
            "-c:a", "aac", "-b:a", "128k",
            "-sn",
            "-t", f"{dur_1x:.3f}",
            str(OUT_MP4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    vid_concat.unlink(missing_ok=True)
    print(f"      Built {OUT_MP4.name} (1920x1080 subtitle-free 16:9, {format_mmss(dur_1x)}).")

    # Write unified verbatim transcript markdown
    scope_desc = (
        "Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing"
        if any("Part III" in x["part"] for x in items)
        else "Opening + Part I (`GPUsim`) + Part II (`Tab-RD`)"
    )
    md_lines = [
        f"# Unified PhD Thesis Defense Verbatim Transcript ({scope_desc})",
        "",
        f"- **Whole Final Slide PDF (`{len(items)}` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)",
        "- **Whole Final PowerPoint (`4K` + Stage Notes)**: [`final_defense_slides.pptx`](./final_defense_slides.pptx)",
        "- **Whole Final Video (`1920x1080`, Subtitle-Free `16:9`)**: [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)",
        f"- **Whole Audio — `1X` Speed (`{format_mmss(dur_1x)}`, `{dur_1x:.1f}s`)**: [`final_defense_audio_1x_en.mp3`](./final_defense_audio_1x_en.mp3)",
        f"- **Whole Audio — `1.5X` Speed (`{format_mmss(dur_1_5x)}`, `{dur_1_5x:.1f}s`)**: [`final_defense_audio_1.5x_en.mp3`](./final_defense_audio_1.5x_en.mp3)",
        f"- **Whole Audio — `2.5X` Speed (`{format_mmss(dur_2_5x)}`, `{dur_2_5x:.1f}s`)**: [`final_defense_audio_2.5x_en.mp3`](./final_defense_audio_2.5x_en.mp3)",
        "- **Voice & Base Podium Cadence**: `en-US-AndrewMultilingualNeural` at `+0%` (`1.0x` natural live defense pace, `1.0s` slide transitions)",
        "",
        "---",
        "",
    ]
    for idx, item in enumerate(items, start=1):
        ts = f"{format_mmss(item['start_sec'])} - {format_mmss(item['end_sec'])}"
        md_lines.append(
            f"## PDF Page {idx} ({item['part']}) — {item['title']} [`{ts}`, `{item['duration_sec']:.1f}s`]"
        )
        md_lines.append("")
        md_lines.append(item["script"])
        md_lines.append("")

    OUT_MD.write_text("\n".join(md_lines).rstrip() + "\n", encoding="utf-8")
    if len(items) == 113:
        sys.path.insert(0, str(FINAL_ROOT / "scripts"))
        from update_polished_transcript import update_transcript_markdown, validate_all_scripts
        validate_all_scripts()
        update_transcript_markdown()
    else:
        print(f"      Wrote {OUT_MD.name}.")
    return {"1x": dur_1x, "1.3x": dur_1_3x, "1.5x": dur_1_5x, "2.5x": dur_2_5x}


def main() -> None:
    with_all_parts = "--stage1-only" not in sys.argv
    png_count = compile_unified_pdf(with_all_parts=with_all_parts)
    items = collect_slide_audio_and_scripts(with_all_parts=with_all_parts)
    build_unified_audio_and_video(items, png_count)


if __name__ == "__main__":
    main()
