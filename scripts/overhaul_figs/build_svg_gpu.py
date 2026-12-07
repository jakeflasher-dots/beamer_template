#!/usr/bin/env python3
"""Progressive GPU-primer schematics (v2_gpu_*): hand-placed SVG -> rsvg PDF -> 200-DPI PNG.

Outputs (12 progressive steps):
  figures/v2_svg/gpu_<stem>_step<k>.svg
  figures/v2_pdf/v2_gpu_<stem>_step<k>.pdf
  figures/v2_png/v2_gpu_<stem>_step<k>.png
Progressive rule: future panels omitted, earlier panels opacity 0.32, active panel 1.0.
"""
from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

try:  # optional exact text metrics (run via `uv run --with matplotlib`)
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
except ImportError:  # pragma: no cover
    FontProperties = TextPath = None

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for d in (SVG_DIR, PDF_DIR, PNG_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 22
WORD_FONT = 24

# Palette
NAVY = "#003366"
TEAL = "#0D8A72"
DTEAL = "#065F46"
ORANGE = "#D95F0E"
DORANGE = "#9A3412"
CRIMSON = "#DC2626"
DRED = "#991B1B"
SLATE = "#334155"
INK = "#0F172A"
MUTED = "#64748B"
BORDER = "#CBD5E1"
CARD = "#F8FAFC"
CARD_EDGE = "#E2E8F0"
SOFT_BLUE = "#EFF6FF"
PALE_BLUE = "#DBEAFE"
SOFT_TEAL = "#ECFDF5"
PALE_TEAL = "#D1FAE5"
SOFT_AMBER = "#FFFBEB"
PALE_AMBER = "#FEF3C7"
AMBER = "#D97706"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
GREY = "#E2E8F0"
GREY2 = "#F1F5F9"

_FP = {} if FontProperties is None else {
    False: FontProperties(fname="/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
    True: FontProperties(fname="/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
}
WARNINGS: list[str] = []


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    if not _FP:
        return len(s) * size * (0.60 if bold else 0.55)
    return TextPath((0, 0), s, size=size, prop=_FP[bold]).get_extents().width


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ---------------------------------------------------------------- primitives
def rect(x, y, w, h, fill="none", stroke=SLATE, sw=2.0, rx=6, dash=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{a}{o}/>')


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    # Floor: word labels >= 24 units (6.8 pt on slide), indices / bits / numbers >= 22.
    if size < MIN_FONT or (size < WORD_FONT and re.search(r"[A-Za-z]{3,}", s)):
        WARNINGS.append(f"font {size}px too small: {s}")
    for bad in ("!", "\u2014", "->"):
        if bad in s:
            WARNINGS.append(f"banned glyph in: {s}")
    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}"{wt}{it} '
            f'fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>')


def ctext(cx, cy, s, size=24, fill=INK, bold=False, **kw):
    """Vertically centred text (cap-height centring)."""
    return text(cx, cy + 0.36 * size, s, size=size, fill=fill, bold=bold, **kw)


def line(x1, y1, x2, y2, color=SLATE, sw=2.5, dash=None, head=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round"{a}{m}{o}/>')


def path(d, color=SLATE, sw=2.5, fill="none", dash=None, head=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    return (f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>')


def poly(pts, fill, stroke=SLATE, sw=1.5):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


def box(x, y, w, h, label="", fill="#FFFFFF", stroke=SLATE, size=24, tc=INK, bold=True,
        rx=6, sw=2.0, sub=None, subsize=24, subc=None, dash=None):
    out = [rect(x, y, w, h, fill, stroke, sw, rx, dash)]
    lines = label.split("\n") if label else []
    n = len(lines) + (1 if sub else 0)
    lh = size * 1.18
    tot = len(lines) * lh + (subsize * 1.25 if sub else 0)
    cy = y + h / 2 - tot / 2 + lh / 2
    for ln in lines:
        if tw(ln, size, bold) > w - 8:
            WARNINGS.append(f"overflow box w={w}: '{ln}' ({tw(ln, size, bold):.0f}px)")
        out.append(ctext(x + w / 2, cy, ln, size=size, fill=tc, bold=bold))
        cy += lh
    if sub:
        cy += (subsize * 1.25 - lh) / 2
        if tw(sub, subsize) > w - 8:
            WARNINGS.append(f"overflow sub w={w}: '{sub}'")
        out.append(ctext(x + w / 2, cy, sub, size=subsize, fill=subc or MUTED))
    _ = n
    return "".join(out)


def card(x, y, w, h, fill=CARD, stroke=CARD_EDGE):
    return rect(x, y, w, h, fill, stroke, 2, 16)


def cube(x, y, s, d, front="#FDBA74", top="#FFEDD5", side="#FB923C", stroke=DORANGE, sw=1.5):
    return "".join([
        poly([(x, y), (x + d, y - d), (x + s + d, y - d), (x + s, y)], top, stroke, sw),
        poly([(x + s, y), (x + s + d, y - d), (x + s + d, y + s - d), (x + s, y + s)], side, stroke, sw),
        rect(x, y, s, s, front, stroke, sw, 0),
    ])


def prism(x, y, w, h, d, front="#FDBA74", top="#FFEDD5", side="#FB923C", stroke=DORANGE, sw=1.3):
    return "".join([
        poly([(x, y), (x + d, y - d), (x + w + d, y - d), (x + w, y)], top, stroke, sw),
        poly([(x + w, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w, y + h)], side, stroke, sw),
        rect(x, y, w, h, front, stroke, sw, 0),
    ])


def defs() -> str:
    cols = {NAVY, TEAL, ORANGE, CRIMSON, SLATE, MUTED, AMBER, DTEAL, "#0284C7", "#94A3B8"}
    ms = []
    for c in sorted(cols):
        ms.append(
            f'<marker id="ah{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="13" '
            f'markerHeight="13" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0,0.8 L10,5 L0,9.2 z" fill="{c}"/></marker>')
    ms.append('<pattern id="hatchRed" width="10" height="10" patternUnits="userSpaceOnUse" '
              'patternTransform="rotate(45)"><rect width="10" height="10" fill="#FEE2E2"/>'
              '<line x1="0" y1="0" x2="0" y2="10" stroke="#F87171" stroke-width="3"/></pattern>')
    ms.append('<pattern id="hatchGrey" width="10" height="10" patternUnits="userSpaceOnUse" '
              'patternTransform="rotate(45)"><rect width="10" height="10" fill="#F1F5F9"/>'
              '<line x1="0" y1="0" x2="0" y2="10" stroke="#CBD5E1" stroke-width="3"/></pattern>')
    ms.append('<pattern id="hatchTeal" width="12" height="12" patternUnits="userSpaceOnUse" '
              'patternTransform="rotate(45)"><rect width="12" height="12" fill="#ECFDF5"/>'
              '<line x1="0" y1="0" x2="0" y2="12" stroke="#A7F3D0" stroke-width="4"/></pattern>')
    return "<defs>" + "".join(ms) + "</defs>"


# ---------------------------------------------------------------- emitter
def _render_one(svg: str, name: str) -> Path:
    svg_p = SVG_DIR / f"{name}.svg"
    pdf_p = PDF_DIR / f"v2_{name}.pdf"
    png_p = PNG_DIR / f"v2_{name}.png"
    svg_p.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_p), str(svg_p)], check=True)
    subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_p),
                    str(png_p.with_suffix(""))], check=True)
    fonts = subprocess.run(["pdffonts", str(pdf_p)], capture_output=True, text=True).stdout
    if "Type 3" in fonts:
        raise RuntimeError(f"Type 3 font in {pdf_p}")
    return png_p


