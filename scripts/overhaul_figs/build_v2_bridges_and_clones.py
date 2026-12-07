#!/usr/bin/env python3
"""
Build v2 bridge slides and progressive clones for the final-defense overhaul.

Task A  (pure SVG -> PDF, rsvg-convert, Liberation Sans, 0 Type-3 fonts)
    figures/v2_svg/br_tabrd_to_cpu_step{1,2}.svg
    figures/v2_pdf/v2_br_tabrd_to_cpu_step{1,2}.pdf   (158.8 mm x 78.2 mm)
    figures/v2_png/v2_br_tabrd_to_cpu_step{1,2}.png   (150 DPI)

    Step 1: left half active  (Tab-RD scope limits: deep reuse, cold streams, arrival timing)
            right half hidden
    Step 2: left half dimmed to 0.32 contrast, right half active
            (Part II memory-only replay -> Part III out-of-order CPU replay + real IPC trace)

Task B  (vector clones of author figures via pdflatex + TikZ, no rasterization)
    figures/v2_pdf/cl_*_step{k}.pdf  (158.8 mm x 75.2 mm, source aspect ratio kept, centred)
    figures/v2_png/cl_*_step{k}.png  (150 DPI)

    Zone states per step:  show (untouched) | dim (white, fill opacity 0.68) | hide (white, opacity 1.0)
    Zone split lines were chosen on measured all-white gutters of every source figure
    (see `_verify_gutter`), so no mask edge crosses any text, border or header.

Only system python3 + rsvg-convert + pdflatex + pdftoppm + pdffonts are required.
"""

from __future__ import annotations

import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence
from xml.sax.saxutils import escape

FINAL_ROOT = Path(__file__).resolve().parents[2]
PRES_ROOT = FINAL_ROOT.parent
SVG_DIR = FINAL_ROOT / "figures" / "v2_svg"
PDF_DIR = FINAL_ROOT / "figures" / "v2_pdf"
PNG_DIR = FINAL_ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

TABRD_FIG = PRES_ROOT / "tabrd_opening" / "figures"
GPUSIM_FIG = PRES_ROOT / "gpusim_opening" / "figures"
VITA_FIG = PRES_ROOT / "vitabeta_opening" / "figures"
VITA_NPZ = PRES_ROOT / "vitabeta_opening" / "papers" / "sota_sources_and_decks" / "miner2_vitabeta_real_data_bundle.npz"

# ----------------------------------------------------------------------------------------------
# Palette (identical to common_canvas.py)
# ----------------------------------------------------------------------------------------------
NAVY = "#003366"
INK = "#0F172A"
SLATE = "#334155"
MUTED = "#64748B"
BORDER = "#CBD5E1"
LIGHT_BG = "#F8FAFC"
SOFT_SLATE = "#F1F5F9"
SOFT_BLUE = "#EFF6FF"
PALE_BLUE = "#DBEAFE"
TEAL = "#0D8A72"
DARK_TEAL = "#065F46"
SOFT_TEAL = "#ECFDF5"
PALE_TEAL = "#D1FAE5"
ORANGE = "#D95F0E"
DARK_ORG = "#9A3412"
SOFT_AMBER = "#FEF3C7"
CRIMSON = "#DC2626"
DARK_RED = "#991B1B"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
PURPLE = "#4F46E5"
SOFT_PURP = "#EEF2FF"

# ==============================================================================================
# Task A: SVG bridge slide
# ==============================================================================================
VB_W, VB_H = 1588, 782          # viewBox units = 0.1 mm
MIN_FONT = 22               # numbers/indices; word labels (>=3 letters) need >= 24
MAX_WORDS = 4

# Approximate Arial / Liberation Sans advance widths (1/1000 em) for label-fit QA.
_W_REG = {**{c: 556 for c in "0123456789abdeghnopqu"}, **{c: 500 for c in "cksvxyzJ"},
          "f": 278, "i": 222, "j": 222, "l": 222, "m": 833, "r": 333, "t": 278, "w": 722,
          **{c: 667 for c in "ABEKPSVXY"}, **{c: 722 for c in "CDHNRU"}, **{c: 778 for c in "GOQ"},
          "F": 611, "T": 611, "Z": 611, "I": 278, "L": 556, "M": 833, "W": 944,
          " ": 278, "-": 333, ".": 278, ",": 278, ":": 278, "/": 278, "(": 333, ")": 333,
          "+": 584, "=": 584, "<": 584, ">": 584, "%": 889, "\u00d7": 584, "\u2192": 1000,
          "\u2026": 1000, "\u00b7": 278}
_W_BOLD = {**{c: 556 for c in "0123456789aceksvxyJ"}, **{c: 611 for c in "bdghnopqu"},
           "f": 333, "i": 278, "j": 278, "l": 278, "m": 889, "r": 389, "t": 333, "w": 778, "z": 500,
           **{c: 722 for c in "ABCDHKNRU"}, **{c: 667 for c in "EPSVXY"}, **{c: 778 for c in "GOQ"},
           "F": 611, "T": 611, "Z": 611, "I": 278, "L": 611, "M": 833, "W": 944,
           " ": 278, "-": 333, ".": 278, ",": 278, ":": 333, "/": 278, "(": 333, ")": 333,
           "+": 584, "=": 584, "<": 584, ">": 584, "%": 889, "\u00d7": 584, "\u2192": 1000,
           "\u2026": 1000, "\u00b7": 278}


def text_width(s: str, size: float, bold: bool) -> float:
    table = _W_BOLD if bold else _W_REG
    return sum(table.get(ch, 600) for ch in s) * size / 1000.0


def word_count(s: str) -> int:
    return sum(1 for tok in s.split() if re.search(r"[A-Za-z0-9]", tok))


@dataclass
class TextBox:
    s: str
    x0: float
    y0: float
    x1: float
    y1: float
    group: str


class Svg:
    """Tiny SVG writer that also records every label for automated layout QA."""

    def __init__(self) -> None:
        self.parts: dict[str, list[str]] = {"left": [], "right": [], "overlay": []}
        self.group = "left"
        self.labels: list[TextBox] = []

    # -- primitives --------------------------------------------------------------------------
    def add(self, s: str) -> None:
        self.parts[self.group].append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1.6, rx=0, dash=None, opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')

    def line(self, x1, y1, x2, y2, stroke=SLATE, sw=2.0, dash=None, marker=None, cap="butt"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#ah-{marker})"' if marker else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{d}{m}/>')

    def path(self, d, stroke=SLATE, sw=2.0, fill="none", dash=None, marker=None, join="round"):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#ah-{marker})"' if marker else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linejoin="{join}" stroke-linecap="round"{ds}{m}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=1.6):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=19, bold=False, color=INK, anchor="start", italic=False, record=True):
        floor = 24 if re.search(r"[A-Za-z]{3,}", s) else 22   # words >= 24, numbers/indices >= 22
        assert size >= floor, f"font {size} < {floor} units: {s!r}"
        assert "!" not in s and "\u2014" not in s, f"banned glyph in {s!r}"
        if record:
            assert word_count(s) <= MAX_WORDS, f">{MAX_WORDS} words: {s!r}"
            w = text_width(s, size, bold)
            x0 = {"start": x, "middle": x - w / 2.0, "end": x - w}[anchor]
            self.labels.append(TextBox(s, x0, y - 0.74 * size, x0 + w, y + 0.22 * size, self.group))
        wt = ' font-weight="bold"' if bold else ""
        it = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{wt}{it} fill="{color}" '
                 f'text-anchor="{anchor}">{escape(s)}</text>')

    # -- composites --------------------------------------------------------------------------
    def check(self, x, y, color=TEAL, s=1.0):
        self.path(f"M{x:.1f},{y:.1f} l{6*s:.1f},{7*s:.1f} l{12*s:.1f},{-15*s:.1f}", stroke=color, sw=3.2)

    def cross(self, cx, cy, r=7, color=CRIMSON, sw=3.0):
        self.line(cx - r, cy - r, cx + r, cy + r, stroke=color, sw=sw, cap="round")
        self.line(cx - r, cy + r, cx + r, cy - r, stroke=color, sw=sw, cap="round")

    def box_label(self, x, y, w, h, s, fill, stroke, color=INK, size=18, bold=True, rx=6, sw=1.8, dash=None):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)
        self.text(x + w / 2.0, y + h / 2.0 + 0.36 * size, s, size=size, bold=bold, color=color, anchor="middle")
        assert text_width(s, size, bold) <= w - 4, f"label overflows box: {s!r}"

    def badge(self, x, y, w, h, s, fill=NAVY, size=24):
        self.rect(x, y, w, h, fill=fill, rx=6)
        self.text(x + w / 2.0, y + h / 2.0 + 0.36 * size, s, size=size, bold=True, color="#FFFFFF", anchor="middle")

    def num_dot(self, cx, cy, s, fill=NAVY):
        self.circle(cx, cy, 16, fill=fill)
        self.text(cx, cy + 8, s, size=22, bold=True, color="#FFFFFF", anchor="middle")

    # -- output --------------------------------------------------------------------------------
    def render(self, step: int | str) -> str:
        defs = []
        for name, col in (("navy", NAVY), ("teal", TEAL), ("red", CRIMSON), ("orange", ORANGE),
                          ("slate", SLATE), ("muted", MUTED)):
            defs.append(
                f'<marker id="ah-{name}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="13" '
                f'markerHeight="13" markerUnits="userSpaceOnUse" orient="auto">'
                f'<path d="M0,0.6 L10,5 L0,9.4 Z" fill="{col}"/></marker>')
        defs.append(
            '<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" '
            'patternTransform="rotate(45)"><rect width="12" height="12" fill="#FEE2E2"/>'
            '<line x1="0" y1="0" x2="0" y2="12" stroke="#F87171" stroke-width="3"/></pattern>')
        body = ['<rect x="0" y="0" width="1588" height="782" fill="#FFFFFF"/>']
        body.append('<g id="left">' + "".join(self.parts["left"]) + "</g>")
        if step == 2:
            # Already-spoken left half: white veil (opacity 0.68) -> content at 0.32 contrast.
            body.append('<rect x="0" y="0" width="797" height="782" fill="#FFFFFF" opacity="0.68"/>')
            body.append('<g id="right">' + "".join(self.parts["right"]) + "</g>")
        elif step == "full":
            # Standalone 1-page bridge slide: both left and right halves at full 1.0 contrast.
            body.append('<g id="right">' + "".join(self.parts["right"]) + "</g>")
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
            f'viewBox="0 0 {VB_W} {VB_H}" font-family="Liberation Sans">\n'
            "<defs>" + "".join(defs) + "</defs>\n" + "\n".join(body) + "\n</svg>\n"
        )


