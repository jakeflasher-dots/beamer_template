#!/usr/bin/env python3
"""V4 Ground-Truth & Figure-First SVG->PDF Upgrades for Part III (VitaBeta).

Generates clean 1588x782 (158.8mm x 78.2mm) vector plates in figures/v2_pdf/v4_vb_*.pdf
(and 150-DPI PNGs in figures/v2_png/v4_vb_*.png) with >=22px Liberation Sans typography,
0 Type-3 bitmap fonts, and strict progressive reveal semantics:
  - Future panels (j > s): 100% BLANK WHITE (omitted completely)
  - Past panels (j < s): faded via #FFFFFF veil at fill-opacity=0.68 (~0.32 contrast)
  - Active panels (j == s) & _full / standalone plates: 100% full contrast, 0.0 px shift

Output stem families:
  1. v4_vb_sampling_step{1,2,3}.pdf + v4_vb_sampling_full.pdf     (p096..098, M-18)
  2. v4_vb_phases_step{1,2}.pdf + v4_vb_phases_{full,merged}.pdf  (p099..100)
  3. v4_vb_warmloop_step{1,2}.pdf + v4_vb_warmloop_full.pdf       (p102..103, from fig_vb_ch4_07.pdf)
  4. v4_vb_pipeline.pdf                                           (p107, standalone)
  5. v4_vb_rob_step{1,2,3}.pdf + v4_vb_rob_full.pdf               (p108..110)
  6. v4_vb_multicore_step{1,2}.pdf + v4_vb_multicore_full.pdf     (p122..123)
"""
from __future__ import annotations

import ast
import html
import math
import random
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

VB_OPEN_FIG = ROOT.parent / "vitabeta_opening" / "figures"
NPZ_PATH = (
    ROOT.parent
    / "vitabeta_opening"
    / "papers"
    / "sota_sources_and_decks"
    / "miner2_vitabeta_real_data_bundle.npz"
)

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 22
WORD_FONT = 22
FADE_OP = 0.68

# Harmonized hkustgz-mics.sty palette (zero violet)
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


# --------------------------------------------------------- TrueType width table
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
    total = sum(cmap.get(ord(ch), fallback) for ch in s)
    return total * size / upem * 1.02


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ------------------------------------------------------------------ SVG helpers
def svg_open() -> str:
    defs = []
    for c in ARROW_COLORS:
        cid = c[1:]
        defs.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="6.8" markerHeight="6.8" orient="auto-start-reverse">'
            f'<path d="M0,0.8 L9.5,5 L0,9.2 z" fill="{c}"/></marker>'
        )
    defs.append(
        f'<pattern id="redHatch" width="12" height="12" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="12" height="12" fill="{SOFT_RED}"/>'
        f'<line x1="0" y1="0" x2="0" y2="12" stroke="{CRIMSON}" stroke-width="2.4" stroke-opacity="0.40"/>'
        f"</pattern>"
    )
    defs.append(
        f'<pattern id="greyHatch" width="10" height="10" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="10" height="10" fill="{GREY2}"/>'
        f'<line x1="0" y1="0" x2="0" y2="10" stroke="{MUTED}" stroke-width="2.0" stroke-opacity="0.45"/>'
        f"</pattern>"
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


def text(x, y, s, size=23, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT or (size < WORD_FONT and re.search(r"[A-Za-z]{3,}", s)):
        WARNINGS.append(f"font {size}px too small: {s}")
    for bad in ("!", "\u2014", "->"):
        if bad in s:
            WARNINGS.append(f"banned glyph in: {s}")
    if "splice" in s.lower():
        WARNINGS.append(f"banned word 'splice' in: {s}")
    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (
        f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
        f'font-size="{size}"{wt}{it} fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>'
    )


def ctext(cx, cy, s, size=23, fill=INK, bold=False, **kw):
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


def badge(cx, cy, r, label, fill=NAVY, tc=WHITE, size=22):
    return circle(cx, cy, r, fill=fill, stroke="none", sw=0) + ctext(cx, cy, label, size=size, fill=tc, bold=True)


def annular_sector(cx, cy, r_in, r_out, a1_deg, a2_deg, fill, stroke, sw=2.0):
    a1 = math.radians(a1_deg)
    a2 = math.radians(a2_deg)
    x1i, y1i = cx + r_in * math.cos(a1), cy - r_in * math.sin(a1)
    x2i, y2i = cx + r_in * math.cos(a2), cy - r_in * math.sin(a2)
    x2o, y2o = cx + r_out * math.cos(a2), cy - r_out * math.sin(a2)
    x1o, y1o = cx + r_out * math.cos(a1), cy - r_out * math.sin(a1)
    large = 1 if abs(a2_deg - a1_deg) > 180 else 0
    d = (
        f"M{x1i:.1f},{y1i:.1f} "
        f"A{r_in:.1f},{r_in:.1f} 0 {large},0 {x2i:.1f},{y2i:.1f} "
        f"L{x2o:.1f},{y2o:.1f} "
        f"A{r_out:.1f},{r_out:.1f} 0 {large},1 {x1o:.1f},{y1o:.1f} Z"
    )
    return path(d, color=stroke, sw=sw, fill=fill)


def box(
    x,
    y,
    w,
    h,
    label="",
    fill=WHITE,
    stroke=SLATE,
    size=23,
    tc=INK,
    bold=True,
    rx=8,
    sw=2.2,
    sub=None,
    subsize=22,
    subc=None,
    dash=None,
):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)]
    lines = label.split("\n") if label else []
    lh = size * 1.15
    sub_h = subsize * 1.16 if sub else 0.0
    tot = len(lines) * lh + sub_h
    cy = y + h / 2 - tot / 2 + lh / 2
    for ln in lines:
        if tw(ln, size, bold) > w - 8:
            WARNINGS.append(f"overflow box w={w:.0f}: '{ln}' ({tw(ln, size, bold):.0f}px)")
        out.append(ctext(x + w / 2, cy, ln, size=size, fill=tc, bold=bold))
        cy += lh
    if sub:
        cy = cy - lh / 2 + sub_h / 2 + 2
        if tw(sub, subsize, False) > w - 8:
            WARNINGS.append(f"overflow sub w={w:.0f}: '{sub}' ({tw(sub, subsize, False):.0f}px)")
        out.append(ctext(x + w / 2, cy, sub, size=subsize, fill=subc or SLATE, bold=False))
    return "".join(out)


def hdr_band(x, y, w, title, fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=25, badge_txt=None, badge_bg=WHITE, badge_tc=NAVY):
    out = [
        rect(x, y, w, 46, fill=fill, stroke="none", sw=0, rx=10),
        line(x + 4, y + 46, x + w - 4, y + 46, color=accent, sw=2.8),
    ]
    if badge_txt:
        bw = max(92.0, tw(badge_txt, 22, True) + 22)
        if tw(title, size, True) > w - bw - 32:
            WARNINGS.append(f"overflow hdr+badge w={w:.0f}: '{title}'")
        out.append(text(x + 18, y + 32, title, size=size, fill=tc, bold=True, anchor="start"))
        out.append(box(x + w - bw - 10, y + 6, bw, 34, badge_txt, fill=badge_bg, stroke=accent, size=22, tc=badge_tc, rx=6, sw=1.8))
    else:
        if tw(title, size, True) > w - 16:
            WARNINGS.append(f"overflow hdr w={w:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
        out.append(ctext(x + w / 2, y + 23, title, size=size, fill=tc, bold=True))
    return "".join(out)


def emit(stem: str, body: str) -> Path:
    svg_path = SVG_DIR / f"v4_vb_{stem}.svg"
    pdf_path = PDF_DIR / f"v4_vb_{stem}.pdf"
    png_prefix = PNG_DIR / f"v4_vb_{stem}"
    svg_path.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)], check=True)
    fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type 3 font detected in {pdf_path.name}")
    print(f"Built {pdf_path.name} (Type3={type3})")
    return pdf_path


def _read_npz_array(zf: zipfile.ZipFile, key: str) -> list[float]:
    raw = zf.read(key)
    ver = raw[6]
    if ver == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    hdr = ast.literal_eval(raw[off : off + hlen].decode("latin1").strip())
    payload = raw[off + hlen :]
    fmt = {"<f8": "d", "<f4": "f", "<i8": "q", "<i4": "i"}[hdr["descr"]]
    n = len(payload) // struct.calcsize(fmt)
    return [float(v) for v in struct.unpack(f"<{n}{fmt}", payload)]