def emit(stem: str, panels: list[str], always: str = "") -> list[Path]:
    pngs = []
    n = len(panels)
    for s in range(1, n + 1):
        body = []
        for i, p in enumerate(panels, 1):
            if i > s:
                continue
            op = "1.0" if i == s else "0.32"
            body.append(f'<g id="panel{i}" opacity="{op}">{p}</g>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
               f'viewBox="0 0 {W} {H}">{defs()}<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
               f'{always}{"".join(body)}</svg>')
        pngs.append(_render_one(svg, f"gpu_{stem}_step{s}"))
    full_body = "".join(f'<g id="panel{i}" opacity="1.0">{p}</g>' for i, p in enumerate(panels, 1))
    full_svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
                f'viewBox="0 0 {W} {H}">{defs()}<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
                f'{always}{full_body}</svg>')
    pngs.append(_render_one(full_svg, f"gpu_{stem}_full"))
    return pngs


# ======================================================== FIG 1: GPU ARCH
def fig_arch() -> list[str]:
    # ---------- Panel 1: Grid -> Block -> Threads -> Warps -> SMs
    p1 = [card(12, 12, 540, 498)]
    p1.append(text(118, 50, "Threads", 24, NAVY, True))
    for depth in (2, 1, 0):
        for i in range(8):
            p1.append(prism(46 + i * 16 + depth * 9, 100 - depth * 9, 11, 118, 5))
    p1.append(text(292, 50, "Warps", 24, NAVY, True))
    wcols = [CRIMSON, TEAL, "#0284C7", NAVY]
    for i in range(4):
        x = 240 + i * 26
        p1.append(prism(x, 100, 22, 118, 7))
        for k in range(1, 4):
            p1.append(line(x + k * 5.5, 102, x + k * 5.5, 216, DORANGE, 1.0))
        p1.append(rect(x, 100, 22, 118, "none", wcols[i], 2.6, 0))
    p1.append(text(272, 252, "32 lanes each", 24, SLATE))
    p1.append(line(204, 160, 232, 160, SLATE, 2.2, head="end"))
    s, d = 44, 20
    for layer in (1, 0):
        for j in (1, 0):
            for i in range(3):
                hl = layer == 0 and j == 0 and i == 2
                p1.append(cube(32 + i * s + layer * d, 332 + j * s - layer * d, s, 12,
                               stroke=(INK if hl else DORANGE), sw=(3 if hl else 1.4)))
    p1.append(text(102, 466, "Kernel Grid", 24, NAVY, True))
    p1.append(cube(246, 338, 80, 26, stroke=INK, sw=2.4))
    p1.append(text(292, 466, "Thread Block (CTA)", 24, NAVY, True))
    p1.append(line(178, 336, 242, 348, SLATE, 2, dash="6 5", head="end"))
    p1.append(path("M 268 304 L 132 234", SLATE, 2, dash="6 5", head="end"))
    # SM stack (front die x 392..502, back dies to 528)
    for k, fc in ((2, "#CBD5E1"), (1, "#94A3B8")):
        p1.append(rect(392 + k * 13, 130 - k * 13, 110, 196, fc, SLATE, 1.5, 4))
    p1.append(rect(392, 130, 110, 196, "#334155", INK, 2, 4))
    p1.append(text(404, 156, "SM", 22, "#FFFFFF", True, anchor="start"))
    for qi in range(2):
        for qj in range(2):
            p1.append(rect(400 + qi * 48, 166 + qj * 76, 44, 70, "#64748B", "#94A3B8", 1.2, 3))
            p1.append(rect(403 + qi * 48, 170 + qj * 76, 38, 10, ORANGE, "none", 0, 1))
    for i, (yy, ty) in enumerate(((112, 186), (150, 216), (188, 264), (212, 294))):
        p1.append(path(f"M 354 {yy} C 378 {yy} 370 {ty} 388 {ty}", wcols[i], 2.2, dash="5 4",
                       head="end"))
    p1.append(text(468, 366, "84 SMs", 24, INK, True))
    p1.append(text(468, 394, "3090 Ti", 24, MUTED))
    p1.append(text(468, 436, "170 SMs", 24, INK, True))
    p1.append(text(468, 464, "5090", 24, MUTED))

    # ---------- Panel 2: 4-quadrant SM floorplan + 0c switch
    p2 = [card(562, 12, 1014, 498)]
    p2.append(path("M 502 130 L 578 48", MUTED, 1.6, dash="4 5"))
    p2.append(path("M 502 326 L 578 504", MUTED, 1.6, dash="4 5"))
    p2.append(text(584, 37, "One SM = 4 SMSP sub-cores", 24, NAVY, True, anchor="start"))
    p2.append(rect(578, 48, 624, 456, "#E2E8F0", SLATE, 2.2, 8))
    for qi in range(2):
        for qj in range(2):
            qx, qy = 586 + qi * 306, 52 + qj * 226
            sid = qj * 2 + qi
            p2.append(rect(qx, qy, 300, 222, "#FFFFFF", "#94A3B8", 1.6, 6))
            p2.append(text(qx + 10, qy + 23, f"SMSP {sid}", 24, SLATE, True, anchor="start"))
            p2.append(box(qx + 8, qy + 29, 284, 33, "Warp Scheduler", ORANGE, DORANGE, 24,
                          "#FFFFFF"))
            p2.append(box(qx + 8, qy + 66, 284, 33, "64 KiB Register File", PALE_BLUE, NAVY, 24,
                          NAVY))
            p2.append(box(qx + 8, qy + 103, 170, 54, "FP32 / INT32", PALE_TEAL, TEAL, 24, DTEAL))
            p2.append(box(qx + 184, qy + 103, 108, 54, "Tensor\nCore", TEAL, DTEAL, 24, "#FFFFFF"))
            p2.append(box(qx + 8, qy + 161, 152, 56, "Load/Store\nQueue", PALE_AMBER, AMBER, 24, DORANGE))
            p2.append(box(qx + 166, qy + 161, 126, 56, "Special\nMath", PALE_RED, CRIMSON, 24, DRED))
    # warp-switch timeline
    tx = 1222
    p2.append(text(tx, 44, "Warp switching", 24, NAVY, True, anchor="start"))
    cx0, cw = 1268, 29
    issue = {0: (0, 1), 1: (2, 3), 2: (4, 5), 3: (6, 7)}
    p2.append(rect(cx0 + 8 * cw - 3, 54, 2 * cw + 4, 158, PALE_RED, CRIMSON, 1.8, 4, dash="5 4"))
    for r in range(4):
        y = 60 + r * 38
        p2.append(ctext(tx, y + 15, f"W{r}", 22, SLATE, True, anchor="start"))
        a, b = issue[r]
        for c in range(10):
            x = cx0 + c * cw
            if c in (a, b):
                fc, ec = NAVY, NAVY
            elif c > b:
                fc, ec = "#CBD5E1", "#94A3B8"
            else:
                fc, ec = "#FFFFFF", "#94A3B8"
            p2.append(rect(x, y, cw - 4, 30, fc, ec, 1.2, 3))
        if r < 3:
            x1 = cx0 + b * cw + cw - 4
            p2.append(path(f"M {x1:.0f} {y + 24} C {x1 + 7:.0f} {y + 34} {x1 + 7:.0f} {y + 38} "
                           f"{x1 + 12:.0f} {y + 44}", TEAL, 2.4, head="end"))
    p2.append(text(tx, 240, "0c switch", 24, TEAL, True, anchor="start"))
    p2.append(text(1562, 240, "all stall", 24, CRIMSON, True, anchor="end"))
    lx = tx
    for fc, ec, lab in ((NAVY, NAVY, "issue"), ("#CBD5E1", "#94A3B8", "wait"),
                        ("#FFFFFF", "#94A3B8", "not ready")):
        p2.append(rect(lx, 258, 22, 22, fc, ec, 1.4, 3))
        p2.append(ctext(lx + 28, 269, lab, 24, SLATE, anchor="start"))
        lx += 28 + tw(lab, 24) + 22
    p2.append(text(tx, 332, "All-warp stall", 24, NAVY, True, anchor="start"))
    p2.append(rect(tx, 346, 340, 50, TEAL, DTEAL, 1.5, 6))
    p2.append(rect(tx, 346, 272, 50, CRIMSON, DRED, 1.5, 6))
    p2.append(ctext(tx + 136, 371, "78.5\u201380.7%", 24, "#FFFFFF", True))
    p2.append(ctext(tx + 306, 371, "busy", 24, "#FFFFFF", True))
    p2.append(text(tx, 432, "of SM cycles", 24, MUTED, anchor="start"))
    p2.append(text(tx, 478, "idle time to skip", 24, TEAL, True, anchor="start"))

    # ---------- Panel 3: sectored hierarchy
    p3 = [card(12, 522, 1564, 248)]
    p3.append(rect(26, 536, 600, 222, SOFT_TEAL, TEAL, 2.2, 10))
    p3.append(text(42, 566, "L1TEX + SMEM  128 KiB per SM", 24, DTEAL, True, anchor="start"))
    p3.append(text(42, 614, "32-Bank SMEM", 24, SLATE, True, anchor="start"))
    for b in range(32):
        p3.append(rect(226 + b * 12, 592, 12, 30, PALE_TEAL if b % 2 else "#FFFFFF", TEAL, 1, 0))
    p3.append(text(42, 670, "Cache line", 24, SLATE, True, anchor="start"))
    p3.append(box(226, 644, 68, 40, "Tag", NAVY, NAVY, 24, "#FFFFFF", rx=4))
    p3.append(text(260, 706, "~5B", 22, MUTED))
    p3.append(rect(382, 644, 228, 40, "#FFFFFF", NAVY, 1.8, 0, dash="6 4"))
    for k in (2, 3):
        p3.append(line(306 + k * 76, 644, 306 + k * 76, 684, NAVY, 1.8, dash="6 4"))
    for k in (1, 2, 3):
        p3.append(ctext(344 + k * 76, 664, "32B", size=22, fill=NAVY, bold=True))
    p3.append(box(306, 644, 76, 40, "32B", PALE_TEAL, TEAL, 22, DTEAL, sw=2.2, rx=0))
    for k in range(4):
        p3.append(text(344 + k * 76, 706, f"S{k}", 22, DTEAL if k == 0 else SLATE, True))
    p3.append(path("M 307 714 L 307 720 L 609 720 L 609 714", NAVY, 1.8))
    p3.append(text(458, 746, "128B data = 4 \u00d7 32B", 24, NAVY, True))
    p3.append(line(640, 646, 722, 646, NAVY, 3, head="both"))
    p3.append(text(681, 628, "32B", 22, NAVY, True))
    p3.append(text(681, 680, "sectors", 24, MUTED))
    p3.append(rect(734, 536, 330, 222, SOFT_BLUE, NAVY, 2.2, 10))
    p3.append(ctext(899, 576, "L2 Cache", 28, NAVY, True))
    p3.append(ctext(899, 628, "6 MiB  3090 Ti", 24, INK, True))
    p3.append(ctext(899, 664, "96 MiB  5090", 24, INK, True))
    p3.append(ctext(899, 722, "shared by all SMs", 24, MUTED))
    p3.append(line(1076, 646, 1168, 646, SLATE, 3, head="both"))
    p3.append(text(1122, 628, "32B", 22, SLATE, True))
    p3.append(text(1122, 680, "bursts", 24, MUTED))
    p3.append(rect(1180, 536, 380, 222, GREY2, SLATE, 2.2, 10))
    p3.append(ctext(1370, 574, "GDDR6X / GDDR7", 26, SLATE, True))
    for k in range(6):
        x = 1212 + k * 56
        for pin in range(4):
            p3.append(line(x + 8 + pin * 9, 606, x + 8 + pin * 9, 694, MUTED, 1.6))
        p3.append(rect(x, 614, 44, 72, "#334155", INK, 1.5, 3))
    p3.append(ctext(1370, 726, "off-chip DRAM", 24, MUTED))
    return ["".join(p1), "".join(p2), "".join(p3)]