# ----------------------------------------------------------------------------------------------
# Minimal .npy reader (float64 1-D) so the script runs on the system python without numpy.
# ----------------------------------------------------------------------------------------------
def load_npz_f8(path: Path, key: str) -> list[float]:
    with zipfile.ZipFile(path) as zf:
        raw = zf.read(f"{key}.npy")
    assert raw[:6] == b"\x93NUMPY", "not an npy payload"
    major = raw[6]
    if major == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    header = raw[off:off + hlen].decode("latin1")
    assert "'<f8'" in header and "'fortran_order': False" in header, header
    n = int(re.search(r"'shape': \((\d+),?\)", header).group(1))
    data = raw[off + hlen:]
    return list(struct.unpack(f"<{n}d", data[: 8 * n]))


def x264_phase_split(ipc: Sequence[float], jump: float = 0.30) -> tuple[list[int], float]:
    """Intervals (i -> i+1) whose IPC jumps by more than `jump` are phase shifts."""
    shifts = [i for i in range(len(ipc) - 1) if abs(ipc[i + 1] - ipc[i]) > jump]
    frac_shift = len(shifts) / float(len(ipc) - 1)
    return shifts, frac_shift


# ----------------------------------------------------------------------------------------------
# Left half: Tab-RD scope limits
# ----------------------------------------------------------------------------------------------
L_X0, L_X1 = 16, 778        # left half card extent
DIV_X = 398                 # scope-boundary divider (inside | outside)
ROW_Y = (96, 324, 552)
ROW_H = 222
FW = 24                     # word-label floor (viewBox units = 0.1 mm)
FN = 22                     # number / index floor


def draw_left(svg: Svg) -> None:
    svg.group = "left"
    # Header
    svg.rect(L_X0, 10, L_X1 - L_X0, 48, fill=SOFT_BLUE, rx=8)
    svg.line(L_X0 + 4, 58, L_X1 - 4, 58, stroke=NAVY, sw=2.2)
    svg.badge(26, 19, 54, 30, "II", size=FW)
    svg.text(94, 44, "Tab-RD Scope Limits", size=28, bold=True, color=NAVY)

    # Column headers
    svg.text((L_X0 + DIV_X) / 2.0 + 6, 86, "Inside Scope", size=FW, bold=True, color=DARK_TEAL, anchor="middle")
    svg.text((DIV_X + L_X1) / 2.0, 86, "Outside Scope", size=FW, bold=True, color=DARK_RED, anchor="middle")

    for y0 in ROW_Y:
        svg.rect(L_X0, y0, L_X1 - L_X0, ROW_H, fill=LIGHT_BG, stroke=BORDER, sw=1.4, rx=10)
    # Scope boundary divider through all rows
    svg.line(DIV_X, 66, DIV_X, ROW_Y[2] + ROW_H - 6, stroke=CRIMSON, sw=2.4, dash="8 6")

    titles = ("Deep Reuse", "Strided Streams", "Arrival Timing")
    for k, (y0, t) in enumerate(zip(ROW_Y, titles)):
        svg.num_dot(42, y0 + 24, str(k + 1))
        svg.text(66, y0 + 33, t, size=FW, bold=True, color=INK)

    # ---------------- Row 1: 64-slot stack vs. overflowing tile ----------------
    y0 = ROW_Y[0]
    svg.text(214, y0 + 70, "64-Slot Stack (4 KB)", size=FW, bold=True, color=DARK_TEAL, anchor="middle")
    slots = ["1", "2", "3", "\u2026", "62", "63", "64"]
    for i, s in enumerate(slots):
        x = 36 + i * 51
        if s == "\u2026":
            svg.text(x + 22, y0 + 106, s, size=FN, bold=True, color=DARK_TEAL, anchor="middle")
        else:
            svg.box_label(x, y0 + 80, 46, 38, s, fill=PALE_TEAL, stroke=TEAL, color=DARK_TEAL, size=FN, rx=5)
    svg.check(140, y0 + 140, color=TEAL)
    svg.text(168, y0 + 147, "Exact Hit", size=FW, bold=True, color=DARK_TEAL)

    svg.text(588, y0 + 70, "Reuse Beyond 4 KB", size=FW, bold=True, color=DARK_RED, anchor="middle")
    ghost = [("65", 56), ("\u2026", 34), ("512", 62), ("\u2026", 34), ("4096", 76)]
    x = 422
    for s, w in ghost:
        if s == "\u2026":
            svg.text(x + w / 2.0, y0 + 106, s, size=FN, bold=True, color=MUTED, anchor="middle")
        else:
            svg.box_label(x, y0 + 80, w, 38, s, fill="#FFFFFF", stroke=MUTED, color=MUTED, size=FN, rx=5, dash="5 4")
        x += w + 10
    svg.text(588, y0 + 147, "Untracked Distances", size=FW, bold=False, color=MUTED, anchor="middle")

    # Tile bar spanning the boundary
    ty, th = y0 + 160, 46
    svg.rect(36, ty, DIV_X - 36, th, fill=SOFT_AMBER, stroke="none")
    svg.rect(DIV_X, ty, 730 - DIV_X, th, fill="url(#hatch)", stroke="none")
    svg.path(f"M36,{ty} H730 L756,{ty + th / 2} L730,{ty + th} H36 Z", stroke=ORANGE, sw=2.2)
    svg.text(217, ty + 31, "32-256 KB Tile", size=FW, bold=True, color=DARK_ORG, anchor="middle")
    svg.rect(462, ty + 8, 212, 30, fill="#FFFFFF", stroke="none", rx=5, opacity=0.94)
    svg.text(568, ty + 31, "Raw Digits Lost", size=FW, bold=True, color=DARK_RED, anchor="middle")

    # ---------------- Row 2: 64B line sweep vs. cold-stream scatter ----------------
    y0 = ROW_Y[1]
    svg.text(214, y0 + 70, "64B Line (16 \u00d7 4B)", size=FW, bold=True, color=DARK_TEAL, anchor="middle")
    cw = 21.5
    for i in range(16):
        x = 38 + i * cw
        miss = i == 0
        svg.rect(x, y0 + 80, cw - 2.5, 36, fill=PALE_RED if miss else PALE_TEAL,
                 stroke=CRIMSON if miss else TEAL, sw=1.6, rx=3)
    # brace under cells 1..15
    bx0, bx1, by = 38 + cw, 38 + 16 * cw - 2.5, y0 + 122
    bm = (bx0 + bx1) / 2.0
    svg.path(f"M{bx0:.1f},{by} q0,8 8,8 H{bm - 8:.1f} q8,0 8,8 q0,-8 8,-8 H{bx1 - 8:.1f} q8,0 8,-8",
             stroke=TEAL, sw=2.0)
    svg.text(bm, y0 + 164, "+4..60B: 15 Hits", size=FW, bold=True, color=DARK_TEAL, anchor="middle")
    # leader from the first cell to its label
    svg.line(47.5, y0 + 118, 47.5, y0 + 196, stroke=CRIMSON, sw=2.0)
    svg.line(47.5, y0 + 196, 60, y0 + 196, stroke=CRIMSON, sw=2.0)
    svg.text(66, y0 + 204, "+0B Cold Miss", size=FW, bold=True, color=DARK_RED)

    svg.text(588, y0 + 70, "Cold Stream", size=FW, bold=True, color=DARK_RED, anchor="middle")
    for ry, who, col, fill, ids, mk in (
        (y0 + 80, "Real", DARK_TEAL, PALE_TEAL, ("57", "58", "59"), "teal"),
        (y0 + 132, "Tab-RD", DARK_RED, PALE_RED, ("57", "91", "14"), "red"),
    ):
        svg.text(412, ry + 27, who, size=FW, bold=True, color=col)
        for j, s in enumerate(ids):
            x = 518 + j * 86
            svg.box_label(x, ry, 60, 38, s, fill=fill, stroke=TEAL if mk == "teal" else CRIMSON,
                          color=col, size=FN, rx=5)
            if j < 2:
                svg.line(x + 62, ry + 19, x + 84, ry + 19, stroke=TEAL if mk == "teal" else CRIMSON,
                         sw=2.2, marker=mk)
    svg.text(588, y0 + 204, "Block IDs Scatter", size=FW, bold=True, color=DARK_RED, anchor="middle")

    # ---------------- Row 3: compute gaps (Q = 0) vs. IC = t bursts ----------------
    y0 = ROW_Y[2]
    svg.text(214, y0 + 70, "Real Spacing", size=FW, bold=True, color=DARK_TEAL, anchor="middle")
    svg.box_label(36, y0 + 80, 88, 38, "Miss 1", fill=SOFT_AMBER, stroke=ORANGE, color=DARK_ORG, size=FW, bold=False)
    svg.box_label(128, y0 + 80, 166, 38, "100 ALU Ops", fill=PALE_TEAL, stroke=TEAL, color=DARK_TEAL, size=FW, bold=False)
    svg.box_label(298, y0 + 80, 88, 38, "Miss 2", fill=SOFT_AMBER, stroke=ORANGE, color=DARK_ORG, size=FW, bold=False)
    svg.line(36, y0 + 126, 388, y0 + 126, stroke=MUTED, sw=1.8, marker="muted")

    svg.text(588, y0 + 70, "Tab-RD: IC = t", size=FW, bold=True, color=DARK_RED, anchor="middle")
    for j in range(3):
        svg.box_label(450 + j * 92, y0 + 80, 88, 38, f"Miss {j + 1}", fill=SOFT_AMBER, stroke=CRIMSON,
                      color=DARK_RED, size=FW, bold=False)
    svg.line(414, y0 + 126, 764, y0 + 126, stroke=MUTED, sw=1.8, marker="muted")

    for cx0, filled in ((36, False), (414, True)):
        svg.text(cx0, y0 + 160, "Queue", size=FW, bold=True, color=SLATE)
        for j in range(4):
            svg.rect(cx0 + 96 + j * 44, y0 + 138, 38, 30,
                     fill=PALE_RED if filled else "#FFFFFF", stroke=CRIMSON if filled else SLATE, sw=1.6, rx=3)
    svg.box_label(150, y0 + 178, 120, 34, "Q = 0", fill=SOFT_TEAL, stroke=TEAL, color=DARK_TEAL, size=FW)
    svg.box_label(510, y0 + 178, 190, 34, "Queue Stall", fill=PALE_RED, stroke=CRIMSON, color=DARK_RED, size=FW)


