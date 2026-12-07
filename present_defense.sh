#!/usr/bin/env bash
# =============================================================================
# HyprBeamer — One-Command PhD Defense Launcher for CachyOS + Hyprland (Wayland)
#
# Deck: final_defense_slides.pdf (V6, 262 pages = formal talk + backup appendix).
# Pacing: ~40 min main deck at 1.3x inside the strict 45-minute defense limit.
#
# Replicates & enhances PowerPoint Presenter View (PPT 演讲者模式) natively on Linux:
#   - Laptop Screen (eDP-1 @ 1.6x): Speaker Console with Current/Next slides,
#     [Speech | Slide Q&A (Q) | 70-Concept Q&A Bank (Ctrl+K)] Teleprompter,
#     Defense Quota Timer, Chapter Scrubber, Search (Ctrl+S), & Grid (G).
#   - External Projector (HDMI / DP / USB-C): Borderless 16:9 Vector PDF Stage
#     with Laser (L / Right-Click), Spotlight (S), Pen (P), Zoom (Z),
#     Audience Freeze (F), Blackout (B), and automatic HDMI hotplug recovery.
#
# Usage:
#   ./present_defense.sh --check            # Venue preflight (10-min setup): GTK/Poppler, Hyprland
#                                           #   mode + monitors + mirror check, PDF pages/links,
#                                           #   transcript/audio, 1080p render ms. Exits 0.
#   ./present_defense.sh                    # Auto dual-screen on Hyprland (default quota: see --help)
#   ./present_defense.sh --quota 40m        # 40-minute brisk target (1.3x deck pace)
#   ./present_defense.sh --quota 45m        # Full 45-minute defense limit
#   ./present_defense.sh --windowed         # Windowed single-laptop rehearsal mode
#   ./present_defense.sh --resume           # Resume last saved slide/timer/ink session
#   ./present_defense.sh --fresh            # Ignore any saved session checkpoint
#   ./present_defense.sh --page 104         # Jump straight to a slide (1-based)
#   ./present_defense.sh --extend-monitors  # Un-mirror ONLY mirrored external outputs to 1.0x
#                                           #   extended (laptop panel scale is never touched)
#   ./present_defense.sh --help             # Full presenter option list
#
# Every option except --check is forwarded unchanged to `python3 -m beamer_presenter.app`.
# Before launching, `pdfinfo` verifies the PDF so a half-compiled deck (pdflatex mid-build)
# fails fast with a clear message instead of rendering blank slides on the projector.
# Set HYPRBEAMER_EXPECTED_PAGES to change the expected page count (default 262; mismatch = warning).
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH:-}"
PYTHON=/usr/bin/python3
EXPECTED_PAGES="${HYPRBEAMER_EXPECTED_PAGES:-262}"

# ---------------------------------------------------------------------------
# Split launcher-only flags (--check) from presenter flags; find the target PDF.
# ---------------------------------------------------------------------------
RUN_CHECK=0
PDF=""
APP_ARGS=()
for arg in "$@"; do
    case "$arg" in
        --check) RUN_CHECK=1 ;;
        *)
            APP_ARGS+=("$arg")
            if [[ -z "$PDF" && "$arg" != -* && "$arg" == *.pdf ]]; then
                PDF="$arg"
            fi
            ;;
    esac
done
PDF="${PDF:-${SCRIPT_DIR}/final_defense_slides.pdf}"

# Prevent XWayland integer GDK_SCALE=2 (from ~/.config/hypr/lua/host_env.lua) from affecting GTK if X11 ever probed
if [[ "${GDK_BACKEND:-}" != "x11" && "${GDK_BACKEND:-}" != "broadway" ]]; then
    unset GDK_SCALE GDK_DPI_SCALE || true
fi

# ---------------------------------------------------------------------------
# --check: venue preflight. Prints a report and always exits 0.
# ---------------------------------------------------------------------------
if [[ "$RUN_CHECK" == 1 ]]; then
    exec "$PYTHON" - "$PDF" "$EXPECTED_PAGES" <<'PYEOF'
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

pdf = Path(sys.argv[1]).expanduser().resolve()
expected_pages = int(sys.argv[2])
warnings: list[str] = []


def section(title: str) -> None:
    print(f"\n== {title} ==")


def warn(msg: str) -> None:
    warnings.append(msg)
    print(f"  [WARN] {msg}")


print("HyprBeamer venue preflight")

# 1. Toolkit versions ---------------------------------------------------------
section("Toolkit")
from beamer_presenter.hyprland_ipc import (  # noqa: E402
    HyprlandController,
    choose_monitor_pair,
    ensure_wayland_hyprland_env,
    list_gdk_monitors,
)