# ======================================================== FIG 2: GPU vs CPU
def fig_vs_cpu() -> list[str]:
    p1 = [card(12, 12, 1564, 368)]
    p1.append(text(30, 90, "GPU SMSP", 26, TEAL, True, anchor="start"))
    p1.append(text(30, 120, "in-order", 24, MUTED, anchor="start"))
    y0, h = 40, 104
    p1.append(box(220, y0, 140, h, "Fetch", SOFT_TEAL, TEAL, 24, DTEAL))
    p1.append(rect(400, y0, 210, h, SOFT_TEAL, TEAL, 2, 6))
    p1.append(ctext(505, y0 + 22, "SASS decode", 24, DTEAL, True))
    for k in range(23):
        p1.append(rect(413 + k * 8, y0 + 42, 8, 20, TEAL if k % 3 == 0 else PALE_TEAL, TEAL, 0.8, 0))
    p1.append(ctext(505, y0 + 84, "23b ctrl", 24, SLATE))
    p1.append(rect(650, y0, 230, h, SOFT_TEAL, TEAL, 2, 6))
    p1.append(ctext(765, y0 + 22, "Scoreboards", 24, DTEAL, True))
    for k in range(6):
        p1.append(box(658 + k * 36, y0 + 46, 35, 40, f"B{k}", "#FFFFFF", TEAL, 22, DTEAL, rx=3,
                      sw=1.5))
    p1.append(box(920, y0, 160, h, "Static RF", SOFT_TEAL, TEAL, 24, DTEAL, sub="no rename"))
    p1.append(box(1120, y0, 160, h, "Exec Pipes", SOFT_TEAL, TEAL, 24, DTEAL))
    for xa, xb in ((360, 400), (610, 650), (880, 920), (1080, 1120)):
        p1.append(line(xa + 3, y0 + h / 2, xb - 3, y0 + h / 2, TEAL, 2.6, head="end"))
    p1.append(box(1340, y0, 220, h, "0 ROB", TEAL, DTEAL, 36, "#FFFFFF", sub="no reorder buffer",
                  subc="#FFFFFF"))
    # CPU OoO 9-stage
    p1.append(text(30, 240, "CPU core", 26, NAVY, True, anchor="start"))
    p1.append(text(30, 270, "out-of-order", 24, MUTED, anchor="start"))
    stages = ["Fetch", "Decode", "Rename", "Alloc", "Issue", "Exec", "Mem", "Writeback", "Retire"]
    swidths = [110, 114, 120, 104, 108, 106, 98, 146, 112]
    fills = [PALE_AMBER] * 4 + [PALE_BLUE] * 3 + [GREY] * 2
    edges = [AMBER] * 4 + [NAVY] * 3 + [SLATE] * 2
    sx_pos = []
    cx_cur = 220
    for sw_ in swidths:
        sx_pos.append(cx_cur)
        cx_cur += sw_ + 6
    for i, st in enumerate(stages):
        p1.append(box(sx_pos[i], 200, swidths[i], 72, st, fills[i], edges[i], 24, INK))
    for a, b, lab in ((0, 3, "in-order"), (4, 6, "out-of-order"), (7, 8, "in-order")):
        xa, xb = sx_pos[a] + 2, sx_pos[b] + swidths[b] - 2
        p1.append(path(f"M {xa} 190 L {xa} 180 L {xb} 180 L {xb} 190", MUTED, 1.8))
        p1.append(text((xa + xb) / 2, 172, lab, 24, MUTED, True))
    # ROB: strip spanning Alloc..Retire, tied to a badge mirroring the GPU "0 ROB"
    ra, rb = sx_pos[3], sx_pos[8] + swidths[8]
    n = 40
    cwid = (rb - ra) / n
    for k in range(n):
        p1.append(rect(ra + k * cwid, 290, cwid, 30, PALE_BLUE, NAVY, 1.0, 0))
    p1.append(rect(ra, 290, rb - ra, 30, "none", NAVY, 2.2, 0))
    p1.append(path(f"M {ra} 284 L {ra} 278", NAVY, 1.8))
    p1.append(path(f"M {rb} 284 L {rb} 278", NAVY, 1.8))
    p1.append(text(ra - 12, 314, "ROB", 24, NAVY, True, anchor="end"))
    p1.append(line(rb + 2, 305, 1338, 305, NAVY, 2.4))
    p1.append(box(1340, 200, 220, 120, "512 ROB", NAVY, NAVY, 36, "#FFFFFF",
                  sub="in-flight entries", subc="#FFFFFF"))

    # Panel 2: timelines
    p2 = [card(12, 392, 760, 378), card(784, 392, 792, 378)]
    p2.append(text(30, 430, "CPU: one core", 26, NAVY, True, anchor="start"))
    ax0, axy = 70, 684
    p2.append(line(ax0, axy, 752, axy, SLATE, 2.2, head="end"))
    p2.append(line(ax0, axy, ax0, 470, SLATE, 2.2, head="end"))
    p2.append(text(ax0 + 12, 486, "IPC", 24, SLATE, True, anchor="start"))
    p2.append(text(752, 718, "time", 24, SLATE, anchor="end"))
    p2.append(rect(216, 526, 520, 154, "url(#hatchTeal)", TEAL, 1.5, 4, dash="6 4"))
    pts = [(ax0, 660), (90, 604), (110, 644), (130, 586), (150, 650), (156, 640)]
    shape = [(0, 640), (8, 566), (30, 566), (38, 654), (50, 606), (60, 640)]
    x0 = 156
    while x0 < 716:
        pts += [(x0 + dx, dy) for dx, dy in shape[1:]]
        x0 += 60
    d = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    p2.append(path(d, NAVY, 2.6))
    p2.append(rect(156, 526, 60, 154, "none", NAVY, 2.4, 4))
    p2.append(text(186, 718, "simulate", 24, NAVY, True))
    p2.append(path("M 216 518 C 330 468 620 468 734 518", TEAL, 3, head="end"))
    p2.append(text(475, 474, "skip >80% steady loop", 24, TEAL, True))
    # GPU warps + barrier
    p2.append(text(802, 430, "GPU: coupled warps", 26, TEAL, True, anchor="start"))
    wall = 1254
    rows = [("W0", 1010), ("W1", 1130), ("W2", 1210), ("W3", 1080), ("W31", 1170)]
    ys = [474, 516, 558, 600, 666]
    for (lab, xe), y in zip(rows, ys):
        p2.append(ctext(852, y, lab, 22, SLATE, True, anchor="end"))
        if lab == "W0":
            p2.append(rect(864, y - 14, xe - 864, 28, PALE_RED, CRIMSON, 2, 4, dash="6 4"))
            p2.append(line(918, y - 18, 956, y + 18, CRIMSON, 3.5))
            p2.append(line(918, y + 18, 956, y - 18, CRIMSON, 3.5))
            p2.append(ctext(1022, y, "dropped", 24, CRIMSON, True, anchor="start"))
        else:
            p2.append(rect(864, y - 14, xe - 864, 28, TEAL, DTEAL, 1.5, 4))
            p2.append(rect(xe, y - 14, wall - xe, 28, "url(#hatchGrey)", "#94A3B8", 1.2, 0))
    p2.append(ctext(852, 632, "\u22ee", 24, SLATE, True, anchor="end"))
    p2.append(rect(wall, 454, 16, 230, CRIMSON, DRED, 1.5, 3))
    p2.append(text(wall + 8, 446, "BAR.SYNC", 24, CRIMSON, True))
    p2.append(text(wall + 26, 718, "deadlock", 24, CRIMSON, True, anchor="start"))
    p2.append(text(1160, 718, "waiting", 24, MUTED))
    # shared MSHR
    mx = 1322
    p2.append(text(1452, 494, "Shared Miss Tracker", 24, NAVY, True))
    p2.append(box(mx, 510, 72, 48, "Tag", NAVY, NAVY, 24, "#FFFFFF", rx=3))
    bits = ["1", "1", "0", "1"]
    owners = ["W1", "W0", "", "W2"]
    for k in range(4):
        bad = k == 1
        p2.append(box(mx + 72 + k * 44, 510, 44, 48, bits[k], PALE_RED if bad else "#FFFFFF",
                      CRIMSON if bad else NAVY, 24, CRIMSON if bad else NAVY, rx=0,
                      sw=3 if bad else 1.8))
        p2.append(text(mx + 94 + k * 44, 584, f"S{k}", 22, SLATE))
        if owners[k]:
            p2.append(text(mx + 94 + k * 44, 612, owners[k], 22, CRIMSON if bad else TEAL, True))
    p2.append(text(1452, 656, "merge broken", 24, CRIMSON, True))
    return ["".join(p1), "".join(p2)]