# ==============================================================================
# FAMILY 1: Sampling Background (p094..096, M-18) -> v4_vb_sampling_step{1,2,3}, _full
# ==============================================================================
def _sampling_banner() -> str:
    o: list[str] = []
    # Left capsule: Macro Sampling (SimPoint / LoopPoint)
    lx, lw = 18.0, 816.0
    l_bold = "Macro Sampling (SimPoint / LoopPoint): "
    l_reg = "Pick 500M Slices Across 100B+ App"
    if tw(l_bold, 22, True) + tw(l_reg, 22, False) > lw - 12:
        WARNINGS.append("overflow sampling_banner left")
    o.append(rect(lx, 6, lw, 44, fill=SOFT_BLUE, stroke=NAVY, sw=2.2, rx=9))
    o.append(
        f'<text xml:space="preserve" x="{lx + lw / 2:.1f}" y="{28 + 0.35 * 22:.1f}" '
        f'font-family="{FONT}" font-size="22" text-anchor="middle">'
        f'<tspan font-weight="bold" fill="{NAVY}">{esc(l_bold)}</tspan>'
        f'<tspan fill="{INK}">{esc(l_reg)}</tspan></text>'
    )
    # Multiplication connector
    o.append(ctext(848, 28, "\u00d7", size=26, fill=NAVY, bold=True))
    # Right capsule: Intra-Slice Pruning (VitaBeta)
    rx0, rw = 862.0, 708.0
    r_bold = "Intra-Slice Pruning (VitaBeta): "
    r_reg = "Keep <20% Phase Shifts Inside Slice"
    if tw(r_bold, 22, True) + tw(r_reg, 22, False) > rw - 12:
        WARNINGS.append("overflow sampling_banner right")
    o.append(rect(rx0, 6, rw, 44, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9))
    o.append(
        f'<text xml:space="preserve" x="{rx0 + rw / 2:.1f}" y="{28 + 0.35 * 22:.1f}" '
        f'font-family="{FONT}" font-size="22" text-anchor="middle">'
        f'<tspan font-weight="bold" fill="{DTEAL}">{esc(r_bold)}</tspan>'
        f'<tspan fill="{INK}">{esc(r_reg)}</tspan></text>'
    )
    return "".join(o)


def _sampling_row_a() -> str:
    o: list[str] = []
    o.append(rect(18, 58, 1552, 228, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 58, 1552, "(a) SimPoint (Sherwood '02, Hamerly '04): Single-Thread Region Sampling", SOFT_BLUE, NAVY, NAVY))

    # 1. Program Stream (34..228)
    o.append(rect(34, 112, 194, 162, fill=WHITE, stroke=NAVY, sw=2.2, rx=9))
    o.append(ctext(131, 138, "Program Stream", size=23, fill=NAVY, bold=True))
    for i in range(5):
        o.append(rect(46 + i * 34, 162, 34, 34, fill=SOFT_BLUE, stroke=NAVY, sw=1.6, rx=0))
    o.append(ctext(131, 238, "100B+ insts", size=23, fill=INK, bold=False))
    o.append(line(230, 193, 250, 193, color=NAVY, sw=2.8, head="end"))

    # 2. Fixed Slices (254..456)
    o.append(rect(254, 112, 202, 162, fill=WHITE, stroke=NAVY, sw=2.2, rx=9))
    o.append(ctext(355, 138, "Fixed Slices", size=23, fill=NAVY, bold=True))
    cols_s = [SOFT_BLUE, PALE_AMBER, SOFT_BLUE, PALE_TEAL]
    for i, col_s in enumerate(cols_s):
        o.append(rect(268 + i * 44, 162, 38, 34, fill=col_s, stroke=NAVY, sw=1.6, rx=3))
    o.append(ctext(355, 238, "100M\u2013500M each", size=22, fill=SLATE, bold=False))
    o.append(line(458, 193, 478, 193, color=NAVY, sw=2.8, head="end"))

    # 3. Code-Block Counts (BBV) (482..784)
    o.append(rect(482, 112, 302, 162, fill=WHITE, stroke=NAVY, sw=2.2, rx=9))
    o.append(ctext(633, 138, "Code-Block Counts (BBV)", size=22, fill=NAVY, bold=True))
    bh_list = [26, 44, 18, 38, 24]
    for i, bh in enumerate(bh_list):
        o.append(rect(544 + i * 38, 204 - bh, 26, bh, fill=PALE_BLUE, stroke=BLUE, sw=1.8, rx=2))
    o.append(ctext(633, 238, "Execution frequency", size=22, fill=SLATE, bold=False))
    o.append(line(786, 193, 806, 193, color=NAVY, sw=2.8, head="end"))

    # 4. 15-D Random Projection (810..1058)
    o.append(rect(810, 112, 248, 162, fill=SOFT_BLUE, stroke=BLUE, sw=2.2, rx=9))
    o.append(ctext(934, 138, "15-D Random Proj.", size=23, fill=NAVY, bold=True))
    o.append(box(822, 160, 224, 46, "k-Means Centroids", fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=6, sw=1.8))
    o.append(ctext(934, 240, "Closest slice = rep.", size=22, fill=SLATE, bold=False))
    o.append(line(1060, 193, 1080, 193, color=NAVY, sw=2.8, head="end"))

    # 5. Two Mini Plots (1084..1554): Projected Clusters + Cluster Knee (k*=4)
    o.append(rect(1084, 112, 470, 162, fill=WHITE, stroke=BORDER, sw=2.0, rx=9))
    # Mini Plot 1: k-Means Centroids (x=1116..1286, y=148..238)
    o.append(ctext(1201, 132, "k-Means Centroids", size=22, fill=NAVY, bold=True))
    o.append(line(1118, 148, 1118, 238, color=SLATE, sw=2.2))
    o.append(line(1118, 238, 1286, 238, color=SLATE, sw=2.2))
    o.append(ctext(1201, 257, "15-D Space", size=22, fill=SLATE, bold=False))
    rng = random.Random(42)
    c_specs = [(1154, 172, NAVY), (1230, 166, TEAL), (1170, 214, ORANGE), (1250, 210, CRIMSON)]
    for ccx, ccy, ccol in c_specs:
        for _ in range(7):
            px = ccx + rng.gauss(0, 10)
            py = ccy + rng.gauss(0, 8)
            o.append(circle(px, py, 3.6, fill=ccol, stroke="none", sw=0))
        o.append(poly([(ccx, ccy - 8), (ccx + 8, ccy), (ccx, ccy + 8), (ccx - 8, ccy)], fill=WHITE, stroke=ccol, sw=2.6))

    # Mini Plot 2: Cluster Knee (k*=4) (x=1336..1526, y=148..238)
    o.append(ctext(1431, 132, "Cluster Knee (k*=4)", size=22, fill=DRED, bold=True))
    o.append(line(1336, 148, 1336, 238, color=SLATE, sw=2.2))
    o.append(line(1336, 238, 1526, 238, color=SLATE, sw=2.2))
    o.append(ctext(1431, 257, "Clusters k", size=22, fill=SLATE, bold=False))
    bic_vals = [0.08, 0.34, 0.62, 0.84, 0.88, 0.90, 0.91]
    bpts = [(1346 + i * 28, 234 - v * 80) for i, v in enumerate(bic_vals)]
    o.append(line(1336, bpts[3][1], 1526, bpts[3][1], color=ORANGE, sw=1.8, dash="5,4"))
    o.append(path("M" + " L".join(f"{bx:.1f},{by:.1f}" for bx, by in bpts), color=NAVY, sw=3.2))
    for bx, by in bpts:
        o.append(circle(bx, by, 4.2, fill=NAVY, stroke=WHITE, sw=1.2))
    o.append(circle(bpts[3][0], bpts[3][1], 8.5, fill=WHITE, stroke=CRIMSON, sw=3.0))
    o.append(ctext(1444, 204, "BIC Knee", size=22, fill=CRIMSON, bold=True))
    return "".join(o)


def _sampling_row_b() -> str:
    o: list[str] = []
    o.append(rect(18, 298, 1552, 228, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 298, 1552, "(b) BarrierPoint (Carlson '14): Inter-Barrier Multi-Thread Sampling", SOFT_AMBER, DORANGE, ORANGE))

    # Left: 4-Thread Parallel Barrier Timeline (34..518)
    o.append(rect(34, 352, 484, 162, fill=WHITE, stroke=BORDER, sw=2.0, rx=9))
    o.append(text(48, 378, "Parallel Barrier Timeline (T0..T3):", 23, NAVY, True, "start"))
    t_specs = [(0, 398, 134, 150), (1, 422, 110, 128), (2, 446, 152, 114), (3, 470, 122, 142)]
    bx1, bx2, bx3 = 94, 266, 438
    for tid, ty, w1, w2 in t_specs:
        o.append(ctext(62, ty, f"T{tid}", size=22, fill=INK, bold=True))
        o.append(rect(bx1, ty - 8, w1, 16, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=0))
        o.append(rect(bx1 + w1, ty - 8, (bx2 - bx1) - w1, 16, fill="url(#greyHatch)", stroke=BORDER, sw=1.4, rx=0))
        o.append(rect(bx2, ty - 8, w2, 16, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=0))
        o.append(rect(bx2 + w2, ty - 8, (bx3 - bx2) - w2, 16, fill="url(#greyHatch)", stroke=BORDER, sw=1.4, rx=0))
    for bx, blbl in ((bx1, "B1"), (bx2, "B2"), (bx3, "B3")):
        o.append(line(bx, 386, bx, 484, color=ORANGE, sw=3.4))
        o.append(ctext(bx, 498, blbl, size=22, fill=DORANGE, bold=True))
    o.append(text(490, 440, "Sync", 22, DORANGE, True, rot=-90))

    o.append(line(520, 433, 546, 433, color=ORANGE, sw=2.8, head="end"))

    # Middle: Inter-Barrier Signature (Per-Thread BBV + Reuse-Distance Profile) (550..1026)
    o.append(rect(550, 352, 476, 162, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=9))
    o.append(ctext(788, 378, "Inter-Barrier Signature", size=24, fill=DORANGE, bold=True))
    o.append(rect(564, 396, 180, 72, fill=WHITE, stroke=BLUE, sw=1.8, rx=6))
    o.append(ctext(654, 415, "Per-Thread BBV", size=22, fill=NAVY, bold=True))
    for i, bh in enumerate((18, 28, 12, 24, 20)):
        o.append(rect(582 + i * 29, 460 - bh, 19, bh, fill=PALE_BLUE, stroke=BLUE, sw=1.4, rx=1))

    o.append(rect(754, 396, 258, 72, fill=WHITE, stroke=TEAL, sw=1.8, rx=6))
    o.append(ctext(883, 415, "Reuse-Distance Profile", size=22, fill=DTEAL, bold=True))
    o.append(path("M772,460 L810,436 L850,444 L898,454 L992,462", color=TEAL, sw=3.0))
    o.append(ctext(788, 493, "Clusters epochs across barrier pairs", size=22, fill=INK, bold=False))

    # Right: Why BarrierPoint Falls Short (1040..1554)
    o.append(rect(1040, 352, 514, 162, fill=SOFT_RED, stroke=CRIMSON, sw=2.0, rx=9))
    o.append(text(1056, 378, "Why BarrierPoint Falls Short:", 24, DRED, True, "start"))
    o.append(rect(1054, 394, 486, 50, fill=WHITE, stroke=CRIMSON, sw=1.8, rx=7))
    o.append(badge(1080, 419, 17, "1", fill=CRIMSON))
    o.append(text(1108, 427, "Fails on lock-free & tasking apps", 23, DRED, True, "start"))

    o.append(rect(1054, 452, 486, 50, fill=WHITE, stroke=ORANGE, sw=1.8, rx=7))
    o.append(badge(1080, 477, 17, "2", fill=ORANGE))
    o.append(text(1108, 485, "Unbounded span (billions of insts)", 23, DORANGE, True, "start"))
    return "".join(o)


