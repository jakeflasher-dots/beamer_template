#!/usr/bin/env python3
"""
HyprBeamer v2.1 — Native Wayland GTK4 + Poppler PDF Presenter Studio (PPT 演讲者模式)
purpose-built and adversarially hardened for CachyOS + Hyprland (v0.55–0.57+ Lua & Legacy).

Highlights:
  - Outer Screen (Projector / External Monitor): Borderless 16:9 full-bleed vector PDF slide,
    laser pointer (L or Right-Click hold), Spotlight (S), pen/highlighter ink with undo, viewport
    vector zoom, isolated Audience Freeze (F) with private preview + Push (Shift+F),
    blackout/whiteout, and automatic HDMI hotplug/disconnect recovery.
  - Main Screen (Laptop eDP-1): ONE 40 px studio bar (also the window titlebar) and three layouts:
      * Prompter XL (default): ~2/3 of the console is teleprompter (提词器); a slim left column holds
        the live slide, the weighted chapter scrubber, the Next / "Audience sees" PiP and the podium timer.
      * Zen: the left column collapses, the teleprompter takes ~85 % and a 200×113 Next PiP floats.
      * Classic: balanced 45 / 55 split for heavy drawing / zooming.
    `V` cycles the layouts, `Ctrl+B` toggles the left column.
  - Audience-consistent slide numbering (`37 / 125 · p.38`), 40m target pace HUD with a continuous Δ,
    Talk / Q&A split clocks, detour-return strip, on-slide link chips, and a 121-entry Q&A bank.
"""

from __future__ import annotations

import argparse
from collections import deque
from datetime import datetime
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time
from typing import Any
import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("GLib", "2.0")
gi.require_version("Gsk", "4.0")
gi.require_version("Graphene", "1.0")
gi.require_version("Pango", "1.0")
from gi.repository import Gdk, GLib, Graphene, Gsk, Gtk, Pango  # noqa: E402

from .canvas import InkStroke, SharedStageState, SlideCanvas  # noqa: E402
from .canvas import HL_PALETTE, PEN_PALETTE  # noqa: E402,F401  (PEN_PALETTE re-exported for old imports)
from .hyprland_ipc import (  # noqa: E402
    AUDIENCE_WIN_TITLE,
    CONSOLE_WIN_TITLE,
    HyprlandController,
    MonitorInfo,
    choose_monitor_pair,
    ensure_wayland_hyprland_env,
    list_gdk_monitors,
)
try:
    from .math_markup import tex_to_pango, tex_to_plain  # noqa: E402
except ImportError:
    from math_markup import tex_to_pango, tex_to_plain  # type: ignore[no-redef]  # noqa: E402
from .pdf_engine import PdfEngine  # noqa: E402
from .transcript_loader import (  # noqa: E402
    QUOTA_MODES,
    DeckTranscript,
    QAEntry,
    SearchHit,
    SlideNote,
    estimate_1_3x_duration,
    fmt_mmss,
)

# Quota cycle order (`40m` target first; the hard 45-minute limit second).
QUOTA_ORDER = ["40m", "45m", "49m", "30m"]
DEFAULT_QUOTA = "40m"
TALK_LIMIT_S = 45 * 60.0

# Q&A / basic-concept MP3s are 1.0x renders; play them at the same brisk 1.3x as the talk.
QA_AUDIO_SPEED = 1.3

LAYOUT_MODES = ("xl", "zen", "classic")
PROMPTER_MIN_W = 330  # px the teleprompter keeps even when the divider is dragged right
LAYOUT_LABELS = {"xl": "Prompter XL", "zen": "Zen", "classic": "Classic"}

# Keys a wireless presenter clicker can send. They must never be swallowed by a focused entry or dialog.
CLICKER_KEYS = {Gdk.KEY_Page_Up, Gdk.KEY_Page_Down, Gdk.KEY_F5, Gdk.KEY_period, Gdk.KEY_b, Gdk.KEY_B}
# Subset that is safe to forward even out of a text entry (never typed as query text).
CLICKER_NAV_KEYS = {Gdk.KEY_Page_Up, Gdk.KEY_Page_Down, Gdk.KEY_F5}

# Q&A bank filter chips: compact 6 primary pills on one bar + secondary topics inside `Topic ▾`.
BANK_PRIMARY_CHIPS: list[tuple[str, str]] = [
    ("All", "All"),
    ("Basic", "Basic Concepts"),
    ("Deep", "Deep Audit"),
    ("GPUsim", "GPUsim"),
    ("Tab-RD", "Tab-RD"),
    ("VitaBeta", "VitaBeta"),
]
BANK_MORE_CHIPS: list[tuple[str, str]] = [
    ("Locality", "Locality"),
    ("Cache", "Cache"),
    ("Memory", "Memory"),
    ("CPU", "CPU"),
    ("Simulation", "Simulation"),
    ("GPU Arch", "Modern GPU"),
    ("Instrument.", "Instrumentation"),
    ("Stats", "Statistics"),
    ("ML", "Machine Learning"),
    ("Opening", "Opening"),
]
BANK_DOMAIN_CHIPS: list[tuple[str, str]] = BANK_PRIMARY_CHIPS + BANK_MORE_CHIPS

STAGE_CSS = """
window.audience-stage { background-color: #000000; }
window.console-dark { background-color: #0B1120; color: #F1F5F9; }
window.console-light { background-color: #EEF2F7; color: #0F172A; }

/* ---------- Studio bar (single 40 px row, also the CSD titlebar) ---------- */
.studio-bar {
    background-image: none;
    background-color: #060B14;
    border-bottom: 1px solid #1E293B;
    min-height: 39px;
    padding: 0px 6px;
}
.console-light .studio-bar { background-color: #DCE3EC; border-bottom: 1px solid #C3CEDB; }
.studio-handle, .studio-handle.titlebar, windowhandle.titlebar.studio-handle {
    min-height: 0px; padding: 0px; margin: 0px; background-image: none; box-shadow: none; border: none;
}
windowcontrols { margin-left: 4px; }
windowcontrols button {
    min-height: 22px; min-width: 22px; padding: 1px; margin: 0px 1px;
    border-radius: 6px; background-image: none; background-color: transparent;
    box-shadow: none; border: none; color: #94A3B8;
}
windowcontrols button:hover { background-color: rgba(148, 163, 184, 0.20); }
.console-light windowcontrols button { color: #334155; }
.seg-group > button { border-radius: 0px; margin: 0px; }
.seg-group > button:first-child { border-top-left-radius: 6px; border-bottom-left-radius: 6px; }
.seg-group > button:last-child { border-top-right-radius: 6px; border-bottom-right-radius: 6px; }

/* ---------- Banners & strips ---------- */
.alert-banner-danger { background-color: #7F1D1D; color: #FEF2F2; border-bottom: 1px solid #EF4444;
    padding: 4px 12px; font-weight: 800; font-size: 12.5px; }
.alert-banner-warn { background-color: #78350F; color: #FFFBEB; border-bottom: 1px solid #F59E0B;
    padding: 4px 12px; font-weight: 800; font-size: 12.5px; }
.alert-banner-info { background-color: #0F2942; color: #E0F2FE; border-bottom: 1px solid #38BDF8;
    padding: 4px 12px; font-weight: 700; font-size: 12.5px; }
.detour-strip { background-color: #102A3F; color: #E0F2FE; border-bottom: 1px solid #1F4D73;
    padding: 2px 10px; font-size: 12px; font-weight: 700; }
.console-light .detour-strip { background-color: #DBEAFE; color: #0C2D57; border-bottom: 1px solid #93C5FD; }
.edit-banner { background-color: #F59E0B; color: #1C1300; padding: 4px 12px;
    font-weight: 900; font-size: 13px; border-bottom: 1px solid #B45309; }
.toast { background-color: rgba(15, 23, 42, 0.94); color: #F8FAFC; border: 1px solid #38BDF8;
    border-radius: 10px; padding: 8px 16px; font-weight: 700; font-size: 13px; }

/* ---------- Pills, clock, pace ---------- */
.pill-counter { background-color: #003366; color: #FFFFFF; border-radius: 6px; padding: 3px 8px;
    font-weight: 800; font-size: 12.5px; font-feature-settings: "tnum"; }
.pill-appendix { background-color: #D95F0E; color: #FFFFFF; border-radius: 6px; padding: 3px 8px;
    font-weight: 800; font-size: 12.5px; font-feature-settings: "tnum"; }
.pill-jumpbuf { background-color: #F59E0B; color: #0F172A; border-radius: 6px; padding: 3px 8px;
    font-weight: 900; font-size: 12.5px; }
.clock-box { background-color: #111827; border: 1px solid #26334D; border-radius: 6px; padding: 1px 8px; }
.console-light .clock-box { background-color: #FFFFFF; border-color: #C3CEDB; }
.timer-digits { font-family: monospace; font-size: 15px; font-weight: 800; color: #F8FAFC; }
.console-light .timer-digits { color: #0F172A; }
.slide-timer-lbl { font-family: monospace; font-size: 11.5px; font-weight: 700; color: #38BDF8; }
.console-light .slide-timer-lbl { color: #0369A1; }
.wall-clock { font-family: monospace; font-size: 11.5px; font-weight: 700; color: #94A3B8; }
.console-light .wall-clock { color: #475569; }
.pace-good, .pace-warn, .pace-over {
    border-radius: 6px; padding: 3px 8px; font-size: 12px; font-weight: 800; font-feature-settings: "tnum";
}
.pace-good { background-color: rgba(13, 138, 114, 0.24); color: #34D399; border: 1px solid rgba(52, 211, 153, 0.45); }
.pace-warn { background-color: rgba(217, 95, 14, 0.25); color: #FBBF24; border: 1px solid rgba(251, 191, 36, 0.48); }
.pace-over { background-color: rgba(220, 38, 38, 0.28); color: #FCA5A5; border: 1px solid rgba(248, 113, 113, 0.55); }
.console-light .pace-good { color: #047857; background-color: #D1FAE5; }
.console-light .pace-warn { color: #92400E; background-color: #FEF3C7; }
.console-light .pace-over { color: #991B1B; background-color: #FEE2E2; }

/* ---------- Buttons & chips ---------- */
button.stage-btn, menubutton.stage-btn > button {
    background-image: none; background-color: #162033; color: #E2E8F0;
    border: 1px solid #293856; border-radius: 6px; padding: 2px 7px;
    min-height: 24px; min-width: 20px; font-size: 11.5px; font-weight: 700; box-shadow: none;
}
button.stage-btn:hover, menubutton.stage-btn > button:hover { background-color: #1F2E4A; border-color: #3B82F6; }
.console-light button.stage-btn, .console-light menubutton.stage-btn > button {
    background-color: #FFFFFF; color: #0F172A; border: 1px solid #C3CEDB;
}
.console-light button.stage-btn:hover, .console-light menubutton.stage-btn > button:hover {
    background-color: #F1F5F9; border-color: #3B82F6;
}
button.stage-btn-active, button.stage-btn-warn, button.stage-btn-danger {
    background-image: none; color: #FFFFFF; border-radius: 6px; padding: 2px 7px;
    min-height: 24px; min-width: 20px; font-size: 11.5px; font-weight: 800; box-shadow: none;
}
button.stage-btn-active { background-color: #0D8A72; border: 1px solid #14B8A6; }
button.stage-btn-warn { background-color: #B45309; border: 1px solid #F59E0B; }
button.stage-btn-danger { background-color: #B91C1C; border: 1px solid #F87171; }
popover.stage-popover > contents {
    background-color: #0F172A; color: #F1F5F9; border: 1px solid #334155; border-radius: 8px; padding: 8px;
}
.console-light popover.stage-popover > contents { background-color: #FFFFFF; color: #0F172A; border-color: #C3CEDB; }
.popover-caption { font-size: 10.5px; font-weight: 800; letter-spacing: 0.5px; color: #94A3B8; }
.console-light .popover-caption { color: #475569; }
.chip, button.chip {
    background-image: none; box-shadow: none; min-height: 0px; min-width: 0px;
    border-radius: 999px; padding: 1px 10px; font-size: 12px; font-weight: 800;
    background-color: #162540; color: #F1F5F9; border: 1px solid #2B456B;
}
.chip:hover, button.chip:hover { background-color: #1F3558; color: #FFFFFF; border-color: #38BDF8; }
.chip-link, button.chip-link {
    background-image: none; box-shadow: none; min-height: 20px; min-width: 0px;
    border-radius: 999px; padding: 1px 9px; font-size: 11.5px; font-weight: 800;
    background-color: #2A1A06; color: #FDE68A; border: 1px solid #855A14;
}
.chip-link:hover, button.chip-link:hover { background-color: #3D2608; border-color: #F59E0B; }
.chip-back, button.chip-back {
    background-image: none; box-shadow: none; min-height: 20px; min-width: 0px;
    border-radius: 999px; padding: 1px 9px; font-size: 11.5px; font-weight: 800;
    background-color: #0F2E2A; color: #5EEAD4; border: 1px solid #14B8A6;
}
.chip-active, button.chip-active { background-image: none; box-shadow: none; background-color: #0D8A72; color: #FFFFFF; border-color: #2DD4BF; }
.console-light .chip, .console-light button.chip {
    background-image: none; box-shadow: none;
    background-color: #E2E8F0; color: #0F172A; border-color: #94A3B8;
}
.console-light .chip:hover, .console-light button.chip:hover {
    background-color: #CBD5E1; color: #003366; border-color: #003366;
}
.console-light .chip-link, .console-light button.chip-link { background-color: #FEF3C7; color: #78350F; border-color: #F59E0B; }
.console-light .chip-back, .console-light button.chip-back { background-color: #CCFBF1; color: #065F46; border-color: #14B8A6; }
.console-light .chip-active, .console-light button.chip-active { background-color: #003366; color: #FFFFFF; border-color: #001F3F; }
button.filter-pill, menubutton.filter-pill > button {
    background-image: none; box-shadow: none;
    background-color: #162238; color: #F1F5F9;
    border: 1px solid #334155; border-radius: 6px;
    padding: 1px 8px; min-height: 22px; min-width: 0px;
    font-size: 11.5px; font-weight: 700;
}
button.filter-pill:hover, menubutton.filter-pill > button:hover {
    background-color: #223556; color: #FFFFFF; border-color: #38BDF8;
}
button.filter-pill-active, menubutton.filter-pill-active > button {
    background-image: none; box-shadow: none;
    background-color: #0D8A72; color: #FFFFFF;
    border: 1px solid #2DD4BF; border-radius: 6px;
    padding: 1px 8px; min-height: 22px; min-width: 0px;
    font-size: 11.5px; font-weight: 800;
}
.console-light button.filter-pill, .console-light menubutton.filter-pill > button {
    background-image: none; box-shadow: none;
    background-color: #E2E8F0; color: #0F172A; border: 1px solid #94A3B8;
}
.console-light button.filter-pill:hover, .console-light menubutton.filter-pill > button:hover {
    background-color: #CBD5E1; color: #003366; border-color: #003366;
}
.console-light button.filter-pill-active, .console-light menubutton.filter-pill-active > button {
    background-image: none; box-shadow: none;
    background-color: #003366; color: #FFFFFF; border: 1px solid #001F3F;
}
.qa-answer-card-dark {
    background-color: rgba(15, 23, 42, 0.65); border: 1px solid #1E293B;
    border-left: 4px solid #38BDF8; border-radius: 8px;
    padding: 11px 16px; margin: 4px 14px 6px 14px;
}
.qa-answer-card-light {
    background-color: #F8FAFC; border: 1px solid #CBD5E1;
    border-left: 4px solid #003366; border-radius: 8px;
    padding: 11px 16px; margin: 4px 14px 6px 14px;
}
searchentry.bank-search { min-height: 26px; padding: 1px 8px; font-size: 12.5px; }
.console-light searchentry.bank-search { background-color: #FFFFFF; color: #0F172A; border: 1px solid #94A3B8; border-radius: 6px; }
.bank-row { padding: 4px 10px; }
paned.bank-paned > separator { min-height: 2px; min-width: 2px; background-image: none; background-color: #1E293B; }
.console-light paned.bank-paned > separator { background-color: #CBD5E1; }
button.auto-chip { border-radius: 999px; padding: 0px 9px; min-height: 20px; font-size: 11px; font-weight: 900;
    background-image: none; box-shadow: none; }
button.auto-off { background-color: transparent; color: #64748B; border: 1px solid #334155; }
button.auto-on { background-color: rgba(20, 184, 166, 0.18); color: #2DD4BF; border: 1px solid #14B8A6; }
button.auto-held { background-color: rgba(245, 158, 11, 0.18); color: #FBBF24; border: 1px solid #F59E0B; }
.console-light button.auto-off { color: #64748B; border-color: #CBD5E1; }
.console-light button.auto-on { color: #0F766E; background-color: #CCFBF1; }
.console-light button.auto-held { color: #92400E; background-color: #FEF3C7; }
button.edit-pill {
    border-radius: 999px; padding: 0px 8px; min-height: 20px; min-width: 0px; font-size: 11px; font-weight: 800;
    background-image: none; box-shadow: none;
    background-color: rgba(56, 189, 248, 0.14); color: #7DD3FC; border: 1px solid rgba(56, 189, 248, 0.42);
}
button.edit-pill:hover { background-color: rgba(56, 189, 248, 0.28); color: #FFFFFF; border-color: #38BDF8; }
button.edit-pill-active {
    border-radius: 999px; padding: 0px 8px; min-height: 20px; min-width: 0px; font-size: 11px; font-weight: 900;
    background-image: none; box-shadow: none;
    background-color: #F59E0B; color: #0F172A; border: 1px solid #FBBF24;
}
.console-light button.edit-pill { background-color: #E0F2FE; color: #0369A1; border-color: #7DD3FC; }
.console-light button.edit-pill:hover { background-color: #BAE6FD; color: #0C4A6E; border-color: #0284C7; }
.console-light button.edit-pill-active { background-color: #D97706; color: #FFFFFF; border-color: #B45309; }
.beat-editing {
    background-color: rgba(245, 158, 11, 0.12);
    border: 2px solid #F59E0B;
    border-left: 5px solid #F59E0B;
    border-radius: 8px;
    padding: 8px 14px;
    margin: 2px 10px;
}
.console-light .beat-editing {
    background-color: #FFFBEB;
    border: 2px solid #D97706;
    border-left: 5px solid #D97706;
}
.inline-line-frame {
    border: 1px solid #38BDF8;
    border-radius: 6px;
    padding: 2px;
    background-color: #0B1324;
}
.console-light .inline-line-frame {
    border: 1px solid #0284C7;
    background-color: #FFFFFF;
}
textview.inline-line-editor, textview.inline-line-editor text {
    background-color: #0B1324;
    color: #FFFFFF;
    caret-color: #F59E0B;
}
.console-light textview.inline-line-editor, .console-light textview.inline-line-editor text {
    background-color: #FFFFFF;
    color: #0F172A;
    caret-color: #D97706;
}
textview.rehearsal-editor, textview.rehearsal-editor text {
    background-color: #0B1324;
    color: #F8FAFC;
    caret-color: #38BDF8;
    border: 1px solid #293856;
    border-radius: 6px;
}
.console-light textview.rehearsal-editor, .console-light textview.rehearsal-editor text {
    background-color: #FFFFFF;
    color: #0F172A;
    caret-color: #0284C7;
    border: 1px solid #94A3B8;
    border-radius: 6px;
}
.edit-stats-bar {
    color: #38BDF8;
    font-weight: 800;
    font-size: 12.5px;
    font-feature-settings: "tnum";
}
.console-light .edit-stats-bar { color: #0369A1; }

/* ---------- Left PiP column ---------- */
.pip-col { background-color: #0B1120; }
.console-light .pip-col { background-color: #E4EAF2; }
.panel-caption { font-size: 11px; font-weight: 800; letter-spacing: 0.4px; color: #94A3B8; }
.console-light .panel-caption { color: #475569; }
.next-title { font-size: 12.5px; font-weight: 700; color: #CBD5E1; }
.console-light .next-title { color: #1E293B; }
.timer-block { background-color: #0E1628; border: 1px solid #1E293B; border-radius: 10px; padding: 10px 12px; }
.console-light .timer-block { background-color: #FFFFFF; border-color: #C3CEDB; }
.timer-big { font-family: monospace; font-size: 34px; font-weight: 900; color: #F8FAFC; }
.console-light .timer-big { color: #0F172A; }
.timer-sub { font-size: 12.5px; font-weight: 700; color: #94A3B8; font-feature-settings: "tnum"; }
.console-light .timer-sub { color: #475569; }
.timer-pace { font-size: 17px; font-weight: 900; font-feature-settings: "tnum"; }
levelbar.slide-progress trough { min-height: 6px; border-radius: 3px; background-color: #1E293B; border: none; }
levelbar.slide-progress block.filled { background-color: #38BDF8; border-radius: 3px; }
.console-light levelbar.slide-progress trough { background-color: #CBD5E1; }
.zen-pip { border: 2px solid #38BDF8; border-radius: 6px; background-color: #020617; opacity: 0.92; }

/* ---------- Teleprompter (提词器) ---------- */
.notes-panel-dark { background-color: #0F172A; border-left: 1px solid #1E293B; }
.notes-panel-light { background-color: #FFFFFF; border-left: 1px solid #CBD5E1; }
.notes-header-dark { background-color: #111A2E; border-bottom: 1px solid #1E293B; padding: 4px 14px; }
.notes-header-light { background-color: #F8FAFC; border-bottom: 1px solid #E2E8F0; padding: 4px 14px; }
.part-tag { color: #7DD3FC; font-size: 12px; font-weight: 800; font-feature-settings: "tnum"; }
.console-light .part-tag { color: #0C4A6E; }
.slide-main-title-dark { color: #F8FAFC; font-size: 15.5px; font-weight: 800; }
.slide-main-title-light { color: #0F172A; font-size: 15.5px; font-weight: 800; }
.question-card-dark {
    background-color: rgba(13, 138, 114, 0.16); border-left: 4px solid #14B8A6;
    border-radius: 7px; padding: 7px 13px; margin: 6px 14px 2px 14px;
}
.question-card-light {
    background-color: #ECFEFF; border-left: 4px solid #0D8A72;
    border-radius: 7px; padding: 7px 13px; margin: 6px 14px 2px 14px;
}
.trap-card-dark { background-color: rgba(217, 119, 6, 0.15); border-left: 4px solid #F59E0B;
    border-radius: 7px; padding: 8px 12px; margin: 6px 14px; }
.trap-card-light { background-color: #FFFBEB; border-left: 4px solid #D97706;
    border-radius: 7px; padding: 8px 12px; margin: 6px 14px; }
.question-prefix { color: #2DD4BF; font-weight: 800; font-size: 11.5px; }
.console-light .question-prefix { color: #0F766E; }
.beat-row { padding: 6px 18px 6px 14px; margin: 0px 10px; border-left: 4px solid transparent; border-radius: 6px; }
.beat-active { background-color: rgba(56, 189, 248, 0.10); border-left: 4px solid #F59E0B; }
.console-light .beat-active { background-color: rgba(245, 158, 11, 0.12); border-left: 4px solid #D97706; }
.beat-past { opacity: 0.45; }
.beat-num { color: #64748B; font-weight: 800; font-feature-settings: "tnum"; }
progressbar.beat-progress { min-height: 3px; }
progressbar.beat-progress trough { min-height: 3px; min-width: 0px; margin: 0px; padding: 0px; border: none; border-radius: 2px; background-color: rgba(148, 163, 184, 0.18); }
progressbar.beat-progress progress { min-height: 3px; min-width: 0px; margin: 0px; border: none; border-radius: 2px; background-color: #14B8A6; }
progressbar.bp-warn progress { background-color: #F59E0B; }
progressbar.bp-over progress { background-color: #EF4444; }
.transition-cue { padding: 10px 18px 4px 28px; color: #2DD4BF; font-weight: 700; font-size: 13.5px; }
.console-light .transition-cue { color: #0F766E; }
.search-row { padding: 7px 10px; }
.help-text { font-family: monospace; font-size: 13.5pt; color: #E2E8F0; }

/* ---------- Lists, entries, grid ---------- */
.console-dark list, .console-dark listbox { background-image: none; background-color: #0B1324; color: #F1F5F9; }
.console-dark list > row, .console-dark listbox row {
    background-image: none; background-color: #111C33; color: #F1F5F9; border-bottom: 1px solid #1E293B;
}
.console-dark list > row:hover, .console-dark listbox row:hover { background-color: #182847; }
.console-dark list > row:selected, .console-dark listbox row:selected {
    background-image: none; background-color: #1E3A5F; border-left: 3px solid #F59E0B;
}
.console-light list, .console-light listbox { background-image: none; background-color: #F8FAFC; color: #0F172A; }
.console-light list > row, .console-light listbox row {
    background-image: none; background-color: #FFFFFF; color: #0F172A; border-bottom: 1px solid #E2E8F0;
}
.console-light list > row:hover, .console-light listbox row:hover { background-color: #F1F5F9; }
.console-light list > row:selected, .console-light listbox row:selected {
    background-image: none; background-color: #DBEAFE; border-left: 3px solid #D95F0E;
}
.console-dark entry { background-image: none; background-color: #141E33; color: #F8FAFC;
    border: 1px solid #293856; border-radius: 6px; }
flowboxchild:selected .thumb-card, flowboxchild:selected .thumb-card-current {
    border: 2px solid #38BDF8; background-color: #1E3A5F;
}
.thumb-card { background-color: #111827; border: 1px solid #28354E; border-radius: 6px; padding: 5px; }
.thumb-card-current { background-color: #172554; border: 2px solid #F59E0B; border-radius: 6px; padding: 5px; }
flowbox.chip-flow > flowboxchild { padding: 0px; margin: 0px; }
"""


def highlight_pango_escaped(text: str, query: str, dark_mode: bool = True) -> str:
    """Escape `text` for Pango markup while highlighting query tokens cleanly."""
    tokens = sorted({t for t in query.strip().split() if len(t) >= 2}, key=len, reverse=True)
    if not tokens or not text:
        return GLib.markup_escape_text(text)
    pattern = re.compile("(" + "|".join(re.escape(t) for t in tokens) + ")", flags=re.IGNORECASE)
    bg = "#451A03" if dark_mode else "#FEF08A"
    fg = "#FDE68A" if dark_mode else "#713F12"
    parts: list[str] = []
    last = 0
    for m in pattern.finditer(text):
        if m.start() > last:
            parts.append(GLib.markup_escape_text(text[last : m.start()]))
        matched = GLib.markup_escape_text(m.group(0))
        parts.append(f"<span background='{bg}' foreground='{fg}' weight='bold'>{matched}</span>")
        last = m.end()
    if last < len(text):
        parts.append(GLib.markup_escape_text(text[last:]))
    return "".join(parts)


def fmt_delta(seconds: float) -> str:
    """Signed `±M:SS` (− = ahead of plan, + = behind)."""
    s = int(round(abs(seconds)))
    sign = "−" if seconds < -0.5 else ("+" if seconds > 0.5 else "±")
    return f"{sign}{s // 60}:{s % 60:02d}"


def _pdeathsig_preexec() -> None:
    """Child-side: ask the kernel to SIGTERM `mpv`/`ffplay` if HyprBeamer dies (PR_SET_PDEATHSIG = 1)."""
    try:
        import ctypes

        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, int(signal.SIGTERM))
    except Exception:
        pass


def _set_text(lbl: Gtk.Label, text: str) -> None:
    if lbl.get_text() != text:
        lbl.set_text(text)


def _set_markup(lbl: Gtk.Label, markup: str) -> None:
    if getattr(lbl, "_hb_markup", None) != markup:
        lbl._hb_markup = markup  # type: ignore[attr-defined]
        lbl.set_markup(markup)