# ======================================================== FIG 3: COALESCING
X0, WC = 204, 17.5  # word cell geometry (32 * 17.5 = 560 px)


def _thread_row(y0):
    out = [text(X0, y0 + 24, "T0", 22, ORANGE, True, anchor="start"),
           text(X0 + 32 * WC, y0 + 24, "T31", 22, ORANGE, True, anchor="end"),
           text(X0 + 16 * WC, y0 + 24, "32 threads", 24, ORANGE, True)]
    for t in range(32):
        out.append(rect(X0 + t * WC, y0 + 31, WC, 24, "#FFFFFF", ORANGE, 1.6, 0))
    return out


def _line_words(y0, xs, states, fetched):
    """states[w]: 'u' used, 'f' fetched-unused, 'n' not fetched; fetched[s] sector valid."""
    out = []
    my = y0 + 109
    for w in range(32):
        st = states[w]
        fc = {"u": TEAL, "f": PALE_AMBER, "n": GREY2}[st]
        out.append(rect(xs + w * WC, my, WC, 30, fc, "#94A3B8" if st == "n" else DTEAL, 1, 0))
    for s in range(4):
        sx = xs + s * 8 * WC
        v = fetched[s]
        out.append(rect(sx, my, 8 * WC, 30, "none", TEAL if v else "#94A3B8", 3.2 if v else 1.8, 0,
                        dash=None if v else "6 4"))
        out.append(text(sx + 4 * WC, y0 + 162, f"S{s}  V={1 if v else 0}", 22,
                        DTEAL if v else MUTED, True))
    return out