# ----------------------------------------------------------------------------------------------
# Right half: Part II memory trace -> Part III out-of-order CPU replay
# ----------------------------------------------------------------------------------------------
R_X0, R_X1 = 810, 1572


def draw_right(svg: Svg, ipc: list[float]) -> dict:
    svg.group = "right"
    svg.line(794, 14, 794, 770, stroke=BORDER, sw=2.0, dash="6 6")

    # Header
    svg.rect(R_X0, 10, R_X1 - R_X0, 48, fill=SOFT_TEAL, rx=8)
    svg.line(R_X0 + 4, 58, R_X1 - 4, 58, stroke=TEAL, sw=2.2)
    svg.badge(820, 19, 104, 30, "II \u2192 III", fill=TEAL, size=FW)
    svg.text(938, 44, "Memory Trace to CPU", size=28, bold=True, color=DARK_TEAL)

    # ---------------- Part II card ----------------
    svg.rect(R_X0, 66, R_X1 - R_X0, 198, fill=LIGHT_BG, stroke=BORDER, sw=1.4, rx=10)
    svg.badge(822, 76, 46, 30, "II", size=FW)
    svg.text(880, 100, "5-Col Memory Trace", size=FW, bold=True, color=NAVY)
    cols = ["IC", "Op", "Addr", "Size", "PC"]
    row = ["1", "R", "3672", "8B", "1726"]
    tx, cw = 826, 66
    for j, c in enumerate(cols):
        svg.rect(tx + j * cw, 116, cw, 32, fill=NAVY, stroke="#FFFFFF", sw=1.0)
        svg.text(tx + j * cw + cw / 2, 140, c, size=FW, bold=True, color="#FFFFFF", anchor="middle")
    for j, v in enumerate(row):
        svg.rect(tx + j * cw, 148, cw, 32, fill="#FFFFFF", stroke=BORDER, sw=1.0)
        svg.text(tx + j * cw + cw / 2, 172, v, size=FN, color=SLATE, anchor="middle")
    svg.line(tx + 5 * cw + 4, 148, 1184, 148, stroke=NAVY, sw=2.4, marker="navy")
    for x, w, s in ((1186, 90, "L1"), (1304, 90, "L2"), (1422, 134, "DRAM")):
        svg.box_label(x, 120, w, 56, s, fill=SOFT_BLUE, stroke=NAVY, color=NAVY, size=26)
    svg.line(1278, 148, 1302, 148, stroke=NAVY, sw=2.4, marker="navy")
    svg.line(1396, 148, 1420, 148, stroke=NAVY, sw=2.4, marker="navy")

    pills = ["No Branch Pred", "No ROB", "No Prefetch"]
    widths = [text_width(p, FW, True) + 56 for p in pills]
    gap = 16
    px = (R_X0 + R_X1) / 2.0 - (sum(widths) + gap * 2) / 2.0
    for p, w in zip(pills, widths):
        svg.rect(px, 200, w, 42, fill="#FFFFFF", stroke=MUTED, sw=1.6, rx=21, dash="5 4")
        svg.cross(px + 22, 221, r=7, color=CRIMSON, sw=3.0)
        svg.text(px + 40, 230, p, size=FW, bold=True, color=SLATE)
        px += w + gap

    # Bridge arrow
    svg.line(1000, 266, 1000, 302, stroke=ORANGE, sw=4.0, marker="orange")
    svg.text(1022, 293, "Add Full CPU Core", size=FW, bold=True, color=DARK_ORG)

    # ---------------- Part III card ----------------
    svg.rect(R_X0, 306, R_X1 - R_X0, 468, fill=LIGHT_BG, stroke=BORDER, sw=1.4, rx=10)
    svg.badge(822, 316, 56, 30, "III", fill=TEAL, size=FW)
    svg.text(890, 340, "Out-of-Order CPU Replay", size=FW, bold=True, color=DARK_TEAL)

    # 64B instruction trace record (ChampSim layout: 8+2+6+16+32 = 64 B)
    svg.text(826, 382, "64B Trace", size=FW, bold=True, color=INK)
    fields = [("PC 8B", 92), ("Branch 2B", 126), ("Regs 6B", 108), ("Store 16B", 136), ("Load 32B", 138)]
    fx = 956
    for s, w in fields:
        svg.box_label(fx, 356, w, 38, s, fill=SOFT_BLUE, stroke=NAVY, color=NAVY, size=FW, bold=False, rx=0, sw=1.4)
        fx += w
    assert fx == 1556

    # Stacked cores (3 back frames + front core)
    fx0, fy0, fw, fh = 826, 432, 372, 244
    for i in (3, 2, 1):
        svg.rect(fx0 + 12 * i, fy0 - 10 * i, fw, fh, fill="#FFFFFF", stroke=MUTED, sw=1.4, rx=8, dash="5 4")
    svg.rect(fx0, fy0, fw, fh, fill="#FFFFFF", stroke=NAVY, sw=2.0, rx=8)
    svg.line(914, 396, 914, 470, stroke=NAVY, sw=2.4, marker="navy")

    # Front end + ROB ring
    svg.rect(840, 472, 146, 66, fill=SOFT_PURP, stroke=PURPLE, sw=1.8, rx=6)
    svg.text(913, 499, "TAGE", size=FW, bold=True, color=PURPLE, anchor="middle")
    svg.text(913, 527, "Branch Pred", size=FW, bold=False, color=PURPLE, anchor="middle")
    svg.line(988, 505, 1000, 505, stroke=NAVY, sw=2.2, marker="navy")
    svg.box_label(1002, 484, 98, 42, "Rename", fill=SOFT_BLUE, stroke=NAVY, color=NAVY, size=FW, bold=False)
    svg.line(1102, 505, 1112, 505, stroke=NAVY, sw=2.2, marker="navy")
    cx, cy, r_out, r_in = 1148, 505, 35, 22
    nseg = 16
    for k in range(nseg):
        a0 = 2 * math.pi * k / nseg - math.pi / 2 + 0.03
        a1 = 2 * math.pi * (k + 1) / nseg - math.pi / 2 - 0.03
        p = [(cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)),
             (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)),
             (cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)),
             (cx + r_in * math.cos(a0), cy + r_in * math.sin(a0))]
        busy = k < 11
        svg.path(f"M{p[0][0]:.1f},{p[0][1]:.1f} A{r_out},{r_out} 0 0 1 {p[1][0]:.1f},{p[1][1]:.1f} "
                 f"L{p[2][0]:.1f},{p[2][1]:.1f} A{r_in},{r_in} 0 0 0 {p[3][0]:.1f},{p[3][1]:.1f} Z",
                 stroke=TEAL, sw=1.2, fill=PALE_TEAL if busy else "#FFFFFF")
    svg.path(f"M{cx - 13:.1f},{cy + 2:.1f} A13,13 0 1 1 {cx + 2:.1f},{cy + 13:.1f}", stroke=DARK_TEAL, sw=2.0,
             marker="teal")
    svg.text(1188, 461, "512-Entry ROB", size=FW, bold=True, color=DARK_TEAL, anchor="end")

    # Private caches with prefetchers (loads leave the ROB for L1D)
    svg.path(f"M{cx:.1f},{cy + r_out + 1:.1f} V552 H904 V566", stroke=NAVY, sw=2.2, marker="navy")
    for x, w, top, sub in ((840, 128, "L1D", "+ Berti"), (994, 180, "L2", "+ SPP/Bingo")):
        svg.rect(x, 568, w, 66, fill=SOFT_AMBER, stroke=ORANGE, sw=1.8, rx=6)
        svg.text(x + w / 2, 595, top, size=FW, bold=True, color=DARK_ORG, anchor="middle")
        svg.text(x + w / 2, 623, sub, size=FW, bold=False, color=DARK_ORG, anchor="middle")
    svg.line(970, 601, 992, 601, stroke=NAVY, sw=2.2, marker="navy")
    svg.text(840, 664, "Core 0 (of 4)", size=FW, bold=True, color=NAVY)
    svg.line(1084, 636, 1084, 690, stroke=NAVY, sw=2.2, marker="navy")

    # Shared LLC + DRAM
    svg.box_label(826, 692, 408, 38, "Shared LLC, 4-Core MESI", fill=PALE_TEAL, stroke=TEAL, color=DARK_TEAL, size=FW)
    svg.line(1030, 730, 1030, 736, stroke=NAVY, sw=2.4)
    svg.box_label(826, 736, 408, 32, "DRAM", fill=SOFT_SLATE, stroke=SLATE, color=SLATE, size=FW)

    # ---------------- Real 625.x264 IPC waveform ----------------
    svg.text(1412, 428, "625.x264 Real IPC", size=FW, bold=True, color=INK, anchor="middle")
    px0, px1, py0, py1 = 1298, 1554, 446, 640
    ymax = 5.5
    n = len(ipc)
    shifts, frac_shift = x264_phase_split(ipc)

    def X(i: float) -> float:
        return px0 + (px1 - px0) * i / (n - 1)

    def Y(v: float) -> float:
        return py1 - (py1 - py0) * v / ymax

    svg.rect(px0, py0, px1 - px0, py1 - py0, fill=SOFT_TEAL, stroke="none")
    for i in shifts:
        svg.rect(X(i), py0, X(i + 1) - X(i), py1 - py0, fill="#FDBA74", stroke="none", opacity=0.85)
    for v in (2.0, 4.0):
        svg.line(px0, Y(v), px1, Y(v), stroke=BORDER, sw=1.0, dash="4 4")
    d = f"M{X(0):.1f},{Y(ipc[0]):.1f} " + " ".join(f"L{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(ipc[1:], 1))
    svg.path(d, stroke=NAVY, sw=2.4)
    svg.line(px0, py1, px1, py1, stroke=SLATE, sw=1.6)
    svg.line(px0, py0, px0, py1, stroke=SLATE, sw=1.6)
    for v in (0, 2, 4):
        svg.text(px0 - 8, Y(v) + 8, str(v), size=FN, color=SLATE, anchor="end")
    for i, s in ((0, "0"), ((n - 1) / 2.0, "250M"), (n - 1, "490M")):
        anchor = "start" if i == 0 else ("end" if i == n - 1 else "middle")
        svg.text(X(i), py1 + 24, s, size=FN, color=SLATE, anchor=anchor)
    svg.text((px0 + px1) / 2.0, py1 + 52, "Instructions", size=FW, color=SLATE, anchor="middle")
    pct_shift = round(100 * frac_shift)
    pct_flat = 100 - pct_shift
    svg.rect(1268, 706, 24, 20, fill=SOFT_TEAL, stroke=TEAL, sw=1.4)
    svg.text(1300, 724, f"{pct_flat}% Warm Plateaus", size=FW, bold=True, color=DARK_TEAL)
    svg.rect(1268, 740, 24, 20, fill="#FDBA74", stroke=ORANGE, sw=1.4)
    svg.text(1300, 758, f"{pct_shift}% Phase Shifts", size=FW, bold=True, color=DARK_ORG)
    return {"shifts": shifts, "pct_flat": pct_flat, "pct_shift": pct_shift}


def qa_labels(svg: Svg) -> list[str]:
    issues = []
    labs = svg.labels
    for i, a in enumerate(labs):
        if a.x0 < 4 or a.x1 > VB_W - 4 or a.y0 < 2 or a.y1 > VB_H - 2:
            issues.append(f"out of canvas: {a.s!r}")
        if a.group == "left" and a.x1 > 790:
            issues.append(f"left label crosses midline: {a.s!r}")
        if a.group == "right" and a.x0 < 800:
            issues.append(f"right label crosses midline: {a.s!r}")
        for b in labs[i + 1:]:
            if a.x0 < b.x1 and b.x0 < a.x1 and a.y0 < b.y1 and b.y0 < a.y1:
                issues.append(f"text overlap: {a.s!r} vs {b.s!r}")
    return issues


def build_bridges() -> list[Path]:
    ipc = load_npz_f8(VITA_NPZ, "hb_x264_20B_ipc")
    svg = Svg()
    draw_left(svg)
    info = draw_right(svg, ipc)
    issues = qa_labels(svg)
    if issues:
        raise RuntimeError("SVG label QA failed:\n  " + "\n  ".join(issues))
    print(f"[bridge] 625.x264 IPC: {len(ipc)} samples, shift intervals {info['shifts']} -> "
          f"{info['pct_flat']}% plateau / {info['pct_shift']}% shift")
    out = []
    for step, suffix in ((1, "step1"), (2, "step2"), ("full", "full")):
        svg_path = SVG_DIR / f"br_tabrd_to_cpu_{suffix}.svg"
        svg_path.write_text(svg.render(step), encoding="utf-8")
        pdf_path = PDF_DIR / f"v2_br_tabrd_to_cpu_{suffix}.pdf"
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
        verify_pdf(pdf_path, expect_mm=(158.8, 78.2))
        to_png(pdf_path)
        out.append(pdf_path)
    return out


# ==============================================================================================
# Task B: progressive vector clones
# ==============================================================================================
CL_W, CL_H = 158.8, 75.2
DIM_OPACITY = 0.68
Poly = list[tuple[float, float]]      # source-relative fractions, y measured from the TOP


def R(x0: float, y0: float, x1: float, y1: float) -> Poly:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def H2(split: float) -> list[Poly]:          # top -> bottom
    return [R(0, 0, 1, split), R(0, split, 1, 1)]


def V2(split: float) -> list[Poly]:          # left -> right
    return [R(0, 0, split, 1), R(split, 0, 1, 1)]


def V3(s1: float, s2: float) -> list[Poly]:
    return [R(0, 0, s1, 1), R(s1, 0, s2, 1), R(s2, 0, 1, 1)]


@dataclass
class Clone:
    stem: str
    src: Path
    zones: list[Poly]
    # gutters to verify on the source raster: ("v"|"h", frac, lo, hi)
    gutters: list[tuple[str, float, float, float]] = field(default_factory=list)
    # extra white margin (mm) around the fitted source, for figures whose content touches the bbox edge
    pad_mm: float = 0.0


# fig_open_09: the col-2 -> col-3 elbow connector (RD = 3 -> Slot 3) belongs to column 3; the mask
# notch cuts it exactly at its root on the "3" box border (x = 0.6344), which is intentional.
# fig_ch5_17: the small (a)->(b) and (b)->(c) gutter arrows travel with the panel they point to.
_O9_S, _O9_CX, _O9_Y0, _O9_Y1 = 0.6595, 0.6344, 0.740, 0.759
_O9_LEFT = [(0, 0), (_O9_S, 0), (_O9_S, _O9_Y0), (_O9_CX, _O9_Y0), (_O9_CX, _O9_Y1), (_O9_S, _O9_Y1), (_O9_S, 1), (0, 1)]
_O9_RIGHT = [(_O9_S, 0), (1, 0), (1, 1), (_O9_S, 1), (_O9_S, _O9_Y1), (_O9_CX, _O9_Y1), (_O9_CX, _O9_Y0), (_O9_S, _O9_Y0)]

# fig_ch5_17: header rounded caps extend to x=6.60 (0.3228) and x=13.50 (0.6624), while mid-height
# gutter arrows start at x=6.64 (0.3248) and x=13.54 (0.6644) around fy=0.50 -> notched polygons.
_C17_S1, _C17_N1 = 0.3312, 0.3240
_C17_S2, _C17_N2 = 0.6708, 0.6636
_C17_Y0, _C17_Y1 = 0.475, 0.525
_C17_Z1 = [(0, 0), (_C17_S1, 0), (_C17_S1, _C17_Y0), (_C17_N1, _C17_Y0),
           (_C17_N1, _C17_Y1), (_C17_S1, _C17_Y1), (_C17_S1, 1), (0, 1)]
_C17_Z2 = [(_C17_S1, 0), (_C17_S2, 0), (_C17_S2, _C17_Y0), (_C17_N2, _C17_Y0),
           (_C17_N2, _C17_Y1), (_C17_S2, _C17_Y1), (_C17_S2, 1), (_C17_S1, 1),
           (_C17_S1, _C17_Y1), (_C17_N1, _C17_Y1), (_C17_N1, _C17_Y0), (_C17_S1, _C17_Y0)]
_C17_Z3 = [(_C17_S2, 0), (1, 0), (1, 1), (_C17_S2, 1),
           (_C17_S2, _C17_Y1), (_C17_N2, _C17_Y1), (_C17_N2, _C17_Y0), (_C17_S2, _C17_Y0)]

CLONES: list[Clone] = [
    # Legend strip (y < 0.083) stays visible on both steps.
    Clone("cl_speed_wall", TABRD_FIG / "fig_academic_simulator_trends.pdf",
          [R(0, 0.083, 0.514, 1), R(0.514, 0.083, 1, 1)], [("v", 0.514, 0.083, 1), ("h", 0.083, 0, 1)]),
    Clone("cl_front_ml1", TABRD_FIG / "fig_front_mainline1.pdf", V3(0.3280, 0.6655),
          [("v", 0.3280, 0, 1), ("v", 0.6655, 0, 1)]),
    Clone("cl_ch5_01a", GPUSIM_FIG / "fig_ch5_01a_pre_rtl_motivation.pdf", H2(0.491), [("h", 0.491, 0, 1)]),
    Clone("cl_ch5_02a", GPUSIM_FIG / "fig_ch5_02a_hardware_insights.pdf", V2(0.499), [("v", 0.499, 0, 1)]),
    Clone("cl_ch5_03", GPUSIM_FIG / "fig_ch5_03_bottleneck_pareto.pdf", V2(0.4946), [("v", 0.4946, 0, 1)]),
    Clone("cl_ch5_07", GPUSIM_FIG / "fig_ch5_07_sm_microarch.pdf", V3(0.3314, 0.6684),
          [("v", 0.3314, 0, 1), ("v", 0.6684, 0, 1)]),
    Clone("cl_ch5_08", GPUSIM_FIG / "fig_ch5_08_control_bits.pdf", H2(0.467), [("h", 0.467, 0, 1)]),
    Clone("cl_ch5_15c", GPUSIM_FIG / "fig_ch5_15c_lru_rd_primer.pdf", V3(0.3306, 0.668),
          [("v", 0.3306, 0, 1), ("v", 0.668, 0, 1)]),
    Clone("cl_ch5_16b", GPUSIM_FIG / "fig_ch5_16b_hotl_primer.pdf", V2(0.6728), [("v", 0.6728, 0, 1)]),
    Clone("cl_ch5_16", GPUSIM_FIG / "fig_ch5_16_rd_hrd_gpurd.pdf", V2(0.6655), [("v", 0.6655, 0, 1)]),
    Clone("cl_ch5_17", GPUSIM_FIG / "fig_ch5_17_hotl_ri_to_rd.pdf", [_C17_Z1, _C17_Z2, _C17_Z3],
          [("v", _C17_S1, 0, _C17_Y0), ("v", _C17_S1, _C17_Y1, 1), ("v", _C17_N1, _C17_Y0, _C17_Y1),
           ("h", _C17_Y0, _C17_N1, _C17_S1), ("h", _C17_Y1, _C17_N1, _C17_S1),
           ("v", _C17_S2, 0, _C17_Y0), ("v", _C17_S2, _C17_Y1, 1), ("v", _C17_N2, _C17_Y0, _C17_Y1),
           ("h", _C17_Y0, _C17_N2, _C17_S2), ("h", _C17_Y1, _C17_N2, _C17_S2)]),
    # Top table header (y < 0.1533) stays visible across all 3 steps.
    Clone("cl_ch5_19", GPUSIM_FIG / "fig_ch5_19_six_bundle_trace.pdf",
          [R(0, 0.1533, 1, 0.4081), R(0, 0.4081, 1, 0.6300), R(0, 0.6300, 1, 1)],
          [("h", 0.1533, 0, 1), ("h", 0.4081, 0, 1), ("h", 0.6300, 0, 1)]),
    Clone("cl_open_01", TABRD_FIG / "fig_open_01.pdf", H2(0.4944), [("h", 0.4944, 0, 1)]),
    Clone("cl_open_02", TABRD_FIG / "fig_open_02.pdf", H2(0.4843), [("h", 0.4843, 0, 1)]),
    Clone("cl_open_03", TABRD_FIG / "fig_open_03.pdf", V2(0.6594), [("v", 0.6594, 0, 1)]),
    Clone("cl_open_04", TABRD_FIG / "fig_open_04.pdf", V2(0.4995), [("v", 0.4995, 0, 1)]),
    Clone("cl_open_05", TABRD_FIG / "fig_open_05.pdf", V2(0.6114), [("v", 0.6114, 0, 1)]),
    Clone("cl_open_06", TABRD_FIG / "fig_open_06.pdf", V2(0.4997), [("v", 0.4997, 0, 1)]),
    Clone("cl_open_07", TABRD_FIG / "fig_open_07.pdf", H2(0.3303), [("h", 0.3303, 0, 1)]),
    Clone("cl_open_08", TABRD_FIG / "fig_open_08.pdf", V2(0.4856), [("v", 0.4856, 0, 1)]),
    Clone("cl_open_09", TABRD_FIG / "fig_open_09.pdf", [_O9_LEFT, _O9_RIGHT],
          [("v", _O9_S, 0, _O9_Y0), ("v", _O9_S, _O9_Y1, 1),
           ("h", _O9_Y0, _O9_CX, _O9_S), ("h", _O9_Y1, _O9_CX, _O9_S)]),
    # Right-panel FALSE MISS row sits ~0.3 mm from the source bbox edge -> 2 mm breathing margin.
    Clone("cl_open_11", TABRD_FIG / "fig_open_11.pdf", V2(0.5357), [("v", 0.5357, 0, 1)], pad_mm=2.0),
    Clone("cl_open_res", TABRD_FIG / "fig_open_results_2x2.pdf", H2(0.483), [("h", 0.483, 0, 1)]),
    Clone("cl_vb_03", VITA_FIG / "fig_vb_ch4_03.pdf",
          [R(0, 0, 1, 0.3321), R(0, 0.3321, 1, 0.6354), R(0, 0.6354, 1, 1)],
          [("h", 0.3321, 0, 1), ("h", 0.6354, 0, 1)]),
    Clone("cl_vb_04", VITA_FIG / "fig_vb_ch4_04.pdf", H2(0.4200), [("h", 0.4200, 0, 1)]),
    Clone("cl_vb_07", VITA_FIG / "fig_vb_ch4_07.pdf", V2(0.4999), [("v", 0.4999, 0, 1)]),
    Clone("cl_vb_12", VITA_FIG / "fig_vb_ch4_12.pdf",
          [R(0, 0, 0.5064, 1), R(0.5064, 0, 1, 0.5698), R(0.5064, 0.5698, 1, 1)],
          [("v", 0.5064, 0, 1), ("h", 0.5698, 0.5064, 1)]),
    Clone("cl_vb_15", VITA_FIG / "fig_vb_ch4_15.pdf", V2(0.5993), [("v", 0.5993, 0, 1)]),
    Clone("cl_vb_17", VITA_FIG / "fig_vb_ch4_17.pdf", V2(0.4154), [("v", 0.4154, 0, 1)]),
    Clone("cl_vb_18", VITA_FIG / "fig_vb_ch4_18.pdf",
          [R(0, 0, 0.5141, 0.5373), R(0.5141, 0, 1, 0.5373), R(0, 0.5373, 1, 1)],
          [("h", 0.5373, 0, 1), ("v", 0.5141, 0, 0.5373)]),
    Clone("cl_vb_27", VITA_FIG / "fig_vb_ch4_27.pdf", H2(0.464), [("h", 0.464, 0, 1)]),
    # Header row (y < 0.10) stays visible on both steps.
    Clone("cl_synthesis", FINAL_ROOT / "figures" / "fig_dissertation_synthesis.pdf",
          [R(0, 0.10, 1, 0.517), R(0, 0.517, 1, 1)], [("h", 0.10, 0, 1)]),
]


def pdf_size_pt(pdf: Path) -> tuple[float, float]:
    out = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout
    m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", out)
    return float(m.group(1)), float(m.group(2))


def placement(src: Path, pad_mm: float = 0.0) -> tuple[float, float, float, float]:
    """Return (ox, oy, w, h) in mm of the source image fitted & centred in the clone page."""
    wpt, hpt = pdf_size_pt(src)
    wmm, hmm = wpt * 25.4 / 72.0, hpt * 25.4 / 72.0
    s = min((CL_W - 2 * pad_mm) / wmm, (CL_H - 2 * pad_mm) / hmm)
    w, h = wmm * s, hmm * s
    return (CL_W - w) / 2.0, (CL_H - h) / 2.0, w, h


def poly_to_tikz(poly: Poly, ox: float, oy: float, w: float, h: float) -> str:
    pts = []
    for fx, fy in poly:
        X = 0.0 if fx <= 1e-6 else (CL_W if fx >= 1 - 1e-6 else ox + fx * w)
        Y = CL_H if fy <= 1e-6 else (0.0 if fy >= 1 - 1e-6 else oy + (1.0 - fy) * h)
        pts.append(f"({X:.3f},{Y:.3f})")
    return " -- ".join(pts) + " -- cycle"


def build_clone(c: Clone, tmp: Path) -> list[Path]:
    if not c.src.is_file():
        raise FileNotFoundError(c.src)
    ox, oy, w, h = placement(c.src, c.pad_mm)
    k = len(c.zones)
    out = []
    for step in range(k):
        cmds = []
        for j, poly in enumerate(c.zones):
            if j > step:
                cmds.append(f"\\fill[white] {poly_to_tikz(poly, ox, oy, w, h)};")
            elif j < step:
                cmds.append(f"\\fill[white, fill opacity={DIM_OPACITY:.2f}] {poly_to_tikz(poly, ox, oy, w, h)};")
        name = f"{c.stem}_step{step + 1}"
        tex = (
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            "\\usepackage{graphicx,tikz}\n"
            "\\pdfinfoomitdate=1\n\\pdftrailerid{}\n"
            "\\begin{document}\n"
            "\\begin{tikzpicture}[x=1mm,y=1mm]\n"
            f"  \\useasboundingbox (0,0) rectangle ({CL_W:.2f},{CL_H:.2f});\n"
            f"  \\fill[white] (0,0) rectangle ({CL_W:.2f},{CL_H:.2f});\n"
            f"  \\node[inner sep=0pt, outer sep=0pt, anchor=south west] at ({ox:.3f},{oy:.3f}) "
            f"{{\\includegraphics[width={w:.3f}mm,height={h:.3f}mm]{{{c.src.as_posix()}}}}};\n"
            + "".join(f"  {cmd}\n" for cmd in cmds)
            + "\\end{tikzpicture}\n\\end{document}\n"
        )
        (tmp / f"{name}.tex").write_text(tex, encoding="utf-8")
        res = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
                             cwd=tmp, capture_output=True, text=True)
        log = (tmp / f"{name}.log").read_text(errors="replace")
        if res.returncode != 0:
            raise RuntimeError(f"pdflatex failed for {name}:\n{res.stdout[-2000:]}")
        if re.search(r"Overfull|Underfull", log):
            raise RuntimeError(f"Over/Underfull box in {name}")
        dst = PDF_DIR / f"{name}.pdf"
        shutil.copy2(tmp / f"{name}.pdf", dst)
        verify_pdf(dst, expect_mm=(CL_W, CL_H))
        to_png(dst)
        out.append(dst)
    return out