class ChapterScrubber(Gtk.DrawingArea):
    """Chapter-banded slide scrubber: 75 % of the width for the formal talk, 25 % for the appendix."""

    FORMAL_WEIGHT = 0.75

    # (label, short label, predicate(sn, page, formal_count), rgb). First match wins per page.
    BAND_SPECS: list[tuple[str, str, Any, tuple[float, float, float]]] = [
        (
            "Open",
            "Op",
            lambda sn, pg, f: pg <= f and not sn.is_appendix and "Opening" in sn.part,
            (0.28, 0.42, 0.62),
        ),
        (
            "I · GPUsim",
            "I",
            lambda sn, pg, f: pg <= f and not sn.is_appendix
            and ("GPUsim" in sn.part or re.search(r"\bPart I\b(?!I)", sn.part) is not None),
            (0.05, 0.54, 0.45),
        ),
        (
            "II · Tab-RD",
            "II",
            lambda sn, pg, f: pg <= f and not sn.is_appendix
            and ("Tab-RD" in sn.part or re.search(r"\bPart II\b(?!I)", sn.part) is not None),
            (0.16, 0.46, 0.76),
        ),
        (
            "III · VitaBeta",
            "III",
            lambda sn, pg, f: pg <= f and not sn.is_appendix
            and ("VitaBeta" in sn.part or re.search(r"\bPart III\b", sn.part) is not None),
            (0.48, 0.34, 0.78),
        ),
        (
            "Synth",
            "Syn",
            lambda sn, pg, f: pg <= f and not sn.is_appendix
            and ("Synthesis" in sn.part or "Closing" in sn.part),
            (0.24, 0.56, 0.62),
        ),
        (
            "Appendix",
            "App",
            lambda sn, pg, f: pg > f or sn.is_appendix or "Appendix" in sn.part,
            (0.85, 0.37, 0.05),
        ),
    ]
    SHORT_LABELS = {label: short for label, short, _p, _c in BAND_SPECS}

    @classmethod
    def derive_bands(
        cls, deck: DeckTranscript
    ) -> list[tuple[str, int, int, tuple[float, float, float]]]:
        """Chapter bands from the deck's part tags (`Part I · GPUsim`, `Part II · Tab-RD`, ...)."""
        f = max(1, min(deck.formal_count, deck.total_pages))
        pages_by_band: dict[str, list[int]] = {spec[0]: [] for spec in cls.BAND_SPECS}
        for pg in range(1, deck.total_pages + 1):
            sn = deck.slides.get(pg)
            if sn is None:
                continue
            for label, _short, pred, _col in cls.BAND_SPECS:
                try:
                    hit = bool(pred(sn, pg, f))
                except Exception:
                    hit = False
                if hit:
                    pages_by_band[label].append(pg)
                    break
        derived: list[tuple[str, int, int, tuple[float, float, float]]] = []
        for label, _short, _pred, col in cls.BAND_SPECS:
            pgs = pages_by_band[label]
            if pgs:
                derived.append((label, min(pgs), max(pgs), col))
        if len(derived) < 2:
            derived = [("Talk", 1, f, (0.05, 0.54, 0.45))]
            if deck.total_pages > f:
                derived.append(("Appendix", f + 1, deck.total_pages, (0.85, 0.37, 0.05)))
        return derived

    def __init__(self, deck: DeckTranscript, on_scrub: Any) -> None:
        super().__init__()
        self.deck = deck
        self.bands = self.derive_bands(deck)
        self.on_scrub = on_scrub
        self.current_page: int = 1
        self.dark_mode: bool = True
        self.set_content_height(16)
        self.set_hexpand(True)
        self.set_has_tooltip(True)
        self.set_draw_func(self._on_draw)

        motion = Gtk.EventControllerMotion.new()
        motion.connect("motion", self._on_motion)
        self.add_controller(motion)

        click = Gtk.GestureClick.new()
        click.set_button(1)
        click.connect("released", self._on_click)
        self.add_controller(click)
        self._cursor_set = False

    # Weighted page <-> x mapping (k = page boundary index 0..T)
    def _formal(self) -> int:
        return max(1, min(self.deck.formal_count, self.deck.total_pages))

    def frac_at(self, k: float) -> float:
        f = self._formal()
        t = max(1, self.deck.total_pages)
        a = t - f
        if a <= 0:
            return max(0.0, min(1.0, k / t))
        if k <= f:
            return self.FORMAL_WEIGHT * k / f
        return self.FORMAL_WEIGHT + (1.0 - self.FORMAL_WEIGHT) * (k - f) / a

    def _x_to_page(self, x: float, width: float) -> int:
        if width <= 4.0:
            return 1
        f = self._formal()
        t = max(1, self.deck.total_pages)
        a = t - f
        frac = max(0.0, min(0.99999, x / width))
        if a <= 0:
            k = frac * t
        elif frac <= self.FORMAL_WEIGHT:
            k = frac / self.FORMAL_WEIGHT * f
        else:
            k = f + (frac - self.FORMAL_WEIGHT) / (1.0 - self.FORMAL_WEIGHT) * a
        return max(1, min(t, int(k) + 1))

    def _on_motion(self, _c: Gtk.EventControllerMotion, x: float, _y: float) -> None:
        pg = self._x_to_page(x, float(self.get_width()))
        sn = self.deck.slides.get(pg)
        if sn:
            self.set_tooltip_text(f"{self.deck.format_page_badge(pg)} · {sn.part} — {sn.title}")
        if not self._cursor_set:
            self.set_cursor_from_name("pointer")
            self._cursor_set = True

    def _on_click(self, _g: Gtk.GestureClick, _n: int, x: float, _y: float) -> None:
        self.on_scrub(self._x_to_page(x, float(self.get_width())))

    def _on_draw(self, _a: Gtk.DrawingArea, ctx: cairo.Context, width: int, height: int) -> None:
        w = float(max(1, width))
        h = float(max(1, height))
        bg = (0.07, 0.10, 0.16) if self.dark_mode else (0.86, 0.89, 0.93)
        ctx.set_source_rgb(*bg)
        ctx.rectangle(0, 0, w, h)
        ctx.fill()
        tot = max(1, self.deck.total_pages)
        cur = self.current_page

        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(9.5)
        for label, s_pg, e_pg, (r, g, b) in self.bands:
            if s_pg > tot:
                continue
            ee = min(e_pg, tot)
            x0 = self.frac_at(s_pg - 1) * w
            x1 = self.frac_at(ee) * w
            bw = max(1.0, x1 - x0 - 1.5)
            is_cur_band = s_pg <= cur <= ee
            alpha = 0.55 if is_cur_band else 0.30
            ctx.set_source_rgba(r, g, b, alpha)
            ctx.rectangle(x0, 1.0, bw, h - 2.0)
            ctx.fill()
            fill_alpha = 0.0
            if cur >= s_pg:
                fill_end = min(ee, cur)
                fx1 = self.frac_at(fill_end) * w
                fw = max(0.0, min(bw, fx1 - x0))
                if fw > 0.5:
                    fill_alpha = 0.92
                    ctx.set_source_rgba(r, g, b, fill_alpha)
                    ctx.rectangle(x0, 1.0, fw, h - 2.0)
                    ctx.fill()

            # Luminance-aware label on the visible band colour (works on dark and light themes)
            for text in (label, self.SHORT_LABELS.get(label, label[:3])):
                ext = ctx.text_extents(text)
                if ext.x_advance + 8.0 <= bw:
                    a_eff = fill_alpha if fill_alpha > 0 else alpha
                    cr = a_eff * r + (1 - a_eff) * bg[0]
                    cg = a_eff * g + (1 - a_eff) * bg[1]
                    cb = a_eff * b + (1 - a_eff) * bg[2]
                    lum = 0.2126 * cr + 0.7152 * cg + 0.0722 * cb
                    if lum > 0.55:
                        ctx.set_source_rgba(0.06, 0.09, 0.16, 0.95)
                    else:
                        ctx.set_source_rgba(0.97, 0.98, 1.0, 0.96 if is_cur_band else 0.80)
                    ctx.move_to(x0 + 4.0, h * 0.5 + 3.4)
                    ctx.show_text(text)
                    break

        px = (self.frac_at(cur - 1) + self.frac_at(cur)) * 0.5 * w
        ctx.set_source_rgb(0.98, 0.75, 0.14)
        ctx.rectangle(max(0.0, px - 1.5), 0.0, 3.0, h)
        ctx.fill()