def _bracket(xa, xb, y, lab, color=NAVY):
    return [path(f"M {xa + 2} {y - 6} L {xa + 2} {y} L {xb - 2} {y} L {xb - 2} {y - 6}", color, 1.8),
            text((xa + xb) / 2, y + 26, lab, 24, color, True)]


def _stats(y0, l1, l2, big, bigc, small, x=1464, smallc=MUTED):
    return [text(x, y0 + 52, l1, 24, SLATE, True), text(x, y0 + 84, l2, 24, SLATE, True),
            text(x, y0 + 142, big, 38, bigc, True), text(x, y0 + 176, small, 24, smallc)]


def fig_coalescing() -> tuple[list[str], str]:
    always = "".join([
        rect(10, 8, 786, 66, SOFT_TEAL, TEAL, 2.2, 10),
        ctext(403, 27, "Ultimate Goal: Merge 32 Simultaneous Thread Addresses", 24, DTEAL, True),
        ctext(403, 55, "\u2192 Minimal 32B Sector Fetches", 24, DTEAL, True),
        rect(808, 8, 770, 66, SOFT_BLUE, NAVY, 2.2, 10),
        ctext(1193, 27, "1 float = 4B  \u00b7  8\u00d74B = 32B (1 Sector)", 24, NAVY, True),
        ctext(1193, 55, "32\u00d74B = 128B Line (1 Tag + 4 Sectors)", 24, NAVY, True),
    ])
    L1X = X0 + 32 * WC + 22  # line 1 start (786..1346)
    panels = []
    specs = [
        ("A[tid]", "stride 4B", 84),
        ("A[tid+8]", "shift +32B", 318),
        ("A[tid*32]", "stride 128B", 552),
    ]
    for idx, (code, sub, y0) in enumerate(specs):
        p = [card(10, y0, 1568, 220)]
        p.append(text(24, y0 + 100, code, 28, NAVY, True, anchor="start"))
        p.append(text(24, y0 + 132, sub, 24, MUTED, anchor="start"))
        p += _thread_row(y0)
        if idx == 0:
            for t in range(32):
                x = X0 + t * WC + WC / 2
                p.append(line(x, y0 + 58, x, y0 + 105, ORANGE, 1.6, head="end"))
            p += _line_words(y0, X0, ["u"] * 32, [1, 1, 1, 1])
            p += _line_words(y0, L1X, ["n"] * 32, [0, 0, 0, 0])
            p += _bracket(X0, X0 + 32 * WC, y0 + 174, "Line 0 (Tag A, 0..127B)")
            p += _bracket(L1X, L1X + 32 * WC, y0 + 174, "Line 1 (Tag B, 128..255B)", MUTED)
            lx = L1X + 4
            for fc, ec, lab in ((TEAL, DTEAL, "used 4B"), (PALE_AMBER, DTEAL, "fetched, unused"),
                                (GREY2, "#94A3B8", "not fetched")):
                p.append(rect(lx, y0 + 31, 22, 22, fc, ec, 1.2, 0))
                p.append(ctext(lx + 30, y0 + 42, lab, 24, SLATE, anchor="start"))
                lx += 30 + tw(lab, 24) + 22
            p += _stats(y0, "1 Tag", "4 Sectors", "100%", TEAL, "useful")
        elif idx == 1:
            for t in range(32):
                w = t + 8
                xt = X0 + t * WC + WC / 2
                xw = (X0 + w * WC if w < 32 else L1X + (w - 32) * WC) + WC / 2
                p.append(line(xt, y0 + 58, xw, y0 + 105, ORANGE, 1.6, head="end"))
            p.append(box(L1X + 16, y0 + 20, 248, 36, "Bytes 32..159B",
                         SOFT_AMBER, ORANGE, 24, DORANGE, rx=6))
            p += _line_words(y0, X0, ["n"] * 8 + ["u"] * 24, [0, 1, 1, 1])
            p += _line_words(y0, L1X, ["u"] * 8 + ["n"] * 24, [1, 0, 0, 0])
            p += _bracket(X0, X0 + 32 * WC, y0 + 174, "Line 0 (Tag A: S1..S3)")
            p += _bracket(L1X, L1X + 32 * WC, y0 + 174, "Line 1 (Tag B: S0)")
            p += _stats(y0, "2 Tags", "4 Sectors", "0 B", TEAL, "over-fetch")
        else:
            pitch = 34.5
            my = y0 + 109
            for t in range(32):
                xt = X0 + t * WC + WC / 2
                xs = X0 + t * pitch
                p.append(line(xt, y0 + 58, xs + 3, y0 + 105, CRIMSON, 1.5, head="end"))
                p.append(rect(xs, my, pitch - 4, 30, PALE_AMBER, AMBER, 1.6, 0))
                p.append(rect(xs, my, (pitch - 4) / 8, 30, TEAL, DTEAL, 0.8, 0))
            p.append(text(X0, y0 + 162, "Line 0  S0", 24, SLATE, True, anchor="start"))
            p.append(text(X0 + 32 * pitch - 4, y0 + 162, "Line 31  S0", 24, SLATE, True,
                          anchor="end"))
            p += _bracket(X0, X0 + 32 * pitch - 4, y0 + 174, "32 lines, one 32B sector each",
                          CRIMSON)
            p += _stats(y0, "32 Tags", "32 Sectors (1,024B)", "12.5%", CRIMSON, "(128B used)",
                        x=1446, smallc=CRIMSON)
        panels.append("".join(p))
    return panels, always


