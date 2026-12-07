#!/usr/bin/env python3
"""Part I (GPUsim) v4 refactored SVG->PDF, standalone TikZ floorplan, and 1:1 empirical data plots.

Outputs into:
  figures/v2_svg/v4_gpu_*.svg
  figures/v2_pdf/v4_gpu_*.pdf
  figures/v2_png/v4_gpu_*.png

Strict Universal Progressive Transition Law:
  - Future panels (j > s): 100% BLANK WHITE (omitted completely)
  - Past panels (j < s): faded via #FFFFFF veil at fill-opacity=0.68 (~0.32 contrast)
  - Active panels (j == s) & _full.pdf / standalone slides: 100% full contrast, 0.0 px shift
  - 0 Type-3 fonts verified via `pdffonts` on every generated PDF.
"""
from __future__ import annotations

import csv
import html
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.font_manager as fm
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    _venv_py = Path.home() / "isca" / ".venv-plots" / "bin" / "python3"
    if _venv_py.exists() and Path(sys.prefix).resolve() != _venv_py.parent.parent.resolve():
        os.execv(str(_venv_py), [str(_venv_py), *sys.argv])
    raise

for _ttf in (
    "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Italic.ttf",
    "/usr/share/fonts/liberation/LiberationSans-BoldItalic.ttf",
):
    if Path(_ttf).exists():
        fm.fontManager.addfont(_ttf)

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

OPENING_ROOT = ROOT.parent / "gpusim_opening"
PAPER_ROOT = ROOT.parents[1] / "gpu_simulator_arxiv"
DATA_DIR = PAPER_ROOT / "data"
FIG_DATA_DIR = PAPER_ROOT / "figures" / "data"

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 22
WORD_FONT = 22
FADE_OP = 0.68

# Harmonized HKUST & MICS palette
WHITE = "#FFFFFF"
NAVY = "#003366"
BLUE = "#0284C7"
TEAL = "#0D8A72"
DTEAL = "#065F46"
ORANGE = "#D95F0E"
ORANGE_BRT = "#F58025"
DORANGE = "#9A3412"
AMBER = "#D97706"
CRIMSON = "#DC2626"
DRED = "#991B1B"
SLATE = "#334155"
SLATE_BAR = "#94A3B8"
INK = "#0F172A"
MUTED = "#64748B"
BORDER = "#CBD5E1"
GRID = "#E2E8F0"
CARD = "#F8FAFC"
CARD_EDGE = "#E2E8F0"
SOFT_BLUE = "#EFF6FF"
PALE_BLUE = "#DBEAFE"
SOFT_TEAL = "#ECFDF5"
PALE_TEAL = "#D1FAE5"
SOFT_AMBER = "#FFF7ED"
PALE_AMBER = "#FEF3C7"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
GREY = "#E2E8F0"
GREY2 = "#F1F5F9"

ARROW_COLORS = (NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED)

_FP = {
    False: FontProperties(fname="/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
    True: FontProperties(fname="/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
}
WARNINGS: list[str] = []
MANIFEST: list[str] = []


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    return TextPath((0, 0), s, size=size, prop=_FP[bold]).get_extents().width


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ==============================================================================
# Committed HEAD paper data helpers (zero drift from uncommitted working files)
# ==============================================================================
def read_paper_text(path: Path) -> str:
    try:
        rel = path.resolve().relative_to(PAPER_ROOT.resolve()).as_posix()
        res = subprocess.run(
            ["git", "-C", str(PAPER_ROOT), "show", f"HEAD:{rel}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout:
            return res.stdout
    except ValueError:
        pass
    return path.read_text(encoding="utf-8")


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(read_paper_text(path))))


# ==============================================================================
# SVG Primitives & Verification Gate
# ==============================================================================
def svg_open() -> str:
    defs = []
    for c in ARROW_COLORS:
        cid = c[1:]
        defs.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="7.0" markerHeight="7.0" orient="auto-start-reverse">'
            f'<path d="M0,0.8 L9.5,5 L0,9.2 z" fill="{c}"/></marker>'
        )
    defs.append(
        f'<pattern id="maskHatch" width="12" height="12" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="12" height="12" fill="{PALE_AMBER}"/>'
        f'<line x1="0" y1="0" x2="0" y2="12" stroke="{AMBER}" stroke-width="2.6" stroke-opacity="0.40"/>'
        f'</pattern>'
    )
    defs.append(
        f'<pattern id="redHatch" width="12" height="12" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="12" height="12" fill="{PALE_RED}"/>'
        f'<line x1="0" y1="0" x2="0" y2="12" stroke="{CRIMSON}" stroke-width="2.4" stroke-opacity="0.32"/>'
        f'</pattern>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
        f'viewBox="0 0 {W} {H}">'
        f'<defs>{"".join(defs)}</defs>'
        f'<rect width="{W}" height="{H}" fill="{WHITE}"/>'
    )


def rect(x, y, w, h, fill="none", stroke=SLATE, sw=2.0, rx=8, dash=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke and stroke != "none" and sw > 0 else ' stroke="none"'
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}"{fo}{st}{a}{o}/>'
    )


def veil(x, y, w, h, rx=12):
    return rect(x - 3, y - 3, w + 6, h + 6, fill=WHITE, stroke="none", sw=0, rx=rx, fop=FADE_OP)


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT or (size < WORD_FONT and re.search(r"[A-Za-z]{3,}", s)):
        WARNINGS.append(f"font {size}px too small: {s}")
    for bad in ("!", "\u2014", "->", "<-", "<=", "=>"):
        if bad in s:
            WARNINGS.append(f"banned glyph in: {s}")
    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (
        f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
        f'font-size="{size}"{wt}{it} fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>'
    )


def ctext(cx, cy, s, size=24, fill=INK, bold=False, **kw):
    return text(cx, cy + 0.35 * size, s, size=size, fill=fill, bold=bold, **kw)


def line(x1, y1, x2, y2, color=SLATE, sw=2.6, dash=None, head=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{a}{m}{o}/>'
    )


def path(d, color=SLATE, sw=2.6, fill="none", dash=None, head=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    st = f' stroke="{color}" stroke-width="{sw}"' if color != "none" and sw > 0 else ' stroke="none"'
    return f'<path d="{d}" fill="{fill}"{fo}{st} stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>'


def poly(pts, fill, stroke=SLATE, sw=2.0, fop=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<polygon points="{p}" fill="{fill}"{fo}{st} stroke-linejoin="round"/>'


def circle(cx, cy, r, fill=TEAL, stroke=WHITE, sw=2.0):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def star_pts(cx, cy, r_out=15.0, r_in=6.8):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def box(
    x,
    y,
    w,
    h,
    label="",
    fill=WHITE,
    stroke=SLATE,
    size=24,
    tc=INK,
    bold=True,
    rx=8,
    sw=2.2,
    sub=None,
    subsize=24,
    subc=None,
    dash=None,
):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)]
    lines = label.split("\n") if label else []
    lh = size * 1.16
    sub_lines = sub.split("\n") if sub else []
    sub_lh = subsize * 1.16
    tot = len(lines) * lh + len(sub_lines) * sub_lh
    cy = y + h / 2 - tot / 2 + lh / 2
    for ln in lines:
        if tw(ln, size, bold) > w - 8:
            WARNINGS.append(f"overflow box w={w:.0f}: '{ln}' ({tw(ln, size, bold):.0f}px)")
        out.append(ctext(x + w / 2, cy, ln, size=size, fill=tc, bold=bold))
        cy += lh
    if sub_lines:
        cy = cy - lh / 2 + sub_lh / 2 + 2
        for sln in sub_lines:
            if tw(sln, subsize, False) > w - 8:
                WARNINGS.append(f"overflow sub w={w:.0f}: '{sln}' ({tw(sln, subsize, False):.0f}px)")
            out.append(ctext(x + w / 2, cy, sln, size=subsize, fill=subc or SLATE, bold=False))
            cy += sub_lh
    return "".join(out)