# ----------------------------------------------------------------------------------------------
# Gutter verification: every mask split line must run through blank (near-white) source pixels.
# Uses a 600-DPI PPM raster of the source (pdftoppm), parsed without PIL.
# ----------------------------------------------------------------------------------------------
def _read_ppm(path: Path) -> tuple[int, int, bytes]:
    data = path.read_bytes()
    toks = []
    i = 0
    while len(toks) < 4:
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b"#":
            while data[i:i + 1] != b"\n":
                i += 1
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        toks.append(data[i:j])
        i = j
    i += 1
    assert toks[0] == b"P6"
    return int(toks[1]), int(toks[2]), data[i:]


def _verify_gutter(c: Clone, tmp: Path, thr: int = 200) -> list[str]:
    stem = tmp / f"gut_{c.stem}"
    subprocess.run(["pdftoppm", "-r", "600", "-singlefile", str(c.src), str(stem)], check=True)
    W, H, px = _read_ppm(stem.with_suffix(".ppm"))
    bad = []
    for o, f, lo, hi in c.gutters:
        ink = 0
        if o == "v":
            x = min(W - 1, int(round(f * W)))
            for y in range(int(lo * H), min(H, int(hi * H))):
                p = (y * W + x) * 3
                if min(px[p], px[p + 1], px[p + 2]) < thr:
                    ink += 1
        else:
            y = min(H - 1, int(round(f * H)))
            for x in range(int(lo * W), min(W, int(hi * W))):
                p = (y * W + x) * 3
                if min(px[p], px[p + 1], px[p + 2]) < thr:
                    ink += 1
        if ink:
            bad.append(f"{c.stem}: {o}-split {f:.4f} crosses {ink} ink px")
    return bad