# ======================================================== FIG 4: L1 + MSHR
def fig_l1_mshr() -> list[str]:
    p1 = [card(12, 12, 788, 758)]
    p1.append(text(30, 44, "L1 & Miss Status Holding Register (MSHR)", 26, NAVY, True, anchor="start"))
    p1.append(box(24, 82, 138, 96, "SM\nLoad/Store", NAVY, NAVY, 24, "#FFFFFF"))
    p1.append(rect(182, 58, 482, 140, SOFT_TEAL, TEAL, 2.2, 10))
    p1.append(text(196, 84, "L1TEX", 24, DTEAL, True, anchor="start"))
    p1.append(box(196, 94, 106, 84, "Req\nQueue", "#FFFFFF", TEAL, 24, DTEAL))
    p1.append(box(328, 94, 114, 84, "Tag\nStage", "#FFFFFF", TEAL, 24, DTEAL))
    p1.append(box(518, 94, 128, 84, "MSHR", "#FFFFFF", TEAL, 26, DTEAL))
    p1.append(box(686, 58, 96, 140, "L2", "#E2E8F0", SLATE, 28, SLATE))
    p1.append(line(164, 136, 192, 136, NAVY, 2.6, head="end"))
    p1.append(line(304, 136, 324, 136, TEAL, 2.6, head="end"))
    p1.append(line(444, 136, 514, 136, CRIMSON, 2.6, head="end"))
    p1.append(text(479, 124, "miss", 24, CRIMSON, True))
    p1.append(line(648, 136, 682, 136, SLATE, 2.6, head="end"))
    # address bitfield
    p1.append(path("M 385 180 L 385 198 L 308 198 L 308 222", TEAL, 1.8, dash="5 4"))
    bx, by = 36, 226
    segs = [
        ("63:7", "line addr (tag + set)", 320, PALE_BLUE, NAVY),
        ("6:5", "sector", 176, PALE_AMBER, DORANGE),
        ("4:0", "byte offset", 232, GREY2, SLATE),
    ]
    x = bx
    for bits, name, w_, fc, ec in segs:
        p1.append(box(x, by + 24, w_, 46, name, fc, ec, 24, ec, rx=0))
        p1.append(text(x + w_ / 2, by + 16, f"[{bits}]", 22, ec, True))
        x += w_
    p1.append(text(bx, by + 100, "64-bit address", 24, MUTED, anchor="start"))

    # Row 1: 1. MSHR Goal (Same S0)
    y1 = 346
    p1.append(rect(26, y1, 760, 130, SOFT_BLUE, TEAL, 2.0, 10))
    p1.append(text(38, y1 + 30, "1. MSHR Goal (Same S0):", 24, DTEAL, True, anchor="start"))
    p1.append(box(38, y1 + 44, 212, 74, "W0 misses S0", "#FFFFFF", NAVY, 24, NAVY,
                  sub="Tag X [1000]", subc=NAVY))
    p1.append(line(252, y1 + 81, 276, y1 + 81, TEAL, 2.6, head="end"))
    p1.append(box(280, y1 + 44, 174, 74, "W1 asks S0", "#FFFFFF", TEAL, 24, INK,
                  sub="same sector", subc=MUTED))
    p1.append(line(456, y1 + 81, 480, y1 + 81, TEAL, 2.6, head="end"))
    p1.append(box(484, y1 + 44, 288, 74, "Merge Hit", PALE_TEAL, TEAL, 24, DTEAL,
                  sub="0 extra L2 fetch", subc=DTEAL))

    # Row 2: 2. CPU Whole-Line MSHR (Sibling S2)
    y2 = 487
    p1.append(rect(26, y2, 760, 130, SOFT_RED, CRIMSON, 2.0, 10))
    p1.append(text(38, y2 + 30, "2. CPU Whole-Line MSHR (Sibling S2):", 24, CRIMSON, True, anchor="start"))
    p1.append(box(38, y2 + 44, 168, 74, "W2 asks S2", ORANGE, DORANGE, 24, "#FFFFFF"))
    p1.append(line(208, y2 + 81, 230, y2 + 81, CRIMSON, 2.6, head="end"))
    p1.append(box(234, y2 + 44, 178, 74, "Tag X", "#FFFFFF", NAVY, 24, NAVY,
                  sub="pending", subc=SLATE))
    p1.append(line(414, y2 + 81, 436, y2 + 81, CRIMSON, 2.6, head="end"))
    p1.append(box(440, y2 + 44, 204, 74, "False Merge", PALE_RED, CRIMSON, 24, DRED,
                  sub="(no fetch)", subc=CRIMSON))
    p1.append(text(716, y2 + 76, "44.5%", 34, CRIMSON, True))
    p1.append(text(716, y2 + 108, "error", 24, CRIMSON))

    # Row 3: 3. GPU 4-Bit Sector MSHR (Ours)
    y3 = 628
    p1.append(rect(26, y3, 760, 130, SOFT_TEAL, TEAL, 2.0, 10))
    p1.append(text(38, y3 + 30, "3. GPU 4-Bit Sector MSHR (Ours):", 24, DTEAL, True, anchor="start"))
    p1.append(box(38, y3 + 44, 168, 74, "W2 asks S2", ORANGE, DORANGE, 24, "#FFFFFF"))
    p1.append(line(208, y3 + 81, 228, y3 + 81, TEAL, 2.6, head="end"))
    p1.append(box(232, y3 + 44, 108, 74, "[1000]", "#FFFFFF", NAVY, 24, NAVY,
                  sub="Tag X", subc=SLATE))
    p1.append(line(342, y3 + 81, 362, y3 + 81, TEAL, 2.6, head="end"))
    p1.append(box(366, y3 + 44, 114, 74, "[1010]", PALE_TEAL, TEAL, 24, DTEAL,
                  sub="set S2", subc=DTEAL))
    p1.append(line(482, y3 + 81, 502, y3 + 81, TEAL, 2.6, head="end"))
    p1.append(box(506, y3 + 44, 144, 74, "Fetch", TEAL, DTEAL, 24, "#FFFFFF",
                  sub="32B S2", subc="#FFFFFF"))
    p1.append(text(718, y3 + 76, "1.5%", 34, TEAL, True))
    p1.append(text(718, y3 + 108, "error", 24, TEAL))

    # Panel 2: 16-way set
    p2 = [card(812, 12, 764, 758)]
    p2.append(text(830, 46, "One 16-way L1 set", 26, NAVY, True, anchor="start"))
    sx, cw = 836, 38

    def strip(y, stream_way, evict):
        out = []
        for wv in range(16):
            fc, ec = (ORANGE, DORANGE) if wv == stream_way else (PALE_TEAL, TEAL)
            out.append(rect(sx + wv * cw, y, cw - 3, 46, fc, ec, 1.6, 3))
        out.append(text(sx, y + 74, "Way 0  MRU", 24, SLATE, True, anchor="start"))
        out.append(text(sx + 16 * cw - 3, y + 74, "Way 15  LRU", 24, SLATE, True, anchor="end"))
        if evict:
            ex = sx + 16 * cw + 26
            out.append(line(sx + 16 * cw - 2, y + 23, ex - 2, y + 23, CRIMSON, 2.4, head="end"))
            out.append(rect(ex, y, cw - 3, 46, PALE_TEAL, CRIMSON, 2.4, 3, dash="4 3"))
            out.append(line(ex + 4, y + 6, ex + cw - 7, y + 40, CRIMSON, 3))
            out.append(line(ex + 4, y + 40, ex + cw - 7, y + 6, CRIMSON, 3))
            out.append(text(ex + 17, y - 14, "tile out", 24, CRIMSON, True))
        return "".join(out)

    lx = 1110
    for fc, ec, lab in ((PALE_TEAL, TEAL, "reused tile"), (ORANGE, DORANGE, "stream once")):
        p2.append(rect(lx, 30, 24, 24, fc, ec, 1.5, 3))
        p2.append(ctext(lx + 32, 42, lab, 24, SLATE, anchor="start"))
        lx += 32 + tw(lab, 24) + 26
    y = 140
    p2.append(text(836, y - 42, "Normal (.CA)", 26, CRIMSON, True, anchor="start"))
    p2.append(path(f"M {sx + 17} {y - 30} L {sx + 17} {y - 4}", ORANGE, 2.6, head="end"))
    p2.append(text(sx + 40, y - 10, "insert at MRU", 24, DORANGE, anchor="start"))
    p2.append(strip(y, 0, True))
    y = 326
    p2.append(text(836, y - 42, ".EF  evict-first", 26, TEAL, True, anchor="start"))
    p2.append(path(f"M {sx + 15 * cw + 17} {y - 30} L {sx + 15 * cw + 17} {y - 4}", ORANGE, 2.6,
                   head="end"))
    p2.append(text(sx + 15 * cw - 8, y - 10, "lowest priority (protects tiles)", 24, DORANGE, anchor="end"))
    p2.append(strip(y, 15, False))
    p2.append(text(sx + 16 * cw + 52, y + 32, "tile kept", 24, TEAL, True))
    y = 450
    p2.append(line(830, y - 20, 1560, y - 20, CARD_EDGE, 2))
    p2.append(text(836, y + 18, "Same-SM store then load", 26, NAVY, True, anchor="start"))
    p2.append(box(836, y + 40, 108, 148, "SM", NAVY, NAVY, 28, "#FFFFFF"))
    p2.append(rect(1124, y + 40, 226, 148, SOFT_TEAL, TEAL, 2, 8))
    p2.append(text(1237, y + 68, "L1 Cache", 24, DTEAL, True))
    p2.append(box(1144, y + 84, 186, 68, "written\nsectors of X", NAVY, NAVY, 24, "#FFFFFF"))
    p2.append(line(946, y + 88, 1140, y + 102, ORANGE, 3, head="end"))
    p2.append(text(1040, y + 80, "1  STG X", 24, DORANGE, True))
    p2.append(line(946, y + 152, 1140, y + 136, TEAL, 3, head="end"))
    p2.append(text(1040, y + 184, "2  LDG X  hit", 24, TEAL, True))
    p2.append(text(1464, y + 80, "error", 24, MUTED))
    p2.append(text(1464, y + 120, "60.7%", 34, CRIMSON, True))
    p2.append(line(1464, y + 132, 1464, y + 158, SLATE, 2.4, head="end"))
    p2.append(text(1464, y + 194, "1.7%", 34, TEAL, True))
    p2.append(box(830, 664, 730, 90,
                  "Cross-SM L1s incoherent (flush @ barrier),\nyet same-SM STG hits (~32c)",
                  SOFT_BLUE, NAVY, 24, NAVY, bold=False, rx=8))
    return ["".join(p1), "".join(p2)]