def hdr_band(x, y, w, title, fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=25):
    if tw(title, size, True) > w - 16:
        WARNINGS.append(f"overflow hdr w={w:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
    return (
        rect(x, y, w, 46, fill=fill, stroke="none", sw=0, rx=10)
        + line(x + 4, y + 46, x + w - 4, y + 46, color=accent, sw=3.0)
        + ctext(x + w / 2, y + 23, title, size=size, fill=tc, bold=True)
    )


def verify_and_rasterize_pdf(pdf_path: Path) -> None:
    fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type 3 font detected in {pdf_path.name}:\n{fonts}")
    png_prefix = PNG_DIR / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    MANIFEST.append(pdf_path.stem)
    print(f"  [ok] {pdf_path.name} (Type3=0) -> v2_png/{pdf_path.stem}.png")


def emit_svg(stem: str, body: str) -> None:
    full_stem = f"v4_gpu_{stem}"
    svg_path = SVG_DIR / f"{full_stem}.svg"
    pdf_path = PDF_DIR / f"{full_stem}.pdf"
    svg_path.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    verify_and_rasterize_pdf(pdf_path)


# ==============================================================================
# 1. v4_gpu_scope_step{1,2}.pdf + _full.pdf (p013-014)
# ==============================================================================
def _scope_top() -> str:
    o: list[str] = []
    o.append(rect(16, 12, 1556, 344, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 1556, "Chip Design Pipeline: Pre-RTL Exploration Before Writing Circuit Verilog", SOFT_TEAL, DTEAL, TEAL))

    # Stage 1 Spotlight (Our Scope)
    o.append(rect(30, 70, 622, 272, fill=SOFT_TEAL, stroke=TEAL, sw=2.6, rx=10))
    o.append(rect(30, 70, 622, 38, fill=TEAL, stroke="none", rx=8))
    o.append(ctext(341, 89, "1. Pre-RTL Exploration (Our Scope)", size=24, fill=WHITE, bold=True))

    # Left: AI Kernel Trace
    o.append(rect(42, 120, 252, 208, fill=WHITE, stroke=NAVY, sw=2.2, rx=8))
    o.append(ctext(168, 145, "AI Kernel Trace", size=24, fill=NAVY, bold=True))
    o.append(box(52, 166, 232, 46, "Control Bit Hints", fill=PALE_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=6))
    o.append(box(52, 222, 232, 46, "32-Lane Addresses", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(ctext(168, 298, "GEMM, Attn, LLM", size=24, fill=MUTED, bold=True))

    o.append(line(296, 224, 318, 224, color=ORANGE, sw=3.2, head="end"))

    # Right: Software GPU Model
    o.append(rect(322, 120, 318, 208, fill=WHITE, stroke=TEAL, sw=2.2, rx=8))
    o.append(ctext(481, 145, "Software GPU Model", size=24, fill=DTEAL, bold=True))
    o.append(box(334, 168, 92, 100, "SM\nCores", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=6))
    o.append(box(434, 168, 94, 100, "L1 / L2\nCaches", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(box(536, 168, 92, 100, "GDDR\nDRAM", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=6))
    o.append(ctext(481, 298, "SM = GPU Core", size=24, fill=NAVY, bold=True))

    # Crisp Non-Colliding Pre-RTL / Post-RTL Firewall (x = 652..750)
    o.append(line(701, 74, 701, 144, color=CRIMSON, sw=2.8, dash="7 5"))
    o.append(line(701, 224, 701, 338, color=CRIMSON, sw=2.8, dash="7 5"))
    o.append(box(658, 148, 86, 72, "Write\nRTL", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))
    o.append(line(654, 268, 746, 268, color=SLATE, sw=2.6, head="end"))

    # Stages 2..5 Dimmed Post-RTL Hardware Flow
    o.append(rect(750, 70, 808, 272, fill=GREY2, stroke=BORDER, sw=2.0, rx=10))
    o.append(rect(750, 70, 808, 38, fill=GREY, stroke="none", rx=8))
    o.append(ctext(1154, 89, "2\u20135. Post-RTL Implementation (Architecture Frozen)", size=24, fill=SLATE, bold=True))

    post_stages = [
        ("2. Circuit RTL", "Verilog Logic", "kHz Signals", MUTED),
        ("3. FPGA Emul.", "Gate Arrays", "Weeks to Map", MUTED),
        ("4. Layout", "Place & Route", "Chip Masks", MUTED),
        ("5. Silicon Die", "Fixed GPU", "Cannot Resize", CRIMSON),
    ]
    for i, (st_hdr, mid_lbl, bot_lbl, bot_col) in enumerate(post_stages):
        sx = 764 + i * 198
        o.append(rect(sx, 120, 182, 208, fill=WHITE, stroke=BORDER, sw=1.8, rx=8))
        o.append(ctext(sx + 91, 148, st_hdr, size=24, fill=SLATE, bold=True))
        o.append(box(sx + 7, 174, 168, 84, mid_lbl, fill=GREY2, stroke=BORDER, size=24, tc=SLATE, bold=False, rx=6))
        o.append(ctext(sx + 91, 296, bot_lbl, size=24, fill=bot_col, bold=(bot_col == CRIMSON)))
        if i < 3:
            o.append(line(sx + 183, 216, sx + 197, 216, color=MUTED, sw=2.2, head="end"))

    return "".join(o)


def _scope_bottom() -> str:
    o: list[str] = []
    # Left Card: Bottleneck A
    o.append(rect(16, 372, 770, 396, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 372, 770, "Bottleneck A: Cycle-Driven Core Steps ~80% Idle Stalls", SOFT_RED, CRIMSON, CRIMSON))

    o.append(rect(32, 432, 738, 198, fill=WHITE, stroke=CRIMSON, sw=2.0, rx=10))
    o.append(text(48, 462, "Cycle-by-Cycle Core Loop (Steps +1 Every Tick):", 24, NAVY, True, "start"))

    # Timeline bar
    o.append(box(46, 480, 142, 76, "Issue\n~20%", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(rect(192, 480, 562, 76, fill=SOFT_RED, stroke=CRIMSON, sw=2.4, rx=6))
    for dx in (250, 308, 696):
        o.append(line(dx, 480, dx, 556, color=CRIMSON, sw=1.8, dash="5 4"))
    o.append(ctext(221, 518, "+1", size=24, fill=CRIMSON, bold=True))
    o.append(ctext(279, 518, "+1", size=24, fill=CRIMSON, bold=True))
    o.append(ctext(502, 518, "~80% SM-Wide Idle Stalls", size=25, fill=CRIMSON, bold=True))
    o.append(ctext(725, 518, "+1", size=24, fill=CRIMSON, bold=True))

    o.append(ctext(401, 598, "Shifts 76 pipeline latch arrays + polls 48 warps/tick", size=24, fill=SLATE, bold=True))

    o.append(box(32, 646, 332, 106, "625 AI Workloads", sub="23,950 Launches", fill=SOFT_BLUE, stroke=NAVY, size=25, subsize=24, tc=NAVY, rx=8))
    o.append(line(368, 699, 404, 699, color=CRIMSON, sw=3.2, head="end"))
    o.append(box(408, 646, 362, 106, "12.5\u201354 KIPS", sub="Hours per Sweep", fill=PALE_RED, stroke=CRIMSON, size=28, subsize=24, tc=DRED, subc=CRIMSON, rx=8))

    # Right Card: Bottleneck B
    o.append(rect(802, 372, 770, 396, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(802, 372, 770, "Bottleneck B: Cache Profilers Are Slow or Skewed", SOFT_BLUE, NAVY, NAVY))

    o.append(
        box(
            818,
            432,
            386,
            148,
            "1. Tree RD: O(log M)/access",
            sub="10\u201320x Slower Sweeps",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=24,
            subsize=24,
            tc=CRIMSON,
            subc=INK,
            rx=8,
        )
    )
    o.append(
        box(
            818,
            596,
            386,
            156,
            "2. Multi-Line Warp Burst\n(1..32 lines) + 4x32B",
            sub="Sectored Residency Skewed",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            size=24,
            subsize=24,
            tc=DORANGE,
            subc=INK,
            rx=8,
        )
    )

    o.append(line(1206, 506, 1232, 540, color=CRIMSON, sw=2.6, head="end"))
    o.append(line(1206, 674, 1232, 640, color=ORANGE, sw=2.6, head="end"))

    # Mini Miss-Ratio Curve (MRC) Schematic
    o.append(rect(1236, 432, 320, 320, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(ctext(1396, 460, "Miss-Ratio Curve", size=24, fill=NAVY, bold=True))
    ax_x, ax_y = 1286, 704
    o.append(line(ax_x, 492, ax_x, ax_y, color=NAVY, sw=2.4))
    o.append(line(ax_x, ax_y, 1538, ax_y, color=NAVY, sw=2.4))
    o.append(text(1260, 598, "Miss %", size=24, fill=SLATE, bold=True, rot=-90))
    o.append(ctext(1412, 734, "Cache Size", size=24, fill=SLATE, bold=True))

    # Shaded error gap + True vs Skewed curves
    true_pts = [(1296, 514), (1330, 560), (1366, 648), (1440, 668), (1528, 676)]
    skew_pts = [(1296, 514), (1380, 526), (1446, 562), (1488, 650), (1528, 664)]
    poly_pts = skew_pts + list(reversed(true_pts))
    o.append(poly(poly_pts, fill=PALE_RED, stroke="none", sw=0, fop=0.65))

    d_true = "M " + " L ".join(f"{x},{y}" for x, y in true_pts)
    d_skew = "M " + " L ".join(f"{x},{y}" for x, y in skew_pts)
    o.append(path(d_true, color=TEAL, sw=4.0))
    o.append(path(d_skew, color=CRIMSON, sw=3.4, dash="8 6"))
    o.append(circle(1366, 648, 7, fill=TEAL, stroke=NAVY, sw=2))
    o.append(circle(1488, 650, 7, fill=CRIMSON, stroke=WHITE, sw=2))

    o.append(line(1376, 648, 1478, 648, color=CRIMSON, sw=2.6, head="both"))
    o.append(box(1352, 578, 146, 54, "Knee Shift\n4\u20138x", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=6, sw=1.8))
    o.append(text(1354, 682, "True", size=22, fill=DTEAL, bold=True))

    return "".join(o)


def build_scope() -> None:
    top = _scope_top()
    bot = _scope_bottom()
    emit_svg("scope_step1", top)
    emit_svg("scope_step2", top + veil(16, 12, 1556, 344) + bot)
    emit_svg("scope_full", top + bot)


# ==============================================================================
# 2. v4_gpu_primer_mech.pdf (p018, standalone 2x2 anatomical SVG)
# ==============================================================================
def build_primer_mech() -> None:
    o: list[str] = []

    # (a) Top-Left: 8-lane active/masked ALU strip representing 32-lane SIMT warp
    o.append(rect(16, 12, 770, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 770, "(a) 32-Lane Lockstep (SIMT) & Branch Mask", SOFT_BLUE, NAVY, NAVY))

    o.append(box(118, 72, 648, 44, "Shared Instruction: FFMA R2, R4, R6 (32 Lanes)", fill=PALE_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=6))
    o.append(text(34, 158, "Mask", 24, NAVY, True, "start"))
    o.append(text(34, 248, "ALUs", 24, SLATE, True, "start"))

    lanes = [
        ("L0", "1", True),
        ("L1", "1", True),
        ("L2", "0", False),
        ("L3", "0", False),
        ("L4", "1", True),
        ("..", "..", None),
        ("L30", "1", True),
        ("L31", "1", True),
    ]
    for idx, (lname, mbit, active) in enumerate(lanes):
        lx = 118 + idx * 81
        lw = 75
        o.append(ctext(lx + lw / 2, 132, lname, size=22, fill=SLATE, bold=True))
        if active is True:
            o.append(box(lx, 146, lw, 42, mbit, fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=5))
            o.append(line(lx + lw / 2, 190, lx + lw / 2, 214, color=TEAL, sw=2.4, head="end"))
            o.append(box(lx, 218, lw, 68, "ALU\nRuns", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=5))
        elif active is False:
            o.append(box(lx, 146, lw, 42, mbit, fill=PALE_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=5))
            o.append(line(lx + lw / 2, 190, lx + lw / 2, 214, color=CRIMSON, sw=2.2, dash="4 3", head="end"))
            o.append(box(lx, 218, lw, 68, "Mask\nOff", fill="url(#maskHatch)", stroke=AMBER, size=22, tc=DORANGE, rx=5))
        else:
            o.append(box(lx, 146, lw, 42, "...", fill=GREY2, stroke=BORDER, size=24, tc=MUTED, rx=5))
            o.append(box(lx, 218, lw, 68, "...", fill=GREY2, stroke=BORDER, size=24, tc=MUTED, rx=5))

    o.append(box(36, 304, 730, 58, "Active mask (1) executes; diverged branch lanes (0) step as no-ops", fill=WHITE, stroke=BORDER, size=24, tc=SLATE, bold=False, rx=6))

    # (b) Top-Right: 48-warp resident RF 0c switch vs 80% all-warp stall
    o.append(rect(802, 12, 770, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(802, 12, 770, "(b) 48 Resident Warps: 0c Switch vs. All-Warp Stall", SOFT_TEAL, DTEAL, TEAL))

    o.append(rect(818, 72, 738, 134, fill=WHITE, stroke=TEAL, sw=2.0, rx=8))
    o.append(text(834, 98, "256 KiB On-Chip Registers Hold 48 Warps:", 24, NAVY, True, "start"))
    o.append(box(834, 114, 178, 74, "W0 Stalls\n(DRAM Miss)", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))
    o.append(line(1016, 151, 1138, 151, color=TEAL, sw=3.2, head="end"))
    o.append(ctext(1077, 132, "0c switch", size=24, fill=DTEAL, bold=True))
    o.append(ctext(1077, 174, "no spill", size=22, fill=MUTED, bold=False))
    o.append(box(1142, 114, 398, 74, "W1 .. W47 Issue Immediately\n(Registers Already Resident)", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))

    o.append(rect(818, 220, 738, 144, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=8))
    o.append(text(834, 248, "Once All 48 Warps Hit Memory or Barrier Wait:", 24, CRIMSON, True, "start"))
    o.append(box(834, 266, 138, 78, "Busy\n~20%", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(box(976, 266, 444, 78, "78.5%\u201380.7% All-Warp Stall\n(0 Warps Ready)", fill=WHITE, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))
    o.append(box(1424, 266, 116, 78, "Wake", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))

    # (c) Bottom-Left: Static 1..15c compiler stall vs B0..B5 sector ticket counters
    o.append(rect(16, 398, 770, 372, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 398, 770, "(c) Static 1..15c Stall vs. 6 Scoreboards (B0..B5)", SOFT_AMBER, DORANGE, ORANGE))

    o.append(rect(32, 458, 738, 132, fill=SOFT_BLUE, stroke=NAVY, sw=2.0, rx=8))
    o.append(text(48, 486, "1. Fixed-Latency Math \u2192 Compiler Stall (1..15 cycles):", 24, NAVY, True, "start"))
    o.append(box(48, 502, 316, 72, "FFMA [Stall = 4c]", sub="Range: 1..15c encoded", fill=WHITE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=6))
    o.append(line(368, 538, 412, 538, color=NAVY, sw=3.0, head="end"))
    o.append(box(416, 502, 336, 72, "Ready @ t + 4c", sub="Known at decode", fill=PALE_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=6))

    o.append(rect(32, 604, 738, 150, fill=SOFT_AMBER, stroke=ORANGE, sw=2.0, rx=8))
    o.append(text(48, 632, "2. Variable Memory \u2192 6 Sector Ticket Counters (B0..B5):", 24, DORANGE, True, "start"))
    sb_vals = [("B0", "4", True), ("B1", "0", False), ("B2", "1", True), ("B3", "0", False), ("B4", "0", False), ("B5", "0", False)]
    for idx, (bn, bv, act) in enumerate(sb_vals):
        bx = 48 + idx * 82
        o.append(
            box(
                bx,
                648,
                74,
                88,
                bn,
                sub=f"cnt={bv}",
                fill=SOFT_RED if act else WHITE,
                stroke=CRIMSON if act else BORDER,
                size=24,
                subsize=22,
                tc=CRIMSON if act else SLATE,
                rx=6,
            )
        )
    o.append(line(542, 692, 578, 692, color=TEAL, sw=3.0, head="end"))
    o.append(box(582, 648, 172, 88, "cnt = 0\nWake", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))

    # (d) Bottom-Right: Issue gap 1-8c vs flight latency 2-550c
    o.append(rect(802, 398, 770, 372, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(802, 398, 770, "(d) Issue Gap (1\u20138c) vs. Flight Latency (2\u2013550c)", SOFT_BLUE, NAVY, NAVY))

    o.append(box(822, 464, 240, 68, "Issue Gap: 1\u20138c", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(line(1066, 498, 1106, 498, color=TEAL, sw=2.8, head="start"))
    o.append(text(1114, 506, "Unit accepts next warp in 1\u20138 cycles", 24, DTEAL, True, "start"))

    o.append(box(822, 550, 728, 62, "Flight Latency: 2\u2013550c Until Result Returns", fill=SOFT_BLUE, stroke=NAVY, size=25, tc=NAVY, rx=6))
    o.append(line(826, 622, 1546, 622, color=NAVY, sw=2.4, head="both"))

    regimes = [
        (822, 232, "Math / Tensor", "2\u201316 cycles", SOFT_BLUE, NAVY, NAVY),
        (1070, 232, "L1 / Shared Mem", "20\u201333 cycles", SOFT_TEAL, TEAL, DTEAL),
        (1318, 232, "L2 / GDDR DRAM", "160\u2013550 cycles", SOFT_AMBER, ORANGE, DORANGE),
    ]
    for rx_, rw_, rtop, rbot, rbg, rst, rtc in regimes:
        o.append(box(rx_, 640, rw_, 110, rtop, sub=rbot, fill=rbg, stroke=rst, size=24, subsize=24, tc=rtc, subc=INK, rx=8))

    emit_svg("primer_mech", "".join(o))


# ==============================================================================
# 3. v4_gpu_insights_step{1,2}.pdf + _full.pdf (p021-022)
# ==============================================================================
def _insights_left() -> str:
    o: list[str] = []
    o.append(rect(16, 12, 770, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 770, "Insight 1 (Temporal): Post-Volta Warps Stall Together", SOFT_TEAL, DTEAL, TEAL))

    o.append(box(32, 68, 738, 42, "Since Volta (2017): Tensor Cores + 23b SASS Hints", fill=SOFT_BLUE, stroke=NAVY, size=23, tc=NAVY, rx=8, sw=2.0))

    # Sub-card 1: Post-Volta 128b SASS hints
    o.append(rect(32, 120, 738, 226, fill=WHITE, stroke=TEAL, sw=2.0, rx=10))
    o.append(text(48, 150, "1. Compiler Encodes Wakeup Hints in Every Instruction", 24, NAVY, True, "start"))

    o.append(box(46, 168, 214, 118, "Older GPUs\nDynamic HW\nScoreboard", fill=GREY2, stroke=BORDER, size=24, tc=MUTED, rx=8, dash="6 4"))
    o.append(line(264, 227, 300, 227, color=TEAL, sw=3.2, head="end"))

    o.append(rect(304, 168, 450, 118, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=8))
    o.append(ctext(529, 191, "Post-Volta 128-Bit SASS Instruction", size=24, fill=DTEAL, bold=True))
    o.append(box(318, 212, 140, 60, "Stall 1..15c", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=5))
    o.append(box(464, 212, 118, 60, "B0..B5", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=5))
    o.append(box(588, 212, 152, 60, "105b Op", fill=WHITE, stroke=SLATE, size=24, tc=SLATE, rx=5))
    o.append(ctext(401, 318, "Each warp's wakeup condition is known at issue", size=24, fill=SLATE, bold=True))

    # Sub-card 2: All 4 Sub-Cores stall together -> O(1) per SM-wide stall jump
    o.append(rect(32, 358, 738, 398, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(text(48, 390, "2. All 4 Sub-Cores Issue Briefly, Then Stall Together", 24, NAVY, True, "start"))

    # Stall window background
    o.append(rect(286, 464, 336, 258, fill=SOFT_RED, stroke=CRIMSON, sw=2.0, rx=8, dash="6 4"))

    # Bold Jump Arc on Top
    o.append(path("M 286 456 C 350 402 558 402 620 456", color=TEAL, sw=4.0, head="end"))
    o.append(box(308, 402, 292, 42, "O(1) / SM-Wide Stall Jump", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))

    for idx, sname in enumerate(["SMSP 0", "SMSP 1", "SMSP 2", "SMSP 3"]):
        ry = 496 + idx * 60
        o.append(text(48, ry + 8, sname, 24, NAVY, True, "start"))
        o.append(line(166, ry, 750, ry, color=BORDER, sw=2.2, head="end"))
        o.append(box(176, ry - 20, 108, 40, "Issue", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=5))
        o.append(box(624, ry - 20, 114, 40, "Wake", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=5))

    o.append(box(316, 558, 276, 72, "0 Instructions Issued\n(~80% of SM Cycles)", fill=WHITE, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))

    return "".join(o)


def _insights_right() -> str:
    o: list[str] = []
    o.append(rect(802, 12, 770, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(
        hdr_band(
            802,
            12,
            770,
            "Insight 2 (Spatial): 1 Shared Tag + Four 32B Sectors (128B)",
            SOFT_BLUE,
            NAVY,
            NAVY,
            size=24,
        )
    )

    # Sub-card 1: CPU indivisible block vs GPU 4-sector line
    o.append(rect(818, 74, 738, 286, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(text(834, 106, "1. One Shared Tag Couples Four 32B Sectors (128B Data)", 24, NAVY, True, "start"))

    o.append(ctext(834, 160, "CPU:", size=24, fill=SLATE, bold=True, anchor="start"))
    o.append(box(910, 134, 68, 52, "Tag", fill=GREY, stroke=SLATE, size=23, tc=SLATE, rx=5))
    o.append(
        box(
            990,
            134,
            548,
            52,
            "Indivisible 64B Data Block (1 Valid Bit)",
            fill=WHITE,
            stroke=SLATE,
            size=24,
            tc=SLATE,
            bold=False,
            rx=0,
        )
    )

    o.append(ctext(834, 249, "GPU:", size=24, fill=NAVY, bold=True, anchor="start"))
    o.append(box(910, 206, 68, 86, "Tag", fill=NAVY, stroke=NAVY, size=23, tc=WHITE, rx=5))
    gpu_secs = [
        ("S0: 32B", "Hit (V=1)", PALE_TEAL, TEAL, DTEAL),
        ("S1: 32B", "Empty (0)", GREY2, BORDER, MUTED),
        ("S2: 32B", "Hit (V=1)", PALE_TEAL, TEAL, DTEAL),
        ("S3: 32B", "Sec Miss", SOFT_RED, CRIMSON, CRIMSON),
    ]
    for k, (stitle, ssub, sbg, sst, stc) in enumerate(gpu_secs):
        o.append(
            box(
                990 + k * 137,
                206,
                137,
                86,
                stitle,
                sub=ssub,
                fill=sbg,
                stroke=sst,
                size=22,
                subsize=22,
                tc=stc,
                subc=stc,
                rx=0,
            )
        )
    o.append(ctext(1187, 328, "Tag can hit in L1 while requested sector S3 misses", size=24, fill=CRIMSON, bold=True))

    # Sub-card 2: 1 warp burst touches 1 line vs 32 lines
    o.append(rect(818, 378, 738, 374, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(text(834, 410, "2. One 32-Lane Warp Burst Touches 1 or 32 Lines", 24, NAVY, True, "start"))

    o.append(box(918, 430, 538, 58, "32-Thread Warp Request (T0 .. T31, 4B each)", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=8))
    o.append(line(1080, 488, 1000, 530, color=TEAL, sw=3.0, head="end"))
    o.append(line(1294, 488, 1374, 530, color=CRIMSON, sw=3.0, head="end"))

    # Left: Contiguous -> 1 line
    o.append(rect(834, 534, 344, 198, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=8))
    o.append(ctext(1006, 564, "Contiguous: 1 Line", size=25, fill=DTEAL, bold=True))
    o.append(box(846, 588, 54, 68, "Tag", fill=NAVY, stroke=NAVY, size=22, tc=WHITE, rx=5))
    for k in range(4):
        o.append(box(910 + k * 64, 588, 64, 68, f"S{k}", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=0))
    o.append(ctext(1006, 696, "1 Tag + 4 \u00d7 32B (128B)", size=24, fill=INK, bold=True))

    # Right: Strided -> 32 lines
    o.append(rect(1196, 534, 344, 198, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=8))
    o.append(ctext(1368, 564, "Strided: 32 Lines", size=25, fill=CRIMSON, bold=True))
    o.append(box(1210, 588, 128, 68, "Line 0\nS0", fill=WHITE, stroke=CRIMSON, size=22, tc=CRIMSON, rx=4))
    o.append(ctext(1368, 622, "...", size=28, fill=CRIMSON, bold=True))
    o.append(box(1398, 588, 128, 68, "Line 31\nS0", fill=WHITE, stroke=CRIMSON, size=22, tc=CRIMSON, rx=4))
    o.append(ctext(1368, 696, "32 Tags, 1 Sector Each", size=24, fill=CRIMSON, bold=True))

    return "".join(o)


def build_insights() -> None:
    left = _insights_left()
    right = _insights_right()
    emit_svg("insights_step1", left)
    emit_svg("insights_step2", left + veil(16, 12, 770, 758) + right)
    emit_svg("insights_full", left + right)


# ==============================================================================
# 4. v4_gpu_slow_step{1,2}.pdf + _full.pdf (p023-024)
# ==============================================================================
def _slow_left() -> str:
    o: list[str] = []
    o.append(rect(16, 12, 756, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 756, "Why Cycle-Driven GPU Simulators Are Slow", SOFT_RED, CRIMSON, CRIMSON))

    # Top card: Forced +1 Clock Loop
    o.append(rect(32, 74, 724, 278, fill=WHITE, stroke=CRIMSON, sw=2.0, rx=10))
    o.append(text(48, 106, "1. Every Clock Tick (+1) Shifts 76 Latch Arrays", 24, NAVY, True, "start"))

    # Loop back arrow above 3 boxes
    o.append(path("M 636 184 L 636 138 L 152 138 L 152 180", color=CRIMSON, sw=2.8, head="end"))
    o.append(box(248, 120, 292, 36, "Clock t \u2192 t + 1 (dt = 1)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=6, sw=1.8))

    o.append(box(46, 184, 214, 112, "Shift 52\nPipe Arrays", sub="Stage latches >> 1", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=22, tc=CRIMSON, rx=8))
    o.append(line(262, 240, 284, 240, color=CRIMSON, sw=2.8, head="end"))
    o.append(box(288, 184, 214, 112, "Shift 24\nReg Ports", sub="Bank latches >> 1", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=22, tc=CRIMSON, rx=8))
    o.append(line(504, 240, 526, 240, color=CRIMSON, sw=2.8, head="end"))
    o.append(box(530, 184, 212, 112, "Poll 48\nWarps", sub="Stall counters -1", fill=SOFT_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=8))

    o.append(ctext(394, 328, "76 array shifts/SM every cycle, even when 0 warps issue", size=24, fill=SLATE, bold=True))

    # Bottom card: Active SM Cycle Breakdown + 3 Representative Kernel Families
    o.append(rect(32, 370, 724, 382, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(text(48, 404, "2. Active SM Cycles: Only 1 in 5 Issues Work", 24, NAVY, True, "start"))

    o.append(box(48, 424, 148, 78, "Issue\n19\u201322%", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(box(200, 424, 540, 78, "78.5% (SM86) / 80.7% (SM120)\nIdle Stalls", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))

    o.append(ctext(394, 536, "3 Representative Kernel Families", size=24, fill=NAVY, bold=True))

    fams = [
        ("BF16 GEMM", 27.7, 72.3),
        ("BF16 RMSNorm", 16.3, 83.7),
        ("BF16 SiLU", 14.2, 85.8),
    ]
    for i, (fname, act_p, stl_p) in enumerate(fams):
        fx = 46 + i * 236
        fw = 222
        o.append(rect(fx, 556, fw, 176, fill=GREY2, stroke=BORDER, sw=1.8, rx=8))
        o.append(ctext(fx + fw / 2, 588, fname, size=24, fill=NAVY, bold=True))
        bw_tot = fw - 28
        bw_act = bw_tot * act_p / 100.0
        o.append(rect(fx + 14, 616, bw_act, 36, fill=TEAL, stroke=DTEAL, sw=1.5, rx=0))
        o.append(rect(fx + 14 + bw_act, 616, bw_tot - bw_act, 36, fill=CRIMSON, stroke=DRED, sw=1.5, rx=0))
        o.append(ctext(fx + fw / 2, 686, f"{stl_p:.1f}% stalled", size=24, fill=CRIMSON, bold=True))

    return "".join(o)


def _slow_right() -> str:
    spd_all = json.loads(read_paper_text(DATA_DIR / "speed_comparison_summary.json"))
    gm = spd_all["geomean"]
    cw = spd_all["cohort_workloads"]
    ours_kips = float(gm["ours_replay_kips"])
    as84_kips = float(gm["accelsim_84sm_kips"])
    m25_kips = float(gm["micro25_kips"])
    ours_rng = (min(float(v["ours_replay_kips"]) for v in cw.values()), max(float(v["ours_replay_kips"]) for v in cw.values()))
    as_rng = (12.5, max(float(v["accelsim_84sm_kips"]) for v in cw.values()))
    m25_rng = (min(float(v["micro25_kips"]) for v in cw.values()), max(float(v["micro25_kips"]) for v in cw.values()))

    o: list[str] = []
    o.append(rect(788, 12, 784, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(788, 12, 784, "Simulator Speed vs. Hardware Error (Higher = Better)", SOFT_BLUE, NAVY, NAVY))

    # Plot frame
    px0, py0, pw, ph = 898, 84, 646, 596
    o.append(rect(px0, py0, pw, ph, fill=WHITE, stroke="none", rx=4))

    def x_px(kips: float) -> float:
        lo, hi = math.log10(0.45), math.log10(3200.0)
        return px0 + (math.log10(kips) - lo) / (hi - lo) * pw

    def y_px(err_pct: float) -> float:
        # 0% at top (py0 + 24), 96% at bottom (py0 + ph - 12)
        return py0 + 24 + (err_pct / 96.0) * (ph - 36)

    # Shaded green target region (KIPS >= 220, err <= 14%)
    gx = x_px(220.0)
    gy = y_px(14.0)
    o.append(rect(gx, py0 + 4, px0 + pw - gx, gy - (py0 + 4), fill=PALE_TEAL, stroke=TEAL, sw=1.5, rx=4, dash="6 4", fop=0.65))

    # Grid lines & ticks
    for xv, xlbl in ((1, "1"), (10, "10"), (100, "100"), (1000, "1,000")):
        xx = x_px(xv)
        o.append(line(xx, py0, xx, py0 + ph, color=GRID, sw=1.6))
        o.append(line(xx, py0 + ph, xx, py0 + ph + 8, color=SLATE, sw=2.2))
        o.append(text(xx, py0 + ph + 34, xlbl, size=22, fill=INK, bold=True))

    for yv in (0, 20, 40, 60, 80, 95):
        yy = y_px(yv)
        o.append(line(px0, yy, px0 + pw, yy, color=GRID, sw=1.6))
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 14, yy, f"{yv}%", size=22, fill=INK, bold=True, anchor="end"))

    o.append(line(px0, py0, px0, py0 + ph, color=SLATE, sw=2.4))
    o.append(line(px0, py0 + ph, px0 + pw, py0 + ph, color=SLATE, sw=2.4))
    o.append(ctext(px0 + pw / 2, 744, "Simulation Speed (KIPS, log scale)", size=24, fill=NAVY, bold=True))
    o.append(text(820, py0 + ph / 2, "Mean IPC / Cycle Error (%)", size=24, fill=NAVY, bold=True, rot=-90))

    def draw_pt(xv, xlo, xhi, yv, ylo, yhi, col, shape="circle"):
        cx, cy = x_px(xv), y_px(yv)
        o.append(line(x_px(xlo), cy, x_px(xhi), cy, color=col, sw=2.6))
        if yhi > ylo:
            o.append(line(cx, y_px(ylo), cx, y_px(yhi), color=col, sw=2.6))
        if shape == "circle":
            o.append(circle(cx, cy, 9, fill=col, stroke=WHITE, sw=2.2))
        elif shape == "square":
            o.append(rect(cx - 8, cy - 8, 16, 16, fill=col, stroke=WHITE, sw=2.0, rx=2))
        elif shape == "tri":
            o.append(poly([(cx, cy - 10), (cx - 9, cy + 8), (cx + 9, cy + 8)], fill=col, stroke=WHITE, sw=2.0))
        elif shape == "diamond":
            o.append(poly([(cx, cy - 10), (cx + 10, cy), (cx, cy + 10), (cx - 10, cy)], fill=col, stroke=WHITE, sw=2.0))
        elif shape == "star":
            o.append(poly(star_pts(cx, cy, 16, 7), fill=TEAL, stroke=NAVY, sw=2.2))
        return cx, cy

    # 1. GPGPU-Sim
    c1x, c1y = draw_pt(1.55, 0.8, 3.0, 64.5, 35.0, 94.0, CRIMSON, "circle")
    o.append(line(c1x + 10, c1y + 6, 1020, 560, color=CRIMSON, sw=2.0))
    o.append(box(1024, 526, 304, 68, "GPGPU-Sim [Cycle]", sub="0.8\u20133 KIPS, 35\u201394%", fill=SOFT_RED, stroke=CRIMSON, size=22, subsize=22, tc=CRIMSON, rx=6))

    # 2. Accel-Sim
    c2x, c2y = draw_pt(as84_kips, as_rng[0], as_rng[1], 38.0, 15.0, 61.0, ORANGE, "square")
    o.append(line(c2x - 8, c2y + 6, 1182, 412, color=ORANGE, sw=2.0))
    o.append(box(912, 382, 268, 68, "Accel-Sim [Cycle]", sub="12.5\u201354 KIPS, 15\u201361%", fill=SOFT_AMBER, stroke=ORANGE, size=22, subsize=22, tc=DORANGE, rx=6))

    # 3. MICRO '25
    c3x, c3y = draw_pt(m25_kips, m25_rng[0], m25_rng[1], 20.4, 13.4, 20.4, CRIMSON, "tri")
    o.append(line(c3x - 8, c3y + 4, 1152, 272, color=CRIMSON, sw=2.0))
    o.append(box(910, 240, 240, 68, "MICRO '25 [Cycle]", sub="25.9 KIPS, 20.4%", fill=SOFT_RED, stroke=CRIMSON, size=22, subsize=22, tc=CRIMSON, rx=6))

    # 4. MGPUSim [Event-Tick]
    c4x, c4y = draw_pt(49.16, 27.0, 89.5, 10.05, 8.1, 12.0, BLUE, "diamond")
    o.append(line(c4x - 10, c4y, 1192, 142, color=BLUE, sw=2.0))
    o.append(box(910, 104, 280, 68, "MGPUSim [Event-Tick]", sub="27\u201390 KIPS, 8\u201312%", fill=SOFT_BLUE, stroke=BLUE, size=22, subsize=22, tc=NAVY, rx=6))

    # 5. NVArchSim
    c5x, c5y = draw_pt(86.6, 30.0, 250.0, 17.0, 14.0, 20.0, MUTED, "square")
    o.append(line(c5x + 6, c5y + 8, 1396, 404, color=MUTED, sw=2.0))
    o.append(box(1268, 406, 268, 68, "NVArchSim [Cycle]", sub="30\u2013250 KIPS, ~17%", fill=GREY2, stroke=SLATE, size=22, subsize=22, tc=SLATE, rx=6))

    # 6. GPUsim (Ours) -- positioned cleanly above Accel-Sim whisker (y=330) & right of NVArchSim (x=1281)
    cox, coy = draw_pt(ours_kips, ours_rng[0], ours_rng[1], 9.36, 6.70, 12.43, TEAL, "star")
    o.append(line(cox, coy + 16, 1420, 210, color=TEAL, sw=2.8, head="start"))
    o.append(
        box(
            1288,
            212,
            262,
            102,
            "GPUsim: 552.6 KIPS",
            sub="315\u2013556K (625 Wklds)\n6.7\u20139.9% IPC (21.3x)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            rx=8,
            sw=2.5,
        )
    )

    return "".join(o)


def build_slow() -> None:
    left = _slow_left()
    right = _slow_right()
    emit_svg("slow_step1", left)
    emit_svg("slow_step2", left + veil(16, 12, 756, 758) + right)
    emit_svg("slow_full", left + right)


# ==============================================================================
# 5. v4_gpu_ch5_07_step{1..3}.pdf + _full.pdf (p025-027, Authentic TikZ Floorplan)
# ==============================================================================
TIKZ_WRAPPER = r"""\documentclass[border=0pt]{standalone}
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

\begin{document}%
\def\AnimStep{__STEP__}%
\ignorespaces\input{__TIKZ_FILE__}\unskip%
\end{document}
"""


def build_ch5_07_tikz() -> None:
    """Compile standalone copy of authentic fig_ch5_07_sm_microarch.tikz into figures/v2_pdf/."""
    orig_path = OPENING_ROOT / "scripts" / "pedagogical_tikz" / "fig_ch5_07_sm_microarch.tikz"
    raw = orig_path.read_text(encoding="utf-8")

    # 1. Qualify O(1) -> O(1)/Issue and O(1)/PC, and replace unexplained Xu64 -> Special Math
    raw = raw.replace(
        r"\tspill{4.36}{10.84}{3.12}{0.38}{$\mathcal{O}(1)$ Table Lookup}",
        r"\tspill{4.32}{10.84}{3.16}{0.38}{$\mathcal{O}(1)$/Issue Stamp}",
    )
    raw = raw.replace(
        r"\filldraw[nextbox] (2.08, 7.918) rectangle (3.62, 8.535);",
        r"\filldraw[nextbox] (2.03, 7.918) rectangle (3.67, 8.535);",
    )
    raw = raw.replace(
        r"\node[font=\figFont\bfseries\fontsize{7.4}{8.2}\selectfont, text=nextText] at (2.85, 8.072) {Table $\mathcal{O}(1)$};",
        r"\node[font=\figFont\bfseries\fontsize{6.8}{7.6}\selectfont, text=nextText] at (2.85, 8.072) {Table ($\mathcal{O}(1)$/PC)};",
    )
    raw = raw.replace("SFU / Xu64", "Special Math")

    # 2. Add subtle muted labels inside the empty muted grey boxes in (b) and (c) so zero boxes look broken
    b_muted_labels = r"""
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (1.18, 8.226) {Inst.\ Buffer};
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (2.15, 4.874) {SFU};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (1.20, 3.595) {INT 32};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (1.20, 3.210) {FP 32};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (1.20, 2.824) {Tensor};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (2.865, 3.342) {Bank 0};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (3.865, 3.342) {Bank 1};
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (6.165, 7.190) {SMSP 1..3};
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (6.15, 4.445) {L1D};
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (6.15, 3.055) {SMEM};
"""
    c_muted_labels = r"""
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (0.83, 9.627) {Fetch};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (0.83, 8.987) {Decode};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (2.56, 9.627) {L0 Icache};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (2.56, 8.987) {Stream Buf};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55, rotate=90] at (4.10, 8.866) {Arbiter};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (1.16, 8.226) {Inst.\ Buffer};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (1.66, 6.308) {Issue};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (0.88, 5.635) {Alloc};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (2.17, 5.635) {Ctrl};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (3.66, 5.635) {Mem Loc};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (0.92, 4.874) {RF Rd};
  \node[font=\figFont\fontsize{6.7}{7.5}\selectfont, text=figSlate!55] at (2.15, 4.874) {SFU};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (1.20, 3.595) {FP32/INT};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (2.815, 3.772) {Reg};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (2.815, 3.342) {Bank 0};
  \node[font=\figFont\fontsize{6.5}{7.3}\selectfont, text=figSlate!55] at (3.815, 3.342) {Bank 1};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (5.28, 9.379) {Arb};
  \node[font=\figFont\fontsize{6.8}{7.6}\selectfont, text=figSlate!55] at (6.165, 7.190) {SMSP 1..3};
  \node[font=\figFont\fontsize{6.6}{7.4}\selectfont, text=figSlate!55] at (5.28, 5.635) {Arb};
"""
    raw = raw.replace(
        "% Writeback Return Bus\n  \\draw[wbwire]",
        b_muted_labels + "  % Writeback Return Bus\n  \\draw[wbwire]",
    )
    raw = raw.replace(
        "% Writeback Return Bus\n  \\draw[wbwireC]",
        c_muted_labels + "  % Writeback Return Bus\n  \\draw[wbwireC]",
    )

    # 3. Enforce Strict Progressive Law: 100% blank-white future (j > s) + 0.68 white veil on past (j < s) + 0.0px shift
    raw = raw.replace(
        "\\ifnum\\AnimStep=2\n\\begin{scope}[shift={(0.0, 0.0)}, transparency group, opacity=0.70]\n\\else\n\\begin{scope}[shift={(0.0, 0.0)}]\n\\fi",
        "\\begin{scope}[shift={(0.0, 0.0)}]",
    )
    raw = raw.replace(
        "  \\node[font=\\figFont\\bfseries\\fontsize{7.3}{8.2}\\selectfont, text=figBlue!95!black, fill=figPaper, draw=none, rounded corners=1.4pt, inner xsep=2.4pt, inner ysep=1.2pt] at (4.35, 1.016) {WB (512b $\\gg 1$)};\n\\end{scope}",
        "  \\node[font=\\figFont\\bfseries\\fontsize{7.3}{8.2}\\selectfont, text=figBlue!95!black, fill=figPaper, draw=none, rounded corners=1.4pt, inner xsep=2.4pt, inner ysep=1.2pt] at (4.35, 1.016) {WB (512b $\\gg 1$)};\n"
        "  \\ifnum\\AnimStep=2\\fill[white, opacity=0.68] (-0.04, 0.02) rectangle (7.64, 12.18);\\fi\n"
        "  \\ifnum\\AnimStep=3\\fill[white, opacity=0.68] (-0.04, 0.02) rectangle (7.64, 12.18);\\fi\n"
        "\\end{scope}",
    )
    raw = raw.replace(
        "\\ifnum\\AnimStep=1\n\\begin{scope}[shift={(7.84, 0.0)}, transparency group, opacity=0.15]\n\\else\n\\begin{scope}[shift={(7.84, 0.0)}]\n\\fi",
        "\\ifnum\\AnimStep>1\n\\begin{scope}[shift={(7.84, 0.0)}]",
    )
    raw = raw.replace(
        "  \\draw[wbwire] (6.15, 1.92) -- (6.15, 1.589) -- (4.40, 1.589);\n\\end{scope}",
        "  \\draw[wbwire] (6.15, 1.92) -- (6.15, 1.589) -- (4.40, 1.589);\n"
        "  \\ifnum\\AnimStep=3\\fill[white, opacity=0.68] (-0.04, 0.02) rectangle (7.64, 12.18);\\fi\n"
        "\\end{scope}\n\\fi",
    )
    raw = raw.replace(
        "\\ifnum\\AnimStep=3\n\\begin{scope}[shift={(15.68, 0.0)}]\n\\else\n\\begin{scope}[shift={(15.68, 0.0)}, transparency group, opacity=0.15]\n\\fi",
        "\\ifnum\\AnimStep>2\n\\begin{scope}[shift={(15.68, 0.0)}]",
    )
    raw = raw.replace(
        "  \\draw[wbwireC] (6.15, 1.92) -- (6.15, 1.589) -- (4.40, 1.589);\n\\end{scope}",
        "  \\draw[wbwireC] (6.15, 1.92) -- (6.15, 1.589) -- (4.40, 1.589);\n\\end{scope}\n\\fi",
    )

    step_specs = [
        (1, "v4_gpu_ch5_07_step1"),
        (2, "v4_gpu_ch5_07_step2"),
        (3, "v4_gpu_ch5_07_step3"),
        (4, "v4_gpu_ch5_07_full"),
    ]
    for step_num, out_stem in step_specs:
        with tempfile.TemporaryDirectory(prefix=f"tikz_{out_stem}_") as tmpd:
            tmp = Path(tmpd)
            tikz_name = "v4_ch5_07.tikz"
            (tmp / tikz_name).write_text(raw, encoding="utf-8")
            tex_src = TIKZ_WRAPPER.replace("__STEP__", str(step_num)).replace("__TIKZ_FILE__", tikz_name)
            tex_file = tmp / f"{out_stem}.tex"
            tex_file.write_text(tex_src, encoding="utf-8")
            res = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_file.name],
                cwd=str(tmp),
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2000:]}\n{res.stderr}")
            log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
            warns = [ln for ln in log_txt.splitlines() if ("Overfull" in ln or "Underfull" in ln)]
            if warns:
                raise RuntimeError(f"Box warning in {out_stem}:\n" + "\n".join(warns))
            out_pdf = PDF_DIR / f"{out_stem}.pdf"
            shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)
            verify_and_rasterize_pdf(out_pdf)


# ==============================================================================
# 6. v4_gpu_ne_step{1,2}.pdf + _full.pdf (p028-029, replaces v2_upg_gpu_ne)
# ==============================================================================
def _ne_top() -> str:
    o: list[str] = []
    # Panel (a) Top-Left (x=16..932, y=12..382, w=916)
    o.append(rect(16, 12, 916, 370, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 916, "(a) 128-Bit GPU Instruction & Full 23-Bit Prefix", SOFT_BLUE, NAVY, NAVY))

    o.append(text(30, 82, "[127]", 22, NAVY, True, "start"))
    o.append(text(358, 82, "23b Compiler Hints", 24, NAVY, True, "middle"))
    o.append(text(694, 82, "[105]", 22, NAVY, True, "end"))
    o.append(text(704, 82, "[104]", 22, DTEAL, True, "start"))
    o.append(text(814, 82, "105b", 22, DTEAL, True, "middle"))
    o.append(text(918, 82, "[0]", 22, DTEAL, True, "end"))

    # Full 23-bit prefix: [Wait 6b | Yield 1b | Stall 4b | Wr/Rd Bar 6b | Reuse 4b · Pad 2b] + 105b Payload
    chips = [
        (30, 104, "Wait 6b", SOFT_RED, CRIMSON),
        (136, 94, "Yield 1b", SOFT_BLUE, BLUE),
        (232, 100, "Stall 4b", SOFT_TEAL, TEAL),
        (334, 154, "Wr/Rd Bar 6b", SOFT_AMBER, ORANGE),
        (490, 206, "Reuse 4b \u00b7 Pad 2b", PALE_AMBER, AMBER),
        (698, 220, "Opcode + Regs", SOFT_TEAL, DTEAL),
    ]
    for cx, cw, lbl, bg, st in chips:
        o.append(box(cx, 90, cw, 44, lbl, fill=bg, stroke=st, size=22, tc=INK, rx=5, sw=2.0))

    # Column headers for self-consistent 5-row tile chain
    o.append(text(98, 160, "Opcode", 22, SLATE, True))
    o.append(text(266, 160, "Wait Mask", 22, SLATE, True))
    o.append(text(406, 160, "Stall", 22, SLATE, True))
    o.append(text(586, 160, "Barrier / RFC Action", 22, SLATE, True))
    o.append(text(814, 160, "Tile Role", 22, SLATE, True))

    rows = [
        ("LDGSTS", "None", "+2c", "Set Wr=B0, Rd=B1", "DRAM copy", SOFT_AMBER, ORANGE),
        ("IADD3", "Wait B1 = 0", "+2c", "None", "Addr math", SOFT_BLUE, BLUE),
        ("DEPBAR", "Wait B0 = 0", "+4c", "Fills clear B0", "Wait L1 fill", SOFT_RED, CRIMSON),
        ("LDSM", "None", "+4c", "Set Wr=B2", "SMEM load", PALE_AMBER, AMBER),
        ("HMMA", "Wait B2 = 0", "+8c", "Reuse RFC", "Tensor MMA", SOFT_TEAL, TEAL),
    ]
    for idx, (op, wt, st_c, bar, role, rbg, rst) in enumerate(rows):
        ry = 170 + idx * 41
        o.append(box(30, ry, 136, 36, op, fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=5, sw=1.9))
        wt_bg = SOFT_RED if "Wait" in wt else GREY2
        wt_st = CRIMSON if "Wait" in wt else BORDER
        o.append(box(172, ry, 188, 36, wt, fill=wt_bg, stroke=wt_st, size=22, tc=INK, rx=5, sw=1.8))
        o.append(box(366, ry, 80, 36, st_c, fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=5, sw=1.8))
        b_bg = rbg if bar != "None" else GREY2
        b_st = rst if bar != "None" else BORDER
        o.append(box(452, ry, 268, 36, bar, fill=b_bg, stroke=b_st, size=22, tc=INK, rx=5, sw=1.8))
        o.append(box(726, ry, 192, 36, role, fill=WHITE, stroke=BORDER, size=22, tc=SLATE, bold=False, rx=5, sw=1.6))

    # Panel (b) Top-Right (x=946..1572, y=12..382, w=626)
    o.append(rect(946, 12, 626, 370, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(946, 12, 626, "(b) Hardware MAX Gate & O(1)/Stall Jump", SOFT_TEAL, DTEAL, TEAL))

    timers = [
        ("Stall", SOFT_TEAL, TEAL),
        ("Pipe", SOFT_BLUE, BLUE),
        ("SMEM", PALE_TEAL, DTEAL),
        ("Queue", PALE_AMBER, AMBER),
        ("Sync", SOFT_BLUE, NAVY),
        ("B0..5", SOFT_RED, CRIMSON),
    ]
    for i, (tlbl, tbg, tst) in enumerate(timers):
        tx = 960 + i * 100
        o.append(box(tx, 76, 92, 52, tlbl, fill=tbg, stroke=tst, size=24, tc=INK, rx=6, sw=2.2))
        o.append(line(tx + 46, 128, tx + 46, 156, color=tst, sw=2.6, head="end"))

    o.append(box(960, 158, 598, 50, "MAX Gate: Warp Ready Cycle (Latest of 6)", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=8, sw=2.4))
    o.append(line(1259, 208, 1259, 234, color=NAVY, sw=2.8, head="end"))
    o.append(box(1054, 236, 410, 44, "Any Warp Ready Now?", fill=PALE_AMBER, stroke=AMBER, size=24, tc=INK, rx=8, sw=2.4))

    o.append(path("M 1126 280 L 1102 304", color=TEAL, sw=2.8, head="end"))
    o.append(text(1078, 298, "Yes (20%)", 24, DTEAL, True, "end"))
    o.append(path("M 1392 280 L 1416 304", color=ORANGE, sw=2.8, head="end"))
    o.append(text(1440, 298, "No (80%)", 24, DORANGE, True, "start"))

    o.append(box(960, 306, 290, 64, "Issue Ready Warp", sub="Clock + 1 (O(1)/issue)", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, subc=INK, rx=8))
    o.append(box(1268, 306, 290, 64, "O(1)/Stall Jump", sub="Earliest wakeup", fill=SOFT_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, subc=INK, rx=8))

    return "".join(o)


def _ne_bottom() -> str:
    o: list[str] = []
    # Panel (c) Bottom-Left (x=16..932, y=398..770, w=916)
    o.append(rect(16, 398, 916, 372, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 398, 916, "(c) Six Readiness Timers Inside One SM", SOFT_BLUE, NAVY, NAVY))

    o.append(rect(32, 456, 654, 224, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(rect(32, 456, 654, 36, fill=NAVY, stroke="none", rx=8))
    o.append(ctext(359, 474, "Sub-Core 0 (SMSP 0: 12 Warps)", size=24, fill=WHITE, bold=True))

    o.append(box(46, 500, 306, 60, "1. Compiler Stall", sub="1..15 cycles", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=24, tc=DTEAL, rx=6))
    o.append(box(366, 500, 306, 60, "2. Scoreboard B0..5", sub="Pending misses", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=24, tc=DRED, rx=6))
    o.append(box(46, 568, 306, 60, "3. Math Pipe Gap", sub="ALU & Tensor", fill=SOFT_BLUE, stroke=BLUE, size=24, subsize=24, tc=NAVY, rx=6))
    o.append(box(366, 568, 306, 60, "4. Mem Queue", sub="Ring timestamps", fill=PALE_AMBER, stroke=AMBER, size=24, subsize=24, tc=DORANGE, rx=6))
    o.append(box(46, 636, 626, 36, "64 KiB Regs + 4-Slot Register Reuse Cache (RFC)", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=INK, rx=5))

    o.append(rect(702, 456, 214, 224, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(rect(702, 456, 214, 36, fill=NAVY, stroke="none", rx=8))
    o.append(ctext(809, 474, "SMSP 1..3", size=24, fill=WHITE, bold=True))
    o.append(ctext(809, 544, "Same Timers", size=24, fill=NAVY, bold=True))
    o.append(ctext(809, 582, "1 .. 4", size=24, fill=SLATE, bold=True))
    o.append(ctext(809, 624, "36 Warps", size=24, fill=MUTED, bold=False))

    o.append(line(359, 680, 359, 704, color=ORANGE, sw=2.8, head="end"))
    o.append(line(809, 680, 809, 704, color=ORANGE, sw=2.8, head="end"))
    o.append(text(584, 698, "4-to-1 Arbiter", 24, DORANGE, True))

    o.append(box(32, 706, 512, 52, "5. Shared L1 & 32-Bank SMEM", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=8))
    o.append(box(558, 706, 358, 52, "6. Block Barrier & TMA", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=8))

    # Panel (d) Bottom-Right (x=946..1572, y=398..770, w=626)
    o.append(rect(946, 398, 626, 372, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(946, 398, 626, "(d) Fixed Stamp vs. 4-Sector Countdown", SOFT_TEAL, DTEAL, TEAL))

    o.append(rect(960, 456, 598, 128, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=10))
    o.append(text(976, 484, "Fixed-Latency Math & Scratchpad Stamp:", 24, DTEAL, True, "start"))
    o.append(box(970, 498, 134, 72, "Issue @ t", fill=WHITE, stroke=TEAL, size=23, tc=INK, rx=6))
    o.append(line(1106, 534, 1126, 534, color=TEAL, sw=2.6, head="end"))
    o.append(box(1130, 498, 282, 72, "ALU +2..4c / HMMA +16c\nLDSM +20..29c", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(line(1414, 534, 1434, 534, color=TEAL, sw=2.6, head="end"))
    o.append(box(1438, 498, 110, 72, "Stamp\nt + L", fill=WHITE, stroke=NAVY, size=23, tc=NAVY, rx=6))

    o.append(rect(960, 596, 598, 162, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=10))
    o.append(text(976, 626, "Variable L1 Miss (4 Missed 32B Sectors):", 24, DORANGE, True, "start"))
    tickets = [
        ("Miss", "B0 = 4", SOFT_RED, CRIMSON),
        ("S0 Fill", "B0 = 3", SOFT_RED, CRIMSON),
        ("S1 Fill", "B0 = 2", PALE_AMBER, AMBER),
        ("S2 Fill", "B0 = 1", PALE_AMBER, AMBER),
        ("S3 Fill", "0 Wake", PALE_TEAL, TEAL),
    ]
    for idx, (top_l, bot_l, sbg, sst) in enumerate(tickets):
        sx = 972 + idx * 116
        o.append(box(sx, 642, 104, 102, top_l, sub=bot_l, fill=sbg, stroke=sst, size=22, subsize=22, tc=INK, subc=DTEAL if idx == 4 else DRED, rx=7))
        if idx < 4:
            o.append(line(sx + 105, 693, sx + 115, 693, color=ORANGE, sw=2.4, head="end"))

    return "".join(o)


def build_ne() -> None:
    top = _ne_top()
    bot = _ne_bottom()
    emit_svg("ne_step1", top)
    emit_svg("ne_step2", top + veil(16, 12, 1556, 370) + bot)
    emit_svg("ne_full", top + bot)


# ==============================================================================
# 7. v4_gpu_lookahead_step{1,2,3}.pdf + _full.pdf (p030-032)
# ==============================================================================
def _lookahead_base() -> str:
    o: list[str] = []
    # Top banner (always visible)
    o.append(rect(16, 12, 1556, 72, fill=SOFT_BLUE, stroke=CARD_EDGE, sw=2, rx=10))
    o.append(box(28, 22, 742, 52, "Global Min-Heap O(log P):  Fill \u2192 Request \u2192 Wake", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=8))
    o.append(text(800, 56, "Line X in L2:", 24, INK, True, "start"))
    o.append(box(964, 22, 192, 52, "S0: Miss (0)", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=6))
    o.append(box(1166, 22, 184, 52, "S1: Hit (1)", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(box(1360, 22, 198, 52, "S2..S3: Idle", fill=GREY2, stroke=BORDER, size=24, tc=MUTED, rx=6))

    # Main timeline card & 4 track labels (always visible, zero shift)
    o.append(rect(16, 96, 1556, 674, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    tracks = [
        (246, "SM 0 Core", NAVY),
        (386, "SM 1 Core", NAVY),
        (526, "Shared L2", DTEAL),
        (666, "GDDR DRAM", DORANGE),
    ]
    for ty, tlbl, tcol in tracks:
        o.append(text(34, ty + 8, tlbl, 25, tcol, True, "start"))
        o.append(line(208, ty, 1548, ty, color=GRID, sw=2.4))
    return "".join(o)


def _lookahead_s1() -> str:
    o: list[str] = []
    # Unclamped hazard callout strip at top of timeline card
    o.append(box(208, 108, 536, 62, "Unclamped Hazard: 180\u2192646\nskips SM 1 request @ 220", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=8))

    # Requests @ 180, 220 + Pending-Miss Merge + DRAM +466c
    o.append(box(224, 204, 214, 84, "Req @ 180", sub="Sectors S0, S1", fill=PALE_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=8))
    o.append(box(392, 344, 214, 84, "Req @ 220", sub="Sector S0", fill=PALE_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=8))
    o.append(box(364, 484, 300, 84, "L2 Pending-Miss Merge", sub="S0: 180 + 220", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8))
    o.append(box(430, 624, 290, 84, "Fetch S0 (+466c)", sub="180 + 466 = 646", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, rx=8))

    o.append(path("M 331 288 L 331 526 L 360 526", color=NAVY, sw=2.8, head="end"))
    o.append(line(499, 428, 499, 480, color=NAVY, sw=2.8, head="end"))
    o.append(path("M 518 568 L 518 620", color=ORANGE, sw=2.8, head="end"))

    o.append(ctext(331, 740, "t = 180", size=24, fill=SLATE, bold=True))
    o.append(ctext(499, 740, "t = 220", size=24, fill=SLATE, bold=True))
    return "".join(o)


def _lookahead_s2() -> str:
    o: list[str] = []
    # Safe lookahead horizon pill
    o.append(box(762, 108, 786, 62, "Min L2 Hit Floor: +210c Ampere (SM86) / +160c Blackwell (SM120)", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=8))

    # Shaded safe horizon bars (label placed cleanly above arrow)
    o.append(rect(442, 204, 272, 72, fill=SOFT_BLUE, stroke=BLUE, sw=2.0, rx=6, dash="6 4"))
    o.append(ctext(578, 226, "+210c Safe Jump", size=22, fill=NAVY, bold=True))

    o.append(rect(612, 344, 264, 72, fill=SOFT_BLUE, stroke=BLUE, sw=2.0, rx=6, dash="6 4"))
    o.append(ctext(704, 366, "+210c Safe Jump", size=22, fill=NAVY, bold=True))

    # Clamp nodes @ 390 and 430
    o.append(box(720, 204, 224, 84, "Clamp @ 390", sub="S1 Hit (B0: 2\u21921)", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, rx=8))
    o.append(box(720, 484, 224, 84, "L2 Hit @ 390", sub="Reply S1 \u2192 SM 0", fill=PALE_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8))
    o.append(box(882, 344, 222, 84, "Clamp @ 430", sub="Sleep in Heap", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, rx=8))

    o.append(line(438, 254, 716, 254, color=BLUE, sw=2.8, head="end"))
    o.append(line(664, 526, 716, 526, color=TEAL, sw=2.8, head="end"))
    o.append(line(832, 484, 832, 292, color=TEAL, sw=3.0, head="end"))
    o.append(line(606, 394, 878, 394, color=BLUE, sw=2.8, head="end"))

    o.append(line(993, 178, 993, 716, color=ORANGE, sw=2.4, dash="7 5"))
    o.append(ctext(832, 740, "t = 390", size=24, fill=SLATE, bold=True))
    o.append(ctext(993, 740, "t = 430", size=24, fill=DORANGE, bold=True))
    return "".join(o)


def _lookahead_s3() -> str:
    o: list[str] = []
    # Wake @ 646 + Fill @ 646
    o.append(box(1126, 204, 220, 84, "Wake @ 646", sub="B0 = 0 (Done)", fill=PALE_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8))
    o.append(box(1126, 344, 220, 84, "Wake @ 646", sub="Merged S0 Fill", fill=PALE_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8))
    o.append(box(1126, 484, 220, 84, "Fill @ 646", sub="S0 \u2192 SM 0 & 1", fill=PALE_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8))

    o.append(line(944, 246, 1122, 246, color=NAVY, sw=2.8, head="end"))
    o.append(ctext(1033, 224, "+256c sleep", size=22, fill=NAVY, bold=True))
    o.append(line(1104, 386, 1122, 386, color=NAVY, sw=2.8, head="end"))
    o.append(path("M 720 666 L 1236 666 L 1236 572", color=ORANGE, sw=2.8, head="end"))
    o.append(line(1206, 484, 1206, 432, color=TEAL, sw=3.0, head="end"))
    o.append(path("M 1280 484 L 1280 292", color=TEAL, sw=3.0, head="end"))
    o.append(ctext(1236, 740, "t = 646", size=24, fill=DTEAL, bold=True))

    # Active SM Cycles vs Kernel Elapsed Cycles markers (cleanly framing right callout column)
    o.append(line(1364, 184, 1364, 704, color=TEAL, sw=3.2))
    o.append(line(1556, 184, 1556, 704, color=NAVY, sw=3.2))
    o.append(line(1368, 444, 1552, 444, color=NAVY, sw=2.6, head="both"))
    o.append(box(1382, 376, 156, 56, "+ Launch\n& Tail", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))

    o.append(box(1374, 204, 172, 72, "Active SM\nCycles", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(box(1374, 504, 172, 72, "Kernel\nElapsed", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))
    return "".join(o)


def build_lookahead() -> None:
    base = _lookahead_base()
    s1 = _lookahead_s1()
    s2 = _lookahead_s2()
    s3 = _lookahead_s3()
    s1_fade = f'<g opacity="0.32">{s1}</g>'
    s2_fade = f'<g opacity="0.32">{s2}</g>'
    emit_svg("lookahead_step1", base + s1)
    emit_svg("lookahead_step2", base + s1_fade + s2)
    emit_svg("lookahead_step3", base + s1_fade + s2_fade + s3)
    emit_svg("lookahead_full", base + s1 + s2 + s3)


# ==============================================================================
# 8. v4_gpu_tile514_step{1,2,3}.pdf + _full.pdf (p033-035)
# ==============================================================================
def _tile514_base() -> str:
    o: list[str] = []
    # Top Half: Timeline frame (y = 12..392)
    o.append(rect(16, 12, 1556, 380, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 1556, "(a) 514-Cycle Ampere Tensor Core Tile Timeline (4 Warps, 2 Sub-Cores)", SOFT_TEAL, DTEAL, TEAL))

    o.append(text(196, 92, "Cycle t:", 22, SLATE, True, "end"))
    o.append(text(196, 144, "SMSP 0 (W0,W4)", 22, NAVY, True, "end"))
    o.append(text(196, 204, "SMSP 1 (W1,W5)", 22, NAVY, True, "end"))
    o.append(text(196, 270, "Cycle-Driven", 22, CRIMSON, True, "end"))
    o.append(text(196, 344, "GPUsim Jumps", 22, DTEAL, True, "end"))

    for ry in (118, 178):
        o.append(rect(210, ry, 1344, 46, fill=WHITE, stroke=BORDER, sw=1.6, rx=4))

    # Bottom Half: 5-Column Scoreboard Table Frame (y = 406..770)
    o.append(rect(16, 406, 1556, 364, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(rect(28, 418, 1532, 44, fill=NAVY, stroke="none", rx=8))
    o.append(text(44, 448, "Phase & Cycles", 23, WHITE, True, "start"))
    o.append(text(312, 448, "SASS Opcodes", 23, WHITE, True, "start"))
    o.append(text(628, 448, "Next-Event Action & Barriers", 23, WHITE, True, "start"))
    o.append(text(1240, 448, "Jumped", 23, WHITE, True, "middle"))
    o.append(text(1544, 448, "Shifts Saved", 23, WHITE, True, "end"))
    return "".join(o)


def _tile_row(idx: int, phase: str, ops: str, act: str, jmp: str, shifts: str, bg: str, pbg: str, pcol: str) -> str:
    ry = 468 + idx * 49
    o = [
        rect(28, ry, 1532, 44, fill=bg, stroke=BORDER, sw=1.4, rx=6),
        box(34, ry + 4, 264, 36, phase, fill=pbg, stroke=pcol, size=22, tc=pcol, rx=5, sw=1.6),
        text(312, ry + 30, ops, 22, NAVY, True, "start"),
        text(628, ry + 30, act, 22, INK, False, "start"),
        box(1148, ry + 4, 184, 36, jmp, fill=pbg, stroke=pcol, size=22, tc=pcol, rx=5, sw=1.6),
        text(1544, ry + 30, shifts, 23, pcol if idx == 5 else INK, True, "end"),
    ]
    return "".join(o)


def _tile514_s1() -> str:
    # x = 210..570 (w = 360): P1 (t = 0..9)
    o: list[str] = []
    o.append(text(260, 92, "0..1", 22, INK, True))
    o.append(text(390, 92, "2..7", 22, DORANGE, True))
    o.append(text(518, 92, "8..9", 22, INK, True))

    for ry in (118, 178):
        o.append(box(212, ry + 2, 102, 42, "LDGSTS", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4))
        o.append(box(316, ry + 2, 148, 42, "Wait B1 (6c)", fill=SOFT_AMBER, stroke=AMBER, size=22, tc=DORANGE, rx=4))
        o.append(box(466, ry + 2, 102, 42, "IADD3", fill=SOFT_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=4))

    o.append(box(210, 246, 360, 38, "10 ticks (760 shifts)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=4))
    o.append(box(212, 330, 102, 40, "t=0,1", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4))
    o.append(path("M 316 346 C 355 316 425 316 464 346", color=TEAL, sw=3.2, head="end"))
    o.append(ctext(390, 304, "+6c Jump", size=22, fill=DTEAL, bold=True))
    o.append(box(466, 330, 102, 40, "t=8,9", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4))

    o.append(
        _tile_row(
            0,
            "P1 (t = 0..9)",
            "LDGSTS, IADD3",
            "4 issues + 1 jump (2\u21928 on Rd=B1)",
            "+6c (1 jmp)",
            "456",
            WHITE,
            PALE_TEAL,
            DTEAL,
        )
    )
    return "".join(o)


def _tile514_s2() -> str:
    # x = 578..1058 (w = 480): P2 (t = 10..467)
    o: list[str] = []
    o.append(text(608, 92, "10", 22, CRIMSON, True))
    o.append(text(818, 92, "210 (L2)", 22, NAVY, True))
    o.append(text(1028, 92, "467", 22, DTEAL, True))

    o.append(rect(578, 118, 480, 106, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=6))
    o.append(line(818, 118, 818, 366, color=NAVY, sw=2.4, dash="6 4"))
    o.append(box(608, 134, 420, 74, "DEPBAR Wait B0: 457c GDDR6X Fill\n(0 Instructions Issued)", fill=WHITE, stroke=CRIMSON, size=23, tc=CRIMSON, rx=6))

    o.append(box(578, 246, 480, 38, "457 empty ticks (34,732 latch shifts)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=4))

    o.append(path("M 584 352 C 640 318 754 318 792 346", color=NAVY, sw=3.2, head="end"))
    o.append(ctext(688, 304, "+200c L2", size=22, fill=NAVY, bold=True))
    o.append(box(794, 330, 52, 40, "210", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4))
    o.append(path("M 848 346 C 895 318 1005 318 1054 352", color=TEAL, sw=3.2, head="end"))
    o.append(ctext(954, 304, "+257c Fill", size=22, fill=DTEAL, bold=True))

    o.append(
        _tile_row(
            1,
            "P2a (10\u2192210)",
            "DEPBAR (Wait B0)",
            "Clamp at +210c L2 horizon, resolve fill @ 467",
            "+200c (1 jmp)",
            "15,200",
            SOFT_BLUE,
            PALE_BLUE,
            NAVY,
        )
    )
    o.append(
        _tile_row(
            2,
            "P2b (210\u2192467)",
            "GDDR6X 4x32B Fill",
            "Sleep in heap until 4 sectors clear B0 \u2192 0",
            "+257c (1 jmp)",
            "19,532",
            SOFT_RED,
            PALE_RED,
            CRIMSON,
        )
    )
    return "".join(o)


def _tile514_s3() -> str:
    # x = 1066..1554 (w = 488): P3..P5 (t = 467..514)
    o: list[str] = []
    o.append(text(1124, 92, "467..476", 22, INK, True))
    o.append(text(1310, 92, "476..505", 22, DORANGE, True))
    o.append(text(1488, 92, "505..514", 22, DTEAL, True))

    for ry in (118, 178):
        o.append(box(1066, ry + 2, 134, 42, "BAR.SYNC", fill=PALE_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4))
        o.append(box(1204, ry + 2, 86, 42, "LDSM", fill=PALE_AMBER, stroke=AMBER, size=22, tc=DORANGE, rx=4))
        o.append(box(1294, ry + 2, 128, 42, "B2 (22c)", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4))
        o.append(box(1426, ry + 2, 126, 42, "HMMA", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4))

    o.append(box(1066, 246, 488, 38, "47 ticks (3,572 shifts) \u2192 Total: 39,064", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=CRIMSON, rx=4))

    o.append(box(1066, 330, 128, 40, "+5c (2j)", fill=PALE_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4))
    o.append(box(1200, 330, 218, 40, "+27c LDSM (2j)", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4))
    o.append(box(1424, 330, 128, 40, "+7c (1j)", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4))

    o.append(
        _tile_row(
            3,
            "P3\u2013P4 (467..505)",
            "DEPBAR, BAR, LDSM",
            "6 issues + 4 jumps (sync + 29c SMEM B2)",
            "+32c (4 jmps)",
            "2,432",
            WHITE,
            SOFT_AMBER,
            DORANGE,
        )
    )
    o.append(
        _tile_row(
            4,
            "P5 (505..514)",
            "HMMA (Reuse RFC)",
            "2 Tensor Core issues + 1 jump (+7c MMA gap)",
            "+7c (1 jmp)",
            "532",
            WHITE,
            PALE_TEAL,
            DTEAL,
        )
    )
    o.append(
        _tile_row(
            5,
            "Total (0..514)",
            "12 Issues + 8 Jumps",
            "20 Steps vs. 514 Cycles (0 Error, 97.7% Skipped)",
            "502 / 514c",
            "38,152",
            SOFT_TEAL,
            PALE_TEAL,
            DTEAL,
        )
    )
    return "".join(o)


def build_tile514() -> None:
    base = _tile514_base()
    s1 = _tile514_s1()
    s2 = _tile514_s2()
    s3 = _tile514_s3()
    v1 = veil(208, 70, 364, 304, rx=6) + veil(26, 466, 1536, 48, rx=6)
    v2 = veil(576, 70, 484, 304, rx=6) + veil(26, 516, 1536, 98, rx=6)
    emit_svg("tile514_step1", base + s1)
    emit_svg("tile514_step2", base + s1 + v1 + s2)
    emit_svg("tile514_step3", base + s1 + v1 + s2 + v2 + s3)
    emit_svg("tile514_full", base + s1 + s2 + s3)


# ==============================================================================
# 9. v4_gpu_line_anat.pdf (p039, standalone)
# ==============================================================================
def build_line_anat() -> None:
    o: list[str] = []

    # Left Panel: (a) Sectored Line Anatomy & 3-Way Lookup
    o.append(rect(16, 12, 796, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 796, "(a) L1 & L2 Sectored Line Anatomy & 3-Way Lookup", SOFT_TEAL, DTEAL, TEAL))

    # Address Bitfield
    o.append(text(30, 86, "64-Bit Byte Address:", 24, NAVY, True, "start"))
    o.append(box(30, 100, 348, 56, "[63:7] Line Addr (Tag + Set)", fill=PALE_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4))
    o.append(box(384, 100, 204, 56, "[6:5] Sector 0..3", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4))
    o.append(box(594, 100, 204, 56, "[4:0] 32B Offset", fill=GREY2, stroke=SLATE, size=22, tc=SLATE, rx=4))

    o.append(line(77, 158, 77, 234, color=NAVY, sw=2.6, head="end"))
    o.append(line(486, 158, 486, 186, color=ORANGE, sw=2.6, head="end"))

    # Data-only dimension bracket over S0..S3 (strictly excludes compact Tag metadata)
    o.append(ctext(464, 204, "128B Data Block (4 \u00d7 32B Sectors)", size=22, fill=DTEAL, bold=True))
    o.append(path("M 138 232 L 138 220 L 790 220 L 790 232", color=TEAL, sw=2.4))

    # Hardware Cache Line: Compact Tag Metadata + 4 x 32B Data Sectors
    o.append(box(34, 238, 86, 104, "Tag", sub="~5B", fill=NAVY, stroke=NAVY, size=24, subsize=22, tc=WHITE, subc=PALE_BLUE, rx=6))
    secs = [
        ("S0 (32B)", "Valid = 1", PALE_TEAL, TEAL, DTEAL),
        ("S1 (32B)", "Valid = 1", PALE_TEAL, TEAL, DTEAL),
        ("S2 (32B)", "Valid = 0", SOFT_RED, CRIMSON, CRIMSON),
        ("S3 (32B)", "Valid = 0", GREY2, BORDER, MUTED),
    ]
    for k, (st_l, sb_l, sbg, sst, stc) in enumerate(secs):
        o.append(box(136 + k * 165, 238, 161, 104, st_l, sub=sb_l, fill=sbg, stroke=sst, size=24, subsize=22, tc=stc, subc=stc, rx=6))

    # Non-crossing arrows to 3 Lookup Outcome Cards
    o.append(line(77, 344, 153, 424, color=CRIMSON, sw=3.0, head="end"))
    o.append(line(381.5, 344, 414, 424, color=TEAL, sw=3.0, head="end"))
    o.append(line(546.5, 344, 675, 424, color=ORANGE, sw=3.0, head="end"))

    o.append(
        box(
            34,
            428,
            238,
            318,
            "1. Tag Miss",
            sub="Evicts whole\n128B line &\nresets all 4\nvalid bits\nto 0000",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=25,
            subsize=24,
            tc=CRIMSON,
            subc=INK,
            rx=10,
        )
    )
    o.append(
        box(
            290,
            428,
            248,
            318,
            "2. Sector Hit",
            sub="Tag matches\n& Valid = 1\n\nReturns in\n~32 cycles",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=25,
            subsize=24,
            tc=DTEAL,
            subc=INK,
            rx=10,
        )
    )
    o.append(
        box(
            556,
            428,
            238,
            318,
            "3. Sector Miss",
            sub="Tag matches\n& Valid = 0\n\nFetches ONLY\n32B S2",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            size=25,
            subsize=24,
            tc=DORANGE,
            subc=INK,
            rx=10,
        )
    )

    # Right Panel: (b) Whole-Line Pitfalls & 4-Slot DEPBAR.LE Copy Ring
    o.append(rect(828, 12, 744, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(828, 12, 744, "(b) Whole-Line Pitfalls & Copy Ring (DEPBAR.LE)", SOFT_BLUE, NAVY, NAVY))

    o.append(rect(844, 74, 712, 232, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=10))
    o.append(text(860, 108, "Why CPU Whole-Line Models Err on GPUs:", 24, CRIMSON, True, "start"))
    o.append(box(858, 126, 252, 156, "CPU 128B Line", sub="1 Valid Bit / 128B\n(All-or-Nothing)", fill=WHITE, stroke=CRIMSON, size=24, subsize=22, tc=INK, rx=8))
    o.append(line(1114, 204, 1146, 204, color=CRIMSON, sw=3.2, head="end"))
    o.append(box(1150, 126, 392, 156, "44.5% L1 Miss-Tracker Err\n& 84.2% L2 Write-Miss Err", sub="False merge & 96B waste", fill=WHITE, stroke=CRIMSON, size=23, subsize=22, tc=CRIMSON, subc=SLATE, rx=8))

    # Clean 4-Slot In-Flight Copy Ring (Zero c_sec / F[K-cnt] algebra)
    o.append(rect(844, 320, 712, 436, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(text(860, 352, "In-Flight Async Copy Ring & DEPBAR.LE Wakeup:", 24, NAVY, True, "start"))
    o.append(box(860, 364, 680, 62, "Goal: Overlap async tile copies \u2013\nwake warp as soon as older tiles hit 0", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))
    o.append(text(860, 450, "Each copy counts its missed 32B sectors down to 0:", 22, SLATE, False, "start"))

    ring_slots = [
        ("Copy #1", "0 left (Done)", PALE_TEAL, TEAL, DTEAL),
        ("Copy #2", "0 left (Done)", PALE_TEAL, TEAL, DTEAL),
        ("Copy #3", "2 pending", SOFT_AMBER, ORANGE, DORANGE),
        ("Copy #4", "4 pending", SOFT_AMBER, ORANGE, DORANGE),
    ]
    for i, (ctop, cbot, cbg, cst, ctc) in enumerate(ring_slots):
        cx = 860 + i * 173
        o.append(box(cx, 464, 162, 104, ctop, sub=cbot, fill=cbg, stroke=cst, size=24, subsize=22, tc=ctc, subc=INK, rx=8))

    # Bracket under older copies #1 & #2 vs newest #3 & #4
    o.append(path("M 864 576 L 864 590 L 1192 590 L 1192 576", color=TEAL, sw=2.8))
    o.append(ctext(1028, 614, "Older copies finished", size=22, fill=DTEAL, bold=True))
    o.append(path("M 1210 576 L 1210 590 L 1538 590 L 1538 576", color=ORANGE, sw=2.8))
    o.append(ctext(1374, 614, "\u2264 2 newest in flight", size=22, fill=DORANGE, bold=True))

    o.append(line(1028, 628, 1028, 650, color=TEAL, sw=3.0, head="end"))
    o.append(box(860, 654, 680, 88, "DEPBAR.LE B0, 2: Warp Wakes Immediately", sub="Waits until older copies reach 0 pending sectors", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=23, tc=DTEAL, subc=INK, rx=8))

    emit_svg("line_anat", "".join(o))


# ==============================================================================
# 10. Matplotlib Data Plots (p058, p060, p061) -> figures/v2_pdf/v4_gpu_*.pdf
# ==============================================================================
MPL_RC = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "Arial"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic",
    "mathtext.bf": "Liberation Sans:bold",
    "mathtext.sf": "Liberation Sans",
    "mathtext.cal": "Liberation Sans:italic",
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.65,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}


def _style_ax(ax: plt.Axes, tick_size: float = 6.5) -> None:
    ax.patch.set_alpha(0.0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.65)
    ax.spines["bottom"].set_linewidth(0.65)
    ax.spines["left"].set_color(SLATE)
    ax.spines["bottom"].set_color(SLATE)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK, labelsize=tick_size, length=2.4, width=0.65, pad=1.8)


def _save_mpl(fig: plt.Figure, stem: str) -> None:
    for txt_obj in fig.findobj(mpl.text.Text):
        s = txt_obj.get_text()
        if not s or not txt_obj.get_visible():
            continue
        for bad in ("!", "\u2014", "(l4l)"):
            if bad in s.lower():
                raise ValueError(f"Banned token {bad!r} in {stem}: {s!r}")
    out_pdf = PDF_DIR / f"v4_gpu_{stem}.pdf"
    fig.savefig(out_pdf, format="pdf", facecolor=WHITE)
    plt.close(fig)
    verify_and_rasterize_pdf(out_pdf)


def _load_mrc_21pt(gpu_prefix: str):
    csv_path = FIG_DATA_DIR / f"mrc_{gpu_prefix}.csv"
    if csv_path.exists():
        rows = read_csv_rows(csv_path)
        cap_kib = np.array([float(r.get("cap_kib", r.get("capacity_kb", 0.0))) for r in rows])
        exact_sec = np.array([float(r["exact_sector_mrc"]) for r in rows])
        tick_sec = np.array([float(r["warptick_sector_mrc"]) for r in rows])
        ours_sec = np.array([float(r["ours_sector_mrc"]) for r in rows])
        return cap_kib, exact_sec, tick_sec, ours_sec

    pow2_lines = [2**k for k in range(21)]
    coal = json.loads(read_paper_text(DATA_DIR / f"{gpu_prefix}_coalesced_mrc_report.json"))
    tick = json.loads(read_paper_text(DATA_DIR / f"{gpu_prefix}_warptick_mrc_report.json"))
    idx_map = {c: i for i, c in enumerate(coal["capacity_lines"])}
    idxs = [idx_map[c] for c in pow2_lines]
    rh_c = coal["reuse_interval_hotl"]
    rh_t = tick["reuse_interval_hotl"]
    sec_total = float(rh_c["sector_references"])
    tick_sec_total = float(rh_t["sector_references"])
    exact_sec = np.array([100.0 * rh_c["exact_sector_miss_references"][i] / sec_total for i in idxs])
    ours_sec = np.array([100.0 * rh_c["sector_miss_references"][i] / sec_total for i in idxs])
    tick_sec = np.minimum(
        100.0,
        np.array([100.0 * rh_t["sector_miss_references"][i] / tick_sec_total for i in idxs]),
    )
    cap_kib = np.array(pow2_lines, dtype=float) * 0.125
    return cap_kib, exact_sec, tick_sec, ours_sec


def build_mrc_knee_plot() -> None:
    """p058: v4_gpu_mrc_knee.pdf (158.4mm x 78.0mm)."""
    with mpl.rc_context(MPL_RC):
        fig = plt.figure(figsize=(158.4 / 25.4, 78.0 / 25.4), facecolor=WHITE)
        gs = fig.add_gridspec(1, 2, left=0.066, right=0.968, bottom=0.148, top=0.895, wspace=0.175)
        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        _style_ax(ax1, 6.5)
        _style_ax(ax2, 6.5)

        # (a) Ampere SM86
        cap86, ex86, tk86, ou86 = _load_mrc_21pt("sm86")
        ax1.grid(True, which="major", color=GRID, lw=0.50, zorder=0)
        ax1.fill_between(cap86, ex86, tk86, color=CRIMSON, alpha=0.14, zorder=1)
        ax1.plot(cap86, ex86, color=NAVY, ls="-", lw=1.65, label="Exact Sectored LRU", zorder=4)
        ax1.plot(cap86, tk86, color=CRIMSON, ls="--", lw=1.25, marker="s", markersize=2.8, markevery=3, label="Warp-Tick ($\\Delta t = 1$): 16.7 pp", zorder=3)
        ax1.plot(cap86, ou86, color=TEAL, ls="none", marker="o", markersize=3.6, markerfacecolor="none", markeredgewidth=1.2, markevery=2, label="Ours ($V_t$): 0.34 pp (21-pt; 0.44 L1)", zorder=5)

        ax1.axvline(128.0, ymin=0.0, ymax=0.34, color=SLATE, ls=":", lw=0.75, zorder=2)
        ax1.axvline(6144.0, ymin=0.0, ymax=0.34, color=BLUE, ls=":", lw=0.75, zorder=2)
        ax1.text(128.0 * 1.18, 48.3, "128 KiB L1", fontsize=6.2, fontweight="bold", color=SLATE, ha="left", va="bottom")
        ax1.text(6144.0 * 1.18, 48.3, "6 MiB L2", fontsize=6.2, fontweight="bold", color=BLUE, ha="left", va="bottom")

        ax1.annotate("", xy=(4.0, 73.0), xytext=(0.25, 73.0), arrowprops=dict(arrowstyle="<->", color=CRIMSON, lw=1.4, shrinkA=0, shrinkB=0), zorder=7)
        ax1.annotate(
            "4x\u20138x False Rightward\nKnee Shift ($\\Delta t = 1$)",
            xy=(3.9, 73.0), xytext=(24.0, 75.5),
            fontsize=6.3, fontweight="bold", color=CRIMSON, ha="left", va="center", linespacing=1.18,
            bbox=dict(boxstyle="round,pad=0.42,rounding_size=0.24", facecolor=SOFT_RED, edgecolor=CRIMSON, lw=0.60, alpha=0.96),
            arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85, shrinkA=3, shrinkB=2),
            zorder=8,
        )
        ax1.scatter([32.0], [56.78], s=32, facecolor=TEAL, edgecolor=NAVY, linewidth=0.8, zorder=9)
        ax1.annotate(
            "32 KiB L1 Knee (56.8%)",
            xy=(32.0, 56.6), xytext=(3.1, 51.2),
            fontsize=6.3, fontweight="bold", color=TEAL, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.40,rounding_size=0.24", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.60, alpha=0.96),
            arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85, shrinkA=3, shrinkB=2),
            zorder=8,
        )
        ax1.set_xscale("log", base=2)
        ax1.minorticks_off()
        ax1.set_xlim(0.09, 175000.0)
        ax1.set_ylim(47.6, 105.0)
        ax1.set_yticks([50, 60, 70, 80, 90, 100])
        ax1.set_xticks([0.125, 4.0, 128.0, 4096.0, 131072.0])
        ax1.set_xticklabels(["128B", "4KiB", "128KiB", "4MiB", "128MiB"])
        ax1.set_xlabel("Cache Capacity (128B\u2013128MiB)", fontsize=7.2, fontweight="bold", color=NAVY)
        ax1.set_ylabel("32B Sector Miss (%)", fontsize=7.2, fontweight="bold", color=NAVY)
        ax1.set_title("(a) Ampere RTX 3090 Ti (SM86, 18.4M Accesses)", fontsize=7.8, fontweight="bold", color=NAVY, pad=6.0)
        ax1.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor="none", framealpha=0.95, fontsize=6.0, handlelength=1.3)

        # (b) Blackwell SM120
        cap120, ex120, tk120, ou120 = _load_mrc_21pt("sm120")
        ax2.grid(True, which="major", color=GRID, lw=0.50, zorder=0)
        ax2.fill_between(cap120, ex120, tk120, color=CRIMSON, alpha=0.14, zorder=1)
        ax2.plot(cap120, ex120, color=NAVY, ls="-", lw=1.65, label="Exact Sectored LRU", zorder=4)
        ax2.plot(cap120, tk120, color=CRIMSON, ls="--", lw=1.25, marker="s", markersize=2.8, markevery=3, label="Warp-Tick ($\\Delta t = 1$): 18.2 pp", zorder=3)
        ax2.plot(cap120, ou120, color=TEAL, ls="none", marker="o", markersize=3.6, markerfacecolor="none", markeredgewidth=1.2, markevery=2, label="Ours ($V_t$): 0.42 pp (21-pt; 0.41 L1)", zorder=5)

        ax2.axvline(128.0, ymin=0.0, ymax=0.35, color=SLATE, ls=":", lw=0.75, zorder=2)
        ax2.axvline(98304.0, ymin=0.0, ymax=0.35, color=BLUE, ls=":", lw=0.75, zorder=2)
        ax2.text(128.0 * 1.18, 84.3, "128 KiB L1", fontsize=6.2, fontweight="bold", color=SLATE, ha="left", va="bottom")
        ax2.text(98304.0 * 0.84, 84.3, "96 MiB L2", fontsize=6.2, fontweight="bold", color=BLUE, ha="right", va="bottom")

        ax2.annotate("", xy=(23.5, 93.4), xytext=(0.30, 93.4), arrowprops=dict(arrowstyle="<->", color=CRIMSON, lw=1.4, shrinkA=0, shrinkB=0), zorder=7)
        ax2.annotate(
            "4x\u20138x False Rightward\nKnee Shift ($\\Delta t = 1$)",
            xy=(23.5, 93.4), xytext=(3200.0, 93.8),
            fontsize=6.3, fontweight="bold", color=CRIMSON, ha="center", va="center", linespacing=1.18,
            bbox=dict(boxstyle="round,pad=0.42,rounding_size=0.24", facecolor=SOFT_RED, edgecolor=CRIMSON, lw=0.60, alpha=0.96),
            arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85, shrinkA=3, shrinkB=2),
            zorder=8,
        )
        ax2.plot([4.0, 16.0], [88.91, 88.62], color=TEAL, lw=2.4, alpha=0.55, zorder=6)
        ax2.scatter([4.0, 16.0], [88.91, 88.62], s=28, facecolor=TEAL, edgecolor=NAVY, linewidth=0.75, zorder=9)
        ax2.annotate(
            "4\u201316 KiB Knee (88.6%)",
            xy=(11.0, 88.62), xytext=(3.0, 85.55),
            fontsize=6.3, fontweight="bold", color=TEAL, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.40,rounding_size=0.24", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.60, alpha=0.96),
            arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85, shrinkA=3, shrinkB=2),
            zorder=8,
        )
        ax2.set_xscale("log", base=2)
        ax2.minorticks_off()
        ax2.set_xlim(0.09, 175000.0)
        ax2.set_ylim(84.0, 102.6)
        ax2.set_yticks([85, 90, 95, 100])
        ax2.set_xticks([0.125, 4.0, 128.0, 4096.0, 131072.0])
        ax2.set_xticklabels(["128B", "4KiB", "128KiB", "4MiB", "128MiB"])
        ax2.set_xlabel("Cache Capacity (128B\u2013128MiB)", fontsize=7.2, fontweight="bold", color=NAVY)
        ax2.set_ylabel("32B Sector Miss (%)", fontsize=7.2, fontweight="bold", color=NAVY)
        ax2.set_title("(b) Blackwell RTX 5090 (SM120, 31.9M Accesses)", fontsize=7.8, fontweight="bold", color=NAVY, pad=6.0)
        ax2.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor="none", framealpha=0.95, fontsize=6.0, handlelength=1.3)

        _save_mpl(fig, "mrc_knee")


def build_eval1_setup_svg() -> None:
    """p059: v4_gpu_eval1_setup.pdf (clean visual firewall + SM86->SM120 deltas + stacked suite bars)."""
    o: list[str] = []
    # Top Zero-Tuning Calibration Firewall Strip
    o.append(rect(16, 12, 1556, 82, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(box(30, 24, 470, 58, "1. 42 clock64() Microbenchmarks", fill=NAVY, stroke=NAVY, size=24, tc=WHITE, rx=8))
    o.append(line(506, 53, 548, 53, color=TEAL, sw=3.4, head="end"))
    o.append(box(554, 24, 490, 58, "2. Frozen SM86 & SM120 Latencies", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=8))
    o.append(line(1050, 53, 1092, 53, color=ORANGE, sw=3.4, head="end"))
    o.append(box(1098, 24, 460, 58, "3. 625 Unseen Workloads (0 Tuning)", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=8))

    # Left Panel: Architectural Deltas SM86 -> SM120
    o.append(rect(16, 108, 770, 662, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 108, 770, "Architectural Deltas: RTX 3090 Ti (SM86) \u2192 RTX 5090 (SM120)", SOFT_BLUE, NAVY, NAVY))
    o.append(box(32, 166, 738, 48, "Shared Base: 4 SMSPs, 48 warps, 64 KiB RF/SMSP, 128 KiB 4x32B L1", fill=PALE_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))

    deltas = [
        ("SMs & Clock", "84 SMs (1.35 GHz)", "170 SMs (2.93 GHz)", SOFT_BLUE, NAVY),
        ("ALU & LDSM", "4c ALU, 29c LDSM", "2c ALU (2x), 20c LDSM", SOFT_TEAL, DTEAL),
        ("Default L1", "Cache-All (.CA)", "Streaming (.EF) + STG Hit", SOFT_AMBER, DORANGE),
        ("Shared L2", "6 MiB (210c hit)", "96 MiB (16x), 160c hit", SOFT_TEAL, DTEAL),
        ("Off-Chip DRAM", "24 GB GDDR6X (466c)", "32 GB GDDR7 (550c)", WHITE, SLATE),
        ("Async & MMA", "LDGSTS + BF16", "HW TMA + FP8 / NVFP4", SOFT_TEAL, DTEAL),
    ]
    for idx, (subsys, v86, v120, rbg, rcol) in enumerate(deltas):
        ry = 228 + idx * 88
        o.append(box(30, ry, 174, 76, subsys, fill=WHITE, stroke=SLATE, size=22, tc=INK, rx=6))
        o.append(box(212, ry, 244, 76, v86, fill=GREY2, stroke=BORDER, size=22, tc=SLATE, bold=False, rx=6))
        o.append(line(460, ry + 38, 482, ry + 38, color=TEAL, sw=2.6, head="end"))
        o.append(box(486, ry, 286, 76, v120, fill=rbg, stroke=rcol, size=22, tc=rcol, rx=6))

    # Right Panel: 625-Workload Stacked Suite Chart
    o.append(rect(802, 108, 770, 662, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(802, 108, 770, "625-Workload Corpus (23,950 Launches, 124 AI Models)", SOFT_AMBER, DORANGE, ORANGE))

    # Legend
    o.append(rect(828, 170, 24, 24, fill=BLUE, stroke=NAVY, sw=1.5, rx=3))
    o.append(ctext(860, 182, "Ampere SM86 (286 Wklds)", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(rect(1188, 170, 24, 24, fill=ORANGE, stroke=DORANGE, sw=1.5, rx=3))
    o.append(ctext(1220, 182, "Blackwell SM120 (339 Wklds)", size=22, fill=DORANGE, bold=True, anchor="start"))

    suites = [
        ("SOL-Exec L1", 69, 100, "Single ops (GQA, Mamba)"),
        ("Microbench", 86, 68, "Cache, SMEM, barriers"),
        ("SOL-Exec L2", 53, 95, "Transformer / MoE"),
        ("SOL Quant", 34, 35, "FP8 / NVFP4 LLM"),
        ("FlashInfer", 25, 26, "Paged KV & MLA attn"),
        ("CUTLASS 3.x", 19, 15, "TMA & Tensor GEMM"),
    ]
    for idx, (sname, n86, n120, sdesc) in enumerate(suites):
        ry = 212 + idx * 76
        tot = n86 + n120
        bx0 = 1084
        scale = 1.72
        w86 = n86 * scale
        w120 = n120 * scale
        o.append(text(1070, ry + 25, sname, 23, INK, True, "end"))
        o.append(text(1070, ry + 51, sdesc, 22, MUTED, False, "end"))
        o.append(rect(bx0, ry + 8, w86, 44, fill=BLUE, stroke=NAVY, sw=1.4, rx=0))
        o.append(rect(bx0 + w86, ry + 8, w120, 44, fill=ORANGE, stroke=DORANGE, sw=1.4, rx=0))
        if w86 >= 44:
            o.append(ctext(bx0 + w86 / 2, ry + 30, str(n86), size=22, fill=WHITE, bold=True))
        if w120 >= 44:
            o.append(ctext(bx0 + w86 + w120 / 2, ry + 30, str(n120), size=22, fill=WHITE, bold=True))
        o.append(ctext(bx0 + w86 + w120 + 12, ry + 30, f"{tot} ({n86}+{n120})", size=22, fill=NAVY, bold=True, anchor="start"))

    o.append(box(820, 676, 734, 76, "Total: 625 Workloads (7.84B Thread Insts)", sub="Full Replay: 9.3 min (1 thread)  |  102 s (12 threads)", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=23, tc=DTEAL, subc=INK, rx=8))

    emit_svg("eval1_setup", "".join(o))


def build_eval2_speedup_plot() -> None:
    """p060: v4_gpu_eval2_speedup.pdf (3-Family Geomean + crisp divider & x-labels)."""
    spd = json.loads(read_paper_text(DATA_DIR / "speed_comparison_summary.json"))
    cw = spd["cohort_workloads"]
    gm = spd["geomean"]

    with mpl.rc_context(MPL_RC):
        fig = plt.figure(figsize=(158.4 / 25.4, 78.0 / 25.4), facecolor=WHITE)
        gs = fig.add_gridspec(1, 2, width_ratios=[1.46, 1.04], left=0.075, right=0.990, bottom=0.150, top=0.895, wspace=0.195)
        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        _style_ax(ax1, 6.2)
        _style_ax(ax2, 6.2)

        cats = [
            "BF16 GEMM\n(512 CTAs)",
            "RMSNorm\n(64 CTAs)",
            "BF16 SiLU\n(1,024 CTAs)",
            "3-Family\nGeomean",
            "All SM86\n(286 Wklds)",
            "All SM120\n(339 Wklds)",
        ]
        m25_kips = [
            float(cw["gemm_hmma_bf16_sm80"]["micro25_kips"]),
            float(cw["rmsnorm_fwd_bf16_sm80"]["micro25_kips"]),
            float(cw["silu_fwd_bf16_sm80"]["micro25_kips"]),
            float(gm["micro25_kips"]),
        ]
        as84_kips = [
            float(cw["gemm_hmma_bf16_sm80"]["accelsim_84sm_kips"]),
            float(cw["rmsnorm_fwd_bf16_sm80"]["accelsim_84sm_kips"]),
            float(cw["silu_fwd_bf16_sm80"]["accelsim_84sm_kips"]),
            float(gm["accelsim_84sm_kips"]),
        ]
        ours_kips = [
            float(cw["gemm_hmma_bf16_sm80"]["ours_replay_kips"]),
            float(cw["rmsnorm_fwd_bf16_sm80"]["ours_replay_kips"]),
            float(cw["silu_fwd_bf16_sm80"]["ours_replay_kips"]),
            float(gm["ours_replay_kips"]),
            315.2,
            555.5,
        ]

        x = np.array([0.0, 1.12, 2.24, 3.36, 4.76, 5.98])
        w = 0.26
        ax1.grid(True, axis="y", color=GRID, lw=0.50, zorder=0)
        ax1.axvspan(2.90, 4.00, ymin=0.0, ymax=0.63, color=SOFT_TEAL, alpha=0.82, zorder=1)

        ax1.bar(x[:4] - w, m25_kips, width=w, color=SLATE_BAR, edgecolor="none", label="MICRO '25 (25.9 KIPS)", zorder=3)
        ax1.bar(x[:4], as84_kips, width=w, color=BLUE, edgecolor="none", label="Accel-Sim 84-SM (54.3 KIPS)", zorder=3)
        ax1.bar(x[4:] - 0.5 * w, [12.5, 12.5], width=w, color="#93C5FD", edgecolor="none", hatch="//", label="Accel-Sim Pub. (12.5 KIPS)", zorder=3)
        b_ours = ax1.bar(
            np.concatenate([x[:4] + w, x[4:] + 0.5 * w]),
            ours_kips,
            width=w,
            color=TEAL,
            edgecolor="none",
            label="Ours: Next-Event (552.6 KIPS, 21.3x)",
            zorder=4,
        )

        for xi in x[4:]:
            ax1.text(xi - 0.04, 12.5 * 1.14, "12.5", ha="right", va="bottom", fontsize=5.9, fontweight="bold", color=BLUE, zorder=6)

        badges = [
            "10.2x\n(256K)",
            "59.7x\n(708K)",
            "15.9x\n(929K)",
            "21.3x\n552.6 KIPS",
            "25.2x\n315 KIPS",
            "44.4x\n556 KIPS",
        ]
        for idx, (bar, val, badge) in enumerate(zip(b_ours, ours_kips, badges)):
            bx = bar.get_x() + bar.get_width() / 2.0
            is_gm = idx == 3
            ax1.text(
                bx, val * 1.13, badge, ha="center", va="bottom",
                fontsize=6.1 if is_gm else 5.9,
                fontweight="bold", color=NAVY if is_gm else TEAL, linespacing=0.95,
                bbox=dict(boxstyle="round,pad=0.15", facecolor=PALE_TEAL, edgecolor=TEAL, lw=0.6) if is_gm else None,
                zorder=6,
            )

        # Crisp section divider & cohort headers
        ax1.axvline(4.24, ymin=0.0, ymax=0.73, color=SLATE, ls="--", lw=0.80, alpha=0.85, zorder=5)
        ax1.text(
            1.68, 3100.0, "3 Portable Kernel Families (84-SM Parity)",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_BLUE, edgecolor=BLUE, lw=0.5),
            zorder=6,
        )
        ax1.text(
            5.37, 3100.0, "Full 625-Workload Corpus",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color=DORANGE,
            bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_AMBER, edgecolor=ORANGE, lw=0.5),
            zorder=6,
        )

        ax1.set_yscale("log")
        ax1.minorticks_off()
        ax1.set_xlim(-0.56, 6.62)
        ax1.set_ylim(6.0, 34000.0)
        ax1.set_yticks([10, 100, 1000])
        ax1.set_yticklabels(["10", "100", "1,000"])
        ax1.set_xticks(x)
        ax1.set_xticklabels(cats, fontsize=5.85, fontweight="bold", color=INK, linespacing=0.95)
        ax1.set_ylabel("Simulation Throughput (KIPS, log scale)", fontsize=7.1, fontweight="bold", color=NAVY)
        ax1.set_title("(a) Simulation Speedup vs. MICRO '25 (21.3x 3-Family Geomean)", fontsize=7.9, fontweight="bold", color=NAVY, pad=5.0)
        ax1.legend(loc="upper center", bbox_to_anchor=(0.50, 1.00), frameon=False, fontsize=6.0, ncol=2, handlelength=1.15, columnspacing=0.8)

        # Panel (b): Skipped All-SM Empty Stalls
        archs = [
            "GEMM\n(3.6x)",
            "RMSNorm\n(6.1x)",
            "SiLU\n(7.0x)",
            "All SM86\n(286 Wklds)",
            "All SM120\n(339 Wklds)",
        ]
        stalled = [72.3, 83.7, 85.8, 78.5, 80.7]
        active = [27.7, 16.3, 14.2, 21.5, 19.3]
        xa = np.array([0.0, 1.06, 2.12, 3.44, 4.78])

        ax2.grid(True, axis="y", color=GRID, lw=0.50, zorder=0)
        ax2.bar(xa, stalled, width=0.68, color=ORANGE_BRT, edgecolor="none", label="Skipped Stalls ($\\Delta t > 1$)", zorder=3)
        ax2.bar(xa, active, width=0.68, bottom=stalled, color=NAVY, edgecolor="none", label="Active Issues ($\\Delta t = 1$)", zorder=3)

        for xi, st, ac in zip(xa, stalled, active):
            ax2.text(xi, st * 0.50, f"{st:.1f}%", ha="center", va="center", fontsize=6.0, fontweight="bold", color=WHITE)
            ax2.text(xi, st + ac * 0.50, f"{ac:.1f}%", ha="center", va="center", fontsize=5.8, fontweight="bold", color=WHITE)

        ax2.axvline(2.78, ymin=0.0, ymax=0.88, color=SLATE, ls="--", lw=0.75, alpha=0.80, zorder=4)
        ax2.text(1.06, 104.5, "3 Kernel Families", ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
        ax2.text(4.11, 104.5, "All 625 Wklds", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DORANGE)

        ax2.set_xticks(xa)
        ax2.set_xticklabels(archs, fontsize=5.75, fontweight="bold", color=INK, linespacing=0.95)
        ax2.set_xlim(-0.56, 5.40)
        ax2.set_ylim(0.0, 120.0)
        ax2.spines["left"].set_bounds(0.0, 100.0)
        ax2.set_yticks([0, 20, 40, 60, 80, 100])
        ax2.set_yticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
        ax2.set_ylabel("Share of Active SM Cycles (%)", fontsize=7.1, fontweight="bold", color=NAVY)
        ax2.set_title("(b) Skipped All-SM Stalls (644.3M Cycles)", fontsize=7.8, fontweight="bold", color=NAVY, pad=5.0)
        ax2.legend(loc="upper center", bbox_to_anchor=(0.48, 1.005), frameon=False, fontsize=5.9, ncol=2, handlelength=1.05, columnspacing=0.5)

        _save_mpl(fig, "eval2_speedup")


def build_eval3_counters_plot() -> None:
    """p061: v4_gpu_eval3_counters.pdf (purge (L4L), clarify 12-pt L1 sweep vs 21-pt curve)."""
    sub_map = {
        r["metric_key"]: (
            float(r["sm86_mean"]), float(r["sm86_med"]),
            float(r["sm120_mean"]), float(r["sm120_med"]),
            r["sm86_r"], r["sm120_r"],
        )
        for r in read_csv_rows(FIG_DATA_DIR / "subsystem_accuracy.csv")
    }
    cat_map = {
        (r["gpu"], r["metric"]): r
        for r in read_csv_rows(DATA_DIR / "full_metric_catalog.csv")
    }

    def cat_stat(gpu: str, metric: str) -> tuple[float, float, str]:
        row = cat_map[(gpu, metric)]
        return (
            round(float(row["launch_mean_ape_pct"]), 2),
            round(float(row["launch_median_ape_pct"]), 2),
            f"{float(row['pearson_r']):.3f}",
        )

    sm86_counters = [
        ("L2 Read Sectors", *cat_stat("sm_86", "lts__t_sectors_srcunit_tex_op_read.sum")),
        ("Shared ST Wavefronts", *cat_stat("sm_86", "l1tex__data_pipe_lsu_wavefronts_mem_shared_op_st.sum")),
        ("L2 Read Hits", sub_map["L2ReadHit"][0], sub_map["L2ReadHit"][1], sub_map["L2ReadHit"][4]),
        ("Active Warps", *cat_stat("sm_86", "sm__warps_active.avg.pct_of_peak_sustained_active")),
        ("L2 Total Sectors", *cat_stat("sm_86", "lts__t_sectors_srcunit_tex.sum")),
        ("L2 Lookup Hits", *cat_stat("sm_86", "lts__t_sectors_srcunit_tex_lookup_hit.sum")),
        ("Unified L1 Hit Rate", 6.07, 0.89, "0.990"),
        ("L1 Global LD Misses", 6.09, 0.00, "1.000"),
        ("SM Active IPC", 6.70, 5.90, "0.983"),
        ("L1 Global LD Hits", 6.85, 0.00, "0.998"),
        ("Shared LD Wavefronts", *cat_stat("sm_86", "l1tex__data_pipe_lsu_wavefronts_mem_shared_op_ld.sum")),
        ("Elapsed IPC (Locked)", 9.20, 7.33, "0.992"),
    ]
    sm86_hotl = [
        ("32B Sector MRC", sub_map["HOTL32BSectorMRC"][0], sub_map["HOTL32BSectorMRC"][1], "0.34 pp 21-pt"),
        ("128B Line MRC", sub_map["HOTL128BLineMRC"][0], sub_map["HOTL128BLineMRC"][1], f"r={sub_map['HOTL128BLineMRC'][4]}"),
    ]

    sm120_counters = [
        ("L2 Read Misses", *cat_stat("sm_120", "lts__t_sectors_srcunit_tex_op_read_lookup_miss.sum")),
        ("L1 Global LD Misses", *cat_stat("sm_120", "l1tex__t_sectors_pipe_lsu_mem_global_op_ld_lookup_miss.sum")),
        ("L2 Lookup Misses", 0.98, 0.00, "1.000"),
        ("Shared ST Conflicts", *cat_stat("sm_120", "l1tex__data_bank_conflicts_pipe_lsu_mem_shared_op_st.sum")),
        ("L1 Global LD Hits", *cat_stat("sm_120", "l1tex__t_sectors_pipe_lsu_mem_global_op_ld_lookup_hit.sum")),
        ("L2 Total Sectors", *cat_stat("sm_120", "lts__t_sectors_srcunit_tex.sum")),
        ("Unified L1 Hit Rate", *cat_stat("sm_120", "l1tex__t_sector_hit_rate.pct")),
        ("Shared LD Conflicts", *cat_stat("sm_120", "l1tex__data_bank_conflicts_pipe_lsu_mem_shared_op_ld.sum")),
        ("L2 Read Hits", *cat_stat("sm_120", "lts__t_sectors_srcunit_tex_op_read_lookup_hit.sum")),
        ("Shared LD Wavefronts", *cat_stat("sm_120", "l1tex__data_pipe_lsu_wavefronts_mem_shared_op_ld.sum")),
        ("SM Active IPC", 9.45, 6.21, "0.979"),
        ("Kernel Elapsed IPC", *cat_stat("sm_120", "sm__inst_executed.avg.per_cycle_elapsed")),
    ]
    sm120_hotl = [
        ("32B Sector MRC", sub_map["HOTL32BSectorMRC"][2], sub_map["HOTL32BSectorMRC"][3], "0.42 pp 21-pt"),
        ("128B Line MRC", sub_map["HOTL128BLineMRC"][2], sub_map["HOTL128BLineMRC"][3], f"r={sub_map['HOTL128BLineMRC'][5]}"),
    ]

    with mpl.rc_context(MPL_RC):
        fig = plt.figure(figsize=(158.4 / 25.4, 78.0 / 25.4), facecolor=WHITE)
        col_specs = [
            (0.160, 0.330, sm86_counters, sm86_hotl, "(a) Ampere RTX 3090 Ti (SM86, 286 Wklds)", BLUE, SOFT_BLUE, "8 / 12 Counters: P50 = 0.00%"),
            (0.642, 0.332, sm120_counters, sm120_hotl, "(b) Blackwell RTX 5090 (SM120, 339 Wklds)", ORANGE, SOFT_AMBER, "10 / 12 Counters: P50 = 0.00%"),
        ]

        for left_x, w_ax, c_rows, h_rows, title, bar_col, badge_bg, badge_txt in col_specs:
            ax_top = fig.add_axes([left_x, 0.315, w_ax, 0.605])
            ax_bot = fig.add_axes([left_x, 0.098, w_ax, 0.118])
            _style_ax(ax_top, 6.0)
            _style_ax(ax_bot, 6.0)
            ax_bot.patch.set_facecolor(SOFT_TEAL)
            ax_bot.patch.set_alpha(0.88)

            yc = np.arange(len(c_rows))
            c_means = [r[1] for r in c_rows]
            c_meds = [r[2] for r in c_rows]
            ax_top.grid(True, axis="x", color=GRID, lw=0.45, zorder=0)
            ax_top.barh(yc, c_means, height=0.68, color=bar_col, alpha=0.90, edgecolor="none", label="Mean APE (% vs. NCU)", zorder=3)
            ax_top.scatter(c_meds, yc, marker="D", s=14, facecolor=WHITE, edgecolor=NAVY, linewidth=0.85, clip_on=False, label="Median P50", zorder=7)

            for yi, (lbl, m_val, p50_val, _) in enumerate(c_rows):
                bar_txt = f"{m_val:.2f}%" if p50_val < 0.01 else f"{m_val:.2f}% (P50 {p50_val:.1f}%)"
                ax_top.text(
                    max(m_val, p50_val, 0.38) + 0.42, yi, bar_txt,
                    va="center", ha="left", fontsize=5.85,
                    fontweight="bold" if p50_val >= 0.01 or m_val >= 6.0 else "normal", color=INK,
                )

            ax_top.text(
                0.99, 0.97, badge_txt,
                transform=ax_top.transAxes, ha="right", va="top",
                fontsize=5.9, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.20", facecolor=badge_bg, edgecolor="none", alpha=0.96),
                zorder=6,
            )
            ax_top.set_yticks(yc)
            ax_top.set_yticklabels([r[0] for r in c_rows], fontsize=5.9, color=INK)
            ax_top.invert_yaxis()
            ax_top.set_xlim(-0.25, 24.0)
            ax_top.set_xticks([0, 5, 10, 15, 20])
            ax_top.set_xticklabels(["0%", "5%", "10%", "15%", "20%"])
            ax_top.set_xlabel("12 Dynamic Silicon NCU Counters (% Mean APE)", fontsize=6.1, fontweight="bold", color=NAVY, labelpad=1.5)
            ax_top.set_title(title, fontsize=7.6, fontweight="bold", color=NAVY, pad=4.5)
            ax_top.legend(loc="upper right", bbox_to_anchor=(1.00, 0.69), frameon=False, fontsize=5.8, handlelength=1.1)

            yh = np.arange(len(h_rows))
            h_means = [r[1] for r in h_rows]
            h_meds = [r[2] for r in h_rows]
            ax_bot.grid(True, axis="x", color=GRID, lw=0.45, zorder=0)
            ax_bot.barh(yh, h_means, height=0.62, color=TEAL, edgecolor="none", zorder=3)
            ax_bot.scatter(h_meds, yh, marker="D", s=13, facecolor=WHITE, edgecolor=NAVY, linewidth=0.85, zorder=5)

            for yi, (lbl, m_val, p50_val, note_str) in enumerate(h_rows):
                lbl_txt = (
                    f"{m_val:.2f} pp (12-pt L1; {note_str})"
                    if yi == 0
                    else f"{m_val:.2f} pp (P50 {p50_val:.2f}, {note_str})"
                )
                ax_bot.text(max(m_val, p50_val) + 0.05, yi, lbl_txt, va="center", ha="left", fontsize=5.75, fontweight="bold", color=DTEAL)

            ax_bot.set_yticks(yh)
            ax_bot.set_yticklabels([r[0] for r in h_rows], fontsize=5.9, fontweight="bold", color=DTEAL)
            ax_bot.invert_yaxis()
            ax_bot.set_xlim(-0.04, 2.80)
            ax_bot.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])
            ax_bot.set_xticklabels(["0", "0.5", "1.0", "1.5", "2.0", "2.5 pp"])
            ax_bot.set_xlabel("Online HOTL vs. Exact LRU (12-pt L1 / 21-pt Curve)", fontsize=5.85, fontweight="bold", color=DTEAL, labelpad=1.5)

        _save_mpl(fig, "eval3_counters")


# ==============================================================================
# 11. v4_gpu_limits.pdf (p062, standalone 3-card SVG with exact suite_sm120.csv)
# ==============================================================================
def build_limits() -> None:
    s120_map = {r["suite_sym"]: r for r in read_csv_rows(FIG_DATA_DIR / "suite_sm120.csv")}
    # Verify ground truth from suite_sm120.csv
    assert round(float(s120_map["QuantLLM"]["ipc_elap_mean"]), 1) == 10.7
    assert round(float(s120_map["FlashInfer"]["ipc_elap_mean"]), 1) == 14.1
    assert round(float(s120_map["CUTLASS"]["ipc_elap_mean"]), 1) == 16.4
    assert round(float(s120_map["CUTLASS"]["ipc_elap_med"]), 1) == 9.6

    o: list[str] = []

    # --- Card 1: Compute-Overlapped Kernels -> ~300 KIPS (x=16..518, w=502) ---
    o.append(rect(16, 12, 502, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(16, 12, 502, "1. Compute-Overlapped Kernels", SOFT_RED, CRIMSON, CRIMSON))

    o.append(rect(32, 74, 470, 224, fill=SOFT_TEAL, stroke=TEAL, sw=2.0, rx=10))
    o.append(text(46, 104, "Stall-Heavy (RMSNorm, 83.7% idle):", 24, DTEAL, True, "start"))
    o.append(box(46, 156, 108, 54, "Issue", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(path("M 158 176 C 218 134 318 134 374 176", color=TEAL, sw=3.6, head="end"))
    o.append(ctext(266, 124, "O(1)/Stall Jump", size=22, fill=DTEAL, bold=True))
    o.append(box(378, 156, 108, 54, "Wake", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(box(46, 224, 440, 58, "708 KIPS (59.7x Speedup)", fill=WHITE, stroke=TEAL, size=24, tc=DTEAL, rx=6))

    o.append(rect(32, 316, 470, 314, fill=SOFT_AMBER, stroke=ORANGE, sw=2.0, rx=10))
    o.append(text(46, 348, "Overlapped (FlashAttn / CUTLASS):", 24, DORANGE, True, "start"))
    o.append(box(46, 368, 440, 48, "Async TMA Copy (Tile k+1)", fill=SOFT_BLUE, stroke=NAVY, size=23, tc=NAVY, rx=5))
    o.append(box(46, 424, 440, 48, "Tensor Core MMA (Tile k)", fill=SOFT_RED, stroke=CRIMSON, size=23, tc=CRIMSON, rx=5))
    o.append(box(46, 480, 440, 48, "Special Math (Online Softmax)", fill=PALE_AMBER, stroke=AMBER, size=23, tc=DORANGE, rx=5))
    o.append(box(46, 544, 440, 68, "Pipes Busy (dt = 1) \u2192 ~300 KIPS", sub="277\u2013398 KIPS P50 (still ~10x faster)", fill=WHITE, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, subc=SLATE, rx=6))

    o.append(box(32, 648, 470, 104, "Jumps pay off when all warps\nstall together on memory/barriers", fill=WHITE, stroke=BORDER, size=24, tc=SLATE, bold=False, rx=8))

    # --- Card 2: Dual-Issue & Async Port Contention -> 9.7%-16.4% (x=534..1054, w=520) ---
    o.append(rect(534, 12, 520, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(534, 12, 520, "2. Dual-Issue & Port Contention", SOFT_BLUE, NAVY, NAVY))

    o.append(rect(550, 74, 488, 556, fill=WHITE, stroke=NAVY, sw=2.0, rx=10))
    o.append(text(566, 108, "SM120 Elapsed IPC (9.7%\u201316.4%):", 24, NAVY, True, "start"))

    bars = [
        ("Microbench", float(s120_map["BlackwellUbench"]["ipc_elap_mean"]), float(s120_map["BlackwellUbench"]["ipc_elap_med"]), TEAL, DTEAL),
        ("SOL L1/L2", float(s120_map["ProdML"]["ipc_elap_mean"]), float(s120_map["ProdML"]["ipc_elap_med"]), TEAL, DTEAL),
        ("FP8/NVFP4", float(s120_map["QuantLLM"]["ipc_elap_mean"]), float(s120_map["QuantLLM"]["ipc_elap_med"]), BLUE, NAVY),
        ("FlashInfer", float(s120_map["FlashInfer"]["ipc_elap_mean"]), float(s120_map["FlashInfer"]["ipc_elap_med"]), ORANGE, DORANGE),
        ("CUTLASS", float(s120_map["CUTLASS"]["ipc_elap_mean"]), float(s120_map["CUTLASS"]["ipc_elap_med"]), CRIMSON, CRIMSON),
    ]
    for idx, (bname, mval, p50val, bcol, tcol) in enumerate(bars):
        ry = 136 + idx * 80
        bw = mval * 9.2
        o.append(text(712, ry + 30, bname, 23, INK, True, "end"))
        o.append(rect(722, ry + 6, bw, 40, fill=bcol, stroke="none", rx=4))
        o.append(text(722 + bw + 8, ry + 34, f"{mval:.1f}% [{p50val:.1f}%]", 22, tcol, True, "start"))

    all_m = float(s120_map["AllSM120"]["ipc_elap_mean"])
    all_p50 = float(s120_map["AllSM120"]["ipc_elap_med"])
    o.append(box(566, 542, 456, 70, f"All 339 SM120: {all_m:.1f}% [P50 {all_p50:.1f}%]", sub="Mean APE [Median P50]", fill=SOFT_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=6))

    o.append(box(550, 648, 488, 104, "Unmodeled 2\u20134c sub-core port\ncontention under heavy overlap", fill=WHITE, stroke=BORDER, size=24, tc=SLATE, bold=False, rx=8))

    # --- Card 3: Long Memory Trace Bottleneck -> Part II (x=1070..1572, w=502) ---
    o.append(rect(1070, 12, 502, 758, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(1070, 12, 502, "3. Long Memory Trace Bottleneck", SOFT_TEAL, DTEAL, TEAL))

    o.append(rect(1086, 74, 470, 444, fill=WHITE, stroke=TEAL, sw=2.0, rx=10))
    o.append(text(1102, 108, "Full-Trace Replay Needs Long Traces:", 24, NAVY, True, "start"))

    o.append(box(1116, 130, 410, 84, "Full 10M+ Request Trace", sub="Long memory load/store stream", fill=SOFT_BLUE, stroke=NAVY, size=24, subsize=22, tc=NAVY, rx=8))
    o.append(line(1321, 216, 1321, 250, color=NAVY, sw=3.0, head="end"))
    o.append(box(1116, 254, 410, 84, "Sweeping 100+ Configs", sub="Cache sizes, MSHRs & DRAM queues", fill=PALE_AMBER, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, rx=8))
    o.append(line(1321, 340, 1321, 374, color=CRIMSON, sw=3.0, head="end"))
    o.append(box(1116, 378, 410, 118, "10x Too Slow on 10M+ Ops", sub="Hours to weeks across\n100+ cache & DRAM sweeps", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=22, tc=CRIMSON, subc=INK, rx=8))

    o.append(
        box(
            1086,
            536,
            470,
            216,
            "Bridge to Part II (Tab-RD):",
            sub="Synthesize a 10x-shorter trace\npreserving 64B locality for\nfast cache & DRAM sweeps",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=26,
            subsize=24,
            tc=DTEAL,
            subc=INK,
            rx=10,
            sw=2.6,
        )
    )

    emit_svg("limits", "".join(o))


def main() -> int:
    builders = {
        "scope": build_scope,
        "primer_mech": build_primer_mech,
        "insights": build_insights,
        "slow": build_slow,
        "ch5_07": build_ch5_07_tikz,
        "ne": build_ne,
        "lookahead": build_lookahead,
        "tile514": build_tile514,
        "line_anat": build_line_anat,
        "mrc_knee": build_mrc_knee_plot,
        "eval1_setup": build_eval1_setup_svg,
        "eval2_speedup": build_eval2_speedup_plot,
        "eval3_counters": build_eval3_counters_plot,
        "limits": build_limits,
    }
    only = sys.argv[1:] or list(builders)
    for key in only:
        print(f"=== Building {key} ===")
        builders[key]()
    if WARNINGS:
        print("\n=== FONT / OVERFLOW WARNINGS ===")
        for w_ in WARNINGS:
            print("  WARN:", w_)
        return 1
    print(f"\nAll {len(MANIFEST)} v4_gpu_* PDFs + PNGs built cleanly with 0 warnings and 0 Type-3 fonts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