# ----------------------------------------------------------------------------------------------
# Shared verification helpers
# ----------------------------------------------------------------------------------------------
def verify_pdf(pdf: Path, expect_mm: tuple[float, float]) -> None:
    fonts = subprocess.run(["pdffonts", str(pdf)], check=True, capture_output=True, text=True).stdout
    if "Type 3" in fonts:
        raise RuntimeError(f"Type 3 font in {pdf}:\n{fonts}")
    wpt, hpt = pdf_size_pt(pdf)
    ew, eh = (v * 72.0 / 25.4 for v in expect_mm)
    if abs(wpt - ew) > 0.6 or abs(hpt - eh) > 0.6:
        raise RuntimeError(f"{pdf.name}: page {wpt:.2f}x{hpt:.2f}pt, expected {ew:.2f}x{eh:.2f}pt")


def to_png(pdf: Path) -> Path:
    stem = PNG_DIR / pdf.stem
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", str(pdf), str(stem)], check=True)
    return stem.with_suffix(".png")


# ----------------------------------------------------------------------------------------------
# Standalone TikZ progressive clones for figures whose arrows/highlights interleave across steps
# (cl_ch5_10, cl_ch5_11, cl_open_10, cl_open_14). Base PDFs in ../*_opening/figures/ stay untouched!
# ----------------------------------------------------------------------------------------------
GPUSIM_PED_TIKZ = PRES_ROOT / "gpusim_opening" / "scripts" / "pedagogical_tikz"
TABRD_TIKZ = PRES_ROOT / "tabrd_opening" / "scripts" / "tikz"
FADE_SCOPE_OPACITY = round(1.0 - DIM_OPACITY, 2)   # 0.32 == 1 - 0.68 white veil