class HyprBeamerApp(Gtk.Application):
    def __init__(
        self,
        pdf_path: Path,
        start_page: int = 1,
        page_explicit: bool = False,
        quota_mode: str = DEFAULT_QUOTA,
        rehearsal_windowed: bool = False,
        font_size_pt: int = 20,
        dark_mode: bool = True,
        resume_session: bool = False,
        fresh_session: bool = False,
        self_test_dir: Path | None = None,
        layout_mode: str = "xl",
        audience_monitor: str | None = None,
        speaker_monitor: str | None = None,
    ) -> None:
        super().__init__(application_id="edu.hkust.HyprBeamerPresenter")
        self.pdf_path = Path(os.path.abspath(os.path.expanduser(str(pdf_path))))
        self.pdf = PdfEngine(self.pdf_path.resolve())
        self.deck = DeckTranscript(
            self.pdf_path,
            self.pdf.total_pages,
            pdf_page_texts=self.pdf.extract_all_page_texts(),
        )
        self.state = SharedStageState(self.pdf.total_pages)
        self.state.current_page = max(1, min(self.pdf.total_pages, start_page))
        self.state.frozen_page = self.state.current_page

        self.page_explicit = page_explicit
        self.quota_mode = quota_mode if quota_mode in QUOTA_MODES else DEFAULT_QUOTA
        self.rehearsal_windowed = rehearsal_windowed
        self.font_size_pt = max(13, min(40, font_size_pt))
        self.font_offset_pt: int = 0
        self.dark_mode = dark_mode
        self.resume_session = resume_session
        self.fresh_session = fresh_session
        self.self_test_dir = self_test_dir
        self.layout_mode: str = layout_mode if layout_mode in LAYOUT_MODES else "xl"
        self._left_collapsed: bool = False
        self.prefer_audience = audience_monitor
        self.prefer_speaker = speaker_monitor

        self.pen_color_idx: int = 0
        self.digit_jump_buf: str = ""
        self._digit_expire_id: int | None = None

        self.hypr = HyprlandController()
        self.monitors: list[MonitorInfo] = []
        self.speaker_mon: MonitorInfo | None = None
        self.audience_mon: MonitorInfo | None = None
        self.monitors_swapped: bool = False
        self._user_hid_audience: bool = False
        self._single_screen_stage_forced: bool = False
        self._hotplug_timer_ids: list[int] = []
        self._mon_signal_links: list[tuple[Gdk.Monitor, int]] = []
        self._inhibit_cookies: list[int] = []
        self._mirrored_cache: list[str] = []
        self._mirror_timer_id: int | None = None
        self._last_applied_layout: tuple | None = None
        self._rules_status: str = ""

        # Rehearsal audio player (`mpv`/`ffplay`, locked by default on live dual-screen projector!)
        self.audio_slides_dir = self.pdf_path.parent / "audio" / "slides"
        self.audio_unlocked_on_live_stage: bool = False
        self._audio_proc: subprocess.Popen | None = None
        self._audio_start_ts: float = 0.0

        # Right-pane mode: "speech" | "slide_qa" | "bank"
        self.right_mode: str = "speech"
        self.selected_bank_entry: QAEntry | None = self.deck.qa_bank[0] if self.deck.qa_bank else None
        self.bank_domain_filter: str = "All"

        # Navigation history & beat teleprompter state
        self.nav_history: list[int] = []
        self.fwd_history: list[int] = []
        self._adv_since_push: int = 0
        self._detour_active: bool = False
        self.beat_idx: int = 0
        self.auto_beat: bool = False
        self._auto_beat_bias_sec: float = 0.0
        self._auto_held: bool = False
        self._beat_enter_elapsed: float = 0.0
        self._pace_history: deque[tuple[int, float]] = deque(maxlen=5)
        self.editing_notes: bool = False
        self.editing_line: bool = False
        self._editing_line_idx: int = -1
        self._editing_is_qa: bool = False
        self._editing_lines_working: list[str] = []
        self._line_edit_is_new_insert: bool = False
        self._line_edit_textview: Gtk.TextView | None = None
        self._editor_css_provider: Gtk.CssProvider | None = None
        self._q_expanded: bool = False

        # Timers & session checkpointing
        self.timer_running: bool = False
        self.elapsed_sec: float = 0.0
        self.talk_end_sec: float | None = None
        self.answer_start_sec: float = 0.0
        self._undo_elapsed_sec: float | None = None
        self._last_tick_ts: float = time.monotonic()
        self.slide_enter_ts: float = time.monotonic()
        self.slide_elapsed_sec: float = 0.0
        self._last_checkpoint_ts: float = time.monotonic()
        self._ckpt_save_id: int | None = None
        self._pending_restore_data: dict[str, Any] | None = None
        self._drift_dismissed: bool = False
        self._force_closing: bool = False

        # Windows & dialogs
        self.console_win: Gtk.ApplicationWindow | None = None
        self.audience_win: Gtk.Window | None = None
        self.audience_canvas: SlideCanvas | None = None
        self.current_canvas: SlideCanvas | None = None
        self.next_canvas: SlideCanvas | None = None
        self.mirror_canvas: SlideCanvas | None = None
        self.zen_next_canvas: SlideCanvas | None = None
        self._active_search_dlg: Gtk.Window | None = None
        self._active_grid_dlg: Gtk.Window | None = None
        self._active_help_dlg: Gtk.Window | None = None
        self._active_quit_dlg: Gtk.Window | None = None
        self._timer_src_id: int | None = None

        # Teleprompter render caches (never rebuild / reset scroll unless the beat content changes)
        self._beat_row_widgets: list[Gtk.Widget] = []
        self._last_beat_key: tuple | None = None
        self._last_chips_key: tuple | None = None
        self._chip_targets: list[int] = []
        self._scroll_anim_id: int | None = None
        self._scroll_job_id: int | None = None
        self._refresh_idle_id: int | None = None
        self._geom_idle_id: int | None = None
        self._last_geom_w: int = -1
        self._last_fit_pt: int = 0
        self._user_dragged_divider: bool = False
        self._divider_drag_active: bool = False
        self._compact_tier: int = -1
        self._toast_hide_id: int | None = None
        self._bank_defocus_id: int | None = None

    # -------------------------------------------------------------------------
    # Lifecycle, Signals, Idle Inhibition & Hotplug Orchestration
    # -------------------------------------------------------------------------
    def _hypr_on(self) -> bool:
        """Talk to Hyprland only for real Wayland windows (never from a Broadway / headless QA run)."""
        return bool(self.hypr.active) and os.environ.get("GDK_BACKEND", "") != "broadway"

    def do_activate(self) -> None:
        # P0-4: a second `./present_defense.sh` hands us another `activate`; never build a second UI.
        if self.console_win is not None:
            self.console_win.present()
            return

        self._install_css()
        self._install_unix_signals()

        # Check saved session checkpoint
        if not self.fresh_session and self.self_test_dir is None:
            saved = self.deck.load_session_checkpoint(max_age_hours=12.0)
            if saved:
                if self.resume_session:
                    self._apply_session_dict(saved, refresh=False)
                elif not self.page_explicit and (
                    int(saved.get("current_page", 1)) > 1
                    or float(saved.get("elapsed_sec", 0.0)) >= 15.0
                    or bool(saved.get("strokes"))
                ):
                    self._pending_restore_data = saved

        self.monitors = list_gdk_monitors()
        self.speaker_mon, self.audience_mon = choose_monitor_pair(
            self.monitors, self.prefer_audience, self.prefer_speaker
        )
        self._bind_monitor_signals()

        if self._hypr_on():
            aud_conn = (
                self.audience_mon.connector
                if (self.audience_mon and len(self.monitors) >= 2 and not self.rehearsal_windowed)
                else None
            )
            spk_conn = self.speaker_mon.connector if self.speaker_mon else None
            self.hypr.apply_presentation_rules_async(aud_conn, spk_conn, on_done=self._on_rules_applied)
            self.hypr.start_event_listener(self._on_hypr_event)
            self._refresh_mirror_cache_async()
            self._mirror_timer_id = GLib.timeout_add_seconds(5, self._on_mirror_timer)

        self._build_console_window()
        self._build_audience_window()
        self._last_applied_layout = self._layout_key()
        self._refresh_inhibit_locks()
        self._refresh_all_ui()

        self._timer_src_id = GLib.timeout_add(250, self._on_timer_tick)
        if self.self_test_dir is None:
            self.pdf.start_background_thumbnail_warmup()
        else:
            GLib.timeout_add(300, self._run_self_test_sequence)

    def _install_unix_signals(self) -> None:
        try:
            gi.require_version("GLibUnix", "2.0")
            from gi.repository import GLibUnix

            for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                GLibUnix.signal_add(GLib.PRIORITY_DEFAULT, sig, self._on_unix_signal)
        except Exception:
            pass

    def _on_unix_signal(self) -> bool:
        self._save_checkpoint_now()
        self._force_closing = True
        self.quit()
        return GLib.SOURCE_REMOVE

    def do_shutdown(self) -> None:
        if self._ckpt_save_id is not None:
            self._save_checkpoint_now()
        self._stop_rehearsal_audio()
        for attr in ("_timer_src_id", "_mirror_timer_id", "_refresh_idle_id", "_geom_idle_id"):
            sid = getattr(self, attr, None)
            if sid is not None:
                try:
                    GLib.source_remove(sid)
                except Exception:
                    pass
                setattr(self, attr, None)
        for tid in self._hotplug_timer_ids:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
        self._hotplug_timer_ids.clear()
        for cookie in self._inhibit_cookies:
            try:
                self.uninhibit(cookie)
            except Exception:
                pass
        self._inhibit_cookies.clear()
        try:
            self.hypr.stop_event_listener()
            if self._hypr_on():
                self.hypr.remove_presentation_rules()
        except Exception:
            pass
        self.pdf.shutdown()
        Gtk.Application.do_shutdown(self)

    def _refresh_inhibit_locks(self) -> None:
        for cookie in self._inhibit_cookies:
            try:
                self.uninhibit(cookie)
            except Exception:
                pass
        self._inhibit_cookies.clear()
        # Use IDLE flag only on GTK4 Wayland (`zwp_idle_inhibit_manager_v1`) so DBus never triggers Polkit!
        if self.console_win is not None:
            c1 = self.inhibit(self.console_win, Gtk.ApplicationInhibitFlags.IDLE, "HyprBeamer Defense Console")
            if c1:
                self._inhibit_cookies.append(c1)
        if self.audience_win is not None and self.audience_win.get_visible():
            c2 = self.inhibit(self.audience_win, Gtk.ApplicationInhibitFlags.IDLE, "HyprBeamer Projector Stage")
            if c2:
                self._inhibit_cookies.append(c2)

    def _bind_monitor_signals(self) -> None:
        disp = Gdk.Display.get_default()
        if disp is None:
            return
        model = disp.get_monitors()
        if not getattr(self, "_monitors_model_bound", False):
            model.connect("items-changed", self._on_monitors_changed)
            self._monitors_model_bound = True
        self._rebind_per_monitor_notifies()

    def _rebind_per_monitor_notifies(self) -> None:
        for mon, hid in self._mon_signal_links:
            try:
                mon.disconnect(hid)
            except Exception:
                pass
        self._mon_signal_links.clear()
        disp = Gdk.Display.get_default()
        if disp is None:
            return
        model = disp.get_monitors()
        for i in range(model.get_n_items()):
            mon = model.get_item(i)
            if isinstance(mon, Gdk.Monitor):
                for prop in ("notify::connector", "notify::geometry", "notify::scale"):
                    try:
                        hid = mon.connect(prop, lambda *_: self._schedule_monitor_reconcile())
                        self._mon_signal_links.append((mon, hid))
                    except Exception:
                        pass

    def _on_monitors_changed(self, *_args: Any) -> None:
        self._rebind_per_monitor_notifies()
        self._schedule_monitor_reconcile()

    def _schedule_monitor_reconcile(self) -> None:
        """Debounced: one reconcile 400 ms after the last monitor event (idempotent, see below)."""
        for tid in self._hotplug_timer_ids:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
        self._hotplug_timer_ids.clear()

        def _fire() -> bool:
            self._hotplug_timer_ids.clear()
            self._reconcile_monitors()
            return False

        self._hotplug_timer_ids = [GLib.timeout_add(400, _fire)]

    def _pick_monitors(self) -> None:
        self.monitors = list_gdk_monitors()
        s_mon, a_mon = choose_monitor_pair(self.monitors, self.prefer_audience, self.prefer_speaker)
        if self.monitors_swapped and len(self.monitors) >= 2:
            self.speaker_mon, self.audience_mon = a_mon, s_mon
        else:
            self.speaker_mon, self.audience_mon = s_mon, a_mon

    def _want_audience_fullscreen(self) -> bool:
        return (
            len(self.monitors) >= 2
            and self.audience_mon is not None
            and not self.rehearsal_windowed
            and not self._user_hid_audience
        )

    def _layout_key(self) -> tuple:
        return (
            self.audience_mon.connector if self.audience_mon else None,
            self.speaker_mon.connector if self.speaker_mon else None,
            self.monitors_swapped,
            self._want_audience_fullscreen(),
            len(self.monitors),
        )

    def _reconcile_monitors(self, force: bool = False) -> None:
        """Auto-route Audience Stage on hotplug and protect the Console on disconnect (idempotent)."""
        self._pick_monitors()
        key = self._layout_key()
        want_fs = self._want_audience_fullscreen()
        aud_ok = self.audience_win is not None and (
            not want_fs or (self.audience_win.get_visible() and self.audience_win.is_fullscreen())
        )
        if not force and key == self._last_applied_layout and aud_ok:
            self._update_monitor_status()
            return
        self._last_applied_layout = key

        if len(self.monitors) >= 2 and self.audience_mon is not None:
            if self._hypr_on() and not self.rehearsal_windowed:
                self.hypr.apply_presentation_rules_async(
                    self.audience_mon.connector,
                    self.speaker_mon.connector if self.speaker_mon else None,
                    on_done=self._on_rules_applied,
                    force=force,
                )
            if self.audience_win is not None and want_fs:
                # No present(): never steal keyboard focus from the speaker console.
                self.audience_win.set_visible(True)
                self.audience_win.fullscreen_on_monitor(self.audience_mon.gdk_monitor)
                if self._hypr_on():
                    conn = self.audience_mon.connector
                    GLib.timeout_add(150, lambda: (self.hypr.move_audience_to_monitor(conn, fullscreen=True), False)[1])
        elif len(self.monitors) == 1:
            # Cable disconnected or single-laptop mode: NEVER let fullscreen Audience cover Console!
            if self.audience_win is not None and self.self_test_dir is None:
                if self.audience_win.is_fullscreen():
                    self.audience_win.unfullscreen()
                if not self.rehearsal_windowed and not self._single_screen_stage_forced:
                    self.audience_win.set_visible(False)

        self._refresh_mirror_cache_async()
        self._refresh_inhibit_locks()
        self._refresh_all_ui()

    def _on_rules_applied(self, ok: bool) -> None:
        self._rules_status = f"Hypr rules {'✓' if ok else '✗'} ({self.hypr.mode_name})"
        if hasattr(self, "lbl_rules_status"):
            self.lbl_rules_status.set_text(self._rules_status)

    def _on_hypr_event(self, event: str, _data: str) -> None:
        if event.startswith("configreloaded"):
            # `hyprctl reload` wipes runtime rules: re-apply them (forced) and re-check mirroring.
            if self.audience_mon is not None and not self.rehearsal_windowed and len(self.monitors) >= 2:
                self.hypr.apply_presentation_rules_async(
                    self.audience_mon.connector,
                    self.speaker_mon.connector if self.speaker_mon else None,
                    on_done=self._on_rules_applied,
                    force=True,
                )
            self._refresh_mirror_cache_async()
        elif event.startswith("monitoradded") or event.startswith("monitorremoved"):
            self._schedule_monitor_reconcile()

    def _refresh_mirror_cache_async(self) -> None:
        if not self._hypr_on():
            return

        def _done(names: list[str]) -> None:
            names = list(names or [])
            if names != self._mirrored_cache:
                self._mirrored_cache = names
                if self.console_win is not None:
                    self._update_alert_banner()

        self.hypr.detect_mirrored_monitors_async(_done)

    def _on_mirror_timer(self) -> bool:
        self._refresh_mirror_cache_async()
        return True

    def _install_css(self) -> None:
        provider = Gtk.CssProvider()
        provider.load_from_data(STAGE_CSS.encode("utf-8"))
        self._editor_css_provider = Gtk.CssProvider()
        disp = Gdk.Display.get_default()
        if disp is not None:
            Gtk.StyleContext.add_provider_for_display(disp, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            Gtk.StyleContext.add_provider_for_display(
                disp, self._editor_css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1
            )
        self._sync_editor_font_css()

    def _sync_editor_font_css(self) -> None:
        if self._editor_css_provider is None:
            return
        prompter_pt = self._prompter_pt() if hasattr(self, "h_paned") else self.font_size_pt
        line_pt = max(15, int(round(prompter_pt * 0.90)))
        full_pt = max(15, int(round(max(self.font_size_pt, prompter_pt) * 0.72)))
        dyn_css = (
            f"textview.inline-line-editor {{ font-size: {line_pt}pt; line-height: 1.32; }}\n"
            f"textview.rehearsal-editor {{ font-size: {full_pt}pt; line-height: 1.38; }}\n"
        )
        self._editor_css_provider.load_from_data(dyn_css.encode("utf-8"))

    # -------------------------------------------------------------------------
    # Window Construction
    # -------------------------------------------------------------------------
    def _build_audience_window(self) -> None:
        win = Gtk.Window(application=self, title=AUDIENCE_WIN_TITLE)
        win.add_css_class("audience-stage")
        win.set_default_size(1280, 720)
        win.set_decorated(self.rehearsal_windowed and self.self_test_dir is None)

        canvas = SlideCanvas(
            self.pdf,
            self.state,
            role="audience",
            on_navigate=self.jump_to_page,
            on_advance=self.advance_slide,
        )
        win.set_child(canvas)

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.connect("key-pressed", self._on_global_key_pressed)
        win.add_controller(key_ctrl)
        win.connect("close-request", self._on_audience_close_request)

        self.audience_win = win
        self.audience_canvas = canvas

        if len(self.monitors) >= 2 and not self.rehearsal_windowed and self.audience_mon is not None:
            win.present()
            win.fullscreen_on_monitor(self.audience_mon.gdk_monitor)
            if self._hypr_on():
                GLib.timeout_add(
                    150,
                    lambda: (
                        self.hypr.move_audience_to_monitor(self.audience_mon.connector, True)
                        if self.audience_mon
                        else None,
                        False,
                    )[1],
                )
            if self.console_win is not None:
                GLib.timeout_add(200, lambda: (self.console_win and self.console_win.present(), False)[1])
        elif self.self_test_dir is not None or self.rehearsal_windowed:
            win.present()
        else:
            # Single-screen live mode without projector yet: keep hidden until projector hotplugs or F5 pressed!
            win.set_visible(False)

    def _on_audience_close_request(self, win: Gtk.Window) -> bool:
        self._user_hid_audience = True
        win.set_visible(False)
        self._refresh_inhibit_locks()
        self._refresh_all_ui()
        return True

    def _build_console_window(self) -> None:
        win = Gtk.ApplicationWindow(application=self, title=CONSOLE_WIN_TITLE)
        win.set_default_size(1500, 920)
        win.add_css_class("console-dark" if self.dark_mode else "console-light")
        self.console_win = win

        win.set_titlebar(self._build_studio_bar())

        overlay = Gtk.Overlay()
        win.set_child(overlay)
        root_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        overlay.set_child(root_box)
        self.root_box = root_box

        self.lbl_toast = Gtk.Label(label="")
        self.lbl_toast.add_css_class("toast")
        self.lbl_toast.set_halign(Gtk.Align.CENTER)
        self.lbl_toast.set_valign(Gtk.Align.END)
        self.lbl_toast.set_margin_bottom(28)
        self.lbl_toast.set_wrap(True)
        self.lbl_toast.set_max_width_chars(70)
        self.lbl_toast.set_can_target(False)
        self.lbl_toast.set_visible(False)
        overlay.add_overlay(self.lbl_toast)
        overlay.set_measure_overlay(self.lbl_toast, False)

        # High-contrast Stage Alert / Session Restore Banner (three re-bindable action buttons)
        self.banner_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.banner_box.set_visible(False)
        self.lbl_banner = Gtk.Label(label="")
        self.lbl_banner.set_xalign(0.0)
        self.lbl_banner.set_hexpand(True)
        self.lbl_banner.set_ellipsize(Pango.EllipsizeMode.END)
        self.banner_box.append(self.lbl_banner)
        self.btn_banner_act1 = self._make_dyn_btn()
        self.btn_banner_act2 = self._make_dyn_btn()
        self.btn_banner_act3 = self._make_dyn_btn()
        for b in (self.btn_banner_act1, self.btn_banner_act2, self.btn_banner_act3):
            self.banner_box.append(b)
        root_box.append(self.banner_box)

        # Detour strip: Return / Q&A Home / Index whenever off the linear talk
        self.detour_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.detour_box.add_css_class("detour-strip")
        self.detour_box.set_visible(False)
        self.btn_detour_return = self._make_label_btn("⤺ Return", "Return to the slide before this detour (Backspace)", self.pop_history)
        self.btn_detour_return.set_hexpand(True)
        self.btn_detour_return.set_halign(Gtk.Align.START)
        self.btn_detour_home = self._make_label_btn("⌂ Q&A Home [End]", "Jump to the Thank-You / Q&A home slide (End)", self.jump_qa_home)
        self.btn_detour_index = self._make_label_btn("≣ Index [I]", "Appendix Index (press I again to cycle 1/5 → 5/5)", self.cycle_index)
        self.detour_box.append(self.btn_detour_return)
        self.detour_box.append(self.btn_detour_home)
        self.detour_box.append(self.btn_detour_index)
        root_box.append(self.detour_box)

        # Inline edit banner (clicker keys are paused while editing!)
        self.edit_banner = Gtk.Label(label="✎ EDITING — Clicker paused (Ctrl+S save · Esc cancel)")
        self.edit_banner.add_css_class("edit-banner")
        self.edit_banner.set_xalign(0.0)
        self.edit_banner.set_ellipsize(Pango.EllipsizeMode.END)
        self.edit_banner.set_visible(False)
        root_box.append(self.edit_banner)

        # Main split: Left PiP column | Right teleprompter
        self.h_paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        self.h_paned.set_wide_handle(False)
        self.h_paned.set_resize_start_child(False)
        self.h_paned.set_resize_end_child(True)
        self.h_paned.set_shrink_start_child(True)
        # shrink_end=True avoids a GtkPaned height-for-width measure bug (min-1 warnings); the prompter
        # minimum width is enforced by `_sync_geometry` instead (never clipped, see PROMPTER_MIN_W).
        self.h_paned.set_shrink_end_child(True)
        self.h_paned.set_position(420)
        self.h_paned.set_hexpand(True)
        self.h_paned.set_vexpand(True)
        root_box.append(self.h_paned)

        self.h_paned.set_start_child(self._build_pip_column())
        self.h_paned.set_end_child(self._build_prompter_overlay())

        self.h_paned.connect("notify::max-position", lambda *_: self._schedule_geometry_sync())
        self.h_paned.connect("notify::position", self._on_paned_position_notify)
        div_drag = Gtk.GestureDrag.new()
        div_drag.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        div_drag.connect("drag-begin", self._on_divider_drag_begin)
        div_drag.connect("drag-end", self._on_divider_drag_end)
        div_drag.connect("cancel", lambda *_: GLib.timeout_add(400, self._clear_divider_drag))
        self.h_paned.add_controller(div_drag)
        self._apply_layout_visibility()

        key_ctrl = Gtk.EventControllerKey.new()
        key_ctrl.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        key_ctrl.connect("key-pressed", self._on_global_key_pressed)
        win.add_controller(key_ctrl)

        win.connect("close-request", self._on_console_close)
        win.connect("notify::fullscreened", lambda *_: self.win_controls.set_visible(not win.is_fullscreen()))
        self._apply_notes_theme_classes()
        win.present()

    def _on_divider_drag_begin(self, _g: Gtk.GestureDrag, x: float, _y: float) -> None:
        if not self._pip_shown():
            return
        pos = float(self.h_paned.get_position())
        self._divider_drag_active = abs(x - pos) <= 10.0

    def _on_divider_drag_end(self, _g: Gtk.GestureDrag, ox: float, _oy: float) -> None:
        if self._divider_drag_active and abs(ox) >= 2.0:
            self._user_dragged_divider = True
        self._divider_drag_active = False
        self._schedule_geometry_sync()

    def _clear_divider_drag(self) -> bool:
        # The paned's own handle gesture claims the sequence (ours is cancelled); position notifies
        # during the press already marked the drag, so just release the latch.
        self._divider_drag_active = False
        self._schedule_geometry_sync()
        return False

    def _on_paned_position_notify(self, *_a: Any) -> None:
        if self._divider_drag_active:
            self._user_dragged_divider = True
        self._schedule_geometry_sync()

    def _on_console_close(self, _win: Gtk.Window) -> bool:
        self._save_checkpoint_now()
        if (
            not self._force_closing
            and self.self_test_dir is None
            and (self.timer_running or self.elapsed_sec >= 30.0)
        ):
            self._open_quit_confirm_dialog()
            return True
        self._stop_rehearsal_audio()
        if self.audience_win is not None:
            self.audience_win.destroy()
            self.audience_win = None
        self.quit()
        return False

    def _open_quit_confirm_dialog(self) -> None:
        if self._active_quit_dlg is not None:
            self._active_quit_dlg.present()
            return
        dlg = Gtk.Window(
            title="Active Defense in Progress — Confirm Exit",
            transient_for=self.console_win,
            modal=True,
        )
        self._active_quit_dlg = dlg
        dlg.connect("close-request", lambda *_: (setattr(self, "_active_quit_dlg", None), False)[1])
        dlg.set_default_size(500, 180)
        dlg.add_css_class("console-dark")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_margin_start(18)
        box.set_margin_end(18)
        box.set_margin_top(16)
        box.set_margin_bottom(16)
        lbl = Gtk.Label(
            label=(
                f"Defense timer is at {fmt_mmss(self.elapsed_sec)} on "
                f"{self.deck.format_page_badge(self.state.current_page)}.\n"
                "Your slide, timer and ink annotations have been checkpointed.\n"
                "Enter / Esc = stay. To exit, click Save & Exit or press Ctrl+Q again."
            )
        )
        lbl.set_wrap(True)
        lbl.set_xalign(0.0)
        box.append(lbl)

        def _do_exit() -> None:
            self._force_closing = True
            dlg.close()
            if self.console_win:
                self.console_win.close()

        btns = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        btns.append(self._make_btn("Stay in Defense (Enter / Esc)", "Cancel exit", dlg.close, "stage-btn-active"))
        btns.append(self._make_btn("Save & Exit (Ctrl+Q)", "Save session checkpoint and close", _do_exit, "stage-btn-danger"))
        box.append(btns)
        dlg.set_child(box)

        kc = Gtk.EventControllerKey.new()
        kc.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def _on_k(_c: Any, kv: int, _cd: int, st: Any) -> bool:
            if kv in (Gdk.KEY_Escape, Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_space):
                dlg.close()
                return True
            if (st & Gdk.ModifierType.CONTROL_MASK) and kv in (Gdk.KEY_q, Gdk.KEY_Q):
                _do_exit()
                return True
            if kv in CLICKER_KEYS:
                dlg.close()
                return self._on_global_key_pressed(None, kv, _cd, st)
            return True

        kc.connect("key-pressed", _on_k)
        dlg.add_controller(kc)
        dlg.present()

    def _make_btn(self, label: str, tooltip: str, cb: Any, css_cls: str = "stage-btn") -> Gtk.Button:
        b = Gtk.Button(label=label)
        if tooltip:
            b.set_tooltip_text(tooltip)
        b.set_can_focus(False)
        b.add_css_class(css_cls)
        b.connect("clicked", lambda *_: cb())
        return b

    def _make_label_btn(self, label: str, tooltip: str, cb: Any, css_cls: str = "stage-btn") -> Gtk.Button:
        """Button whose label ellipsizes (never inflates the console minimum width)."""
        b = Gtk.Button()
        lbl = Gtk.Label(label=label)
        lbl.set_ellipsize(Pango.EllipsizeMode.END)
        lbl.set_xalign(0.0)
        b.set_child(lbl)
        b._lbl = lbl  # type: ignore[attr-defined]
        if tooltip:
            b.set_tooltip_text(tooltip)
        b.set_can_focus(False)
        b.add_css_class(css_cls)
        b.connect("clicked", lambda *_: cb())
        return b

    def _make_dyn_btn(self) -> Gtk.Button:
        b = Gtk.Button(label="")
        b.set_can_focus(False)
        b.add_css_class("stage-btn")
        b.set_visible(False)
        b._dyn_cb = lambda: None  # type: ignore[attr-defined]
        b.connect("clicked", lambda btn: getattr(btn, "_dyn_cb", lambda: None)())
        return b

    # ----------------------------- Studio bar --------------------------------
    def _build_studio_bar(self) -> Gtk.Widget:
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        bar.add_css_class("studio-bar")
        self.studio_bar = bar

        # Left (always visible): slide pill + clicker-equivalent navigation
        self.lbl_slide_pill = Gtk.Label(label="")
        self.lbl_slide_pill.add_css_class("pill-counter")
        self.lbl_slide_pill.set_valign(Gtk.Align.CENTER)
        bar.append(self.lbl_slide_pill)
        for b in (
            self._make_btn("◀", "Previous Slide (Left / PageUp)", lambda: self.advance_slide(-1)),
            self._make_btn("▶", "Next Slide (Right / Space / PageDown)", lambda: self.advance_slide(1)),
        ):
            b.set_valign(Gtk.Align.CENTER)
            bar.append(b)
        self.btn_back = self._make_btn("↩", "Return to previous jump position (Backspace / Alt+Left)", self.pop_history)
        self.btn_back.set_valign(Gtk.Align.CENTER)
        bar.append(self.btn_back)

        # Middle (compressible): mode segment, search/grid, clock & pace
        mid = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        mid.set_valign(Gtk.Align.CENTER)
        seg = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        seg.add_css_class("seg-group")
        self.btn_mode_speech = self._make_btn("🎤 Speech", "Formal talk transcript / appendix speech", lambda: self.set_right_mode("speech"))
        self.btn_mode_qa = self._make_btn("💬 Q&A", "Prepared examiner question & answer for THIS slide (Q)", lambda: self.set_right_mode("slide_qa"))
        self.btn_mode_bank = self._make_btn(
            f"📚 {len(self.deck.qa_bank)}",
            f"Speaker-only Q&A Bank: all {len(self.deck.qa_bank)} entries (Ctrl+K; projector unchanged)",
            lambda: self.set_right_mode("bank"),
        )
        for b in (self.btn_mode_speech, self.btn_mode_qa, self.btn_mode_bank):
            seg.append(b)
        self.mode_seg = seg
        mid.append(seg)
        self.btn_bar_edit_line = self._make_btn(
            "✎ Line (E)",
            "Edit the active rehearsal line right in place (E or double-click any line)",
            lambda: self.start_line_edit(self.beat_idx),
        )
        self.btn_bar_edit_all = self._make_btn(
            "📝 Edit All (Ctrl+E)",
            "Open the full-slide multi-line transcript editor (Ctrl+E; one line = one ↓ step)",
            self.toggle_edit_note,
        )
        mid.append(self.btn_bar_edit_line)
        mid.append(self.btn_bar_edit_all)
        self.btn_search = self._make_btn("🔍", "Unified search: slides (37 = footer slide 37), codes (a14), Q&As (/ or Ctrl+P)", self.open_search_dialog)
        self.btn_grid = self._make_btn("▦", "Speaker-only slide grid (G; Shift+Enter = private preview)", self.open_grid_dialog)
        mid.append(self.btn_search)
        mid.append(self.btn_grid)
        sp = Gtk.Box()
        sp.set_hexpand(True)
        mid.append(sp)

        clock_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        clock_box.add_css_class("clock-box")
        clock_box.set_valign(Gtk.Align.CENTER)
        self.lbl_wall_clock = Gtk.Label(label="--:--")
        self.lbl_wall_clock.add_css_class("wall-clock")
        self.sep_wall = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        self.lbl_elapsed = Gtk.Label(label="00:00")
        self.lbl_elapsed.add_css_class("timer-digits")
        self.sep_slide = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        self.lbl_slide_timer = Gtk.Label(label="00:00")
        self.lbl_slide_timer.add_css_class("slide-timer-lbl")
        for w in (self.lbl_wall_clock, self.sep_wall, self.lbl_elapsed, self.sep_slide, self.lbl_slide_timer):
            clock_box.append(w)
        mid.append(clock_box)

        self.btn_timer = self._make_btn("▶ Start", "Start / pause the defense timer (T)", self.toggle_timer)
        self.btn_quota = self._make_btn(
            self.deck.quota_display_label(self.quota_mode),
            "Cycle pace plan: 40m Target (default) → 45m Limit → Verbatim → 30m Fast",
            self.cycle_quota_mode,
        )
        self.lbl_pace_badge = Gtk.Label(label="Ready")
        self.lbl_pace_badge.add_css_class("pace-good")
        self.lbl_pace_badge.set_tooltip_text("Δ = elapsed − planned time at this point of this slide (− ahead, + behind)")
        mid.append(self.btn_timer)
        mid.append(self.btn_quota)
        mid.append(self.lbl_pace_badge)

        mid_scroll = Gtk.ScrolledWindow()
        mid_scroll.set_policy(Gtk.PolicyType.EXTERNAL, Gtk.PolicyType.NEVER)
        mid_scroll.set_propagate_natural_width(True)
        mid_scroll.set_propagate_natural_height(True)
        mid_scroll.set_hexpand(True)
        mid_scroll.set_child(mid)
        bar.append(mid_scroll)

        # Right (always visible): projector safety + menus + window controls
        self.btn_black = self._make_btn("⬛", "Blackout projector (B or .)", self.toggle_blackout)
        self.btn_freeze = self._make_btn("❄", "Freeze projector (F) · Shift+F pushes your current slide while frozen", self.toggle_freeze)
        self.tools_menu_btn = Gtk.MenuButton(label="✏ Tools")
        self.tools_menu_btn.set_can_focus(False)
        self.tools_menu_btn.add_css_class("stage-btn")
        self.tools_menu_btn.set_tooltip_text("Laser, spotlight, pen, highlighter, arrow, zoom, ink, edit, font & layout")
        self.tools_menu_btn.set_popover(self._build_tools_popover())
        self.stage_menu_btn = Gtk.MenuButton(label="⚙")
        self.stage_menu_btn.set_can_focus(False)
        self.stage_menu_btn.add_css_class("stage-btn")
        self.stage_menu_btn.set_tooltip_text("Projector routing, timer adjust, auto-pace, rehearsal audio & theme")
        self.stage_menu_btn.set_popover(self._build_stage_popover())
        self.btn_help = self._make_btn("?", "Keyboard & clicker shortcuts (F1 / ?)", self.open_help_dialog)
        for w in (self.btn_black, self.btn_freeze, self.tools_menu_btn, self.stage_menu_btn, self.btn_help):
            w.set_valign(Gtk.Align.CENTER)
            bar.append(w)
        self.win_controls = Gtk.WindowControls(side=Gtk.PackType.END)
        self.win_controls.set_valign(Gtk.Align.CENTER)
        bar.append(self.win_controls)

        handle = Gtk.WindowHandle()
        handle.add_css_class("studio-handle")
        handle.set_child(bar)
        return handle

    def _apply_compact_tier(self, width: int) -> None:
        """Progressively compact the studio bar until its natural width fits (no clipped controls)."""
        if width < 200:
            return
        zen = self.layout_mode == "zen"
        start = 2 if zen else 0
        tier = start
        for tier in range(start, 5):
            self._set_compact_widgets(tier)
            nat = self.studio_bar.measure(Gtk.Orientation.HORIZONTAL, -1)[1]
            if nat <= width - 2:
                break
        self._compact_tier = tier

    def _set_compact_widgets(self, tier: int) -> None:
        short = tier >= 1
        self.lbl_wall_clock.set_visible(not short)
        self.sep_wall.set_visible(not short)
        self.tools_menu_btn.set_label("✏" if short else "✏ Tools")
        self.btn_mode_speech.set_label("🎤" if short else "🎤 Speech")
        self.btn_mode_qa.set_label("💬" if short else "💬 Q&A")
        self.btn_bar_edit_line.set_label("✎ Line" if short else "✎ Line (E)")
        self.btn_bar_edit_all.set_label("📝 All" if short else "📝 Edit All (Ctrl+E)")
        self.btn_bar_edit_line.set_visible(tier < 2)
        self.btn_bar_edit_all.set_visible(tier < 2)
        if hasattr(self, "btn_hdr_edit_all"):
            self.btn_hdr_edit_all.set_label("📝 Edit All" if tier >= 2 else "📝 Edit All (Ctrl+E)")
        self.btn_search.set_visible(tier < 2)
        self.btn_grid.set_visible(tier < 2)
        self.btn_quota.set_visible(tier < 3)
        self.lbl_slide_timer.set_visible(tier < 3)
        self.sep_slide.set_visible(tier < 3)
        self.mode_seg.set_visible(tier < 4)
        self._compact_short = short
        self._pace_short = tier >= 3
        self._update_clock_and_pace_labels()
        self._update_timer_quota_labels()

    def _update_timer_quota_labels(self) -> None:
        short = getattr(self, "_compact_short", False)
        if short:
            self.btn_timer.set_label("⏸" if self.timer_running else "▶")
            self.btn_quota.set_label(self.quota_mode)
        else:
            self.btn_timer.set_label("⏸ Pause" if self.timer_running else "▶ Start")
            self.btn_quota.set_label(self.deck.quota_display_label(self.quota_mode))

    def _build_tools_popover(self) -> Gtk.Popover:
        pop = Gtk.Popover()
        pop.add_css_class("stage-popover")
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        def caption(txt: str) -> Gtk.Label:
            lbl = Gtk.Label(label=txt)
            lbl.add_css_class("popover-caption")
            lbl.set_xalign(0.0)
            return lbl

        vbox.append(caption("POINTER & INK"))
        r1 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.btn_laser = self._make_btn("🔴 Laser", "Laser pointer (L, or hold Right-Click anytime)", lambda: self.set_tool("laser"))
        self.btn_spot = self._make_btn("🎯 Spot", "Spotlight dimmer (S; drag pins a cutout; scroll = radius)", lambda: self.set_tool("spotlight"))
        self.btn_pen = self._make_btn("✏ Pen", "Pen ink (P) · Shift+Drag = straight line", lambda: self.set_tool("pen"))
        self.btn_hl = self._make_btn("🖍 HL", "Highlighter (H)", lambda: self.set_tool("highlighter"))
        self.btn_pen_color = self._make_btn("🎨", "Cycle pen / highlighter colour", self.cycle_pen_color)
        self.btn_arrow = self._make_btn("➚ Arrow", "Arrowheads on pen strokes (A)", self.toggle_arrow_mode)
        for b in (self.btn_laser, self.btn_spot, self.btn_pen, self.btn_hl, self.btn_pen_color, self.btn_arrow):
            r1.append(b)
        vbox.append(r1)

        r2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.btn_zoom = self._make_btn("🔎 Zoom / Pan", "Zoom at pointer (Z) · Shift+Drag box zoom · Ctrl+Scroll", self.toggle_zoom_tool)
        r2.append(self.btn_zoom)
        r2.append(self._make_btn("1:1", "Reset zoom (Shift+Z / Ctrl+0)", self.reset_zoom))
        r2.append(self._make_btn("⌫ Clear Ink", "Clear ink on this slide (C; Ctrl+Z restores)", self._clear_ink_and_save))
        self.btn_edit_note = self._make_btn("✎ Edit Note", "Edit current speech / Q&A note inline (Ctrl+E)", self.toggle_edit_note)
        r2.append(self.btn_edit_note)
        vbox.append(r2)

        vbox.append(caption("TELEPROMPTER"))
        r3 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        r3.append(self._make_btn("A−", "Smaller teleprompter font ([ or Ctrl+-)", lambda: self.adjust_font(-2)))
        r3.append(self._make_btn("A+", "Larger teleprompter font (] or Ctrl+=)", lambda: self.adjust_font(2)))
        r3.append(self._make_btn("Auto", "Reset font to auto-fit (Ctrl+0 when not zoomed)", self.reset_font_offset))
        self.btn_layout = {}
        for mode in LAYOUT_MODES:
            b = self._make_btn(LAYOUT_LABELS[mode], f"Layout: {LAYOUT_LABELS[mode]} (V cycles)", lambda m=mode: self.set_layout_mode(m))
            self.btn_layout[mode] = b
            r3.append(b)
        self.btn_left_col = self._make_btn("◧", "Collapse / restore left slide column (Ctrl+B)", self.toggle_left_column)
        r3.append(self.btn_left_col)
        vbox.append(r3)

        pop.set_child(vbox)
        return pop

    def _build_stage_popover(self) -> Gtk.Popover:
        pop = Gtk.Popover()
        pop.add_css_class("stage-popover")
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        self.btn_aud = self._make_btn(
            "🖥 Show / Hide Projector Stage (Ctrl+Shift+F5)",
            "Explicitly show or hide Audience Stage window (F5 always ensures LIVE)",
            lambda: (pop.popdown(), self.toggle_audience_window(explicit_toggle=True)),
        )
        self.btn_swap = self._make_btn(
            "⇄ Swap Laptop & Projector Monitors (Shift+S)",
            "Swap Speaker Console and Audience Projector outputs",
            lambda: (pop.popdown(), self.swap_monitors()),
        )
        btn_extend = self._make_btn(
            "🖵 Force Extended 1.0× Projector (Un-Mirror)",
            "Un-mirror external HDMI/USB-C projector via Hyprland IPC",
            lambda: (pop.popdown(), self.hypr.ensure_extended_projector(), self._schedule_monitor_reconcile()),
        )
        btn_rules = self._make_btn(
            "↻ Re-apply Hyprland Window Rules",
            "Force re-apply projector rules (e.g. after `hyprctl reload`)",
            lambda: (pop.popdown(), self._reconcile_monitors(force=True)),
        )
        btn_color = self._make_btn(
            "☀ Reset Night-Light Tint (6500K Identity)",
            "Run `hyprctl hyprsunset identity` so evening gamma/warmth never tints projector slides",
            lambda: (pop.popdown(), self.hypr.reset_color_temperature()),
        )
        self.lbl_rules_status = Gtk.Label(label=self._rules_status or f"Hyprland: {self.hypr.mode_name}")
        self.lbl_rules_status.add_css_class("popover-caption")
        self.lbl_rules_status.set_xalign(0.0)
        for w in (self.btn_aud, self.btn_swap, btn_extend, btn_rules, btn_color, self.lbl_rules_status):
            vbox.append(w)
        vbox.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        t_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        t_row.append(self._make_btn("−1m", "Subtract 60s from elapsed timer", lambda: self.nudge_timer(-60.0)))
        t_row.append(self._make_btn("+1m", "Add 60s to elapsed timer", lambda: self.nudge_timer(60.0)))
        t_row.append(self._make_btn("↺ Reset Timer", "Reset elapsed timer (with undo)", lambda: (pop.popdown(), self.reset_timer())))
        self.btn_undo_timer = self._make_btn("↶ Undo Reset", "Restore previous elapsed timer", self.undo_reset_timer)
        t_row.append(self.btn_undo_timer)
        t_row.append(self._make_btn("⏱ Answer 0", "Restart the Q&A answer timer (R)", self.reset_answer_timer))
        vbox.append(t_row)
        vbox.append(Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL))

        self.btn_autobeat = self._make_btn(
            "Auto-Pace Highlight: OFF (M)",
            "Auto-advance the highlighted sentence at your rolling speaking rate",
            self.toggle_auto_beat,
        )
        self.btn_audio = self._make_btn(
            "🔊 Play Rehearsal Slide Audio (Alt+A)",
            "Play reference TTS audio for current slide or Q&A",
            self.toggle_rehearsal_audio,
        )
        self.btn_unlock_audio = self._make_btn(
            "🔓 Allow Audio on Dual-Screen Stage: OFF",
            "Safety lock preventing accidental TTS playback over auditorium HDMI speakers",
            self._toggle_live_audio_lock,
        )
        btn_theme = self._make_btn(
            "☀ / ☾ Toggle Dark Stage vs. Light Paper Theme (D)",
            "Switch console theme",
            self.toggle_theme,
        )
        for w in (self.btn_autobeat, self.btn_audio, self.btn_unlock_audio, btn_theme):
            vbox.append(w)

        pop.set_child(vbox)
        return pop

    # ----------------------------- Left PiP column -----------------------------
    def _build_pip_column(self) -> Gtk.Box:
        col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        col.add_css_class("pip-col")
        col.set_margin_start(0)
        self.pip_col = col
        inner_margin = 8

        ar = float(getattr(self.pdf, "aspect_ratio", 16.0 / 9.0) or 16.0 / 9.0)
        self.current_canvas = SlideCanvas(
            self.pdf,
            self.state,
            role="speaker_current",
            on_navigate=self.jump_to_page,
            on_advance=self.advance_slide,
            on_ink_changed=self._save_checkpoint_soon,
            describe_link=self._describe_link,
        )
        self.cur_frame = Gtk.AspectFrame(xalign=0.5, yalign=0.5, ratio=ar, obey_child=False)
        self.cur_frame.set_child(self.current_canvas)
        self.cur_frame.set_vexpand(False)
        self.cur_frame.set_margin_top(inner_margin)
        self.cur_frame.set_margin_start(inner_margin)
        self.cur_frame.set_margin_end(inner_margin)
        col.append(self.cur_frame)

        self.scrubber = ChapterScrubber(self.deck, lambda pg: self.jump_to_page(pg, push_history=True))
        self.scrubber.set_margin_start(inner_margin + 4)
        self.scrubber.set_margin_end(inner_margin + 4)
        col.append(self.scrubber)

        nxt_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        nxt_row.set_margin_start(inner_margin)
        nxt_row.set_margin_end(inner_margin)
        nxt_row.set_margin_top(2)
        self.next_canvas = SlideCanvas(self.pdf, self.state, role="speaker_next", on_advance=self.advance_slide)
        self.mirror_canvas = SlideCanvas(self.pdf, self.state, role="audience")
        self.mirror_canvas.set_cursor_from_name("default")
        self.next_stack = Gtk.Stack()
        self.next_stack.add_named(self.next_canvas, "next")
        self.next_stack.add_named(self.mirror_canvas, "audience")
        self.next_frame = Gtk.AspectFrame(xalign=0.5, yalign=0.0, ratio=ar, obey_child=False)
        self.next_frame.set_child(self.next_stack)
        self.next_frame.set_valign(Gtk.Align.START)
        self.next_frame.set_hexpand(False)
        self.next_frame.set_vexpand(False)
        nxt_row.set_vexpand(False)
        nxt_row.append(self.next_frame)

        info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        info.set_hexpand(True)
        info.set_valign(Gtk.Align.START)
        self.lbl_next_caption = Gtk.Label(label="NEXT")
        self.lbl_next_caption.add_css_class("panel-caption")
        self.lbl_next_caption.set_xalign(0.0)
        self.lbl_next_caption.set_ellipsize(Pango.EllipsizeMode.END)
        self.lbl_next_title = Gtk.Label(label="")
        self.lbl_next_title.add_css_class("next-title")
        self.lbl_next_title.set_xalign(0.0)
        self.lbl_next_title.set_wrap(True)
        self.lbl_next_title.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_next_title.set_lines(4)
        self.lbl_next_title.set_ellipsize(Pango.EllipsizeMode.END)
        self.lbl_next_title.set_width_chars(1)
        self.lbl_next_title.set_max_width_chars(1)
        self.lbl_mon_status = Gtk.Label(label="")
        self.lbl_mon_status.add_css_class("panel-caption")
        self.lbl_mon_status.set_xalign(0.0)
        self.lbl_mon_status.set_wrap(True)
        self.lbl_mon_status.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_mon_status.set_width_chars(1)
        self.lbl_mon_status.set_max_width_chars(1)
        for w in (self.lbl_next_caption, self.lbl_next_title, self.lbl_mon_status):
            info.append(w)
        nxt_row.append(info)
        col.append(nxt_row)

        # Podium timer block (fills the remaining column height)
        tb = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        tb.add_css_class("timer-block")
        tb.set_margin_start(inner_margin)
        tb.set_margin_end(inner_margin)
        tb.set_margin_bottom(inner_margin)
        tb.set_margin_top(4)
        tb.set_vexpand(True)
        tb.set_valign(Gtk.Align.FILL)
        self.timer_block = tb

        def sub_label(css: str = "timer-sub") -> Gtk.Label:
            lbl = Gtk.Label(label="")
            lbl.add_css_class(css)
            lbl.set_xalign(0.0)
            lbl.set_wrap(True)
            lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
            lbl.set_width_chars(1)
            lbl.set_max_width_chars(1)
            return lbl

        self.lbl_big_elapsed = Gtk.Label(label="00:00")
        self.lbl_big_elapsed.add_css_class("timer-big")
        self.lbl_big_elapsed.set_xalign(0.0)
        self.lbl_big_pace = sub_label("timer-pace")
        self.lbl_finish = sub_label()
        self.slide_level = Gtk.LevelBar()
        self.slide_level.add_css_class("slide-progress")
        self.slide_level.set_min_value(0.0)
        self.slide_level.set_max_value(1.0)
        for off in ("low", "high", "full"):
            try:
                self.slide_level.remove_offset_value(off)
            except Exception:
                pass
        self.lbl_progress = sub_label()
        self.lbl_talk_qa = sub_label()
        for w in (self.lbl_big_elapsed, self.lbl_big_pace, self.lbl_finish, self.slide_level, self.lbl_progress, self.lbl_talk_qa):
            tb.append(w)
        col.append(tb)
        return col

    # ----------------------------- Teleprompter pane -----------------------------
    def _build_prompter_overlay(self) -> Gtk.Overlay:
        ov = Gtk.Overlay()
        ov.set_child(self._build_transcript_pane())
        self.prompter_overlay = ov

        self.zen_next_canvas = SlideCanvas(
            self.pdf, self.state, role="speaker_next", on_advance=lambda _d: self.set_layout_mode("xl")
        )
        pip = Gtk.Box()
        pip.add_css_class("zen-pip")
        pip.set_size_request(200, 113)
        pip.set_halign(Gtk.Align.END)
        pip.set_valign(Gtk.Align.START)
        pip.set_margin_top(10)
        pip.set_margin_end(16)
        pip.set_tooltip_text("Next slide · click to leave Zen (V)")
        pip.append(self.zen_next_canvas)
        pip.set_hexpand(False)
        pip.set_vexpand(False)
        pip.set_visible(False)
        self.zen_pip = pip
        ov.add_overlay(pip)
        ov.set_measure_overlay(pip, False)
        return ov

    def _build_transcript_pane(self) -> Gtk.Box:
        pane = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        pane.set_size_request(300, 200)
        pane.set_hexpand(True)
        pane.set_vexpand(True)
        self.notes_pane_box = pane

        hdr = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        self.notes_hdr_box = hdr
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.lbl_slide_title = Gtk.Label(label="")
        self.lbl_slide_title.set_xalign(0.0)
        self.lbl_slide_title.set_hexpand(True)
        self.lbl_slide_title.set_ellipsize(Pango.EllipsizeMode.END)
        self.lbl_part_tag = Gtk.Label(label="")
        self.lbl_part_tag.add_css_class("part-tag")
        self.lbl_part_tag.set_xalign(1.0)
        self.lbl_part_tag.set_ellipsize(Pango.EllipsizeMode.START)
        self.btn_hdr_edit_line = self._make_btn(
            "✎ Line (E)",
            "Edit the currently active rehearsal line in place (E or double-click any line)",
            lambda: self.start_line_edit(self.beat_idx),
            "edit-pill",
        )
        self.btn_hdr_edit_line.set_valign(Gtk.Align.CENTER)
        self.btn_hdr_edit_all = self._make_btn(
            "📝 Edit All (Ctrl+E)",
            "Open full-slide multi-line transcript editor (Ctrl+E; one line = one ↓ rehearsal step)",
            self.toggle_edit_note,
            "edit-pill",
        )
        self.btn_hdr_edit_all.set_valign(Gtk.Align.CENTER)
        self.btn_auto_chip = self._make_btn("OFF", "Auto-pace highlight: OFF / AUTO / HELD (M)", self.toggle_auto_beat, "auto-chip")
        self.btn_auto_chip.set_valign(Gtk.Align.CENTER)
        row.append(self.lbl_slide_title)
        row.append(self.lbl_part_tag)
        row.append(self.btn_hdr_edit_line)
        row.append(self.btn_hdr_edit_all)
        row.append(self.btn_auto_chip)
        hdr.append(row)

        # Header chips: on-slide backup links (M-39, A-08, ⤺ Slide 48) + 📚 deep Q&A refs
        self.chips_flow = Gtk.FlowBox()
        self.chips_flow.add_css_class("chip-flow")
        self.chips_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.chips_flow.set_max_children_per_line(14)
        self.chips_flow.set_min_children_per_line(1)
        self.chips_flow.set_column_spacing(5)
        self.chips_flow.set_row_spacing(4)
        self.chips_flow.set_homogeneous(False)
        self.chips_flow.set_visible(False)
        self.deep_chips_box = self.chips_flow  # backward-compatible name
        hdr.append(self.chips_flow)
        pane.append(hdr)

        # Examiner / Committee Question card (collapses to 2 lines once answering; Shift+Q expands)
        self.question_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.lbl_question_prefix = Gtk.Label(label="COMMITTEE QUESTION")
        self.lbl_question_prefix.add_css_class("question-prefix")
        self.lbl_question_prefix.set_xalign(0.0)
        self.lbl_question_prefix.set_ellipsize(Pango.EllipsizeMode.END)
        self.lbl_question_text = Gtk.Label(label="")
        self.lbl_question_text.set_xalign(0.0)
        self.lbl_question_text.set_hexpand(True)
        self.lbl_question_text.set_wrap(True)
        self.lbl_question_text.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_question_text.set_width_chars(1)
        self.lbl_question_text.set_max_width_chars(1)
        self.question_card.append(self.lbl_question_prefix)
        self.question_card.append(self.lbl_question_text)
        qclick = Gtk.GestureClick.new()
        qclick.connect("released", lambda *_: self.toggle_question_expand())
        self.question_card.add_controller(qclick)
        pane.append(self.question_card)

        self.notes_stack = Gtk.Stack()
        self.notes_stack.set_hhomogeneous(False)
        self.notes_stack.set_vhomogeneous(False)
        self.notes_stack.set_interpolate_size(True)
        self.notes_stack.set_hexpand(True)
        self.notes_stack.set_vexpand(True)

        # Page 1: flat beat teleprompter (`speech` on formal slides — line-by-line with Down/Up)
        self.notes_scroll = Gtk.ScrolledWindow()
        self.notes_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.notes_scroll.set_hexpand(True)
        self.notes_scroll.set_vexpand(True)
        self.beats_list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.beats_list_box.set_margin_top(10)
        self.lbl_next_cue = Gtk.Label(label="")
        self.lbl_next_cue.add_css_class("transition-cue")
        self.lbl_next_cue.set_xalign(0.0)
        self.lbl_next_cue.set_wrap(True)
        self.lbl_next_cue.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.lbl_next_cue.set_width_chars(1)
        self.lbl_next_cue.set_max_width_chars(1)
        self.tail_spacer = Gtk.Box()
        self.tail_spacer.set_size_request(-1, 300)
        self.beats_list_box.append(self.lbl_next_cue)
        self.beats_list_box.append(self.tail_spacer)
        self.notes_scroll.set_child(self.beats_list_box)
        vadj = self.notes_scroll.get_vadjustment()
        vadj.connect("notify::page-size", self._on_prompter_page_size)
        self.notes_stack.add_named(self.notes_scroll, "beats")

        # Page 1b: whole-answer auto-fit Q&A view (`slide_qa` & appendix Q&A slides — shown in full from start)
        self.qa_whole_scroll = Gtk.ScrolledWindow()
        self.qa_whole_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.qa_whole_scroll.set_hexpand(True)
        self.qa_whole_scroll.set_vexpand(True)
        self.qa_whole_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.qa_whole_box.set_margin_top(4)
        self.qa_whole_box.set_margin_bottom(6)
        self.qa_whole_scroll.set_child(self.qa_whole_box)
        qa_vadj = self.qa_whole_scroll.get_vadjustment()
        qa_vadj.connect("notify::page-size", self._on_qa_viewport_resized)
        qa_hadj = self.qa_whole_scroll.get_hadjustment()
        qa_hadj.connect("notify::page-size", self._on_qa_viewport_resized)
        self.notes_stack.add_named(self.qa_whole_scroll, "qa_whole")
        self._last_qa_fit_pt: float = 18.0
        self._qa_refit_idle_id: int | None = None

        # Page 2: speaker-only Q&A Bank
        self.notes_stack.add_named(self._build_qa_bank_view(), "bank")

        # Page 3: full-slide multi-line transcript editor (1 line = 1 ↓ rehearsal step)
        edit_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        edit_box.set_margin_start(14)
        edit_box.set_margin_end(14)
        edit_box.set_margin_top(8)
        edit_box.set_margin_bottom(10)
        meta_grid = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl_et = Gtk.Label(label="Title:")
        lbl_et.set_xalign(0.0)
        self.edit_title_entry = Gtk.Entry()
        self.edit_title_entry.set_hexpand(True)
        self.edit_title_entry.set_placeholder_text("Slide title...")
        meta_grid.append(lbl_et)
        meta_grid.append(self.edit_title_entry)
        edit_box.append(meta_grid)

        q_grid = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl_eq = Gtk.Label(label="Question:")
        lbl_eq.set_xalign(0.0)
        self.edit_question_entry = Gtk.Entry()
        self.edit_question_entry.set_hexpand(True)
        self.edit_question_entry.set_placeholder_text("Committee / Examiner question (optional)...")
        q_grid.append(lbl_eq)
        q_grid.append(self.edit_question_entry)
        edit_box.append(q_grid)

        hdr_eb = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl_eb = Gtk.Label(label="Rehearsal Lines (1 line = 1 ↓ step):")
        lbl_eb.set_xalign(0.0)
        self.lbl_edit_stats = Gtk.Label(label="Lines: 0  ·  Words: 0  ·  Est. 1.3x Pace: 0.0s  (One line = one ↓ rehearsal step)")
        self.lbl_edit_stats.add_css_class("edit-stats-bar")
        self.lbl_edit_stats.set_xalign(1.0)
        self.lbl_edit_stats.set_hexpand(True)
        self.lbl_edit_stats.set_ellipsize(Pango.EllipsizeMode.END)
        hdr_eb.append(lbl_eb)
        hdr_eb.append(self.lbl_edit_stats)
        edit_box.append(hdr_eb)

        edit_scroll = Gtk.ScrolledWindow()
        edit_scroll.set_hexpand(True)
        edit_scroll.set_vexpand(True)
        self.note_textview = Gtk.TextView()
        self.note_textview.add_css_class("rehearsal-editor")
        self.note_textview.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        for setter in ("set_top_margin", "set_bottom_margin"):
            getattr(self.note_textview, setter)(10)
        self.note_textview.set_left_margin(12)
        self.note_textview.set_right_margin(12)
        self.note_textview.get_buffer().connect("changed", self._update_edit_stats_label)
        edit_scroll.set_child(self.note_textview)
        edit_box.append(edit_scroll)
        edit_btns = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        edit_btns.append(
            self._make_btn(
                "💾 Save Transcript (Ctrl+S)",
                "Save rehearsal lines directly to Markdown transcript & .pdfpc on disk",
                self._save_inline_edit,
                "stage-btn-active",
            )
        )
        edit_btns.append(self._make_btn("Cancel (Esc)", "Discard unsaved changes", self._cancel_inline_edit))
        self.btn_revert_edit = self._make_btn(
            "↺ Clear Local Override",
            "Remove .presenter_edits.json override and reload from disk Markdown",
            self._revert_inline_edit,
        )
        edit_btns.append(self.btn_revert_edit)
        edit_box.append(edit_btns)
        self.notes_stack.add_named(edit_box, "editor")

        pane.append(self.notes_stack)
        return pane

    def _on_prompter_page_size(self, adj: Gtk.Adjustment, _pspec: Any = None) -> None:
        tail = int(round(0.65 * adj.get_page_size()))
        if tail > 0 and abs(tail - self.tail_spacer.get_size_request()[1]) > 2:
            self.tail_spacer.set_size_request(-1, tail)
        # Viewport height changed (resize, hotplug, banner): keep the active beat on the eye-line.
        if self.beat_idx > 0 and self._beat_row_widgets and self.right_mode == "speech":
            sn = self.deck.slides.get(self.state.current_page)
            if sn is not None and not self._is_qa_whole_view(sn):
                self._scroll_to_active_beat(animate=False)

    def _on_qa_viewport_resized(self, *_a: Any) -> None:
        if self._qa_refit_idle_id is not None:
            return

        def _refit() -> bool:
            self._qa_refit_idle_id = None
            if self.editing_notes or self.editing_line:
                return False
            if self.right_mode == "bank":
                self._render_bank_detail()
            else:
                sn = self.deck.slides.get(self.state.current_page)
                if sn is not None and self._is_qa_whole_view(sn):
                    self._render_qa_whole(self.state.current_page, sn)
                    self._update_telemetry()
            return False

        self._qa_refit_idle_id = GLib.timeout_add(35, _refit)

    @staticmethod
    def _group_qa_paragraphs(sentences: list[str], fallback_body: str = "") -> list[str]:
        sents = [s.strip() for s in sentences if s.strip()]
        if not sents:
            fb = (fallback_body or "").strip()
            return [fb] if fb else []
        n = len(sents)
        if n <= 4:
            return [" ".join(sents)]
        if n <= 7:
            mid = (n + 1) // 2
            return [" ".join(sents[:mid]), " ".join(sents[mid:])]
        k1 = (n + 2) // 3
        k2 = (2 * n + 2) // 3
        return [" ".join(sents[:k1]), " ".join(sents[k1:k2]), " ".join(sents[k2:])]

    def _autofit_qa_pt(
        self,
        ref_widget: Gtk.Widget,
        avail_w: int,
        avail_h: int,
        q_markup_body: str,
        ans_paragraphs_markup: list[str],
        trap_markup_body: str = "",
        extra_chrome_h: int = 0,
    ) -> float:
        """
        Binary-search the largest font size (pt) at which Question + Whole Answer (+ Takeaway)
        fit completely inside `(avail_w, avail_h)` without scrolling, plus user `font_offset_pt`.
        """
        needs_post_alloc_refit = avail_w < 10 or avail_h < 10
        if avail_w < 220:
            avail_w = max(300, self._prompter_width() - 36)
        if avail_h < 140:
            win_h = self.console_win.get_height() if self.console_win is not None else 920
            if win_h < 300:
                win_h = 920
            avail_h = max(200, win_h - (345 if self.right_mode == "bank" else 165))
        if needs_post_alloc_refit:
            self._on_qa_viewport_resized()

        wrap_w_px = max(200, avail_w - 76)
        budget_h = max(100, avail_h - extra_chrome_h - 22)

        try:
            layout = ref_widget.create_pango_layout("")
        except Exception:
            return float(max(10, min(28, 17 + self.font_offset_pt)))
        layout.set_width(int(wrap_w_px * Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)

        ans_joined = "\n\n".join(ans_paragraphs_markup)
        para_gap_pad = 8 * max(0, len(ans_paragraphs_markup) - 1)

        def _height_at(pt: float) -> int:
            total = 0
            if q_markup_body:
                q_pt = max(8.5, round(pt * 0.90, 1))
                layout.set_markup(
                    f"<span font_desc='Sans Bold {q_pt}' line_height='1.20'>{q_mk_safe}</span>",
                    -1,
                )
                total += layout.get_pixel_size()[1] + 44
            if ans_joined:
                layout.set_markup(
                    f"<span font_desc='Sans {pt}' line_height='1.26'>{ans_joined}</span>",
                    -1,
                )
                total += layout.get_pixel_size()[1] + 38 + para_gap_pad
            if trap_markup_body:
                t_pt = max(8.5, round(pt * 0.88, 1))
                layout.set_markup(
                    f"<span font_desc='Sans {t_pt}' line_height='1.20'>{trap_markup_body}</span>",
                    -1,
                )
                total += layout.get_pixel_size()[1] + 42
            return total

        q_mk_safe = q_markup_body
        lo, hi = 7.5, 24.0
        best = lo
        for _ in range(11):
            mid = round((lo + hi) / 2.0 * 2.0) / 2.0
            if _height_at(mid) <= budget_h:
                best = mid
                lo = mid + 0.5
            else:
                hi = mid - 0.5
            if lo > hi:
                break

        fitted = max(7.5, min(34.0, best + float(self.font_offset_pt)))
        self._last_qa_fit_pt = fitted
        return fitted

    def _is_qa_whole_view(self, sn: SlideNote) -> bool:
        if self.right_mode == "slide_qa" and bool(sn.qa_sentences or sn.qa_body or sn.qa_question):
            return True
        if sn.is_appendix:
            return True
        return False

    def _render_qa_whole(self, pg: int, sn: SlideNote) -> None:
        child = self.qa_whole_box.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.qa_whole_box.remove(child)
            child = nxt

        in_slide_qa = self.right_mode == "slide_qa" and not sn.is_appendix and bool(sn.qa_sentences or sn.qa_body)
        q_raw = sn.qa_question if in_slide_qa else sn.question
        sents = sn.qa_sentences if in_slide_qa else sn.sentences
        body_raw = sn.qa_body if in_slide_qa else sn.body

        q_mk = tex_to_pango(q_raw, dark_mode=self.dark_mode) if q_raw else ""
        raw_paras = self._group_qa_paragraphs(sents, body_raw)
        if not raw_paras:
            raw_paras = ["(No Q&A / backup note text for this slide — press Ctrl+E to add notes.)"]
        ans_paras_mk = [tex_to_pango(p, dark_mode=self.dark_mode) for p in raw_paras]

        avail_w = self.qa_whole_scroll.get_width()
        avail_h = self.qa_whole_scroll.get_height()
        cue_h = 28
        pt = self._autofit_qa_pt(
            self.qa_whole_box,
            avail_w,
            avail_h,
            q_mk,
            ans_paras_mk,
            extra_chrome_h=cue_h,
        )
        q_pt = max(9.5, round(pt * 0.90, 1))
        fg_main = "#F8FAFC" if self.dark_mode else "#0F172A"

        def _mk_wrap_lbl(markup: str) -> Gtk.Label:
            lbl = Gtk.Label()
            lbl.set_xalign(0.0)
            lbl.set_hexpand(True)
            lbl.set_wrap(True)
            lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
            lbl.set_width_chars(1)
            lbl.set_max_width_chars(1)
            lbl.set_markup(markup)
            return lbl

        if q_mk:
            qbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            qbox.add_css_class("question-card-dark" if self.dark_mode else "question-card-light")
            ql_pfx = Gtk.Label(
                label=f"EXAMINER QUESTION · {self._short_badge(pg)}" if in_slide_qa else "COMMITTEE QUESTION"
            )
            ql_pfx.add_css_class("question-prefix")
            ql_pfx.set_xalign(0.0)
            ql_pfx.set_ellipsize(Pango.EllipsizeMode.END)
            qbox.append(ql_pfx)
            qbox.append(
                _mk_wrap_lbl(
                    f"<span font_desc='Sans Bold {q_pt}' line_height='1.22' foreground='{fg_main}'>{q_mk}</span>"
                )
            )
            self.qa_whole_box.append(qbox)

        abox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        abox.add_css_class("qa-answer-card-dark" if self.dark_mode else "qa-answer-card-light")
        joined_mk = "\n\n".join(ans_paras_mk)
        abox.append(
            _mk_wrap_lbl(
                f"<span font_desc='Sans {pt}' line_height='1.28' foreground='{fg_main}'>{joined_mk}</span>"
            )
        )
        qa_dbl = Gtk.GestureClick.new()
        qa_dbl.set_button(1)
        qa_dbl.connect("released", lambda _g, n_p, _x, _y: self.start_line_edit(0) if n_p >= 2 else None)
        abox.add_controller(qa_dbl)
        self.qa_whole_box.append(abox)

        cue_lbl = Gtk.Label()
        cue_lbl.add_css_class("transition-cue")
        cue_lbl.set_xalign(0.0)
        cue_lbl.set_ellipsize(Pango.EllipsizeMode.END)
        if in_slide_qa:
            cue_lbl.set_text(f"→ Press Q to return to Slide {self._short_badge(pg)} Speech · [ / ] adjusts font")
        elif pg < self.pdf.total_pages:
            nsn = self.deck.slides[pg + 1]
            cue_lbl.set_text(f"→ Next ({self._short_badge(pg + 1)}): {tex_to_plain(nsn.title)}")
        else:
            cue_lbl.set_text("→ End of the appendix · Backspace returns to formal slide")
        self.qa_whole_box.append(cue_lbl)

        adj = self.qa_whole_scroll.get_vadjustment()
        if adj is not None:
            adj.set_value(0.0)

    def _build_qa_bank_view(self) -> Gtk.Box:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(6)
        box.set_margin_bottom(6)

        n_basic = sum(1 for q in self.deck.qa_bank if q.category == "Basic Concepts")
        n_deep = len(self.deck.qa_bank) - n_basic
        self.bank_search_entry = Gtk.SearchEntry()
        self.bank_search_entry.add_css_class("bank-search")
        self.bank_search_entry.set_hexpand(True)
        self.bank_search_entry.set_placeholder_text(
            f"Search {len(self.deck.qa_bank)} Q&As ({n_basic} Basic + {n_deep} Deep): NVBit, MSHR, HRD, DQ-1, Q42…"
        )
        self.bank_search_entry.connect("search-changed", self._on_bank_search_changed)
        self.bank_search_entry.connect("stop-search", lambda *_: self.set_right_mode("speech"))
        self.bank_search_entry.connect("activate", lambda *_: self._bank_entry_defocus())
        box.append(self.bank_search_entry)

        # Ultra-compact single-row high-contrast filter bar: 6 primary pills + `Topic ▾` popover
        self.bank_chip_flow = Gtk.FlowBox()
        self.bank_chip_flow.add_css_class("chip-flow")
        self.bank_chip_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.bank_chip_flow.set_max_children_per_line(10)
        self.bank_chip_flow.set_min_children_per_line(1)
        self.bank_chip_flow.set_column_spacing(4)
        self.bank_chip_flow.set_row_spacing(3)
        self.bank_chip_flow.set_homogeneous(False)
        self.bank_chip_btns: dict[str, Gtk.Button] = {}
        for lbl_short, dom in BANK_PRIMARY_CHIPS:
            n = len(self.deck.search_qa_bank("", dom))
            if dom != "All" and n == 0:
                continue
            b = self._make_btn(
                f"{lbl_short} ({n})",
                f"Filter Q&A Bank by {dom}",
                lambda d=dom: self._set_bank_domain_filter(d),
                "filter-pill",
            )
            b.set_halign(Gtk.Align.START)
            self.bank_chip_btns[dom] = b
            self.bank_chip_flow.append(b)

        # Secondary topics grouped cleanly inside a compact `Topic ▾` MenuButton
        topic_pop = Gtk.Popover()
        topic_pop.add_css_class("stage-popover")
        topic_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        self._bank_more_map: dict[str, str] = {}
        for lbl_short, dom in BANK_MORE_CHIPS:
            n = len(self.deck.search_qa_bank("", dom))
            if n == 0:
                continue
            self._bank_more_map[dom] = f"{lbl_short} ({n})"
            tb = self._make_btn(
                f"{lbl_short} ({n})",
                f"Filter Q&A Bank by {dom}",
                lambda d=dom, pop=topic_pop: (pop.popdown(), self._set_bank_domain_filter(d)),
                "filter-pill",
            )
            tb.set_hexpand(True)
            self.bank_chip_btns[dom] = tb
            topic_box.append(tb)
        topic_pop.set_child(topic_box)
        self.btn_bank_topic = Gtk.MenuButton(label="Topic ▾")
        self.btn_bank_topic.add_css_class("filter-pill")
        self.btn_bank_topic.set_can_focus(False)
        self.btn_bank_topic.set_tooltip_text("Filter by secondary topic (Locality, Cache, Memory, CPU, Simulation…)")
        self.btn_bank_topic.set_popover(topic_pop)
        self.bank_chip_flow.append(self.btn_bank_topic)
        box.append(self.bank_chip_flow)

        vsplit = Gtk.Paned(orientation=Gtk.Orientation.VERTICAL)
        vsplit.add_css_class("bank-paned")
        vsplit.set_wide_handle(False)
        vsplit.set_position(132)
        vsplit.set_shrink_start_child(False)
        vsplit.set_shrink_end_child(False)
        vsplit.set_hexpand(True)
        vsplit.set_vexpand(True)

        list_scroll = Gtk.ScrolledWindow()
        list_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        list_scroll.set_size_request(-1, 88)
        self.bank_list_scroll = list_scroll
        self.bank_listbox = Gtk.ListBox()
        self.bank_listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.bank_listbox.connect("row-selected", self._on_bank_row_selected)
        list_scroll.set_child(self.bank_listbox)
        vsplit.set_start_child(list_scroll)

        detail_scroll = Gtk.ScrolledWindow()
        detail_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.bank_detail_scroll = detail_scroll
        self.bank_detail_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.bank_detail_box.set_margin_top(4)
        self.bank_detail_box.set_margin_bottom(6)
        detail_scroll.set_child(self.bank_detail_box)
        bd_vadj = detail_scroll.get_vadjustment()
        bd_vadj.connect("notify::page-size", self._on_qa_viewport_resized)
        bd_hadj = detail_scroll.get_hadjustment()
        bd_hadj.connect("notify::page-size", self._on_qa_viewport_resized)
        vsplit.set_end_child(detail_scroll)

        box.append(vsplit)
        self._bank_entries_shown: list[QAEntry] = []
        self._populate_qa_bank_list()
        return box

    def _on_bank_search_changed(self, *_a: Any) -> None:
        self._populate_qa_bank_list()
        # Auto-release keyboard focus after 6 s idle so clicker `b` / `.` work again.
        if self._bank_defocus_id is not None:
            GLib.source_remove(self._bank_defocus_id)
        self._bank_defocus_id = GLib.timeout_add(6000, self._bank_idle_defocus)

    def _bank_idle_defocus(self) -> bool:
        self._bank_defocus_id = None
        if self.bank_search_entry.has_focus() or self.bank_search_entry.get_focus_child() is not None:
            self._bank_entry_defocus()
        return False

    def _bank_entry_defocus(self) -> None:
        if self.console_win is not None:
            self.console_win.set_focus(None)

    def _bank_entry_focused(self) -> bool:
        e = self.bank_search_entry
        if e.has_focus():
            return True
        win = self.console_win
        foc = win.get_focus() if win is not None else None
        while foc is not None:
            if foc is e:
                return True
            foc = foc.get_parent()
        return False

    def _set_bank_domain_filter(self, dom: str) -> None:
        self.bank_domain_filter = dom
        self._populate_qa_bank_list()

    def _populate_qa_bank_list(self) -> None:
        child = self.bank_listbox.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.bank_listbox.remove(child)
            child = nxt
        for dom, b in getattr(self, "bank_chip_btns", {}).items():
            b.remove_css_class("filter-pill")
            b.remove_css_class("filter-pill-active")
            b.add_css_class("filter-pill-active" if dom == self.bank_domain_filter else "filter-pill")
        if hasattr(self, "btn_bank_topic"):
            self.btn_bank_topic.remove_css_class("filter-pill")
            self.btn_bank_topic.remove_css_class("filter-pill-active")
            more_lbl = getattr(self, "_bank_more_map", {}).get(self.bank_domain_filter)
            if more_lbl:
                self.btn_bank_topic.set_label(f"Topic: {more_lbl} ▾")
                self.btn_bank_topic.add_css_class("filter-pill-active")
            else:
                self.btn_bank_topic.set_label("Topic ▾")
                self.btn_bank_topic.add_css_class("filter-pill")

        q = self.bank_search_entry.get_text() if hasattr(self, "bank_search_entry") else ""
        entries = self.deck.search_qa_bank(q, self.bank_domain_filter)
        self._bank_entries_shown = entries

        fg_title = "#F8FAFC" if self.dark_mode else "#0F172A"
        dom_col = "#38BDF8" if self.dark_mode else "#0C4A6E"
        q_id_col = "#F59E0B" if self.dark_mode else "#B45309"
        for qa in entries:  # all entries (121), no slice cap
            rbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            rbox.add_css_class("bank-row")
            lbl = Gtk.Label()
            lbl.set_xalign(0.0)
            lbl.set_hexpand(True)
            lbl.set_ellipsize(Pango.EllipsizeMode.END)
            clean_title = tex_to_plain(qa.title)
            lbl.set_markup(
                f"<span foreground='{q_id_col}' weight='bold'>[{GLib.markup_escape_text(qa.qid)}]</span> "
                f"<span foreground='{dom_col}'>{GLib.markup_escape_text(qa.domain)}</span> · "
                f"<span foreground='{fg_title}' weight='bold'>{highlight_pango_escaped(clean_title, q, self.dark_mode)}</span>"
            )
            rbox.append(lbl)
            self.bank_listbox.append(rbox)

        sel_idx = 0
        if self.selected_bank_entry is not None and self.selected_bank_entry in entries and not q:
            sel_idx = entries.index(self.selected_bank_entry)
        row = self.bank_listbox.get_row_at_index(sel_idx)
        if row is not None:
            self.bank_listbox.select_row(row)

    def _move_bank_selection(self, step: int) -> None:
        if not self._bank_entries_shown:
            return
        sel = self.bank_listbox.get_selected_row()
        cur = sel.get_index() if sel else 0
        nxt = max(0, min(len(self._bank_entries_shown) - 1, cur + step))
        row = self.bank_listbox.get_row_at_index(nxt)
        if row is not None:
            self.bank_listbox.select_row(row)
            ok, b = row.compute_bounds(self.bank_listbox)
            adj = self.bank_list_scroll.get_vadjustment()
            if ok and adj is not None:
                top, ph = adj.get_value(), adj.get_page_size()
                if b.origin.y < top:
                    adj.set_value(b.origin.y)
                elif b.origin.y + b.size.height > top + ph:
                    adj.set_value(b.origin.y + b.size.height - ph)

    def _on_bank_row_selected(self, _lb: Gtk.ListBox, row: Gtk.ListBoxRow | None) -> None:
        if row is None:
            return
        idx = row.get_index()
        if 0 <= idx < len(self._bank_entries_shown):
            new_entry = self._bank_entries_shown[idx]
            if new_entry is not self.selected_bank_entry:
                self.answer_start_sec = self.elapsed_sec
            self.selected_bank_entry = new_entry
            self._render_bank_detail()

    def _render_bank_detail(self) -> None:
        child = self.bank_detail_box.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.bank_detail_box.remove(child)
            child = nxt

        qa = self.selected_bank_entry
        if qa is None:
            return

        fg_main = "#F8FAFC" if self.dark_mode else "#0F172A"
        q_mk = tex_to_pango(qa.question, dark_mode=self.dark_mode) if qa.question else ""
        raw_paras = self._group_qa_paragraphs(qa.sentences, qa.body)
        ans_paras_mk = [tex_to_pango(p, dark_mode=self.dark_mode) for p in raw_paras]
        trap_mk = tex_to_pango(qa.trap_note, dark_mode=self.dark_mode) if qa.trap_note else ""

        avail_w = self.bank_detail_scroll.get_width() if hasattr(self, "bank_detail_scroll") else 0
        avail_h = self.bank_detail_scroll.get_height() if hasattr(self, "bank_detail_scroll") else 0
        jbar_h = 30 if qa.related_pages else 0
        body_pt = self._autofit_qa_pt(
            self.bank_detail_box,
            avail_w,
            avail_h,
            q_mk,
            ans_paras_mk,
            trap_markup_body=trap_mk,
            extra_chrome_h=jbar_h,
        )
        q_pt = max(9.5, round(body_pt * 0.90, 1))
        trap_pt = max(9.0, round(body_pt * 0.88, 1))

        if qa.related_pages:
            jbar = Gtk.FlowBox()
            jbar.add_css_class("chip-flow")
            jbar.set_selection_mode(Gtk.SelectionMode.NONE)
            jbar.set_max_children_per_line(10)
            jbar.set_column_spacing(5)
            jbar.set_row_spacing(3)
            jbar.set_homogeneous(False)
            jbar.set_margin_start(14)
            jbar.set_margin_top(2)
            cap = Gtk.Label(label="Project slide:")
            cap.add_css_class("panel-caption")
            jbar.append(cap)
            for rp in qa.related_pages[:6]:
                jbtn = self._make_btn(
                    f"↗ {self.deck.format_page_badge(rp)}",
                    f"Jump projector to {self.deck.format_page_badge(rp)} · {tex_to_plain(self.deck.slides[rp].title) if rp in self.deck.slides else ''}",
                    lambda target=rp: self.jump_to_page(target, push_history=True),
                    "chip-link",
                )
                jbtn.set_halign(Gtk.Align.START)
                jbar.append(jbtn)
            self.bank_detail_box.append(jbar)

        def wrap_label(markup: str) -> Gtk.Label:
            lbl = Gtk.Label()
            lbl.set_xalign(0.0)
            lbl.set_hexpand(True)
            lbl.set_wrap(True)
            lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
            lbl.set_width_chars(1)
            lbl.set_max_width_chars(1)
            lbl.set_markup(markup)
            return lbl

        if q_mk:
            qbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            qbox.add_css_class("question-card-dark" if self.dark_mode else "question-card-light")
            ql1 = Gtk.Label(label=f"EXAMINER QUESTION · {qa.qid} ({qa.domain})")
            ql1.add_css_class("question-prefix")
            ql1.set_xalign(0.0)
            ql1.set_ellipsize(Pango.EllipsizeMode.END)
            qbox.append(ql1)
            qbox.append(
                wrap_label(
                    f"<span font_desc='Sans Bold {q_pt}' line_height='1.22' foreground='{fg_main}'>{q_mk}</span>"
                )
            )
            self.bank_detail_box.append(qbox)

        if ans_paras_mk:
            abox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            abox.add_css_class("qa-answer-card-dark" if self.dark_mode else "qa-answer-card-light")
            joined_ans = "\n\n".join(ans_paras_mk)
            abox.append(
                wrap_label(
                    f"<span font_desc='Sans {body_pt}' line_height='1.28' foreground='{fg_main}'>{joined_ans}</span>"
                )
            )
            self.bank_detail_box.append(abox)

        if trap_mk:
            tbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            tbox.add_css_class("trap-card-dark" if self.dark_mode else "trap-card-light")
            tl1 = Gtk.Label(label="SHARP DISTINCTION / KEY TAKEAWAY")
            tl1.add_css_class("question-prefix")
            tl1.set_xalign(0.0)
            tbox.append(tl1)
            tbox.append(
                wrap_label(
                    f"<span font_desc='Sans {trap_pt}' line_height='1.22' foreground='{fg_main}'>{trap_mk}</span>"
                )
            )
            self.bank_detail_box.append(tbox)

        if hasattr(self, "bank_detail_scroll"):
            adj = self.bank_detail_scroll.get_vadjustment()
            if adj is not None:
                adj.set_value(0.0)

    def _apply_notes_theme_classes(self) -> None:
        if self.console_win is not None:
            self.console_win.remove_css_class("console-dark")
            self.console_win.remove_css_class("console-light")
            self.console_win.add_css_class("console-dark" if self.dark_mode else "console-light")
        if not hasattr(self, "notes_pane_box"):
            return
        for w, dark_c, light_c in [
            (self.notes_pane_box, "notes-panel-dark", "notes-panel-light"),
            (self.notes_hdr_box, "notes-header-dark", "notes-header-light"),
            (self.lbl_slide_title, "slide-main-title-dark", "slide-main-title-light"),
            (self.question_card, "question-card-dark", "question-card-light"),
        ]:
            w.remove_css_class(dark_c)
            w.remove_css_class(light_c)
            w.add_css_class(dark_c if self.dark_mode else light_c)
        self.scrubber.dark_mode = self.dark_mode
        self.scrubber.queue_draw()

    # -------------------------------------------------------------------------
    # Layout modes (Prompter XL / Zen / Classic) & responsive geometry
    # -------------------------------------------------------------------------
    def set_layout_mode(self, mode: str) -> None:
        if mode not in LAYOUT_MODES:
            return
        self.layout_mode = mode
        self._user_dragged_divider = False
        self._last_geom_w = -1
        self._apply_layout_visibility()
        self._schedule_geometry_sync()
        self._update_toolbar_states()
        self._save_checkpoint_soon()
        if self.console_win is not None and self.self_test_dir is None:
            self._toast(f"Layout: {LAYOUT_LABELS[mode]}  (V cycles · Ctrl+B left column)")

    def cycle_layout_mode(self, reverse: bool = False) -> None:
        idx = LAYOUT_MODES.index(self.layout_mode)
        self.set_layout_mode(LAYOUT_MODES[(idx + (-1 if reverse else 1)) % len(LAYOUT_MODES)])

    def toggle_left_column(self) -> None:
        if self.layout_mode == "zen":
            self.set_layout_mode("xl")
            self._left_collapsed = False
        else:
            self._left_collapsed = not self._left_collapsed
        self._last_geom_w = -1
        self._apply_layout_visibility()
        self._schedule_geometry_sync()
        self._update_toolbar_states()
        self._save_checkpoint_soon()

    def _apply_layout_visibility(self) -> None:
        if not hasattr(self, "pip_col"):
            return
        zen = self.layout_mode == "zen"
        show_pip = not zen and not self._left_collapsed
        # Detach (not hide) the column: a hidden GtkPaned child triggers bogus 0-width measures.
        if show_pip and self.h_paned.get_start_child() is None:
            self.h_paned.set_start_child(self.pip_col)
        elif not show_pip and self.h_paned.get_start_child() is not None:
            self.h_paned.set_start_child(None)
        self.zen_pip.set_visible(not show_pip)
        self.notes_hdr_box.set_visible(not zen)
        if hasattr(self, "_last_beat_key"):
            self._restyle_beats_if_font_changed(force=True)

    def _schedule_geometry_sync(self) -> None:
        if self._geom_idle_id is None:
            self._geom_idle_id = GLib.idle_add(self._sync_geometry)

    def _sync_geometry(self) -> bool:
        self._geom_idle_id = None
        win = self.console_win
        if win is None:
            return False
        w = win.get_width()
        if w < 300:
            return False
        if w != self._last_geom_w:
            self._last_geom_w = w
            self._apply_compact_tier(w)
        if self._pip_shown():
            max_pos = max(160, w - PROMPTER_MIN_W - 8)
            if not self._divider_drag_active:
                if self._user_dragged_divider:
                    target = min(self.h_paned.get_position(), max_pos)
                elif self.layout_mode == "classic":
                    target = min(max(300, int(0.45 * w)), max_pos)
                else:
                    target = min(max(280, min(500, int(0.28 * w))), max_pos)
                if abs(self.h_paned.get_position() - target) > 1:
                    self.h_paned.set_position(target)
            colw = self.h_paned.get_position()
            inner = max(80, colw - 16)
            cur_h = int(round(inner / max(0.5, self.scrubber_ratio())))
            if abs(self.cur_frame.get_size_request()[1] - cur_h) > 1:
                self.cur_frame.set_size_request(-1, cur_h)
            nxt_w = max(60, int(0.52 * inner))
            nxt_h = int(round(nxt_w / max(0.5, self.scrubber_ratio())))
            if self.next_frame.get_size_request() != (nxt_w, nxt_h):
                self.next_frame.set_size_request(nxt_w, nxt_h)
        self._restyle_beats_if_font_changed()
        return False

    def _pip_shown(self) -> bool:
        return self.h_paned.get_start_child() is not None

    def scrubber_ratio(self) -> float:
        return float(getattr(self.pdf, "aspect_ratio", 16.0 / 9.0) or 16.0 / 9.0)

    def _prompter_width(self) -> int:
        win = self.console_win
        w = win.get_width() if win is not None else 1500
        if w < 300:
            w = 1500
        if self._pip_shown():
            return max(300, w - self.h_paned.get_position() - 1)
        return w

    def _prompter_pt(self) -> int:
        """Teleprompter font: auto-fit (~62 chars/line) in XL / Zen, CLI size in Classic, plus user offset."""
        if self.layout_mode in ("xl", "zen"):
            text_w = max(200, self._prompter_width() - 96)
            base = max(18, min(38, int(round(text_w / 38.0))))
        else:
            base = self.font_size_pt
        return max(12, min(48, base + self.font_offset_pt))

    def _restyle_beats_if_font_changed(self, force: bool = False) -> None:
        pt = self._prompter_pt()
        if force or pt != self._last_fit_pt:
            self._last_fit_pt = pt
            self._sync_editor_font_css()
            if self._beat_row_widgets:
                self._update_beat_highlight(scroll_into_view=True, animate=False)
                self._update_question_card_markup()
            if self.right_mode == "bank":
                self._render_bank_detail()
            elif not self.editing_line:
                sn = self.deck.slides.get(self.state.current_page)
                if sn is not None and self._is_qa_whole_view(sn):
                    self._render_qa_whole(self.state.current_page, sn)
                    self._update_telemetry()

    # -------------------------------------------------------------------------
    # Right-Pane Modes, Navigation, Beat Teleprompter
    # -------------------------------------------------------------------------
    def set_right_mode(self, mode: str) -> None:
        if mode not in ("speech", "slide_qa", "bank"):
            return
        if self.editing_line:
            self._cancel_line_edit(refresh=False)
        if self.editing_notes:
            self._cancel_inline_edit()
        if mode != self.right_mode:
            self.beat_idx = 0
            self._auto_beat_bias_sec = 0.0
            self._beat_enter_elapsed = self.slide_elapsed_sec
            self._q_expanded = False
        self.right_mode = mode
        self._refresh_all_ui()
        if mode == "bank" and hasattr(self, "bank_search_entry"):
            self.bank_search_entry.grab_focus()
            if self._bank_defocus_id is not None:
                GLib.source_remove(self._bank_defocus_id)
            self._bank_defocus_id = GLib.timeout_add(6000, self._bank_idle_defocus)

    def toggle_slide_qa_mode(self) -> None:
        self.set_right_mode("speech" if self.right_mode == "slide_qa" else "slide_qa")

    def toggle_question_expand(self) -> None:
        self._q_expanded = not self._q_expanded
        self._update_question_card_markup()

    def open_bank_entry(self, entry: QAEntry) -> None:
        self.selected_bank_entry = entry
        self.right_mode = "bank"
        self._refresh_all_ui()
        self._populate_qa_bank_list()
        self._render_bank_detail()

    def _set_digit_buf(self, new_buf: str) -> None:
        self.digit_jump_buf = new_buf
        if self._digit_expire_id is not None:
            GLib.source_remove(self._digit_expire_id)
            self._digit_expire_id = None
        if new_buf:
            self._digit_expire_id = GLib.timeout_add(4000, self._expire_digit_buf)
        if hasattr(self, "lbl_slide_pill"):
            self._update_slide_pill()

    def _expire_digit_buf(self) -> bool:
        self._digit_expire_id = None
        if self.digit_jump_buf:
            self.digit_jump_buf = ""
            self._update_slide_pill()
        return False

    def _record_pace_sample(self) -> None:
        """Rolling speaking-rate sample (words, seconds) for the adaptive auto-pace highlight."""
        pg = self.state.current_page
        if not self.timer_running or pg > self.deck.formal_count or self.right_mode != "speech":
            return
        sn = self.deck.slides.get(pg)
        if sn is None:
            return
        words = sum(len(s.split()) for s in sn.sentences)
        if words < 8 or self.slide_elapsed_sec < 3.0:
            return
        plan = max(1.0, self._current_slide_target_dur(sn))
        if self.slide_elapsed_sec > 3.0 * plan:
            return  # long pause / interruption: not a speaking-rate sample
        self._pace_history.append((words, self.slide_elapsed_sec))

    def jump_to_page(self, target_page: int, push_history: bool = True) -> None:
        self._set_digit_buf("")
        clamped = max(1, min(self.pdf.total_pages, int(target_page)))
        if clamped == self.state.current_page:
            self._update_slide_pill()
            return
        self._record_pace_sample()
        if push_history:
            self.nav_history.append(self.state.current_page)
            if len(self.nav_history) > 64:
                self.nav_history.pop(0)
            self.fwd_history.clear()
            self._adv_since_push = 0
            self._detour_active = True

        self._stop_rehearsal_audio()
        self.state.current_page = clamped
        self.state.laser_pos = None
        self.state.spotlight_rect = None
        if self.state.zoom > 1.001:
            self.state.reset_zoom(self.pdf)
        # P1-2: canvases first, text later (idle), checkpoint debounced.
        self.state.notify("slide")

        self.beat_idx = 0
        self._auto_beat_bias_sec = 0.0
        self._auto_held = False
        self._q_expanded = False
        self.slide_enter_ts = time.monotonic()
        self.slide_elapsed_sec = 0.0
        self._beat_enter_elapsed = 0.0
        if self.editing_line:
            self._cancel_line_edit(refresh=False)
        if self.editing_notes:
            self._cancel_inline_edit()
        if self.right_mode == "bank":
            self.right_mode = "speech"
        if clamped == self.deck.thank_you_page:
            if self.talk_end_sec is None and (self.timer_running or self.elapsed_sec > 1.0):
                self.talk_end_sec = self.elapsed_sec
            self.answer_start_sec = self.elapsed_sec
        elif clamped > self.deck.formal_count:
            self.answer_start_sec = self.elapsed_sec
        if self._pending_restore_data is not None:
            self._pending_restore_data = None  # auto-dismiss stale "Restore Session" banner on first move
        self._update_slide_pill()
        self._schedule_refresh()
        self._save_checkpoint_soon()

    def jump_private(self, target_page: int) -> None:
        """Preview a slide on the speaker console only (auto-freezes the projector first)."""
        if not self.state.frozen:
            self.state.set_frozen(True)
        self.jump_to_page(target_page, push_history=True)
        self._update_alert_banner()
        self._update_toolbar_states()
        self._update_next_info()

    def advance_slide(self, delta: int) -> None:
        self._set_digit_buf("")
        cur = self.state.current_page
        nxt = max(1, min(self.pdf.total_pages, cur + delta))
        if nxt != cur:
            if delta > 0 and cur == 1 and not self.timer_running and self.elapsed_sec < 1.0:
                # P1-15: auto-start, crediting the greeting / title slide time.
                self.timer_running = True
                self.elapsed_sec = max(0.0, self.deck.quota_window(min(2, self.pdf.total_pages), self.quota_mode)[0])
                self._last_tick_ts = time.monotonic()
            self.jump_to_page(nxt, push_history=False)
            if abs(delta) == 1 and nxt <= self.deck.formal_count:
                self._adv_since_push += 1
                if self._adv_since_push >= 3 and (self.nav_history or self._detour_active):
                    self.nav_history.clear()
                    self.fwd_history.clear()
                    self._detour_active = False
        else:
            self._update_slide_pill()

    def pop_history(self) -> None:
        self._set_digit_buf("")
        if not self.nav_history:
            return
        prev_pg = self.nav_history.pop()
        self.fwd_history.append(self.state.current_page)
        self.jump_to_page(prev_pg, push_history=False)
        if not self.nav_history:
            self._detour_active = False
        self._adv_since_push = 0

    def forward_history(self) -> None:
        if not self.fwd_history:
            return
        nxt = self.fwd_history.pop()
        self.nav_history.append(self.state.current_page)
        self._detour_active = True
        self.jump_to_page(nxt, push_history=False)

    def jump_qa_home(self, last_formal: bool = False) -> None:
        target = self.deck.formal_count if last_formal else (self.deck.thank_you_page or self.deck.formal_count)
        self.jump_to_page(target, push_history=True)

    def cycle_index(self) -> None:
        pages = list(self.deck.index_pages) or ([self.deck.master_index_page] if self.deck.master_index_page else [])
        if not pages:
            return
        cur = self.state.current_page
        if cur in pages:
            self.jump_to_page(pages[(pages.index(cur) + 1) % len(pages)], push_history=False)
        else:
            self.jump_to_page(pages[0], push_history=True)

    def _active_sentences(self, sn: SlideNote) -> list[str]:
        if self.right_mode == "slide_qa" and not sn.is_appendix and sn.qa_sentences:
            return sn.qa_sentences
        return sn.sentences

    def step_beat(self, delta: int) -> None:
        sn = self.deck.slides[self.state.current_page]
        sents = self._active_sentences(sn)
        if not sents:
            return
        new_idx = max(0, min(len(sents) - 1, self.beat_idx + delta))
        if new_idx != self.beat_idx:
            self._select_beat(new_idx)

    def _select_beat(self, idx: int) -> None:
        sn = self.deck.slides[self.state.current_page]
        sents = self._active_sentences(sn)
        if not sents:
            return
        self.beat_idx = max(0, min(len(sents) - 1, idx))
        self._beat_enter_elapsed = self.slide_elapsed_sec
        # Align Auto-Beat bias so manual J/K stepping is never overwritten on the next 250ms tick!
        if self.auto_beat and len(sents) > 1:
            target_dur = self._auto_target_dur(sn)
            weights = [max(1, len(s.split())) for s in sents]
            tot_w = sum(weights)
            cum_before = sum(weights[: self.beat_idx]) / tot_w
            desired_t = (cum_before + 0.5 * (weights[self.beat_idx] / tot_w)) * target_dur
            self._auto_beat_bias_sec = desired_t - self.slide_elapsed_sec
            self._auto_held = True
        if self.right_mode == "slide_qa" and self.beat_idx >= 1:
            self._update_question_card_markup()
        self._update_beat_highlight(scroll_into_view=True)

    def _update_slide_pill(self) -> None:
        for c in ("pill-counter", "pill-appendix", "pill-jumpbuf"):
            self.lbl_slide_pill.remove_css_class(c)
        if self.digit_jump_buf:
            try:
                tgt = self.deck.resolve_slide_number(int(self.digit_jump_buf))
                preview = self.deck.format_page_badge(tgt)
            except ValueError:
                preview = "?"
            self.lbl_slide_pill.set_text(f"Go {self.digit_jump_buf} → {preview} ⏎")
            self.lbl_slide_pill.add_css_class("pill-jumpbuf")
            return
        pg = self.state.current_page
        self.lbl_slide_pill.set_text(self.deck.format_page_badge(pg))
        self.lbl_slide_pill.set_tooltip_text(
            "Audience slide number (as printed in the slide footer) · PDF page. Type 37 ⏎ to go to footer slide 37."
        )
        self.lbl_slide_pill.add_css_class("pill-appendix" if pg > self.deck.formal_count else "pill-counter")

    def _short_badge(self, page: int) -> str:
        if page in self.deck.page_to_footer:
            return str(self.deck.page_to_footer[page][0])
        sn = self.deck.slides.get(page)
        if sn is not None and sn.code:
            return sn.code
        return f"p.{page}"

    def _update_alert_banner(self) -> None:
        for c in ("alert-banner-danger", "alert-banner-warn", "alert-banner-info"):
            self.banner_box.remove_css_class(c)
        for b in (self.btn_banner_act1, self.btn_banner_act2, self.btn_banner_act3):
            b.set_visible(False)

        def show(css: str, text: str) -> None:
            self.banner_box.add_css_class(css)
            self.lbl_banner.set_text(text)
            self.lbl_banner.set_tooltip_text(text)
            self.banner_box.set_visible(True)

        if self.state.screen_blank != "none":
            show(
                "alert-banner-danger",
                f"⚠ PROJECTOR {self.state.screen_blank.upper()}ED OUT — the audience sees a {self.state.screen_blank} screen.",
            )
            self._rebind_banner_btn(self.btn_banner_act1, "Resume Projector (B / Esc)", self._clear_blank_screen)
            return

        if self.state.frozen:
            fp, cp = self.state.frozen_page, self.state.current_page
            ft = self.deck.slides[fp].title if fp in self.deck.slides else ""
            ct = self.deck.slides[cp].title if cp in self.deck.slides else ""
            if fp == cp:
                txt = f"❄ PROJECTOR FROZEN on {self.deck.format_page_badge(fp)} · {ft} — your live ink still reaches it."
            else:
                txt = (
                    f"❄ Projector: {self.deck.format_page_badge(fp)} {ft}  │  "
                    f"You (private): {self.deck.format_page_badge(cp)} {ct}"
                )
            show("alert-banner-warn", txt)
            if fp != cp:
                self._rebind_banner_btn(
                    self.btn_banner_act1, f"▶ Push {self._short_badge(cp)} to Projector (Shift+F)", self.push_to_projector, "stage-btn-active"
                )
            self._rebind_banner_btn(self.btn_banner_act2, "Unfreeze (F)", self.toggle_freeze)
            return

        if self._mirrored_cache:
            show(
                "alert-banner-warn",
                f"⚠ PROJECTOR MIRRORED ({', '.join(self._mirrored_cache)}) — the audience sees your speaker console!",
            )
            self._rebind_banner_btn(
                self.btn_banner_act1,
                "Switch to Extended 1.0× Projector",
                lambda: (self.hypr.ensure_extended_projector(), self._schedule_monitor_reconcile(), self._refresh_mirror_cache_async()),
            )
            return

        if self._pending_restore_data is not None:
            d = self._pending_restore_data
            s_pg = max(1, min(self.pdf.total_pages, int(d.get("current_page", 1))))
            s_el = fmt_mmss(float(d.get("elapsed_sec", 0.0)))
            n_ink = len(d.get("strokes") or {})
            ink_str = f", {n_ink} annotated slide(s)" if n_ink else ""
            fp = d.get("pdf_fingerprint")
            changed = " · ⚠ PDF rebuilt since then (ink will not be restored)" if fp and fp != self.deck.pdf_fingerprint else ""
            downtime = max(0.0, time.time() - float(d.get("saved_at_epoch", time.time())))
            show(
                "alert-banner-info",
                f"⚡ Previous session at {self.deck.format_page_badge(s_pg)} ({s_el} elapsed{ink_str}){changed}.",
            )
            self._rebind_banner_btn(self.btn_banner_act1, "Restore (moves projector)", self._accept_restore_banner)
            if d.get("timer_running") and downtime >= 5.0:
                self._rebind_banner_btn(
                    self.btn_banner_act2,
                    f"Restore +downtime ({fmt_mmss(downtime)})",
                    lambda: self._accept_restore_banner(add_downtime=True),
                )
            self._rebind_banner_btn(self.btn_banner_act3, "Dismiss", self._dismiss_restore_banner)
            return

        if self.deck.drift_summary and not self._drift_dismissed:
            show("alert-banner-warn", f"⚠ Notes drift: {self.deck.drift_summary} — regenerate the transcript.")
            self._rebind_banner_btn(self.btn_banner_act1, "Dismiss", self._dismiss_drift_banner)
            return

        self.banner_box.set_visible(False)

    def _rebind_banner_btn(self, btn: Gtk.Button, label: str, cb: Any, css: str = "stage-btn") -> None:
        btn.set_label(label)
        btn._dyn_cb = cb  # type: ignore[attr-defined]
        self._set_btn_state(btn, css != "stage-btn", css if css != "stage-btn" else "stage-btn-active")
        btn.set_visible(True)

    def _accept_restore_banner(self, add_downtime: bool = False) -> None:
        if self._pending_restore_data is not None:
            data = dict(self._pending_restore_data)
            self._pending_restore_data = None
            if add_downtime:
                downtime = max(0.0, time.time() - float(data.get("saved_at_epoch", time.time())))
                data["elapsed_sec"] = float(data.get("elapsed_sec", 0.0)) + downtime
            self._apply_session_dict(data, refresh=True)

    def _dismiss_restore_banner(self) -> None:
        self._pending_restore_data = None
        self._update_alert_banner()

    def _dismiss_drift_banner(self) -> None:
        self._drift_dismissed = True
        self._update_alert_banner()

    def _clear_blank_screen(self) -> None:
        self.state.screen_blank = "none"
        self.state.notify("overlay")
        self._refresh_all_ui()

    def _update_detour_strip(self) -> None:
        pg = self.state.current_page
        in_appx = pg > self.deck.formal_count
        show_ret = bool(self.nav_history) and (in_appx or self._detour_active)
        if not (in_appx or show_ret):
            self.detour_box.set_visible(False)
            self.btn_back.set_label("↩")
            return
        if self.nav_history:
            rp = self.nav_history[-1]
            title = self.deck.slides[rp].title if rp in self.deck.slides else ""
            self.btn_detour_return._lbl.set_text(f"⤺ Return to {self.deck.format_page_badge(rp)} · {title}  [Backspace]")  # type: ignore[attr-defined]
            self.btn_back.set_label(f"↩ {self._short_badge(rp)}")
        else:
            self.btn_back.set_label("↩")
        self.btn_detour_return.set_visible(show_ret)
        ty = self.deck.thank_you_page
        self.btn_detour_home.set_visible(bool(ty) and pg != ty)
        self.btn_detour_index.set_visible(bool(self.deck.index_pages or self.deck.master_index_page))
        if pg in self.deck.index_pages:
            i = self.deck.index_pages.index(pg)
            self.btn_detour_index._lbl.set_text(f"≣ Index {i + 1}/{len(self.deck.index_pages)} → next [I]")  # type: ignore[attr-defined]
        else:
            self.btn_detour_index._lbl.set_text("≣ Index [I]")  # type: ignore[attr-defined]
        self.detour_box.set_visible(True)

    def _update_monitor_status(self) -> None:
        aud_vis = bool(self.audience_win and self.audience_win.get_visible())
        if self.state.frozen:
            dot = "<span foreground='#F59E0B'>❄</span>"
            state = "FROZEN"
        elif aud_vis:
            dot = "<span foreground='#22C55E'>●</span>"
            state = "LIVE"
        else:
            dot = "<span foreground='#64748B'>○</span>"
            state = "STANDBY"
        if len(self.monitors) >= 2 and self.audience_mon and self.speaker_mon:
            where = f"{self.speaker_mon.connector} → {self.audience_mon.connector}"
        elif self.monitors:
            where = f"1 screen ({self.monitors[0].connector})"
        else:
            where = "stage"
        _set_markup(self.lbl_mon_status, f"{dot} {state} · {GLib.markup_escape_text(where)}")

    def _update_next_info(self) -> None:
        pg = self.state.current_page
        frozen = self.state.frozen and self.state.frozen_page != pg
        self.next_stack.set_visible_child_name("audience" if frozen else "next")
        if frozen:
            fp = self.state.frozen_page
            self.lbl_next_caption.set_text(f"AUDIENCE SEES · {self.deck.format_page_badge(fp)}")
            self.lbl_next_title.set_text(self.deck.slides[fp].title if fp in self.deck.slides else "")
        elif pg < self.pdf.total_pages:
            self.lbl_next_caption.set_text(f"NEXT · {self.deck.format_page_badge(pg + 1)}")
            self.lbl_next_title.set_text(self.deck.slides[pg + 1].title)
        else:
            self.lbl_next_caption.set_text("END OF DECK")
            self.lbl_next_title.set_text("")
        self._update_monitor_status()

    def _schedule_refresh(self) -> None:
        if self._refresh_idle_id is None:
            self._refresh_idle_id = GLib.idle_add(self._refresh_idle_cb, priority=GLib.PRIORITY_DEFAULT_IDLE)

    def _refresh_idle_cb(self) -> bool:
        self._refresh_idle_id = None
        self._refresh_all_ui()
        return False

    def _refresh_all_ui(self) -> None:
        if self._refresh_idle_id is not None:
            GLib.source_remove(self._refresh_idle_id)
            self._refresh_idle_id = None
        if self.console_win is None:
            return
        pg = self.state.current_page
        sn = self.deck.slides[pg]

        self._update_slide_pill()
        self._update_alert_banner()
        self._update_detour_strip()
        self.edit_banner.set_visible(self.editing_notes or self.editing_line)
        self.scrubber.current_page = pg
        self.scrubber.dark_mode = self.dark_mode
        self.scrubber.queue_draw()
        self.btn_back.set_sensitive(bool(self.nav_history))
        self._update_next_info()

        self._set_btn_state(self.btn_mode_speech, self.right_mode == "speech", "stage-btn-active")
        self._set_btn_state(self.btn_mode_qa, self.right_mode == "slide_qa", "stage-btn-warn")
        self._set_btn_state(self.btn_mode_bank, self.right_mode == "bank", "stage-btn-active")
        self.btn_mode_qa.set_sensitive(not sn.is_appendix and bool(sn.qa_sentences or sn.qa_question))

        if self.right_mode == "bank":
            n_basic = sum(1 for q in self.deck.qa_bank if q.category == "Basic Concepts")
            self.lbl_part_tag.set_text("SPEAKER-ONLY · PROJECTOR UNCHANGED")
            self.lbl_slide_title.set_text(
                f"Q&A Bank · {len(self.deck.qa_bank)} entries ({n_basic} Basic + {len(self.deck.qa_bank) - n_basic} Deep)"
            )
            self.chips_flow.set_visible(False)
            self._last_chips_key = None
            self.question_card.set_visible(False)
            if not self.editing_notes and not self.editing_line:
                self.notes_stack.set_visible_child_name("bank")
            self._render_bank_detail()
        else:
            clean_stitle = tex_to_plain(sn.title)
            self.lbl_slide_title.set_text(clean_stitle)
            self.lbl_slide_title.set_tooltip_text(clean_stitle)
            self._rebuild_header_chips(pg, sn)

            if self.editing_line:
                active_q = sn.qa_question if self._editing_is_qa else sn.question
                if active_q:
                    self.question_card.set_visible(True)
                    self.lbl_question_prefix.set_text(
                        "EXAMINER QUESTION" if self._editing_is_qa else "COMMITTEE QUESTION"
                    )
                    self._active_question = active_q
                    self._update_question_card_markup()
                else:
                    self._active_question = ""
                    self.question_card.set_visible(False)
                if not self.editing_notes:
                    self.notes_stack.set_visible_child_name("beats")
                self._rebuild_beat_cards(self._editing_lines_working)
                self._update_transition_cue(pg, sn)
            elif self._is_qa_whole_view(sn):
                self._active_question = ""
                self.question_card.set_visible(False)
                if not self.editing_notes:
                    self.notes_stack.set_visible_child_name("qa_whole")
                self._render_qa_whole(pg, sn)
            else:
                sents = sn.sentences
                active_q = sn.question
                if active_q:
                    self.question_card.set_visible(True)
                    self.lbl_question_prefix.set_text("COMMITTEE QUESTION")
                    self._active_question = active_q
                    self._update_question_card_markup()
                else:
                    self._active_question = ""
                    self.question_card.set_visible(False)

                if not self.editing_notes:
                    self.notes_stack.set_visible_child_name("beats")
                self._rebuild_beat_cards(sents)
                self._update_transition_cue(pg, sn)

        ok_audio, _p, reason = self._audio_status()
        self.btn_audio.set_sensitive(ok_audio)
        self.btn_audio.set_tooltip_text(f"Play reference TTS audio · {reason}")

        self._update_toolbar_states()
        self._update_clock_and_pace_labels()
        self._update_telemetry()
        self.state.notify("overlay")
        self._schedule_prefetch()

    def _schedule_prefetch(self) -> None:
        pg = self.state.current_page
        real_sizes: list[tuple[int, int]] = []
        for cv in (self.audience_canvas, self.current_canvas, self.next_canvas):
            if cv is not None:
                sz = cv.target_base_pixel_size()
                if sz is not None and sz not in real_sizes:
                    real_sizes.append(sz)
        if not real_sizes:
            real_sizes = [(1920, 1080), (960, 540)]
        extra: list[int] = []
        if self.nav_history:
            extra.append(self.nav_history[-1])
        extra.extend(self._chip_targets[:8])
        if self.state.frozen:
            extra.append(self.state.frozen_page)
        if self.deck.master_index_page:
            extra.append(self.deck.master_index_page)
        seen: set[int] = set()
        extra = [p for p in extra if p and p != pg and not (p in seen or seen.add(p))]
        self.pdf.schedule_prefetch(pg, real_sizes, extra_pages=extra)

    # ------------------------------ Header chips ------------------------------
    def _link_chip_targets(self, pg: int) -> list[int]:
        idx_set = set(self.deck.index_pages)
        if self.deck.master_index_page:
            idx_set.add(self.deck.master_index_page)
        links = [lk for lk in self.pdf.get_links(pg) if lk.target_page]
        links.sort(key=lambda lk: (round(lk.y0, 3), lk.x0))
        seen: set[int] = set()
        out: list[int] = []
        for lk in links:
            t = int(lk.target_page)
            if t == pg or t in idx_set or t in seen or not (1 <= t <= self.pdf.total_pages):
                continue
            seen.add(t)
            out.append(t)
        if pg > self.deck.formal_count:
            out.sort(key=lambda t: 0 if t <= self.deck.formal_count else 1)
        return out

    def _chip_label(self, target: int) -> str:
        if target <= self.deck.formal_count:
            if target in self.deck.page_to_footer:
                return f"⤺ Slide {self.deck.page_to_footer[target][0]}"
            return f"⤺ p.{target}"
        sn = self.deck.slides.get(target)
        return sn.code if (sn is not None and sn.code) else f"p.{target}"

    def _make_chip(self, label: str, tooltip: str, css: str, on_click: Any) -> Gtk.Widget:
        lbl = Gtk.Label(label=label)
        lbl.set_halign(Gtk.Align.START)
        lbl.add_css_class("chip")
        if css:
            lbl.add_css_class(css)
        lbl.set_tooltip_text(tooltip)
        lbl.set_cursor_from_name("pointer")
        g = Gtk.GestureClick.new()
        g.set_button(1)

        def _rel(gest: Gtk.GestureClick, _n: int, _x: float, _y: float) -> None:
            st = gest.get_current_event_state()
            on_click(bool(st & Gdk.ModifierType.SHIFT_MASK))

        g.connect("released", _rel)
        lbl.add_controller(g)
        return lbl

    def _rebuild_header_chips(self, pg: int, sn: SlideNote) -> None:
        key = (pg, self.right_mode, len(sn.deep_qa_refs))
        if key == self._last_chips_key:
            return
        self._last_chips_key = key
        child = self.chips_flow.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.chips_flow.remove(child)
            child = nxt
        self._chip_targets = self._link_chip_targets(pg)
        for i, t in enumerate(self._chip_targets[:12]):
            tsn = self.deck.slides.get(t)
            css = "chip-back" if t <= self.deck.formal_count else "chip-link"
            tip = (
                f"{self.deck.format_page_badge(t)} · {tsn.title if tsn else ''}\n"
                f"Click = project · Shift+Click = private preview" + (f" · Alt+{i + 1}" if i < 9 else "")
            )
            self.chips_flow.append(
                self._make_chip(
                    self._chip_label(t),
                    tip,
                    css,
                    lambda private, tgt=t: self.jump_private(tgt) if private else self.jump_to_page(tgt, push_history=True),
                )
            )
        for ref in sn.deep_qa_refs[:6]:
            self.chips_flow.append(
                self._make_chip(
                    f"📚 {ref.qid}",
                    f"Open {ref.qid}: {ref.title} in the speaker-only Q&A Bank (projector unchanged)",
                    "",
                    lambda _p, r=ref: self.open_bank_entry(r),
                )
            )
        self.chips_flow.set_visible(self.chips_flow.get_first_child() is not None)

    def activate_chip(self, n: int) -> None:
        if 0 <= n < len(self._chip_targets):
            self.jump_to_page(self._chip_targets[n], push_history=True)

    def _update_question_card_markup(self) -> None:
        q = getattr(self, "_active_question", "")
        if not q or not self.question_card.get_visible():
            return
        q_pt = max(12, min(26, int(round(self._prompter_pt() * 0.66))))
        txt_col = "#F1F5F9" if self.dark_mode else "#0F172A"
        q_mk = tex_to_pango(q, dark_mode=self.dark_mode)
        _set_markup(
            self.lbl_question_text,
            f"<span font_desc='Sans Bold {q_pt}' foreground='{txt_col}'>{q_mk}</span>",
        )
        self.lbl_question_text.set_lines(-1)
        self.lbl_question_text.set_ellipsize(Pango.EllipsizeMode.NONE)

    def _update_transition_cue(self, pg: int, sn: SlideNote) -> None:
        if pg == self.deck.formal_count and self.deck.index_pages:
            txt = "→ End of the formal talk · End = Q&A Home · I = Appendix Index"
        elif pg < self.pdf.total_pages:
            nsn = self.deck.slides[pg + 1]
            qa_hint = "   ·   Q = this slide's Q&A" if (sn.qa_sentences and self.right_mode == "speech") else ""
            txt = f"→ Next ({self._short_badge(pg + 1)}): {tex_to_plain(nsn.title)}{qa_hint}"
        else:
            txt = "→ End of the appendix"
        _set_text(self.lbl_next_cue, txt)

    def _update_telemetry(self) -> None:
        if self.right_mode == "bank":
            return
        pg = self.state.current_page
        sn = self.deck.slides[pg]
        sents = self._active_sentences(sn)
        n = max(1, len(sents))
        words = sum(len(s.split()) for s in sents)
        band = next((lbl for lbl, s, e, _c in self.scrubber.bands if s <= pg <= e), "")
        parts = [band]
        if self.right_mode == "slide_qa" and not sn.is_appendix and sn.qa_sentences:
            parts.append("SLIDE Q&A")
        parts.append(f"{words}w")
        target = self._auto_target_dur(sn)
        if target > 0 and pg <= self.deck.formal_count and not self._is_qa_whole_view(sn):
            left = max(0.0, target - self.slide_elapsed_sec)
            parts.append(f"≈{int(round(left))}s left")
        if self._is_qa_whole_view(sn):
            parts.append(f"Fit {self._last_qa_fit_pt:g}pt")
        else:
            parts.append(f"Beat {min(self.beat_idx + 1, n)}/{n}")
        if self.deck.is_page_drifted(pg):
            parts.append("⚠ notes drift")
        _set_text(self.lbl_part_tag, " · ".join(p for p in parts if p))

    # ------------------------------ Beat rows ------------------------------
    def _rebuild_beat_cards(self, sentences: list[str]) -> None:
        key = (
            self.state.current_page,
            self.right_mode,
            tuple(sentences),
            self.editing_line,
            self._editing_line_idx if self.editing_line else -1,
        )
        if key == self._last_beat_key and self._beat_row_widgets:
            # Same content (font / theme / quota / F5 / hotplug): re-markup in place, keep the scroll.
            self._update_beat_highlight(scroll_into_view=False)
            return
        self._last_beat_key = key

        for row in self._beat_row_widgets:
            self.beats_list_box.remove(row)
        self._beat_row_widgets.clear()
        if not self.editing_line:
            self._line_edit_textview = None

        display_sents = (
            list(sentences)
            if (sentences or self.editing_line)
            else ["(No transcript text for this slide — press E or Ctrl+E to add notes.)"]
        )
        if not display_sents:
            display_sents = [""]

        focus_tv: Gtk.TextView | None = None
        for idx, sent in enumerate(display_sents):
            is_editing_this = self.editing_line and idx == self._editing_line_idx
            row = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6 if is_editing_this else 4)
            row.add_css_class("beat-row")
            inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            num_lbl = Gtk.Label()
            num_lbl.add_css_class("beat-num")
            num_lbl.set_valign(Gtk.Align.START)
            num_lbl.set_xalign(1.0)
            num_lbl.set_width_chars(2)
            inner.append(num_lbl)

            if is_editing_this:
                row.add_css_class("beat-editing")
                frame_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
                frame_box.add_css_class("inline-line-frame")
                frame_box.set_hexpand(True)
                tv = Gtk.TextView()
                tv.add_css_class("inline-line-editor")
                tv.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
                tv.set_hexpand(True)
                tv.set_top_margin(6)
                tv.set_bottom_margin(6)
                tv.set_left_margin(8)
                tv.set_right_margin(8)
                tbuf = tv.get_buffer()
                tbuf.set_text(sent)
                tbuf.place_cursor(tbuf.get_end_iter())
                frame_box.append(tv)
                inner.append(frame_box)
                row.append(inner)

                act_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
                act_bar.set_margin_start(36)
                act_bar.append(
                    self._make_btn(
                        "💾 Save (Enter)",
                        "Save this rehearsal line directly to transcript (Enter or Ctrl+S)",
                        self._save_line_edit,
                        "stage-btn-active",
                    )
                )
                act_bar.append(
                    self._make_btn(
                        "+ Line Below",
                        "Save current text and insert a new rehearsal line below (Ctrl+Enter)",
                        self._save_line_edit_and_insert_below,
                    )
                )
                btn_del = self._make_btn(
                    "🗑 Delete",
                    "Delete this rehearsal line and save",
                    self._delete_line_edit,
                    "stage-btn-danger",
                )
                btn_del.set_sensitive(len(display_sents) > 1 or self._line_edit_is_new_insert)
                act_bar.append(btn_del)
                act_bar.append(self._make_btn("Esc", "Cancel line edit (Esc)", self._cancel_line_edit))
                sp_inline = Gtk.Box()
                sp_inline.set_hexpand(True)
                act_bar.append(sp_inline)
                lbl_wc = Gtk.Label(label=f"{len(sent.split())}w · 1 line = 1 ↓ beat")
                lbl_wc.add_css_class("panel-caption")
                tbuf.connect(
                    "changed",
                    lambda b, lw=lbl_wc: lw.set_text(
                        f"{len(b.get_text(b.get_start_iter(), b.get_end_iter(), False).split())}w · 1 line = 1 ↓ beat"
                    ),
                )
                act_bar.append(lbl_wc)
                row.append(act_bar)

                row._is_line_editor = True  # type: ignore[attr-defined]
                row._num_lbl = num_lbl  # type: ignore[attr-defined]
                row._pb = None  # type: ignore[attr-defined]
                row._sent_text = sent  # type: ignore[attr-defined]
                self._line_edit_textview = tv
                focus_tv = tv
            else:
                body_lbl = Gtk.Label()
                body_lbl.set_xalign(0.0)
                body_lbl.set_hexpand(True)
                body_lbl.set_wrap(True)
                body_lbl.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
                body_lbl.set_width_chars(1)
                body_lbl.set_max_width_chars(1)
                inner.append(body_lbl)
                row.append(inner)
                pb = Gtk.ProgressBar()
                pb.add_css_class("beat-progress")
                pb.set_visible(False)
                pb.set_margin_start(36)
                row.append(pb)
                row._is_line_editor = False  # type: ignore[attr-defined]
                row._body_lbl = body_lbl  # type: ignore[attr-defined]
                row._num_lbl = num_lbl  # type: ignore[attr-defined]
                row._pb = pb  # type: ignore[attr-defined]
                row._sent_text = sent  # type: ignore[attr-defined]

                click = Gtk.GestureClick.new()
                click.set_button(1)

                def _on_row_released(_g: Gtk.GestureClick, n_press: int, _x: float, _y: float, b_i: int = idx) -> None:
                    if n_press >= 2:
                        if self.editing_line and b_i != self._editing_line_idx:
                            self._save_line_edit()
                        self.start_line_edit(b_i)
                    elif not self.editing_line:
                        self._select_beat(b_i)

                click.connect("released", _on_row_released)
                row.add_controller(click)

            self.beats_list_box.insert_child_after(row, self._beat_row_widgets[-1] if self._beat_row_widgets else None)
            self._beat_row_widgets.append(row)

        self._cancel_scroll_anim()
        adj = self.notes_scroll.get_vadjustment()
        if adj is not None and not self.editing_line:
            adj.set_value(0.0)
        self._update_beat_highlight(scroll_into_view=(self.beat_idx > 0 or self.editing_line), animate=False)
        if focus_tv is not None:
            focus_tv.grab_focus()
            GLib.idle_add(
                lambda t=focus_tv: (
                    t.grab_focus() if (self.editing_line and self._line_edit_textview is t) else None,
                    False,
                )[1]
            )

    def _update_beat_highlight(self, scroll_into_view: bool = False, animate: bool = True) -> None:
        pt = self._prompter_pt()
        self._last_fit_pt = pt
        num_pt = max(10, int(round(pt * 0.6)))
        dark = self.dark_mode
        act_col = "#FFFFFF" if dark else "#0F172A"
        nxt_col = "#E2E8F0" if dark else "#1E293B"
        later_col = "#CBD5E1" if dark else "#334155"
        past_col = "#94A3B8" if dark else "#64748B"
        amber = "#F59E0B" if dark else "#B45309"
        teal = "#2DD4BF" if dark else "#0F766E"
        muted = "#64748B"

        for i, row in enumerate(self._beat_row_widgets):
            if getattr(row, "_is_line_editor", False):
                _set_markup(
                    row._num_lbl,  # type: ignore[attr-defined]
                    f"<span font_desc='Sans Bold {num_pt}' foreground='{amber}'>✎{i + 1}</span>",
                )
                continue
            for c in ("beat-active", "beat-past", "beat-next"):
                row.remove_css_class(c)
            if i == self.beat_idx:
                row.add_css_class("beat-active")
                col, weight, ncol, ntxt = act_col, " weight='600'", amber, f"{i + 1}"
            elif i < self.beat_idx:
                row.add_css_class("beat-past")
                col, weight, ncol, ntxt = past_col, "", muted, f"{i + 1}"
            elif i == self.beat_idx + 1:
                row.add_css_class("beat-next")
                col, weight, ncol, ntxt = nxt_col, "", teal, f"▸{i + 1}"
            else:
                col, weight, ncol, ntxt = later_col, "", muted, f"{i + 1}"
            esc = tex_to_pango(getattr(row, "_sent_text", ""), dark_mode=dark)
            _set_markup(
                row._body_lbl,  # type: ignore[attr-defined]
                f"<span font_desc='Sans {pt}' line_height='1.28' foreground='{col}'{weight}>{esc}</span>",
            )
            _set_markup(
                row._num_lbl,  # type: ignore[attr-defined]
                f"<span font_desc='Sans Bold {num_pt}' foreground='{ncol}' rise='{int(num_pt * 0.25 * 1024)}'>{ntxt}</span>",
            )
            row._pb.set_visible(i == self.beat_idx and self.timer_running)  # type: ignore[attr-defined]

        self._update_beat_progress()
        self._update_telemetry()
        self._update_auto_chip()
        if scroll_into_view and 0 <= self.beat_idx < len(self._beat_row_widgets):
            self._scroll_to_active_beat(animate=animate)

    def _beat_timing(self) -> tuple[float, float]:
        """(seconds spent on the active beat, planned seconds for it) using the word-weight model."""
        sn = self.deck.slides[self.state.current_page]
        sents = self._active_sentences(sn)
        if not sents or not (0 <= self.beat_idx < len(sents)):
            return (0.0, 0.0)
        weights = [max(1, len(s.split())) for s in sents]
        dur = self._auto_target_dur(sn) * weights[self.beat_idx] / sum(weights)
        return (max(0.0, self.slide_elapsed_sec - self._beat_enter_elapsed), dur)

    def _update_beat_progress(self) -> None:
        if not (0 <= self.beat_idx < len(self._beat_row_widgets)):
            return
        pb: Gtk.ProgressBar | None = getattr(self._beat_row_widgets[self.beat_idx], "_pb", None)
        if pb is None:
            return
        if not self.timer_running:
            pb.set_visible(False)
            return
        pb.set_visible(True)
        spent, dur = self._beat_timing()
        frac = spent / dur if dur > 0.5 else 0.0
        pb.set_fraction(max(0.0, min(1.0, frac)))
        want = "bp-over" if frac > 1.5 else ("bp-warn" if frac > 1.0 else "")
        for c in ("bp-warn", "bp-over"):
            if c != want:
                pb.remove_css_class(c)
        if want:
            pb.add_css_class(want)

    def _cancel_scroll_anim(self) -> None:
        if self._scroll_anim_id is not None:
            try:
                self.notes_scroll.remove_tick_callback(self._scroll_anim_id)
            except Exception:
                pass
            self._scroll_anim_id = None
        if self._scroll_job_id is not None:
            try:
                GLib.source_remove(self._scroll_job_id)
            except Exception:
                pass
            self._scroll_job_id = None

    def _active_beat_scroll_target(self) -> float | None:
        if not (0 <= self.beat_idx < len(self._beat_row_widgets)):
            return None
        row = self._beat_row_widgets[self.beat_idx]
        ok, b = row.compute_bounds(self.beats_list_box)
        adj = self.notes_scroll.get_vadjustment()
        if not ok or adj is None or b.size.height < 1.0:
            return None
        page = adj.get_page_size()
        if page < 10.0:
            return None
        win = self.console_win
        vp_top = 0.0
        win_h = float(win.get_height()) if win is not None else page
        if win is not None:
            okp, pt = self.notes_scroll.compute_point(win, Graphene.Point().init(0.0, 0.0))
            if okp:
                vp_top = pt.y
        eye = 0.30 * win_h - vp_top  # eye-line at 30 % of the window height
        eye = max(0.12 * page, min(eye, 0.55 * page))
        desired = b.origin.y - eye
        max_v = max(0.0, adj.get_upper() - page)
        if desired > max_v + 2.0 and getattr(self, "_scroll_clamp_retries", 0) < 8:
            # Tail spacer / new rows not laid out yet (upper is stale): retry shortly.
            self._scroll_clamp_retries = getattr(self, "_scroll_clamp_retries", 0) + 1
            return None
        self._scroll_clamp_retries = 0
        return max(0.0, min(desired, max_v))

    def _scroll_to_active_beat(self, animate: bool = True) -> None:
        self._cancel_scroll_anim()
        self._scroll_clamp_retries = 0
        tries = {"n": 0}

        def _job() -> bool:
            target = self._active_beat_scroll_target()
            if target is None:
                tries["n"] += 1
                if tries["n"] < 16:
                    return True
                self._scroll_job_id = None
                return False
            self._scroll_job_id = None
            self._animate_scroll_to(target, animate)
            return False

        self._scroll_job_id = GLib.timeout_add(35, _job)

    def _animate_scroll_to(self, target: float, animate: bool = True) -> None:
        adj = self.notes_scroll.get_vadjustment()
        if adj is None:
            return
        start = adj.get_value()
        if not animate or abs(target - start) < 1.0 or not self.notes_scroll.get_mapped():
            adj.set_value(target)
            return
        t0: dict[str, float | None] = {"t": None}

        def _tick(_w: Gtk.Widget, clock: Gdk.FrameClock) -> bool:
            now = clock.get_frame_time() / 1e6
            if t0["t"] is None:
                t0["t"] = now
            p = min(1.0, (now - float(t0["t"])) / 0.20)
            e = 1.0 - (1.0 - p) ** 3
            adj.set_value(start + (target - start) * e)
            if p >= 1.0:
                self._scroll_anim_id = None
                return False
            return True

        self._scroll_anim_id = self.notes_scroll.add_tick_callback(_tick)
        my_id = self._scroll_anim_id

        def _fallback() -> bool:
            # If the frame clock stalls (occluded window / headless), land on the target anyway.
            if self._scroll_anim_id == my_id and my_id is not None and abs(adj.get_value() - target) > 1.0:
                self._cancel_scroll_anim()
                adj.set_value(target)
            return False

        GLib.timeout_add(320, _fallback)

    # -------------------------------------------------------------------------
    # Tools, Rehearsal Audio, Timers, Checkpointing & Monitor Routing
    # -------------------------------------------------------------------------
    def _toast(self, msg: str, secs: float = 2.6) -> None:
        if not hasattr(self, "lbl_toast"):
            return
        self.lbl_toast.set_text(msg)
        self.lbl_toast.set_visible(True)
        if self._toast_hide_id is not None:
            GLib.source_remove(self._toast_hide_id)

        def _hide() -> bool:
            self._toast_hide_id = None
            self.lbl_toast.set_visible(False)
            return False

        self._toast_hide_id = GLib.timeout_add(int(secs * 1000), _hide)

    def _set_btn_state(self, btn: Gtk.Button, active: bool, active_cls: str = "stage-btn-active") -> None:
        for c in ("stage-btn", "stage-btn-active", "stage-btn-warn", "stage-btn-danger"):
            btn.remove_css_class(c)
        btn.add_css_class(active_cls if active else "stage-btn")

    def _update_auto_chip(self) -> None:
        if not hasattr(self, "btn_auto_chip"):
            return
        for c in ("auto-off", "auto-on", "auto-held"):
            self.btn_auto_chip.remove_css_class(c)
        if not self.auto_beat:
            label, css = "OFF", "auto-off"
        elif self._auto_held or self._auto_parked():
            label, css = "HELD", "auto-held"
        else:
            label, css = "AUTO", "auto-on"
        self.btn_auto_chip.add_css_class(css)
        if self.btn_auto_chip.get_label() != label:
            self.btn_auto_chip.set_label(label)

    def _auto_parked(self) -> bool:
        sn = self.deck.slides[self.state.current_page]
        tgt = self._auto_target_dur(sn)
        return tgt > 0 and (self.slide_elapsed_sec + self._auto_beat_bias_sec) > 1.5 * tgt

    def _update_toolbar_states(self) -> None:
        tool = self.state.tool
        self._set_btn_state(self.btn_laser, tool == "laser", "stage-btn-danger")
        self._set_btn_state(self.btn_spot, tool == "spotlight" or self.state.spotlight_rect is not None, "stage-btn-warn")
        self._set_btn_state(self.btn_pen, tool == "pen", "stage-btn-active")
        if tool == "highlighter":
            cname = self.state.hl_color_name
        else:
            cname = PEN_PALETTE[self.state.pen_color_idx % len(PEN_PALETTE)][0]
        self.btn_pen_color.set_label(f"🎨 {cname}")
        self._set_btn_state(self.btn_hl, tool == "highlighter", "stage-btn-warn")
        self._set_btn_state(self.btn_arrow, bool(self.state.arrow_mode), "stage-btn-active")
        self._set_btn_state(self.btn_zoom, tool == "zoom" or self.state.zoom > 1.01, "stage-btn-active")
        self._set_btn_state(self.btn_freeze, self.state.frozen, "stage-btn-warn")
        self._set_btn_state(self.btn_black, self.state.screen_blank != "none", "stage-btn-danger")
        self._set_btn_state(self.btn_edit_note, self.editing_notes, "stage-btn-warn")
        if hasattr(self, "btn_bar_edit_line"):
            self._set_btn_state(self.btn_bar_edit_line, self.editing_line, "stage-btn-warn")
            self._set_btn_state(self.btn_bar_edit_all, self.editing_notes, "stage-btn-warn")
        if hasattr(self, "btn_hdr_edit_line"):
            for btn_p, is_act in (
                (self.btn_hdr_edit_line, self.editing_line),
                (self.btn_hdr_edit_all, self.editing_notes),
            ):
                btn_p.remove_css_class("edit-pill")
                btn_p.remove_css_class("edit-pill-active")
                btn_p.add_css_class("edit-pill-active" if is_act else "edit-pill")
        for mode, b in self.btn_layout.items():
            self._set_btn_state(b, mode == self.layout_mode, "stage-btn-active")
        self._set_btn_state(self.btn_left_col, self._left_collapsed, "stage-btn-warn")
        aud_vis = bool(self.audience_win and self.audience_win.get_visible())
        self._set_btn_state(self.btn_aud, aud_vis, "stage-btn-active")
        playing = self._audio_proc is not None and self._audio_proc.poll() is None
        self._set_btn_state(self.btn_audio, playing, "stage-btn-warn")
        if playing:
            self.btn_audio.set_label(f"⏹ Stop Rehearsal Audio ♪ {fmt_mmss(time.monotonic() - self._audio_start_ts)} (Alt+A)")
        else:
            self.btn_audio.set_label("🔊 Play Rehearsal Slide Audio (Alt+A)")
        self.btn_unlock_audio.set_label(
            f"🔓 Allow Audio on Dual-Screen Stage: {'ON' if self.audio_unlocked_on_live_stage else 'OFF'}"
        )
        self._set_btn_state(self.btn_autobeat, self.auto_beat, "stage-btn-active")
        self.btn_autobeat.set_label(f"Auto-Pace Highlight: {'ON' if self.auto_beat else 'OFF'} (M)")
        self._set_btn_state(self.btn_timer, self.timer_running, "stage-btn-active")
        self._update_timer_quota_labels()
        self.btn_undo_timer.set_sensitive(self._undo_elapsed_sec is not None)
        self._update_auto_chip()

    def _clear_ink_and_save(self) -> None:
        if self.state.clear_page_ink():
            self._save_checkpoint_soon()

    def cycle_pen_color(self) -> None:
        self.state.cycle_pen_color()
        self.pen_color_idx = self.state.pen_color_idx
        self._update_toolbar_states()

    def toggle_arrow_mode(self) -> None:
        on = self.state.toggle_arrow_mode()
        self._update_toolbar_states()
        self._toast(f"Arrowheads {'ON' if on else 'OFF'} (A)", 1.4)

    def _toggle_live_audio_lock(self) -> None:
        self.audio_unlocked_on_live_stage = not self.audio_unlocked_on_live_stage
        self._update_toolbar_states()

    def _audio_status(self) -> tuple[bool, Path | None, str]:
        pg = self.state.current_page
        sn = self.deck.slides[pg]
        if self.right_mode == "bank":
            e = self.selected_bank_entry
            if e and e.audio_path and Path(e.audio_path).is_file():
                return (True, Path(e.audio_path), f"Q&A bank audio {Path(e.audio_path).name}")
            return (False, None, "no audio for this bank entry")
        if self.right_mode == "slide_qa" and sn.qa_audio_path:
            p = Path(sn.qa_audio_path)
            return (p.is_file(), p if p.is_file() else None, f"slide Q&A audio {p.name}" if p.is_file() else "missing")
        try:
            ok, path, reason = self.deck.is_slide_audio_usable(pg)
        except Exception as exc:  # pragma: no cover - defensive
            return (False, None, f"audio check failed: {exc}")
        return (bool(ok and path is not None), path if ok else None, reason)

    def _resolve_current_audio_path(self) -> Path | None:
        ok, path, _reason = self._audio_status()
        return path if ok else None

    def _stop_rehearsal_audio(self) -> None:
        proc = self._audio_proc
        self._audio_proc = None
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=0.25)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    try:
                        proc.wait(timeout=0.1)
                    except Exception:
                        pass
            else:
                try:
                    proc.wait(timeout=0.05)
                except Exception:
                    pass

    def toggle_rehearsal_audio(self) -> None:
        if self._audio_proc is not None and self._audio_proc.poll() is None:
            self._stop_rehearsal_audio()
            self._update_toolbar_states()
            return

        # Live podium safety lock: prevent accidental TTS playback over auditorium HDMI speakers!
        if len(self.monitors) >= 2 and not self.rehearsal_windowed and not self.audio_unlocked_on_live_stage:
            self._toast("🔒 Rehearsal audio is locked on the dual-screen stage (unlock in ⚙).")
            return

        ok, mp3_path, reason = self._audio_status()
        if not ok or mp3_path is None:
            self._toast(f"♪ No usable audio for {self.deck.format_page_badge(self.state.current_page)}: {reason}")
            return

        # `slide_XXX.mp3` are 1.3x renders scaled to the quota; Q&A / basic MP3s are 1.0x renders.
        if mp3_path.parent.name == "slides":
            spd = self.deck.audio_playback_speed(self.quota_mode)
        else:
            spd = QA_AUDIO_SPEED

        mpv_bin = shutil.which("mpv")
        ffplay_bin = shutil.which("ffplay")
        if mpv_bin:
            cmd = [mpv_bin, "--no-video", "--really-quiet", f"--speed={spd:.2f}", str(mp3_path)]
        elif ffplay_bin:
            cmd = [ffplay_bin, "-nodisp", "-autoexit", "-loglevel", "quiet", "-af", f"atempo={spd:.2f}", str(mp3_path)]
        else:
            self._toast("♪ Neither mpv nor ffplay is installed.")
            return
        try:
            self._audio_proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
                preexec_fn=_pdeathsig_preexec,
            )
            self._audio_start_ts = time.monotonic()
        except OSError as exc:
            self._toast(f"♪ Audio failed to start: {exc}")
            return
        self._update_toolbar_states()

    def set_tool(self, tool_name: str) -> None:
        self.state.tool = "pointer" if self.state.tool == tool_name else tool_name
        if self.state.tool not in ("laser", "spotlight"):
            self.state.laser_pos = None
        if self.state.tool != "spotlight":
            self.state.spotlight_rect = None
        self._update_toolbar_states()
        self.state.notify("overlay")

    def toggle_zoom_tool(self) -> None:
        if self.state.tool == "zoom":
            self.state.tool = "pointer"
            self.reset_zoom()
        else:
            self.state.tool = "zoom"
            if self.state.zoom <= 1.01 and self.current_canvas is not None:
                self.current_canvas.zoom_at_pointer(1.8)
            self.state.notify("overlay")
        self._update_toolbar_states()

    def zoom_at_pointer(self) -> None:
        if self.current_canvas is not None:
            self.current_canvas.zoom_at_pointer()
        self._update_toolbar_states()

    def reset_zoom(self) -> None:
        if self.current_canvas is not None:
            self.current_canvas.reset_zoom()
        else:
            self.state.reset_zoom(self.pdf)
        self._update_toolbar_states()

    def toggle_freeze(self) -> None:
        self.state.set_frozen(not self.state.frozen)
        self._after_freeze_change()

    def push_to_projector(self) -> None:
        """Freeze → private preview → push: project the current slide and STAY frozen."""
        if not self.state.frozen:
            self.state.set_frozen(True)
            self._toast("❄ Projector frozen — browse privately, Shift+F pushes, F unfreezes.")
        elif self.state.push_current_to_audience():
            self._toast(f"▶ Projector now shows {self.deck.format_page_badge(self.state.current_page)} (still frozen)")
        self._after_freeze_change()

    def _after_freeze_change(self) -> None:
        self._update_alert_banner()
        self._update_toolbar_states()
        self._update_next_info()
        self._schedule_prefetch()

    def toggle_blackout(self) -> None:
        self.state.screen_blank = "none" if self.state.screen_blank == "black" else "black"
        self._update_alert_banner()
        self._update_toolbar_states()
        self.state.notify("overlay")

    def toggle_whiteout(self) -> None:
        self.state.screen_blank = "none" if self.state.screen_blank == "white" else "white"
        self._update_alert_banner()
        self._update_toolbar_states()
        self.state.notify("overlay")

    def ensure_audience_live(self) -> None:
        """Clicker-safe `F5` / `Shift+F5`: ALWAYS ensures Audience Stage is live (NEVER hides!)."""
        self._user_hid_audience = False
        self._pick_monitors()
        if len(self.monitors) < 2:
            self._single_screen_stage_forced = True

        if self.audience_win is None:
            self._build_audience_window()
        else:
            self.audience_win.set_visible(True)
            if len(self.monitors) >= 2 and not self.rehearsal_windowed and self.audience_mon is not None:
                self.audience_win.fullscreen_on_monitor(self.audience_mon.gdk_monitor)
                if self._hypr_on():
                    self.hypr.move_audience_to_monitor(self.audience_mon.connector, fullscreen=True)
            else:
                self.audience_win.present()
        self._last_applied_layout = self._layout_key()
        if self.console_win is not None:
            self.console_win.present()
        self._refresh_inhibit_locks()
        self._refresh_all_ui()

    def toggle_audience_window(self, explicit_toggle: bool = False) -> None:
        if not explicit_toggle:
            self.ensure_audience_live()
            return
        self.monitors = list_gdk_monitors()
        if self.audience_win is None or not self.audience_win.get_visible():
            self.ensure_audience_live()
        else:
            self._user_hid_audience = True
            self._single_screen_stage_forced = False
            self.audience_win.set_visible(False)
            self._last_applied_layout = self._layout_key()
            self._refresh_inhibit_locks()
            self._refresh_all_ui()

    def swap_monitors(self) -> None:
        self.monitors = list_gdk_monitors()
        if len(self.monitors) < 2:
            if self.audience_win is not None:
                if self.audience_win.is_fullscreen():
                    self.audience_win.unfullscreen()
                else:
                    self._single_screen_stage_forced = True
                    self.audience_win.set_visible(True)
                    self.audience_win.fullscreen()
            self._refresh_all_ui()
            return
        self.monitors_swapped = not self.monitors_swapped
        self._reconcile_monitors()

    def adjust_font(self, delta: int) -> None:
        self.font_offset_pt = max(-16, min(20, self.font_offset_pt + int(delta)))
        self._restyle_beats_if_font_changed(force=True)
        self._toast(f"Teleprompter {self._prompter_pt()} pt (offset {self.font_offset_pt:+d}; Ctrl+0 = auto)", 1.4)
        self._save_checkpoint_soon()

    def reset_font_offset(self) -> None:
        self.font_offset_pt = 0
        self._restyle_beats_if_font_changed(force=True)
        self._toast(f"Teleprompter auto-fit {self._prompter_pt()} pt", 1.4)

    def toggle_theme(self) -> None:
        self.dark_mode = not self.dark_mode
        self._apply_notes_theme_classes()
        self._populate_qa_bank_list()
        self._refresh_all_ui()

    def toggle_auto_beat(self) -> None:
        self.auto_beat = not self.auto_beat
        self._auto_beat_bias_sec = 0.0
        self._auto_held = False
        if self.auto_beat and self.beat_idx > 0:
            self._select_beat(self.beat_idx)  # re-bias so the highlight starts where you are
            self._auto_held = False
        self._update_toolbar_states()

    def toggle_timer(self) -> None:
        self.timer_running = not self.timer_running
        self._last_tick_ts = time.monotonic()
        if self.timer_running and self._pending_restore_data is not None:
            self._pending_restore_data = None
            self._update_alert_banner()
        self._update_toolbar_states()
        self._save_checkpoint_now()

    def nudge_timer(self, delta_sec: float) -> None:
        self.elapsed_sec = max(0.0, self.elapsed_sec + delta_sec)
        self._update_clock_and_pace_labels()
        self._save_checkpoint_now()

    def reset_timer(self) -> None:
        if self.elapsed_sec >= 5.0:
            self._undo_elapsed_sec = self.elapsed_sec
        self.elapsed_sec = 0.0
        self.slide_elapsed_sec = 0.0
        self.talk_end_sec = None
        self.answer_start_sec = 0.0
        self._auto_beat_bias_sec = 0.0
        self._beat_enter_elapsed = 0.0
        self.slide_enter_ts = time.monotonic()
        self._last_tick_ts = time.monotonic()
        self._update_toolbar_states()
        self._update_clock_and_pace_labels()
        self._save_checkpoint_now()

    def undo_reset_timer(self) -> None:
        if self._undo_elapsed_sec is not None:
            self.elapsed_sec = self._undo_elapsed_sec
            self._undo_elapsed_sec = None
            self._update_toolbar_states()
            self._update_clock_and_pace_labels()
            self._save_checkpoint_now()

    def reset_answer_timer(self) -> None:
        self.answer_start_sec = self.elapsed_sec
        self.slide_elapsed_sec = 0.0
        self._beat_enter_elapsed = 0.0
        self._update_clock_and_pace_labels()
        self._toast("⏱ Answer timer restarted (R)", 1.2)

    def cycle_quota_mode(self) -> None:
        idx = QUOTA_ORDER.index(self.quota_mode) if self.quota_mode in QUOTA_ORDER else 0
        self.quota_mode = QUOTA_ORDER[(idx + 1) % len(QUOTA_ORDER)]
        self._refresh_all_ui()
        self._save_checkpoint_soon()

    def _current_slide_target_dur(self, sn: SlideNote) -> float:
        if self.right_mode == "slide_qa" and not sn.is_appendix and sn.qa_dur_15x_s > 1.0:
            return sn.qa_dur_15x_s
        _, _, target_dur = self.deck.quota_window(sn.page, self.quota_mode)
        if target_dur <= 1.0:
            sents = self._active_sentences(sn)
            words = sum(len(s.split()) for s in sents)
            target_dur = max(8.0, words / 2.67)
        return target_dur

    def _auto_target_dur(self, sn: SlideNote) -> float:
        """Planned slide duration, adapted to the presenter's rolling words/s (clamped 0.7–1.4× plan rate)."""
        base = self._current_slide_target_dur(sn)
        if self.right_mode == "slide_qa" or len(self._pace_history) < 2:
            return base
        words = sum(len(s.split()) for s in self._active_sentences(sn))
        tw = sum(w for w, _s in self._pace_history)
        ts = sum(s for _w, s in self._pace_history)
        if words <= 0 or ts <= 1.0 or base <= 0.5:
            return base
        plan_wps = words / base
        wps = max(0.7 * plan_wps, min(1.4 * plan_wps, tw / ts))
        return words / wps

    def _on_timer_tick(self) -> bool:
        now = time.monotonic()
        dt = now - self._last_tick_ts
        self._last_tick_ts = now
        if self.timer_running:
            self.elapsed_sec += dt
            self.slide_elapsed_sec += dt
            if (
                self.auto_beat
                and not self.editing_line
                and not self.editing_notes
                and self.right_mode in ("speech", "slide_qa")
            ):
                self._sync_auto_beat(self.slide_elapsed_sec + self._auto_beat_bias_sec)
            if (now - self._last_checkpoint_ts) >= 5.0:
                self._save_checkpoint_now()
            self._update_beat_progress()
            self._update_telemetry()
            self._update_auto_chip()
        if self._audio_proc is not None:
            if self._audio_proc.poll() is not None:
                self._stop_rehearsal_audio()
            self._update_toolbar_states()
        self._update_clock_and_pace_labels()
        return True

    def _sync_auto_beat(self, effective_slide_elapsed: float) -> None:
        sn = self.deck.slides[self.state.current_page]
        sents = self._active_sentences(sn)
        if len(sents) <= 1:
            return
        target_dur = self._auto_target_dur(sn)
        weights = [max(1, len(s.split())) for s in sents]
        tot_w = sum(weights)
        frac = min(0.999, max(0.0, effective_slide_elapsed / max(0.5, target_dur)))
        cum = 0.0
        for idx, w in enumerate(weights):
            cum += w / tot_w
            if frac <= cum:
                if idx != self.beat_idx:
                    self.beat_idx = idx
                    self._beat_enter_elapsed = self.slide_elapsed_sec
                    self._auto_held = False
                    if self.right_mode == "slide_qa":
                        self._update_question_card_markup()
                    self._update_beat_highlight(scroll_into_view=True)
                break

    def _pace_state(self) -> dict[str, Any]:
        pg = self.state.current_page
        f = self.deck.formal_count
        plan_total = self.deck.quota_window(f, self.quota_mode)[1]
        if pg <= f:
            t0, _t1, dur = self.deck.quota_window(pg, self.quota_mode)
            target_now = t0 + min(self.slide_elapsed_sec, max(0.0, dur))
        else:
            target_now = plan_total
        delta = self.elapsed_sec - target_now
        finish = self.elapsed_sec + max(0.0, plan_total - target_now)
        return {"delta": delta, "finish": finish, "plan_total": plan_total, "target_now": target_now}

    def _update_clock_and_pace_labels(self) -> None:
        if not hasattr(self, "lbl_wall_clock"):
            return
        _set_text(self.lbl_wall_clock, datetime.now().strftime("%H:%M"))
        _set_text(self.lbl_elapsed, fmt_mmss(self.elapsed_sec))
        _set_text(self.lbl_big_elapsed, fmt_mmss(self.elapsed_sec))

        pg = self.state.current_page
        sn = self.deck.slides[pg]
        f = self.deck.formal_count
        _t0, _t1, s_dur = self.deck.quota_window(pg, self.quota_mode)
        in_slide_qa = self.right_mode == "slide_qa" and not sn.is_appendix and sn.qa_dur_15x_s > 0
        if in_slide_qa:
            s_dur = sn.qa_dur_15x_s
        slide_txt = f"{fmt_mmss(self.slide_elapsed_sec)}/{fmt_mmss(s_dur)}" if s_dur > 0 else fmt_mmss(self.slide_elapsed_sec)
        _set_text(self.lbl_slide_timer, slide_txt)

        ps = self._pace_state()
        delta, finish, plan_total = ps["delta"], ps["finish"], ps["plan_total"]
        qa_phase = self.talk_end_sec is not None or pg > f
        started = self.timer_running or self.elapsed_sec >= 0.5

        def cls_for(abs_s: float, good: float, warn: float) -> str:
            return "pace-good" if abs_s <= good else ("pace-warn" if abs_s <= warn else "pace-over")

        if not started:
            badge, badge_cls = f"{self.deck.quota_display_label(self.quota_mode)} · ready", "pace-good"
            pace_markup = "<span foreground='#94A3B8'>Ready · timer starts on the first advance</span>"
        elif qa_phase or in_slide_qa:
            ans = (
                self.slide_elapsed_sec
                if (in_slide_qa or (pg > f and self.right_mode != "bank"))
                else max(0.0, self.elapsed_sec - self.answer_start_sec)
            )
            badge = f"Answer {fmt_mmss(ans)}/01:15"
            badge_cls = cls_for(ans, 65, 95)
            col = {"pace-good": "#34D399", "pace-warn": "#FBBF24", "pace-over": "#F87171"}[badge_cls]
            pace_markup = f"<span foreground='{col}'>Answer {fmt_mmss(ans)} / 01:15</span>"
        else:
            badge_cls = cls_for(abs(delta), 30, 90)
            word = "on pace" if abs(delta) <= 30 else ("behind" if delta > 0 else "rushing")
            badge = f"Δ {fmt_delta(delta)}" if getattr(self, "_pace_short", False) else f"Δ {fmt_delta(delta)} · Fin {fmt_mmss(finish)}"
            col = {"pace-good": "#34D399", "pace-warn": "#FBBF24", "pace-over": "#F87171"}[badge_cls]
            pace_markup = f"<span foreground='{col}'>Δ {fmt_delta(delta)} {word}</span>"
        for c in ("pace-good", "pace-warn", "pace-over"):
            if c != badge_cls:
                self.lbl_pace_badge.remove_css_class(c)
        self.lbl_pace_badge.add_css_class(badge_cls)
        _set_text(self.lbl_pace_badge, badge)
        _set_markup(self.lbl_big_pace, pace_markup)

        left_limit = TALK_LIMIT_S - self.elapsed_sec
        lim_txt = f"⏱ {fmt_mmss(max(0.0, left_limit))} to 45:00" if left_limit > 0 else f"⏱ {fmt_mmss(-left_limit)} OVER 45:00"
        if qa_phase:
            fin_txt = lim_txt
        else:
            fin_txt = f"Finish ≈ {fmt_mmss(finish)} · plan {fmt_mmss(plan_total)} · {lim_txt}"
        _set_text(self.lbl_finish, fin_txt)

        if pg <= f:
            self.slide_level.set_value(max(0.0, min(1.0, pg / max(1, f))))
            prog = f"Slide {self._short_badge(pg)} of {self.deck.page_to_footer.get(pg, (pg, f))[1]} · this slide {slide_txt}"
        else:
            self.slide_level.set_value(1.0)
            prog = f"Appendix {self.deck.format_page_badge(pg)} · on slide {fmt_mmss(self.slide_elapsed_sec)}"
        _set_text(self.lbl_progress, prog)
        if self.talk_end_sec is not None:
            _set_text(
                self.lbl_talk_qa,
                f"Talk {fmt_mmss(self.talk_end_sec)}  ·  Q&A {fmt_mmss(max(0.0, self.elapsed_sec - self.talk_end_sec))}",
            )
        else:
            _set_text(self.lbl_talk_qa, f"Plan: {self.deck.quota_display_label(self.quota_mode)} inside the 45m limit")
        for c in ("pace-warn", "pace-over"):
            self.lbl_big_elapsed.remove_css_class(c)

    def _save_checkpoint_soon(self) -> None:
        """Debounced (750 ms) checkpoint write for hot paths (slide changes, ink strokes)."""
        if self.self_test_dir is not None:
            return
        if self._ckpt_save_id is None:
            self._ckpt_save_id = GLib.timeout_add(750, self._flush_checkpoint)

    def _flush_checkpoint(self) -> bool:
        self._ckpt_save_id = None
        self._save_checkpoint_now()
        return False

    def _save_checkpoint_now(self) -> None:
        if self._ckpt_save_id is not None:
            try:
                GLib.source_remove(self._ckpt_save_id)
            except Exception:
                pass
            self._ckpt_save_id = None
        if self.self_test_dir is not None:
            return
        self._last_checkpoint_ts = time.monotonic()
        self.deck.save_session_checkpoint(
            {
                "current_page": self.state.current_page,
                "elapsed_sec": round(self.elapsed_sec, 1),
                "slide_elapsed_sec": round(self.slide_elapsed_sec, 1),
                "timer_running": bool(self.timer_running),
                "talk_end_sec": None if self.talk_end_sec is None else round(self.talk_end_sec, 1),
                "pdf_fingerprint": self.deck.pdf_fingerprint,
                "pdf_sha1": getattr(self.pdf, "pdf_sha1", ""),
                "quota_mode": self.quota_mode,
                "font_size_pt": self.font_size_pt,
                "font_offset_pt": self.font_offset_pt,
                "layout_mode": self.layout_mode,
                "left_collapsed": self._left_collapsed,
                "dark_mode": self.dark_mode,
                "auto_beat": self.auto_beat,
                "right_mode": self.right_mode if self.right_mode != "bank" else "speech",
                "nav_history": self.nav_history[-32:],
                "strokes": self.state.serialize_strokes(),
            }
        )

    def _apply_session_dict(self, data: dict[str, Any], refresh: bool = True) -> None:
        pg = max(1, min(self.pdf.total_pages, int(data.get("current_page", 1))))
        self.state.current_page = pg
        self.state.frozen_page = pg
        self.elapsed_sec = max(0.0, float(data.get("elapsed_sec", 0.0)))
        self.slide_elapsed_sec = max(0.0, float(data.get("slide_elapsed_sec", 0.0)))
        te = data.get("talk_end_sec")
        self.talk_end_sec = float(te) if isinstance(te, (int, float)) else None
        if bool(data.get("timer_running", False)):
            self.timer_running = True
            self._last_tick_ts = time.monotonic()
        qm = str(data.get("quota_mode", self.quota_mode))
        if qm in QUOTA_MODES:
            self.quota_mode = qm
        self.font_size_pt = max(13, min(40, int(data.get("font_size_pt", self.font_size_pt))))
        self.font_offset_pt = max(-16, min(20, int(data.get("font_offset_pt", self.font_offset_pt))))
        lm = str(data.get("layout_mode", self.layout_mode))
        if lm in LAYOUT_MODES:
            self.layout_mode = lm
        self._left_collapsed = bool(data.get("left_collapsed", self._left_collapsed))
        self.dark_mode = bool(data.get("dark_mode", self.dark_mode))
        self.auto_beat = bool(data.get("auto_beat", self.auto_beat))
        rm = str(data.get("right_mode", "speech"))
        if rm in ("speech", "slide_qa"):
            self.right_mode = rm
        hist = data.get("nav_history", [])
        if isinstance(hist, list):
            self.nav_history = [int(x) for x in hist if isinstance(x, int) and 1 <= x <= self.pdf.total_pages]
        fp = data.get("pdf_fingerprint")
        pdf_changed = bool(fp) and fp != self.deck.pdf_fingerprint
        strokes_raw = data.get("strokes")
        if isinstance(strokes_raw, dict) and not pdf_changed:
            self.state.restore_strokes(strokes_raw)
        self.state.notify("slide")
        if refresh:
            self._apply_notes_theme_classes()
            self._apply_layout_visibility()
            self._schedule_geometry_sync()
            self._refresh_all_ui()
            if pdf_changed:
                self._toast("⚠ The PDF was rebuilt since this checkpoint — ink was not restored.", 4.0)

    # -------------------------------------------------------------------------
    # Dual-Mode Rehearsal Line & Full-Transcript Editing
    # -------------------------------------------------------------------------
    def _restored_notes_stack_name(self) -> str:
        if self.right_mode == "bank":
            return "bank"
        sn = self.deck.slides.get(self.state.current_page)
        if sn is not None and self._is_qa_whole_view(sn):
            return "qa_whole"
        return "beats"

    def _get_line_editor_text(self) -> str:
        if self._line_edit_textview is None:
            return ""
        buf = self._line_edit_textview.get_buffer()
        s_it, e_it = buf.get_bounds()
        return buf.get_text(s_it, e_it, False).strip()

    def start_line_edit(self, line_idx: int | None = None) -> None:
        """Open Mode A: quick in-place single-line editor right inside `beats_list_box`."""
        if self.editing_notes:
            self._cancel_inline_edit()
        if self.right_mode == "bank":
            self.right_mode = "speech"

        sn = self.deck.slides[self.state.current_page]
        is_qa = self.right_mode == "slide_qa" and not sn.is_appendix
        sents = list(sn.qa_sentences if is_qa else sn.sentences)
        if not sents:
            sents = [""]
        idx = self.beat_idx if line_idx is None else int(line_idx)
        idx = max(0, min(len(sents) - 1, idx))

        self.editing_line = True
        self._editing_is_qa = is_qa
        self._editing_line_idx = idx
        self._editing_lines_working = sents
        self._line_edit_is_new_insert = False
        self.beat_idx = idx
        self._sync_editor_font_css()
        self.edit_banner.set_text(
            f"✎ LINE EDIT (Line {idx + 1}/{len(sents)}) — Enter or Ctrl+S: Save · Ctrl+Enter: Insert Line Below · Esc: Cancel"
        )
        self.edit_banner.set_visible(True)
        self._last_beat_key = None
        self._refresh_all_ui()

    def _save_line_edit(self) -> None:
        if not self.editing_line:
            return
        raw_txt = self._get_line_editor_text()
        edited_lines = [ln.strip() for ln in raw_txt.splitlines() if ln.strip()]
        lines = list(self._editing_lines_working)
        idx = max(0, min(len(lines) - 1, self._editing_line_idx))

        if edited_lines:
            lines[idx : idx + 1] = edited_lines
            target_beat = idx + len(edited_lines) - 1
        elif len(lines) > 1:
            lines.pop(idx)
            target_beat = max(0, min(idx, len(lines) - 1))
        else:
            self._cancel_line_edit()
            return

        cleaned_lines = [ln.strip() for ln in lines if ln.strip()]
        if not cleaned_lines:
            self._cancel_line_edit()
            return

        write_through = getattr(self, "edit_write_through", True)
        self.deck.save_slide_edit(
            self.state.current_page,
            "\n".join(cleaned_lines),
            is_qa=self._editing_is_qa,
            write_through=write_through,
        )
        self.editing_line = False
        self._editing_line_idx = -1
        self._editing_lines_working = []
        self._line_edit_is_new_insert = False
        self._line_edit_textview = None
        self.beat_idx = max(0, min(len(cleaned_lines) - 1, target_beat))
        self._last_beat_key = None
        self._last_chips_key = None
        if self.console_win is not None:
            self.console_win.set_focus(None)
        self._refresh_all_ui()
        n_now = max(1, len(self._active_sentences(self.deck.slides[self.state.current_page])))
        self._toast(f"✓ Saved Line {self.beat_idx + 1}/{n_now} -> transcript", 1.8)

    def _save_line_edit_and_insert_below(self) -> None:
        if not self.editing_line:
            return
        raw_txt = self._get_line_editor_text()
        edited_lines = [ln.strip() for ln in raw_txt.splitlines() if ln.strip()]
        if not edited_lines:
            if self._line_edit_textview is not None:
                self._line_edit_textview.grab_focus()
            return

        lines = list(self._editing_lines_working)
        idx = max(0, min(len(lines) - 1, self._editing_line_idx))
        lines[idx : idx + 1] = edited_lines
        ins_at = idx + len(edited_lines)

        non_empty = [ln.strip() for ln in lines if ln.strip()]
        if non_empty:
            write_through = getattr(self, "edit_write_through", True)
            self.deck.save_slide_edit(
                self.state.current_page,
                "\n".join(non_empty),
                is_qa=self._editing_is_qa,
                write_through=write_through,
            )

        lines.insert(ins_at, "")
        self._editing_lines_working = lines
        self._editing_line_idx = ins_at
        self._line_edit_is_new_insert = True
        self.beat_idx = ins_at
        self.edit_banner.set_text(
            f"✎ LINE EDIT (Line {ins_at + 1}/{len(lines)}) — Enter or Ctrl+S: Save · Ctrl+Enter: Insert Line Below · Esc: Cancel"
        )
        self._last_beat_key = None
        self._refresh_all_ui()

    def _delete_line_edit(self) -> None:
        if not self.editing_line:
            return
        lines = list(self._editing_lines_working)
        idx = max(0, min(len(lines) - 1, self._editing_line_idx))
        if self._line_edit_is_new_insert and not lines[idx].strip():
            self._cancel_line_edit()
            return
        remaining = [ln.strip() for i, ln in enumerate(lines) if i != idx and ln.strip()]
        if not remaining:
            self._toast("⚠ Cannot delete the only remaining line on this slide", 1.8)
            return

        write_through = getattr(self, "edit_write_through", True)
        self.deck.save_slide_edit(
            self.state.current_page,
            "\n".join(remaining),
            is_qa=self._editing_is_qa,
            write_through=write_through,
        )
        self.editing_line = False
        self._editing_line_idx = -1
        self._editing_lines_working = []
        self._line_edit_is_new_insert = False
        self._line_edit_textview = None
        self.beat_idx = max(0, min(idx, len(remaining) - 1))
        self._last_beat_key = None
        self._last_chips_key = None
        if self.console_win is not None:
            self.console_win.set_focus(None)
        self._refresh_all_ui()
        self._toast(f"🗑 Deleted line -> transcript ({len(remaining)} lines)", 1.8)

    def _cancel_line_edit(self, refresh: bool = True) -> None:
        self.editing_line = False
        self._editing_line_idx = -1
        self._editing_lines_working = []
        self._line_edit_is_new_insert = False
        self._line_edit_textview = None
        sn = self.deck.slides[self.state.current_page]
        sents = self._active_sentences(sn)
        self.beat_idx = max(0, min(max(0, len(sents) - 1), self.beat_idx))
        self._last_beat_key = None
        self.edit_banner.set_visible(False)
        if self.console_win is not None:
            self.console_win.set_focus(None)
        if refresh:
            self._refresh_all_ui()

    def _update_edit_stats_label(self, *_args: Any) -> None:
        if not hasattr(self, "lbl_edit_stats"):
            return
        buf = self.note_textview.get_buffer()
        s_it, e_it = buf.get_bounds()
        txt = buf.get_text(s_it, e_it, False)
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        n_lines = len(lines)
        n_words = sum(len(ln.split()) for ln in lines)
        est_s = estimate_1_3x_duration("\n".join(lines)) if lines else 0.0
        self.lbl_edit_stats.set_text(
            f"Lines: {n_lines}  ·  Words: {n_words}  ·  Est. 1.3x Pace: {est_s:.1f}s  (One line = one ↓ rehearsal step)"
        )

    def toggle_edit_note(self) -> None:
        """Toggle Mode B: full-slide multi-line transcript editor (`Ctrl+E`)."""
        if self.editing_notes:
            self._cancel_inline_edit()
            return

        draft_lines: list[str] | None = None
        if self.editing_line:
            cur_draft = self._get_line_editor_text()
            w_lines = list(self._editing_lines_working)
            if 0 <= self._editing_line_idx < len(w_lines) and cur_draft:
                w_lines[self._editing_line_idx] = cur_draft
            draft_lines = [ln.strip() for ln in w_lines if ln.strip()]
            self._cancel_line_edit(refresh=False)

        if self.right_mode == "bank":
            self.right_mode = "speech"

        sn = self.deck.slides[self.state.current_page]
        is_qa = self.right_mode == "slide_qa" and not sn.is_appendix
        self.editing_notes = True
        self._editing_is_qa = is_qa
        self._sync_editor_font_css()
        self.edit_title_entry.set_text(sn.title)
        self.edit_question_entry.set_text(sn.qa_question if is_qa else sn.question)

        sents = draft_lines if draft_lines else list(sn.qa_sentences if is_qa else sn.sentences)
        formatted_text = "\n".join(sents) if sents else (sn.qa_body if is_qa else sn.body)
        buf = self.note_textview.get_buffer()
        buf.set_text(formatted_text)
        self._update_edit_stats_label()

        self.edit_banner.set_text(
            "📝 FULL TRANSCRIPT EDIT — One line = one ↓ rehearsal step · Ctrl+S: Save to Disk · Esc: Cancel (Clicker paused)"
        )
        self.notes_stack.set_visible_child_name("editor")
        self.edit_banner.set_visible(True)
        if hasattr(self, "btn_revert_edit"):
            self.btn_revert_edit.set_sensitive(self.deck.has_slide_edit_override(self.state.current_page))
        self._update_toolbar_states()
        self.note_textview.grab_focus()

        # Pre-select and scroll to line `self.beat_idx + 1` (0-based line `self.beat_idx`).
        if sents:
            line_i = max(0, min(len(sents) - 1, self.beat_idx))
            ok_s, start_it = buf.get_iter_at_line(line_i)
            if ok_s:
                end_it = start_it.copy()
                if not end_it.ends_line():
                    end_it.forward_to_line_end()
                buf.select_range(start_it, end_it)
                mark = buf.create_mark(None, start_it, True)
                GLib.idle_add(lambda: (self.note_textview.scroll_to_mark(mark, 0.15, True, 0.0, 0.3), False)[1])

    def _save_inline_edit(self) -> None:
        buf = self.note_textview.get_buffer()
        start_it, end_it = buf.get_bounds()
        raw_txt = buf.get_text(start_it, end_it, False)
        cursor_line = buf.get_iter_at_mark(buf.get_insert()).get_line()
        cleaned_lines = [ln.strip() for ln in raw_txt.splitlines() if ln.strip()]
        formatted_txt = "\n".join(cleaned_lines)
        is_qa = getattr(self, "_editing_is_qa", False)
        write_through = getattr(self, "edit_write_through", True)
        self.deck.save_slide_edit(
            self.state.current_page,
            formatted_txt,
            is_qa=is_qa,
            new_title=self.edit_title_entry.get_text(),
            new_question=self.edit_question_entry.get_text(),
            write_through=write_through,
        )
        self.editing_notes = False
        if cleaned_lines:
            self.beat_idx = max(0, min(len(cleaned_lines) - 1, cursor_line))
        self._last_beat_key = None
        self._last_chips_key = None
        if self.console_win is not None:
            self.console_win.set_focus(None)
        self._refresh_all_ui()
        self._toast(f"✓ Saved {len(cleaned_lines)} line(s) -> transcript", 1.8)

    def _revert_inline_edit(self) -> None:
        pg = self.state.current_page
        is_qa = getattr(self, "_editing_is_qa", False)
        reverted = self.deck.revert_slide_edit(pg, is_qa=is_qa)
        self.editing_notes = False
        self._last_beat_key = None
        self._last_chips_key = None
        if self.console_win is not None:
            self.console_win.set_focus(None)
        self._refresh_all_ui()
        self._toast("↺ Cleared local override — reloaded disk transcript" if reverted else "No local override to clear", 1.8)

    def _cancel_inline_edit(self) -> None:
        self.editing_notes = False
        self.notes_stack.set_visible_child_name(self._restored_notes_stack_name())
        self.edit_banner.set_visible(False)
        if self.console_win is not None:
            self.console_win.set_focus(None)
        self._update_toolbar_states()

    # -------------------------------------------------------------------------
    # Unified Command Palette Search (`/`, `Ctrl+P`) & Async Keyboard Grid (`G`)
    # -------------------------------------------------------------------------
    def _forward_clicker_from_dialog(self, dlg: Gtk.Window, keyval: int, keycode: int, state: Any) -> bool:
        dlg.close()
        return self._on_global_key_pressed(None, keyval, keycode, state)

    def open_search_dialog(self) -> None:
        if self._active_search_dlg is not None and self._active_search_dlg.get_visible():
            self._active_search_dlg.present()
            return

        n_bank = len(self.deck.qa_bank)
        dlg = Gtk.Window(
            title=f"Unified Search — {self.pdf.total_pages} slides, per-slide Q&As & {n_bank} bank entries",
            transient_for=self.console_win,
            modal=True,
        )
        dlg.set_default_size(860, 580)
        dlg.add_css_class("console-dark" if self.dark_mode else "console-light")
        self._active_search_dlg = dlg
        dlg.connect("close-request", lambda *_: (setattr(self, "_active_search_dlg", None), False)[1])

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        vbox.set_margin_start(14)
        vbox.set_margin_end(14)
        vbox.set_margin_top(12)
        vbox.set_margin_bottom(12)
        dlg.set_child(vbox)

        entry = Gtk.SearchEntry()
        entry.set_placeholder_text(
            "37 = footer slide 37 · a14 / M-43 / DQ-1 / Q42 = codes · keywords (ROB, NVBit, MESI)…  "
            "Enter = project · Shift+Enter = private preview"
        )
        vbox.append(entry)

        tab_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        filter_state = {"mode": "all"}
        tab_btns: dict[str, Gtk.Button] = {}

        scroll = Gtk.ScrolledWindow()
        scroll.set_hexpand(True)
        scroll.set_vexpand(True)
        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)
        scroll.set_child(listbox)

        matched_hits: list[SearchHit] = []

        def populate() -> None:
            for m_key, b in tab_btns.items():
                self._set_btn_state(b, m_key == filter_state["mode"], "stage-btn-active")
            child = listbox.get_first_child()
            while child is not None:
                nxt = child.get_next_sibling()
                listbox.remove(child)
                child = nxt
            matched_hits.clear()

            q = entry.get_text()
            fg_hdr = "#F8FAFC" if self.dark_mode else "#0F172A"
            fg_snip = "#94A3B8" if self.dark_mode else "#475569"
            limit = 400 if q.strip() else 160
            try:
                hits = self.deck.search_unified_palette(q, filter_state["mode"], limit=limit)
            except TypeError:
                hits = self.deck.search_unified_palette(q, filter_state["mode"])
            for hit in hits:
                matched_hits.append(hit)
                row_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
                row_box.add_css_class("search-row")
                b_col = "#14B8A6" if hit.kind == "concept" else ("#FB923C" if hit.kind == "slide_qa" else "#F59E0B")
                top_lbl = Gtk.Label()
                top_lbl.set_xalign(0.0)
                top_lbl.set_ellipsize(Pango.EllipsizeMode.END)
                top_lbl.set_markup(
                    f"<span foreground='{b_col}' weight='bold'>{GLib.markup_escape_text(hit.badge)}</span>  "
                    f"<span foreground='{fg_hdr}' weight='bold'>{highlight_pango_escaped(tex_to_plain(hit.header), q, self.dark_mode)}</span>"
                )
                row_box.append(top_lbl)
                if hit.snippet:
                    sub_lbl = Gtk.Label()
                    sub_lbl.set_xalign(0.0)
                    sub_lbl.set_ellipsize(Pango.EllipsizeMode.END)
                    sub_lbl.set_markup(
                        f"<span foreground='{fg_snip}' size='small'>{highlight_pango_escaped(tex_to_plain(hit.snippet), q, self.dark_mode)}</span>"
                    )
                    row_box.append(sub_lbl)
                listbox.append(row_box)

            first_row = listbox.get_row_at_index(0)
            if first_row is not None:
                listbox.select_row(first_row)

        for key_m, label_m in [
            ("all", "All Sources"),
            ("slides", f"Slides (1–{self.pdf.total_pages})"),
            ("slide_qa", "Per-Slide Q&A"),
            ("concepts", f"Q&A Bank ({n_bank})"),
        ]:
            b = self._make_btn(label_m, "", lambda m=key_m: (filter_state.__setitem__("mode", m), populate()))
            tab_btns[key_m] = b
            tab_bar.append(b)

        vbox.append(tab_bar)
        vbox.append(scroll)

        def scroll_row_visible(row: Gtk.ListBoxRow) -> None:
            ok, bounds = row.compute_bounds(listbox)
            adj = scroll.get_vadjustment()
            if ok and adj is not None:
                v_top = adj.get_value()
                v_h = adj.get_page_size()
                ry = bounds.origin.y
                rh = bounds.size.height
                if ry < v_top:
                    adj.set_value(max(0.0, ry - 8.0))
                elif ry + rh > v_top + v_h:
                    adj.set_value(min(max(0.0, adj.get_upper() - v_h), ry + rh - v_h + 8.0))

        def activate_selected(private: bool = False) -> None:
            sel = listbox.get_selected_row()
            if sel is None:
                return
            idx = sel.get_index()
            if not (0 <= idx < len(matched_hits)):
                return
            hit = matched_hits[idx]
            dlg.close()
            if hit.kind == "concept" and hit.qa_entry is not None:
                # Speaker-only Q&A Bank: the projector never changes.
                self.open_bank_entry(hit.qa_entry)
            elif hit.page is not None:
                if private:
                    self.jump_private(hit.page)
                else:
                    self.jump_to_page(hit.page, push_history=True)
                if hit.kind == "slide_qa":
                    self.set_right_mode("slide_qa")

        entry.connect("search-changed", lambda *_: populate())
        entry.connect("activate", lambda *_: activate_selected(False))
        entry.connect("stop-search", lambda *_: dlg.close())
        listbox.connect("row-activated", lambda *_: activate_selected(False))

        key_c = Gtk.EventControllerKey.new()
        key_c.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def on_dlg_key(_c: Any, keyval: int, code: int, st: Any) -> bool:
            if keyval == Gdk.KEY_Escape:
                dlg.close()
                return True
            if keyval in CLICKER_NAV_KEYS:
                return self._forward_clicker_from_dialog(dlg, keyval, code, st)
            if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and (st & Gdk.ModifierType.SHIFT_MASK):
                activate_selected(True)
                return True
            if keyval in (Gdk.KEY_Down, Gdk.KEY_Up):
                if not matched_hits:
                    return True
                sel = listbox.get_selected_row()
                cur_i = sel.get_index() if sel else 0
                nxt_i = max(0, min(len(matched_hits) - 1, cur_i + (1 if keyval == Gdk.KEY_Down else -1)))
                r = listbox.get_row_at_index(nxt_i)
                if r is not None:
                    listbox.select_row(r)
                    scroll_row_visible(r)
                return True
            return False

        key_c.connect("key-pressed", on_dlg_key)
        dlg.add_controller(key_c)

        populate()
        dlg.present()
        entry.grab_focus()

    def open_grid_dialog(self) -> None:
        if self._active_grid_dlg is not None and self._active_grid_dlg.get_visible():
            self._active_grid_dlg.close()
            return

        dlg = Gtk.Window(
            title="Speaker Slide Grid — Arrows · 1–7 tabs · Enter = project · Shift+Enter = private preview",
            transient_for=self.console_win,
            modal=True,
        )
        dlg.set_default_size(1160, 760)
        dlg.add_css_class("console-dark")
        self._active_grid_dlg = dlg

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        vbox.set_margin_start(12)
        vbox.set_margin_end(12)
        vbox.set_margin_top(10)
        vbox.set_margin_bottom(10)
        dlg.set_child(vbox)

        filter_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        tot = self.pdf.total_pages
        sections = [(f"1: All (1–{tot})", 1, tot)]
        for idx_b, (lbl, b_start, b_end, _col) in enumerate(self.scrubber.bands):
            s_p = min(b_start, tot)
            e_p = min(b_end, tot)
            sections.append((f"{idx_b + 2}: {lbl}", s_p, e_p))
        sections = sections[:9]
        vbox.append(filter_bar)

        scroll = Gtk.ScrolledWindow()
        scroll.set_hexpand(True)
        scroll.set_vexpand(True)
        flow = Gtk.FlowBox()
        flow.set_max_children_per_line(4)
        flow.set_min_children_per_line(2)
        flow.set_selection_mode(Gtk.SelectionMode.SINGLE)
        flow.set_activate_on_single_click(True)
        flow.set_column_spacing(10)
        flow.set_row_spacing(10)
        scroll.set_child(flow)
        vbox.append(scroll)

        shown_pages: list[int] = []
        pending_thumbs: list[tuple[int, Gtk.DrawingArea]] = []
        idle_state: dict[str, int | None] = {"id": None}

        def stop_loader() -> None:
            if idle_state["id"] is not None:
                GLib.source_remove(idle_state["id"])
                idle_state["id"] = None
            pending_thumbs.clear()

        dlg.connect("close-request", lambda *_: (stop_loader(), setattr(self, "_active_grid_dlg", None), False)[1])

        def pump_thumbs() -> bool:
            if not pending_thumbs:
                idle_state["id"] = None
                return False
            for _ in range(2):
                if not pending_thumbs:
                    break
                pg_num, area_w = pending_thumbs.pop(0)
                self.pdf.get_thumbnail(pg_num, 320)
                area_w.queue_draw()
            if not pending_thumbs:
                idle_state["id"] = None
                return False
            return True

        def load_range(p_start: int, p_end: int) -> None:
            stop_loader()
            child = flow.get_first_child()
            while child is not None:
                nxt = child.get_next_sibling()
                flow.remove(child)
                child = nxt
            shown_pages.clear()

            select_idx = 0
            for pg in range(p_start, p_end + 1):
                if pg < 1 or pg > self.pdf.total_pages:
                    continue
                if pg == self.state.current_page:
                    select_idx = len(shown_pages)
                shown_pages.append(pg)
                sn = self.deck.slides[pg]
                card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                card.add_css_class("thumb-card-current" if pg == self.state.current_page else "thumb-card")

                da = Gtk.DrawingArea()
                da.set_content_width(248)
                da.set_content_height(140)

                def draw_thumb(_area: Gtk.DrawingArea, ctx: cairo.Context, w: int, h: int, p_num: int = pg) -> None:
                    surf = self.pdf.peek_thumbnail(p_num)
                    if surf is not None:
                        ctx.scale(w / surf.get_width(), h / surf.get_height())
                        ctx.set_source_surface(surf, 0.0, 0.0)
                        ctx.paint()
                    else:
                        ctx.set_source_rgb(0.09, 0.13, 0.22)
                        ctx.rectangle(0, 0, w, h)
                        ctx.fill()
                        ctx.set_source_rgb(0.38, 0.52, 0.72)
                        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                        ctx.set_font_size(14.0)
                        ctx.move_to(14.0, h * 0.54)
                        ctx.show_text(f"p.{p_num}")

                da.set_draw_func(draw_thumb)
                card.append(da)
                if self.pdf.peek_thumbnail(pg) is None:
                    pending_thumbs.append((pg, da))

                cap = Gtk.Label(label=f"{self.deck.format_page_badge(pg)}: {sn.title[:34]}")
                cap.set_xalign(0.0)
                cap.set_ellipsize(Pango.EllipsizeMode.END)
                cap.add_css_class("panel-caption")
                card.append(cap)
                flow.append(card)

            pending_thumbs.sort(key=lambda item: abs(item[0] - self.state.current_page))
            if pending_thumbs:
                idle_state["id"] = GLib.idle_add(pump_thumbs, priority=GLib.PRIORITY_DEFAULT_IDLE)

            sel_child = flow.get_child_at_index(select_idx)
            if sel_child is not None:
                flow.select_child(sel_child)
                GLib.timeout_add(40, lambda: (sel_child.grab_focus(), False)[1])

        def activate_index(idx: int, private: bool = False) -> None:
            if 0 <= idx < len(shown_pages):
                target = shown_pages[idx]
                dlg.close()
                if private:
                    self.jump_private(target)
                else:
                    self.jump_to_page(target, push_history=True)

        flow.connect("child-activated", lambda _fb, ch: activate_index(ch.get_index()))

        for label, s_p, e_p in sections:
            if s_p <= self.pdf.total_pages:
                filter_bar.append(self._make_btn(label, f"Show slides {s_p}..{e_p}", lambda a=s_p, b=e_p: load_range(a, b)))

        key_c = Gtk.EventControllerKey.new()
        key_c.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def on_grid_key(_c: Any, kv: int, cd: int, st: Any) -> bool:
            if kv in (Gdk.KEY_Escape, Gdk.KEY_g, Gdk.KEY_G):
                dlg.close()
                return True
            if kv in CLICKER_KEYS:
                return self._forward_clicker_from_dialog(dlg, kv, cd, st)
            if Gdk.KEY_1 <= kv <= Gdk.KEY_9:
                s_idx = kv - Gdk.KEY_1
                if s_idx < len(sections) and sections[s_idx][1] <= self.pdf.total_pages:
                    load_range(sections[s_idx][1], sections[s_idx][2])
                return True
            if kv in (Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_space):
                sel = flow.get_selected_children()
                if sel:
                    activate_index(sel[0].get_index(), private=bool(st & Gdk.ModifierType.SHIFT_MASK))
                return True
            if kv in (Gdk.KEY_Left, Gdk.KEY_Right, Gdk.KEY_Up, Gdk.KEY_Down):
                sel = flow.get_selected_children()
                cur_i = sel[0].get_index() if sel else 0
                cols = max(1, flow.get_width() // 268)
                delta = -1 if kv == Gdk.KEY_Left else (1 if kv == Gdk.KEY_Right else (-cols if kv == Gdk.KEY_Up else cols))
                nxt_i = max(0, min(len(shown_pages) - 1, cur_i + delta))
                c_w = flow.get_child_at_index(nxt_i)
                if c_w is not None:
                    flow.select_child(c_w)
                    c_w.grab_focus()
                return True
            return False

        key_c.connect("key-pressed", on_grid_key)
        dlg.add_controller(key_c)

        load_range(1, self.pdf.total_pages)
        dlg.present()

    def open_help_dialog(self) -> None:
        if self._active_help_dlg is not None:
            self._active_help_dlg.close()
            return
        dlg = Gtk.Window(
            title="HyprBeamer Stage Controls & Clicker Shortcuts",
            transient_for=self.console_win,
            modal=True,
        )
        self._active_help_dlg = dlg
        dlg.connect("close-request", lambda *_: (setattr(self, "_active_help_dlg", None), False)[1])
        dlg.set_default_size(980, 760)
        dlg.add_css_class("console-dark")

        n_bank = len(self.deck.qa_bank)
        idx_pages = self.deck.index_pages
        idx_txt = f"pp.{idx_pages[0]}–{idx_pages[-1]}" if idx_pages else "Index"
        ty = self.deck.thank_you_page
        help_text = (
            "NAVIGATION (numbers follow the slide footer the audience sees)\n"
            "  Right / Space / PageDown / Enter   Next slide (clicker forward)\n"
            "  Left / PageUp                      Previous slide (clicker back)\n"
            "  37 then Enter                      Go to footer slide 37 (= PDF p.38); expires after 4 s\n"
            f"  End  /  Shift+End                  Q&A Home ({self.deck.format_page_badge(ty)})  /  last formal slide\n"
            f"  I  (repeat)                        Appendix Index 1/5 → 5/5 ({idx_txt})\n"
            "  Backspace / Alt+Left  ·  Alt+Right Return from a detour  ·  forward again\n"
            "  Alt+1 … Alt+9                      Activate on-slide link chip n (header chips)\n"
            "  / or Ctrl+P (Ctrl+F)               Unified search: 37, a14, M-43, DQ-1, keywords\n"
            "  G or Tab                           Slide grid (1–7 chapter tabs)\n"
            "  Home                               First slide\n\n"
            "PROJECTOR SAFETY\n"
            "  F                                  Freeze / unfreeze the projector\n"
            "  Shift+F  or  Enter (while frozen)  Push the slide you are previewing to the projector, stay frozen\n"
            "  Shift+Enter in Search / Grid       Private preview (auto-freezes first)\n"
            "  Shift+Click on a link chip         Private preview of that backup slide\n"
            "  B / .   ·   W                      Blackout  ·  whiteout (Esc resumes)\n"
            "  F5 / Shift+F5                      Ensure the audience stage is LIVE (never hides)\n"
            "  Ctrl+Shift+F5  ·  Shift+S  ·  F11  Hide stage  ·  swap monitors  ·  stage fullscreen\n\n"
            "TELEPROMPTER (提词器)\n"
            "  V / Shift+V                        Layout: Prompter XL → Zen → Classic\n"
            "  Ctrl+B                             Collapse / restore the left slide column\n"
            "  J / Down   ·   K / Up              Next / previous sentence beat\n"
            "  M                                  Auto-pace highlight OFF / AUTO (HELD after a manual J/K)\n"
            "  [ / ]  or  Ctrl+- / Ctrl+=         Smaller / larger font (offset on top of auto-fit)\n"
            "  Ctrl+0                             Reset zoom if zoomed, else reset the font to auto-fit\n"
            "  Q  ·  Shift+Q                      Slide Q&A mode  ·  expand the examiner question\n"
            f"  Ctrl+K                             Speaker-only Q&A Bank ({n_bank} entries)\n"
            "  E  or  double-click a line         Edit active rehearsal line in place (Enter/Ctrl+S save · Ctrl+Enter +line · Esc)\n"
            "  Ctrl+E  (Ctrl+S save · Esc cancel) Full-slide multi-line transcript editor (1 line = 1 ↓ step)\n"
            "  D                                  Dark / light theme\n\n"
            "POINTER, INK & ZOOM\n"
            "  Right-click hold                   Laser on both screens (scroll in laser mode = size)\n"
            "  L / S / P / H                      Laser / spotlight / pen / highlighter\n"
            "  A                                  Arrowheads on pen strokes\n"
            "  Shift+Drag                         Box zoom (pointer / zoom) · straight line (pen / highlighter)\n"
            "  Z  ·  Shift+Z  ·  double-click     Zoom at pointer  ·  reset zoom  ·  toggle 2.2×\n"
            "  C  ·  Ctrl+Z                       Clear slide ink  ·  undo stroke / restore cleared ink\n\n"
            "TIMER & AUDIO\n"
            "  T  ·  R                            Start / pause the defense timer  ·  restart the answer timer\n"
            "  Pace chip: Δ = elapsed − plan at this point (− ahead, + behind); green ≤ 30 s, amber ≤ 90 s\n"
            "  Alt+A                              Rehearsal audio (locked on a live dual-screen stage)\n"
            "  Ctrl+Q                             Quit (asks to confirm; Enter / Esc = stay)\n"
            "  ? / F1                             This help"
        )
        lbl = Gtk.Label(label=help_text)
        lbl.set_xalign(0.0)
        lbl.set_yalign(0.0)
        lbl.set_selectable(False)
        lbl.set_margin_start(22)
        lbl.set_margin_end(22)
        lbl.set_margin_top(16)
        lbl.set_margin_bottom(16)
        lbl.add_css_class("help-text")
        sc = Gtk.ScrolledWindow()
        sc.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        sc.set_child(lbl)
        dlg.set_child(sc)

        key_c = Gtk.EventControllerKey.new()
        key_c.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)

        def _on_k(_c: Any, kv: int, cd: int, st: Any) -> bool:
            if kv in (Gdk.KEY_Escape, Gdk.KEY_question, Gdk.KEY_F1):
                dlg.close()
                return True
            if kv in CLICKER_KEYS:
                return self._forward_clicker_from_dialog(dlg, kv, cd, st)
            if kv in (Gdk.KEY_Down, Gdk.KEY_Up):
                adj = sc.get_vadjustment()
                adj.set_value(adj.get_value() + (60 if kv == Gdk.KEY_Down else -60))
                return True
            return False

        key_c.connect("key-pressed", _on_k)
        dlg.add_controller(key_c)
        dlg.present()

    # -------------------------------------------------------------------------
    # Global Podium Keyboard & Wireless Clicker Handler
    # -------------------------------------------------------------------------
    def _on_global_key_pressed(
        self,
        _ctrl: Gtk.EventControllerKey | None,
        keyval: int,
        _keycode: int,
        state: Gdk.ModifierType,
    ) -> bool:
        ctrl = bool(state & Gdk.ModifierType.CONTROL_MASK)
        shift = bool(state & Gdk.ModifierType.SHIFT_MASK)
        alt = bool(state & Gdk.ModifierType.ALT_MASK)

        if self.editing_line:
            if _ctrl is not None and _ctrl.get_widget() is self.audience_win:
                if ctrl and keyval in (Gdk.KEY_s, Gdk.KEY_S):
                    self._save_line_edit()
                elif keyval == Gdk.KEY_Escape:
                    self._cancel_line_edit()
                return True
            if ctrl and keyval in (Gdk.KEY_s, Gdk.KEY_S):
                self._save_line_edit()
                return True
            if ctrl and keyval in (Gdk.KEY_e, Gdk.KEY_E):
                self.toggle_edit_note()
                return True
            if ctrl and keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
                self._save_line_edit_and_insert_below()
                return True
            if not ctrl and not shift and keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
                self._save_line_edit()
                return True
            if keyval == Gdk.KEY_Escape:
                self._cancel_line_edit()
                return True
            if keyval in CLICKER_NAV_KEYS:
                return True
            return False

        if self.editing_notes:
            if _ctrl is not None and _ctrl.get_widget() is self.audience_win:
                if ctrl and keyval in (Gdk.KEY_s, Gdk.KEY_S):
                    self._save_inline_edit()
                elif keyval == Gdk.KEY_Escape:
                    self._cancel_inline_edit()
                return True
            if ctrl and keyval in (Gdk.KEY_s, Gdk.KEY_S):
                self._save_inline_edit()
                return True
            if keyval == Gdk.KEY_Escape:
                self._cancel_inline_edit()
                return True
            if keyval in CLICKER_NAV_KEYS:
                return True
            return False

        # Focused bank search entry: typing stays in the entry, but clicker keys are never trapped.
        if self.right_mode == "bank" and hasattr(self, "bank_search_entry") and self._bank_entry_focused():
            entry_empty = not self.bank_search_entry.get_text()
            if keyval in CLICKER_NAV_KEYS or (keyval == Gdk.KEY_period and entry_empty):
                self._bank_entry_defocus()  # fall through to the normal clicker handling below
            elif not ctrl and not alt:
                if keyval in (Gdk.KEY_Down, Gdk.KEY_Up):
                    self._move_bank_selection(1 if keyval == Gdk.KEY_Down else -1)
                    return True
                if keyval in (Gdk.KEY_Escape, Gdk.KEY_F1):
                    self._bank_entry_defocus()
                    if keyval == Gdk.KEY_Escape:
                        self.set_right_mode("speech")
                    else:
                        self.open_help_dialog()
                    return True
                return False

        if ctrl and shift and keyval == Gdk.KEY_F5:
            self.toggle_audience_window(explicit_toggle=True)
            return True

        if ctrl:
            if keyval in (Gdk.KEY_s, Gdk.KEY_S, Gdk.KEY_f, Gdk.KEY_F, Gdk.KEY_p, Gdk.KEY_P):
                self.open_search_dialog()
                return True
            if keyval in (Gdk.KEY_k, Gdk.KEY_K):
                self.set_right_mode("speech" if self.right_mode == "bank" else "bank")
                return True
            if keyval in (Gdk.KEY_e, Gdk.KEY_E):
                self.toggle_edit_note()
                return True
            if keyval in (Gdk.KEY_b, Gdk.KEY_B):
                self.toggle_left_column()
                return True
            if keyval in (Gdk.KEY_z, Gdk.KEY_Z):
                if self.state.undo_page_ink():
                    self._save_checkpoint_soon()
                return True
            if keyval in (Gdk.KEY_plus, Gdk.KEY_equal, Gdk.KEY_KP_Add):
                self.adjust_font(2)
                return True
            if keyval in (Gdk.KEY_minus, Gdk.KEY_KP_Subtract):
                self.adjust_font(-2)
                return True
            if keyval in (Gdk.KEY_0, Gdk.KEY_KP_0):
                if self.state.zoom > 1.01:
                    self.reset_zoom()
                else:
                    self.reset_font_offset()
                return True
            if keyval in (Gdk.KEY_q, Gdk.KEY_Q):
                if self.console_win:
                    self.console_win.close()
                return True
            return False

        if alt:
            if keyval == Gdk.KEY_Left:
                self.pop_history()
                return True
            if keyval == Gdk.KEY_Right:
                self.forward_history()
                return True
            if keyval in (Gdk.KEY_a, Gdk.KEY_A):
                self.toggle_rehearsal_audio()
                return True
            if Gdk.KEY_1 <= keyval <= Gdk.KEY_9:
                self.activate_chip(keyval - Gdk.KEY_1)
                return True

        if keyval == Gdk.KEY_F5:
            self.ensure_audience_live()
            return True

        # PowerPoint-style direct number entry (footer slide numbers; auto-expires after 4 s)
        if not shift and Gdk.KEY_0 <= keyval <= Gdk.KEY_9:
            if len(self.digit_jump_buf) < 4:
                self._set_digit_buf(self.digit_jump_buf + chr(keyval))
            return True
        if not shift and Gdk.KEY_KP_0 <= keyval <= Gdk.KEY_KP_9:
            if len(self.digit_jump_buf) < 4:
                self._set_digit_buf(self.digit_jump_buf + str(keyval - Gdk.KEY_KP_0))
            return True

        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if self.digit_jump_buf:
                target = self.deck.resolve_slide_number(int(self.digit_jump_buf))
                self._set_digit_buf("")
                if shift:
                    self.jump_private(target)
                else:
                    self.jump_to_page(target, push_history=True)
            elif self.state.frozen:
                self.push_to_projector()
            else:
                self.advance_slide(1)
            return True

        if keyval == Gdk.KEY_BackSpace:
            if self.digit_jump_buf:
                self._set_digit_buf(self.digit_jump_buf[:-1])
            elif self.nav_history:
                self.pop_history()
            else:
                self.advance_slide(-1)
            return True

        if keyval == Gdk.KEY_Escape:
            if self.digit_jump_buf:
                self._set_digit_buf("")
                return True
            if self.right_mode == "bank":
                self.set_right_mode("speech")
                return True
            self.state.tool = "pointer"
            self.state.laser_pos = None
            self.state.spotlight_rect = None
            if self.state.screen_blank != "none":
                self.state.screen_blank = "none"
            if self.state.zoom > 1.01:
                self.state.reset_zoom(self.pdf)
            self._update_alert_banner()
            self._update_toolbar_states()
            self.state.notify("overlay")
            return True

        if keyval in (Gdk.KEY_Right, Gdk.KEY_Page_Down, Gdk.KEY_space, Gdk.KEY_n):
            self.advance_slide(1)
            return True
        if keyval in (Gdk.KEY_Left, Gdk.KEY_Page_Up):
            self.advance_slide(-1)
            return True
        if keyval == Gdk.KEY_Home:
            self.jump_to_page(1, push_history=True)
            return True
        if keyval == Gdk.KEY_End:
            self.jump_qa_home(last_formal=shift)
            return True

        if keyval in (Gdk.KEY_j, Gdk.KEY_J, Gdk.KEY_Down):
            if self.right_mode == "bank":
                self._move_bank_selection(1)
            else:
                sn_cur = self.deck.slides[self.state.current_page]
                if self._is_qa_whole_view(sn_cur):
                    adj = self.qa_whole_scroll.get_vadjustment()
                    if adj is not None and adj.get_upper() > adj.get_page_size() + 2:
                        adj.set_value(min(adj.get_upper() - adj.get_page_size(), adj.get_value() + 64.0))
                else:
                    self.step_beat(1)
            return True
        if keyval in (Gdk.KEY_k, Gdk.KEY_K, Gdk.KEY_Up):
            if self.right_mode == "bank":
                self._move_bank_selection(-1)
            else:
                sn_cur = self.deck.slides[self.state.current_page]
                if self._is_qa_whole_view(sn_cur):
                    adj = self.qa_whole_scroll.get_vadjustment()
                    if adj is not None:
                        adj.set_value(max(0.0, adj.get_value() - 64.0))
                else:
                    self.step_beat(-1)
            return True

        if keyval in (Gdk.KEY_q, Gdk.KEY_Q):
            if shift:
                self.toggle_question_expand()
            else:
                self.toggle_slide_qa_mode()
            return True
        if not shift and keyval in (Gdk.KEY_e, Gdk.KEY_E):
            self.start_line_edit(self.beat_idx)
            return True
        if keyval in (Gdk.KEY_i, Gdk.KEY_I):
            self.cycle_index()
            return True

        if keyval == Gdk.KEY_slash:
            self.open_search_dialog()
            return True
        if keyval in (Gdk.KEY_g, Gdk.KEY_G, Gdk.KEY_Tab):
            self.open_grid_dialog()
            return True

        if shift and keyval in (Gdk.KEY_S, Gdk.KEY_s):
            self.swap_monitors()
            return True
        if keyval in (Gdk.KEY_s, Gdk.KEY_S):
            self.set_tool("spotlight")
            return True
        if keyval in (Gdk.KEY_l, Gdk.KEY_L):
            self.set_tool("laser")
            return True
        if keyval in (Gdk.KEY_p, Gdk.KEY_P):
            self.set_tool("pen")
            return True
        if keyval in (Gdk.KEY_h, Gdk.KEY_H):
            self.set_tool("highlighter")
            return True
        if keyval in (Gdk.KEY_a, Gdk.KEY_A):
            self.toggle_arrow_mode()
            return True
        if keyval in (Gdk.KEY_z, Gdk.KEY_Z):
            if shift:
                self.reset_zoom()
            else:
                self.zoom_at_pointer()
            return True
        if keyval in (Gdk.KEY_c, Gdk.KEY_C):
            self._clear_ink_and_save()
            return True
        if keyval in (Gdk.KEY_f, Gdk.KEY_F):
            if shift:
                self.push_to_projector()
            else:
                self.toggle_freeze()
            return True
        if keyval in (Gdk.KEY_b, Gdk.KEY_B, Gdk.KEY_period):
            self.toggle_blackout()
            return True
        if keyval in (Gdk.KEY_w, Gdk.KEY_W):
            self.toggle_whiteout()
            return True
        if keyval == Gdk.KEY_F11 and self.audience_win is not None:
            if self.audience_win.is_fullscreen():
                self.audience_win.unfullscreen()
            else:
                self.audience_win.fullscreen()
            return True

        if keyval == Gdk.KEY_bracketleft:
            self.adjust_font(-2)
            return True
        if keyval == Gdk.KEY_bracketright:
            self.adjust_font(2)
            return True
        if keyval in (Gdk.KEY_d, Gdk.KEY_D):
            self.toggle_theme()
            return True
        if keyval in (Gdk.KEY_m, Gdk.KEY_M):
            self.toggle_auto_beat()
            return True
        if keyval in (Gdk.KEY_v, Gdk.KEY_V):
            self.cycle_layout_mode(reverse=shift)
            return True
        if keyval in (Gdk.KEY_r, Gdk.KEY_R):
            self.reset_answer_timer()
            return True
        if not shift and keyval in (Gdk.KEY_t, Gdk.KEY_T):
            self.toggle_timer()
            return True
        if keyval in (Gdk.KEY_question, Gdk.KEY_F1):
            self.open_help_dialog()
            return True

        return False

    # -------------------------------------------------------------------------
    # Link hover descriptions for the speaker canvas
    # -------------------------------------------------------------------------
    def _describe_link(self, lk: Any) -> str:
        t = getattr(lk, "target_page", None)
        if not t:
            uri = getattr(lk, "uri", None)
            return f"Ctrl+Click to open {uri}" if uri else (getattr(lk, "label", "") or "Link")
        sn = self.deck.slides.get(int(t))
        title = sn.title if sn else ""
        badge = self.deck.format_page_badge(int(t))
        if int(t) <= self.deck.formal_count:
            return f"⤺ Return to {badge} · {title}"
        return f"→ {badge} · {title}"

    # -------------------------------------------------------------------------
    # Automated Pixel-Exact Snapshot Self-Test (Headless / Broadway QA)
    # -------------------------------------------------------------------------
    def _snapshot_widget_to_png(self, widget: Gtk.Widget, out_path: Path) -> bool:
        w = widget.get_width()
        h = widget.get_height()
        if w < 100 or h < 100:
            return False
        paintable = Gtk.WidgetPaintable.new(widget)
        snap = Gtk.Snapshot.new()
        paintable.snapshot(snap, float(w), float(h))
        node = snap.to_node()
        if node is None:
            return False
        native = widget.get_native()
        renderer = native.get_renderer() if native is not None else None
        if renderer is None:
            renderer = Gsk.CairoRenderer.new()
            renderer.realize(None)
        rect = Graphene.Rect().init(0.0, 0.0, float(w), float(h))
        tex = renderer.render_texture(node, rect)
        tex.save_to_png(str(out_path))
        return out_path.is_file()

    def _run_self_test_sequence(self) -> bool:
        assert self.self_test_dir is not None
        out_dir = self.self_test_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        if (
            self.console_win is None
            or self.audience_win is None
            or self.console_win.get_width() < 200
            or self.audience_win.get_width() < 200
        ):
            GLib.timeout_add(150, self._run_self_test_sequence)
            return False

        code_pg = self.deck.code_to_page if isinstance(getattr(self.deck, "code_to_page", None), dict) else {}

        def by_code(code: str, fallback: int) -> int:
            return code_pg.get(code) or next((pg for pg, sn in self.deck.slides.items() if sn.code == code), fallback)

        p_a05 = by_code("A-05", 141)
        p_a26 = by_code("A-26", 162)
        p_a14 = by_code("A-14", 150)
        p_38 = self.deck.resolve_slide_number(37)
        steps = [
            ("01_formal_speech_xl_p011", 11, 2, "speech", "none"),
            ("02_formal_slide_qa_p021", 21, 1, "slide_qa", "spotlight"),
            ("03_qa_bank_full", 21, 0, "bank", "bank_math_dark"),
            ("03b_qa_bank_math_light", 21, 0, "bank", "bank_math_light"),
            (f"04_appendix_a05_p{p_a05}", p_a05, 1, "speech", "ink_laser"),
            (f"05_appendix_a26_p{p_a26}_light", p_a26, 2, "speech", "light"),
            (f"06_zen_p{p_38:03d}", p_38, 2, "speech", "zen"),
            (f"07_frozen_preview_p{p_a14}", p_a14, 0, "speech", "frozen"),
        ]
        idx_state = {"i": 0}

        def run_step() -> bool:
            i = idx_state["i"]
            if i >= len(steps):
                self._force_closing = True
                if self.console_win:
                    self.console_win.close()
                return False

            name, pg, beat, rmode, effect = steps[i]
            self.dark_mode = effect not in ("light", "bank_math_light")
            self._apply_notes_theme_classes()
            if self.state.frozen and effect != "frozen":
                self.state.set_frozen(False)
            want_layout = "zen" if effect == "zen" else "xl"
            if self.layout_mode != want_layout:
                self.layout_mode = want_layout
                self._user_dragged_divider = False
                self._last_geom_w = -1
                self._apply_layout_visibility()
                self._schedule_geometry_sync()
            if effect == "frozen":
                self.jump_to_page(p_38, push_history=True)
                self.state.set_frozen(True)
                self.jump_private(pg)
            else:
                self.jump_to_page(pg, push_history=True)
            self.set_right_mode(rmode)
            if effect in ("bank_math_dark", "bank_math_light"):
                target_qid = "Q27" if effect == "bank_math_dark" else "GPUsim Q12"
                target_dom = "All" if effect == "bank_math_dark" else "GPUsim"
                self._set_bank_domain_filter(target_dom)
                q_ent = next((e for e in self.deck.qa_bank if e.qid == target_qid), None)
                if q_ent is not None:
                    self.open_bank_entry(q_ent)
            self.timer_running = True
            formal = pg <= self.deck.formal_count
            self.elapsed_sec = 390.0 if formal else 2710.0
            self.slide_elapsed_sec = 14.0 if formal else 36.0
            self._last_tick_ts = time.monotonic()

            sents = self._active_sentences(self.deck.slides[pg])
            self.beat_idx = min(beat, max(0, len(sents) - 1))
            self._update_beat_highlight(scroll_into_view=True)
            self._update_clock_and_pace_labels()

            self.state.strokes.clear()
            self.state.laser_pos = None
            self.state.spotlight_rect = None
            self.state.tool = "pointer"
            if effect == "ink_laser":
                self.state.tool = "laser"
                self.state.laser_pos = (0.31, 0.56)
                self.state.strokes[pg] = [
                    InkStroke(
                        points=[(0.46, 0.68), (0.72, 0.68), (0.72, 0.77), (0.46, 0.77), (0.46, 0.68)],
                        rgba=(0.08, 0.80, 0.65, 0.92),
                        width_rel=0.0042,
                    )
                ]
            elif effect == "spotlight":
                self.state.tool = "spotlight"
                self.state.spotlight_rect = (0.06, 0.24, 0.94, 0.62)

            self._update_toolbar_states()
            self.state.notify("slide")
            if self.console_win:
                self.console_win.present()
                self.console_win.queue_draw()
            if self.audience_win:
                self.audience_win.queue_draw()

            attempts = {"n": 0}

            def capture() -> bool:
                ok_c = False
                if self.console_win is not None:
                    ok_c = self._snapshot_widget_to_png(self.console_win, out_dir / f"{name}_console.png")
                    if not ok_c and self.console_win.get_child() is not None:
                        ok_c = self._snapshot_widget_to_png(self.console_win.get_child(), out_dir / f"{name}_console.png")
                ok_a = (
                    self._snapshot_widget_to_png(self.audience_win, out_dir / f"{name}_audience.png")
                    if self.audience_win is not None
                    else False
                )
                if (not ok_c or not ok_a) and attempts["n"] < 26:
                    attempts["n"] += 1
                    if self.console_win is not None:
                        self.console_win.queue_draw()
                    if self.audience_win is not None:
                        self.audience_win.queue_draw()
                    GLib.timeout_add(110, capture)
                    return False
                idx_state["i"] += 1
                GLib.timeout_add(140, run_step)
                return False

            GLib.timeout_add(320, capture)
            return False

        GLib.timeout_add(150, run_step)
        return False


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_pdf = Path(__file__).resolve().parents[1] / "final_defense_slides.pdf"
    p = argparse.ArgumentParser(
        description="HyprBeamer v2.1 — Native GTK4 + Poppler PDF Presenter Studio (PPT 演讲者模式) for CachyOS + Hyprland"
    )
    p.add_argument("pdf", nargs="?", type=Path, default=default_pdf, help="Path to Beamer PDF deck")
    p.add_argument("-p", "--page", type=int, default=None, help="Initial 1-based PDF page (default: 1)")
    p.add_argument(
        "-q",
        "--quota",
        choices=["40m", "45m", "49m", "30m"],
        default=DEFAULT_QUOTA,
        help="Pace plan: 40m target (default, inside the 45m limit), 45m limit, 49m verbatim (1:1 transcript), 30m fast",
    )
    p.add_argument(
        "-w",
        "--windowed",
        action="store_true",
        help="Rehearsal mode: keep Audience Stage in a movable window instead of auto-fullscreening",
    )
    p.add_argument("--resume", action="store_true", help="Automatically resume last saved slide/timer/ink session")
    p.add_argument("--fresh", action="store_true", help="Ignore any saved session checkpoint")
    p.add_argument("--font-size", type=int, default=20, help="Classic-layout teleprompter font size in pt (default: 20)")
    p.add_argument("--light", action="store_true", help="Start in the Light Paper theme instead of Dark Stage")
    p.add_argument(
        "--layout",
        choices=list(LAYOUT_MODES),
        default="xl",
        help="Console layout: xl = Prompter XL (default), zen = teleprompter only, classic = 45/55 split",
    )
    p.add_argument("--audience-monitor", default=None, metavar="CONNECTOR", help="Force the projector output (e.g. HDMI-A-1)")
    p.add_argument("--speaker-monitor", default=None, metavar="CONNECTOR", help="Force the speaker console output (e.g. eDP-1)")
    p.add_argument(
        "--extend-monitors",
        action="store_true",
        help="Ensure Hyprland configures external room projector as an extended 1.0x monitor (not mirrored)",
    )
    p.add_argument(
        "--self-test-screenshots",
        type=Path,
        default=None,
        help="Internal QA mode: render Console + Audience PNG snapshots across representative modes and exit",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    ensure_wayland_hyprland_env()

    if args.extend_monitors:
        HyprlandController().ensure_extended_projector()

    app = HyprBeamerApp(
        pdf_path=args.pdf,
        start_page=args.page if args.page is not None else 1,
        page_explicit=args.page is not None,
        quota_mode=args.quota,
        rehearsal_windowed=args.windowed,
        font_size_pt=args.font_size,
        dark_mode=not args.light,
        resume_session=args.resume,
        fresh_session=args.fresh,
        self_test_dir=args.self_test_screenshots,
        layout_mode=args.layout,
        audience_monitor=args.audience_monitor,
        speaker_monitor=args.speaker_monitor,
    )
    return app.run([])


if __name__ == "__main__":
    raise SystemExit(main())