ensure_wayland_hyprland_env()  # must run before GTK opens a display (WAYLAND_DISPLAY / GDK_BACKEND)
import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Poppler", "0.18")
from gi.repository import Gdk, Gtk, Poppler  # noqa: E402

print(f"  GTK {Gtk.get_major_version()}.{Gtk.get_minor_version()}.{Gtk.get_micro_version()}"
      f" | Poppler {Poppler.get_version()} | Python {sys.version.split()[0]}")
for tool in ("pdfinfo", "mpv", "hyprctl"):
    print(f"  {tool:8s}: {shutil.which(tool) or 'not found'}")

# 2. Hyprland -----------------------------------------------------------------
section("Hyprland")
hypr = HyprlandController()
print(f"  mode: {hypr.mode_name}"
      f" (HYPRLAND_INSTANCE_SIGNATURE={'set' if os.environ.get('HYPRLAND_INSTANCE_SIGNATURE') else 'unset'},"
      f" GDK_BACKEND={os.environ.get('GDK_BACKEND', '') or 'auto'})")
if hypr.active:
    mons = hypr.query_monitors(include_all=True)
    for m in mons:
        mirror = str(m.get("mirrorOf") or "none")
        print(f"  {str(m.get('name')):10s} {m.get('width')}x{m.get('height')}@{float(m.get('refreshRate') or 0):.0f}Hz"
              f" scale={m.get('scale')} pos={m.get('x')},{m.get('y')}"
              f" mirrorOf={mirror}{' DISABLED' if m.get('disabled') else ''}")
    mirrored = hypr.detect_mirrored_monitors()
    if mirrored:
        warn(f"mirrored outputs {mirrored}: the projector would show the speaker console. "
             "Run with --extend-monitors or use the console's 'Switch to Extended' action.")
    else:
        print("  mirror check: OK (no mirrored outputs)")
    if len([m for m in mons if not m.get("disabled")]) < 2:
        warn("only one active output: plug in the projector before launching (hotplug also works).")
    print(f"  event socket: {HyprlandController.event_socket_path() or 'not found'}")
else:
    print("  not running inside Hyprland: rules/monitor moves are skipped (windowed rehearsal still works).")

try:
    if Gtk.init_check() and Gdk.Display.get_default() is not None:
        gmons = list_gdk_monitors()
        if not gmons:
            warn("GDK reports no monitors.")
        for gm in gmons:
            print(f"  GDK {gm.connector:10s} {gm.width}x{gm.height} logical, scale={gm.scale:g},"
                  f" {'internal' if gm.is_internal else 'external'}")
        spk, aud = choose_monitor_pair(gmons)
        if spk is not None:
            print(f"  auto pick: speaker={spk.connector} audience={aud.connector}"
                  f"{' (same screen: single-display mode)' if spk is aud else ''}")
    else:
        warn("GTK could not open a display (no Wayland/X11 session in this shell?).")
except Exception as exc:  # noqa: BLE001
    warn(f"GDK monitor probe failed: {exc}")

# 3. PDF ----------------------------------------------------------------------
section("PDF")
doc = None
n_pages = 0
if not pdf.is_file():
    warn(f"PDF not found: {pdf}")
else:
    st = pdf.stat()
    age_min = (time.time() - st.st_mtime) / 60.0
    print(f"  {pdf}  ({st.st_size / 1e6:.1f} MB, modified {age_min:.0f} min ago)")
    if shutil.which("pdfinfo"):
        r = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=False)
        if r.returncode != 0:
            warn(f"pdfinfo failed (half-compiled PDF?): {r.stderr.strip()[:200]}")
    try:
        doc = Poppler.Document.new_from_file(pdf.as_uri(), None)
        n_pages = doc.get_n_pages()
        flag = "OK" if n_pages == expected_pages else f"expected {expected_pages}"
        print(f"  pages: {n_pages} ({flag})")
        if n_pages != expected_pages:
            warn(f"page count {n_pages} != {expected_pages} (stale or newer deck build?)")
        n_links = n_goto = 0
        for i in range(n_pages):
            for lm in doc.get_page(i).get_link_mapping():
                n_links += 1
                if lm.action is not None and lm.action.type == Poppler.ActionType.GOTO_DEST:
                    n_goto += 1
        print(f"  links: {n_links} total, {n_goto} internal (goto)")
    except Exception as exc:  # noqa: BLE001
        warn(f"Poppler could not open the PDF: {exc}")