_GPUSIM_ENGINE_PREAMBLE = r"""\documentclass[border=0pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath,amsthm,mathtools}
\usepackage{newtxtext,newtxmath}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage[scaled=0.86]{zi4}
\DeclareTextFontCommand{\texttt}{\upshape\ttfamily}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,backgrounds,calc,fit,matrix,positioning,shapes.geometric,decorations.pathreplacing}
\pdfinfoomitdate=1
\pdftrailerid{}
\pdfsuppressptexinfo=15
\newcommand{\figFont}{\sffamily\linespread{1.0}\selectfont}
\providecommand{\eg}{e.g.,\ }
\providecommand{\ie}{i.e.,\ }
\definecolor{figInk}{HTML}{0F172A}
\definecolor{figSlate}{HTML}{475569}
\definecolor{figGrid}{HTML}{CBD5E1}
\definecolor{figPaper}{HTML}{FFFFFF}
\definecolor{figBlue}{HTML}{0072B2}
\definecolor{figSky}{HTML}{56B4E9}
\definecolor{figTeal}{HTML}{009E73}
\definecolor{figGold}{HTML}{E69F00}
\definecolor{figVermilion}{HTML}{D55E00}
\definecolor{figPurple}{HTML}{882255}
\definecolor{figRose}{HTML}{CC79A7}
\definecolor{figGreen}{HTML}{228833}
\definecolor{figWarning}{HTML}{AA3377}
\definecolor{figBoundary}{HTML}{6B4C9A}
\definecolor{figSupported}{HTML}{007F5F}
\definecolor{figUnavailable}{HTML}{59636E}
\colorlet{figInputFill}{figSky!12}
\colorlet{figProcessFill}{figBlue!8}
\colorlet{figEvidenceFill}{figTeal!11}
\colorlet{figDecisionFill}{figGold!18}
\colorlet{figActionFill}{figPurple!10}
\colorlet{figRefusalFill}{figSlate!12}
\colorlet{figWarningFill}{figVermilion!12}
\colorlet{figGenerate}{figBlue}
\colorlet{figRetain}{figTeal}
\colorlet{figTransfer}{figPurple}
\colorlet{figBoundaryRole}{figVermilion}
\definecolor{figBlue}{HTML}{003366}
\definecolor{figTeal}{HTML}{0D8A72}
\definecolor{figOrange}{HTML}{D95F0E}
\definecolor{figRed}{HTML}{DC2626}
\definecolor{figSlate}{HTML}{0F172A}
\definecolor{figPurple}{HTML}{4F46E5}
\tikzset{
  every node/.append style={
    execute at begin node={\hyphenpenalty=10000\exhyphenpenalty=10000\relpenalty=10000\binoppenalty=10000}
  }
}
"""


