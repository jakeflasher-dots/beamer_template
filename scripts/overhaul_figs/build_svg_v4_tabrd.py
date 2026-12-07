#!/usr/bin/env python3
"""Complete ground-truth & conventional-architecture SVG->PDF refactor for Part II (Tab-RD).

Generates all refactored formal & appendix vector plates into:
  - figures/v2_svg/v4_tabrd_*.svg
  - figures/v2_pdf/v4_tabrd_*.pdf
  - figures/v2_png/v4_tabrd_*.png

Strict Geometry, Font & Progressive-Reveal Contract:
  - Canvas: 1588 x 782 viewBox = 158.8mm x 78.2mm
  - Font: Liberation Sans >= 22px (words >= 24px wherever possible), 0 Type-3 fonts
  - Zero bottom footnotes/strips, zero banned table/chapter/percentage tokens
  - Progressive steps:
      * Future panels (j > s): 100% BLANK WHITE (omitted completely)
      * Past panels   (j < s): 0.30 contrast (#FFFFFF veil @ fill-opacity=0.70)
      * Active panel  (j == s) & _full plates: 1.0 contrast, 0.0 px shift
"""
from __future__ import annotations

import html
import math
import re
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

W, H = 1588, 782
FONT = "Liberation Sans, DejaVu Sans, Arial, sans-serif"
MIN_FONT = 22
FADE_OP = 0.70  # 1.0 - 0.70 = 0.30 faded past contrast

# Harmonized HKUST-MICS Academic Palette
NAVY = "#003366"
BLUE = "#0284C7"
TEAL = "#0D8A72"
DTEAL = "#065F46"
ORANGE = "#D95F0E"
DORANGE = "#9A3412"
AMBER = "#D97706"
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
SOFT_AMBER = "#FFF7ED"
PALE_AMBER = "#FEF3C7"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
GREY = "#E2E8F0"
GREY2 = "#F1F5F9"
WHITE = "#FFFFFF"

ARROW_COLORS = (NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED)
WARNINGS: list[str] = []
BUILT_STEMS: list[str] = []
STEPS_ONLY: bool = False

BANNED_SUBSTRINGS = (
    "!",
    "\u2014",
    "->",
    "<-",
    "<=>",
    "=>",
    "Private",
    "private",
    "Privacy",
    "privacy",
    "IP Wall",
    "Client",
    "Vendor",
    "Customer",
    "Proxy",
    "proxy",
    "On-Premise",
    "712 MB",
    "712MB",
    "71 MB",
    "71MB",
    "77.1%",
    "Table 3.",
    "Tables 3.",
    "Table 4.",
    "Tables 4.",
    "Tbl 3.",
    "Fig. 3.",
    "Fig. 4.",
    "Ch. 3",
    "Ch. 4",
    "Ch. 5",
    "Chapter 3",
    "Chapter 4",
    "Chapter 5",
    "TAGE",
)

# ==============================================================================
# Verified Ground-Truth Empirical Data (Thesis Ch. 3 / MEMSYS '23 Tables 3.1-3.9)
# ==============================================================================
L1_SIZES = ["128B", "256B", "512B", "1KB", "2KB", "4KB", "8KB", "16KB"]

L1_MR = {
    "Ref":      [0.479, 0.387, 0.284, 0.179, 0.084, 0.000, 0.000, 0.000],  # Geomean: 0.227
    "Tab-RD":   [0.460, 0.355, 0.269, 0.191, 0.104, 0.000, 0.000, 0.000],  # Geomean: 0.261, 128B-2KB MAE: 0.020
    "STM":      [0.648, 0.575, 0.445, 0.287, 0.137, 0.000, 0.000, 0.000],  # Geomean: 0.391, 128B-2KB MAE: 0.136
    "HRD":      [0.561, 0.502, 0.430, 0.335, 0.198, 0.001, 0.000, 0.000],  # Geomean: 0.402, 128B-2KB MAE: 0.123
    "Tab-IC":   [0.738, 0.665, 0.553, 0.406, 0.236, 0.001, 0.001, 0.001],  # Geomean: 0.490, 128B-2KB MAE: 0.237
    "Tab-Base": [0.905, 0.825, 0.691, 0.502, 0.267, 0.000, 0.000, 0.000],  # Geomean: 0.566, 128B-2KB MAE: 0.355
}

SPEC17_SHORT = [
    "perlbench", "gcc", "bwaves", "mcf", "cactuBSSN", "lbm",
    "omnetpp", "xalancbmk", "deepsjeng", "imagick", "leela", "nab",
]
WKL_L1_MR = {
    "Ref":      [0.383, 0.265, 0.400, 0.283, 0.652, 0.576, 0.363, 0.336, 0.063, 0.198, 0.276, 0.464],
    "Tab-Base": [0.622, 0.831, 0.677, 0.756, 0.764, 0.706, 0.682, 0.710, 0.878, 0.582, 0.634, 0.777],
    "Tab-RD":   [0.331, 0.538, 0.715, 0.297, 0.803, 0.754, 0.343, 0.453, 0.879, 0.116, 0.310, 0.788],
    "Tab-IC":   [0.620, 0.457, 0.630, 0.450, 0.762, 0.699, 0.675, 0.570, 0.498, 0.475, 0.505, 0.684],
    "HRD":      [0.442, 0.462, 0.727, 0.385, 0.804, 0.665, 0.446, 0.488, 0.063, 0.530, 0.365, 0.830],
    "STM":      [0.565, 0.555, 0.617, 0.580, 0.749, 0.666, 0.598, 0.511, 0.061, 0.287, 0.561, 0.640],
}

L2_MR = {
    "Ref":      [0.000, 0.000, 0.000, 0.000, 0.000, 0.998, 1.000, 1.000],
    "Tab-Base": [0.000, 0.000, 0.000, 0.001, 0.001, 0.891, 1.000, 1.000],
    "Tab-RD":   [0.001, 0.001, 0.001, 0.001, 0.002, 0.949, 1.000, 1.000],
    "Tab-IC":   [0.000, 0.000, 0.000, 0.000, 0.001, 0.174, 0.190, 0.190],
    "HRD":      [0.000, 0.000, 0.000, 0.000, 0.000, 0.033, 0.999, 1.000],
    "STM":      [0.000, 0.000, 0.000, 0.000, 0.000, 1.000, 1.000, 1.000],
}

LAT_CFG = {
    "Ref":      [37.41, 36.89, 36.03, 33.44, 25.24, 2.14, 2.14, 2.14],  # Geomean: 11.93
    "Tab-Base": [38.78, 39.02, 39.40, 39.85, 39.33, 4.80, 4.77, 4.77],  # 128B-2KB MAE: 5.48
    "Tab-RD":   [38.95, 37.68, 36.64, 35.98, 33.34, 4.81, 4.80, 4.80],  # 128B-2KB MAE: 2.72
    "Tab-IC":   [29.66, 29.70, 29.23, 25.96, 17.34, 3.63, 3.62, 3.62],  # 128B-2KB MAE: 7.42
    "HRD":      [34.40, 34.03, 33.62, 33.21, 31.56, 2.41, 2.13, 2.13],  # 128B-2KB MAE: 2.97
    "STM":      [41.85, 40.65, 39.33, 37.62, 33.67, 2.49, 2.49, 2.49],  # 128B-2KB MAE: 4.82
}

# Cumulative 0-based RD_0 coverage (%) at RD_0 = [0, 1, 2, 4, 8, 16, 32, 64]
RD_COV_PCT = [
    [33.4, 41.4, 47.7, 56.3, 67.7, 79.4, 88.4, 95.3],   # perlbench
    [50.8, 59.0, 63.6, 70.5, 77.5, 84.5, 90.8, 97.0],   # gcc
    [4.8,  9.6,  17.8, 48.0, 63.4, 71.8, 79.0, 87.3],   # bwaves
    [28.2, 38.4, 44.7, 55.6, 70.5, 90.4, 95.4, 98.3],   # mcf
    [3.0,  6.0,  9.8,  21.3, 37.5, 57.7, 77.0, 91.6],   # cactuBSSN
    [4.1,  8.6,  17.6, 38.4, 59.7, 77.3, 87.4, 95.0],   # lbm
    [35.3, 48.2, 53.2, 61.4, 73.0, 82.4, 88.9, 96.1],   # omnetpp
    [45.9, 61.5, 64.1, 69.8, 73.4, 80.3, 85.5, 96.9],   # xalancbmk
    [100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0],  # deepsjeng
    [3.2,  50.6, 51.9, 62.7, 64.3, 77.7, 80.9, 88.6],   # imagick
    [35.4, 50.5, 55.6, 66.0, 73.8, 79.7, 89.9, 95.8],   # leela
    [2.3,  5.0,  12.9, 47.4, 60.5, 77.3, 87.2, 94.2],   # nab
]
RD_COV_MEAN = [round(sum(r[k] for r in RD_COV_PCT) / 12.0, 1) for k in range(8)]
RD_COV_MIN = [min(r[k] for r in RD_COV_PCT) for k in range(8)]
RD_COV_MAX = [max(r[k] for r in RD_COV_PCT) for k in range(8)]


# ==============================================================================
# TrueType Advance Width Table & SVG Primitives
# ==============================================================================
def _load_ttf_widths(ttf_path: str) -> tuple[int, dict[int, int], int]:
    data = Path(ttf_path).read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    tables: dict[str, tuple[int, int]] = {}
    for i in range(num_tables):
        off = 12 + i * 16
        tag = data[off : off + 4].decode("ascii", errors="ignore")
        t_off, t_len = struct.unpack(">II", data[off + 8 : off + 16])
        tables[tag] = (t_off, t_len)
    head_off, _ = tables["head"]
    upem = struct.unpack(">H", data[head_off + 18 : head_off + 20])[0]
    hhea_off, _ = tables["hhea"]
    num_hmetrics = struct.unpack(">H", data[hhea_off + 34 : hhea_off + 36])[0]
    maxp_off, _ = tables["maxp"]
    num_glyphs = struct.unpack(">H", data[maxp_off + 4 : maxp_off + 6])[0]
    hmtx_off, _ = tables["hmtx"]
    adv: list[int] = []
    for g in range(num_hmetrics):
        aw = struct.unpack(">H", data[hmtx_off + 4 * g : hmtx_off + 4 * g + 2])[0]
        adv.append(aw)
    last_aw = adv[-1] if adv else upem // 2
    while len(adv) < num_glyphs:
        adv.append(last_aw)
    cmap_off, _ = tables["cmap"]
    num_sub = struct.unpack(">H", data[cmap_off + 2 : cmap_off + 4])[0]
    sub_off = 0
    for i in range(num_sub):
        pid, eid, soff = struct.unpack(">HHI", data[cmap_off + 4 + 8 * i : cmap_off + 12 + 8 * i])
        if (pid, eid) in ((3, 1), (0, 3), (3, 10)):
            fmt = struct.unpack(">H", data[cmap_off + soff : cmap_off + soff + 2])[0]
            if fmt == 4:
                sub_off = cmap_off + soff
                break
    cmap: dict[int, int] = {}
    if sub_off:
        seg_cnt = struct.unpack(">H", data[sub_off + 6 : sub_off + 8])[0] // 2
        end_pos = sub_off + 14
        start_pos = end_pos + 2 + 2 * seg_cnt
        delta_pos = start_pos + 2 * seg_cnt
        range_pos = delta_pos + 2 * seg_cnt
        for s in range(seg_cnt):
            ec = struct.unpack(">H", data[end_pos + 2 * s : end_pos + 2 * s + 2])[0]
            sc = struct.unpack(">H", data[start_pos + 2 * s : start_pos + 2 * s + 2])[0]
            idelta = struct.unpack(">h", data[delta_pos + 2 * s : delta_pos + 2 * s + 2])[0]
            iro = struct.unpack(">H", data[range_pos + 2 * s : range_pos + 2 * s + 2])[0]
            if sc == 0xFFFF:
                break
            for cp in range(sc, ec + 1):
                if iro == 0:
                    gid = (cp + idelta) & 0xFFFF
                else:
                    idx_off = range_pos + 2 * s + iro + 2 * (cp - sc)
                    gid = struct.unpack(">H", data[idx_off : idx_off + 2])[0]
                    if gid != 0:
                        gid = (gid + idelta) & 0xFFFF
                if gid < len(adv):
                    cmap[cp] = adv[gid]
    return upem, cmap, int(upem * 0.56)


try:
    _TTF = {
        False: _load_ttf_widths("/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
        True: _load_ttf_widths("/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
    }
except Exception:
    _TTF = {}


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    if not _TTF:
        return len(s) * size * (0.59 if bold else 0.54)
    upem, cmap, fallback = _TTF[bold]
    wide_fb = int(upem * 0.96)
    total = sum(cmap.get(ord(ch), wide_fb if ord(ch) in (0x2190, 0x2192, 0x2194, 0x21D2, 0x21D4) else fallback) for ch in s)
    return total * size / upem * 1.02


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def svg_open() -> str:
    defs = []
    for c in ARROW_COLORS:
        cid = c[1:]
        defs.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="6.8" markerHeight="6.8" orient="auto-start-reverse">'
            f'<path d="M0,0.9 L9.5,5 L0,9.1 z" fill="{c}"/></marker>'
        )
    defs.append(
        f'<pattern id="hatchRed" width="12" height="12" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="12" height="12" fill="{PALE_RED}"/>'
        f'<line x1="0" y1="0" x2="0" y2="12" stroke="{CRIMSON}" stroke-width="2.4" stroke-opacity="0.35"/>'
        f'</pattern>'
    )
    defs.append(
        f'<pattern id="hatchTeal" width="10" height="10" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="10" height="10" fill="{PALE_TEAL}"/>'
        f'<line x1="0" y1="0" x2="0" y2="10" stroke="{TEAL}" stroke-width="2.2" stroke-opacity="0.45"/>'
        f'</pattern>'
    )
    defs.append(
        f'<pattern id="hatchSlate" width="10" height="10" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="10" height="10" fill="{GREY}"/>'
        f'<line x1="0" y1="0" x2="0" y2="10" stroke="{SLATE}" stroke-width="2.2" stroke-opacity="0.45"/>'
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


def veil(x, y, w, h, rx=10):
    """Strict past-panel fade veil (#FFFFFF @ fill-opacity=0.70 -> 0.30 contrast)."""
    return rect(x - 2, y - 2, w + 4, h + 4, fill=WHITE, stroke="none", sw=0, rx=rx, fop=FADE_OP)


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT:
        WARNINGS.append(f"font {size}px < {MIN_FONT}px: {s}")
    for bad in BANNED_SUBSTRINGS:
        if bad in s:
            WARNINGS.append(f"banned token '{bad}' in: {s}")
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
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{st}/>'


def badge(cx, cy, r, label, fill=NAVY, tc=WHITE, size=22):
    return circle(cx, cy, r, fill=fill, stroke="none", sw=0) + ctext(cx, cy, label, size=size, fill=tc, bold=True)


def icon_check(cx, cy, r=10.0, color=TEAL, sw=3.2):
    return path(f"M{cx - 0.65*r:.1f},{cy + 0.05*r:.1f} L{cx - 0.15*r:.1f},{cy + 0.58*r:.1f} L{cx + 0.72*r:.1f},{cy - 0.52*r:.1f}", color=color, sw=sw)


def icon_cross(cx, cy, r=8.0, color=CRIMSON, sw=3.2):
    return line(cx - r, cy - r, cx + r, cy + r, color=color, sw=sw) + line(cx - r, cy + r, cx + r, cy - r, color=color, sw=sw)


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
    subsize=22,
    subc=None,
    subbold=False,
    dash=None,
    pad=8,
):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)]
    lines = label.split("\n") if label else []
    subs = sub.split("\n") if sub else []
    lh = size * 1.15
    slh = subsize * 1.15
    tot = len(lines) * lh + (len(subs) * slh + (4 if lines and subs else 0))
    cy = y + h / 2 - tot / 2 + lh / 2
    for ln in lines:
        if tw(ln, size, bold) > w - pad:
            WARNINGS.append(f"overflow box w={w:.0f}: '{ln}' ({tw(ln, size, bold):.0f}px)")
        out.append(ctext(x + w / 2, cy, ln, size=size, fill=tc, bold=bold))
        cy += lh
    if subs:
        if lines:
            cy = cy - lh / 2 + slh / 2 + 4
        else:
            cy = y + h / 2 - (len(subs) * slh) / 2 + slh / 2
        for sln in subs:
            if tw(sln, subsize, subbold) > w - pad:
                WARNINGS.append(f"overflow sub w={w:.0f}: '{sln}' ({tw(sln, subsize, subbold):.0f}px)")
            out.append(ctext(x + w / 2, cy, sln, size=subsize, fill=subc or SLATE, bold=subbold))
            cy += slh
    return "".join(out)