# ======================================================== FIG 5: L2 + ASYNC
def fig_l2_async() -> list[str]:
    p1 = [card(12, 12, 1564, 372)]
    p1.append(box(26, 20, 860, 40,
                  "Goal: Save Off-Chip DRAM Write Bandwidth (Coalesce + Write-Validate)",
                  SOFT_BLUE, NAVY, 24, NAVY, rx=8))
    p1.append(rect(24, 134, 154, 128, NAVY, NAVY, 2, 6))
    p1.append(ctext(101, 166, "SM", 28, "#FFFFFF", True))
    p1.append(box(31, 196, 140, 52, "STG S0", ORANGE, DORANGE, 24, "#FFFFFF", rx=4))
    p1.append(line(180, 198, 232, 198, NAVY, 2.6, head="end"))
    p1.append(text(206, 182, "32B", 22, NAVY, True))
    p1.append(box(236, 146, 168, 104, "Store\nCoalescer", SOFT_BLUE, NAVY, 24, NAVY, sub="8 cycles"))
    p1.append(path("M 406 184 C 436 184 436 122 466 122", NAVY, 2.4, head="end"))
    p1.append(path("M 406 212 C 436 212 436 234 466 234", NAVY, 2.4, head="end"))

    def l2line(y, sect, label, lc):
        out = [text(472, y - 36, label, 24, lc, True, anchor="start"),
               box(472, y - 25, 70, 50, "Tag", NAVY, NAVY, 24, "#FFFFFF", rx=5)]
        for k, (fc, ec, t, tc) in enumerate(sect):
            out.append(box(558 + k * 98, y - 25, 98, 50, t, fc, ec, 24, tc, rx=0, sw=2))
        return "".join(out)

    yc = 122
    p1.append(l2line(yc, [(ORANGE, DORANGE, "S0 new", "#FFFFFF")] +
                     [("url(#hatchRed)", CRIMSON, f"S{k}", DRED) for k in (1, 2, 3)],
                     "CPU: Read-for-Ownership (RFO)", CRIMSON))
    p1.append(box(1056, yc - 38, 140, 76, "GDDR", GREY2, SLATE, 24, SLATE))
    p1.append(line(1052, yc, 954, yc, CRIMSON, 3.2, head="end"))
    p1.append(text(1003, yc - 12, "RFO", 24, CRIMSON, True))
    p1.append(text(1003, yc + 30, "96B", 22, CRIMSON, True))
    p1.append(text(1300, yc + 6, "84.2%", 40, CRIMSON, True))
    p1.append(text(1300, yc + 36, "error", 24, CRIMSON))
    p1.append(text(1478, yc - 4, "wasted", 24, MUTED))
    p1.append(text(1478, yc + 26, "DRAM read", 24, MUTED))
    yg = 234
    p1.append(l2line(yg, [(ORANGE, DORANGE, "S0 new", "#FFFFFF")] +
                     [("#FFFFFF", "#94A3B8", f"S{k}", MUTED) for k in (1, 2, 3)],
                     "GPU: Write-Validate (Full 32B Sector)", TEAL))
    for r, (lab, bits) in enumerate((("V", "1000"), ("D", "1000"))):
        yy = yg + 29 + r * 31
        p1.append(ctext(530, yy + 14, lab, 22, SLATE, True))
        for k, b in enumerate(bits):
            p1.append(box(558 + k * 98 + 31, yy, 36, 28, b, PALE_TEAL if b == "1" else "#FFFFFF",
                          TEAL, 22, DTEAL, rx=0, sw=1.4))
    p1.append(box(1056, yg - 38, 140, 76, "GDDR", GREY2, SLATE, 24, SLATE))
    p1.append(line(1052, yg, 954, yg, "#94A3B8", 2.4, dash="7 6"))
    p1.append(text(1003, yg - 12, "0 B", 22, TEAL, True))
    p1.append(text(1003, yg + 30, "read", 24, TEAL, True))
    p1.append(text(1300, yg + 6, "0.00%", 40, TEAL, True))
    p1.append(text(1300, yg + 36, "error", 24, TEAL))
    p1.append(text(1478, yg - 4, "full 32B", 24, MUTED))
    p1.append(text(1478, yg + 26, "sector write", 24, MUTED))
    p1.append(box(836, 334, 728, 40,
                  "Full 32B sector = 0B RFO  \u00b7  <32B partial = byte-mask merge",
                  SOFT_TEAL, TEAL, 24, DTEAL, rx=8))

    # Panel 2 left: spill layout
    p2 = [card(12, 396, 776, 374), card(800, 396, 776, 374)]
    p2.append(text(28, 428, "Register spill", 26, NAVY, True, anchor="start"))
    p2.append(text(772, 428, "addr = Base + 128k + 4t", 24, SLATE, True, anchor="end"))
    p2.append(text(772, 458, "k = var #, t = thread 0..31", 24, MUTED, anchor="end"))
    sx, pc = 136, 14
    p2.append(text(sx + 16 * pc, 478, "32\u00d74B = 128B (1 Line)", 24, DTEAL, True))
    p2.append(text(28, 502, "GPU", 24, TEAL, True, anchor="start"))
    p2.append(text(28, 528, "1 line", 24, TEAL, anchor="start"))
    for t in range(32):
        p2.append(rect(sx + t * pc, 488, pc, 30, TEAL, DTEAL, 1, 0))
    p2.append(rect(sx, 488, 32 * pc, 30, "none", TEAL, 3, 0))
    p2.append(text(28, 608, "Threads", 24, ORANGE, True, anchor="start"))
    for t in range(32):
        p2.append(rect(sx + t * pc, 584, pc, 30, "#FFFFFF", ORANGE, 1.5, 0))
        p2.append(line(sx + t * pc + pc / 2, 581, sx + t * pc + pc / 2, 522, TEAL, 1.4, head="end"))
    ex = sx + 32 * pc + 12
    p2.append(ctext(ex, 503, "128B", 24, TEAL, True, anchor="start"))
    p2.append(ctext(ex, 599, "T0..T31", 22, ORANGE, True, anchor="start"))
    p2.append(text(28, 704, "CPU", 24, CRIMSON, True, anchor="start"))
    p2.append(text(28, 730, "32 lines", 24, CRIMSON, anchor="start"))
    for t in range(32):
        x = sx + t * pc
        p2.append(line(x + pc / 2, 616, x + pc / 2, 682, CRIMSON, 1.4, head="end"))
        p2.append(rect(x + 1.5, 686, pc - 3, 30, PALE_AMBER, CRIMSON, 1.4, 0))
        p2.append(rect(x + 1.5, 686, pc - 3, 6, TEAL, "none", 0, 0))
    p2.append(ctext(ex, 701, "4 KiB apart", 24, CRIMSON, True, anchor="start"))
    p2.append(text(sx + 16 * pc, 754, "one 4 KiB stack per thread", 24, MUTED))

    # Panel 2 right: async copy bypass
    p2.append(text(816, 432, "Async TMA Copy", 26, NAVY, True, anchor="start"))
    p2.append(text(1562, 432, "Classic: pollutes L1 & Regs", 24, CRIMSON, True, anchor="end"))
    bws = [106, 88, 136, 98, 166]
    gap, bx0 = 34, 820
    xs = []
    cur_x = bx0
    for w_ in bws:
        xs.append(cur_x)
        cur_x += w_ + gap
    y = 452
    for i, nm in enumerate(["DRAM", "L2", "L1", "Regs", "Shared Mem"]):
        p2.append(box(xs[i], y, bws[i], 52, nm, GREY2, "#94A3B8", 24, MUTED))
        if i:
            p2.append(line(xs[i - 1] + bws[i - 1] + 3, y + 26, xs[i] - 4, y + 26, "#94A3B8", 2.4,
                           head="end"))
    y = 552
    p2.append(box(xs[0], y, bws[0], 56, "DRAM", SOFT_BLUE, NAVY, 24, NAVY))
    p2.append(box(xs[1], y, bws[1], 56, "L2", SOFT_BLUE, NAVY, 24, NAVY))
    p2.append(box(xs[2], y, bws[2], 56, "TMA DMA", TEAL, DTEAL, 24, "#FFFFFF"))
    p2.append(box(xs[4], y, bws[4], 56, "Shared Mem", TEAL, DTEAL, 24, "#FFFFFF"))
    p2.append(line(xs[0] + bws[0] + 3, y + 28, xs[1] - 4, y + 28, NAVY, 2.6, head="end"))
    p2.append(line(xs[1] + bws[1] + 3, y + 28, xs[2] - 4, y + 28, NAVY, 2.6, head="end"))
    p2.append(line(xs[2] + bws[2] + 3, y + 28, xs[4] - 4, y + 28, TEAL, 5, head="end"))
    mid_tma = (xs[2] + bws[2] + xs[4]) / 2
    for k in range(3):
        p2.append(rect(mid_tma - 54 + k * 40, y + 18, 28, 20, ORANGE, DORANGE, 1, 2))
    p2.append(text(mid_tma, y - 10, "32B chunks", 24, DORANGE, True))
    y = 666
    pk = mid_tma
    p2.append(path(f"M {pk:.1f} {552 + 40} L {pk:.1f} 624 L 1180 624 L 1180 {y - 4}", ORANGE, 2.2,
                   dash="6 4", head="end"))
    p2.append(text(1192, 652, "\u221232B each", 24, DORANGE, True, anchor="start"))
    p2.append(text(816, y + 22, "Byte Counter", 24, NAVY, True, anchor="start"))
    p2.append(text(816, y + 50, "(mbarrier)", 24, MUTED, anchor="start"))
    for i, v in enumerate(["128", "96", "64", "32", "0"]):
        cx = 976 + i * 88
        last = i == 4
        p2.append(box(cx, y, 62, 50, v, TEAL if last else "#FFFFFF", TEAL if last else NAVY, 24,
                      "#FFFFFF" if last else NAVY, rx=4))
        if i:
            p2.append(line(cx - 24, y + 25, cx - 4, y + 25, NAVY, 2.2, head="end"))
    p2.append(text(1364, y + 80, "warps wake", 24, TEAL, True))
    p2.append(text(1500, y + 32, "0.32%", 32, TEAL, True))
    p2.append(text(1500, y + 60, "error", 24, TEAL))
    return ["".join(p1), "".join(p2)]


def main() -> int:
    figs = {
        "arch": fig_arch,
        "vs_cpu": fig_vs_cpu,
        "coalescing": fig_coalescing,
        "l1_mshr": fig_l1_mshr,
        "l2_async": fig_l2_async,
    }
    only = sys.argv[1:] or list(figs)
    for k in only:
        res = figs[k]()
        panels, always = res if isinstance(res, tuple) else (res, "")
        for p in emit(k, panels, always=always):
            print(p.relative_to(ROOT))
    if WARNINGS:
        for w_ in WARNINGS:
            print("WARN", w_)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