def _fade_scope(body: str) -> str:
    return f"\\begin{{scope}}[transparency group, opacity={FADE_SCOPE_OPACITY:.2f}]\n{body}\n\\end{{scope}}"


def _compile_tex_checked(tmp: Path, name: str, tex: str) -> Path:
    (tmp / f"{name}.tex").write_text(tex, encoding="utf-8")
    res = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
                         cwd=tmp, capture_output=True, text=True)
    log = (tmp / f"{name}.log").read_text(errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"pdflatex failed for {name}:\n{res.stdout[-2500:]}")
    if re.search(r"Overfull|Underfull", log):
        raise RuntimeError(f"Over/Underfull box in {name}")
    return tmp / f"{name}.pdf"


def _fit_pdf_into_clone_frame(raw_pdf: Path, dst_name: str, tmp: Path) -> Path:
    ox, oy, w, h = placement(raw_pdf, 0.0)
    tex = (
        "\\documentclass[tikz,border=0pt]{standalone}\n"
        "\\usepackage{graphicx,tikz}\n"
        "\\pdfinfoomitdate=1\n\\pdftrailerid{}\n"
        "\\begin{document}\n"
        "\\begin{tikzpicture}[x=1mm,y=1mm]\n"
        f"  \\useasboundingbox (0,0) rectangle ({CL_W:.2f},{CL_H:.2f});\n"
        f"  \\fill[white] (0,0) rectangle ({CL_W:.2f},{CL_H:.2f});\n"
        f"  \\node[inner sep=0pt, outer sep=0pt, anchor=south west] at ({ox:.3f},{oy:.3f}) "
        f"{{\\includegraphics[width={w:.3f}mm,height={h:.3f}mm]{{{raw_pdf.as_posix()}}}}};\n"
        "\\end{tikzpicture}\n\\end{document}\n"
    )
    framed = _compile_tex_checked(tmp, dst_name, tex)
    dst = PDF_DIR / f"{dst_name}.pdf"
    shutil.copy2(framed, dst)
    verify_pdf(dst, expect_mm=(CL_W, CL_H))
    to_png(dst)
    return dst


def _build_ch5_10(tmp: Path) -> list[Path]:
    lines = (GPUSIM_PED_TIKZ / "fig_ch5_10_causal_lookahead.tikz").read_text(encoding="utf-8").splitlines()
    assert "STEP 2 LAYER" in lines[56] and "\\end{scope}" in lines[91]
    assert "STEP 3 LAYER" in lines[94] and "\\end{scope}" in lines[125]
    assert "STEP 1 LAYER" in lines[128] and "STEP 2 ARROWS" in lines[150]
    assert "\\end{scope}" in lines[165] and "STEP 3 ARROWS" in lines[168] and "\\end{scope}" in lines[187]

    head = "\n".join(ln for ln in lines[:55] if "\\AnimStep" not in ln)
    s2_sky = "\n".join(lines[64:66])
    s2_nodes = "\n".join(lines[67:91])
    s3_nodes = "\n".join(lines[101:125])
    s1_all = "\n".join(lines[130:149])
    s2_arrows = "\n".join(lines[157:165])
    s3_arrows = "\n".join(lines[175:187])

    out = []
    for step in (1, 2, 3):
        if step == 1:
            # Trim empty track guide lines at x = 0.0 on Step 1? Keep clean empty tracks, 0 future nodes!
            body = "\n".join([head, s1_all, "\\end{tikzpicture}"])
        elif step == 2:
            body = "\n".join([head, s2_sky, _fade_scope(s1_all), s2_nodes, s2_arrows, "\\end{tikzpicture}"])
        else:
            body = "\n".join([head, _fade_scope("\n".join([s2_sky, s1_all, s2_nodes, s2_arrows])),
                              s3_nodes, s3_arrows, "\\end{tikzpicture}"])
        raw = _compile_tex_checked(tmp, f"_raw_ch5_10_s{step}",
                                   _GPUSIM_ENGINE_PREAMBLE + "\\begin{document}%\n" + body + "%\n\\end{document}\n")
        out.append(_fit_pdf_into_clone_frame(raw, f"cl_ch5_10_step{step}", tmp))
    return out