def hdr_band(x, y, w, title, fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=25, num=None):
    out = [
        rect(x, y, w, 46, fill=fill, stroke="none", sw=0, rx=9),
        rect(x, y, 8, 46, fill=accent, stroke="none", sw=0, rx=3),
        line(x + 2, y + 46, x + w - 2, y + 46, color=accent, sw=2.6),
    ]
    if num is not None:
        out.append(badge(x + 28, y + 23, 15, str(num), fill=accent, tc=WHITE, size=22))
        tx = x + 52
        avail = w - 62
        if tw(title, size, True) > avail:
            WARNINGS.append(f"overflow hdr w={avail:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
        out.append(ctext(tx, y + 23, title, size=size, fill=tc, bold=True, anchor="start"))
    else:
        if tw(title, size, True) > w - 24:
            WARNINGS.append(f"overflow hdr w={w:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
        out.append(ctext(x + w / 2, y + 23, title, size=size, fill=tc, bold=True))
    return "".join(out)


def panel_card(x, y, w, h, title, fill=CARD, edge=CARD_EDGE, hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=25, num=None):
    return rect(x, y, w, h, fill=fill, stroke=edge, sw=1.8, rx=10) + hdr_band(
        x, y, w, title, fill=hfill, tc=htc, accent=accent, size=size, num=num
    )


def marker_shape(cx, cy, kind="o", r=6.5, fill=NAVY, stroke=WHITE, sw=1.6):
    if kind == "o":
        return circle(cx, cy, r, fill=fill, stroke=stroke, sw=sw)
    if kind == "s":
        return rect(cx - r * 0.9, cy - r * 0.9, r * 1.8, r * 1.8, fill=fill, stroke=stroke, sw=sw, rx=1.5)
    if kind == "^":
        pts = [(cx, cy - r * 1.15), (cx - r * 1.05, cy + r * 0.85), (cx + r * 1.05, cy + r * 0.85)]
        return poly(pts, fill=fill, stroke=stroke, sw=sw)
    if kind == "v":
        pts = [(cx, cy + r * 1.15), (cx - r * 1.05, cy - r * 0.85), (cx + r * 1.05, cy - r * 0.85)]
        return poly(pts, fill=fill, stroke=stroke, sw=sw)
    if kind == "D":
        pts = [(cx, cy - r * 1.15), (cx + r * 1.15, cy), (cx, cy + r * 1.15), (cx - r * 1.15, cy)]
        return poly(pts, fill=fill, stroke=stroke, sw=sw)
    if kind == "x":
        return icon_cross(cx, cy, r=r * 0.82, color=fill, sw=2.8)
    return circle(cx, cy, r, fill=fill, stroke=stroke, sw=sw)


def _polys_overlap(a: list[tuple[float, float]], b: list[tuple[float, float]], pad: float = 0.6) -> bool:
    for poly_pts in (a, b):
        for i in range(4):
            x1, y1 = poly_pts[i]
            x2, y2 = poly_pts[(i + 1) % 4]
            nx, ny = -(y2 - y1), (x2 - x1)
            ln = math.hypot(nx, ny)
            if ln < 1e-9:
                continue
            nx, ny = nx / ln, ny / ln
            pa = [px * nx + py * ny for px, py in a]
            pb = [px * nx + py * ny for px, py in b]
            if max(pa) + pad <= min(pb) or max(pb) + pad <= min(pa):
                return False
    return True


def _check_svg_text_overlaps(stem: str, body: str) -> None:
    boxes: list[tuple[list[tuple[float, float]], str]] = []
    pat = re.compile(r'<text\b([^>]*)>(.*?)</text>', re.DOTALL)
    for m in pat.finditer(body):
        attrs, raw_txt = m.group(1), html.unescape(m.group(2))
        mx = re.search(r'\bx="([^"]+)"', attrs)
        my = re.search(r'\by="([^"]+)"', attrs)
        ms = re.search(r'\bfont-size="([^"]+)"', attrs)
        ma = re.search(r'\btext-anchor="([^"]+)"', attrs)
        mrot = re.search(r'rotate\(([-\d.]+)', attrs)
        if not (mx and my and ms):
            continue
        x, y, sz = float(mx.group(1)), float(my.group(1)), float(ms.group(1))
        bold = 'font-weight="bold"' in attrs
        anchor = ma.group(1) if ma else "start"
        w_px = tw(raw_txt, sz, bold)
        if anchor == "middle":
            lx0, lx1 = -w_px / 2, w_px / 2
        elif anchor == "start":
            lx0, lx1 = 0.0, w_px
        else:
            lx0, lx1 = -w_px, 0.0
        ly0, ly1 = -0.72 * sz, 0.16 * sz
        quad = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
        if mrot:
            rad = math.radians(float(mrot.group(1)))
            ca, sa = math.cos(rad), math.sin(rad)
            pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in quad]
        else:
            pts = [(x + dx, y + dy) for dx, dy in quad]
        xs_p = [p[0] for p in pts]
        ys_p = [p[1] for p in pts]
        if min(xs_p) < 2 or max(xs_p) > W - 2 or min(ys_p) < 2 or max(ys_p) > H - 2:
            WARNINGS.append(f"[{stem}] canvas clip: '{raw_txt}'")
        for prev_pts, prev_s in boxes:
            if _polys_overlap(pts, prev_pts, pad=0.5):
                WARNINGS.append(f"[{stem}] text overlap '{raw_txt}' vs '{prev_s}'")
        boxes.append((pts, raw_txt))


def emit(stem: str, body: str) -> None:
    _check_svg_text_overlaps(stem, body)
    if STEPS_ONLY and (stem.endswith("_full") or stem.endswith("_results")):
        return
    svg_path = SVG_DIR / f"v4_tabrd_{stem}.svg"
    pdf_path = PDF_DIR / f"v4_tabrd_{stem}.pdf"
    png_prefix = PNG_DIR / f"v4_tabrd_{stem}"
    svg_path.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    pinfo = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    m_pg = re.search(r"^Pages:\s+(\d+)", pinfo, flags=re.MULTILINE)
    pages = int(m_pg.group(1)) if m_pg else -1
    if pages != 1:
        raise RuntimeError(f"{pdf_path.name} expected Pages=1, got {pages}")
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type 3 font detected in {pdf_path.name}")
    BUILT_STEMS.append(f"v4_tabrd_{stem}")
    print(f"Built {pdf_path.name} (Pages={pages}, Type3={type3})")


# ==============================================================================
# 1. Motivation 1/2 & 2/2 (p064-065) -> v4_tabrd_mot_step{1,2,full}.pdf
# ==============================================================================
def _mot_top() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            1552,
            372,
            "Proprietary Client-to-Architect IP Firewall: Why Memory Synthesis Is Needed",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    # Left Zone: Client Site (x=28..868, y=68..374)
    o.append(rect(28, 68, 840, 306, fill=GREY2, stroke=NAVY, sw=2.0, rx=9))
    o.append(rect(28, 68, 840, 36, fill=PALE_BLUE, stroke="none", sw=0, rx=8))
    o.append(ctext(448, 86, "PROPRIETARY CLIENT SITE (Code & Raw Trace Stay Local)", size=23, fill=NAVY, bold=True))

    # Client left pipeline: App -> Pin -> Private 10M Trace
    o.append(box(40, 114, 256, 68, "100B+ Inst App", sub="Proprietary Binary", fill=WHITE, stroke=NAVY, size=24, subsize=22, tc=NAVY))
    o.append(line(168, 182, 168, 200, color=NAVY, sw=2.8, head="end"))
    o.append(box(40, 200, 256, 70, "Intel Pin (10B Skip)", sub="Profiles 10M Mem Ops", fill=SOFT_BLUE, stroke=BLUE, size=23, subsize=22, tc=NAVY))
    o.append(line(168, 270, 168, 288, color=NAVY, sw=2.8, head="end"))
    o.append(box(40, 288, 256, 74, "Private 10M Trace", sub="(IC, Op, Addr, Size, PC)", fill=WHITE, stroke=NAVY, size=24, subsize=22, tc=INK))

    # Path A (Blocked): Execution Sampling (SimPoint)
    o.append(line(296, 148, 322, 148, color=CRIMSON, sw=2.8, dash="6,5", head="end"))
    o.append(
        box(
            324,
            114,
            530,
            68,
            "✗ Execution Sampling (SimPoint)",
            sub="Blocked: Needs Private Binary / Memory Image",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=24,
            subsize=22,
            tc=DRED,
            subc=CRIMSON,
            subbold=True,
        )
    )
    o.append(line(854, 148, 903, 148, color=CRIMSON, sw=3.2, head="end"))

    # Path B (Blocked): Raw 10M Trace Export
    o.append(path("M296,312 L310,312 L310,235 L322,235", color=CRIMSON, sw=2.8, dash="6,5", head="end"))
    o.append(
        box(
            324,
            200,
            530,
            70,
            "✗ Raw 10M Trace Export",
            sub="Leaks Virtual Addrs / PCs + 10× Slower Sweeps",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=24,
            subsize=22,
            tc=DRED,
            subc=CRIMSON,
            subbold=True,
        )
    )
    o.append(line(854, 235, 903, 235, color=CRIMSON, sw=3.2, head="end"))

    # Path C (Open): On-Premise Tab-RD Synthesizer
    o.append(line(296, 336, 322, 336, color=TEAL, sw=3.4, head="end"))
    o.append(
        box(
            324,
            286,
            530,
            78,
            "★ On-Premise Tab-RD Synthesizer",
            sub="GPT-2 + 64-Slot Stack → 1M Trace (10× Shorter)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.8,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )

    # Vertical IP & Confidentiality Boundary (x=917, clean 98px channel 868..966)
    o.append(line(917, 102, 917, 374, color=CRIMSON, sw=4.0, dash="10,7"))
    o.append(circle(917, 148, 13, fill=CRIMSON, stroke=WHITE, sw=2.0))
    o.append(icon_cross(917, 148, r=5.5, color=WHITE, sw=2.8))
    o.append(circle(917, 235, 13, fill=CRIMSON, stroke=WHITE, sw=2.0))
    o.append(icon_cross(917, 235, r=5.5, color=WHITE, sw=2.8))
    o.append(box(873, 68, 88, 34, "IP Wall", fill=CRIMSON, stroke="none", size=22, tc=WHITE, rx=6, pad=4))

    # Right Zone: Hardware Architect DSE Site (x=966..1558, y=68..374)
    o.append(rect(966, 68, 592, 306, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9, fop=0.45))
    o.append(rect(966, 68, 592, 36, fill=PALE_TEAL, stroke="none", sw=0, rx=8))
    o.append(ctext(1262, 86, "ARCHITECT DSE SITE (Unmodified gem5)", size=23, fill=DTEAL, bold=True))

    # Export arrow crossing firewall into 1M Synthetic Trace
    o.append(line(854, 325, 976, 325, color=TEAL, sw=4.4, head="end"))
    o.append(circle(917, 325, 13, fill=TEAL, stroke=WHITE, sw=2.0))
    o.append(icon_check(917, 325, r=6.5, color=WHITE, sw=2.8))

    o.append(
        box(
            978,
            278,
            258,
            86,
            "1M Synthetic Trace",
            sub="10× Shorter · 0 Raw IP",
            fill=WHITE,
            stroke=TEAL,
            sw=2.8,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    o.append(
        box(
            978,
            114,
            258,
            148,
            "Vendor Economics\n0s Vendor GPU Cost",
            sub="10× Faster / Config\nAcross N Sweeps",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.2,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=SLATE,
            subbold=True,
        )
    )

    # Fan-out into N Candidate Memory Configs in Unmodified gem5
    o.append(path("M1236,321 L1250,321 L1250,146 L1264,146", color=TEAL, sw=2.8, head="end"))
    o.append(path("M1236,321 L1250,321 L1250,235 L1264,235", color=TEAL, sw=2.8, head="end"))
    o.append(line(1236, 325, 1264, 325, color=TEAL, sw=2.8, head="end"))

    cfgs = [
        (114, "Config 1..8: L1D Sweep", "128B–16KB (2–256 Lines)", SOFT_BLUE, NAVY),
        (202, "Config 9..k: L2 / MSHR", "256KB L2 · Non-Blocking", WHITE, BLUE),
        (290, "Config N: DRAM Knobs", "96+ Unmodified Runs", PALE_TEAL, DTEAL),
    ]
    for cy, t1, t2, bg, col in cfgs:
        o.append(box(1266, cy, 282, 72, t1, sub=t2, fill=bg, stroke=col, size=23, subsize=22, tc=col, subc=INK))

    return "".join(o)


def _mot_bottom() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            396,
            1552,
            374,
            "Simulated Unmodified gem5 Memory-Hierarchy DSE Pipeline & Evaluated Metrics",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=25,
            num=2,
        )
    )

    # 1. TrafficGen / TraceCPU (x=28..208)
    o.append(
        box(
            28,
            456,
            182,
            240,
            "TrafficGen /\nTraceCPU",
            sub="Injects Packet:\n(tick, R/W,\nAddr, Size)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.5,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    o.append(line(210, 576, 232, 576, color=TEAL, sw=3.4, head="end"))

    # 2. Non-Blocking L1D Cache (x=234..694, y=456..696)
    o.append(rect(234, 456, 460, 240, fill=SOFT_BLUE, stroke=NAVY, sw=2.5, rx=10))
    o.append(ctext(464, 480, "Non-Blocking L1D (128B–16KB, 2-Way)", size=23, fill=NAVY, bold=True))

    # Tag/Set lookup box inside L1D
    o.append(box(246, 504, 152, 108, "2-Way Tag\n& 64B Data", sub="LRU Set", fill=WHITE, stroke=NAVY, size=23, subsize=22, tc=NAVY))
    # Green Hit return path
    o.append(box(246, 624, 152, 58, "Hit (~2 cyc)", sub="Fast Return", fill=PALE_TEAL, stroke=TEAL, size=23, subsize=22, tc=DTEAL, subc=DTEAL, subbold=True))
    o.append(line(322, 612, 322, 624, color=TEAL, sw=2.8, head="end"))

    # Miss -> 4 MSHRs + 8-Slot Write Buffer inside L1D
    o.append(line(398, 542, 424, 542, color=ORANGE, sw=3.0, head="end"))
    o.append(
        box(
            426,
            502,
            256,
            88,
            "Miss → 4 MSHRs",
            sub="4 64B fills (20 targets)",
            fill=PALE_AMBER,
            stroke=ORANGE,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
        )
    )
    o.append(line(398, 586, 412, 586, color=SLATE, sw=2.4))
    o.append(path("M412,586 L412,642 L424,642", color=SLATE, sw=2.4, head="end"))
    o.append(
        box(
            426,
            602,
            256,
            80,
            "8-Slot Write Buffer",
            sub="Drains dirty evictions",
            fill=WHITE,
            stroke=NAVY,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=SLATE,
        )
    )

    # Bottom callout strip explaining the scaled L1 sweep (x=28..694, y=706..758)
    o.append(
        box(
            28,
            706,
            666,
            52,
            "Scaled L1 Sweep: 2–256 lines (~4 KB trace working set)",
            fill=PALE_AMBER,
            stroke=AMBER,
            sw=2.2,
            size=23,
            tc=DORANGE,
        )
    )

    o.append(line(694, 576, 714, 576, color=NAVY, sw=3.2, head="end"))

    # 3. Coherent L2XBar (x=716..836)
    o.append(rect(716, 456, 120, 240, fill=GREY2, stroke=NAVY, sw=2.2, rx=9))
    o.append(ctext(776, 484, "Coherent", size=23, fill=NAVY, bold=True))
    o.append(ctext(776, 512, "L2XBar", size=23, fill=NAVY, bold=True))
    # Clean crossbar switch grid
    for gx in (744, 776, 808):
        o.append(line(gx, 536, gx, 642, color=NAVY, sw=2.2))
    for gy in (554, 589, 624):
        o.append(line(734, gy, 818, gy, color=BLUE, sw=2.2))
    for gx, gy in ((744, 554), (776, 589), (808, 624), (744, 624)):
        o.append(circle(gx, gy, 4.8, fill=TEAL, stroke=WHITE, sw=1.2))
    o.append(ctext(776, 672, "Switch", size=22, fill=SLATE, bold=True))

    o.append(line(836, 576, 856, 576, color=NAVY, sw=3.2, head="end"))

    # 4. Unified L2 (x=858..1032)
    o.append(
        box(
            858,
            456,
            174,
            240,
            "Unified L2\n256 KB",
            sub="8-Way · 64B\n20 MSHRs\n8 Write Bufs",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.3,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=INK,
        )
    )
    o.append(line(1032, 576, 1052, 576, color=NAVY, sw=3.2, head="end"))

    # 5. DRAMCtrl (x=1054..1232)
    o.append(rect(1054, 456, 178, 240, fill=GREY2, stroke=NAVY, sw=2.3, rx=9))
    o.append(ctext(1143, 482, "DRAMCtrl", size=24, fill=NAVY, bold=True))
    o.append(box(1066, 504, 154, 54, "Read Q: 32", fill=PALE_AMBER, stroke=ORANGE, size=23, tc=DORANGE))
    o.append(box(1066, 566, 154, 54, "Write Q: 64", fill=WHITE, stroke=SLATE, size=23, tc=INK))
    o.append(box(1066, 628, 154, 56, "FR-FCFS", sub="open-row 1st", fill=SOFT_TEAL, stroke=TEAL, size=22, subsize=22, tc=DTEAL, subc=INK))

    o.append(line(1232, 576, 1252, 576, color=NAVY, sw=3.2, head="end"))

    # 6. DDR3-1600 (x=1254..1414)
    o.append(rect(1254, 456, 160, 240, fill=SOFT_BLUE, stroke=NAVY, sw=2.3, rx=9))
    o.append(ctext(1334, 482, "DDR3-1600", size=24, fill=NAVY, bold=True))
    o.append(ctext(1334, 510, "8 Banks", size=23, fill=INK, bold=True))
    for bi in range(8):
        bx = 1265 + bi * 17.5
        o.append(rect(bx, 530, 14, 78, fill=WHITE, stroke=NAVY, sw=1.4, rx=2))
        o.append(rect(bx, 614, 14, 34, fill=PALE_TEAL, stroke=TEAL, sw=1.4, rx=2))
    o.append(ctext(1334, 672, "Row Buffers", size=22, fill=DTEAL, bold=True))

    # 7. Bottom-Right 2 Evaluated Metrics Strip (x=716..1558, y=706..758) + Right Output Card (x=1434..1558)
    o.append(line(1414, 576, 1434, 576, color=TEAL, sw=3.2, head="end"))
    o.append(
        box(
            1436,
            456,
            122,
            240,
            "2 DSE\nOutputs",
            sub="Miss &\nLatency",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.5,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    o.append(
        box(
            716,
            706,
            842,
            52,
            "2 Evaluated Metrics: (1) L1 / L2 Miss Ratio  ·  (2) Avg. Read Latency (μs)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            tc=DTEAL,
        )
    )
    return "".join(o)


def build_seq1_mot() -> None:
    top = _mot_top()
    bot = _mot_bottom()
    emit("mot_step1", top)
    emit("mot_step2", top + veil(18, 12, 1552, 372) + bot)
    emit("mot_full", top + bot)


# ==============================================================================
# 2. Five Coupled Fields & Prior Statistical Synthesis (p066-067)
# ==============================================================================
def _stat_top() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            1552,
            360,
            "Program Execution Jointly Couples All Five Trace Fields (Worked Request #4)",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    # Left: Two real instruction execution sites (x=34..566)
    o.append(
        box(
            34,
            76,
            530,
            116,
            "Row #9 · PC = 3126: mov [rdi], eax",
            sub="4B Store → (IC=21, Op=W, Addr=3712, Size=4B)",
            fill=SOFT_BLUE,
            stroke=BLUE,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=INK,
        )
    )
    o.append(line(299, 192, 299, 236, color=NAVY, sw=2.4, head="both"))
    o.append(box(138, 198, 322, 32, "Distinct PC → Distinct Tuple", fill=WHITE, stroke=BORDER, size=22, tc=NAVY, rx=6))
    o.append(
        box(
            34,
            238,
            530,
            118,
            "Row #4 · PC = 63: mov rdx, [rbx+24]",
            sub="8B Load → (IC=5, Op=R, Addr=3672 [Blk 57], 8B)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    o.append(line(564, 272, 602, 272, color=TEAL, sw=3.6, head="end"))

    # Right: 5-Column Coupled Tuple (x=606..1554, y=188..312) + Explicit Byte-to-Block Arithmetic Badge
    cols = [
        ("IC", "5", "Arrival Tick", 156, NAVY, WHITE),
        ("Op", "0 (Read)", "R(0) / W(1)", 172, DTEAL, SOFT_TEAL),
        ("Address", "3,672 (Blk 57)", "64B Line + Off", 254, DTEAL, PALE_TEAL),
        ("Size", "8B", "1 Digit: 1/2/4/8B", 206, DTEAL, SOFT_TEAL),
        ("PC", "63", "Inst Site", 160, NAVY, WHITE),
    ]
    cx = 606
    centers: list[float] = []
    for cname, cval, csub, cw, vcol, vbg in cols:
        centers.append(cx + cw / 2)
        o.append(box(cx, 188, cw, 42, cname, fill=NAVY, stroke=WHITE, sw=1.6, size=24, tc=WHITE, rx=4))
        o.append(box(cx, 230, cw, 46, cval, fill=vbg, stroke=TEAL, sw=2.0, size=24, tc=vcol, rx=0))
        o.append(box(cx, 276, cw, 36, csub, fill=GREY2, stroke=BORDER, sw=1.4, size=22, tc=SLATE, bold=False, rx=0))
        cx += cw

    # Draw all 4 Bezier arcs FIRST, then opaque label boxes ON TOP (zero line-through-text!)
    c_ic, c_op, c_ad, c_sz, c_pc = centers
    o.append(path(f"M{c_ic - 22:.1f},186 Q{(c_ic+c_pc)/2:.1f},32 {c_pc + 22:.1f},186", color=NAVY, sw=2.8, dash="8,5", head="both"))
    o.append(path(f"M{c_ad:.1f},186 Q{(c_ad+c_pc)/2:.1f},86 {c_pc - 14:.1f},186", color=TEAL, sw=3.0, head="both"))
    o.append(path(f"M{c_ic + 8:.1f},186 Q{(c_ic+c_op)/2:.1f},134 {c_op:.1f},186", color=NAVY, sw=2.8, head="both"))
    o.append(path(f"M{c_sz:.1f},186 Q{(c_sz+c_pc)/2:.1f},134 {c_pc - 32:.1f},186", color=TEAL, sw=2.8, head="both"))

    o.append(box((c_ic + c_pc) / 2 - 178, 62, 356, 32, "IC ↔ Op ↔ Address / PC Order", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))
    o.append(box((c_ad + c_pc) / 2 - 114, 102, 196, 32, "Address ↔ PC", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(box((c_ic + c_op) / 2 - 74, 142, 148, 32, "ΔIC ↔ Op", fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=6))
    o.append(box((c_sz + c_pc) / 2 - 74, 142, 152, 32, "Size ↔ PC", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6))

    # Explicit byte-to-block arithmetic badge inside Panel 1
    o.append(line(c_ad, 312, c_ad, 320, color=TEAL, sw=2.6))
    o.append(
        box(
            606,
            320,
            948,
            44,
            "3,672 = 57 × 64B + 24B → Block 57",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            tc=DTEAL,
            rx=6,
        )
    )

    return "".join(o)


def _stat_bottom() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            388,
            1552,
            382,
            "Prior Statistical Workload Synthesis Severely Decouples Trace Fields",
            hfill=SOFT_RED,
            htc=DRED,
            accent=CRIMSON,
            size=25,
            num=2,
        )
    )

    # Card 1: WEST '12 / STM '14 (x=30..524)
    o.append(rect(30, 446, 494, 312, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(rect(30, 446, 494, 42, fill=SOFT_BLUE, stroke="none", sw=0, rx=9))
    o.append(line(32, 488, 522, 488, color=NAVY, sw=2.2))
    o.append(ctext(277, 467, "WEST '12 / STM '14", size=24, fill=NAVY, bold=True))

    o.append(
        box(
            44,
            500,
            224,
            92,
            "WEST '12",
            sub="Per-set RD + write\nratio (0 strides)",
            fill=GREY2,
            stroke=NAVY,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=INK,
        )
    )
    o.append(
        box(
            286,
            500,
            224,
            92,
            "STM '14",
            sub="Global 80-stride hash\n+ random R/W coin",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
        )
    )
    o.append(line(277, 502, 277, 590, color=CRIMSON, sw=2.8, dash="6,5"))
    o.append(
        box(
            44,
            604,
            466,
            64,
            "Unlinked R/W Coin Flip",
            sub="STM never records PC (global strides)",
            fill=WHITE,
            stroke=CRIMSON,
            dash="6,4",
            size=23,
            subsize=22,
            tc=DRED,
            subc=SLATE,
        )
    )
    o.append(
        box(
            44,
            680,
            466,
            66,
            "✗ No PC, Size, or ΔIC Column",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=24,
            tc=DRED,
        )
    )

    # Card 2: HRD '17 (2-Level: 64B + 4KB) (x=544..1044)
    o.append(rect(544, 446, 500, 312, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(rect(544, 446, 500, 42, fill=SOFT_BLUE, stroke="none", sw=0, rx=9))
    o.append(line(546, 488, 1042, 488, color=BLUE, sw=2.2))
    o.append(ctext(794, 467, "HRD '17 (2-Level: 64B + 4KB)", size=24, fill=BLUE, bold=True))

    o.append(box(558, 500, 148, 86, "1. 64B RD", sub="Query 1st", fill=SOFT_TEAL, stroke=TEAL, size=23, subsize=22, tc=DTEAL))
    o.append(line(706, 543, 736, 543, color=BLUE, sw=2.8, head="end"))
    o.append(
        box(
            738,
            500,
            292,
            86,
            "2. 4KB Page RD",
            sub="Only on cold 64B miss",
            fill=SOFT_BLUE,
            stroke=BLUE,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=INK,
        )
    )
    o.append(
        box(
            558,
            596,
            472,
            68,
            "+ 3-State R/W Model (new/clean/dirty)",
            sub="Random 64B Line in 4KB Page",
            fill=WHITE,
            stroke=BLUE,
            size=22,
            subsize=22,
            tc=NAVY,
            subc=CRIMSON,
            subbold=True,
        )
    )
    o.append(
        box(
            558,
            680,
            472,
            66,
            "✗ 0 Stride · No PC, Size, or ΔIC",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=24,
            tc=DRED,
        )
    )

    # Card 3: Mocktails '20 (x=1064..1558)
    o.append(rect(1064, 446, 494, 312, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(rect(1064, 446, 494, 42, fill=SOFT_BLUE, stroke="none", sw=0, rx=9))
    o.append(line(1066, 488, 1556, 488, color=NAVY, sw=2.2))
    o.append(ctext(1311, 467, "Mocktails '20 (ISCA '20)", size=24, fill=NAVY, bold=True))

    o.append(box(1078, 498, 466, 46, "Spatial Tree Leaf → 4 Independent Chains", fill=GREY2, stroke=SLATE, size=22, tc=NAVY))

    chains = [("Δt", 1078, 94), ("Stride", 1196, 104), ("Op", 1324, 92), ("Size", 1440, 104)]
    for clbl, cx, cw in chains:
        o.append(line(cx + cw / 2, 544, cx + cw / 2, 566, color=NAVY, sw=2.2, head="end"))
        o.append(box(cx, 568, cw, 56, clbl, fill=SOFT_BLUE, stroke=BLUE, size=23, tc=NAVY))
    for xsep in (1184, 1312, 1428):
        o.append(icon_cross(xsep, 596, r=5.5, color=CRIMSON, sw=2.8))

    o.append(ctext(1311, 650, "4 Unlinked Chains, No Stack", size=23, fill=CRIMSON, bold=True))
    o.append(
        box(
            1078,
            680,
            466,
            66,
            "✗ No PC · No Reuse-Distance Stack",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=24,
            tc=DRED,
        )
    )

    return "".join(o)


def build_seq2_stat() -> None:
    top = _stat_top()
    bot = _stat_bottom()
    emit("stat_step1", top)
    emit("stat_step2", top + veil(18, 12, 1552, 360) + bot)
    emit("stat_full", top + bot)


# ==============================================================================
# 3. Trace as a Table & GPT-2 Digit-by-Digit (p068-069) -> v4_tabrd_table_*
# ==============================================================================
def _table_left() -> str:
    o: list[str] = []
    # Panel 1: Ordered 5-Column Trace Table (x=18..510, y=12..770)
    o.append(panel_card(18, 12, 492, 758, "Ordered 5-Column Trace", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=25, num=1))

    # Execution order arrow
    o.append(line(44, 136, 44, 718, color=TEAL, sw=3.2, head="end"))
    o.append(text(35, 428, "Execution Order", size=22, fill=DTEAL, bold=True, rot=-90))

    tx = 64
    col_w = [50, 62, 62, 112, 74, 72]
    hdrs = ["#", "IC", "Op", "Addr", "Size", "PC"]
    rows = [
        ("1", "1", "R", "3672", "8B", "1726", WHITE, False),
        ("2", "2", "R", "2138", "1B", "53", GREY2, False),
        ("3", "3", "R", "3712", "8B", "58", WHITE, False),
        ("4", "5", "R", "3672", "8B", "63", PALE_TEAL, True),
    ]
    cx = tx
    for h_lbl, cw in zip(hdrs, col_w):
        o.append(box(cx, 78, cw, 52, h_lbl, fill=NAVY, stroke=WHITE, sw=1.4, size=23, tc=WHITE, rx=0))
        cx += cw

    ry = 130
    for r_id, r_ic, r_op, r_ad, r_sz, r_pc, r_bg, is_hl in rows:
        vals = [r_id, r_ic, r_op, r_ad, r_sz, r_pc]
        cx = tx
        for j, (v, cw) in enumerate(zip(vals, col_w)):
            tc = DTEAL if is_hl else (NAVY if j == 2 else INK)
            o.append(box(cx, ry, cw, 92, v, fill=r_bg, stroke=TEAL if is_hl else BORDER, sw=2.4 if is_hl else 1.4, size=23, tc=tc, bold=(is_hl or j in (0, 2, 3)), rx=0))
            cx += cw
        if is_hl:
            o.append(rect(tx, ry, sum(col_w), 92, fill="none", stroke=TEAL, sw=3.0, rx=0))
        ry += 92

    o.append(box(tx, ry, sum(col_w), 62, "... Requests 5..8 ...", fill=GREY2, stroke=BORDER, sw=1.4, size=22, tc=MUTED, rx=0))
    ry += 62
    vals9 = ["9", "21", "W", "3712", "4B", "3126"]
    cx = tx
    for j, (v, cw) in enumerate(zip(vals9, col_w)):
        o.append(box(cx, ry, cw, 92, v, fill=WHITE, stroke=BORDER, sw=1.4, size=23, tc=NAVY if j == 2 else INK, bold=(j in (0, 2, 3)), rx=0))
        cx += cw

    o.append(box(tx, 668, sum(col_w), 82, "Scalar Size ∈ {1, 2, 4, 8}B", sub="1 Digit Token per Row", fill=SOFT_BLUE, stroke=NAVY, size=23, subsize=22, tc=NAVY))

    # Panel 2: Continuous GAN / VAE Blur (x=526..1034, y=12..770)
    o.append(panel_card(526, 12, 508, 758, "Continuous GAN / VAE Blur", hfill=SOFT_RED, htc=DRED, accent=CRIMSON, size=25, num=2))

    gx0, gx1 = 556.0, 1006.0
    gy0, gy1 = 626.0, 118.0  # y=0 at 626

    def gx(a: float) -> float:
        return gx0 + (a - 3632.0) / 160.0 * (gx1 - gx0)

    b56_e = gx(3648)
    b57_e = gx(3712)
    b58_e = gx(3776)

    o.append(rect(gx0, gy1, b56_e - gx0, gy0 - gy1, fill=SOFT_RED, stroke="none", sw=0, rx=0))
    o.append(rect(b56_e, gy1, b57_e - b56_e, gy0 - gy1, fill=SOFT_TEAL, stroke="none", sw=0, rx=0))
    o.append(rect(b57_e, gy1, b58_e - b57_e, gy0 - gy1, fill=SOFT_BLUE, stroke="none", sw=0, rx=0))
    o.append(rect(b58_e, gy1, gx1 - b58_e, gy0 - gy1, fill=SOFT_RED, stroke="none", sw=0, rx=0))

    o.append(ctext((b56_e + b57_e) / 2, 152, "Block 57", size=24, fill=DTEAL, bold=True))
    o.append(ctext((b56_e + b57_e) / 2, 184, "[3648..3711]", size=22, fill=DTEAL, bold=True))
    o.append(ctext((b57_e + b58_e) / 2, 152, "Block 58", size=24, fill=NAVY, bold=True))
    o.append(ctext((b57_e + b58_e) / 2, 184, "[3712..3775]", size=22, fill=NAVY, bold=True))

    # Smooth bimodal Gaussian curve spilling over 3712
    pts_all = []
    pts_spill = [(b57_e, gy0)]
    pts_in = [(b56_e, gy0)]
    for i in range(91):
        a = 3632.0 + i * (160.0 / 90.0)
        v = 0.72 * math.exp(-((a - 3672.0) / 24.0) ** 2) + 0.42 * math.exp(-((a - 3718.0) / 22.0) ** 2)
        px = gx(a)
        py = gy0 - v * 410.0
        pts_all.append((px, py))
        if 3648.0 <= a <= 3712.0:
            pts_in.append((px, py))
        if a >= 3712.0:
            pts_spill.append((px, py))
    pts_in.append((b57_e, gy0))
    pts_spill.append((gx1, gy0))

    o.append(poly(pts_in, fill=PALE_TEAL, stroke="none", sw=0, fop=0.85))
    o.append(poly(pts_spill, fill=PALE_RED, stroke="none", sw=0, fop=0.85))

    for bx in (b56_e, b57_e, b58_e):
        o.append(line(bx, gy1, bx, gy0, color=CRIMSON, sw=2.6, dash="8,6"))

    # True spikes at 3672 and 3712
    o.append(line(gx(3672), gy0, gx(3672), 268, color=NAVY, sw=3.2, head="end"))
    o.append(box(gx(3672) - 42, 224, 84, 36, "3672", fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=5))

    d_curve = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts_all)
    o.append(path(d_curve, color=CRIMSON, sw=4.0))
    o.append(box(816, 420, 174, 62, "Line Spill", sub="Wrong Block", fill=WHITE, stroke=CRIMSON, size=23, subsize=22, tc=DRED))

    o.append(line(gx0, gy1, gx0, gy0, color=INK, sw=2.4))
    o.append(line(gx0, gy0, gx1, gy0, color=INK, sw=2.4))
    for tv, tcol in ((3648, SLATE), (3672, NAVY), (3712, CRIMSON), (3776, SLATE)):
        txp = gx(tv)
        o.append(line(txp, gy0, txp, gy0 + 10, color=INK, sw=2.2))
        o.append(ctext(txp, gy0 + 28, str(tv), size=22, fill=tcol, bold=True))
    o.append(ctext((gx0 + gx1) / 2, 700, "Continuous Sampled Address Â", size=24, fill=INK, bold=True))
    o.append(ctext((gx0 + gx1) / 2, 736, "(Blurs Discrete 64B Boundaries)", size=22, fill=CRIMSON, bold=True))

    return "".join(o)


def _table_right() -> str:
    o: list[str] = []
    # Panel 3: REaLTabFormer (GPT-2) (x=1050..1570, y=12..770)
    o.append(panel_card(1050, 12, 520, 758, "REaLTabFormer (GPT-2)", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=25, num=3))

    # 1. Top box: [BOS] -> 21 Coupled Row Tokens -> [EOS] + Intra-Row Coupling Goal
    o.append(rect(1064, 72, 492, 224, fill=WHITE, stroke=TEAL, sw=2.2, rx=9))
    o.append(ctext(1310, 104, "[BOS] → 21 Coupled Row Tokens → [EOS]", size=22, fill=NAVY, bold=True))

    toks = [
        ("BOS", 66, GREY2, SLATE, INK),
        ("Op", 62, SOFT_TEAL, TEAL, DTEAL),
        ("Addr Digits", 136, SOFT_BLUE, BLUE, NAVY),
        ("Size", 68, SOFT_TEAL, TEAL, DTEAL),
        ("PC", 62, SOFT_BLUE, BLUE, NAVY),
        ("EOS", 66, GREY2, SLATE, INK),
    ]
    tx = 1072
    for tlbl, tw_box, bg, st, tc in toks:
        o.append(box(tx, 132, tw_box, 52, tlbl, fill=bg, stroke=st, sw=1.8, size=22, tc=tc, rx=5, pad=4))
        tx += tw_box + 3
    o.append(
        box(
            1076,
            198,
            468,
            84,
            "Goal: Learn Intra-Row",
            sub="(Op, Addr, Size, PC) Coupling",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.2,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )

    o.append(line(1310, 296, 1310, 326, color=TEAL, sw=3.2, head="end"))

    # 2. Middle: Lower-Triangular Causal Mask + Causal GPT-2
    mx0, my0, mstep = 1072, 338, 16.0
    for r in range(9):
        for c in range(9):
            fill_c = PALE_TEAL if c <= r else GREY2
            st_c = TEAL if c <= r else BORDER
            o.append(rect(mx0 + c * mstep, my0 + r * mstep, mstep, mstep, fill=fill_c, stroke=st_c, sw=1.0, rx=0))
    o.append(rect(mx0, my0, 9 * mstep, 9 * mstep, fill="none", stroke=NAVY, sw=2.0, rx=0))
    o.append(ctext(mx0 + 4.5 * mstep, 504, "Causal Mask", size=22, fill=NAVY, bold=True))

    o.append(line(mx0 + 9 * mstep + 6, 410, 1244, 410, color=TEAL, sw=2.8, head="end"))
    o.append(
        box(
            1246,
            332,
            310,
            176,
            "Causal GPT-2\n6 Layers · 12 Heads",
            sub="Joint Intra-Row\nP(Op, Addr, Size, PC)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )

    o.append(line(1401, 508, 1401, 538, color=TEAL, sw=3.2, head="end"))

    # 3. Bottom: Categorical Digit Softmax (10^2 place)
    o.append(rect(1064, 540, 492, 216, fill=WHITE, stroke=TEAL, sw=2.2, rx=9))
    o.append(ctext(1310, 568, "Categorical Softmax (10² Digit of 3,672)", size=23, fill=NAVY, bold=True))

    bars = [
        ("0", 14, BORDER),
        ("1", 10, BORDER),
        ("2", 16, BORDER),
        ("3", 22, PALE_BLUE),
        ("4", 14, BORDER),
        ("5", 26, PALE_BLUE),
        ("6", 104, TEAL),
        ("7", 36, ORANGE),
        ("8", 30, CRIMSON),
        ("9", 12, BORDER),
    ]
    by0 = 706
    for idx, (dlbl, bh, bcol) in enumerate(bars):
        bx = 1084 + idx * 45.5
        o.append(rect(bx, by0 - bh, 32, bh, fill=bcol, stroke="none", sw=0, rx=3))
        o.append(ctext(bx + 16, 732, dlbl, size=22, fill=INK, bold=True))
    o.append(line(1076, by0, 1544, by0, color=INK, sw=2.0))
    o.append(ctext(1396, 608, "'6' Peak", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(ctext(1418, 646, "'7'/'8' Tail", size=22, fill=CRIMSON, bold=True, anchor="start"))

    return "".join(o)


def build_seq3_table() -> None:
    left = _table_left()
    right = _table_right()
    emit("table_step1", left)
    emit("table_step2", left + veil(18, 12, 1020, 758) + right)
    emit("table_full", left + right)


# ==============================================================================
# 4. Timing vs. Hits (p070-071) -> v4_tabrd_timing_step{1,2,full}.pdf
# ==============================================================================
def _timing_left() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            764,
            758,
            "Request Arrival Spacing → Queueing Latency",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    # Top burst timeline (y=72..276)
    o.append(rect(32, 72, 736, 204, fill=GREY2, stroke=BORDER, sw=1.8, rx=9))
    o.append(ctext(48, 100, "Dense Request Bursts (ΔIC = 1–4 Insts)", size=24, fill=NAVY, bold=True, anchor="start"))
    o.append(circle(556, 100, 7, fill=NAVY, stroke="none", sw=0))
    o.append(ctext(570, 100, "Read", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(circle(658, 100, 7, fill=ORANGE, stroke="none", sw=0))
    o.append(ctext(672, 100, "Write", size=22, fill=DORANGE, bold=True, anchor="start"))

    ay = 222
    o.append(line(52, ay, 744, ay, color=INK, sw=2.6, head="end"))
    spikes = [
        (84, NAVY, 142, "#1"),
        (132, NAVY, 154, "#2"),
        (180, NAVY, 138, "#3"),
        (240, TEAL, 166, "#4(Hit)"),
        (308, CRIMSON, 132, "#5(IC=6)"),
        (500, ORANGE, 156, "#6"),
        (560, ORANGE, 144, "#7"),
        (638, NAVY, 152, "#8"),
        (690, ORANGE, 160, "#9"),
    ]
    for sx, scol, sy, slbl in spikes:
        o.append(line(sx, ay, sx, sy, color=scol, sw=3.2))
        o.append(circle(sx, sy, 6.5, fill=scol, stroke=WHITE, sw=1.4))
    o.append(ctext(200, 252, "Burst: Req #1..#5 (IC = 1..6)", size=23, fill=NAVY, bold=True))
    o.append(ctext(600, 252, "Next Burst (IC = 10..21)", size=22, fill=SLATE, bold=True))

    o.append(line(196, 276, 196, 314, color=NAVY, sw=3.6, head="end"))

    # Bottom-Left: 4 MSHRs (x=32..372, y=318..754)
    o.append(rect(32, 318, 340, 436, fill=SOFT_BLUE, stroke=NAVY, sw=2.2, rx=10))
    o.append(ctext(202, 350, "L1D Miss Buffers (4 MSHRs)", size=24, fill=NAVY, bold=True))

    mshrs = [
        (382, "Slot 0: Block 57 (Req #1)", PALE_AMBER, ORANGE, INK),
        (468, "Slot 1: Block 33 (Req #2)", PALE_AMBER, ORANGE, INK),
        (554, "Slot 2: Block 58 (Req #3)", PALE_AMBER, ORANGE, INK),
        (640, "Slot 3: Blk 60 (Req #5, IC=6)", SOFT_RED, CRIMSON, DRED),
    ]
    for my, mlbl, mbg, mst, mtc in mshrs:
        o.append(box(46, my, 312, 70, mlbl, fill=mbg, stroke=mst, sw=2.2, size=22, tc=mtc))
    o.append(ctext(202, 732, "4th Miss Fills MSHRs → Stall", size=22, fill=DRED, bold=True))

    o.append(line(372, 536, 404, 536, color=NAVY, sw=3.6, head="end"))

    # Bottom-Right: Unified DRAM Read Queue (32) -> 8 DDR3 Banks (x=408..768, y=318..754)
    o.append(rect(408, 318, 360, 436, fill=SOFT_BLUE, stroke=NAVY, sw=2.2, rx=10))
    o.append(ctext(588, 350, "Unified DRAM Read Q (32)", size=24, fill=NAVY, bold=True))

    # Unified 32-entry queue bar
    o.append(rect(424, 374, 328, 66, fill=WHITE, stroke=NAVY, sw=2.0, rx=7))
    for qi in range(12):
        qx = 432 + qi * 26.2
        is_conf = qi in (2, 6, 9)
        o.append(
            rect(
                qx,
                383,
                22,
                48,
                fill=PALE_RED if is_conf else PALE_AMBER,
                stroke=CRIMSON if is_conf else ORANGE,
                sw=1.6,
                rx=3,
            )
        )
    o.append(
        box(
            424,
            448,
            328,
            56,
            "Open-Row First Scheduler",
            sub="(8 Banks)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.0,
            size=22,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
            rx=6,
        )
    )
    o.append(line(588, 504, 588, 522, color=NAVY, sw=2.8, head="end"))

    # 8 DDR3 Banks (B0..B7) consistent with p065!
    o.append(rect(424, 524, 328, 166, fill=WHITE, stroke=NAVY, sw=1.8, rx=8))
    o.append(ctext(588, 550, "DDR3-1600: 8 Banks (B0..B7)", size=23, fill=NAVY, bold=True))
    for bi in range(8):
        bx = 435 + bi * 39.0
        is_hot = bi in (1, 5)
        o.append(
            box(
                bx,
                572,
                34,
                72,
                f"B{bi}",
                fill=PALE_RED if is_hot else PALE_TEAL,
                stroke=CRIMSON if is_hot else TEAL,
                size=22,
                tc=DRED if is_hot else DTEAL,
                rx=4,
                pad=2,
            )
        )
        o.append(rect(bx, 648, 34, 26, fill=PALE_AMBER if is_hot else SOFT_TEAL, stroke=ORANGE if is_hot else TEAL, sw=1.4, rx=3))

    o.append(rect(426, 706, 22, 22, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=3))
    o.append(ctext(456, 717, "Row Hit", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(rect(574, 706, 22, 22, fill=PALE_RED, stroke=CRIMSON, sw=1.8, rx=3))
    o.append(ctext(604, 717, "Row Conflict", size=22, fill=DRED, bold=True, anchor="start"))

    return "".join(o)


def _timing_right() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            806,
            12,
            764,
            758,
            "64-Byte Cache-Line Reuse → Cache Hit Ratio",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=25,
            num=2,
        )
    )

    # Top: 64-Byte Block Identity (y=72..276)
    o.append(rect(820, 72, 736, 204, fill=SOFT_TEAL, stroke=TEAL, sw=2.0, rx=9))
    o.append(ctext(838, 102, "64-Byte Block Identity: B = ⌊Address / 64⌋", size=24, fill=NAVY, bold=True, anchor="start"))

    o.append(box(836, 124, 464, 58, "[47:6] 42-Bit Block ID = 57", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=24, tc=DTEAL))
    o.append(box(1304, 124, 236, 58, "[5:0] Offset = 24", fill=WHITE, stroke=NAVY, sw=2.0, size=23, tc=NAVY))

    o.append(box(836, 198, 190, 58, "Addr = 3,672", fill=WHITE, stroke=NAVY, size=23, tc=NAVY))
    o.append(line(1026, 227, 1054, 227, color=TEAL, sw=3.0, head="end"))
    o.append(box(1056, 198, 280, 58, "Block 57 [3648..3711]", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL))
    o.append(line(1336, 227, 1364, 227, color=TEAL, sw=3.0, head="end"))
    o.append(box(1366, 198, 174, 58, "Warm Hit", fill=WHITE, stroke=TEAL, sw=2.4, size=24, tc=DTEAL))

    o.append(line(1188, 276, 1188, 314, color=TEAL, sw=3.6, head="end"))

    # Bottom: Block Residency Timeline for Example Cache C = 4 Lines (256 B) across t=1..9!
    o.append(rect(820, 318, 736, 436, fill=WHITE, stroke=TEAL, sw=2.2, rx=10))
    o.append(ctext(836, 350, "Example Cache C = 4 Lines (256 B) Across t = 1..9", size=24, fill=NAVY, bold=True, anchor="start"))

    o.append(circle(1372, 390, 8, fill=NAVY, stroke="none", sw=0))
    o.append(ctext(1386, 390, "Cold", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(circle(1468, 390, 8, fill=TEAL, stroke="none", sw=0))
    o.append(ctext(1482, 390, "Hit", size=22, fill=DTEAL, bold=True, anchor="start"))

    # Exact 9 request columns t=1..9
    tx_map = {k: 970 + (k - 1) * 68.0 for k in range(1, 10)}
    y_b57, y_b58, y_b33 = 452, 548, 644
    axis_y = 706

    for k, txp in tx_map.items():
        o.append(line(txp, y_b57 - 16, txp, axis_y, color=BORDER, sw=1.6, dash="5,5"))

    # Row 1: Block 57 (Cold t=1, Hit t=4 [RD=3 <= 4], stays in Slots 1..4 through t=9!)
    o.append(ctext(836, y_b57, "Block 57", size=24, fill=DTEAL, bold=True, anchor="start"))
    o.append(rect(tx_map[1], y_b57 - 15, tx_map[9] - tx_map[1] + 18, 30, fill=PALE_TEAL, stroke="none", sw=0, rx=5))
    o.append(line(tx_map[1], y_b57, tx_map[9] + 18, y_b57, color=TEAL, sw=3.2))
    o.append(circle(tx_map[1], y_b57, 9, fill=NAVY, stroke=WHITE, sw=1.8))
    o.append(circle(tx_map[4], y_b57, 10, fill=TEAL, stroke=WHITE, sw=1.8))
    o.append(box(tx_map[4] + 14, y_b57 - 44, 248, 34, "Hit @ t=4 (RD=3 ≤ 4)", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6))

    # Row 2: Block 58 (Cold t=3, Hit t=8 [RD=4 <= 4] & Hit t=9 [RD=1 <= 4])
    o.append(ctext(836, y_b58, "Block 58", size=24, fill=DTEAL, bold=True, anchor="start"))
    o.append(rect(tx_map[3], y_b58 - 15, tx_map[9] - tx_map[3] + 18, 30, fill=PALE_TEAL, stroke="none", sw=0, rx=5))
    o.append(line(tx_map[3], y_b58, tx_map[9] + 18, y_b58, color=TEAL, sw=3.2))
    o.append(circle(tx_map[3], y_b58, 9, fill=NAVY, stroke=WHITE, sw=1.8))
    o.append(circle(tx_map[8], y_b58, 10, fill=TEAL, stroke=WHITE, sw=1.8))
    o.append(circle(tx_map[9], y_b58, 10, fill=TEAL, stroke=WHITE, sw=1.8))
    o.append(box(tx_map[6] - 26, y_b58 - 44, 272, 34, "Hits @ t=8 (RD=4) & t=9", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6))

    # Row 3: Block 33 (Cold t=2, evicted at t=6 when 4 newer blocks {2,60,57,58} occupy Slots 1..4!)
    o.append(ctext(836, y_b33, "Block 33", size=24, fill=NAVY, bold=True, anchor="start"))
    o.append(rect(tx_map[2], y_b33 - 15, tx_map[6] - tx_map[2], 30, fill=PALE_BLUE, stroke="none", sw=0, rx=5))
    o.append(line(tx_map[2], y_b33, tx_map[6], y_b33, color=BLUE, sw=3.0))
    o.append(line(tx_map[6], y_b33, tx_map[9], y_b33, color=CRIMSON, sw=2.2, dash="6,5"))
    o.append(circle(tx_map[2], y_b33, 9, fill=NAVY, stroke=WHITE, sw=1.8))
    o.append(icon_cross(tx_map[6], y_b33, r=8.5, color=CRIMSON, sw=3.4))
    o.append(box(tx_map[6] + 14, y_b33 - 18, 224, 36, "Evicted (Slot 5 > 4)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6))

    # Time axis
    o.append(line(950, axis_y, 1540, axis_y, color=INK, sw=2.4, head="end"))
    for k, txp in tx_map.items():
        o.append(line(txp, axis_y, txp, axis_y + 9, color=INK, sw=2.2))
        tcol = DTEAL if k in (4, 7, 8, 9) else (CRIMSON if k == 6 else INK)
        o.append(ctext(txp, axis_y + 28, f"t={k}", size=22, fill=tcol, bold=(k in (4, 6, 8, 9))))

    return "".join(o)


def build_seq4_timing() -> None:
    left = _timing_left()
    right = _timing_right()
    emit("timing_step1", left)
    emit("timing_step2", left + veil(18, 12, 764, 758) + right)
    emit("timing_full", left + right)


# ==============================================================================
# 5. Predicting Raw IC (p072-073) -> v4_tabrd_rawic_step{1,2,full}.pdf
# ==============================================================================
def _rawic_left() -> str:
    o: list[str] = []
    # Top-Left: Tab-IC 27-Token Row (x=18..966, y=12..294)
    o.append(panel_card(18, 12, 948, 282, "Tab-IC 27-Token Row (Request #4 · Size = 1 Digit)", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=25, num=1))

    # Token layout across x=32..952: BOS(1) + IC(8) + Op(1) + Addr(11) + Size(1) + PC(4) + EOS(1) = 27 tokens!
    o.append(ctext(196, 86, "IC (8 digits)", size=23, fill=CRIMSON, bold=True))
    o.append(ctext(352, 86, "Op", size=23, fill=DTEAL, bold=True))
    o.append(ctext(550, 86, "Address (11 digits)", size=23, fill=NAVY, bold=True))
    o.append(ctext(758, 86, "Size", size=23, fill=DTEAL, bold=True))
    o.append(ctext(838, 86, "PC (4)", size=23, fill=NAVY, bold=True))

    ty, th = 104, 62
    o.append(box(32, ty, 60, th, "BOS", fill=WHITE, stroke=SLATE, size=22, tc=INK, rx=6, pad=4))

    # 8 IC digits: [00000005] (x=98..322, w=224 -> 28px/digit)
    o.append(rect(98, ty, 224, th, fill=SOFT_AMBER, stroke=CRIMSON, sw=2.4, rx=6))
    for i, d in enumerate("00000005"):
        if i > 0:
            o.append(line(98 + i * 28, ty, 98 + i * 28, ty + th, color=ORANGE, sw=1.2))
        o.append(ctext(98 + (i + 0.5) * 28, ty + th / 2, d, size=23, fill=CRIMSON if d == "5" else MUTED, bold=True))

    # 1 Op token: [0] (x=328..376)
    o.append(box(328, ty, 48, th, "R", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=6))

    # 11 Addr digits: [00000003672] (x=382..712, w=330 -> 30px/digit)
    o.append(rect(382, ty, 330, th, fill=SOFT_BLUE, stroke=BLUE, sw=2.0, rx=6))
    for i, d in enumerate("00000003672"):
        if i > 0:
            o.append(line(382 + i * 30, ty, 382 + i * 30, ty + th, color=BLUE, sw=1.1, op=0.55))
        o.append(ctext(382 + (i + 0.5) * 30, ty + th / 2, d, size=23, fill=NAVY if i >= 7 else MUTED, bold=True))

    # 1 Size digit: [8] (x=718..768) -- 1 DIGIT!
    o.append(box(718, ty, 50, th, "8", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=6))

    # 4 PC digits: [0063] (x=774..894, w=120 -> 30px/digit)
    o.append(rect(774, ty, 120, th, fill=SOFT_BLUE, stroke=BLUE, sw=2.0, rx=6))
    for i, d in enumerate("0063"):
        if i > 0:
            o.append(line(774 + i * 30, ty, 774 + i * 30, ty + th, color=BLUE, sw=1.1, op=0.55))
        o.append(ctext(774 + (i + 0.5) * 30, ty + th / 2, d, size=23, fill=NAVY if i >= 2 else MUTED, bold=True))

    # EOS (x=900..956)
    o.append(box(900, ty, 56, th, "EOS", fill=WHITE, stroke=SLATE, size=22, tc=INK, rx=6, pad=2))

    # Two causal consequence boxes
    o.append(
        box(
            32,
            190,
            454,
            84,
            "8 / 27 Tokens (30%) → Dilutes Attention",
            sub="Monotonic unbounded IC (1 → 10⁷+)",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.2,
            size=23,
            subsize=22,
            tc=DRED,
            subc=SLATE,
        )
    )
    o.append(line(486, 232, 514, 232, color=CRIMSON, sw=3.2, head="end"))
    o.append(
        box(
            516,
            190,
            436,
            84,
            "Stretched ΔIC → Drains Queues",
            sub="10× shorter trace spans 10× wider gaps",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            sw=2.2,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
        )
    )

    # Bottom-Left: Queue Depth Waveforms (x=18..966, y=310..770)
    o.append(panel_card(18, 310, 948, 460, "Stretched ΔIC Gaps Drain MSHRs & DRAM Queues (Q = 0)", hfill=SOFT_AMBER, htc=DORANGE, accent=ORANGE, size=25, num=2))

    # Track A: 10M Reference (Q(t) > 0) (y=368..556)
    o.append(rect(32, 368, 920, 188, fill=SOFT_BLUE, stroke=NAVY, sw=1.8, rx=9))
    o.append(ctext(48, 424, "10M Reference", size=24, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(48, 472, "Q(t) > 0", size=24, fill=NAVY, bold=True, anchor="start"))

    o.append(rect(438, 380, 26, 16, fill=PALE_AMBER, stroke=ORANGE, sw=1.6, rx=2))
    o.append(ctext(470, 388, "Queue Wait", size=22, fill=DORANGE, bold=True, anchor="start"))
    o.append(rect(608, 380, 26, 16, fill=NAVY, stroke="none", sw=0, rx=2))
    o.append(ctext(640, 388, "DRAM", size=22, fill=NAVY, bold=True, anchor="start"))

    o.append(rect(246, 404, 134, 18, fill=NAVY, stroke="none", sw=0, rx=2))
    o.append(rect(280, 428, 100, 18, fill=PALE_AMBER, stroke=ORANGE, sw=1.4, rx=2))
    o.append(rect(380, 428, 140, 18, fill=NAVY, stroke="none", sw=0, rx=2))
    o.append(rect(318, 452, 202, 18, fill=PALE_AMBER, stroke=ORANGE, sw=1.4, rx=2))
    o.append(rect(520, 452, 150, 18, fill=NAVY, stroke="none", sw=0, rx=2))

    # Queue waveform Q(t) > 0
    q_pts = [
        (246, 540), (246, 506), (280, 506), (280, 488), (318, 488), (318, 478),
        (390, 478), (390, 496), (460, 496), (460, 482), (540, 482), (540, 500),
        (615, 500), (615, 488), (682, 488), (682, 540),
    ]
    o.append(poly(q_pts, fill=PALE_BLUE, stroke="none", sw=0))
    d_q = "M" + " L".join(f"{px},{py}" for px, py in q_pts[1:-1])
    o.append(path(d_q, color=NAVY, sw=3.0))
    o.append(line(242, 540, 696, 540, color=NAVY, sw=2.0, head="end"))
    o.append(line(242, 540, 242, 474, color=NAVY, sw=2.0, head="end"))
    o.append(ctext(226, 486, "Q", size=22, fill=NAVY, bold=True))

    o.append(box(712, 384, 226, 156, "Queue Contention\n32.46 μs", sub="12-App Geomean", fill=WHITE, stroke=NAVY, sw=2.2, size=24, subsize=22, tc=NAVY))

    # Track B: Tab-IC 1M (Q(t) = 0 Drained) (y=568..756)
    o.append(rect(32, 568, 920, 188, fill=SOFT_RED, stroke=CRIMSON, sw=1.8, rx=9))
    o.append(ctext(48, 624, "Tab-IC (1M)", size=24, fill=DORANGE, bold=True, anchor="start"))
    o.append(ctext(48, 672, "Q(t) = 0", size=24, fill=CRIMSON, bold=True, anchor="start"))

    o.append(rect(246, 594, 102, 22, fill=NAVY, stroke="none", sw=0, rx=2))
    o.append(rect(584, 594, 102, 22, fill=NAVY, stroke="none", sw=0, rx=2))
    o.append(line(356, 605, 576, 605, color=CRIMSON, sw=2.6, head="both"))
    o.append(box(384, 588, 166, 34, "~10× Gap", fill=WHITE, stroke=CRIMSON, size=22, tc=DRED, rx=5))

    o.append(rect(352, 646, 228, 90, fill=WHITE, stroke=CRIMSON, sw=1.6, dash="6,4", rx=6))
    o.append(ctext(466, 692, "Drained (Q = 0)", size=23, fill=CRIMSON, bold=True))
    o.append(rect(246, 706, 102, 34, fill=PALE_AMBER, stroke=CRIMSON, sw=2.2, rx=0))
    o.append(rect(584, 706, 102, 34, fill=PALE_AMBER, stroke=CRIMSON, sw=2.2, rx=0))
    o.append(line(242, 740, 696, 740, color=CRIMSON, sw=2.0, head="end"))
    o.append(line(242, 740, 242, 648, color=CRIMSON, sw=2.0, head="end"))

    o.append(
        box(
            712,
            584,
            226,
            156,
            "Zero Queue Wait\n25.05 μs",
            sub="-22.8% Error",
            fill=WHITE,
            stroke=CRIMSON,
            sw=2.4,
            size=24,
            subsize=22,
            tc=DRED,
            subc=CRIMSON,
            subbold=True,
        )
    )

    return "".join(o)


def _rawic_right() -> str:
    o: list[str] = []
    # Right Panel: Exact Plotted Bars with Explicit Sub-Labels (x=984..1570, y=12..770)
    o.append(panel_card(984, 12, 586, 758, "Tab-IC Relative Error vs. Reference", hfill=SOFT_RED, htc=DRED, accent=CRIMSON, size=25, num=3))

    px0, px1 = 1094.0, 1542.0
    py0, py1 = 626.0, 126.0  # 0% at 626, 140% at 126

    def ay(pct: float) -> float:
        return py0 - (pct / 140.0) * (py0 - py1)

    for yv in (0, 40, 80, 120):
        yy = ay(yv)
        o.append(line(px0, yy, px1, yy, color=BORDER, sw=1.6, dash="6,5" if yv > 0 else None))
        o.append(line(px0 - 8, yy, px0, yy, color=INK, sw=2.2))
        o.append(ctext(px0 - 26, yy, f"{yv}%", size=22, fill=INK, bold=True))

    o.append(line(px0, py1, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1, py0, color=TEAL, sw=3.2))
    o.append(text(1018, (py0 + py1) / 2, "Relative Error vs. Reference (%)", size=24, fill=NAVY, bold=True, rot=-90))

    # Bar 1: 12-App Geomean Read Latency (25.05 vs 32.46 us, -22.8%)
    bx1, bw = 1208.0, 118.0
    y_b1 = ay(22.8)
    o.append(rect(bx1 - bw / 2, y_b1, bw, py0 - y_b1, fill=ORANGE, stroke=WHITE, sw=2.0, rx=4))
    o.append(
        box(
            bx1 - 108,
            y_b1 - 88,
            216,
            76,
            "-22.8% Error",
            sub="25.05 vs. 32.46 μs",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            sw=2.2,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
            subbold=True,
        )
    )
    o.append(ctext(bx1, 658, "12-App Geomean", size=23, fill=NAVY, bold=True))
    o.append(ctext(bx1, 686, "Read Latency", size=23, fill=NAVY, bold=True))
    o.append(ctext(bx1, 716, "(25.05 vs. 32.46 μs)", size=22, fill=SLATE, bold=True))

    # Bar 2: 8-Size Geomean L1 MR (0.490 vs 0.227, +115.9%)
    bx2 = 1430.0
    y_b2 = ay(115.9)
    o.append(rect(bx2 - bw / 2, y_b2, bw, py0 - y_b2, fill=CRIMSON, stroke=WHITE, sw=2.0, rx=4))
    o.append(
        box(
            bx2 - 108,
            y_b2 - 86,
            216,
            76,
            "+115.9% Error",
            sub="0.490 vs. 0.227",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.2,
            size=23,
            subsize=22,
            tc=DRED,
            subc=INK,
            subbold=True,
        )
    )
    o.append(ctext(bx2, 658, "8-Size Geomean", size=23, fill=DRED, bold=True))
    o.append(ctext(bx2, 686, "L1 Miss Ratio", size=23, fill=DRED, bold=True))
    o.append(ctext(bx2, 716, "(0.490 vs. 0.227)", size=22, fill=SLATE, bold=True))

    return "".join(o)


def build_seq5_rawic() -> None:
    left = _rawic_left()
    right = _rawic_right()
    emit("rawic_step1", left)
    emit("rawic_step2", left + veil(18, 12, 948, 758) + right)
    emit("rawic_full", left + right)


# ==============================================================================
# 6. Predicting Raw Addresses (p074-075) -> v4_tabrd_rawaddr_step{1,2,full}.pdf
# ==============================================================================
def _rawaddr_left() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            764,
            758,
            "Tab-Base (19 Tokens): Direct t=4 Digit Slip",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    # Dropped IC(8) + 19-Token Row + IC = t
    o.append(box(32, 76, 114, 58, "IC(8)", fill=WHITE, stroke=MUTED, dash="6,4", size=23, tc=MUTED))
    o.append(line(38, 82, 140, 128, color=CRIMSON, sw=2.6))
    o.append(line(38, 128, 140, 82, color=CRIMSON, sw=2.6))

    o.append(
        box(
            156,
            76,
            458,
            58,
            "BOS | Op(1) | Addr(11) | Sz(1) | PC(4) | EOS",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.2,
            size=22,
            tc=NAVY,
            pad=4,
        )
    )
    o.append(line(614, 105, 636, 105, color=TEAL, sw=3.0, head="end"))
    o.append(box(638, 76, 130, 58, "IC = t", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=24, tc=DTEAL))

    o.append(box(32, 146, 358, 52, "19 Tokens · IC = t Fills Queues", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL))
    o.append(box(406, 146, 362, 52, "Zero Cache-Block Tracking", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED))

    o.append(line(32, 214, 768, 214, color=BORDER, sw=2.0))
    o.append(box(32, 226, 736, 48, "Worked Trace (t = 1..4): 1-Digit Slip Misses ALL L1 Sizes", fill=GREY2, stroke=NAVY, size=23, tc=NAVY))

    # Table headers
    o.append(ctext(68, 300, "Step", size=23, fill=SLATE, bold=True))
    o.append(ctext(234, 300, "Emitted Addr (Block)", size=23, fill=NAVY, bold=True))
    o.append(ctext(476, 300, "Cached Blocks", size=23, fill=NAVY, bold=True))
    o.append(ctext(676, 300, "Outcome", size=23, fill=INK, bold=True))
    o.append(line(32, 316, 768, 316, color=BORDER, sw=2.0))

    steps = [
        (328, "t=1", "3,672 (Block 57)", "{57}", "Cold Miss", WHITE, BORDER, INK),
        (408, "t=2", "2,138 (Block 33)", "{33, 57}", "Cold Miss", GREY2, BORDER, INK),
        (488, "t=3", "3,712 (Block 58)", "{58, 33, 57}", "Cold Miss", WHITE, BORDER, INK),
    ]
    for ry, stp, adr, cset, outc, bg, st, tc in steps:
        o.append(rect(32, ry, 736, 68, fill=bg, stroke=st, sw=1.4, rx=6))
        o.append(ctext(68, ry + 34, stp, size=23, fill=INK, bold=True))
        o.append(ctext(234, ry + 34, adr, size=23, fill=NAVY, bold=True))
        o.append(box(384, ry + 11, 184, 46, cset, fill=SOFT_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=6))
        o.append(ctext(676, ry + 34, outc, size=23, fill=SLATE, bold=True))

    # Row t=4: Direct digit slip 3,672 (Block 57) -> 3,872 (Block 60)
    o.append(rect(32, 572, 736, 182, fill=SOFT_RED, stroke=CRIMSON, sw=2.8, rx=9))
    o.append(ctext(68, 616, "t=4", size=25, fill=DRED, bold=True))
    o.append(box(112, 586, 290, 56, "Ref: 3,672 (Block 57)", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL))
    o.append(ctext(504, 614, "∈ {58, 33, 57}", size=22, fill=DTEAL, bold=True))
    o.append(box(608, 586, 148, 56, "Warm HIT", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL))

    o.append(line(257, 642, 257, 668, color=CRIMSON, sw=3.0, head="end"))
    o.append(box(112, 670, 290, 68, "Tab-Base: 3,872 (Blk 60)", sub="100s slip: '6' → '8' (+200B)", fill=WHITE, stroke=CRIMSON, sw=2.4, size=23, subsize=22, tc=DRED, subc=CRIMSON, subbold=True))
    o.append(
        box(
            418,
            670,
            338,
            68,
            "FALSE MISS",
            sub="Misses ALL L1 (128B–2KB)",
            fill=PALE_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=24,
            subsize=22,
            tc=DRED,
            subc=INK,
            subbold=True,
        )
    )

    return "".join(o)


def _rawaddr_right() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            806,
            12,
            764,
            758,
            "Tab-Base vs. Reference L1 Miss-Ratio Curve",
            hfill=SOFT_RED,
            htc=DRED,
            accent=CRIMSON,
            size=25,
            num=2,
        )
    )

    px0, px1 = 916.0, 1536.0
    py0, py1 = 668.0, 168.0

    def ax(i: float) -> float:
        return px0 + (i / 7.0) * (px1 - px0)

    def ay(v: float) -> float:
        return py0 - v * (py0 - py1)

    # Shaded active window 128B..2KB (x=0..4.35)
    o.append(rect(px0 - 12, py1 - 12, ax(4.35) - (px0 - 12), py0 - (py1 - 12), fill=SOFT_AMBER, stroke="none", sw=0, rx=4, fop=0.75))
    o.append(line(ax(4.35), py1 - 12, ax(4.35), py0, color=AMBER, sw=2.2, dash="8,6"))
    o.append(box(px0, 86, 232, 42, "Active: 128B–2KB", fill=PALE_AMBER, stroke=AMBER, size=22, tc=DORANGE, rx=6))

    # Shaded error gap polygon across x=0..4
    gap_pts = [(ax(i), ay(L1_MR["Tab-Base"][i])) for i in range(5)] + [(ax(i), ay(L1_MR["Ref"][i])) for i in range(4, -1, -1)]
    o.append(poly(gap_pts, fill=CRIMSON, stroke="none", sw=0, fop=0.16))

    # Grid & axes
    for yv in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        yy = ay(yv)
        o.append(line(px0, yy, px1, yy, color=BORDER, sw=1.5, dash="5,5" if yv > 0 else None))
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 28, yy, f"{yv:.1f}", size=22, fill=INK, bold=True))

    for i, slbl in enumerate(L1_SIZES):
        xx = ax(i)
        o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.2))
        o.append(ctext(xx, py0 + 30, slbl, size=22, fill=INK, bold=True))

    o.append(line(px0, py1 - 12, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1 + 14, py0, color=SLATE, sw=2.6))
    o.append(text(838, (py0 + py1) / 2, "Geomean L1 Miss Ratio", size=24, fill=NAVY, bold=True, rot=-90))
    o.append(ctext((px0 + px1) / 2, 740, "L1 Data Cache Size (64-Byte Lines)", size=24, fill=NAVY, bold=True))

    # Vertical error arrows at 128B (i=0) and 1KB (i=3)
    o.append(line(ax(0), ay(0.885), ax(0), ay(0.500), color=CRIMSON, sw=2.8, head="both"))
    o.append(line(ax(3), ay(0.482), ax(3), ay(0.200), color=CRIMSON, sw=2.8, head="both"))

    # Curves
    d_tb = "M" + " L".join(f"{ax(i):.1f},{ay(v):.1f}" for i, v in enumerate(L1_MR["Tab-Base"]))
    d_rf = "M" + " L".join(f"{ax(i):.1f},{ay(v):.1f}" for i, v in enumerate(L1_MR["Ref"]))
    o.append(path(d_tb, color=CRIMSON, sw=4.2))
    o.append(path(d_rf, color=NAVY, sw=4.2))
    for i in range(8):
        o.append(marker_shape(ax(i), ay(L1_MR["Tab-Base"][i]), "s", r=6.8, fill=CRIMSON))
        o.append(marker_shape(ax(i), ay(L1_MR["Ref"][i]), "o", r=6.8, fill=NAVY))

    # Callout boxes & Legend
    o.append(box(1162, 86, 388, 92, "Tab-Base: 0.566 (+149.3% err)", sub="Reference Target: 0.227 geomean", fill=WHITE, stroke=BORDER, sw=2.0, size=23, subsize=22, tc=CRIMSON, subc=NAVY, subbold=True))
    o.append(box(964, 198, 256, 44, "128B: +0.426 (+89%)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6))
    o.append(line(964, 220, ax(0) + 12, ay(0.905) + 4, color=CRIMSON, sw=2.2, head="end"))

    o.append(box(1224, 356, 250, 44, "1KB: +0.323 (2.8×)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6))
    o.append(line(1224, 378, ax(3) + 12, ay(0.502), color=CRIMSON, sw=2.2, head="end"))

    # Move >=4KB Convergence box above 8KB-16KB (right of 4KB x=1346) so red 2KB->4KB line is 100% clear!
    o.append(box(1354, 566, 202, 66, "≥4KB Converge", sub="MR = 0.000", fill=WHITE, stroke=SLATE, size=22, subsize=22, tc=SLATE, pad=4))

    return "".join(o)


def build_seq6_rawaddr() -> None:
    left = _rawaddr_left()
    right = _rawaddr_right()
    emit("rawaddr_step1", left)
    emit("rawaddr_step2", left + veil(18, 12, 764, 758) + right)
    emit("rawaddr_full", left + right)


# ==============================================================================
# 7. Root Cause 1: +100B = 64B + 36B (p076-077) -> v4_tabrd_rc1_step{1,2,full}
# ==============================================================================
def _rc1_top() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            1552,
            274,
            "Binary 64-Byte Cache Indexing vs. GPT-2 Base-10 Address Digits (Address = 3,672)",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    # Left half: 48-Bit Hardware Binary Slicer (x=34..748)
    o.append(ctext(268, 86, "bits [47:6] (42-bit Block ID)", size=23, fill=DTEAL, bold=True))
    o.append(ctext(624, 86, "bits [5:0] (6b Offset)", size=23, fill=NAVY, bold=True))
    o.append(box(34, 106, 468, 82, "00...00111001₂ = Block ID 57", sub="⌊3,672 / 64⌋ = 57", fill=SOFT_TEAL, stroke=TEAL, sw=2.4, size=24, subsize=22, tc=DTEAL, subc=INK))
    o.append(box(510, 106, 236, 82, "011000₂ = Off 24", sub="3,672 mod 64", fill=SOFT_BLUE, stroke=BLUE, sw=2.2, size=23, subsize=22, tc=NAVY, subc=SLATE))
    o.append(
        box(
            34,
            198,
            712,
            72,
            "3,672 = 57 × 64B + 24B → Block 57",
            sub="Same Block 57 for All Offsets 0..63",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )

    # Center Radix Mismatch
    o.append(line(784, 74, 784, 272, color=BORDER, sw=2.2))
    o.append(circle(784, 147, 26, fill=SOFT_RED, stroke=CRIMSON, sw=2.6))
    o.append(ctext(784, 147, "≠", size=30, fill=CRIMSON, bold=True))

    # Right half: Clean GPT-2 Base-10 Digit Slots (zero cramped header!) + Visual Equation Callout
    o.append(ctext(934, 86, "10¹⁰..10⁴", size=23, fill=MUTED, bold=True))
    o.append(ctext(1130, 86, "10³", size=23, fill=NAVY, bold=True))
    o.append(ctext(1248, 86, "10²", size=23, fill=CRIMSON, bold=True))
    o.append(ctext(1366, 86, "10¹", size=23, fill=NAVY, bold=True))
    o.append(ctext(1484, 86, "10⁰", size=23, fill=NAVY, bold=True))

    o.append(box(822, 106, 224, 82, "[0 0 0 0 0 0 0]", fill=GREY2, stroke=SLATE, size=23, tc=MUTED))
    digits = [("3", NAVY, SOFT_BLUE, 1082), ("6", CRIMSON, SOFT_RED, 1200), ("7", NAVY, SOFT_BLUE, 1318), ("2", NAVY, SOFT_BLUE, 1436)]
    for dg, dcol, dbg, dx in digits:
        o.append(box(dx, 106, 96, 82, f"[{dg}]", fill=dbg, stroke=dcol, sw=2.6 if dg == "6" else 2.2, size=26, tc=dcol))

    o.append(
        box(
            822,
            198,
            732,
            72,
            "+100B = 1 × 64B + 36B  (3,672 → 3,772)",
            sub="Crosses Boundary: Block 57 (Off 24) → Block 58 (Off 60)",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.5,
            size=23,
            subsize=22,
            tc=DRED,
            subc=INK,
            subbold=True,
        )
    )

    return "".join(o)


def _rc1_bottom() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            300,
            1552,
            470,
            "Aligned 64-Byte Cache-Line Strips (Blocks 57–60) & Base-10 Perturbation Table",
            hfill=SOFT_RED,
            htc=DRED,
            accent=CRIMSON,
            size=25,
            num=2,
        )
    )

    # Left: 4 x 64-Byte Aligned Strips (x=34..1024)
    sx0 = 234.0
    bw_px = 12.0  # 64 * 12 = 768px -> sx0..1002

    o.append(ctext(218, 376, "Offset:", size=22, fill=SLATE, bold=True, anchor="end"))
    for off in (0, 8, 16, 24, 32, 40, 48, 56, 63):
        o.append(ctext(sx0 + (off + 0.5) * bw_px, 376, str(off), size=22, fill=INK, bold=True))

    # 4 Block Strips: y = 404, 484, 564, 644 (h=42 each)
    # Century tints: 3600s=PALE_BLUE, 3700s=PALE_AMBER, 3800s=PALE_RED, 3900s=GREY
    strips = [
        (404, "Block 57", "[3648..3711]", [(0, 52, PALE_BLUE), (52, 64, PALE_AMBER)]),
        (484, "Block 58", "[3712..3775]", [(0, 64, PALE_AMBER)]),
        (564, "Block 59", "[3776..3839]", [(0, 24, PALE_AMBER), (24, 64, PALE_RED)]),
        (644, "Block 60", "[3840..3903]", [(0, 60, PALE_RED), (60, 64, GREY)]),
    ]
    for yb, bname, brng, segs in strips:
        o.append(ctext(34, yb + 14, bname, size=23, fill=NAVY, bold=True, anchor="start"))
        o.append(ctext(34, yb + 38, brng, size=22, fill=SLATE, bold=False, anchor="start"))
        for s_a, s_b, s_col in segs:
            o.append(rect(sx0 + s_a * bw_px, yb, (s_b - s_a) * bw_px, 42, fill=s_col, stroke="none", sw=0, rx=0))
        for w8 in range(8, 64, 8):
            o.append(line(sx0 + w8 * bw_px, yb, sx0 + w8 * bw_px, yb + 42, color=NAVY, sw=1.2, op=0.45))
        o.append(rect(sx0, yb, 64 * bw_px, 42, fill="none", stroke=NAVY, sw=2.2, rx=0))

    # Highlighted byte cells
    highlights = [
        (404, 24, TEAL),     # 3,672 (Off 24)
        (404, 34, BLUE),     # 3,682 (+10B, Off 34)
        (484, 60, ORANGE),   # 3,772 (+100B, Off 60)
        (644, 32, CRIMSON),  # 3,872 (+200B, Off 32)
    ]
    for yb, off, hcol in highlights:
        o.append(rect(sx0 + off * bw_px, yb, bw_px, 42, fill=hcol, stroke=WHITE, sw=1.4, rx=0))

    # Clean labels for all 3 decimal boundaries + key shifted cells (including Off 34)!
    # Boundary 3,700 @ Off 52 (Block 57)
    x_3700 = sx0 + 52 * bw_px
    o.append(line(x_3700, 400, x_3700, 450, color=DORANGE, sw=3.2, dash="6,4"))
    o.append(line(sx0 + 34.5 * bw_px, 446, sx0 + 34.5 * bw_px, 453, color=BLUE, sw=2.2))
    o.append(ctext(sx0 + 25.5 * bw_px, 464, "3,672 (Off 24)", size=22, fill=DTEAL, bold=True, anchor="end"))
    o.append(ctext(sx0 + 34.5 * bw_px, 464, "+10B (3,682)", size=22, fill=BLUE, bold=True))
    o.append(ctext(x_3700 - 36, 464, "3,700 @ Off 52", size=22, fill=DORANGE, bold=True, anchor="start"))

    # 3,772 (+100B, Off 60 in Block 58)
    o.append(ctext(sx0 + 60 * bw_px, 544, "3,772 (+100B, Off 60)", size=22, fill=DORANGE, bold=True, anchor="end"))

    # Boundary 3,800 @ Off 24 (Block 59)
    x_3800 = sx0 + 24 * bw_px
    o.append(line(x_3800, 560, x_3800, 610, color=CRIMSON, sw=3.2, dash="6,4"))
    o.append(ctext(x_3800 + 8, 624, "3,800 @ Off 24", size=22, fill=CRIMSON, bold=True, anchor="start"))

    # 3,872 (+200B, Off 32) & Boundary 3,900 @ Off 60 (Block 60)
    x_3900 = sx0 + 60 * bw_px
    o.append(line(x_3900, 640, x_3900, 690, color=SLATE, sw=3.2, dash="6,4"))
    o.append(ctext(sx0 + 32 * bw_px, 706, "3,872 (+200B, Off 32)", size=22, fill=DRED, bold=True))
    o.append(ctext(x_3900, 706, "3,900 @ Off 60", size=22, fill=SLATE, bold=True, anchor="end"))

    # Century legend strip at bottom-left
    o.append(ctext(34, 742, "Decimal 100s:", size=22, fill=SLATE, bold=True, anchor="start"))
    legs = [("3,600s", PALE_BLUE, BLUE, 234), ("3,700s", PALE_AMBER, ORANGE, 424), ("3,800s", PALE_RED, CRIMSON, 614), ("3,900s", GREY, SLATE, 804)]
    for llbl, lbg, lst, lx in legs:
        o.append(box(lx, 722, 166, 38, llbl, fill=lbg, stroke=lst, size=22, tc=INK, rx=6))

    # Divider
    o.append(line(1020, 360, 1020, 758, color=BORDER, sw=2.0))

    # Right: Base-10 Perturbation Table (x=1036..1554)
    o.append(box(1036, 362, 518, 44, "Base-10 Digit Perturbation Table", fill=NAVY, stroke="none", size=23, tc=WHITE, rx=6))
    th_x = [1084, 1192, 1286, 1364, 1478]
    for cx, h_s in zip(th_x, ["Shift", "Addr", "Blk", "Off", "ΔBlock"]):
        o.append(ctext(cx, 430, h_s, size=22, fill=NAVY, bold=True))
    o.append(line(1036, 446, 1554, 446, color=BORDER, sw=2.0))

    prows = [
        ("Base", "3,672", "57", "24", "Target", PALE_TEAL, TEAL, DTEAL),
        ("+1B", "3,673", "57", "25", "0 (Hit)", WHITE, BORDER, DTEAL),
        ("+10B", "3,682", "57", "34", "0 (Hit)", GREY2, BORDER, DTEAL),
        ("+100B", "3,772", "58", "60", "+1 Blk", SOFT_AMBER, ORANGE, DORANGE),
        ("+200B", "3,872", "60", "32", "+3 Blks", SOFT_RED, CRIMSON, DRED),
        ("+1000B", "4,672", "73", "0", "+16 Blks", PALE_RED, CRIMSON, DRED),
    ]
    for idx, (sh, ad, bl, of, db, bg, st, tc) in enumerate(prows):
        ry = 456 + idx * 50
        o.append(rect(1036, ry, 518, 44, fill=bg, stroke=st, sw=1.8 if st in (TEAL, CRIMSON, ORANGE) else 1.2, rx=5))
        for cx, val in zip(th_x, [sh, ad, bl, of, db]):
            o.append(ctext(cx, ry + 22, val, size=22, fill=tc, bold=True))

    return "".join(o)


def build_seq7_rc1() -> None:
    top = _rc1_top()
    bot = _rc1_bottom()
    emit("rc1_step1", top)
    emit("rc1_step2", top + veil(18, 12, 1552, 274) + bot)
    emit("rc1_full", top + bot)


# ==============================================================================
# 8. Root Cause 2: Equal Digit Loss vs. Hardware Step Wall (p078-079 + M-16)
# ==============================================================================
def _rc2_left() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            754,
            758,
            "4-Digit Prefix Tree & Per-Digit Match vs. 3,672",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    o.append(ctext(66, 90, "1000s", size=22, fill=SLATE, bold=True))
    o.append(ctext(202, 90, "100s Fork", size=22, fill=CRIMSON, bold=True))
    o.append(ctext(348, 90, "10s", size=22, fill=SLATE, bold=True))
    o.append(ctext(414, 90, "1s", size=22, fill=SLATE, bold=True))
    o.append(ctext(606, 90, "Cache Outcome", size=22, fill=NAVY, bold=True))
    o.append(line(34, 104, 756, 104, color=BORDER, sw=2.0))

    # Root [3]
    o.append(box(38, 214, 56, 62, "3", fill=SOFT_BLUE, stroke=NAVY, sw=2.4, size=26, tc=NAVY, rx=7))
    o.append(circle(110, 245, 5, fill=NAVY, stroke="none", sw=0))
    o.append(line(94, 245, 110, 245, color=NAVY, sw=2.8))

    branches = [
        (150, "6", 0.62, ".62", TEAL, SOFT_TEAL, "3,672 (Block 57)", "Target HIT"),
        (245, "7", 0.21, ".21", ORANGE, SOFT_AMBER, "3,772 (Block 58)", "+1 Line MISS"),
        (340, "8", 0.17, ".17", CRIMSON, SOFT_RED, "3,872 (Block 60)", "FALSE MISS"),
    ]
    for cy, dgt, prob, plbl, col, bg, r1, r2 in branches:
        o.append(path(f"M110,245 L110,{cy} L134,{cy}", color=col, sw=2.8, head="end"))
        o.append(box(136, cy - 28, 52, 56, dgt, fill=bg, stroke=col, sw=2.4, size=25, tc=col, rx=7))
        o.append(rect(196, cy - 15, 64, 30, fill=WHITE, stroke=BORDER, sw=1.6, rx=4))
        o.append(rect(196, cy - 15, 64 * prob, 30, fill=col, stroke="none", sw=0, rx=4))
        o.append(ctext(286, cy, plbl, size=22, fill=INK, bold=True))
        o.append(line(310, cy, 324, cy, color=col, sw=2.4, head="end"))
        o.append(box(326, cy - 26, 44, 52, "7", fill=bg, stroke=col, size=23, tc=INK, rx=6))
        o.append(line(370, cy, 388, cy, color=col, sw=2.4, head="end"))
        o.append(box(390, cy - 26, 44, 52, "2", fill=bg, stroke=col, size=23, tc=INK, rx=6))
        o.append(line(434, cy, 454, cy, color=col, sw=2.4, head="end"))
        o.append(box(456, cy - 34, 300, 68, r1, sub=r2, fill=bg, stroke=col, sw=2.3, size=23, subsize=22, tc=col, subc=INK, subbold=True))

    o.append(line(34, 396, 756, 396, color=BORDER, sw=2.0))
    o.append(ctext(395, 422, "Exact Per-Digit Check vs. Target [3][6][7][2]", size=23, fill=NAVY, bold=True))
    o.append(line(34, 440, 756, 440, color=BORDER, sw=2.0))

    # FIXED P0 Per-Digit Checkmarks/Crosses against Target = 3,672:
    # 3,700 = [3✓][7✗][0✗][0✗] (3/4 wrong -> Block 57 HIT)
    # 3,772 = [3✓][7✗][7✓][2✓] (1/4 wrong -> Block 58 MISS)
    # 3,872 = [3✓][8✗][7✓][2✓] (1/4 wrong -> Block 60 MISS)
    comp = [
        ("3,700", "(+28B)", [("3", True), ("7", False), ("0", False), ("0", False)], "3/4 Wrong", "Block 57 HIT", SOFT_TEAL, TEAL, DTEAL),
        ("3,772", "(+100B)", [("3", True), ("7", False), ("7", True), ("2", True)], "1/4 Wrong", "Block 58 MISS", SOFT_AMBER, ORANGE, DORANGE),
        ("3,872", "(+200B)", [("3", True), ("8", False), ("7", True), ("2", True)], "1/4 Wrong", "Block 60 MISS", PALE_RED, CRIMSON, DRED),
    ]
    for i, (addr, shift, dlist, wlbl, out_lbl, obg, ost, otc) in enumerate(comp):
        ry = 456 + i * 102
        o.append(ctext(40, ry + 26, addr, size=24, fill=otc, bold=True, anchor="start"))
        o.append(ctext(40, ry + 56, shift, size=22, fill=SLATE, bold=False, anchor="start"))

        # 4 individual per-digit boxes with ✓ / ✗
        for slot, (ch_d, ok) in enumerate(dlist):
            bx = 152 + slot * 58
            bg_d = SOFT_TEAL if ok else SOFT_RED
            st_d = TEAL if ok else CRIMSON
            tc_d = DTEAL if ok else DRED
            sym = "✓" if ok else "✗"
            o.append(box(bx, ry + 8, 54, 66, f"{ch_d}{sym}", fill=bg_d, stroke=st_d, sw=2.2, size=22, tc=tc_d, rx=6, pad=2))

        o.append(ctext(446, ry + 41, wlbl, size=23, fill=NAVY, bold=True))
        o.append(box(516, ry + 10, 240, 62, out_lbl, fill=obg, stroke=ost, sw=2.4, size=23, tc=otc, rx=7))

    return "".join(o)


def _rc2_right() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            790,
            12,
            780,
            758,
            "Hardware Miss {0, 1} Step vs. Flat Digit Error",
            hfill=SOFT_RED,
            htc=DRED,
            accent=CRIMSON,
            size=25,
            num=2,
        )
    )

    # Cleanly SEPARATED 2-subplot stacked layout sharing X-axis [3648..3904]!
    px0, px1 = 912.0, 1544.0

    def ax(a: float) -> float:
        return px0 + (a - 3648.0) / 256.0 * (px1 - px0)

    # --- SUBPLOT A (Top, y=108..374): Hardware Cache Miss {0, 1} Step Wall ---
    ta_y0, ta_y1 = 356.0, 146.0  # 0 at 356, 1 at 146
    bands = [
        (3648, "Block 57", SOFT_TEAL, DTEAL),
        (3712, "Block 58", GREY2, SLATE),
        (3776, "Block 59", SOFT_RED, CRIMSON),
        (3840, "Block 60", PALE_RED, DRED),
    ]
    bw_blk = (px1 - px0) / 4.0
    for b_start, b_name, b_fill, b_tc in bands:
        bx = ax(b_start)
        o.append(rect(bx, 112, bw_blk, ta_y0 - 112, fill=b_fill, stroke="none", sw=0, rx=0, fop=0.72))
        o.append(ctext(bx + bw_blk / 2, 92, b_name, size=22, fill=b_tc, bold=True))
        if b_start > 3648:
            o.append(line(bx, 112, bx, ta_y0, color=BORDER, sw=1.8, dash="6,5"))

    o.append(line(px0, 112, px0, ta_y0, color=SLATE, sw=2.6))
    o.append(line(px0, ta_y0, px1, ta_y0, color=SLATE, sw=2.6))
    for yv, yy, ylbl in ((0, ta_y0, "0 (Hit)"), (1, ta_y1, "1 (Miss)")):
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 14, yy, ylbl, size=22, fill=DTEAL if yv == 0 else DRED, bold=True, anchor="end"))

    xw = ax(3712)
    o.append(path(f"M{px0:.1f},{ta_y0:.1f} L{xw:.1f},{ta_y0:.1f} L{xw:.1f},{ta_y1:.1f} L{px1:.1f},{ta_y1:.1f}", color=NAVY, sw=5.5))
    o.append(
        box(
            1086,
            168,
            448,
            68,
            "Hardware Miss Cost: 0 Inside Block 57,",
            sub="Step to 1 Outside",
            fill=WHITE,
            stroke=NAVY,
            sw=2.2,
            size=22,
            subsize=22,
            tc=NAVY,
            subc=DRED,
            subbold=True,
            rx=6,
        )
    )

    # Plot points on Hardware Miss curve
    for a_v, mk in ((3672, "o"), (3682, "s"), (3700, "^")):
        o.append(marker_shape(ax(a_v), ta_y0, mk, r=7.0, fill=TEAL))
    for a_v in (3772, 3872):
        o.append(marker_shape(ax(a_v), ta_y1, "D", r=7.5, fill=CRIMSON))

    o.append(ctext(px0 + bw_blk / 2, 312, "All HIT (0)", size=22, fill=DTEAL, bold=True))
    o.append(ctext(ax(3824), 274, "3772 & 3872: Both MISS (1)", size=22, fill=DRED, bold=True))

    # --- SUBPLOT B (Bottom, y=424..686): Token Digit Error (Wrong Digits / 4) ---
    tb_y0, tb_y1 = 682.0, 434.0  # 0 at 682, 1.0 at 434

    def by(v: float) -> float:
        return tb_y0 - v * (tb_y0 - tb_y1)

    for b_start, _, b_fill, _ in bands:
        bx = ax(b_start)
        o.append(rect(bx, 424, bw_blk, tb_y0 - 424, fill=b_fill, stroke="none", sw=0, rx=0, fop=0.50))
        if b_start > 3648:
            o.append(line(bx, 424, bx, tb_y0, color=BORDER, sw=1.8, dash="6,5"))

    o.append(line(px0, 424, px0, tb_y0, color=SLATE, sw=2.6))
    o.append(line(px0, tb_y0, px1, tb_y0, color=SLATE, sw=2.6))

    for yv, ylbl in ((0.0, "0/4"), (0.25, "1/4"), (0.75, "3/4")):
        yy = by(yv)
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 14, yy, ylbl, size=22, fill=INK, bold=True, anchor="end"))
    o.append(text(818, (tb_y0 + 424) / 2, "Digit Error", size=24, fill=BLUE, bold=True, rot=-90))

    # Flat 1/4 token digit error line
    y_q = by(0.25)
    o.append(line(px0, y_q, px1, y_q, color=BLUE, sw=4.0, dash="10,7"))
    o.append(box(1130, 536, 392, 44, "Flat 1/4 Token Digit Error", fill=WHITE, stroke=BLUE, sw=2.2, size=23, tc=BLUE, rx=6))
    o.append(line(1326, 580, 1326, y_q - 6, color=BLUE, sw=2.4, head="end"))

    # Points on Token Digit Error subplot
    o.append(marker_shape(ax(3672), by(0.0), "o", r=7.0, fill=TEAL))
    o.append(marker_shape(ax(3682), y_q, "s", r=7.0, fill=TEAL))
    o.append(marker_shape(ax(3700), by(0.75), "^", r=7.5, fill=TEAL))
    o.append(marker_shape(ax(3772), y_q, "D", r=7.5, fill=ORANGE))
    o.append(marker_shape(ax(3872), y_q, "D", r=7.5, fill=CRIMSON))

    # Point callouts on Subplot B
    o.append(box(1096, 446, 426, 44, "3,700 (+28B: 3/4 Wrong, Yet HIT)", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(line(1096, 468, ax(3700) + 12, by(0.75), color=TEAL, sw=2.4, head="end"))

    o.append(ctext(ax(3682) + 8, y_q + 28, "3682 (Hit)", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(ctext(ax(3772), y_q + 28, "3772 (Miss)", size=22, fill=DORANGE, bold=True))
    o.append(ctext(ax(3872) - 6, y_q - 24, "3872 (Miss)", size=22, fill=DRED, bold=True))

    # Shared X-axis ticks
    for xv in (3648, 3712, 3776, 3840, 3904):
        xx = ax(xv)
        o.append(line(xx, tb_y0, xx, tb_y0 + 8, color=SLATE, sw=2.2))
        o.append(ctext(xx, tb_y0 + 28, str(xv), size=22, fill=INK, bold=True))
    o.append(ctext((px0 + px1) / 2, 744, "Predicted Byte Address Â (64B Cache Blocks)", size=24, fill=NAVY, bold=True))

    return "".join(o)


def build_seq8_rc2() -> None:
    left = _rc2_left()
    right = _rc2_right()
    emit("rc2_step1", left)
    emit("rc2_step2", left + veil(18, 12, 754, 758) + right)
    emit("rc2_full", left + right)


# ==============================================================================
# 9. Relocation Invariance & Mattson Inclusion (p080-081) -> v4_tabrd_reloc_*
# ==============================================================================
def _reloc_left() -> str:
    o: list[str] = []
    # Col 1: Original vs Relocated Streams (x=18..518, y=12..770)
    o.append(panel_card(18, 12, 500, 758, "Original vs. Relocated Streams", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    o.append(rect(30, 72, 476, 40, fill=GREY2, stroke="none", sw=0, rx=6))
    o.append(ctext(60, 92, "Step", size=22, fill=SLATE, bold=True))
    xs = [150, 248, 346, 444]
    for idx, xk in enumerate(xs, 1):
        o.append(ctext(xk, 92, f"t={idx}", size=22, fill=NAVY, bold=True))

    # Stream A: Original (Base + 0B)
    o.append(ctext(34, 134, "Original Stream (Base + 0B)", size=23, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(56, 182, "Aₜ", size=22, fill=NAVY, bold=True))
    o.append(ctext(56, 244, "Bₜ", size=22, fill=SLATE, bold=True))
    orig_a = [("3,672", SOFT_TEAL, TEAL, DTEAL), ("2,138", SOFT_BLUE, BLUE, NAVY), ("3,712", SOFT_AMBER, ORANGE, DORANGE), ("3,672", PALE_TEAL, TEAL, DTEAL)]
    orig_b = [("57", SOFT_TEAL, TEAL, DTEAL), ("33", SOFT_BLUE, BLUE, NAVY), ("58", SOFT_AMBER, ORANGE, DORANGE), ("57", PALE_TEAL, TEAL, DTEAL)]
    for xk, (av, bg, st, tc), (bv, bbg, bst, btc) in zip(xs, orig_a, orig_b):
        o.append(box(xk - 46, 156, 92, 50, av, fill=bg, stroke=st, sw=2.2, size=22, tc=tc, rx=6, pad=4))
        o.append(box(xk - 46, 218, 92, 48, bv, fill=bbg, stroke=bst, sw=2.0, size=22, tc=btc, rx=6, pad=4))

    # OS Page Relocation Shift Banner
    o.append(box(32, 288, 472, 74, "+131,072B OS Relocation Shift", sub="(+2,048 Cache Blocks)", fill=SOFT_RED, stroke=CRIMSON, sw=2.2, size=23, subsize=22, tc=DRED, subc=CRIMSON, subbold=True))

    # Stream B: Relocated (Base + 131,072B)
    o.append(ctext(34, 392, "Relocated Stream (B'ₜ = Bₜ + 2048)", size=23, fill=DRED, bold=True, anchor="start"))
    o.append(ctext(56, 444, "A'ₜ", size=22, fill=DRED, bold=True))
    o.append(ctext(56, 514, "B'ₜ", size=22, fill=SLATE, bold=True))
    rel_a = [("134,744", SOFT_TEAL, TEAL, DTEAL), ("133,210", SOFT_BLUE, BLUE, NAVY), ("134,784", SOFT_AMBER, ORANGE, DORANGE), ("134,744", PALE_TEAL, TEAL, DTEAL)]
    rel_b = [("2105", SOFT_TEAL, TEAL, DTEAL), ("2081", SOFT_BLUE, BLUE, NAVY), ("2106", SOFT_AMBER, ORANGE, DORANGE), ("2105", PALE_TEAL, TEAL, DTEAL)]
    for xk, (av, bg, st, tc), (bv, bbg, bst, btc) in zip(xs, rel_a, rel_b):
        o.append(box(xk - 46, 418, 92, 52, av, fill=bg, stroke=st, sw=2.2, size=22, tc=tc, rx=6, pad=2))
        o.append(box(xk - 46, 488, 92, 50, bv, fill=bbg, stroke=bst, sw=2.0, size=22, tc=btc, rx=6, pad=4))

    o.append(box(32, 686, 472, 66, "Block Equality: B'ᵢ = B'ⱼ ⇔ Bᵢ = Bⱼ", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY))

    # Col 2: 64-Byte Cache-Line Reuse Distance (x=534..1040, y=12..770)
    o.append(panel_card(534, 12, 506, 758, "64-Byte Reuse Distance", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))

    o.append(path("M490,181 L524,181 L524,132 L548,132", color=NAVY, sw=2.6, head="end"))
    o.append(path("M490,444 L524,444 L524,162 L548,162", color=CRIMSON, sw=2.6, head="end"))

    o.append(box(550, 92, 474, 108, "1. 64-Byte Block Index", sub="Bₜ = ⌊Aₜ / 64⌋", fill=SOFT_TEAL, stroke=TEAL, sw=2.2, size=24, subsize=24, tc=NAVY, subc=INK, subbold=True))
    o.append(line(787, 200, 787, 238, color=TEAL, sw=3.0, head="end"))

    o.append(box(550, 240, 474, 114, "2. Intervening Distinct Blocks", sub="|{58, 33}| = |{2106, 2081}| = 2", fill=WHITE, stroke=NAVY, sw=2.2, size=24, subsize=23, tc=NAVY, subc=DTEAL, subbold=True))
    o.append(line(787, 354, 787, 392, color=TEAL, sw=3.0, head="end"))

    o.append(box(550, 394, 474, 72, "3. 1-Based Stack Depth RD = 2 + 1 = 3", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=23, tc=DTEAL))

    rd_xs = [612, 728, 844, 960]
    for idx, xk in enumerate(rd_xs, 1):
        o.append(ctext(xk, 506, f"t={idx}", size=22, fill=SLATE, bold=True))
    rd_vals = [("∞", GREY2, SLATE, SLATE), ("∞", GREY2, SLATE, SLATE), ("∞", GREY2, SLATE, SLATE), ("3", PALE_TEAL, TEAL, DTEAL)]
    for xk, (rv, bg, st, tc) in zip(rd_xs, rd_vals):
        o.append(box(xk - 46, 532, 92, 76, rv, fill=bg, stroke=st, sw=2.6 if rv == "3" else 1.8, size=28, tc=tc, rx=8))

    o.append(box(550, 686, 474, 66, "RD' ≡ RD (100% Relocation-Invariant)", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL))

    return "".join(o)


def _reloc_right() -> str:
    o: list[str] = []
    # Col 3: Mattson LRU Stack Inclusion (x=1056..1570, y=12..770)
    o.append(panel_card(1056, 12, 514, 758, "Mattson LRU Stack Inclusion", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=3))

    o.append(box(1070, 72, 486, 44, "Stack S₃ = [Blk 58, Blk 33, Blk 57]", fill=GREY2, stroke=BORDER, size=23, tc=NAVY, rx=6))

    # Slots 1..2 -> MISS for C = 1, 2
    o.append(box(1072, 132, 266, 62, "Slot 1: Blk 58", fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, size=23, tc=INK))
    o.append(box(1072, 206, 266, 62, "Slot 2: Blk 33", fill=SOFT_BLUE, stroke=BLUE, sw=2.2, size=23, tc=NAVY))
    o.append(box(1352, 132, 204, 136, "C = 1, 2\nMISS", sub="(RD = 3 > C)", fill=SOFT_RED, stroke=CRIMSON, sw=2.4, size=24, subsize=22, tc=DRED, subc=CRIMSON, subbold=True))

    # Slot 3 (Target RD = 3)
    o.append(path("M1006,570 L1048,570 L1048,330 L1070,330", color=TEAL, sw=3.2, head="end"))
    o.append(box(1072, 290, 266, 82, "Slot 3: Blk 57", sub="★ RD = 3", fill=PALE_TEAL, stroke=TEAL, sw=2.8, size=24, subsize=22, tc=DTEAL, subc=DTEAL, subbold=True))

    # Cut C* = 3
    o.append(line(1070, 396, 1340, 396, color=TEAL, sw=3.4, dash="8,5"))
    o.append(box(1134, 378, 142, 36, "Cut C* = 3", fill=TEAL, stroke="none", size=22, tc=WHITE, rx=6))

    # Slots 4..64
    o.append(box(1072, 434, 266, 62, "Slot 4 (C = 4)", fill=GREY2, stroke=SLATE, size=23, tc=SLATE))
    o.append(box(1072, 508, 266, 62, "Slots 5..64", fill=GREY2, stroke=SLATE, size=23, tc=SLATE))

    # Right HIT card spanning C >= 3
    o.append(
        box(
            1352,
            290,
            204,
            280,
            "C ≥ 3\nHIT",
            sub="(RD ≤ C)\nS[1..3] ⊆ S[1..C]",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=26,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )

    # Mattson '70 exactness & set-assoc note (#96 & #98)
    o.append(
        box(
            1070,
            592,
            486,
            160,
            "Hit(C) ⇔ RD ≤ C (Mattson '70)",
            sub="Exact for Fully-Associative LRU;\nClosely Tracks Set-Associative Caches",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.4,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=INK,
            subbold=True,
        )
    )

    return "".join(o)


def build_seq9_reloc() -> None:
    left = _reloc_left()
    right = _reloc_right()
    emit("reloc_step1", left)
    emit("reloc_step2", left + veil(18, 12, 1026, 758) + right)
    emit("reloc_full", left + right)


# ==============================================================================
# 10. Worked Stack Evolution (p082-084) -> v4_tabrd_wstack_step{1,2,3,full}.pdf
#     Strictly Monotonic: Step 1 (#1..#4), Step 2 (#5..#9), Step 3 (5-Col Row)
# ==============================================================================
_WSTACK_REQS = [
    (1, "#1", NAVY, "1·R", "8B·1726", "3672", "57", False, [("57", "new")], "∞"),
    (2, "#2", NAVY, "2·R", "1B·53", "2138", "33", False, [("33", "new"), ("57", "same")], "∞"),
    (3, "#3", NAVY, "3·R", "8B·58", "3712", "58", False, [("58", "new"), ("33", "same"), ("57", "src")], "∞"),
    (4, "★ #4", DORANGE, "5·R", "8B·63", "3672", "57", True, [("57", "hit"), ("58", "same"), ("33", "same")], "3"),
    (5, "#5", NAVY, "6·R", "8B·1734", "3888", "60", False, [("60", "new"), ("57", "same"), ("58", "same"), ("33", "same")], "∞"),
    (6, "#6", NAVY, "10·W", "8B·3120", "168", "2", False, [("2", "new"), ("60", "src"), ("57", "same"), ("58", "same"), ("33", "same")], "∞"),
    (7, "★ #7", DTEAL, "13·W", "8B·3122", "3888", "60", True, [("60", "hit"), ("2", "same"), ("57", "same"), ("58", "src"), ("33", "same")], "2"),
    (8, "★ #8", DTEAL, "20·R", "4B·3124", "3712", "58", True, [("58", "hit"), ("60", "same"), ("2", "same"), ("57", "same"), ("33", "same")], "4"),
    (9, "★ #9", DTEAL, "21·W", "4B·3126", "3712", "58", True, [("58", "hit"), ("60", "same"), ("2", "same"), ("57", "same"), ("33", "same")], "1"),
]


def _wstack_shell_and_labels() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            1552,
            524,
            "Reference Trace & 64-Byte LRU Stack Evolution",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )
    # Legend pills inside header band
    o.append(box(916, 17, 236, 36, "Cold (RD = ∞)", fill=SOFT_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=6))
    o.append(box(1162, 17, 246, 36, "Reuse (RD ≤ 64)", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(box(1418, 17, 138, 36, "Shifted", fill=GREY2, stroke=BORDER, size=22, tc=SLATE, rx=6))

    # Left row labels
    o.append(ctext(32, 82, "Request #", size=23, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(32, 114, "IC · Op", size=22, fill=SLATE, bold=True, anchor="start"))
    o.append(ctext(32, 144, "Size · PC", size=22, fill=SLATE, bold=False, anchor="start"))
    o.append(ctext(32, 182, "Address (B)", size=23, fill=INK, bold=True, anchor="start"))
    o.append(ctext(32, 228, "Block ⌊A/64⌋", size=23, fill=NAVY, bold=True, anchor="start"))

    o.append(line(32, 286, 1554, 286, color=BORDER, sw=1.8))
    slot_ys = [308, 346, 384, 422, 460]
    slot_names = ["Slot 1 (MRU)", "Slot 2", "Slot 3", "Slot 4", "Slot 5 (LRU)"]
    for sy, sname in zip(slot_ys, slot_names):
        o.append(ctext(32, sy, sname, size=22, fill=DTEAL if "MRU" in sname else SLATE, bold=("MRU" in sname), anchor="start"))

    o.append(line(32, 482, 1554, 482, color=BORDER, sw=1.8))
    o.append(ctext(32, 508, "1-Based RD", size=24, fill=DTEAL, bold=True, anchor="start"))
    return "".join(o)


def _wstack_cols(lo: int, hi: int) -> str:
    """Render request columns t in [lo..hi] (1-indexed)."""
    o: list[str] = []
    slot_ys = [308, 346, 384, 422, 460]

    def col_x(t: int) -> float:
        return 320.0 + (t - 1) * 146.0

    if lo <= 4 <= hi:
        cx4 = col_x(4)
        o.append(rect(cx4 - 64, 64, 128, 464, fill=PALE_AMBER, stroke="none", sw=0, rx=8, fop=0.65))

    for t, rlbl, rcol, ic_op, sz_pc, addr, blk, ishit, stack_cells, rd_out in _WSTACK_REQS:
        if not (lo <= t <= hi):
            continue
        cx = col_x(t)
        o.append(ctext(cx, 82, rlbl, size=23, fill=rcol, bold=True))
        o.append(ctext(cx, 114, ic_op, size=22, fill=INK, bold=True))
        o.append(ctext(cx, 144, sz_pc, size=22, fill=SLATE, bold=False))
        o.append(box(cx - 56, 162, 112, 38, addr, fill=WHITE, stroke=BORDER, sw=1.6, size=22, tc=INK, rx=5))
        o.append(
            box(
                cx - 56,
                208,
                112,
                38,
                blk,
                fill=SOFT_TEAL if ishit else SOFT_BLUE,
                stroke=TEAL if ishit else BLUE,
                sw=2.2 if ishit else 1.8,
                size=22,
                tc=DTEAL if ishit else NAVY,
                rx=5,
            )
        )
        for s_idx, sy in enumerate(slot_ys):
            if s_idx < len(stack_cells):
                sval, skind = stack_cells[s_idx]
                if skind == "new":
                    bg, st, tc, sw_c = SOFT_BLUE, BLUE, NAVY, 2.0
                elif skind == "hit":
                    bg, st, tc, sw_c = PALE_TEAL, TEAL, DTEAL, 2.4
                elif skind == "src":
                    bg, st, tc, sw_c = GREY2, TEAL, DTEAL, 2.4
                else:
                    bg, st, tc, sw_c = GREY2, BORDER, SLATE, 1.4
                o.append(box(cx - 56, sy - 16, 112, 32, sval, fill=bg, stroke=st, sw=sw_c, size=22, tc=tc, rx=4))
            else:
                o.append(rect(cx - 56, sy - 16, 112, 32, fill=WHITE, stroke=BORDER, sw=1.2, dash="5,4", rx=4))

        o.append(
            box(
                cx - 56,
                490,
                112,
                38,
                rd_out,
                fill=PALE_TEAL if ishit else GREY2,
                stroke=TEAL if ishit else SLATE,
                sw=2.4 if ishit else 1.6,
                size=24,
                tc=DTEAL if ishit else SLATE,
                rx=5,
            )
        )

    # Boundary bracket across #1 -> #3
    if lo <= 1 and hi >= 3:
        x1, x3 = col_x(1), col_x(3)
        o.append(path(f"M{x1},248 L{x1},254 L{x3},254 L{x3},248", color=ORANGE, sw=2.2))
        o.append(box(x1 - 54, 256, 404, 28, "+40B crosses 3,712 (Blk 57 → 58)", fill=SOFT_AMBER, stroke=ORANGE, sw=1.6, size=22, tc=DORANGE, rx=5))

    # Promotion arrows
    if lo <= 4 <= hi:
        # Note: if lo==1, #3->#4 arrow is active
        if lo <= 3:
            x3, x4 = col_x(3), col_x(4)
            o.append(path(f"M{x3+56},{slot_ys[2]} C{x3+74},{slot_ys[2]} {x4-74},{slot_ys[0]} {x4-58},{slot_ys[0]}", color=TEAL, sw=3.0, head="end"))
    if lo <= 7 <= hi:
        x6, x7, x8, x9 = col_x(6), col_x(7), col_x(8), col_x(9)
        o.append(path(f"M{x6+56},{slot_ys[1]} C{x6+74},{slot_ys[1]} {x7-74},{slot_ys[0]} {x7-58},{slot_ys[0]}", color=TEAL, sw=3.0, head="end"))
        o.append(path(f"M{x7+56},{slot_ys[3]} C{x7+74},{slot_ys[3]} {x8-74},{slot_ys[0]} {x8-58},{slot_ys[0]}", color=TEAL, sw=3.0, head="end"))
        o.append(path(f"M{x8+56},{slot_ys[0]} Q{(x8+x9)/2},{slot_ys[0]-16} {x9-58},{slot_ys[0]}", color=TEAL, sw=3.0, head="end"))

    return "".join(o)


def _wstack_bottom() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            548,
            1552,
            222,
            "5-Column Tab-RD Training Row (Request #4 · 21 Tokens · Addr Kept as RD > 64 Fallback)",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=25,
            num=2,
        )
    )

    o.append(box(38, 668, 206, 78, "IC = 5 (Drop)", sub="Replaced by IC = t", fill=SOFT_RED, stroke=CRIMSON, dash="6,4", size=23, subsize=22, tc=DRED, subc=CRIMSON))
    o.append(line(264, 658, 264, 752, color=CRIMSON, sw=2.2, dash="6,5"))

    # 5 training columns: Op, Addr (fallback!), Size, PC, RD
    cols = [
        (290, 186, "Op: 0 (R)", "1 Token", SOFT_BLUE, BLUE, NAVY),
        (512, 336, "Addr: 3,672", "11 Tok (RD > 64 Fallback)", SOFT_BLUE, BLUE, NAVY),
        (884, 180, "Size: 8B", "1 Token", SOFT_BLUE, BLUE, NAVY),
        (1100, 178, "PC: 63", "4 Tokens", SOFT_BLUE, BLUE, NAVY),
        (1314, 236, "★ RD = 3", "2 Tokens (≤ 64)", PALE_TEAL, TEAL, DTEAL),
    ]
    centers = []
    for bx, bw, lbl, sub, bg, st, tc in cols:
        centers.append(bx + bw / 2)
        o.append(box(bx, 668, bw, 78, lbl, sub=sub, fill=bg, stroke=st, sw=2.8 if "RD" in lbl else 2.0, size=24, subsize=22, tc=tc, subc=SLATE))

    for idx in range(4):
        x_end = cols[idx][0] + cols[idx][1]
        x_nxt = cols[idx + 1][0]
        o.append(line(x_end, 707, x_nxt - 2, 707, color=TEAL, sw=2.8, head="end"))

    o.append(ctext(290, 622, "P(RD | Op, Addr, Size, PC):", size=23, fill=DTEAL, bold=True, anchor="start"))
    c_rd = centers[4]
    for idx, lift in enumerate((58, 48, 38, 28)):
        c_src = centers[idx]
        o.append(path(f"M{c_src:.1f},668 Q{(c_src+c_rd)/2:.1f},{668-lift:.1f} {c_rd - 24 + idx*12:.1f},666", color=TEAL, sw=2.2, head="end"))

    return "".join(o)


def build_seq10_wstack() -> None:
    shell = _wstack_shell_and_labels()
    c14 = _wstack_cols(1, 4)
    c59 = _wstack_cols(5, 9)
    c19 = _wstack_cols(1, 9)
    bot = _wstack_bottom()

    emit("wstack_step1", shell + c14)
    emit("wstack_2step1", shell + c19)
    # Step 2: fade #1..#4 columns (x=252..834, y=62..532), keep left row labels sharp, reveal #5..#9!
    emit("wstack_step2", shell + c19 + veil(252, 62, 582, 470, rx=6))
    # Step 3: fade entire Top Card, reveal Bottom 5-Column Training Row!
    emit("wstack_step3", shell + c19 + veil(18, 12, 1552, 524) + bot)
    emit("wstack_full", shell + c19 + bot)


# ==============================================================================
# 11. Why 64 Slots (p085-086) -> v4_tabrd_64slots_step{1,2,full}.pdf
#     Step 1: Crisp Cumulative Reuse Coverage Curve (replaces 104-number wall!)
#     Step 2: Preserves Block Hits Across L1 Sizes (0.020 MAE in 2-way gem5)
# ==============================================================================
def _64slots_left() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            18,
            12,
            798,
            758,
            "Cumulative 64B Reuse Coverage (12 SPEC17 Apps)",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=25,
            num=1,
        )
    )

    px0, px1 = 128.0, 776.0
    py0, py1 = 628.0, 128.0  # 0% at 628, 100% at 128

    def ax(k: float) -> float:
        return px0 + (k / 7.0) * (px1 - px0)

    def ay(pct: float) -> float:
        return py0 - (pct / 100.0) * (py0 - py1)

    # Grid lines & Y ticks
    for yv in (0, 20, 40, 60, 80, 100):
        yy = ay(yv)
        o.append(line(px0, yy, px1, yy, color=BORDER, sw=1.5, dash="5,5" if yv > 0 else None))
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 16, yy, f"{yv}%", size=22, fill=INK, bold=True, anchor="end"))

    # Highlighted Depth 64 (4 KB) vertical column
    o.append(rect(ax(7) - 22, py1 - 14, 44, py0 - (py1 - 14), fill=PALE_AMBER, stroke="none", sw=0, rx=6, fop=0.65))

    # Shaded 12-App Min-Max Envelope Band
    band_pts = [(ax(k), ay(RD_COV_MAX[k])) for k in range(8)] + [(ax(k), ay(RD_COV_MIN[k])) for k in range(7, -1, -1)]
    o.append(poly(band_pts, fill=PALE_TEAL, stroke="none", sw=0, fop=0.68))

    # Faint individual 12-app curves
    for row in RD_COV_PCT:
        d_app = "M" + " L".join(f"{ax(k):.1f},{ay(v):.1f}" for k, v in enumerate(row))
        o.append(path(d_app, color=BLUE, sw=1.6, op=0.28))

    # Min & Max dashed boundary lines
    d_min = "M" + " L".join(f"{ax(k):.1f},{ay(v):.1f}" for k, v in enumerate(RD_COV_MIN))
    d_max = "M" + " L".join(f"{ax(k):.1f},{ay(v):.1f}" for k, v in enumerate(RD_COV_MAX))
    o.append(path(d_min, color=SLATE, sw=2.0, dash="6,5"))
    o.append(path(d_max, color=ORANGE, sw=2.0, dash="6,5"))

    # Bold 94.7% 12-App Mean Curve
    d_mean = "M" + " L".join(f"{ax(k):.1f},{ay(v):.1f}" for k, v in enumerate(RD_COV_MEAN))
    o.append(path(d_mean, color=TEAL, sw=5.0))
    for k, v in enumerate(RD_COV_MEAN):
        o.append(circle(ax(k), ay(v), 7.5 if k < 7 else 9.5, fill=TEAL if k < 7 else DTEAL, stroke=WHITE, sw=2.0))

    # Milestone numeric badges on Mean Curve (offset k=0 right of Y-axis!)
    for k in (0, 3, 5):
        v = RD_COV_MEAN[k]
        bx_m = ax(k) + 12 if k == 0 else ax(k) - 42
        by_m = ay(v) + 10 if k == 0 else ay(v) + 16
        o.append(box(bx_m, by_m, 84, 34, f"{v:.1f}%", fill=WHITE, stroke=TEAL, sw=1.8, size=22, tc=DTEAL, rx=5))

    # Prominent 94.7% Mean & 87.3%-100% Band Callout (clear of k=5 79.9% badge!)
    o.append(
        box(
            148,
            128,
            458,
            92,
            "★ Depth 64 (4 KB): 94.7% Mean",
            sub="12-App Band: 87.3% (bwaves) – 100%",
            fill=WHITE,
            stroke=TEAL,
            sw=2.8,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )
    o.append(line(606, 168, ax(7) - 12, ay(94.7) + 2, color=TEAL, sw=3.0, head="end"))

    # Axes & reconciled 0-based RD_0 / 1-based Stack Depth ticks
    o.append(line(px0, py1 - 14, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1 + 18, py0, color=SLATE, sw=2.6))
    xt_lbls = ["0\n(64B)", "1", "2", "4", "8", "16\n(1KB)", "32\n(2KB)", "64\n(4KB)"]
    for k, xlbl in enumerate(xt_lbls):
        xx = ax(k)
        o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.2))
        parts = xlbl.split("\n")
        o.append(ctext(xx, py0 + 26, parts[0], size=22, fill=DORANGE if k == 7 else INK, bold=True))
        if len(parts) > 1:
            o.append(ctext(xx, py0 + 50, parts[1], size=22, fill=DORANGE if k == 7 else SLATE, bold=(k == 7)))

    o.append(text(46, (py0 + py1) / 2, "Cumulative % of Finite Reuses", size=24, fill=NAVY, bold=True, rot=-90))
    o.append(ctext((px0 + px1) / 2 - 18, 714, "Intervening 64B Blocks Before Reuse", size=23, fill=NAVY, bold=True))
    o.append(ctext((px0 + px1) / 2 - 18, 744, "(0 = Same Block, ≤64 ≈ 4 KB Window)", size=22, fill=DTEAL, bold=True))

    return "".join(o)


def _64slots_right() -> str:
    o: list[str] = []
    o.append(
        panel_card(
            834,
            12,
            736,
            758,
            "Preserves Block Hits Across L1 Sizes (128B–4KB)",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=24,
            num=2,
        )
    )

    # Top Two-Path Summary Card (y=72..246)
    o.append(rect(850, 72, 704, 174, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9))
    o.append(ctext(868, 100, "64-Slot Stack Cutoff (64 × 64B = 4 KB)", size=24, fill=DTEAL, bold=True, anchor="start"))

    o.append(box(868, 122, 132, 48, "Slots 1..64", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6))
    o.append(ctext(1014, 146, "94.7% → Deterministic Stack S[RD]", size=23, fill=DTEAL, bold=True, anchor="start"))

    o.append(box(868, 182, 132, 48, "RD > 64 / ∞", fill=GREY2, stroke=SLATE, size=22, tc=SLATE, rx=6, pad=4))
    o.append(ctext(1014, 206, "5.3% → GPT-2 Fallback Address", size=23, fill=INK, bold=True, anchor="start"))

    # Worked 8-Capacity Hit Matrix (y=264..668)
    o.append(ctext(852, 282, "Worked Request #4 (RD = 3, Hit iff RD ≤ C):", size=23, fill=NAVY, bold=True, anchor="start"))

    cap_c = ["C=2", "C=4", "C=8", "C=16", "C=32", "C=64", "C=128", "C=256"]
    mx0, mstep = 854.0, 87.5
    for k, (bsz, cstr) in enumerate(zip(L1_SIZES, cap_c)):
        cx = mx0 + k * mstep + 39
        o.append(ctext(cx, 322, bsz, size=22, fill=NAVY, bold=True))
        o.append(ctext(cx, 348, cstr, size=22, fill=SLATE, bold=False))

    o.append(line(850, 366, 1554, 366, color=BORDER, sw=2.0))
    # Segmented vertical threshold cutline between 128B (C=2) and 256B (C=4) so row headers stay 100% uncrossed!
    cut_x = mx0 + 82.5
    o.append(line(cut_x, 306, cut_x, 366, color=TEAL, sw=2.8, dash="7,5"))

    rows = [
        (382, "1. Reference (RD = 3, Block 57)", "1 Miss + 7 Warm Hits", NAVY, SOFT_BLUE, True),
        (482, "2. ★ Tab-RD (RD = 3 → S₃[3])", "Preserves All 7 Hits", DTEAL, PALE_TEAL, True),
        (582, "3. Tab-Base (3,872 → Block 60)", "0 / 7 Warm Hits Kept", DRED, SOFT_RED, False),
    ]
    for ry, rtitle, rbadge, rcol, rbg, keep_hits in rows:
        o.append(ctext(854, ry + 14, rtitle, size=22, fill=rcol, bold=True, anchor="start"))
        o.append(box(1300, ry - 4, 252, 34, rbadge, fill=rbg, stroke=rcol, size=22, tc=rcol, rx=6))
        o.append(line(cut_x, ry + 34, cut_x, ry + 92, color=TEAL, sw=2.8, dash="7,5"))
        for k in range(8):
            bx = mx0 + k * mstep
            if k == 0:
                o.append(box(bx, ry + 36, 78, 52, "MISS", fill=GREY2, stroke=SLATE, size=22, tc=SLATE, rx=6))
            elif keep_hits:
                o.append(box(bx, ry + 36, 78, 52, "HIT", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=22, tc=DTEAL, rx=6))
            else:
                o.append(box(bx, ry + 36, 78, 52, "MISS", fill=PALE_RED, stroke=CRIMSON, sw=2.2, size=22, tc=DRED, rx=6))

    # Bottom empirical validation badge (2-way set-assoc gem5)
    o.append(
        box(
            850,
            686,
            704,
            68,
            "2-Way Set-Assoc gem5 Validation: 0.020 Active L1 MAE",
            sub="6.2× Lower Error Than HRD (0.123 MAE) Across 128B–2KB",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=NAVY,
            subbold=True,
        )
    )

    return "".join(o)


def build_seq11_64slots() -> None:
    left = _64slots_left()
    right = _64slots_right()
    emit("64slots_step1", left)
    emit("64slots_step2", left + veil(18, 12, 798, 758) + right)
    emit("64slots_full", left + right)


# ==============================================================================
# 12. Rebuilding Addresses (p087-089 + M-17) -> v4_tabrd_rebuild_step{1,2,3,full}
#     Persistent Division-of-Labor Header Strip (0.0 px shift across steps 1..3!)
#     21 Tokens, Both Path 1 & Path 0 Update Slot 1 (MRU), Packet -> gem5 L1D
# ==============================================================================
def _rebuild_hdr() -> str:
    o: list[str] = []
    # Persistent always-visible Division-of-Labor Header Strip (x=18..1570, y=8..58, h=50)
    o.append(rect(18, 8, 760, 50, fill=SOFT_BLUE, stroke="none", sw=0, rx=9))
    o.append(rect(778, 8, 792, 50, fill=SOFT_TEAL, stroke="none", sw=0, rx=9))
    o.append(rect(768, 8, 20, 50, fill=SOFT_BLUE, stroke="none", sw=0, rx=0))
    o.append(rect(778, 8, 12, 50, fill=SOFT_TEAL, stroke="none", sw=0, rx=0))
    o.append(rect(18, 8, 1552, 50, fill="none", stroke=TEAL, sw=2.4, rx=9))
    o.append(rect(18, 8, 8, 50, fill=NAVY, stroke="none", sw=0, rx=3))
    o.append(line(778, 14, 778, 52, color=SLATE, sw=2.4))
    o.append(
        ctext(
            402,
            33,
            "GPT-2's Job: Couple (Op, Size, PC → Reuse Slot) Inside Row",
            size=22,
            fill=NAVY,
            bold=True,
        )
    )
    o.append(
        ctext(
            1174,
            33,
            "64-Slot Stack's Job: Restore Exact Binary 64B Block Across Rows",
            size=22,
            fill=DTEAL,
            bold=True,
        )
    )
    return "".join(o)


def _rebuild_z1() -> str:
    o: list[str] = []
    # Zone 1: GPT-2 Output Row (x=18..368, y=110..772, h=662)
    o.append(panel_card(18, 110, 350, 662, "GPT-2 Row (t=4)", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    o.append(box(30, 166, 326, 44, "21 Tokens ([BOS]..[EOS])", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))

    # Op, Size(1), PC(4)
    o.append(rect(30, 220, 326, 98, fill=GREY2, stroke=BORDER, sw=1.6, rx=8))
    for cx, clbl, cval in ((86, "Op(1)", "0(R)"), (193, "Size(1)", "8B"), (300, "PC(4)", "63")):
        o.append(ctext(cx, 240, clbl, size=22, fill=SLATE, bold=True))
        o.append(box(cx - 46, 256, 92, 50, cval, fill=WHITE, stroke=NAVY, size=23, tc=NAVY, rx=6))

    # Predicted Seed Address (11 digits)
    o.append(rect(30, 330, 326, 198, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    o.append(ctext(193, 358, "Seed Address (11 Tok)", size=23, fill=DRED, bold=True))
    o.append(box(46, 380, 294, 58, "Ã₄ = 3,872 (Blk 60)", fill=WHITE, stroke=CRIMSON, sw=2.2, size=24, tc=DRED))
    o.append(ctext(193, 466, "+200B slip (Blk 57 → 60)", size=22, fill=CRIMSON, bold=True))
    o.append(ctext(193, 502, "Fallback if RD > 64 / ∞", size=22, fill=SLATE, bold=True))

    # Predicted Depth RD (2 digits)
    o.append(rect(30, 540, 326, 218, fill=SOFT_TEAL, stroke=TEAL, sw=2.6, rx=9))
    o.append(ctext(193, 570, "Predicted Depth (2 Tok)", size=23, fill=DTEAL, bold=True))
    o.append(box(76, 594, 234, 64, "★ RD = 03", fill=WHITE, stroke=TEAL, sw=2.6, size=26, tc=DTEAL))
    o.append(ctext(193, 688, "1-Based 64B Stack Slot", size=22, fill=DTEAL, bold=True))
    o.append(ctext(193, 724, "Worked Req #4 (Blk 57)", size=22, fill=SLATE, bold=False))

    return "".join(o)


def _rebuild_z23() -> str:
    o: list[str] = []
    # Zone 2: Path Selection (x=386..690, y=110..772, h=662)
    o.append(panel_card(386, 110, 304, 662, "Path Selection", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=2))

    # Path 0: Cold Fallback
    o.append(rect(400, 166, 276, 254, fill=SOFT_BLUE, stroke=NAVY, sw=1.8, dash="7,5", rx=9))
    o.append(ctext(538, 194, "Path 0: Cold / Far", size=23, fill=NAVY, bold=True))
    o.append(ctext(538, 224, "(RD > 64 or ∞, 5.3%)", size=22, fill=SLATE, bold=True))
    o.append(ctext(538, 262, "Keeps GPT-2 Seed Ãₜ", size=22, fill=INK, bold=False))
    o.append(line(416, 290, 660, 290, color=BORDER, sw=1.6))
    o.append(ctext(538, 318, "Status at t = 4:", size=22, fill=CRIMSON, bold=True))
    o.append(box(412, 342, 252, 58, "✗ Bypassed (3872)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED))
    o.append(line(356, 409, 400, 371, color=CRIMSON, sw=2.4, dash="6,4", head="end"))

    # Path 1: Warm Stack Hit
    o.append(rect(400, 434, 276, 324, fill=SOFT_TEAL, stroke=TEAL, sw=2.6, rx=9))
    o.append(ctext(538, 464, "Path 1: Stack Hit", size=24, fill=DTEAL, bold=True))
    o.append(ctext(538, 494, "(94.7% of Reuses)", size=22, fill=DTEAL, bold=True))
    o.append(box(412, 520, 252, 50, "1 ≤ RD ≤ min(64, |S|)", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL))
    o.append(box(412, 584, 252, 52, "RD = 3 ≤ |S₃| = 3", fill=TEAL, stroke="none", size=23, tc=WHITE))
    o.append(ctext(538, 674, "Reads Slot RD = 3", size=22, fill=INK, bold=True))
    o.append(ctext(538, 708, "& Restores Block 57", size=22, fill=DTEAL, bold=True))
    o.append(line(356, 626, 400, 626, color=TEAL, sw=3.4, head="end"))

    # Zone 3: 64-Entry Stack & 2-Way Mux (x=708..1224, y=110..772, h=662)
    o.append(panel_card(708, 110, 516, 662, "64-Slot Stack Sₜ₋₁ & Mux", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=3))

    # Path 0 wire to Mux Input 0
    o.append(line(676, 196, 1118, 196, color=NAVY, sw=2.4, dash="7,5", head="end"))
    o.append(box(728, 176, 366, 40, "Path 0: Cold Seed Ãₜ (RD > 64)", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6))

    # Stack table S_3
    o.append(ctext(758, 240, "Slot", size=22, fill=SLATE, bold=True))
    o.append(ctext(838, 240, "Blk", size=22, fill=SLATE, bold=True))
    o.append(ctext(990, 240, "Cached Addr", size=22, fill=SLATE, bold=True))

    s_rows = [
        (256, "1", "58", "3,712 (MRU)", WHITE, SLATE, INK, False),
        (308, "2", "33", "2,138", WHITE, SLATE, INK, False),
        (360, "3", "57", "3,672 (Hit)", PALE_TEAL, TEAL, DTEAL, True),
        (416, "4..64", "...", "LRU Tail (4 KB)", GREY2, BORDER, SLATE, False),
    ]
    for sy, sl, bl, ca, bg, st, tc, sel in s_rows:
        sw_r = 2.8 if sel else 1.6
        o.append(box(722, sy, 74, 46, sl, fill=bg, stroke=st, sw=sw_r, size=22, tc=tc, rx=0))
        o.append(box(796, sy, 78, 46, bl, fill=bg, stroke=st, sw=sw_r, size=22, tc=tc, rx=0))
        o.append(box(874, sy, 220, 46, ca, fill=bg, stroke=st, sw=sw_r, size=22, tc=tc, rx=0))

    # Lookup wire from Path 1 -> Slot 3 -> Mux Input 1
    o.append(path("M676,472 L696,472 L696,383 L720,383", color=TEAL, sw=3.2, head="end"))
    o.append(line(1094, 383, 1118, 383, color=TEAL, sw=3.4, head="end"))

    # 2-Way Mux Trapezoid (x=1120..1204, y=168..444)
    o.append(poly([(1120, 168), (1204, 222), (1204, 390), (1120, 444)], fill=WHITE, stroke=NAVY, sw=2.8))
    o.append(ctext(1144, 198, "0", size=24, fill=NAVY, bold=True))
    o.append(circle(1146, 383, 16, fill=PALE_TEAL, stroke=TEAL, sw=2.2))
    o.append(ctext(1146, 383, "1", size=22, fill=DTEAL, bold=True))
    o.append(ctext(1166, 294, "2-Way", size=22, fill=NAVY, bold=True))
    o.append(ctext(1166, 322, "Mux", size=22, fill=NAVY, bold=True))

    # Mux selector wire
    o.append(path("M676,512 L1162,512 L1162,418", color=TEAL, sw=2.8, head="end"))
    o.append(box(724, 490, 408, 42, "Selects 1 (Stack) iff RD ≤ 64", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6))

    # LRU Stack Update Card (EXPLICITLY stating BOTH Path 1 & Path 0 update Slot 1 MRU!)
    o.append(rect(722, 550, 436, 208, fill=SOFT_TEAL, stroke=TEAL, sw=2.4, rx=9))
    o.append(ctext(940, 578, "LRU Stack Update (S₃ → S₄)", size=23, fill=DTEAL, bold=True))
    o.append(box(736, 598, 408, 46, "Both Path 1 & Path 0 → Slot 1 (MRU)", fill=WHITE, stroke=TEAL, sw=2.0, size=22, tc=DTEAL, rx=6))
    o.append(box(736, 652, 408, 44, "S₄[1] ← 3,672 (Blk 57 Promoted)", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=22, tc=DTEAL, rx=6))
    o.append(ctext(940, 728, "S₄ = [Blk 57, Blk 58, Blk 33, ...]", size=22, fill=NAVY, bold=True))

    # Feedback wire from Mux output (x=1214, y=306) down to Stack Update Card
    o.append(line(1204, 306, 1222, 306, color=TEAL, sw=3.6))
    o.append(circle(1214, 306, 6.5, fill=TEAL, stroke="none", sw=0))
    o.append(path("M1214,306 L1214,654 L1160,654", color=TEAL, sw=3.0, head="end"))

    return "".join(o)


def _rebuild_z4() -> str:
    o: list[str] = []
    # Forward-Bus Channel below Division-of-Labor Header (y=64..104)
    o.append(path("M356,269 L372,269 L372,84 L1406,84 L1406,108", color=NAVY, sw=2.8, head="end"))
    o.append(box(470, 65, 790, 38, "Unchanged Fields Copied Forward: Op = 0 (R), Size = 8B, PC = 63", fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=6))

    # Zone 4: Output Trace & gem5 Packet (x=1242..1570, y=110..772, h=662)
    o.append(panel_card(1242, 110, 328, 662, "Output & Replay", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=4))

    o.append(line(1204, 306, 1254, 306, color=TEAL, sw=4.0, head="end"))

    f_rows = [
        (168, "IC = 4 (Row Index)", SOFT_BLUE, NAVY, NAVY),
        (222, "Op = 0 (Read)", WHITE, SLATE, INK),
        (280, "Address = 3,672", PALE_TEAL, TEAL, DTEAL),
        (344, "Size = 8B", WHITE, SLATE, INK),
        (398, "PC = 63", WHITE, SLATE, INK),
    ]
    for fy, flbl, fbg, fst, ftc in f_rows:
        fh = 52 if "Address" in flbl else 46
        o.append(box(1256, fy, 300, fh, flbl, fill=fbg, stroke=fst, sw=2.8 if "Address" in flbl else 1.8, size=23, tc=ftc, rx=6))

    o.append(
        box(
            1256,
            458,
            300,
            124,
            "Exact Block 57\n⌊3672 / 64⌋ = 57",
            sub="8 / 8 L1 Sizes Match",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )

    # Explicit Packet(tick=4, R, 3672, 8B) -> gem5 L1D (#96 & #98)
    o.append(rect(1250, 598, 312, 160, fill=SOFT_BLUE, stroke=NAVY, sw=2.2, rx=9))
    o.append(box(1256, 612, 300, 50, "Packet(tick=4, R, 3672, 8B)", fill=WHITE, stroke=NAVY, sw=2.0, size=22, tc=NAVY, rx=6, pad=4))
    o.append(line(1406, 662, 1406, 692, color=TEAL, sw=3.2, head="end"))
    o.append(box(1296, 694, 220, 50, "gem5 L1D", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=24, tc=DTEAL, rx=6))

    return "".join(o)


def build_seq12_rebuild() -> None:
    hdr = _rebuild_hdr()
    z1 = _rebuild_z1()
    z23 = _rebuild_z23()
    z4 = _rebuild_z4()
    emit("rebuild_step1", hdr + z1)
    emit("rebuild_2step1", hdr + z1 + z23)
    emit("rebuild_step2", hdr + z1 + veil(18, 110, 350, 662) + z23)
    emit("rebuild_step3", hdr + z1 + z23 + veil(18, 110, 1210, 662) + z4)
    emit("rebuild_full", hdr + z1 + z23 + z4)


# ==============================================================================
# 13. Ultra-Lean Evaluation 1/2: Setup & Synthesis Cost (p090)
#     -> v4_tabrd_eval1_setup.pdf
# ==============================================================================
def build_seq13_eval1_setup() -> None:
    o: list[str] = []

    # Col 1: 12 SPEC CPU2017 Workloads (10B skip, 10M -> 1M) (x=18..524, y=12..770)
    o.append(panel_card(18, 12, 506, 758, "12 SPEC CPU2017 Workloads", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    o.append(ctext(34, 84, "Benchmark", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(368, 84, "RD≤64", size=22, fill=DTEAL, bold=True))
    o.append(ctext(474, 84, "Ref MR", size=22, fill=NAVY, bold=True))
    o.append(line(30, 100, 512, 100, color=NAVY, sw=2.0))

    spec_rows = [
        ("600.perlbench_s", "95.3%", "0.383", False),
        ("602.gcc_s", "97.0%", "0.265", False),
        ("603.bwaves_s", "87.3%", "0.400", False),
        ("605.mcf_s", "98.3%", "0.283", False),
        ("607.cactuBSSN_s", "91.6%", "0.652", False),
        ("619.lbm_s", "95.0%", "0.576", False),
        ("620.omnetpp_s", "96.1%", "0.363", False),
        ("623.xalancbmk_s", "96.9%", "0.336", False),
        ("631.deepsjeng_s*", "100.0%", "0.063", True),
        ("638.imagick_s", "88.6%", "0.198", False),
        ("641.leela_s", "95.8%", "0.276", False),
        ("644.nab_s", "94.2%", "0.464", False),
    ]
    for idx, (bname, bcov, bmr, is_hl) in enumerate(spec_rows):
        ry = 106 + idx * 42
        bg = SOFT_AMBER if is_hl else (GREY2 if idx % 2 == 0 else WHITE)
        o.append(rect(30, ry, 482, 40, fill=bg, stroke="none", sw=0, rx=3))
        tc = DORANGE if is_hl else INK
        o.append(ctext(36, ry + 20, bname, size=22, fill=tc, bold=is_hl, anchor="start"))
        o.append(ctext(368, ry + 20, bcov, size=22, fill=DORANGE if is_hl else DTEAL, bold=True))
        o.append(ctext(474, ry + 20, bmr, size=22, fill=tc, bold=is_hl))

    o.append(line(30, 614, 512, 614, color=NAVY, sw=2.0))
    o.append(ctext(36, 638, "12-App Mean / Geo", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(368, 638, "94.7%", size=22, fill=DTEAL, bold=True))
    o.append(ctext(474, 638, "0.351", size=22, fill=NAVY, bold=True))

    o.append(
        box(
            30,
            664,
            482,
            92,
            "10B Skip → 10M Pin → 1M Synthetic",
            sub="10× Shorter Trace · 96 Scaled gem5 Runs",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )

    # Col 2: Synthesis Cost & Sweep Amortization (x=540..1074, y=12..770)
    o.append(panel_card(540, 12, 534, 758, "Synthesis Cost & Sweep Amortization", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))

    o.append(ctext(807, 86, "REaLTabFormer on NVIDIA A100-40GB GPU", size=23, fill=NAVY, bold=True))
    o.append(rect(608, 108, 24, 16, fill=SLATE, stroke="none", sw=0, rx=2))
    o.append(ctext(640, 116, "Fine-Tune (82%)", size=22, fill=INK, bold=True, anchor="start"))
    o.append(rect(848, 108, 24, 16, fill="url(#hatchSlate)", stroke=SLATE, sw=1.4, rx=2))
    o.append(ctext(880, 116, "1M Gen (18%)", size=22, fill=INK, bold=True, anchor="start"))

    # GPU horizontal bars (0..220m mapped to x=684..948 -> 1.2 px/min)
    gx0 = 684.0
    g_scale = 1.18
    gpu_bars = [
        (146, "Tab-IC", "(27 tok)", 157.3, 34.3, CRIMSON, "url(#hatchRed)", "3h 12m", DRED, False),
        (238, "★ Tab-RD", "(21 tok)", 133.7, 30.0, TEAL, "url(#hatchTeal)", "2h 43m", DTEAL, True),
        (330, "Tab-Base", "(19 tok)", 99.7, 20.5, SLATE, "url(#hatchSlate)", "2h 00m", SLATE, False),
    ]
    for gy, gname, gtok, sm, gm, scol, gfill, tot_s, tcol, is_star in gpu_bars:
        if is_star:
            o.append(rect(552, gy - 8, 510, 74, fill=SOFT_TEAL, stroke=TEAL, sw=1.8, rx=7))
        o.append(ctext(674, gy + 16, gname, size=23, fill=tcol, bold=True, anchor="end"))
        o.append(ctext(674, gy + 42, gtok, size=22, fill=SLATE, bold=False, anchor="end"))
        ws = sm * g_scale
        wg = gm * g_scale
        o.append(rect(gx0, gy + 6, ws, 46, fill=scol, stroke="none", sw=0, rx=3))
        o.append(rect(gx0 + ws, gy + 6, wg, 46, fill=gfill, stroke=scol, sw=1.8, rx=3))
        o.append(ctext(gx0 + ws / 2, gy + 29, f"{sm:.0f}m", size=22, fill=WHITE, bold=True))
        o.append(ctext(gx0 + ws + wg + 10, gy + 29, tot_s, size=23, fill=tcol, bold=True, anchor="start"))

    o.append(line(556, 418, 1058, 418, color=BORDER, sw=2.0))
    o.append(ctext(807, 448, "Workload-Cloning CPU Baselines (i9-12900)", size=23, fill=NAVY, bold=True))

    o.append(box(556, 474, 502, 68, "HRD: 55s Total (4.5s profile + 50.1s gen)", fill=SOFT_BLUE, stroke=BLUE, sw=2.0, size=23, tc=NAVY))
    o.append(box(556, 554, 502, 68, "STM: 4m 03s Total (2m 50s + 1m 13s gen)", fill=SOFT_AMBER, stroke=ORANGE, sw=2.0, size=23, tc=DORANGE))

    o.append(
        box(
            556,
            640,
            502,
            116,
            "Train Once (2h 43m A100)",
            sub="Amortize Over 96+ gem5 Config Sweeps\n(10× Faster Replay per Candidate Config)",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )

    # Col 3: Scaled gem5 Hierarchy (MSHRs & WriteBuf INSIDE L1D!) (x=1090..1570, y=12..770)
    o.append(panel_card(1090, 12, 480, 758, "Scaled gem5 Hierarchy (96 Runs)", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=3))

    o.append(box(1106, 74, 448, 66, "TrafficGen: 1M Packet Stream", sub="Packet(tick, R/W, Addr, Size)", fill=SOFT_TEAL, stroke=TEAL, sw=2.2, size=23, subsize=22, tc=DTEAL, subc=INK))
    o.append(line(1330, 140, 1330, 168, color=TEAL, sw=3.2, head="end"))

    # Non-Blocking L1D with MSHRs & WriteBuf INSIDE!
    o.append(rect(1106, 170, 448, 250, fill=SOFT_BLUE, stroke=NAVY, sw=2.6, rx=10))
    o.append(ctext(1330, 198, "Non-Blocking L1D (2-Way, 64B)", size=24, fill=NAVY, bold=True))
    o.append(box(1114, 218, 432, 52, "8 Sizes: 128B..16KB (~4KB Footprint)", fill=PALE_AMBER, stroke=AMBER, sw=2.0, size=22, tc=DORANGE))
    o.append(box(1120, 282, 204, 122, "2-Way SRAM\nHit (~2c)", sub="Set-Assoc LRU", fill=WHITE, stroke=NAVY, size=23, subsize=22, tc=NAVY))
    o.append(box(1336, 282, 204, 56, "4 MSHRs (20 tgts)", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=DORANGE))
    o.append(box(1336, 348, 204, 56, "8 Write Buffers", fill=WHITE, stroke=SLATE, size=22, tc=INK))

    o.append(line(1330, 420, 1330, 448, color=NAVY, sw=3.2, head="end"))
    o.append(box(1106, 450, 448, 56, "Coherent L2XBar Switch", fill=GREY2, stroke=NAVY, sw=2.0, size=23, tc=NAVY))
    o.append(line(1330, 506, 1330, 534, color=NAVY, sw=3.2, head="end"))

    o.append(box(1106, 536, 448, 92, "Unified L2: 256 KB (8-Way, 64B)", sub="20 MSHRs · 8 Write Buffers", fill=SOFT_TEAL, stroke=TEAL, sw=2.4, size=23, subsize=22, tc=DTEAL, subc=INK))
    o.append(line(1330, 628, 1330, 656, color=NAVY, sw=3.2, head="end"))

    o.append(box(1106, 658, 448, 98, "DDR3-1600 DRAMCtrl (8 Banks)", sub="Read Q = 32 · Write Q = 64 · FR-FCFS", fill=GREY2, stroke=NAVY, sw=2.2, size=23, subsize=22, tc=NAVY, subc=INK, subbold=True))

    emit("eval1_setup", "".join(o))


# ==============================================================================
# 14. Ultra-Lean Evaluation 2/2: Cache Miss Curves & Memory Read Latency
#     -> v4_tabrd_eval2_step{1,2,full}.pdf AND v4_tabrd_eval2_results.pdf
# ==============================================================================
def _eval2_top_row() -> str:
    o: list[str] = []

    # --- Panel 1 (Top-Left, x=18..782, y=12..382): L1 Miss-Ratio Curve (8 Sizes) ---
    o.append(panel_card(18, 12, 764, 370, "L1 Miss-Ratio Curves (MAE: 128B–2KB)", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    p1x0, p1x1 = 108.0, 756.0
    p1y0, p1y1 = 324.0, 82.0

    def x1(i: float) -> float:
        return p1x0 + (i / 7.0) * (p1x1 - p1x0)

    def y1(v: float) -> float:
        return p1y0 - v * (p1y0 - p1y1)

    o.append(rect(p1x0 - 8, p1y1 - 8, x1(4.35) - (p1x0 - 8), p1y0 - (p1y1 - 8), fill=SOFT_TEAL, stroke="none", sw=0, rx=4, fop=0.65))
    o.append(line(x1(5.0), p1y1 - 8, x1(5.0), p1y0, color=TEAL, sw=2.2, dash="6,5"))

    for yv in (0.0, 0.5, 1.0):
        yy = y1(yv)
        o.append(line(p1x0, yy, p1x1, yy, color=BORDER, sw=1.4, dash="5,5" if yv > 0 else None))
        o.append(ctext(p1x0 - 12, yy, f"{yv:.1f}", size=22, fill=INK, bold=True, anchor="end"))
    for i, slbl in enumerate(L1_SIZES):
        xx = x1(i)
        o.append(line(xx, p1y0, xx, p1y0 + 6, color=SLATE, sw=2.0))
        o.append(ctext(xx, p1y0 + 24, slbl, size=22, fill=INK, bold=True))

    o.append(line(p1x0, p1y1 - 8, p1x0, p1y0, color=SLATE, sw=2.4))
    o.append(line(p1x0, p1y0, p1x1 + 8, p1y0, color=SLATE, sw=2.4))
    o.append(text(40, (p1y0 + p1y1) / 2, "L1 MR", size=23, fill=NAVY, bold=True, rot=-90))

    c1_specs = [
        ("Tab-Base", SLATE, "8,6", "x", 3.0),
        ("Tab-IC", CRIMSON, "4,5", "v", 3.0),
        ("STM", ORANGE, "9,5", "^", 3.0),
        ("HRD", BLUE, "10,4,3,4", "D", 3.2),
        ("Ref", NAVY, None, "o", 4.0),
        ("Tab-RD", TEAL, None, "s", 4.2),
    ]
    for key, col, dsh, mk, lw in c1_specs:
        d_s = "M" + " L".join(f"{x1(i):.1f},{y1(v):.1f}" for i, v in enumerate(L1_MR[key]))
        o.append(path(d_s, color=col, sw=lw, dash=dsh))
        for i, v in enumerate(L1_MR[key]):
            o.append(marker_shape(x1(i), y1(v), mk, r=5.8, fill=col))

    # Crisp explicit metric legend box inside Panel 1 (shifted right of 1KB so zero curves touch!)
    o.append(rect(392, 64, 378, 134, fill=WHITE, stroke=BORDER, sw=1.8, rx=7, fop=0.96))
    leg1 = [
        (400, 84, NAVY, "Ref (0.227)"),
        (604, 84, BLUE, "HRD (0.123)"),
        (400, 111, TEAL, "★ Tab-RD (0.020)"),
        (604, 111, ORANGE, "STM (0.136)"),
        (400, 138, CRIMSON, "Tab-IC (0.237)"),
        (604, 138, SLATE, "Base (0.355)"),
    ]
    for lx, ly, lcol, llbl in leg1:
        o.append(circle(lx + 7, ly, 5.5, fill=lcol, stroke="none", sw=0))
        o.append(ctext(lx + 20, ly, llbl, size=22, fill=lcol if lcol in (DTEAL, TEAL, NAVY) else INK, bold=("Tab-RD" in llbl or "Ref" in llbl), anchor="start"))
    o.append(box(402, 156, 358, 34, "★ 0.020 MAE (6.2× < HRD)", fill=SOFT_TEAL, stroke=TEAL, sw=2.0, size=22, tc=DTEAL, rx=5))

    # --- Panel 2 (Top-Right, x=806..1570, y=12..382): Per-Workload L1 Error (12 SPEC17) ---
    o.append(panel_card(806, 12, 764, 370, "Per-Workload L1 Error |MR - Ref| (9/12 Wins)", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))

    p2x0, p2x1 = 896.0, 1548.0
    p2y0, p2y1 = 312.0, 82.0  # 0.0 at 312, 0.90 at 82

    def x2(i: float) -> float:
        return p2x0 + (i + 0.5) * ((p2x1 - p2x0) / 12.0)

    def y2(v: float) -> float:
        return p2y0 - (v / 0.90) * (p2y0 - p2y1)

    for yv in (0.0, 0.4, 0.8):
        yy = y2(yv)
        o.append(line(p2x0, yy, p2x1, yy, color=BORDER, sw=1.4, dash="5,5" if yv > 0 else None))
        o.append(ctext(p2x0 - 12, yy, f"{yv:.1f}", size=22, fill=INK, bold=True, anchor="end"))

    # Highlight deepsjeng (idx=8)
    o.append(rect(x2(8) - 26, p2y1 - 8, 52, p2y0 - (p2y1 - 8), fill=PALE_AMBER, stroke="none", sw=0, rx=4, fop=0.75))

    bw = 13.5
    short_12 = ["perl", "gcc", "bwav", "mcf", "cact", "lbm", "omne", "xala", "deep*", "imag", "leel", "nab"]
    for i in range(12):
        e_trd = abs(WKL_L1_MR["Tab-RD"][i] - WKL_L1_MR["Ref"][i])
        e_hrd = abs(WKL_L1_MR["HRD"][i] - WKL_L1_MR["Ref"][i])
        e_stm = abs(WKL_L1_MR["STM"][i] - WKL_L1_MR["Ref"][i])
        cx = x2(i)
        for off, ev, bcol in ((-bw, e_trd, TEAL), (0.0, e_hrd, BLUE), (bw, e_stm, ORANGE)):
            yy = y2(ev)
            o.append(rect(cx + off - bw / 2, yy, bw, p2y0 - yy, fill=bcol, stroke=WHITE, sw=0.8, rx=1.5))
        if e_trd < e_hrd:
            o.append(ctext(cx - bw, y2(e_trd) - 12, "★", size=22, fill=DTEAL, bold=True))
        o.append(ctext(cx, p2y0 + 24, short_12[i], size=22, fill=CRIMSON if i == 8 else INK, bold=(i == 8)))

    o.append(line(p2x0, p2y1 - 8, p2x0, p2y0, color=SLATE, sw=2.4))
    o.append(line(p2x0, p2y0, p2x1, p2y0, color=SLATE, sw=2.4))
    o.append(text(830, (p2y0 + p2y1) / 2, "|MR - Ref|", size=23, fill=NAVY, bold=True, rot=-90))

    # Legend + deepsjeng callout in Panel 2 (stays cleanly left of deepsjeng band!)
    o.append(rect(908, 68, 384, 88, fill=WHITE, stroke=BORDER, sw=1.8, rx=7, fop=0.95))
    o.append(ctext(922, 94, "★ Tab-RD: 9/12 Wins (0.142 MAE)", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(ctext(922, 126, "HRD: 0.177  ·  STM: 0.194 MAE", size=22, fill=NAVY, bold=True, anchor="start"))

    o.append(box(1046, 172, 240, 42, "deepsjeng (+4B init)", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=6))
    o.append(line(1286, 193, x2(8) - 18, y2(0.76), color=CRIMSON, sw=2.4, head="end"))

    return "".join(o)


def _eval2_bot_row() -> str:
    o: list[str] = []

    # --- Panel 3 (Bottom-Left, x=18..782, y=398..770): Local L2 MR = L2 Misses / L1 Misses ---
    o.append(
        panel_card(
            18,
            398,
            764,
            372,
            "Local L2 MR = L2 Misses / L1 Misses (256 KB)",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=24,
            num=3,
        )
    )

    p3x0, p3x1 = 108.0, 756.0
    p3y0, p3y1 = 710.0, 468.0

    def x3(i: float) -> float:
        return p3x0 + (i / 7.0) * (p3x1 - p3x0)

    def y3(v: float) -> float:
        return p3y0 - v * (p3y0 - p3y1)

    o.append(rect(x3(4.55), p3y1 - 8, x3(5.45) - x3(4.55), p3y0 - (p3y1 - 8), fill=PALE_AMBER, stroke="none", sw=0, rx=4, fop=0.75))

    for yv in (0.0, 0.5, 1.0):
        yy = y3(yv)
        o.append(line(p3x0, yy, p3x1, yy, color=BORDER, sw=1.4, dash="5,5" if yv > 0 else None))
        o.append(ctext(p3x0 - 12, yy, f"{yv:.1f}", size=22, fill=INK, bold=True, anchor="end"))
    for i, slbl in enumerate(L1_SIZES):
        xx = x3(i)
        o.append(line(xx, p3y0, xx, p3y0 + 6, color=SLATE, sw=2.0))
        o.append(ctext(xx, p3y0 + 24, slbl, size=22, fill=DORANGE if i == 5 else INK, bold=True))

    o.append(line(p3x0, p3y1 - 8, p3x0, p3y0, color=SLATE, sw=2.4))
    o.append(line(p3x0, p3y0, p3x1 + 8, p3y0, color=SLATE, sw=2.4))
    o.append(text(40, (p3y0 + p3y1) / 2, "Local L2 MR", size=23, fill=NAVY, bold=True, rot=-90))

    c3_specs = [
        ("Tab-Base", SLATE, "8,6", "x", 2.8),
        ("STM", ORANGE, "9,5", "^", 2.8),
        ("Tab-IC", CRIMSON, "4,5", "v", 3.2),
        ("HRD", BLUE, "10,4,3,4", "D", 3.6),
        ("Ref", NAVY, None, "o", 4.0),
        ("Tab-RD", TEAL, None, "s", 4.2),
    ]
    for key, col, dsh, mk, lw in c3_specs:
        d_s = "M" + " L".join(f"{x3(i):.1f},{y3(v):.1f}" for i, v in enumerate(L2_MR[key]))
        o.append(path(d_s, color=col, sw=lw, dash=dsh))
        for i, v in enumerate(L2_MR[key]):
            o.append(marker_shape(x3(i), y3(v), mk, r=5.8, fill=col))

    # Legend + 4KB step explanation (ends at x=508, cleanly left of rising 2KB->4KB lines!)
    o.append(rect(112, 456, 396, 134, fill=WHITE, stroke=BORDER, sw=1.8, rx=7, fop=0.96))
    o.append(ctext(124, 480, "4KB Step (L1 Filters Warm Hits):", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(124, 509, "Ref: 0.998 · ★ Tab-RD: 0.949 (4.9%)", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(ctext(124, 538, "STM: 1.000  ·  Tab-Base: 0.891", size=22, fill=SLATE, bold=True, anchor="start"))
    o.append(ctext(124, 567, "HRD: 0.033 (96.7% err) · IC: 0.174", size=22, fill=CRIMSON, bold=True, anchor="start"))

    o.append(box(592, 654, 168, 40, "HRD: 0.033", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6))
    o.append(line(592, 674, x3(5) + 12, y3(0.033) - 2, color=CRIMSON, sw=2.4, head="end"))

    # --- Panel 4 (Bottom-Right, x=806..1570, y=398..770): Unified 128B-2KB Read-Latency MAE ---
    o.append(
        panel_card(
            806,
            398,
            764,
            372,
            "Read-Latency Error |Lat - Ref| (128B–2KB MAE)",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=24,
            num=4,
        )
    )

    p4x0, p4x1 = 896.0, 1548.0
    p4y0, p4y1 = 712.0, 538.0  # 0 us at 712, 16 us at 538 (below top legend strip!)

    def x4(i: float) -> float:
        return p4x0 + (i / 7.0) * (p4x1 - p4x0)

    def y4(v: float) -> float:
        return p4y0 - (v / 16.0) * (p4y0 - p4y1)

    # Top Unified 128B-2KB Read Latency MAE Legend Strip (zero curve overlap!)
    o.append(rect(890, 456, 664, 66, fill=WHITE, stroke=BORDER, sw=1.8, rx=7, fop=0.96))
    o.append(ctext(904, 475, "★ Tab-RD: 2.72 μs", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(ctext(1148, 475, "HRD: 2.97 μs", size=22, fill=BLUE, bold=True, anchor="start"))
    o.append(ctext(1366, 475, "STM: 4.82 μs", size=22, fill=DORANGE, bold=True, anchor="start"))
    o.append(ctext(904, 504, "Tab-Base: 5.48 μs", size=22, fill=SLATE, bold=True, anchor="start"))
    o.append(ctext(1148, 504, "Tab-IC: 7.42 μs", size=22, fill=CRIMSON, bold=True, anchor="start"))
    o.append(ctext(1366, 504, "(128B–2KB MAE)", size=22, fill=NAVY, bold=False, anchor="start"))

    # Unified 5-point 128B-2KB shaded active window (matching Panel 1!)
    o.append(rect(p4x0 - 8, p4y1 - 6, x4(4.35) - (p4x0 - 8), p4y0 - (p4y1 - 6), fill=SOFT_TEAL, stroke="none", sw=0, rx=4, fop=0.65))
    o.append(line(x4(4.35), p4y1 - 6, x4(4.35), p4y0, color=TEAL, sw=2.2, dash="6,5"))

    for yv in (0, 5, 10, 15):
        yy = y4(yv)
        o.append(line(p4x0, yy, p4x1, yy, color=BORDER, sw=1.4, dash="5,5" if yv > 0 else None))
        o.append(ctext(p4x0 - 12, yy, str(yv), size=22, fill=INK, bold=True, anchor="end"))
    for i, slbl in enumerate(L1_SIZES):
        xx = x4(i)
        o.append(line(xx, p4y0, xx, p4y0 + 6, color=SLATE, sw=2.0))
        o.append(ctext(xx, p4y0 + 24, slbl, size=22, fill=INK, bold=True))

    o.append(line(p4x0, p4y1 - 6, p4x0, p4y0, color=SLATE, sw=2.4))
    o.append(line(p4x0, p4y0, p4x1 + 8, p4y0, color=SLATE, sw=2.4))
    o.append(text(830, (p4y0 + p4y1) / 2, "Lat Err (μs)", size=23, fill=NAVY, bold=True, rot=-90))

    c4_specs = [
        ("Tab-Base", SLATE, "8,6", "x", 3.0),
        ("Tab-IC", CRIMSON, "4,5", "v", 3.0),
        ("STM", ORANGE, "9,5", "^", 3.0),
        ("HRD", BLUE, "10,4,3,4", "D", 3.2),
        ("Tab-RD", TEAL, None, "s", 4.4),
    ]
    for key, col, dsh, mk, lw in c4_specs:
        errs = [abs(LAT_CFG[key][i] - LAT_CFG["Ref"][i]) for i in range(8)]
        d_s = "M" + " L".join(f"{x4(i):.1f},{y4(v):.1f}" for i, v in enumerate(errs))
        o.append(path(d_s, color=col, sw=lw, dash=dsh))
        for i, v in enumerate(errs):
            o.append(marker_shape(x4(i), y4(v), mk, r=5.8, fill=col))

    return "".join(o)


def build_seq14_eval2() -> None:
    top = _eval2_top_row()
    bot = _eval2_bot_row()
    emit("eval2_step1", top)
    emit("eval2_step2", top + veil(18, 12, 1552, 370) + bot)
    emit("eval2_full", top + bot)
    emit("eval2_results", top + bot)


# ==============================================================================
# 15. Part II Scope Limits (p093) -> v4_tabrd_limits.pdf
#     Exact Thesis §6.3 Three Honest Scope Limits (Zero false 8-16KB RD>64 claim!)
# ==============================================================================
def build_seq15_limits() -> None:
    o: list[str] = []

    # Col 1 (x=18..522): (1) 2h 43m Per-Trace A100 Fine-Tuning
    o.append(panel_card(18, 12, 504, 758, "2h 43m Per-Trace A100 Cost", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    o.append(rect(34, 76, 472, 236, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    o.append(ctext(270, 108, "Per-Trace GPT-2 Synthesis (A100 GPU)", size=23, fill=DRED, bold=True))
    o.append(rect(50, 134, 344, 58, fill=CRIMSON, stroke="none", sw=0, rx=5))
    o.append(ctext(222, 163, "133.7m Fine-Tune (82%)", size=23, fill=WHITE, bold=True))
    o.append(rect(394, 134, 96, 58, fill=PALE_AMBER, stroke=ORANGE, sw=2.0, rx=5))
    o.append(ctext(442, 163, "30m", size=23, fill=DORANGE, bold=True))
    o.append(ctext(270, 224, "Total: 2h 43m 42s per 10M Trace", size=24, fill=DRED, bold=True))
    o.append(ctext(270, 262, "(vs. 55s HRD / 4m 03s STM on CPU)", size=22, fill=SLATE, bold=True))

    o.append(rect(34, 330, 472, 204, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9))
    o.append(ctext(270, 362, "✓ Best Fit: Cache & DRAM Sweeps", size=23, fill=DTEAL, bold=True))
    o.append(box(46, 386, 448, 128, "Train Once → Replay 10× Shorter\nTrace Across 96+ Configs", sub="10× Faster per gem5 Config", fill=WHITE, stroke=TEAL, size=22, subsize=22, tc=DTEAL, subc=INK, subbold=True))

    o.append(rect(34, 552, 472, 202, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=9))
    o.append(ctext(270, 584, "✗ Outside Fit: Single-Run Suites", size=23, fill=DORANGE, bold=True))
    o.append(box(46, 608, 448, 128, "Refitting GPT-2 Across 100+ Traces\nCosts >270 GPU Hours Upfront", sub="Use HRD or Zero-Train VitaBeta", fill=WHITE, stroke=ORANGE, size=22, subsize=22, tc=INK, subc=DORANGE, subbold=True))

    # Col 2 (x=542..1046): (2) 4 KB (RD <= 64) Stack Cap & Uniform IC = t Pacing Floor
    o.append(panel_card(542, 12, 504, 758, "4 KB Stack Cap & IC=t Pacing", hfill=SOFT_AMBER, htc=DORANGE, accent=ORANGE, size=24, num=2))

    # Sub-box A: 4 KB (RD <= 64) Stack Cap
    o.append(rect(558, 76, 472, 208, fill=GREY2, stroke=NAVY, sw=2.0, rx=9))
    o.append(ctext(794, 106, "64-Slot Stack Horizon (64 × 64B = 4 KB)", size=23, fill=NAVY, bold=True))
    o.append(box(574, 128, 212, 64, "RD ≤ 64 (94.7%)", sub="Exact Stack Hit", fill=PALE_TEAL, stroke=TEAL, size=22, subsize=22, tc=DTEAL))
    o.append(box(802, 128, 212, 64, "RD > 64 (5.3%)", sub="GPT-2 Seed Addr", fill=SOFT_AMBER, stroke=ORANGE, size=22, subsize=22, tc=DORANGE))
    o.append(ctext(794, 224, "8–16 KB L1: Both Ref & Tab-RD Hit", size=22, fill=NAVY, bold=True))
    o.append(ctext(794, 254, "MR = 0.000 (Working Set Fits in L1)", size=22, fill=DTEAL, bold=True))

    # Sub-box B: True Thesis §6.3 Lim. 2 Mechanism — Uniform IC = t Pacing Floor!
    o.append(rect(558, 302, 472, 266, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    o.append(ctext(794, 332, "Uniform IC = t Pacing Removes ALU Gaps", size=23, fill=DRED, bold=True))

    o.append(ctext(574, 368, "Real Trace (Bursty ΔIC):", size=22, fill=DTEAL, bold=True, anchor="start"))
    o.append(box(574, 384, 96, 44, "Req 1", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=INK))
    o.append(box(676, 384, 232, 44, "ALU Gap (Q Drains)", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL))
    o.append(box(914, 384, 96, 44, "Req 2", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=INK))

    o.append(ctext(574, 456, "Tab-RD (Uniform IC = t, ΔIC = 1):", size=22, fill=DRED, bold=True, anchor="start"))
    for k in range(4):
        o.append(box(574 + k * 112, 472, 102, 44, f"Req {k+1}", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED))
    o.append(ctext(794, 542, "Uniform Pacing Inflates MSHR / Bus Wait", size=22, fill=CRIMSON, bold=True))

    # Empirical floor box
    o.append(
        box(
            558,
            586,
            472,
            168,
            "8–16 KB L1 Read-Latency Floor:\n4.80 μs (Tab-RD) vs. 2.14 μs (Ref)",
            sub="12-App Geo: 36.36 vs. 32.46 μs (+12.0%)",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
            subbold=True,
        )
    )

    # Col 3 (x=1066..1570): (3) Memory-Only Trace (No Instruction/Branch Stream or Spatial Strides)
    o.append(panel_card(1066, 12, 504, 758, "Memory-Only Trace Boundary", hfill=SOFT_RED, htc=DRED, accent=CRIMSON, size=24, num=3))

    o.append(rect(1082, 76, 472, 226, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    o.append(ctext(1318, 106, "No Core Instruction or Branch Stream", size=23, fill=DRED, bold=True))
    o.append(box(1098, 128, 440, 52, "5-Col Packet: (IC, Op, Addr, Size, PC)", fill=WHITE, stroke=NAVY, size=22, tc=NAVY))
    o.append(box(1098, 192, 214, 92, "✗ No Branch\nPredictor", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED))
    o.append(box(1324, 192, 214, 92, "✗ No 512-ROB\nor Reg Deps", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED))

    o.append(rect(1082, 320, 472, 248, fill=GREY2, stroke=CRIMSON, sw=2.0, rx=9))
    o.append(ctext(1318, 350, "No Spatial ΔAddr Strides on Cold Lines", size=23, fill=DRED, bold=True))
    o.append(box(1090, 374, 456, 52, "Real: Blk 57 → 58 → 59 (+1 Stride)", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL))
    o.append(box(1090, 438, 456, 52, "Tab-RD: Blk 57 → 91 → 14 (Scattered)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED))
    o.append(ctext(1318, 520, "Cannot Drive Stride / Offset Prefetchers", size=22, fill=CRIMSON, bold=True))
    o.append(ctext(1318, 548, "(Berti, Bingo, SPP) or Single-Window Init", size=22, fill=SLATE, bold=True))

    o.append(
        box(
            1082,
            586,
            472,
            168,
            "631.deepsjeng +4B Init Sweep:\n0.879 vs. 0.063 Ref MR",
            sub="Motivates Part III VitaBeta Replay",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DRED,
            subc=NAVY,
            subbold=True,
        )
    )

    emit("limits", "".join(o))


# ==============================================================================
# 16. Bridge to Part III (p094) -> v4_tabrd_bridge.pdf
#     ZERO duplication of p093! Clean Two-Target Split:
#       (a) Single-Core ChampSim (Hashed Perceptron + 512-ROB + Berti/Bingo/SPP)
#       (b) 4-Core Full-System gem5 (SkyLakeCPU + Ruby MESI + Ubuntu 24.04 + NPB-A)
# ==============================================================================
def build_seq16_bridge() -> None:
    o: list[str] = []

    # Left Zone (x=18..598): Tab-RD Memory-Controller Trace Synthesis
    o.append(
        panel_card(
            18,
            12,
            580,
            758,
            "Part II · Tab-RD: Memory-Packet Synthesis",
            hfill=SOFT_BLUE,
            htc=NAVY,
            accent=NAVY,
            size=24,
            num=1,
        )
    )

    o.append(rect(32, 76, 552, 224, fill=GREY2, stroke=NAVY, sw=2.0, rx=9))
    o.append(ctext(308, 106, "10× Shorter 1M Packet Stream Into gem5 L1D", size=23, fill=NAVY, bold=True))

    o.append(box(44, 130, 224, 74, "Long 10M Trace", sub="GPT-2 + 64B Stack", fill=SOFT_TEAL, stroke=TEAL, size=22, subsize=22, tc=DTEAL))
    o.append(line(268, 167, 298, 167, color=TEAL, sw=3.6, head="end"))
    o.append(box(300, 130, 272, 74, "1M Synthetic Packets", sub="(IC=t, Op, Addr, Sz, PC)", fill=WHITE, stroke=TEAL, sw=2.4, size=22, subsize=22, tc=DTEAL))

    for idx, (bx, bw, blbl) in enumerate(((44, 158, "L1D"), (232, 162, "256KB L2"), (424, 148, "DDR3"))):
        o.append(box(bx, 224, bw, 56, blbl, fill=SOFT_BLUE, stroke=NAVY, size=23, tc=NAVY))
        if idx < 2:
            o.append(line(bx + bw, 252, bx + bw + 28, 252, color=NAVY, sw=2.6, head="end"))

    # When Tab-RD is the Right Tool vs When Full-Core CPU Simulation is Required
    o.append(
        box(
            32,
            320,
            552,
            188,
            "✓ Ideal Regime: Fast Cache & DRAM Queue DSE",
            sub="• 10× faster cache & DRAM queue DSE\n• Replay 1M trace across 96+ gem5 configs\n• 0.020 Small-L1 MAE · 4.9% 4KB L2 error",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )

    o.append(
        box(
            32,
            528,
            552,
            224,
            "Why Core & Prefetcher DSE Needs Full Execution",
            sub="• OoO stalls depend on register & branch deps\n• Prefetchers (Berti/Bingo/SPP) need strides\n• Multi-core OpenMP needs OS + MESI",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            sw=2.4,
            size=22,
            subsize=22,
            tc=DORANGE,
            subc=INK,
            subbold=True,
        )
    )

    # Center Bridge Arrow (x=602..714, wide enough for crisp labels!)
    o.append(line(604, 391, 712, 391, color=TEAL, sw=5.5, head="end"))
    o.append(box(604, 312, 108, 60, "Full Core\nTraces", fill=SOFT_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=6, pad=4))
    o.append(box(604, 412, 108, 60, "Prune\n>80%", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=6, pad=4))

    # Right Zone (x=718..1570): Part III VitaBeta Full-Core OoO Execution Pruning
    o.append(
        panel_card(
            718,
            12,
            852,
            758,
            "Part III · VitaBeta: Full-Core OoO Execution Pruning",
            hfill=SOFT_TEAL,
            htc=DTEAL,
            accent=TEAL,
            size=24,
            num=2,
        )
    )

    o.append(
        box(
            732,
            70,
            824,
            58,
            "De-Blurs Retire-Group Stalls → Keeps <20% Transitions (0s Fit)",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.2,
            size=22,
            tc=DTEAL,
        )
    )

    # Target (a): Single-Core ChampSim + Ramulator 2.0 (y=142..442)
    o.append(rect(732, 142, 824, 300, fill=WHITE, stroke=NAVY, sw=2.4, rx=10))
    o.append(rect(732, 142, 824, 42, fill=SOFT_BLUE, stroke="none", sw=0, rx=9))
    o.append(line(734, 184, 1554, 184, color=NAVY, sw=2.0))
    o.append(ctext(1144, 163, "(a) Single-Core ChampSim + Ramulator 2.0 (126 64B Traces)", size=23, fill=NAVY, bold=True))

    # 64B Instruction Trace strip
    o.append(box(744, 196, 800, 44, "126 Traces (SPEC06/17, GAP, Server) · 64B Inst Record", fill=GREY2, stroke=BORDER, size=22, tc=INK, pad=4))

    # Exact ChampSim Pipeline (Hashed Perceptron -- ZERO TAGE!)
    p_boxes = [
        (744, 204, "Hashed\nPerceptron", SOFT_BLUE, NAVY, NAVY),
        (968, 178, "512-Entry\nOoO ROB", PALE_AMBER, ORANGE, DORANGE),
        (1166, 184, "48KB L1D\n+ Berti", SOFT_TEAL, TEAL, DTEAL),
        (1370, 174, "512KB L2C\nBingo / SPP", SOFT_TEAL, TEAL, DTEAL),
    ]
    for idx, (bx, bw, blbl, bg, st, tc) in enumerate(p_boxes):
        o.append(box(bx, 254, bw, 92, blbl, fill=bg, stroke=st, sw=2.2, size=22, tc=tc))
        if idx < 3:
            nxt_x = p_boxes[idx + 1][0]
            o.append(line(bx + bw, 300, nxt_x - 2, 300, color=NAVY, sw=2.6, head="end"))

    o.append(
        box(
            744,
            360,
            800,
            68,
            "★ 9.2× on SimPoint (5.47% Err) · Exact 1.00 Rank (SPP > Bingo > Berti)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.2,
            size=22,
            tc=DTEAL,
            pad=4,
        )
    )

    # Target (b): 4-Core Full-System gem5 (y=456..756)
    o.append(rect(732, 456, 824, 300, fill=WHITE, stroke=TEAL, sw=2.4, rx=10))
    o.append(rect(732, 456, 824, 42, fill=SOFT_TEAL, stroke="none", sw=0, rx=9))
    o.append(line(734, 498, 1554, 498, color=TEAL, sw=2.0))
    o.append(ctext(1144, 477, "(b) 4-Core Full-System gem5 (Ubuntu 24.04 on OpenMP NPB-A)", size=23, fill=DTEAL, bold=True))

    o.append(box(744, 510, 800, 44, "7 OpenMP NPB-A Workloads · LoopPoint Checkpoints + Elastic Traces", fill=GREY2, stroke=BORDER, size=22, tc=INK))

    # 4 x OoO SkyLakeCPU + Ruby MESI
    for ci in range(4):
        cx = 744 + ci * 126
        o.append(box(cx, 568, 116, 92, f"Core {ci}\nSkyLake", sub="64K L1I/D", fill=SOFT_BLUE, stroke=NAVY, size=22, subsize=22, tc=NAVY, pad=2))

    o.append(line(1240, 614, 1266, 614, color=TEAL, sw=3.0, head="end"))
    o.append(box(1268, 568, 276, 92, "Shared 2MB L2\nRuby MESI", sub="+ DDR4-2400 (3GB)", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=22, subsize=22, tc=DTEAL, subc=INK))

    o.append(
        box(
            744,
            674,
            800,
            68,
            "★ 24× Raw (5.6× on LoopPoint) · 9.6% Weighted IPC Error",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.2,
            size=22,
            tc=DTEAL,
        )
    )

    emit("bridge", "".join(o))


# ==============================================================================
# 17. Refactored Appendix Plates: S-02, S-03, M-46, M-47, M-51, M-52
# ==============================================================================
def build_seq17_appendix() -> None:
    # --- A. v4_tabrd_s02.pdf (Scope Boundary, Synthesis Cost & Part III Bridge) ---
    o: list[str] = []
    o.append(panel_card(18, 12, 812, 758, "When to Use Tab-RD vs. Full-Core Simulation", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))

    o.append(ctext(32, 84, "Design Regime", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(392, 84, "Tab-RD Behavior", size=22, fill=NAVY, bold=True, anchor="start"))
    o.append(ctext(814, 84, "Right Tool", size=22, fill=NAVY, bold=True, anchor="end"))
    o.append(line(28, 100, 818, 100, color=NAVY, sw=2.0))

    s02_rows = [
        ("Confidential Cache/DRAM DSE", "Working set ≤ 4 KB", "0.020 Small-L1 MAE", "0 raw code / addrs", "★ Tab-RD", PALE_TEAL, DTEAL),
        ("8–16 KB L1 Latency Pacing", "MR = 0.000 (fits L1)", "Uniform IC = t floor", "4.80 vs. 2.14 μs", "HRD / ΔIC Tok", WHITE, DORANGE),
        ("Beyond 4 KB Cache Tiling", "RD > 64 (5.3% tail)", "Seed Addr fallback", "18.1% 12-app L2 err", "Fenwick / VB", GREY2, DORANGE),
        ("Prefetched / Strided Sweeps", "+4B init & Berti/SPP", "Scatters cold strides", "0.879 deepsjeng MR", "VitaBeta (1c)", WHITE, CRIMSON),
        ("Multi-Core Coherence & OS", "4-thread OpenMP", "Single-thread packets", "No MESI or fences", "VitaBeta (FS)", GREY2, NAVY),
        ("100+ In-House Binaries", "Fast sweep turnaround", "2h 43m A100 / trace", "Refit per workload", "VitaBeta (0s)", WHITE, DTEAL),
    ]
    for idx, (r1, r2, b1, b2, tool, bg, bcol) in enumerate(s02_rows):
        ry = 106 + idx * 108
        o.append(rect(28, ry, 790, 102, fill=bg, stroke=BORDER, sw=1.2, rx=5))
        o.append(ctext(34, ry + 32, r1, size=22, fill=DTEAL if idx == 0 else NAVY, bold=True, anchor="start"))
        o.append(ctext(34, ry + 68, r2, size=22, fill=SLATE, bold=False, anchor="start"))
        o.append(ctext(392, ry + 32, b1, size=22, fill=bcol, bold=True, anchor="start"))
        o.append(ctext(392, ry + 68, b2, size=22, fill=INK, bold=False, anchor="start"))
        o.append(ctext(812, ry + 50, tool, size=22, fill=DTEAL if "Tab-RD" in tool or "VitaBeta" in tool else NAVY, bold=True, anchor="end"))

    # Top-Right: Per-Trace A100 Cost & Memory-Only Boundary
    o.append(panel_card(846, 12, 724, 368, "Per-Trace A100 Cost & Memory Boundary", hfill=SOFT_RED, htc=DRED, accent=CRIMSON, size=24, num=2))
    o.append(box(862, 74, 206, 114, "Client Site\nPer-Trace GPT-2", sub="Binary Stays Local", fill=SOFT_BLUE, stroke=NAVY, size=22, subsize=22, tc=NAVY))
    o.append(line(1082, 68, 1082, 194, color=CRIMSON, sw=3.2, dash="7,5"))
    o.append(line(1068, 131, 1098, 131, color=TEAL, sw=3.4, head="end"))
    o.append(box(1100, 74, 224, 114, "1M Packets\n(IC..PC)", sub="0s Vendor GPU", fill=PALE_TEAL, stroke=TEAL, size=22, subsize=22, tc=DTEAL))
    o.append(box(1338, 74, 216, 114, "✗ No Core\nPipeline", sub="No Br / 512-ROB", fill=SOFT_RED, stroke=CRIMSON, dash="6,4", size=22, subsize=22, tc=DRED))

    o.append(ctext(862, 222, "A100-40GB Cost: 2h 43m / trace (82% Fine-Tuning)", size=23, fill=DRED, bold=True, anchor="start"))
    o.append(rect(862, 248, 436, 56, fill=CRIMSON, stroke="none", sw=0, rx=5))
    o.append(ctext(1080, 276, "133.7m Fine-Tuning", size=23, fill=WHITE, bold=True))
    o.append(rect(1298, 248, 104, 56, fill=PALE_AMBER, stroke=ORANGE, sw=2.0, rx=5))
    o.append(ctext(1350, 276, "30m", size=23, fill=DORANGE, bold=True))
    o.append(box(1412, 248, 142, 56, "1× / App", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED))
    o.append(ctext(1208, 340, "Amortized Over 96+ Vendor gem5 Runs (10× Faster/Run)", size=22, fill=DTEAL, bold=True))

    # Bottom-Right: Two-Target Part III Bridge
    o.append(panel_card(846, 396, 724, 374, "Part III · VitaBeta: Two Evaluation Targets", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=3))
    o.append(
        box(
            862,
            458,
            692,
            138,
            "(a) Single-Core ChampSim (126 64B Traces)",
            sub="Hashed Perceptron + 512-ROB + Berti / Bingo / SPP\n9.23× Speedup · Exact 1.00 Prefetcher Ranking",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.2,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=INK,
            subbold=True,
        )
    )
    o.append(
        box(
            862,
            612,
            692,
            142,
            "(b) 4-Core Full-System gem5 (OpenMP NPB-A)",
            sub="4× SkyLakeCPU + Ruby MESI Booting Ubuntu 24.04\n23.9× Whole-Program Speedup (with LoopPoint)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    emit("s02", "".join(o))

    # --- B. v4_tabrd_s03.pdf (Part II Full-Chapter Summary, 0 banned 77.1%, 27/21/19 tok) ---
    s3: list[str] = []
    # Col 1: Motivation & Naive AI Failures
    s3.append(panel_card(18, 12, 496, 758, "Motivation & Naive Failures", hfill=GREY2, htc=NAVY, accent=NAVY, size=24, num=1))
    s3.append(box(32, 74, 468, 92, "10M Private Trace → 1M Synthetic", sub="(IC, Op, Addr, Size, PC) · 10× Shorter", fill=SOFT_BLUE, stroke=NAVY, size=23, subsize=22, tc=NAVY, subc=DTEAL, subbold=True))
    s3.append(ctext(34, 198, "Failure 1 (Tab-Base, 19 Tok): Digit Slip", size=23, fill=DRED, bold=True, anchor="start"))
    s3.append(box(32, 220, 216, 118, "Target: 3,672\nBlock 57 (RD=3)", sub="Warm Hit", fill=SOFT_TEAL, stroke=TEAL, size=22, subsize=22, tc=DTEAL))
    s3.append(line(248, 279, 278, 279, color=CRIMSON, sw=3.2, head="end"))
    s3.append(box(280, 220, 220, 118, "Sampled: 3,872\nBlock 60 (+200B)", sub="False Miss", fill=SOFT_RED, stroke=CRIMSON, size=22, subsize=22, tc=DRED))
    s3.append(box(32, 352, 468, 54, "L1 Miss Error: +149.3% (0.566 vs. 0.227)", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED))

    s3.append(ctext(34, 444, "Failure 2 (Tab-IC, 27 Tok): 8/27 IC Tokens", size=23, fill=DRED, bold=True, anchor="start"))
    s3.append(box(32, 466, 324, 58, "19 Core Tokens (70%)", fill=WHITE, stroke=NAVY, size=22, tc=NAVY))
    s3.append(box(362, 466, 138, 58, "8 IC (30%)", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED))
    s3.append(box(32, 540, 226, 212, "Drained Queues\n-22.8% Lat Err", sub="25.05 vs.\n32.46 μs", fill=SOFT_AMBER, stroke=ORANGE, size=22, subsize=22, tc=DORANGE, subc=INK))
    s3.append(box(274, 540, 226, 212, "Diluted Attention\n+115.9% L1 Err", sub="0.490 vs.\n0.227 MR", fill=SOFT_RED, stroke=CRIMSON, size=22, subsize=22, tc=DRED, subc=INK))

    # Col 2: Proposed Tab-RD (21 Tokens, RD <= 64)
    s3.append(panel_card(530, 12, 524, 758, "Proposed Tab-RD (21 Tok, RD ≤ 64)", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))
    s3.append(box(546, 74, 492, 92, "5-Col Row (IC = t): Op | Addr | Sz | PC | RD", sub="21 Tokens (-6 vs. Tab-IC, -28m on A100)", fill=WHITE, stroke=TEAL, sw=2.2, size=22, subsize=22, tc=DTEAL, subc=NAVY, subbold=True))
    s3.append(rect(546, 184, 492, 186, fill=SOFT_TEAL, stroke=TEAL, sw=2.4, rx=9))
    s3.append(ctext(562, 214, "Path 1 (RD ≤ 64, 94.7%): Stack Lookup", size=23, fill=DTEAL, bold=True, anchor="start"))
    for idx, slbl in enumerate(["Slot 1", "Slot 2", "3: B57", "...", "Slot 64"]):
        sel = idx == 2
        s3.append(box(560 + idx * 94, 236, 88, 62, slbl, fill=TEAL if sel else WHITE, stroke=TEAL, sw=2.2, size=22, tc=WHITE if sel else DTEAL, rx=6, pad=2))
    s3.append(ctext(792, 336, "Restores Exact Block & Promotes to S[1]", size=22, fill=DTEAL, bold=True))

    s3.append(rect(546, 386, 492, 154, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=9))
    s3.append(ctext(562, 416, "Path 0 (RD > 64 / ∞, 5.3%): Seed Fallback", size=23, fill=DORANGE, bold=True, anchor="start"))
    s3.append(box(562, 442, 240, 74, "GPT-2 Seed Addr", fill=WHITE, stroke=ORANGE, size=22, tc=DORANGE))
    s3.append(line(802, 479, 834, 479, color=TEAL, sw=3.0, head="end"))
    s3.append(box(836, 442, 186, 74, "Push to S[1]", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL))

    s3.append(ctext(792, 574, "Cumulative 64B Reuse Coverage (12 Apps)", size=23, fill=NAVY, bold=True))
    covs = [("MRU", "28.9%"), ("≤ 4", "58.1%"), ("≤ 16", "79.9%"), ("≤ 64", "94.7%")]
    for idx, (ctop, cbot) in enumerate(covs):
        s3.append(box(546 + idx * 125, 598, 117, 154, ctop, sub=cbot, fill=PALE_TEAL if idx == 3 else WHITE, stroke=TEAL, sw=2.6 if idx == 3 else 2.0, size=24, subsize=24, tc=DTEAL, subc=NAVY, subbold=True))

    # Col 3: Multi-Level Accuracy (Zero 77.1%!)
    s3.append(panel_card(1070, 12, 500, 758, "Multi-Level gem5 Accuracy", hfill=SOFT_AMBER, htc=DORANGE, accent=ORANGE, size=24, num=3))
    erows = [
        (82, "Active Small-L1 MAE (128B–2KB)", "2.0 pp", "12.3 pp", 2.0 / 15.0, 12.3 / 15.0, BLUE, "6.2× Better"),
        (246, "4KB Local L2 Filtering Error", "4.9%", "96.7%", 4.9 / 105.0, 96.7 / 105.0, BLUE, "19.7× Better"),
        (410, "8-Size L1 Geomean Error (pp)", "3.4 pp", "17.5 pp", 3.4 / 22.0, 17.5 / 22.0, CRIMSON, "0.261 vs 0.402"),
        (574, "128B–2KB Read-Latency MAE", "2.72 μs", "2.97 μs", 2.72 / 4.0, 2.97 / 4.0, BLUE, "Lowest MAE"),
    ]
    for ry, rtitle, v_trd, v_hrd, f_trd, f_hrd, hcol, badge_s in erows:
        s3.append(rect(1086, ry, 468, 148, fill=WHITE, stroke=BORDER, sw=1.8, rx=8))
        s3.append(ctext(1100, ry + 26, rtitle, size=22, fill=NAVY, bold=True, anchor="start"))
        s3.append(ctext(1196, ry + 68, "★ Tab-RD", size=22, fill=DTEAL, bold=True, anchor="end"))
        s3.append(rect(1208, ry + 50, max(18.0, 220.0 * f_trd), 34, fill=TEAL, stroke="none", sw=0, rx=4))
        s3.append(ctext(1208 + max(18.0, 220.0 * f_trd) + 10, ry + 68, v_trd, size=22, fill=DTEAL, bold=True, anchor="start"))

        s3.append(ctext(1196, ry + 114, "HRD", size=22, fill=hcol, bold=True, anchor="end"))
        s3.append(rect(1208, ry + 96, 220.0 * f_hrd, 34, fill=hcol, stroke="none", sw=0, rx=4))
        s3.append(ctext(1208 + 220.0 * f_hrd + 10, ry + 114, v_hrd, size=22, fill=hcol, bold=True, anchor="start"))
    emit("s03", "".join(s3))

    # --- C. v4_tabrd_m46.pdf (Token Sequence Length 27 / 21 / 19 & Synthesis Cost) ---
    m46: list[str] = []
    m46.append(panel_card(18, 12, 764, 758, "Row Token Sequence & Causal Attention Pairs", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))
    m46.append(box(32, 72, 736, 72, "Shared 19-Token Core = BOS(1) + 4 Fields (17 Digits) + EOS(1)", sub="BOS(1) | Op(1) | Addr(11) | Size(1) | PC(4) | EOS(1)", fill=GREY2, stroke=NAVY, size=22, subsize=22, tc=NAVY, subc=INK, subbold=True))

    m46.append(ctext(730, 172, "Pairs", size=22, fill=SLATE, bold=True))
    rails = [
        (194, "Tab-IC", "(27 tok)", 27, CRIMSON, SOFT_RED, "8 IC + 19 Core", "378", "30% of tokens spent on monotonic IC"),
        (312, "★ Tab-RD", "(21 tok)", 21, TEAL, PALE_TEAL, "19 Core + 2 RD", "231", "-6 tokens ⇒ -39% causal attention pairs"),
        (430, "Tab-Base", "(19 tok)", 19, SLATE, SOFT_BLUE, "19 Core (No RD)", "190", "Fastest GPU train, but loses 64B block ID"),
    ]
    for ry, rname, rtok, ntok, rcol, rbg, rlbl, rpairs, rnote in rails:
        m46.append(ctext(34, ry + 16, rname, size=23, fill=rcol, bold=True, anchor="start"))
        m46.append(ctext(34, ry + 44, rtok, size=22, fill=SLATE, bold=True, anchor="start"))
        ux = 186.0
        utw = 18.2
        for ti in range(ntok):
            m46.append(rect(ux + ti * utw, ry + 4, utw, 48, fill=rbg if (ntok == 27 and 1 <= ti <= 8) or (ntok == 21 and 18 <= ti <= 19) else SOFT_BLUE, stroke=rcol if (ntok == 27 and 1 <= ti <= 8) or (ntok == 21 and 18 <= ti <= 19) else NAVY, sw=1.2, rx=0))
        m46.append(box(ux + 24, ry + 10, ntok * utw - 48, 36, rlbl, fill=WHITE, stroke=rcol, size=22, tc=rcol, rx=5))
        m46.append(ctext(730, ry + 28, rpairs, size=24, fill=rcol, bold=True))
        m46.append(ctext(186, ry + 76, rnote, size=22, fill=rcol if ntok != 19 else SLATE, bold=(ntok == 21), anchor="start"))

    m46.append(line(32, 540, 768, 540, color=BORDER, sw=2.0))
    m46.append(ctext(400, 568, "Lower-Triangular Causal Self-Attention N(N+1)/2", size=23, fill=NAVY, bold=True))
    grids = [(76, 27, CRIMSON, "378 pairs", "3h 12m"), (332, 21, TEAL, "231 (-39%)", "★ 2h 43m"), (568, 19, SLATE, "190 pairs", "2h 00m")]
    for gx, gn, gcol, gp1, gp2 in grids:
        gs = 4.6
        gy0 = 594
        m46.append(rect(gx, gy0, 27 * gs, 27 * gs, fill=WHITE, stroke=BORDER, sw=1.4, dash="5,4", rx=0))
        y_off = gy0 + (27 - gn) * gs
        pts_tri = [(gx, y_off), (gx + gn * gs, y_off + gn * gs), (gx, y_off + gn * gs)]
        m46.append(poly(pts_tri, fill=PALE_TEAL if gcol == TEAL else (PALE_RED if gcol == CRIMSON else PALE_BLUE), stroke=gcol, sw=2.2))
        m46.append(ctext(gx + 13.5 * gs, 738, f"{gp1} · {gp2}", size=22, fill=gcol, bold=True))

    # Right Zone of M-46: Synthesis Time
    m46.append(panel_card(800, 12, 770, 758, "Synthesis Time: A100 GPU vs. CPU Baselines", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))
    m46.append(ctext(1185, 92, "Generative AI Synthesis Time (NVIDIA A100-40GB)", size=24, fill=NAVY, bold=True))
    for gy, gname, sm, gm, scol, gfill, tot_s, tcol, is_star in [
        (134, "Tab-IC (27)", 157.3, 34.3, CRIMSON, "url(#hatchRed)", "3h 12m (191.6m)", DRED, False),
        (234, "★ Tab-RD (21)", 133.7, 30.0, TEAL, "url(#hatchTeal)", "2h 43m (-28m)", DTEAL, True),
        (334, "Tab-Base (19)", 99.7, 20.5, SLATE, "url(#hatchSlate)", "2h 00m (120.2m)", SLATE, False),
    ]:
        if is_star:
            m46.append(rect(816, gy - 10, 738, 78, fill=SOFT_TEAL, stroke=TEAL, sw=1.8, rx=7))
        m46.append(ctext(984, gy + 29, gname, size=23, fill=tcol, bold=True, anchor="end"))
        ws, wg = sm * 1.65, gm * 1.65
        m46.append(rect(998, gy + 6, ws, 48, fill=scol, stroke="none", sw=0, rx=3))
        m46.append(rect(998 + ws, gy + 6, wg, 48, fill=gfill, stroke=scol, sw=1.8, rx=3))
        m46.append(ctext(998 + ws / 2, gy + 30, f"{sm:.1f}m", size=22, fill=WHITE, bold=True))
        m46.append(ctext(998 + ws + wg + 10, gy + 30, tot_s, size=22, fill=tcol, bold=True, anchor="start"))

    m46.append(line(816, 436, 1554, 436, color=BORDER, sw=2.0))
    m46.append(ctext(1185, 472, "Workload-Cloning CPU Baselines (Intel Core i9-12900)", size=24, fill=NAVY, bold=True))
    m46.append(box(824, 504, 722, 68, "HRD: 54.6s Total (4.5s profile + 50.1s generate)", fill=SOFT_BLUE, stroke=BLUE, sw=2.2, size=23, tc=NAVY))
    m46.append(box(824, 588, 722, 68, "STM: 4m 03s Total (2m 50s profile + 1m 13s generate)", fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, size=23, tc=DORANGE))
    m46.append(box(820, 676, 730, 74, "One-Time Client Cost → 0s Vendor GPU & 10× Faster Sweeps", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=23, tc=DTEAL))
    emit("m46", "".join(m46))

    # --- D. v4_tabrd_m47.pdf (End-to-End 4-Column Workflow, 0 712MB, Fixed STM/HRD!) ---
    m47: list[str] = []
    m47.append(box(18, 10, 1180, 44, "CLIENT / TRACE OWNER SIDE (Private Binary & Raw 10M Trace Stay Local)", fill=PALE_BLUE, stroke=NAVY, sw=2.0, size=23, tc=NAVY))
    m47.append(box(1234, 10, 336, 44, "VENDOR / EVALUATOR SIDE", fill=PALE_TEAL, stroke=TEAL, sw=2.0, size=23, tc=DTEAL))

    # 4 Columns: 1. Profiling (18..300), 2. Models (316..888), 3. Reconstruction (904..1198), 4. gem5 DSE (1234..1570)
    m47.append(panel_card(18, 64, 282, 646, "1. Profiling", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=23))
    m47.append(box(30, 124, 258, 154, "12 SPEC CPU2017\nSkip 10B Insts", sub="perlbench, gcc, mcf,\nbwaves, lbm, nab, ...", fill=WHITE, stroke=NAVY, size=23, subsize=22, tc=NAVY))
    m47.append(line(159, 278, 159, 306, color=NAVY, sw=2.8, head="end"))
    m47.append(box(30, 308, 258, 158, "Intel Pin Profiler\n10M Mem Requests", sub="5 Coupled Fields:\n(IC, Op, Addr, Sz, PC)", fill=SOFT_BLUE, stroke=BLUE, size=23, subsize=22, tc=NAVY, subc=INK))
    m47.append(line(159, 466, 159, 494, color=NAVY, sw=2.8, head="end"))
    m47.append(box(30, 496, 258, 196, "64B Stack Profiler\nBₜ = ⌊Addrₜ / 64⌋", sub="1-Based Depth RD ≤ 64\n(94.7% Coverage)", fill=SOFT_TEAL, stroke=TEAL, sw=2.2, size=23, subsize=22, tc=DTEAL, subc=INK))

    m47.append(panel_card(316, 64, 572, 646, "2. Synthesis Models & Cost", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=23))
    m47.append(ctext(602, 134, "Workload-Cloning CPU Baselines (i9-12900)", size=22, fill=NAVY, bold=True))
    m47.append(box(330, 154, 544, 82, "STM (HPCA '14) · CPU: 4m 03s", sub="Global 80-stride hash + stack filter & R/W coin", fill=WHITE, stroke=SLATE, dash="6,4", size=22, subsize=22, tc=INK))
    m47.append(box(330, 246, 544, 82, "HRD (HPCA '17) · CPU: 55s", sub="64B RD → cond. 4KB page RD + 3-state R/W", fill=WHITE, stroke=BLUE, dash="6,4", size=22, subsize=22, tc=NAVY))

    m47.append(line(330, 342, 874, 342, color=BORDER, sw=1.8))
    m47.append(ctext(602, 368, "REaLTabFormer GPT-2 (A100, 1 Row=[BOS]..[EOS])", size=22, fill=NAVY, bold=True))
    m47.append(box(330, 390, 544, 96, "★ Tab-RD (21 Tok) · A100: 2h 43m (-28m)", sub="(Op, Addr, Size, PC, RD ≤ 64) · IC ← t", fill=SOFT_TEAL, stroke=TEAL, sw=2.8, size=23, subsize=22, tc=DTEAL, subc=INK, subbold=True))
    m47.append(box(330, 498, 544, 88, "Tab-Base (19 Tok) · A100: 2h 00m", sub="(Op, Addr, Size, PC) · Raw digits, IC ← t", fill=WHITE, stroke=NAVY, size=22, subsize=22, tc=INK))
    m47.append(box(330, 598, 544, 92, "Tab-IC (27 Tok) · A100: 3h 12m", sub="(IC, Op, Addr, Size, PC) · 8 IC tok dilute attn", fill=SOFT_AMBER, stroke=ORANGE, size=22, subsize=22, tc=DORANGE))

    m47.append(panel_card(904, 64, 294, 646, "3. Reconstruction", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=23))
    m47.append(box(916, 148, 270, 168, "Profile-Sampled\nOutput", sub="i.i.d. histogram draws\n→ 1M rows\n(No PC / Size)", fill=GREY2, stroke=SLATE, dash="6,4", size=23, subsize=22, tc=INK))
    m47.append(box(916, 338, 270, 206, "★ 64-Slot Stack\nReconstruction", sub="• RD≤64: S[RD]\n• RD>64: Seed Addr\n• Both → S[1] (MRU)\n• ICₜ ← t", fill=SOFT_TEAL, stroke=TEAL, sw=2.6, size=23, subsize=22, tc=DTEAL, subc=INK))
    m47.append(box(916, 562, 270, 128, "Direct Digit Output", sub="Raw decimal Addr\n(Breaks 64B Block ID)", fill=SOFT_AMBER, stroke=ORANGE, size=22, subsize=22, tc=DORANGE))

    # Vertical IP Firewall at x=1216 + orthogonal green export path!
    m47.append(line(1216, 10, 1216, 710, color=CRIMSON, sw=3.6, dash="9,6"))
    m47.append(path("M1186,440 L1202,440 L1202,201 L1244,201", color=TEAL, sw=4.0, head="end"))

    m47.append(panel_card(1234, 64, 336, 646, "4. gem5 DSE", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=23))
    m47.append(box(1246, 124, 312, 154, "1M Synthetic Trace\n(10× Shorter)", sub="0 Raw Binary or Addrs\n0s Vendor GPU Cost", fill=SOFT_TEAL, stroke=TEAL, sw=2.4, size=23, subsize=22, tc=DTEAL, subc=INK, subbold=True))
    m47.append(line(1402, 278, 1402, 306, color=NAVY, sw=2.8, head="end"))
    m47.append(box(1246, 308, 312, 158, "Scaled gem5 Sweep\n128B–16KB L1D", sub="256KB L2 + DDR3-1600\n(10× Faster Replay)", fill=SOFT_BLUE, stroke=NAVY, size=23, subsize=22, tc=NAVY, subc=INK))
    m47.append(line(1402, 466, 1402, 494, color=TEAL, sw=2.8, head="end"))
    m47.append(box(1246, 496, 312, 196, "Fidelity vs. 10M Ref", sub="• Small-L1: 0.020 MAE\n• 4KB L2: 4.9% Err\n• 128B–2K Lat: 2.72 μs\n• 9/12 Apps Beat HRD", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=23, subsize=22, tc=DTEAL, subc=INK, subbold=True))

    m47.append(box(18, 722, 1552, 48, "Local Ground-Truth Validation Only: Raw 10M Reference Trace Replayed On-Premise in gem5", fill=GREY2, stroke=BORDER, size=22, tc=SLATE))
    emit("m47", "".join(m47))

    # --- E. v4_tabrd_m51.pdf (Read-Latency Error Across Sizes & Joint Accuracy, 0 banned 77.1%!) ---
    m51: list[str] = []
    m51.append(panel_card(18, 12, 764, 758, "Read-Latency Error Across 8 L1 Sizes", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))
    lx0, lx1 = 108.0, 754.0
    ly0, ly1 = 684.0, 268.0  # Plot cleanly below top legend band!

    def mx1(i: float) -> float:
        return lx0 + (i / 7.0) * (lx1 - lx0)

    def my1(v: float) -> float:
        return ly0 - (v / 16.0) * (ly0 - ly1)

    m51.append(rect(lx0 - 8, ly1 - 8, mx1(4.35) - (lx0 - 8), ly0 - (ly1 - 8), fill=SOFT_TEAL, stroke="none", sw=0, rx=4, fop=0.65))
    m51.append(line(mx1(4.35), ly1 - 8, mx1(4.35), ly0, color=TEAL, sw=2.2, dash="6,5"))
    for yv in (0, 4, 8, 12, 16):
        yy = my1(yv)
        m51.append(line(lx0, yy, lx1, yy, color=BORDER, sw=1.5, dash="5,5" if yv > 0 else None))
        m51.append(ctext(lx0 - 12, yy, str(yv), size=22, fill=INK, bold=True, anchor="end"))
    for i, slbl in enumerate(L1_SIZES):
        xx = mx1(i)
        m51.append(line(xx, ly0, xx, ly0 + 8, color=SLATE, sw=2.0))
        m51.append(ctext(xx, ly0 + 28, slbl, size=22, fill=INK, bold=True))
    m51.append(line(lx0, ly1 - 8, lx0, ly0, color=SLATE, sw=2.6))
    m51.append(line(lx0, ly0, lx1 + 8, ly0, color=SLATE, sw=2.6))
    m51.append(text(40, (ly0 + ly1) / 2, "Absolute Latency Error (μs)", size=24, fill=NAVY, bold=True, rot=-90))
    m51.append(ctext((lx0 + lx1) / 2, 744, "L1 Data Cache Size (64-Byte Lines)", size=23, fill=NAVY, bold=True))

    for key, col, dsh, mk, lw in [
        ("Tab-Base", SLATE, "8,6", "x", 3.2),
        ("Tab-IC", CRIMSON, "4,5", "v", 3.2),
        ("STM", ORANGE, "9,5", "^", 3.2),
        ("HRD", BLUE, "10,4,3,4", "D", 3.4),
        ("Tab-RD", TEAL, None, "s", 4.6),
    ]:
        errs = [abs(LAT_CFG[key][i] - LAT_CFG["Ref"][i]) for i in range(8)]
        d_s = "M" + " L".join(f"{mx1(i):.1f},{my1(v):.1f}" for i, v in enumerate(errs))
        m51.append(path(d_s, color=col, sw=lw, dash=dsh))
        for i, v in enumerate(errs):
            m51.append(marker_shape(mx1(i), my1(v), mk, r=6.5, fill=col))

    # Top Legend Band (y=76..250, completely above ly1=268!)
    m51.append(box(108, 76, 338, 84, "128B–2KB Active Window:\n★ Tab-RD Lowest (2.72 μs)", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=22, tc=DTEAL))
    m51.append(rect(460, 76, 302, 174, fill=WHITE, stroke=BORDER, sw=1.8, rx=7, fop=0.96))
    for idx, (llbl, lcol, lb) in enumerate([
        ("★ Tab-RD: 2.72 μs MAE", DTEAL, True),
        ("HRD: 2.97 μs MAE", BLUE, True),
        ("STM: 4.82 μs MAE", DORANGE, False),
        ("Tab-Base: 5.48 μs MAE", SLATE, False),
        ("Tab-IC: 7.42 μs MAE", CRIMSON, False),
    ]):
        m51.append(ctext(474, 102 + idx * 31, llbl, size=22, fill=lcol, bold=lb, anchor="start"))

    # Fixed 8-16KB IC=t Pacing Floor callout in 100% open upper-right plot space!
    m51.append(box(588, 280, 174, 88, "8–16KB Pacing", sub="2.66 vs 0.01 μs", fill=GREY2, stroke=NAVY, size=22, subsize=22, tc=NAVY, subc=INK, pad=4))
    m51.append(line(708, 368, 708, my1(2.66) - 10, color=NAVY, sw=2.4, head="end"))

    # Right Panel of M-51: Joint Latency Error (%) & L1 Miss Error (pp) -- ZERO banned 77.1%!
    m51.append(panel_card(806, 12, 764, 758, "Joint Read-Latency (%) & L1 Error (pp)", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))
    rx0, rx1 = 896.0, 1544.0
    ry0, ry1 = 684.0, 148.0  # 0..40 scale (both % latency error and pp L1 error fit cleanly on 0..38!)

    def mx2(i: float) -> float:
        return rx0 + (i + 0.5) * ((rx1 - rx0) / 5.0)

    def my2(v: float) -> float:
        return ry0 - (v / 40.0) * (ry0 - ry1)

    m51.append(rect(mx2(0) - 58, ry1 - 12, 116, ry0 - (ry1 - 12), fill=SOFT_TEAL, stroke="none", sw=0, rx=6, fop=0.80))
    for yv in (0, 10, 20, 30, 40):
        yy = my2(yv)
        m51.append(line(rx0, yy, rx1, yy, color=BORDER, sw=1.5, dash="5,5" if yv > 0 else None))
        m51.append(ctext(rx0 - 12, yy, str(yv), size=22, fill=INK, bold=True, anchor="end"))

    # Paired bars: Blue = 12-App Latency APE (%), Orange = Active Small-L1 MAE (pp)
    joint_data = [
        ("★ Tab-RD", 12.0, 2.0, DTEAL),
        ("HRD", 4.2, 12.3, CRIMSON),
        ("STM", 14.5, 13.6, INK),
        ("Tab-IC", 22.8, 23.7, INK),
        ("Tab-Base", 20.1, 35.5, INK),
    ]
    bw_j = 42.0
    for i, (mname, lat_pct, l1_pp, mcol) in enumerate(joint_data):
        cx = mx2(i)
        yl = my2(lat_pct)
        ym = my2(l1_pp)
        m51.append(rect(cx - bw_j - 3, yl, bw_j, ry0 - yl, fill=BLUE, stroke=WHITE, sw=1.4, rx=3))
        m51.append(rect(cx + 3, ym, bw_j, ry0 - ym, fill=ORANGE, stroke=WHITE, sw=1.4, rx=3))
        if i == 0:
            m51.append(ctext(cx - bw_j / 2 - 3, yl - 16, f"{lat_pct:.1f}%", size=22, fill=NAVY, bold=True))
            m51.append(ctext(cx + bw_j / 2 + 3, ym - 16, f"{l1_pp:.1f}pp", size=22, fill=DORANGE, bold=True))
        else:
            m51.append(ctext(cx - 4, yl - 16, f"{lat_pct:.1f}%", size=22, fill=NAVY, bold=True, anchor="end"))
            m51.append(ctext(cx + 4, ym - 16, f"{l1_pp:.1f}pp", size=22, fill=DRED if i == 1 else DORANGE, bold=True, anchor="start"))
        m51.append(ctext(cx, ry0 + 28, mname, size=22, fill=mcol, bold=(i in (0, 1))))

    m51.append(line(rx0, ry1 - 12, rx0, ry0, color=SLATE, sw=2.6))
    m51.append(line(rx0, ry0, rx1, ry0, color=SLATE, sw=2.6))
    m51.append(text(830, (ry0 + ry1) / 2, "Latency Err (%) / L1 MAE (pp)", size=24, fill=NAVY, bold=True, rot=-90))
    m51.append(ctext((rx0 + rx1) / 2, 744, "Synthesis Method (Lower Is Better on Both)", size=23, fill=NAVY, bold=True))

    m51.append(rect(912, 78, 520, 74, fill=WHITE, stroke=BORDER, sw=1.8, rx=7))
    m51.append(rect(928, 92, 24, 18, fill=BLUE, stroke="none", sw=0, rx=2))
    m51.append(ctext(960, 101, "12-App Latency Error (% vs. 32.46 μs)", size=22, fill=NAVY, bold=True, anchor="start"))
    m51.append(rect(928, 124, 24, 18, fill=ORANGE, stroke="none", sw=0, rx=2))
    m51.append(ctext(960, 133, "Active L1 Miss MAE (pp, 128B–2KB)", size=22, fill=DORANGE, bold=True, anchor="start"))

    m51.append(box(912, 174, 476, 78, "★ Joint Win: 12.0% Lat + 2.0 pp L1", sub="HRD Has 6.2× Worse L1 MAE (12.3 pp)", fill=PALE_TEAL, stroke=TEAL, sw=2.4, size=22, subsize=22, tc=DTEAL, subc=CRIMSON, subbold=True))
    emit("m51", "".join(m51))

    # --- F. v4_tabrd_m52.pdf (Archive Plate: Honest 3 Scope Limits + Two-Target CPU Bridge) ---
    m52: list[str] = []
    m52.append(panel_card(18, 12, 742, 758, "Part II · Tab-RD Three Scope Limits", hfill=SOFT_BLUE, htc=NAVY, accent=NAVY, size=24, num=1))
    lim_cards = [
        (78, "1. 2h 43m Per-Trace A100 Fine-Tuning", "133.7m GPT-2 fine-tuning + 30.0m sampling per trace\n(0s vendor GPU cost, but slow on 100+ local binaries)", SOFT_RED, CRIMSON, DRED),
        (308, "2. 4 KB Stack Cap & Uniform IC = t Floor", "64-slot stack caps exact reuse at 4 KB; uniform IC = t\npacing creates 4.80 vs. 2.14 μs floor at 8–16 KB L1", SOFT_AMBER, ORANGE, DORANGE),
        (538, "3. Memory-Only Stream (No Core / Strides)", "Omits branch/register stream & scatters cold strides\n(cannot drive OoO ROB or Berti / Bingo / SPP)", GREY2, NAVY, NAVY),
    ]
    for cy, ct, cs, bg, st, tc in lim_cards:
        m52.append(box(34, cy, 710, 210, ct, sub=cs, fill=bg, stroke=st, sw=2.3, size=24, subsize=22, tc=tc, subc=INK, subbold=True))

    m52.append(line(778, 20, 778, 762, color=BORDER, sw=2.4, dash="7,6"))

    m52.append(panel_card(796, 12, 774, 758, "Part III · VitaBeta: Two OoO CPU Targets", hfill=SOFT_TEAL, htc=DTEAL, accent=TEAL, size=24, num=2))
    m52.append(box(812, 78, 742, 82, "Prunes >80% Repeating Loop Plateaus (0s Per-Trace Training)", sub="ImputeFormer / Practical O(L) 1D-TV + Expected O(L) PELT", fill=PALE_TEAL, stroke=TEAL, sw=2.2, size=23, subsize=22, tc=DTEAL, subc=NAVY, subbold=True))
    m52.append(
        box(
            812,
            182,
            742,
            274,
            "(a) Single-Core ChampSim + Ramulator 2.0\n126 64B Traces (SPEC06/17, GAP, Server)",
            sub="• Hashed Perceptron Branch Pred + 512-Entry ROB\n• L1D Berti · L2C Bingo & SPP · DDR5-3200\n• 9.23× Speedup · Exact 1.00 Prefetcher Ranking",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.4,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=INK,
            subbold=True,
        )
    )
    m52.append(
        box(
            812,
            476,
            742,
            274,
            "(b) 4-Core Full-System gem5\nUbuntu 24.04 on 7 OpenMP NPB-A Workloads",
            sub="• 4× Out-of-Order SkyLakeCPU (4 GHz, Private 64K L1)\n• Shared 2MB L2 with Ruby Two-Level MESI Coherence\n• 23.9× Whole-Program Speedup (with LoopPoint)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
        )
    )
    emit("m52", "".join(m52))


def main() -> None:
    global STEPS_ONLY
    import sys as _sys
    builders = {
        "mot": build_seq1_mot,
        "stat": build_seq2_stat,
        "table": build_seq3_table,
        "timing": build_seq4_timing,
        "rawic": build_seq5_rawic,
        "rawaddr": build_seq6_rawaddr,
        "rc1": build_seq7_rc1,
        "rc2": build_seq8_rc2,
        "reloc": build_seq9_reloc,
        "wstack": build_seq10_wstack,
        "64slots": build_seq11_64slots,
        "rebuild": build_seq12_rebuild,
        "eval1_setup": build_seq13_eval1_setup,
        "eval2": build_seq14_eval2,
        "limits": build_seq15_limits,
        "bridge": build_seq16_bridge,
        "appendix": build_seq17_appendix,
    }
    raw_args = _sys.argv[1:]
    if "--steps-only" in raw_args:
        STEPS_ONLY = True
        raw_args = [a for a in raw_args if a != "--steps-only"]
    only = raw_args or list(builders)
    for k in only:
        builders[k]()

    print(f"\nBuilt {len(BUILT_STEMS)} PDF/SVG/PNG stems.")
    if WARNINGS:
        print(f"QA WARNINGS ({len(WARNINGS)}):")
        for w in WARNINGS:
            print("  -", w)
        raise SystemExit(1)
    print("ALL QA GATES PASSED (0 warnings, 0 Type-3 fonts).")


if __name__ == "__main__":
    main()