# 4. Transcript & audio -------------------------------------------------------
section("Transcript & audio")
index_page = None
if n_pages:
    try:
        from beamer_presenter.transcript_loader import DeckTranscript

        deck = DeckTranscript(pdf, n_pages)
        index_page = deck.master_index_page
        n_body = sum(1 for sn in deck.slides.values() if (sn.body or "").strip())
        print(f"  sources: {', '.join(deck.sources_loaded) or 'none'}")
        print(f"  formal slides: {deck.formal_count} | slides with notes: {n_body}/{n_pages}"
              f" | master index: {index_page} | base pace: {deck.transcript_base_speed:g}x"
              f" | formal speech: {deck.formal_speech_end_s / 60:.1f} min")
        if not deck.sources_loaded:
            warn("no transcript sources loaded: the teleprompter will be empty.")
        audio_dir = pdf.parent / "audio" / "slides"
        n_audio = sum(1 for pg in range(1, deck.formal_count + 1) if (audio_dir / f"slide_{pg:03d}.mp3").is_file())
        print(f"  rehearsal audio: {n_audio}/{deck.formal_count} formal slides in {audio_dir}")
    except Exception as exc:  # noqa: BLE001
        warn(f"transcript load failed: {exc}")

# 5. Render latency -----------------------------------------------------------
section("Render latency (1920x1080, cold)")
if doc is not None and n_pages:
    import cairo

    pages = [p for p in dict.fromkeys([1, 2, index_page or 0, n_pages]) if 1 <= p <= n_pages]
    for pg in pages:
        page = doc.get_page(pg - 1)
        pw, ph = page.get_size()
        scale = min(1920 / pw, 1080 / ph)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
        cr = cairo.Context(surf)
        cr.set_source_rgb(1, 1, 1)
        cr.paint()
        t0 = time.perf_counter()
        cr.scale(scale, scale)
        page.render(cr)
        surf.flush()
        ms = (time.perf_counter() - t0) * 1000.0
        print(f"  page {pg:3d}: {ms:6.1f} ms")
        if ms > 250:
            warn(f"page {pg} took {ms:.0f} ms at 1080p (laptop on battery / power-saver?).")

section("Summary")
if warnings:
    print(f"  {len(warnings)} warning(s):")
    for w in warnings:
        print(f"   - {w}")
else:
    print("  all checks passed — ready to present.")
sys.exit(0)
PYEOF
fi

# ---------------------------------------------------------------------------
# Fast PDF integrity gate: a PDF that pdflatex is still writing fails here, not on the projector.
# ---------------------------------------------------------------------------
if [[ ! -f "$PDF" ]]; then
    echo "present_defense.sh: PDF not found: $PDF" >&2
    echo "  Build it first (e.g. latexmk) or pass the deck path as the first argument." >&2
    exit 1
fi
if command -v pdfinfo >/dev/null 2>&1; then
    if ! PDF_INFO="$(pdfinfo "$PDF" 2>&1)"; then
        echo "present_defense.sh: '$PDF' is unreadable — probably half-compiled (pdflatex still running?)." >&2
        echo "  Wait for the build to finish, then relaunch. pdfinfo said:" >&2
        echo "$PDF_INFO" | head -n 3 | sed 's/^/    /' >&2
        exit 1
    fi
    PDF_PAGES="$(awk '/^Pages:/ {print $2}' <<<"$PDF_INFO")"
    if [[ -n "$PDF_PAGES" && "$PDF_PAGES" != "$EXPECTED_PAGES" ]]; then
        echo "present_defense.sh: warning: $PDF has $PDF_PAGES pages (expected $EXPECTED_PAGES); launching anyway." >&2
    fi
fi

# Layer-3 idle lock: wrap in `systemd-inhibit --what=idle` ONLY if Polkit allows it without a password prompt!
# (`pkcheck` without `-u` checks non-interactively in <5ms and never hangs headless/SSH/test runs.)
if [[ "${GDK_BACKEND:-}" != "broadway" ]] \
   && command -v systemd-inhibit >/dev/null 2>&1 \
   && command -v pkcheck >/dev/null 2>&1 \
   && pkcheck --action-id org.freedesktop.login1.inhibit-block-idle --process "$$" >/dev/null 2>&1; then
    exec systemd-inhibit \
        --what=idle \
        --who="HyprBeamer" \
        --why="Live PhD Defense Presentation" \
        "$PYTHON" -m beamer_presenter.app "${APP_ARGS[@]}"
fi

exec "$PYTHON" -m beamer_presenter.app "${APP_ARGS[@]}"