def _build_ch5_11(tmp: Path) -> list[Path]:
    lines = (GPUSIM_PED_TIKZ / "fig_ch5_11_gemm_514c.tikz").read_text(encoding="utf-8").splitlines()
    assert "STEP 1 TIMELINE SLICE" in lines[70] and "STEP 2 TIMELINE SLICE" in lines[114]
    assert "\\end{scope}" in lines[160] and "STEP 3 TIMELINE SLICE" in lines[163] and "\\end{scope}" in lines[236]
    assert "BOTTOM HALF" in lines[240] and "% Phase 1" in lines[267] and "% Phases 2a & 2b" in lines[276]
    assert "\\end{scope}" in lines[297] and "% Phases 3..5" in lines[299] and "\\end{scope}" in lines[337]

    tl_p1 = "\n".join(lines[72:113])
    tl_p2 = "\n".join(lines[121:160])
    tl_p3 = "\n".join(lines[170:236])
    tbl_hdr = "\n".join(lines[242:267])
    tbl_p1 = "\n".join(lines[268:276])
    tbl_p2 = "\n".join(lines[282:297])
    tbl_p3 = "\n".join(lines[305:337])

    out = []
    for step, xmax in ((1, "8.40"), (2, "15.72"), (3, "23.75")):
        head_lines = []
        for idx, ln in enumerate(lines[:69]):
            if "\\AnimStep" in ln:
                continue
            if idx == 66:
                ln = ln.replace("23.75", xmax)
            head_lines.append(ln)
        head = "\n".join(head_lines)
        if step == 1:
            body = "\n".join([head, tl_p1, tbl_hdr, tbl_p1, "\\end{tikzpicture}"])
        elif step == 2:
            body = "\n".join([head, _fade_scope(tl_p1), tl_p2, tbl_hdr, _fade_scope(tbl_p1), tbl_p2, "\\end{tikzpicture}"])
        else:
            body = "\n".join([head, _fade_scope(tl_p1 + "\n" + tl_p2), tl_p3,
                              tbl_hdr, _fade_scope(tbl_p1 + "\n" + tbl_p2), tbl_p3, "\\end{tikzpicture}"])
        raw = _compile_tex_checked(tmp, f"_raw_ch5_11_s{step}",
                                   _GPUSIM_ENGINE_PREAMBLE + "\\begin{document}%\n" + body + "%\n\\end{document}\n")
        out.append(_fit_pdf_into_clone_frame(raw, f"cl_ch5_11_step{step}", tmp))
    return out


def _build_open_10(tmp: Path) -> list[Path]:
    lines = (TABRD_TIKZ / "fig_open_10.tikz").read_text(encoding="utf-8").splitlines()
    assert "TOP ZONE" in lines[5] and "BOTTOM ZONE" in lines[157] and "\\ifnum\\AnimStep=1" in lines[198]
    styles = (TABRD_TIKZ / "opening_styles.tex").as_posix()

    top_hdr = "\n".join(lines[7:17])
    col_head = lines[41]
    col_items = [ln.strip().rstrip("%").rstrip(",") for ln in lines[42:51]]
    col_body = "\n".join(lines[51:68])
    bracket_13 = "\n".join(lines[70:75])
    slot_body = "\n".join(lines[77:83])
    stack_13 = "\n".join(lines[85:95])
    stack_4 = "\n".join(lines[95:99])
    stack_59 = "\n".join(lines[99:130])
    arr_4 = "\n".join(lines[131:133])
    arr_79 = "\n".join(lines[133:140])
    out_head = lines[141]
    out_items = [ln.strip().rstrip("%").rstrip(",") for ln in lines[142:151]]
    out_body = "\n".join(lines[151:155])
    bot_zone = "\n".join(lines[159:198])

    def col_loop(sl: slice) -> str:
        items = ",\n  ".join(col_items[sl]) + "%"
        return f"{col_head}\n  {items}\n{col_body}"

    def slot_loop(pairs: str) -> str:
        return f"\\foreach \\t/\\cx in {{{pairs}}} {{\n{slot_body}"

    def out_loop(sl: slice) -> str:
        items = ",\n  ".join(out_items[sl]) + "%"
        return f"{out_head}\n  {items}\n{out_body}"

    g1 = "\n".join([col_loop(slice(0, 3)), bracket_13, slot_loop("1/34.40, 2/49.10, 3/63.80"),
                    stack_13, out_loop(slice(0, 3))])
    amber_4 = (
        "\\fill[micsamber!55, rounded corners=1.2pt] (71.95, 50.3) rectangle (85.05, 68.8);\n"
        "\\fill[micsamber!55, rounded corners=1.2pt] (71.95, 23.2) rectangle (85.05, 46.6);"
    )
    g2 = "\n".join([amber_4, col_loop(slice(3, 4)), slot_loop("4/78.50"),
                    stack_4, arr_4, out_loop(slice(3, 4)), bot_zone])
    g3 = "\n".join([col_loop(slice(4, 9)), slot_loop("5/93.20, 6/107.90, 7/122.60, 8/137.30, 9/152.00"),
                    stack_59, arr_79, out_loop(slice(4, 9))])

    out = []
    for step, rmax in ((1, "70.2"), (2, "85.8"), (3, "157.8")):
        row_hdrs = "\n".join(ln.replace("157.8", rmax) for ln in lines[23:40])
        if step == 1:
            mid = g1
        elif step == 2:
            mid = _fade_scope(g1) + "\n" + g2
        else:
            mid = _fade_scope(g1 + "\n" + g2) + "\n" + g3
        name = f"cl_open_10_step{step}"
        tex = (
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            f"\\input{{{styles}}}\n"
            "\\pdftrailerid{}\n"
            "\\begin{document}\n\\begin{tikzpicture}\n\\InitOpeningCanvas\n"
            "\\fill[white] (0,0) rectangle (158.8,75.2);\n"
            f"{top_hdr}\n{row_hdrs}\n{mid}\n"
            "\\end{tikzpicture}\n\\end{document}\n"
        )
        pdf = _compile_tex_checked(tmp, name, tex)
        dst = PDF_DIR / f"{name}.pdf"
        shutil.copy2(pdf, dst)
        verify_pdf(dst, expect_mm=(CL_W, CL_H))
        to_png(dst)
        out.append(dst)
    return out


def _build_open_14(tmp: Path) -> list[Path]:
    lines = (TABRD_TIKZ / "fig_open_14.tikz").read_text(encoding="utf-8").splitlines()
    assert "TOP UNCHANGED-FIELDS BAND" in lines[5] and "ZONE 1" in lines[16] and "ZONE 2" in lines[49]
    assert "(123.2, 48.3) -- (128.0, 48.3)" in lines[158] and "ZONE 4" in lines[169]
    styles = (TABRD_TIKZ / "opening_styles.tex").as_posix()

    top_band = "\n".join(lines[7:15])
    col1 = "\n".join(lines[18:48])
    col23 = "\n".join(lines[51:157]) + "\n\\draw[micsteal, line width=1.18pt] (123.2, 48.3) -- (124.8, 48.3);\n" + "\n".join(lines[161:168])
    g3 = "\n".join([top_band, lines[158], "\n".join(lines[171:211])])

    out = []
    for step in (1, 2, 3):
        if step == 1:
            mid = col1
        elif step == 2:
            mid = _fade_scope(col1) + "\n" + col23
        else:
            mid = _fade_scope(col1 + "\n" + col23) + "\n" + g3
        name = f"cl_open_14_step{step}"
        tex = (
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            f"\\input{{{styles}}}\n"
            "\\pdftrailerid{}\n"
            "\\begin{document}\n\\begin{tikzpicture}\n\\InitOpeningCanvas\n"
            "\\fill[white] (0,0) rectangle (158.8,75.2);\n"
            f"{mid}\n"
            "\\end{tikzpicture}\n\\end{document}\n"
        )
        pdf = _compile_tex_checked(tmp, name, tex)
        dst = PDF_DIR / f"{name}.pdf"
        shutil.copy2(pdf, dst)
        verify_pdf(dst, expect_mm=(CL_W, CL_H))
        to_png(dst)
        out.append(dst)
    return out


TIKZ_CLONES = {
    "cl_ch5_10": _build_ch5_10,
    "cl_ch5_11": _build_ch5_11,
    "cl_open_10": _build_open_10,
    "cl_open_14": _build_open_14,
}


def build_clones(only: Sequence[str] = ()) -> list[Path]:
    out = []
    with tempfile.TemporaryDirectory(prefix="v2_clones_") as td:
        tmp = Path(td)
        problems = []
        for c in CLONES:
            if only and c.stem not in only:
                continue
            problems += _verify_gutter(c, tmp)
        if problems:
            raise RuntimeError("Mask split crosses ink:\n  " + "\n  ".join(problems))
        for c in CLONES:
            if only and c.stem not in only:
                continue
            files = build_clone(c, tmp)
            print(f"[clone] {c.stem}: {len(files)} steps")
            out += files
        for stem, builder in TIKZ_CLONES.items():
            if only and stem not in only:
                continue
            files = builder(tmp)
            print(f"[tikz-clone] {stem}: {len(files)} steps")
            out += files
    return out


def main(argv: Sequence[str]) -> int:
    what = argv[1] if len(argv) > 1 else "all"
    if what in ("all", "bridges"):
        build_bridges()
    if what in ("all", "clones"):
        build_clones(argv[2:])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