def _sampling_row_c() -> str:
    o: list[str] = []
    o.append(rect(18, 538, 1552, 236, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 538, 1552, "(c) LoopPoint (Sabu '22): Loop-Aligned Regions, Still ~5 Hours / Slice", SOFT_TEAL, DTEAL, TEAL))

    # Left: Spin-Loop Mask + Loop-Aligned Multi-Thread Region (34..624)
    o.append(rect(34, 592, 590, 170, fill=WHITE, stroke=TEAL, sw=2.2, rx=9))
    o.append(text(50, 618, "Spin-Loop Mask + Loop-Aligned Cuts:", 23, DTEAL, True, "start"))
    for tid, ty, w_work in ((0, 642, 164), (1, 666, 134), (2, 690, 178)):
        o.append(ctext(60, ty, f"T{tid}", size=22, fill=NAVY, bold=True))
        o.append(rect(84, ty - 8, w_work, 16, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=2))
        o.append(rect(84 + w_work, ty - 8, 198 - w_work, 16, fill="url(#redHatch)", stroke=CRIMSON, sw=1.5, rx=0))
        o.append(rect(282, ty - 8, 126, 16, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=2))
    o.append(line(84, 630, 84, 704, color=TEAL, sw=3.0))
    o.append(line(282, 630, 282, 704, color=TEAL, sw=3.0, dash="6,4"))
    o.append(line(408, 630, 408, 704, color=TEAL, sw=3.0))
    o.append(box(420, 628, 190, 76, "Mask Spin-Wait\nLibraries", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6, sw=1.8))
    o.append(ctext(329, 738, "Concatenated BBVs \u2192 <PC, count> region", size=23, fill=INK, bold=True))

    o.append(line(626, 677, 654, 677, color=CRIMSON, sw=3.2, head="end"))

    # Right: Visual 3-Tier Scale Bar (658..1554) answering "Still 5 Hours"
    o.append(rect(658, 592, 896, 170, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    # Tier 1: 100B+ Full Binary
    o.append(text(674, 624, "1. Full App", 23, NAVY, True, "start"))
    o.append(box(828, 602, 708, 36, "100B+ Instructions (Weeks in Cycle Sim)", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=5, sw=1.8))
    # Tier 2: Sampled Region (400M / 500M)
    o.append(text(674, 677, "2. 1 Region", 23, DTEAL, True, "start"))
    o.append(box(828, 652, 358, 38, "400M\u2013500M Inst Slice", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=5, sw=2.0))
    o.append(text(1200, 678, "@ ~30 KIPS cycle sim", 23, DORANGE, True, "start"))
    # Tier 3: Bottleneck Meter (~5.0 Hours / Slice)
    o.append(text(674, 733, "3. Sim Cost", 23, DRED, True, "start"))
    o.append(box(828, 706, 708, 44, "Still ~5.0 Hours / Slice \u00b7 Days Across N Configs", fill=PALE_RED, stroke=CRIMSON, size=24, tc=DRED, rx=6, sw=2.4))
    return "".join(o)


def build_family1_sampling() -> None:
    ban = _sampling_banner()
    ra = _sampling_row_a()
    rb = _sampling_row_b()
    rc = _sampling_row_c()
    emit("sampling_step1", ban + ra)
    emit("sampling_step2", ban + ra + veil(18, 58, 1552, 228) + rb)
    emit("sampling_step3", ban + ra + veil(18, 58, 1552, 228) + rb + veil(18, 298, 1552, 228) + rc)
    emit("sampling_full", ban + ra + rb + rc)


# ==============================================================================
# FAMILY 2: Working-Set Phases & Ordered Splice (p099..100)
#   -> v4_vb_phases_step{1,2}.pdf + v4_vb_phases_full.pdf + v4_vb_phases_merged.pdf
# ==============================================================================
def _draw_tag_strip(x: float, y: float, cells: list[tuple[str, str, str]], cw: float = 42.0, ch: float = 34.0) -> str:
    out: list[str] = []
    for i, (lbl, bg, st) in enumerate(cells):
        cx = x + i * (cw + 3)
        out.append(box(cx, y, cw, ch, lbl, fill=bg, stroke=st, size=22, tc=INK, rx=3, sw=1.8))
    return "".join(out)


def _phases_top() -> str:
    o: list[str] = []
    o.append(rect(18, 12, 1552, 386, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(
        hdr_band(
            18,
            12,
            1552,
            "(a) Inside One 500M Slice: Brief Phase Shifts (<20%) vs. Steady Warm Loops (>80%)",
            SOFT_BLUE,
            NAVY,
            NAVY,
        )
    )

    # Row 1: Phase Tape (y=72..120)
    o.append(text(36, 104, "Slice Timeline:", 24, NAVY, True, "start"))
    tx0 = 224.0
    # W1: Loop A Entry (224..424)
    o.append(box(tx0, 72, 200, 46, "W1: Entry (<20%)", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4, sw=2.2))
    # Steady Loop A (424..894)
    o.append(box(424, 72, 470, 46, "Steady Loop A (>80%: Iter 10 .. 1,000)", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=0, sw=2.0))
    for dx in (510, 606, 702, 798):
        o.append(line(dx, 72, dx, 118, color=TEAL, sw=1.5, dash="5,4", op=0.55))
    # W2: Shift A -> B (894..1084)
    o.append(box(894, 72, 190, 46, "W2: Shift A\u2192B", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=0, sw=2.2))
    # Steady Loop B (1084..1414)
    o.append(box(1084, 72, 330, 46, "Steady Loop B (>80%)", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=0, sw=2.0))
    # W3: Shift C (1414..1552)
    o.append(box(1414, 72, 138, 46, "W3: Shift", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4, sw=2.2))

    # Row 2: Working-Set Miss & Retraining Waveform (y=132..268)
    o.append(text(36, 204, "Miss / Turnover:", 24, NAVY, True, "start"))
    o.append(rect(224, 130, 1328, 138, fill=WHITE, stroke=BORDER, sw=1.8, rx=6))
    o.append(rect(226, 132, 188, 134, fill=SOFT_AMBER, stroke="none", sw=0, rx=4))
    o.append(rect(894, 132, 190, 134, fill=SOFT_AMBER, stroke="none", sw=0, rx=0))
    o.append(rect(1414, 132, 136, 134, fill=SOFT_AMBER, stroke="none", sw=0, rx=4))
    o.append(line(228, 250, 1548, 250, color=BORDER, sw=1.8))

    wave = (
        "M230,152 L254,144 L282,160 L310,148 L344,186 L380,226 L414,238 "
        "L894,238 "
        "L916,150 L944,164 L972,146 L1012,192 L1052,228 L1084,238 "
        "L1414,238 "
        "L1440,156 L1476,170 L1516,214 L1546,232"
    )
    o.append(path(wave, color=NAVY, sw=4.2))
    o.append(box(490, 152, 328, 44, "Warm Hits & Locked Strides", fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=6, sw=1.8))
    o.append(box(910, 208, 158, 42, "Evict + Refill", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6, sw=1.8))

    # Row 3: Visual Cache-Way Residency Strips at 3 Checkpoints (y=282..382)
    o.append(text(36, 336, "Cache Tags:", 24, NAVY, True, "start"))
    # Strip 1 under W1 (x=224)
    c_w1 = [("A0", PALE_AMBER, ORANGE), ("A1", PALE_AMBER, ORANGE), ("A2", PALE_TEAL, TEAL), ("A3", PALE_TEAL, TEAL), ("P0", PALE_BLUE, BLUE), ("--", GREY2, BORDER)]
    o.append(_draw_tag_strip(224, 286, c_w1, cw=44, ch=36))
    o.append(ctext(358, 344, "Initial working-set fill", size=22, fill=DORANGE, bold=True))

    # Strip 2 under Steady Loop A (x=548)
    c_loop = [("A0", PALE_TEAL, TEAL), ("A1", PALE_TEAL, TEAL), ("A2", PALE_TEAL, TEAL), ("A3", PALE_TEAL, TEAL), ("P0", PALE_BLUE, BLUE), ("P1", PALE_BLUE, BLUE)]
    o.append(_draw_tag_strip(548, 286, c_loop, cw=44, ch=36))
    o.append(ctext(682, 344, "Iter 10 \u2248 Iter 1,000 (unchanged)", size=22, fill=DTEAL, bold=True))

    # Strip 3 under W2 -> Loop B (x=964)
    c_w2 = [("B0", PALE_AMBER, ORANGE), ("B1", PALE_AMBER, ORANGE), ("A2", PALE_TEAL, TEAL), ("B2", PALE_RED, CRIMSON), ("Q0", PALE_BLUE, BLUE), ("B3", PALE_AMBER, ORANGE)]
    o.append(_draw_tag_strip(964, 286, c_w2, cw=44, ch=36))
    o.append(ctext(1098, 344, "Phase-B tag turnover", size=22, fill=DRED, bold=True))

    o.append(box(1268, 286, 284, 72, "State(End W1)", sub="\u2248 State(Start W2)", fill=SOFT_TEAL, stroke=TEAL, size=23, subsize=22, tc=DTEAL, rx=7, sw=2.0))
    return "".join(o)


def _phases_bottom(with_bridge: bool = False) -> str:
    o: list[str] = []
    if with_bridge:
        o.append(line(1310, 398, 1310, 412, color=TEAL, sw=3.0, head="end"))

    # Col 1 (x=18..518): (b) Drop Single Ops (<1.08x)
    o.append(rect(18, 414, 500, 354, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 414, 500, "(b) Drop Single Ops (<1.08\u00d7)", SOFT_RED, DRED, CRIMSON, size=24))

    ops = ["BR", "ALU", "LD", "ADD", "CMP", "LD", "BNE"]
    for i, op in enumerate(ops):
        ox = 36 + i * 66
        if i == 2:
            o.append(box(ox, 486, 60, 46, op, fill="url(#redHatch)", stroke=CRIMSON, size=22, tc=CRIMSON, rx=4, sw=2.0, dash="5,4"))
            o.append(badge(ox + 54, 488, 12, "\u00d7", fill=CRIMSON, size=22))
        else:
            o.append(box(ox, 486, 60, 46, op, fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4, sw=1.8))

    o.append(line(268, 536, 268, 566, color=CRIMSON, sw=2.6, head="end"))
    o.append(box(36, 570, 464, 58, "Fetch \u2192 512-ROB \u2192 L1D Still Tick", fill=WHITE, stroke=CRIMSON, size=23, tc=DRED, rx=7, sw=2.0))
    o.append(box(36, 642, 464, 106, "91.1% Ops Still Simulated", sub="Sequential C++ loop \u2192 Amdahl \u2264 1.10\u00d7", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=22, tc=DRED, rx=8, sw=2.0))

    # Col 2 (x=536..1036): (c) Disconnected 1M Cuts (26.4% Err)
    o.append(rect(536, 414, 500, 354, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(536, 414, 500, "(c) Disconnected 1M Cuts (26.4%)", SOFT_AMBER, DORANGE, ORANGE, size=24))

    o.append(rect(556, 486, 460, 46, fill=GREY2, stroke=BORDER, sw=2.0, rx=4, dash="6,4"))
    for sx in (574, 686, 798, 910):
        o.append(box(sx, 486, 56, 46, "1M", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED, rx=2, sw=2.0))
        o.append(circle(sx, 486, 6, fill=CRIMSON, stroke=WHITE, sw=1.5))

    o.append(ctext(786, 558, "2 MB LLC Way Strip After 50K Warmup:", size=22, fill=INK, bold=True))
    cold_strip = [("W0", PALE_TEAL, TEAL)] + [("--", GREY2, BORDER)] * 7
    o.append(_draw_tag_strip(562, 574, cold_strip, cw=53, ch=40))
    o.append(box(556, 642, 460, 106, ">88% Cold LLC + Reset Strides", sub="50 cold resets per 500M slice @ 10\u00d7", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=22, tc=DORANGE, rx=8, sw=2.0))

    # Col 3 (x=1054..1570): (d) Ordered W1 -> W2 Handover (VitaBeta)
    o.append(rect(1054, 414, 516, 354, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(1054, 414, 516, "(d) Ordered W1 \u2192 W2 Handover (VitaBeta)", SOFT_TEAL, DTEAL, TEAL, size=23))

    o.append(box(1074, 492, 118, 44, "W1", fill=PALE_AMBER, stroke=ORANGE, size=23, tc=DORANGE, rx=4, sw=2.2))
    o.append(box(1192, 492, 238, 44, "Skip >80% Loop", fill="url(#redHatch)", stroke=CRIMSON, size=22, tc=DRED, rx=0, sw=1.8))
    o.append(box(1430, 492, 120, 44, "W2", fill=PALE_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=4, sw=2.2))
    o.append(path("M1133,490 Q1311,458 1484,490", color=TEAL, sw=3.2, head="end"))

    o.append(ctext(1312, 558, "Warm Cache + TLB + Stride Handover:", size=22, fill=DTEAL, bold=True))
    warm_strip = [
        ("A0", PALE_TEAL, TEAL),
        ("A1", PALE_TEAL, TEAL),
        ("A2", PALE_TEAL, TEAL),
        ("B0", PALE_AMBER, ORANGE),
        ("B1", PALE_AMBER, ORANGE),
        ("P0", PALE_BLUE, BLUE),
        ("P1", PALE_BLUE, BLUE),
        ("B2", PALE_AMBER, ORANGE),
    ]
    o.append(_draw_tag_strip(1078, 574, warm_strip, cw=55, ch=40))
    o.append(box(1074, 642, 476, 106, "0 Cold Resets \u00b7 9.2\u00d7 on SimPoint", sub="Warm tags, TLB & prefetchers carried", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=22, tc=DTEAL, rx=8, sw=2.2))
    return "".join(o)


def build_family2_phases() -> None:
    top = _phases_top()
    bot = _phases_bottom(with_bridge=False)
    bot_m = _phases_bottom(with_bridge=True)
    emit("phases_step1", top)
    emit("phases_step2", top + veil(18, 12, 1552, 386) + bot)
    emit("phases_full", top + bot)
    emit("phases_merged", top + bot_m)


# ==============================================================================
# FAMILY 3: Progressive Clones of Updated fig_vb_ch4_07.pdf (p102..103)
#   -> v4_vb_warmloop_step{1,2}.pdf + v4_vb_warmloop_full.pdf
# ==============================================================================
def build_family3_warmloop_clones() -> None:
    src = VB_OPEN_FIG / "fig_vb_ch4_07.pdf"
    if not src.is_file():
        raise FileNotFoundError(f"Missing updated source figure: {src}")
    info = subprocess.run(["pdfinfo", str(src)], check=True, capture_output=True, text=True).stdout
    m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info)
    assert m is not None
    wmm = float(m.group(1)) * 25.4 / 72.0
    hmm = float(m.group(2)) * 25.4 / 72.0
    cw, ch = 158.8, 78.2
    scale = min(cw / wmm, ch / hmm)
    fw, fh = wmm * scale, hmm * scale
    ox, oy = (cw - fw) / 2.0, (ch - fh) / 2.0
    x_split = ox + 0.4999 * fw

    variants = [
        ("warmloop_step1", f"\\fill[white] ({x_split:.3f},0) rectangle ({cw:.2f},{ch:.2f});"),
        ("warmloop_step2", f"\\fill[white, fill opacity={FADE_OP:.2f}] (0,0) rectangle ({x_split:.3f},{ch:.2f});"),
        ("warmloop_full", ""),
    ]
    with tempfile.TemporaryDirectory(prefix="v4_vb_warmloop_") as td:
        tmp = Path(td)
        for stem, mask_cmd in variants:
            tex = (
                "\\documentclass[tikz,border=0pt]{standalone}\n"
                "\\usepackage{graphicx,tikz}\n"
                "\\pdfinfoomitdate=1\n\\pdftrailerid{}\n"
                "\\begin{document}\n"
                "\\begin{tikzpicture}[x=1mm,y=1mm]\n"
                f"  \\useasboundingbox (0,0) rectangle ({cw:.2f},{ch:.2f});\n"
                f"  \\fill[white] (0,0) rectangle ({cw:.2f},{ch:.2f});\n"
                f"  \\node[inner sep=0pt, outer sep=0pt, anchor=south west] at ({ox:.3f},{oy:.3f}) "
                f"{{\\includegraphics[width={fw:.3f}mm,height={fh:.3f}mm]{{{src.as_posix()}}}}};\n"
                f"  {mask_cmd}\n"
                "\\end{tikzpicture}\n\\end{document}\n"
            )
            tex_p = tmp / f"{stem}.tex"
            tex_p.write_text(tex, encoding="utf-8")
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_p.name], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
            out_pdf = PDF_DIR / f"v4_vb_{stem}.pdf"
            shutil.copy2(tmp / f"{stem}.pdf", out_pdf)
            subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(out_pdf), str(PNG_DIR / f"v4_vb_{stem}")], check=True)
            fonts = subprocess.run(["pdffonts", str(out_pdf)], capture_output=True, text=True, check=True).stdout
            type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
            if type3 != 0:
                raise RuntimeError(f"Type 3 font in {out_pdf.name}")
            print(f"Built {out_pdf.name} (Type3={type3})")


# ==============================================================================
# FAMILY 4: Standalone Visual 4-Stage Pipeline (p107) -> v4_vb_pipeline.pdf
# ==============================================================================
def build_family4_pipeline() -> None:
    z1: list[str] = []
    z2: list[str] = []
    z3: list[str] = []

    # --- STAGE 1 (x=18..384, y=14..518) ---
    z1.append(rect(18, 14, 366, 504, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    z1.append(hdr_band(18, 14, 366, "1. Trace & ROB", SOFT_BLUE, NAVY, NAVY, size=24, badge_txt="3.54h", badge_bg=WHITE, badge_tc=NAVY))

    z1.append(box(34, 74, 334, 68, "64B Trace + Mattson Stack", sub="No-prefetch 400M/500M pass", fill=WHITE, stroke=NAVY, size=23, subsize=22, tc=NAVY, rx=8, sw=2.0))
    z1.append(line(201, 142, 201, 168, color=NAVY, sw=2.6, head="end"))
    z1.append(box(34, 170, 334, 72, "12-D Locality Vector u(t)", sub="PC, Op, Stride, Reuse Dist.", fill=SOFT_TEAL, stroke=TEAL, size=23, subsize=22, tc=DTEAL, rx=8, sw=2.0))

    # Mini visual waveform: Coarse ROB Commit Batch Bars G17..G19
    z1.append(rect(34, 256, 334, 244, fill=WHITE, stroke=BORDER, sw=2.0, rx=9))
    z1.append(ctext(201, 282, "ROB Commit Batch Bars", size=23, fill=NAVY, bold=True))
    z1.append(line(54, 368, 348, 368, color=SLATE, sw=2.0))
    # G17 (-2.48), G18 (+0.45), G19 (wide x3, -0.35)
    z1.append(rect(68, 368, 52, 74, fill=PALE_RED, stroke=CRIMSON, sw=2.0, rx=3))
    z1.append(ctext(94, 460, "G17", size=22, fill=DRED, bold=True))
    z1.append(rect(134, 336, 52, 32, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    z1.append(ctext(160, 460, "G18", size=22, fill=DTEAL, bold=True))
    z1.append(rect(200, 368, 134, 26, fill=PALE_AMBER, stroke=ORANGE, sw=2.2, rx=3))
    z1.append(ctext(267, 418, "Blurred (\u00d73)", size=22, fill=DORANGE, bold=True))
    z1.append(ctext(267, 460, "Batch G19", size=22, fill=DORANGE, bold=True))
    z1.append(ctext(201, 488, "Z-score rate (\u03bc=0, \u03c3=1)", size=22, fill=SLATE, bold=False))

    # --- STAGE 2 (x=408..792, y=14..518) ---
    z1.append(rect(408, 14, 384, 504, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    z1.append(hdr_band(408, 14, 384, "2. Per-Inst s(t) Recovery", SOFT_TEAL, DTEAL, TEAL, size=24))

    # Branch A: Neural (Frozen Router)
    z1.append(rect(424, 72, 352, 200, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9))
    z1.append(text(438, 100, "VitaBeta (Neural)", 22, DTEAL, True, "start"))
    z1.append(box(636, 78, 130, 34, "0.50h GPU", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6, sw=1.8))
    z1.append(ctext(600, 132, "Frozen 3-Layer Router (0 Retrain)", size=22, fill=INK, bold=False))
    # Mini unblurred G19 bars
    z1.append(rect(442, 152, 316, 106, fill=WHITE, stroke=BORDER, sw=1.6, rx=6))
    z1.append(line(456, 204, 744, 204, color=SLATE, sw=1.8))
    for bx_i, bh_i, bcol in ((472, -26, TEAL), (540, -24, TEAL), (608, +42, CRIMSON)):
        by = 204 + bh_i if bh_i < 0 else 204
        z1.append(rect(bx_i, by, 38, abs(bh_i), fill=bcol, stroke=INK, sw=1.6, rx=2))
    z1.append(text(746, 190, "Splits G19", 22, DTEAL, True, "end"))

    z1.append(ctext(600, 290, "\u00b7 OR ZERO-GPU MODE \u00b7", size=22, fill=SLATE, bold=True))

    # Branch B: CPU-Only (Practical O(L) 1D-TV)
    z1.append(rect(424, 306, 352, 196, fill=SOFT_BLUE, stroke=BLUE, sw=2.2, rx=9))
    z1.append(text(436, 334, "VitaBeta (CPU-Only)", 22, NAVY, True, "start"))
    z1.append(box(662, 312, 104, 34, "0h CPU", fill=WHITE, stroke=BLUE, size=22, tc=NAVY, rx=6, sw=1.8))
    z1.append(ctext(600, 366, "Practical O(L) 1D-TV (0 Net)", size=22, fill=NAVY, bold=True))
    # Mini taut-string step waveform
    z1.append(rect(442, 384, 316, 72, fill=WHITE, stroke=BORDER, sw=1.6, rx=6))
    z1.append(path("M458,406 L546,406 L546,442 L652,442 L652,412 L740,412", color=TEAL, sw=4.0))
    z1.append(line(546, 390, 546, 450, color=ORANGE, sw=2.0, dash="4,4"))
    z1.append(line(652, 390, 652, 450, color=ORANGE, sw=2.0, dash="4,4"))
    z1.append(ctext(600, 480, "2.78% err (4\u00d7 no-pref)", size=22, fill=DTEAL, bold=True))

    # Stage 1 -> Stage 2 connectors
    z1.append(line(384, 206, 408, 206, color=TEAL, sw=3.0, head="end"))
    z1.append(line(384, 380, 408, 380, color=BLUE, sw=3.0, head="end"))

    # --- STAGE 3 (x=816..1180, y=14..518) ---
    z2.append(line(792, 266, 816, 266, color=NAVY, sw=3.2, head="end"))
    z2.append(rect(816, 14, 364, 504, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    z2.append(hdr_band(816, 14, 364, "3. AR(1)-PELT Cuts", SOFT_BLUE, NAVY, BLUE, size=24))

    z2.append(box(832, 74, 332, 68, "Expected O(L) PELT", sub="O(1) fit via 5 prefix sums", fill=WHITE, stroke=BLUE, size=23, subsize=22, tc=NAVY, rx=8, sw=2.0))

    # Mini Warmup Ramp + Cliff Cut Plot
    z2.append(rect(832, 158, 332, 224, fill=WHITE, stroke=BORDER, sw=2.0, rx=9))
    z2.append(ctext(998, 186, "Slope Fit vs. Phase Cliff", size=23, fill=NAVY, bold=True))
    z2.append(rect(848, 206, 300, 120, fill=GREY2, stroke="none", sw=0, rx=5))
    z2.append(path("M858,286 Q914,232 992,222", color=TEAL, sw=4.2))
    z2.append(line(992, 212, 992, 320, color=CRIMSON, sw=3.0, dash="7,5"))
    z2.append(path("M992,302 Q1054,250 1136,238", color=TEAL, sw=4.2))
    z2.append(ctext(924, 310, "0 false cuts", size=22, fill=DTEAL, bold=True))
    z2.append(ctext(1058, 310, "Cut b_j", size=22, fill=CRIMSON, bold=True))
    z2.append(ctext(998, 358, "BIC penalty C log L", size=22, fill=SLATE, bold=False))

    z2.append(line(998, 384, 998, 412, color=BLUE, sw=2.6, head="end"))
    z2.append(box(832, 414, 332, 86, "True Shift Set {b_1..b_m}", sub="Working-set transitions only", fill=SOFT_BLUE, stroke=BLUE, size=23, subsize=22, tc=NAVY, rx=8, sw=2.0))

    # --- STAGE 4 (x=1204..1570, y=14..518) ---
    z2.append(line(1180, 266, 1204, 266, color=ORANGE, sw=3.2, head="end"))
    z2.append(rect(1204, 14, 366, 504, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    z2.append(hdr_band(1204, 14, 366, "4. Window Merge", SOFT_AMBER, DORANGE, ORANGE, size=24, badge_txt="0.88h", badge_bg=WHITE, badge_tc=DORANGE))

    z2.append(box(1220, 74, 334, 72, "Cliff-Scaled Half-Widths", sub="32-inst median \u00b7 \u2265256 floor", fill=WHITE, stroke=ORANGE, size=23, subsize=22, tc=DORANGE, rx=8, sw=2.0))

    # Mini Contrast Window Merge Visual
    z2.append(rect(1220, 160, 334, 222, fill=WHITE, stroke=BORDER, sw=2.0, rx=9))
    z2.append(ctext(1387, 188, "Scale & Merge Bisection", size=23, fill=DORANGE, bold=True))
    z2.append(rect(1238, 212, 298, 54, fill=GREY2, stroke=BORDER, sw=1.6, rx=4))
    z2.append(rect(1258, 212, 142, 54, fill=PALE_AMBER, stroke=ORANGE, sw=2.2, rx=3))
    z2.append(line(1329, 212, 1329, 221, color=ORANGE, sw=1.8))
    z2.append(line(1329, 257, 1329, 266, color=ORANGE, sw=1.8))
    z2.append(rect(1466, 212, 56, 54, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    z2.append(ctext(1329, 239, "W1 + W2", size=22, fill=DORANGE, bold=True))
    z2.append(ctext(1494, 239, "W3", size=22, fill=DTEAL, bold=True))
    z2.append(ctext(1387, 298, "O(m log m \u00b7 log(1/\u03b5))", size=22, fill=NAVY, bold=True))
    z2.append(ctext(1387, 330, "Target L/\u03c1 (\u00b12%) in ~20 steps", size=22, fill=SLATE, bold=False))
    z2.append(ctext(1387, 362, "(0.88h CPU covers Stg 3+4)", size=22, fill=DORANGE, bold=False))

    z2.append(line(1387, 384, 1387, 412, color=ORANGE, sw=2.6, head="end"))
    z2.append(box(1220, 414, 334, 86, "Ordered Keep-Set M*", sub="Chronological warm windows", fill=SOFT_AMBER, stroke=ORANGE, size=23, subsize=22, tc=DORANGE, rx=8, sw=2.2))

    # Setup summary bar (part of Stage 1..4 offline prep)
    z2.append(box(18, 528, 706, 40, "Prep: 4.92h Neural | 4.42h CPU-Only (Wins N \u2265 2)", fill=GREY2, stroke=BORDER, size=22, tc=NAVY, rx=6, sw=1.8))

    # --- FANOUT ARROWS + BOTTOM DUAL REPLAY TRACKS (y=518..768) ---
    z3.append(path("M1387,518 L1387,548 L754,548 L754,578", color=TEAL, sw=3.2, head="end"))
    z3.append(path("M1387,518 L1387,578", color=NAVY, sw=3.2, head="end"))

    # Track 1: ChampSim Direct File-Seek Window Stream (18..782)
    z3.append(rect(18, 580, 764, 188, fill=SOFT_TEAL, stroke=TEAL, sw=2.4, rx=12))
    z3.append(text(38, 616, "Unmodified Single-Core ChampSim", 25, DTEAL, True, "start"))
    z3.append(box(518, 590, 248, 38, "1.95\u00d7 / 3.90\u00d7 / 9.23\u00d7", fill=WHITE, stroke=TEAL, size=22, tc=DTEAL, rx=6, sw=1.8))
    # Visual window stream strip
    z3.append(box(38, 642, 92, 46, "W1", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4, sw=2.0))
    z3.append(box(130, 642, 92, 46, "W2", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4, sw=2.0))
    z3.append(box(222, 642, 92, 46, "W3", fill=PALE_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4, sw=2.0))
    z3.append(line(318, 665, 356, 665, color=TEAL, sw=2.8, head="end"))
    z3.append(box(360, 638, 406, 54, "Direct File-Seek Window Stream", fill=WHITE, stroke=TEAL, size=23, tc=NAVY, rx=6, sw=2.0))
    z3.append(text(38, 738, "Carries warm L1/L2/LLC, TLB & BERTI/Bingo/SPP across 126 traces", 22, INK, False, "start"))

    # Track 2: 4-Core gem5 Synchronized Checkpoints (806..1570)
    z3.append(rect(806, 580, 764, 188, fill=SOFT_BLUE, stroke=NAVY, sw=2.4, rx=12))
    z3.append(text(826, 616, "Unmodified 4-Core Full-System gem5", 25, NAVY, True, "start"))
    z3.append(box(1344, 590, 210, 38, "23.9\u00d7 Speedup", fill=WHITE, stroke=NAVY, size=22, tc=NAVY, rx=6, sw=1.8))
    z3.append(box(824, 638, 384, 54, "Synchronized 4-Core Checkpoints", fill=WHITE, stroke=BLUE, size=22, tc=NAVY, rx=6, sw=2.0))
    z3.append(line(1210, 665, 1232, 665, color=NAVY, sw=2.8, head="end"))
    z3.append(box(1234, 638, 320, 54, "4\u00d7 SkyLake O3 + MESI L2", fill=PALE_BLUE, stroke=NAVY, rx=6, size=22, tc=NAVY, sw=2.0))
    z3.append(text(826, 738, "Stacks Onto LoopPoint Regions \u2192 4-Core Checkpoints (7 NPB-A)", 22, INK, False, "start"))

    s1 = "".join(z1)
    s2 = "".join(z2)
    s3 = "".join(z3)
    emit("pipeline_step1", s1)
    emit("pipeline_step2", s1 + veil(18, 14, 774, 504) + s2)
    emit("pipeline_step3", s1 + s2 + veil(18, 14, 1552, 554) + s3)
    emit("pipeline", s1 + s2 + s3)


# ==============================================================================
# FAMILY 5: ROB Integer-Cycle Blocking & Stack RD (p106..108)
#   -> v4_vb_rob_step{1,2,3}.pdf + v4_vb_rob_full.pdf
# ==============================================================================
def _rob_goal_strip() -> str:
    return box(
        18,
        6,
        1552,
        44,
        "Stage 2 Goal: Un-Mix Individual DRAM Stalls From Blurred 512-ROB Commit Batches Using Reuse Distance",
        fill=SOFT_BLUE,
        stroke=NAVY,
        size=24,
        tc=NAVY,
        bold=True,
        rx=9,
        sw=2.2,
    )


def _rob_left() -> str:
    o: list[str] = []
    o.append(rect(18, 58, 762, 716, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 58, 762, "(a) 512-Entry Circular ROB & Batch Commit", SOFT_RED, DRED, CRIMSON))

    # Top-Left (y=114..358): Circular 512-ROB Ring + Mechanism
    o.append(rect(34, 114, 730, 244, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    rcx, rcy = 158.0, 236.0
    o.append(annular_sector(rcx, rcy, 56, 98, -206, 2, GREY2, BORDER, sw=1.8))
    for ang in range(-180, 0, 30):
        rad = math.radians(ang)
        o.append(line(rcx + 56 * math.cos(rad), rcy - 56 * math.sin(rad), rcx + 98 * math.cos(rad), rcy - 98 * math.sin(rad), color=BORDER, sw=1.4))

    slots = [
        (124, 154, PALE_RED, CRIMSON, "t1", DRED),
        (96, 124, PALE_BLUE, NAVY, "t2", NAVY),
        (64, 96, PALE_TEAL, TEAL, "t3", DTEAL),
        (32, 64, PALE_TEAL, TEAL, "t4", DTEAL),
        (2, 32, PALE_RED, CRIMSON, "t5", DRED),
    ]
    for a1, a2, sfill, sstr, slbl, stc in slots:
        o.append(annular_sector(rcx, rcy, 56, 98, a1, a2, sfill, sstr, sw=2.2))
        amid = math.radians((a1 + a2) / 2.0)
        o.append(ctext(rcx + 77 * math.cos(amid), rcy - 77 * math.sin(amid), slbl, size=22, fill=stc, bold=True))

    # Outer orange arc highlighting Batch G19 = {t3, t4, t5}
    a_s, a_e = math.radians(2), math.radians(96)
    o.append(
        path(
            f"M{rcx + 108*math.cos(a_s):.1f},{rcy - 108*math.sin(a_s):.1f} "
            f"A108,108 0 0,0 {rcx + 108*math.cos(a_e):.1f},{rcy - 108*math.sin(a_e):.1f}",
            color=ORANGE,
            sw=4.4,
        )
    )
    o.append(ctext(rcx, rcy - 10, "512-ROB", size=22, fill=NAVY, bold=True))
    o.append(ctext(rcx, rcy + 16, "\u22646/cyc", size=22, fill=SLATE, bold=True))

    # Explanation bullets on right of ROB ring (292..750)
    o.append(text(292, 146, "Why Commit Batch G19 Blurs Stalls:", 24, DRED, True, "start"))
    o.append(badge(308, 182, 16, "1", fill=TEAL))
    o.append(text(334, 190, "t3 (5c dep + 4c hit); t4 (4c hit, waits 5c)", 22, INK, False, "start"))
    o.append(badge(308, 224, 16, "2", fill=CRIMSON))
    o.append(text(334, 232, "t5 misses LLC (182c: 173c OoO + 9c tail)", 22, INK, False, "start"))
    o.append(badge(308, 266, 16, "3", fill=ORANGE))
    o.append(text(334, 274, "ROB Retires {t3, t4, t5} Together", 22, INK, True, "start"))
    o.append(box(292, 296, 456, 48, "1 Shared Anchor: r_19 = 0.345 (r\u0303 = -0.35)", fill=SOFT_AMBER, stroke=ORANGE, size=23, tc=DORANGE, rx=7, sw=2.0))

    # Bottom-Left (y=368..762): Integer-Cycle Execution vs In-Order Commit Timeline
    o.append(rect(34, 368, 730, 394, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(text(50, 398, "Integer-Cycle Execution vs. In-Order Commit:", 24, NAVY, True, "start"))

    # Integer commit cycle vertical guides: C17 (x=282), C18 (x=366), C19 (x=548)
    xc17, xc18, xc19 = 282.0, 366.0, 548.0
    o.append(line(xc17, 416, xc17, 696, color=CRIMSON, sw=2.0, dash="6,5"))
    o.append(line(xc18, 416, xc18, 696, color=NAVY, sw=2.0, dash="6,5"))
    o.append(line(xc19, 416, xc19, 696, color=ORANGE, sw=3.4))

    # Row t1 (y=442): 180c DRAM miss -> +8c head tail -> commits at C17
    o.append(text(52, 450, "t1", 23, DRED, True, "start"))
    o.append(box(92, 424, 118, 36, "172c OoO", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=4, sw=1.6, dash="5,4"))
    o.append(box(210, 424, 72, 36, "+8c", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED, rx=4, sw=2.0))
    o.append(circle(xc17, 442, 6.5, fill=CRIMSON, stroke=WHITE, sw=1.8))
    o.append(box(568, 424, 180, 36, "G17: 0.132", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=6, sw=1.8))

    # Row t2 (y=494): 4c L1 hit (2c OoO + 2c commit step) -> commits at C18
    o.append(text(52, 502, "t2", 23, NAVY, True, "start"))
    o.append(box(188, 476, 94, 36, "2c OoO", fill=SOFT_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=4, sw=1.6, dash="5,4"))
    o.append(box(xc17, 476, 84, 36, "+2c", fill=PALE_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=4, sw=2.0))
    o.append(circle(xc18, 494, 6.5, fill=NAVY, stroke=WHITE, sw=1.8))
    o.append(box(568, 476, 180, 36, "G18: 0.425", fill=SOFT_BLUE, stroke=NAVY, size=22, tc=NAVY, rx=6, sw=1.8))

    # Row t3 (y=552): ROB head: 5c ALU dep + 4c L1D hit = 9c -> completes at C19
    o.append(text(52, 560, "t3", 23, DTEAL, True, "start"))
    o.append(box(xc18, 534, 88, 36, "5c Dep", fill=SOFT_AMBER, stroke=ORANGE, size=22, tc=DORANGE, rx=4, sw=1.6, dash="5,4"))
    o.append(box(xc18 + 88, 534, 86, 36, "4c Hit", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4, sw=2.0))

    # Row t4 (y=604): 4c L1D hit + 5c ROB wait behind t3 -> retires at C19
    o.append(text(52, 612, "t4", 23, DTEAL, True, "start"))
    o.append(box(xc18, 586, 86, 36, "4c Hit", fill=PALE_TEAL, stroke=TEAL, size=22, tc=DTEAL, rx=4, sw=2.0))
    o.append(box(xc18 + 86, 586, 88, 36, "5c Wait", fill=GREY2, stroke=SLATE, size=22, tc=SLATE, rx=4, sw=1.6, dash="5,4"))

    # Row t5 (y=656): 182c DRAM miss (173c OoO + 9c DRAM tail) -> completes at C19
    o.append(text(52, 664, "t5", 23, DRED, True, "start"))
    o.append(box(96, 638, 270, 36, "173c OoO Overlap", fill=SOFT_RED, stroke=CRIMSON, size=22, tc=DRED, rx=4, sw=1.6, dash="5,4"))
    o.append(box(xc18, 638, 174, 36, "+9c DRAM", fill=PALE_RED, stroke=CRIMSON, size=22, tc=DRED, rx=4, sw=2.0))

    # Simultaneous 1-cycle commit bracket across t3, t4, t5 at C19
    o.append(rect(xc19 - 7, 530, 14, 148, fill=PALE_AMBER, stroke=ORANGE, sw=2.4, rx=4))
    for cy_dot in (552, 604, 656):
        o.append(circle(xc19, cy_dot, 5.8, fill=ORANGE, stroke=WHITE, sw=1.5))

    o.append(box(568, 534, 180, 140, "Batch G19\n(1 Cycle)\nr = 0.345", sub="r\u0303_19 = -0.35", fill=SOFT_AMBER, stroke=ORANGE, size=23, subsize=22, tc=DORANGE, rx=8, sw=2.2))

    # Integer cycle axis strip at bottom (y=720)
    o.append(ctext(xc17, 720, "C_17 (+8c)", size=22, fill=DRED, bold=True))
    o.append(ctext(xc18 + 6, 746, "C_18 (+2c)", size=22, fill=NAVY, bold=True))
    o.append(ctext(xc19, 720, "C_19 (+9c, 3 ops)", size=22, fill=DORANGE, bold=True))
    return "".join(o)


def _rob_top_right() -> str:
    o: list[str] = []
    o.append(rect(798, 58, 772, 386, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(798, 58, 772, "(b) 5-Instruction Trace & Retire Batches (Table 4.2)", SOFT_BLUE, NAVY, NAVY, size=24))

    gx, gy = 814.0, 162.0
    col_w = [58.0, 82.0, 68.0, 72.0, 102.0, 142.0, 216.0]
    hdrs = ["Op#", "PC", "Blk", "Type", "Stack RD", "Retire Batch", "Batch Rate r_k"]
    cx = gx
    o.append(rect(gx, gy - 42, sum(col_w), 42, fill=PALE_BLUE, stroke=NAVY, sw=2.0, rx=4))
    for cw, hlbl in zip(col_w, hdrs):
        o.append(ctext(cx + cw / 2, gy - 21, hlbl, size=22, fill=NAVY, bold=True))
        cx += cw

    rows = [
        ("t1", "0x18", "16", "Ld", "\u221e", "Batch G17", "0.132 (DRAM)", WHITE, DRED),
        ("t2", "0x40", "32", "Ld", "2", "Batch G18", "0.425 (L1 Hit)", WHITE, NAVY),
        ("t3", "0x44", "8", "Ld", "3", "Batch G19", "0.345 (Blurred)", SOFT_TEAL, DORANGE),
        ("t4", "0x4C", "64", "St", "4", "Batch G19", "0.345 (Blurred)", SOFT_TEAL, DORANGE),
        ("t5", "0x50", "1", "Ld", "\u221e", "Batch G19", "0.345 (Blurred)", SOFT_RED, DORANGE),
    ]
    rh = 52.0
    for ri, (opn, pc, blk, typ, rd, bname, rtxt, rbg, rcol) in enumerate(rows):
        ry = gy + ri * rh
        o.append(rect(gx, ry, sum(col_w), rh, fill=rbg, stroke=BORDER, sw=1.6, rx=0))
        vals = [opn, pc, blk, typ, rd, bname, rtxt]
        cx = gx
        for ci, (cw, vtxt) in enumerate(zip(col_w, vals)):
            vcol = INK
            vbold = ci in (0, 5, 6)
            if ci == 4:
                vcol = CRIMSON if vtxt == "\u221e" else DTEAL
                vbold = True
            elif ci == 6:
                vcol = rcol
            o.append(ctext(cx + cw / 2, ry + rh / 2, vtxt, size=22, fill=vcol, bold=vbold))
            cx += cw
    o.append(line(gx, gy + 5 * rh, gx + sum(col_w), gy + 5 * rh, color=NAVY, sw=2.4))
    return "".join(o)


def _rob_bot_right() -> str:
    o: list[str] = []
    o.append(rect(798, 458, 772, 316, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(798, 458, 772, "(c) Stack Reuse Distance Splits Commit Batch G19", SOFT_TEAL, DTEAL, TEAL, size=24))

    # Left card: Fast L1 Hits (t3, t4)
    o.append(rect(816, 518, 360, 168, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=9))
    o.append(ctext(996, 546, "t3, t4: RD = 3, 4 (L1 Hits)", size=24, fill=DTEAL, bold=True))
    o.append(ctext(996, 584, "Matches solo hit Batch G18", size=22, fill=INK, bold=False))
    o.append(box(836, 612, 320, 56, "s_3 = +0.42 \u00b7 s_4 = +0.40", fill=WHITE, stroke=TEAL, size=23, tc=DTEAL, rx=7, sw=2.0))

    # Right card: Slow DRAM Miss (t5)
    o.append(rect(1192, 518, 360, 168, fill=SOFT_RED, stroke=CRIMSON, sw=2.2, rx=9))
    o.append(ctext(1372, 546, "t5: RD = \u221e (DRAM Miss)", size=24, fill=DRED, bold=True))
    o.append(ctext(1372, 584, "Matches solo miss Batch G17", size=22, fill=INK, bold=False))
    o.append(box(1212, 612, 320, 56, "s_5 = -1.87 (182c stall)", fill=WHITE, stroke=CRIMSON, size=23, tc=DRED, rx=7, sw=2.0))

    # Conservation bar
    o.append(box(816, 700, 736, 56, "Batch G19 Mean: (+0.42 + 0.40 - 1.87) / 3 = -0.35 = r\u0303_19", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=8, sw=2.2))
    return "".join(o)


def build_family5_rob() -> None:
    goal = _rob_goal_strip()
    left = _rob_left()
    tr = _rob_top_right()
    br = _rob_bot_right()
    emit("rob_step1", goal + left)
    emit("rob_step2", goal + left + veil(18, 58, 762, 716) + tr)
    emit("rob_step3", goal + left + veil(18, 58, 762, 716) + tr + veil(798, 58, 772, 386) + br)
    emit("rob_full", goal + left + tr + br)


# ==============================================================================
# FAMILY 6: Multi-Core gem5 Architecture & 5-Stage Pipeline (p120..121)
#   -> v4_vb_multicore_step{1,2}.pdf + v4_vb_multicore_full.pdf
# ==============================================================================
def _multicore_top() -> str:
    o: list[str] = []
    # Top-Left (18..768, y=14..382): (a) Single-Core ChampSim Offline Window Stream
    o.append(rect(18, 14, 750, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 14, 750, "(a) Single-Core ChampSim: Offline Window Stream", SOFT_BLUE, NAVY, NAVY, size=24))

    o.append(text(38, 106, "Full 500M\u00d764B:", 23, NAVY, True, "start"))
    o.append(rect(240, 78, 506, 44, fill=WHITE, stroke=BORDER, sw=2.0, rx=5))
    for wx, ww in ((276, 88), (452, 78), (618, 66)):
        o.append(rect(wx, 78, ww, 44, fill=PALE_TEAL, stroke=TEAL, sw=2.2, rx=2))

    # Converging seek arrows
    o.append(line(320, 124, 288, 188, color=TEAL, sw=2.6, head="end"))
    o.append(line(491, 124, 378, 188, color=TEAL, sw=2.6, head="end"))
    o.append(line(651, 124, 458, 188, color=TEAL, sw=2.6, head="end"))
    o.append(text(516, 226, "Offline Window Stream", 22, DTEAL, True, "start"))

    o.append(text(38, 224, "Pruned 125M:", 23, DTEAL, True, "start"))
    o.append(box(240, 194, 96, 48, "W1", fill=PALE_TEAL, stroke=TEAL, size=23, tc=NAVY, rx=4, sw=2.2))
    o.append(box(336, 194, 86, 48, "W2", fill=PALE_TEAL, stroke=TEAL, size=23, tc=NAVY, rx=0, sw=2.2))
    o.append(box(422, 194, 76, 48, "W3", fill=PALE_TEAL, stroke=TEAL, size=23, tc=NAVY, rx=4, sw=2.2))

    o.append(
        box(
            38,
            264,
            710,
            98,
            "Trace-Driven Timing (0 Live Reg Values)",
            sub="Warm L1/L2/LLC, TLB & prefetcher tables carried directly",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=22,
            tc=DTEAL,
            rx=8,
            sw=2.0,
        )
    )

    # Top-Right (786..1570, y=14..382): (b) Real 4-Core SkyLake O3 + 2 MB Shared Ruby MESI L2 Schematic
    o.append(rect(786, 14, 784, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(786, 14, 784, "(b) 4-Core gem5: SkyLake O3 + Shared Ruby MESI L2", SOFT_RED, DRED, CRIMSON, size=24))

    # 4 SkyLake O3 Core + Private 64KB L1I/D Tiles (y=74..174)
    for cid in range(4):
        cx = 806 + cid * 188
        o.append(rect(cx, 74, 174, 100, fill=WHITE, stroke=NAVY, sw=2.2, rx=8))
        o.append(rect(cx + 2, 76, 170, 34, fill=SOFT_BLUE, stroke="none", sw=0, rx=6))
        o.append(ctext(cx + 87, 93, f"SkyLake O3 C{cid}", size=22, fill=NAVY, bold=True))
        o.append(box(cx + 9, 118, 156, 46, "64K L1I/L1D", fill=PALE_BLUE, stroke=BLUE, size=22, tc=INK, rx=5, sw=1.6))
        # Coherence link down to shared Ruby MESI L2
        o.append(line(cx + 87, 174, cx + 87, 206, color=ORANGE, sw=2.4, head="both"))

    # 2 MB 64-Way Shared Ruby MESI L2 + DDR4-2400 (y=208..264)
    o.append(box(806, 208, 536, 56, "2 MB 64-Way Shared Ruby MESI L2 Directory", fill=SOFT_AMBER, stroke=ORANGE, size=23, tc=DORANGE, rx=8, sw=2.2))
    o.append(line(1344, 236, 1378, 236, color=CRIMSON, sw=2.8, head="both"))
    o.append(box(1382, 208, 170, 56, "DDR4-2400", fill=SOFT_RED, stroke=CRIMSON, size=23, tc=DRED, rx=8, sw=2.2))

    # Live-state challenge vs checkpoint solution pill (y=278..364)
    o.append(box(800, 280, 374, 84, "\u00d7 Naive Skip Breaks OS", sub="Corrupts regs, Page Tables & MESI", fill=SOFT_RED, stroke=CRIMSON, size=23, subsize=22, tc=DRED, rx=8, sw=2.0))
    o.append(box(1184, 280, 374, 84, "\u2713 Micro-Checkpoints", sub="Warm MESI before Timed Window", fill=SOFT_TEAL, stroke=TEAL, size=23, subsize=22, tc=DTEAL, rx=8, sw=2.0))
    return "".join(o)


def _multicore_bot() -> str:
    o: list[str] = []
    o.append(rect(18, 398, 1552, 370, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(
        hdr_band(
            18,
            398,
            1552,
            "(c) 5-Stage LoopPoint + VitaBeta (4\u00d7) Pipeline in 4-Core Full-System gem5",
            SOFT_TEAL,
            DTEAL,
            TEAL,
            size=24,
            badge_txt="23.9\u00d7",
            badge_bg=WHITE,
            badge_tc=DTEAL,
        )
    )

    # Stages 1..4 flow cards on left (x=34..940, y=464..680)
    stages = [
        (34, 180, "1. KVM Boot", "Ubuntu 24.04\nTimed Window", SOFT_BLUE, NAVY, NAVY),
        (232, 252, "2. LoopPoint", "Mask Spin-Waits\n18 LoopPoint Regions", SOFT_BLUE, BLUE, NAVY),
        (502, 192, "3. TraceCPU", "Elastic anchors\n+ VitaBeta 4\u00d7", SOFT_AMBER, ORANGE, DORANGE),
        (712, 228, "4. Checkpoints", "4-Core Window\nCheckpoints", SOFT_TEAL, TEAL, DTEAL),
    ]
    for sx, sw_box, stitle, sbody, sbg, sst, stc in stages:
        o.append(rect(sx, 464, sw_box, 216, fill=WHITE, stroke=sst, sw=2.2, rx=9))
        o.append(rect(sx + 2, 466, sw_box - 4, 44, fill=sbg, stroke="none", sw=0, rx=7))
        o.append(ctext(sx + sw_box / 2, 488, stitle, size=23, fill=stc, bold=True))
        for li, ln in enumerate(sbody.split("\n")):
            if tw(ln, 22, li == 1) > sw_box - 8:
                WARNINGS.append(f"overflow multicore stage w={sw_box}: '{ln}'")
            o.append(ctext(sx + sw_box / 2, 558 + li * 36, ln, size=22, fill=INK, bold=(li == 1)))

    o.append(line(214, 572, 232, 572, color=NAVY, sw=2.8, head="end"))
    o.append(line(484, 572, 502, 572, color=BLUE, sw=2.8, head="end"))
    o.append(line(694, 572, 712, 572, color=ORANGE, sw=2.8, head="end"))
    o.append(line(940, 572, 960, 572, color=TEAL, sw=3.2, head="end"))

    # Stage 5: Parallel 4-Core O3 + MESI Warmup & Timed Window (962..1552, y=464..682)
    o.append(rect(962, 464, 590, 216, fill=WHITE, stroke=TEAL, sw=2.4, rx=9))
    o.append(ctext(1257, 490, "5. Parallel 4-Core O3 + MESI Replay", size=24, fill=NAVY, bold=True))

    x_rst, x_wm, x_tm, x_end = 1028.0, 1118.0, 1258.0, 1502.0
    for cid in range(4):
        ly = 540 + cid * 32
        o.append(ctext(994, ly + 10, f"C{cid}", size=22, fill=NAVY, bold=True))
        o.append(rect(x_rst, ly, x_wm - x_rst, 20, fill=GREY2, stroke=BORDER, sw=1.4, rx=0))
        o.append(rect(x_wm, ly, x_tm - x_wm, 20, fill=PALE_AMBER, stroke=ORANGE, sw=1.8, rx=0))
        o.append(rect(x_tm, ly, x_end - x_tm, 20, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=0))
        o.append(rect(x_end, ly, 34, 20, fill=GREY2, stroke=BORDER, sw=1.4, rx=0))

    o.append(line(x_wm, 526, x_wm, 666, color=ORANGE, sw=2.4, dash="6,4"))
    o.append(ctext((x_wm + x_tm) / 2, 520, "Warmup", size=22, fill=DORANGE, bold=True))
    o.append(line(x_tm, 526, x_tm, 666, color=TEAL, sw=2.8))
    o.append(ctext((x_tm + x_end) / 2, 520, "Timed Window", size=22, fill=DTEAL, bold=True))
    o.append(line(x_end, 526, x_end, 666, color=CRIMSON, sw=2.6))

    # Bottom Legend Strip (y=696..752)
    o.append(rect(34, 696, 1518, 56, fill=SOFT_TEAL, stroke=TEAL, sw=1.8, rx=8))
    o.append(rect(56, 712, 28, 24, fill=GREY2, stroke=BORDER, sw=1.6, rx=3))
    o.append(text(94, 732, "Restore Micro-Checkpoint", 23, SLATE, True, "start"))
    o.append(rect(476, 712, 28, 24, fill=PALE_AMBER, stroke=ORANGE, sw=1.8, rx=3))
    o.append(text(514, 732, "L1 + Shared MESI L2 + TLB Warmup", 23, DORANGE, True, "start"))
    o.append(rect(1012, 712, 28, 24, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    o.append(text(1050, 732, "Synchronized 4-Core SkyLake O3 Timing", 23, DTEAL, True, "start"))
    return "".join(o)


def build_family6_multicore() -> None:
    top = _multicore_top()
    bot = _multicore_bot()
    emit("multicore_step1", top)
    emit("multicore_step2", top + veil(18, 14, 1552, 368) + bot)
    emit("multicore_full", top + bot)


def main() -> None:
    build_family1_sampling()
    build_family2_phases()
    build_family3_warmloop_clones()
    build_family4_pipeline()
    build_family5_rob()
    build_family6_multicore()
    if WARNINGS:
        print("\n=== LAYOUT WARNINGS ===")
        for w in WARNINGS:
            print("  WARN:", w)
        raise SystemExit(f"{len(WARNINGS)} layout warnings detected")
    print("\nALL 19 v4_vb_* PLATES BUILT WITH 0 WARNINGS AND 0 TYPE-3 FONTS.")


if __name__ == "__main__":
    main()
