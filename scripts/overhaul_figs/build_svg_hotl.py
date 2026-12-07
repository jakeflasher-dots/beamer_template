#!/usr/bin/env python3
"""Formula-free coupled HRD-HOTL & locality schematics (Option A, 18 PDFs).

Outputs:
  1. figures/v2_pdf/v2_hotl_bridge.pdf                  (standalone)
  2. figures/v2_pdf/v2_hotl_mattson_step{1,2,3}.pdf     (3-step + _full.pdf)
  3. figures/v2_pdf/v2_hotl_convertible_step{1,2}.pdf   (2-step)
  4. figures/v2_pdf/v2_hotl_sectored_step{1,2,3}.pdf    (3-step + _full.pdf)
  5. figures/v2_pdf/v2_hotl_volclock_step{1,2,3}.pdf    (3-step)
  6. figures/v2_pdf/v2_hotl_trace_step{1,2,3}.pdf       (3-step + _full.pdf)

Canvas: 1588 x 782 (158.8mm x 78.2mm), Liberation Sans >= 22px, 0 Type-3 fonts.
Progressive law: future (j > s) 100% blank white, past (j < s) opacity 0.30, active 1.0.
"""
from __future__ import annotations

import html
import math
import re
import struct
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 22
WORD_FONT = 23
PAST_OP = "0.30"

# Harmonized hkustgz-mics / v2_gpu palette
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
SOFT_AMBER = "#FFFBEB"
PALE_AMBER = "#FEF3C7"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
GREY = "#E2E8F0"
GREY2 = "#F1F5F9"


# ----------------------------------------------------------------------
# Exact TrueType advance-width loader (standard-library only, zero deps)
# ----------------------------------------------------------------------
class TTFMetrics:
    def __init__(self, path: str):
        data = Path(path).read_bytes()
        num_tables = struct.unpack_from(">H", data, 4)[0]
        tables: dict[str, tuple[int, int]] = {}
        for i in range(num_tables):
            off = 12 + i * 16
            tag = data[off:off + 4].decode("latin1")
            t_off, t_len = struct.unpack_from(">II", data, off + 8)
            tables[tag] = (t_off, t_len)
        head_off = tables["head"][0]
        self.upem = struct.unpack_from(">H", data, head_off + 18)[0]
        hhea_off = tables["hhea"][0]
        num_hm = struct.unpack_from(">H", data, hhea_off + 34)[0]
        hmtx_off = tables["hmtx"][0]
        self.adv = [struct.unpack_from(">H", data, hmtx_off + 4 * i)[0] for i in range(num_hm)]
        self.last_adv = self.adv[-1] if self.adv else int(self.upem * 0.6)
        self.cmap: dict[int, int] = {}
        cmap_off = tables["cmap"][0]
        num_sub = struct.unpack_from(">H", data, cmap_off + 2)[0]
        fmt4_off = None
        for i in range(num_sub):
            pid, _eid, sub_rel = struct.unpack_from(">HHI", data, cmap_off + 4 + i * 8)
            so = cmap_off + sub_rel
            fmt = struct.unpack_from(">H", data, so)[0]
            if fmt == 4 and (pid == 3 or fmt4_off is None):
                fmt4_off = so
        if fmt4_off is not None:
            seg_cnt = struct.unpack_from(">H", data, fmt4_off + 6)[0] // 2
            end_c = struct.unpack_from(f">{seg_cnt}H", data, fmt4_off + 14)
            start_c = struct.unpack_from(f">{seg_cnt}H", data, fmt4_off + 16 + 2 * seg_cnt)
            id_delta = struct.unpack_from(f">{seg_cnt}h", data, fmt4_off + 16 + 4 * seg_cnt)
            ro_pos = fmt4_off + 16 + 6 * seg_cnt
            id_roff = struct.unpack_from(f">{seg_cnt}H", data, ro_pos)
            for s_idx in range(seg_cnt):
                sc, ec, dlt, ro = start_c[s_idx], end_c[s_idx], id_delta[s_idx], id_roff[s_idx]
                if sc == 0xFFFF:
                    break
                for cp in range(sc, ec + 1):
                    if ro == 0:
                        gid = (cp + dlt) & 0xFFFF
                    else:
                        g_pos = ro_pos + 2 * s_idx + ro + 2 * (cp - sc)
                        gid = struct.unpack_from(">H", data, g_pos)[0]
                        if gid != 0:
                            gid = (gid + dlt) & 0xFFFF
                    self.cmap[cp] = gid

    def width(self, s: str, size: float) -> float:
        total = 0
        for ch in s:
            gid = self.cmap.get(ord(ch), 0)
            aw = self.adv[gid] if gid < len(self.adv) else self.last_adv
            total += aw
        return total * size / self.upem


_METRICS = {
    False: TTFMetrics("/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
    True: TTFMetrics("/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
}
WARNINGS: list[str] = []


@dataclass
class BBox:
    x0: float
    y0: float
    x1: float
    y1: float
    label: str


_ACTIVE_TEXTS: list[BBox] | None = None


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    return _METRICS[bold].width(s, size)


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ----------------------------------------------------------------------
# SVG Primitives (with rotated-text & overflow QA)
# ----------------------------------------------------------------------
def rect(x, y, w, h, fill="none", stroke=SLATE, sw=2.0, rx=8, dash=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}"{st}{a}{o}/>')


def circle(cx, cy, r, fill="none", stroke=SLATE, sw=2.5, dash=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{st}{a}{o}/>'


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT or (size < WORD_FONT and re.search(r"[A-Za-z]{3,}", s)):
        WARNINGS.append(f"font {size}px too small: {s}")
    for bad in ("!", "\u2014", "->"):
        if bad in s:
            WARNINGS.append(f"banned token '{bad}' in: {s}")
    w_px = tw(s, size, bold)
    if _ACTIVE_TEXTS is not None:
        if rot is None:
            if anchor == "middle":
                x0, x1 = x - w_px / 2, x + w_px / 2
            elif anchor == "start":
                x0, x1 = x, x + w_px
            else:
                x0, x1 = x - w_px, x
            y0, y1 = y - 0.78 * size, y + 0.18 * size
        elif rot == -90:
            x0, x1 = x - 0.78 * size, x + 0.18 * size
            y0, y1 = y - w_px / 2, y + w_px / 2
        else:
            x0, x1, y0, y1 = x - w_px / 2, x + w_px / 2, y - size, y + size
        if x0 < 2 or x1 > W - 2 or y0 < 2 or y1 > H - 2:
            WARNINGS.append(f"canvas clip ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}): '{s}'")
        for prev in _ACTIVE_TEXTS:
            if not (x1 + 2 <= prev.x0 or x0 - 2 >= prev.x1 or y1 + 1 <= prev.y0 or y0 - 1 >= prev.y1):
                WARNINGS.append(f"text overlap '{s}' vs '{prev.label}'")
        _ACTIVE_TEXTS.append(BBox(x0, y0, x1, y1, s))
    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
            f'font-size="{size}"{wt}{it} fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>')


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
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round"{a}{m}{o}/>')


def path(d, color=SLATE, sw=2.6, fill="none", dash=None, head=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    st = f' stroke="{color}" stroke-width="{sw}"' if color != "none" and sw > 0 else ' stroke="none"'
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    return (f'<path d="{d}" fill="{fill}"{st} '
            f'stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>')


def poly(pts, fill, stroke=SLATE, sw=2.0, op=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o = f' opacity="{op}"' if op is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<polygon points="{p}" fill="{fill}"{st} stroke-linejoin="round"{o}/>'


def box(x, y, w, h, label="", fill="#FFFFFF", stroke=SLATE, size=24, tc=INK, bold=True,
        rx=8, sw=2.2, sub=None, subsize=23, subc=None, dash=None):
    out = [rect(x, y, w, h, fill, stroke, sw, rx, dash)]
    lines = label.split("\n") if label else []
    lh = size * 1.20
    sub_h = subsize * 1.25 if sub else 0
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
        out.append(ctext(x + w / 2, cy, sub, size=subsize, fill=subc or MUTED, bold=False))
    return "".join(out)


def card_header(x, y, w, num: int, title: str, accent=NAVY, soft=SOFT_BLUE, h=60,
                title_size: int = 26, right_tag: str | None = None) -> str:
    max_r = x + w - 16 - (tw(right_tag, 23, True) + 14 if right_tag else 0)
    if x + 64 + tw(title, title_size, True) > max_r:
        WARNINGS.append(f"overflow card_header w={w:.0f}: '{title}'")
    out = [
        path(f"M{x:.1f},{y + 14:.1f} a14,14 0 0 1 14,-14 H{x + w - 14:.1f} "
             f"a14,14 0 0 1 14,14 V{y + h:.1f} H{x:.1f} Z", color="none", sw=0, fill=soft),
        line(x + 2, y + h, x + w - 2, y + h, CARD_EDGE, 2.0),
        circle(x + 34, y + h / 2, 18, fill=accent, stroke="none", sw=0),
        ctext(x + 34, y + h / 2, str(num), size=23, fill="#FFFFFF", bold=True),
        ctext(x + 64, y + h / 2, title, size=title_size, fill=accent, bold=True, anchor="start"),
    ]
    if right_tag:
        out.append(ctext(x + w - 16, y + h / 2, right_tag, size=23, fill=accent, bold=True, anchor="end"))
    return "".join(out)


def stopwatch_icon(cx, cy, r=36, color=TEAL, bg="#FFFFFF") -> str:
    """Clean CAD-style technical stopwatch icon."""
    a1 = math.radians(40)
    sx, sy = cx + r * math.sin(a1), cy - r * math.cos(a1)
    crown_x = cx + (r + 9) * math.sin(math.radians(45))
    crown_y = cy - (r + 9) * math.cos(math.radians(45))
    cx0 = cx + r * math.sin(math.radians(45))
    cy0 = cy - r * math.cos(math.radians(45))
    sector = (f"M{cx:.1f},{cy:.1f} L{cx:.1f},{cy - r + 5:.1f} "
              f"A{r - 5:.1f},{r - 5:.1f} 0 0,1 {sx - 3:.1f},{sy + 3:.1f} Z")
    out = [
        line(cx, cy - r, cx, cy - r - 10, color, 4.0),
        rect(cx - 11, cy - r - 17, 22, 8, fill=color, stroke="none", sw=0, rx=3),
        line(cx0, cy0, crown_x, crown_y, color, 4.0),
        circle(cx, cy, r, fill=bg, stroke=color, sw=3.5),
        path(sector, color="none", sw=0, fill=color, op=0.22),
    ]
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        out.append(line(cx + (r - 9) * math.sin(rad), cy - (r - 9) * math.cos(rad),
                        cx + (r - 3) * math.sin(rad), cy - (r - 3) * math.cos(rad), color, 2.4))
    out.append(line(cx, cy, cx, cy - r * 0.62, color, 3.2))
    out.append(line(cx, cy, cx + r * 0.48, cy - r * 0.34, ORANGE, 3.2))
    out.append(circle(cx, cy, 4.2, fill=color, stroke="none", sw=0))
    return "".join(out)


def brace_down(x1, x2, y, h=14, color=SLATE, sw=2.4) -> str:
    m = (x1 + x2) / 2
    d = (f"M{x1:.1f},{y:.1f} Q{x1:.1f},{y + h:.1f} {x1 + 12:.1f},{y + h:.1f} "
         f"L{m - 12:.1f},{y + h:.1f} Q{m:.1f},{y + h:.1f} {m:.1f},{y + 2 * h:.1f} "
         f"Q{m:.1f},{y + h:.1f} {m + 12:.1f},{y + h:.1f} L{x2 - 12:.1f},{y + h:.1f} "
         f"Q{x2:.1f},{y + h:.1f} {x2:.1f},{y:.1f}")
    return path(d, color=color, sw=sw)


def brace_left(x, y1, y2, w=12, color=SLATE, sw=2.4) -> str:
    m = (y1 + y2) / 2
    d = (f"M{x:.1f},{y1:.1f} Q{x - w:.1f},{y1:.1f} {x - w:.1f},{y1 + 10:.1f} "
         f"L{x - w:.1f},{m - 10:.1f} Q{x - w:.1f},{m:.1f} {x - 2 * w:.1f},{m:.1f} "
         f"Q{x - w:.1f},{m:.1f} {x - w:.1f},{m + 10:.1f} L{x - w:.1f},{y2 - 10:.1f} "
         f"Q{x - w:.1f},{y2:.1f} {x:.1f},{y2:.1f}")
    return path(d, color=color, sw=sw)


def defs() -> str:
    cols = {NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED, "#FFFFFF"}
    ms = []
    for c in sorted(cols):
        ms.append(
            f'<marker id="ah{c[1:]}" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="11" '
            f'markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0,1.0 L10,5 L0,9.0 z" fill="{c}"/></marker>'
        )
    ms.append('<pattern id="hatchRed" width="10" height="10" patternUnits="userSpaceOnUse" '
              'patternTransform="rotate(45)"><rect width="10" height="10" fill="#FEE2E2"/>'
              '<line x1="0" y1="0" x2="0" y2="10" stroke="#F87171" stroke-width="3"/></pattern>')
    return "<defs>" + "".join(ms) + "</defs>"


def emit_svg(svg_stem: str, body: str) -> Path:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
           f'viewBox="0 0 {W} {H}">{defs()}<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
           f'{body}</svg>')
    svg_p = SVG_DIR / f"{svg_stem}.svg"
    pdf_p = PDF_DIR / f"v2_{svg_stem}.pdf"
    png_p = PNG_DIR / f"v2_{svg_stem}.png"
    svg_p.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_p), str(svg_p)], check=True)
    subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_p),
                    str(png_p.with_suffix(""))], check=True)
    fonts = subprocess.run(["pdffonts", str(pdf_p)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3:
        raise RuntimeError(f"Type 3 font detected in {pdf_p}")
    print(f"Built {pdf_p.name:36s} | Type3={type3}")
    return png_p


def emit_steps(stem: str, panels: list[str], always: str = "", emit_full: bool = False) -> list[Path]:
    out = []
    for s in range(1, len(panels) + 1):
        groups = []
        for idx, p in enumerate(panels, 1):
            if idx > s:
                continue  # 100% BLANK WHITE for future panels
            op = "1.0" if idx == s else PAST_OP
            groups.append(f'<g id="panel{idx}" opacity="{op}">{p}</g>')
        out.append(emit_svg(f"{stem}_step{s}", always + "".join(groups)))
    if emit_full:
        full_groups = [f'<g id="panel{idx}" opacity="1.0">{p}</g>' for idx, p in enumerate(panels, 1)]
        out.append(emit_svg(f"{stem}_full", always + "".join(full_groups)))
    return out


# ==============================================================================
# 1. v2_hotl_bridge.pdf (p44, standalone 1-page)
# ==============================================================================
def build_bridge() -> None:
    global _ACTIVE_TEXTS
    _ACTIVE_TEXTS = []
    o: list[str] = []

    # ---- Left 55%: Real SM86 21-Point Sectored Miss-Ratio Curve (x = 14..874, w = 860)
    lx, ly, lw, lh = 14, 14, 860, 754
    o.append(rect(lx, ly, lw, lh, CARD, CARD_EDGE, 2.2, 14))
    # Un-numbered header on left panel so (1)-(2)-(3) appear uniquely on the right cards!
    o.append(path(f"M{lx:.1f},{ly + 14:.1f} a14,14 0 0 1 14,-14 H{lx + lw - 14:.1f} "
                  f"a14,14 0 0 1 14,14 V{ly + 60:.1f} H{lx:.1f} Z", color="none", sw=0, fill=SOFT_BLUE))
    o.append(line(lx + 2, ly + 60, lx + lw - 2, ly + 60, CARD_EDGE, 2.0))
    o.append(ctext(lx + 26, ly + 30, "Ampere (SM86) Sectored Miss-Ratio Curve  (21 Sizes)",
                   size=26, fill=NAVY, bold=True, anchor="start"))

    px0, px1 = 140, 840
    py0, py1 = 656, 116  # py0 = 48%, py1 = 104%
    pw, ph = px1 - px0, py0 - py1

    def x_map(k_idx: float) -> float:
        return px0 + (k_idx / 20.0) * pw

    def y_map(pct: float) -> float:
        return py0 - ((pct - 48.0) / 56.0) * ph

    # Grid + Y ticks (50%..100%)
    o.append(rect(px0, py1, pw, ph, "#FFFFFF", "none", 0, 0))
    for pct in (50, 60, 70, 80, 90, 100):
        yy = y_map(pct)
        o.append(line(px0, yy, px1, yy, "#E2E8F0", 1.6))
        o.append(ctext(px0 - 14, yy, f"{pct}%", 23, SLATE, anchor="end"))
    o.append(text(42, (py0 + py1) / 2, "32B Sector Miss Ratio", 25, NAVY, True, rot=-90))

    # X ticks (128B .. 128 MiB across 2^0 .. 2^20 lines, highlighting 32 KiB knee!)
    xt_specs = [(0, "128B"), (4, "2 KiB"), (8, "32 KiB"), (12, "512 KiB"), (16, "8 MiB"), (20, "128 MiB")]
    for k_idx, lab in xt_specs:
        xx = x_map(k_idx)
        is_knee = k_idx == 8
        o.append(line(xx, py0, xx, py0 + 8, SLATE, 2.2))
        anc = "end" if k_idx == 20 else "middle"
        o.append(text(xx + (8 if k_idx == 20 else 0), py0 + 36, lab, 23,
                      NAVY if is_knee else SLATE, bold=is_knee, anchor=anc))
    o.append(text((px0 + px1) / 2, 740, "Cache Capacity (128B \u2013 128 MiB)", 25, NAVY, True))

    # Exact verified 21-point SM86 empirical arrays (load_mrc_21pt("sm86"))
    exact_21 = [91.50, 73.10, 70.49, 61.59, 61.20, 59.58, 59.46, 59.46, 56.78, 56.78, 56.78,
                56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78]
    scalar_21 = [100.00, 100.00, 100.00, 96.61, 83.33, 72.34, 63.95, 62.26, 58.68, 57.80, 57.65,
                 57.60, 57.48, 57.43, 57.31, 57.18, 57.05, 56.96, 56.78, 56.78, 56.78]
    ours_21 = [92.82, 75.01, 72.95, 63.97, 62.04, 59.81, 59.46, 59.46, 56.78, 56.78, 56.78,
               56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78, 56.78]

    # Shaded error gap polygon between Exact and Scalar Warp Clock
    shade_pts = [(x_map(k), y_map(exact_21[k])) for k in range(21)] + [
        (x_map(k), y_map(scalar_21[k])) for k in range(20, -1, -1)
    ]
    o.append(poly(shade_pts, PALE_RED, "none", 0, op=0.58))

    # Vertical guide at True SM86 Knee (32 KiB, k = 8, 56.78%)
    kx_true, ky_true = x_map(8), y_map(56.78)
    o.append(line(kx_true, ky_true, kx_true, py0, NAVY, 2.4, dash="7 5"))

    # Axes lines
    o.append(line(px0, py0, px1 + 10, py0, SLATE, 2.8, head="end"))
    o.append(line(px0, py0, px0, py1 - 10, SLATE, 2.8, head="end"))

    # Plot Exact Stack Tree (Navy)
    d_exact = "M " + " L ".join(f"{x_map(k):.1f} {y_map(exact_21[k]):.1f}" for k in range(21))
    o.append(path(d_exact, NAVY, 5.0))

    # Plot Scalar Warp Clock (Orange dashed)
    d_scalar = "M " + " L ".join(f"{x_map(k):.1f} {y_map(scalar_21[k]):.1f}" for k in range(21))
    o.append(path(d_scalar, ORANGE, 4.4, dash="12 7"))
    for k in range(0, 21, 3):
        xx, yy = x_map(k), y_map(scalar_21[k])
        o.append(rect(xx - 6, yy - 6, 12, 12, ORANGE, "#FFFFFF", 1.5, 2))

    # Plot Our Volume-Clock HOTL (Teal open rings hugging Exact across all 21 points)
    d_ours = "M " + " L ".join(f"{x_map(k):.1f} {y_map(ours_21[k]):.1f}" for k in range(21))
    o.append(path(d_ours, TEAL, 2.6, dash="5 5"))
    for k in range(0, 21, 2):
        o.append(circle(x_map(k), y_map(ours_21[k]), 8.5, fill="#FFFFFF", stroke=TEAL, sw=3.5))
    o.append(circle(kx_true, ky_true, 7.0, fill=NAVY, stroke="#FFFFFF", sw=1.8))

    # Horizontal knee-shift double-arrow across the pink distortion zone (at 73% miss level)
    y_shift_arr = y_map(73.0)
    o.append(line(x_map(1.1), y_shift_arr, x_map(4.9), y_shift_arr, CRIMSON, 4.6, head="both"))
    o.append(box(426, 286, 412, 86, "4\u20138\u00d7 Rightward Shift", SOFT_RED, CRIMSON, 26, CRIMSON,
                 rx=10, sw=2.6, sub="Scalar Clock Over-Sizes L1", subsize=23, subc=DRED))
    o.append(line(426, 344, x_map(5.1) + 8, y_map(72.34) - 2, CRIMSON, 2.8, head="end"))

    # True 32 KiB Knee pill cleanly BELOW the 56.8% curve (zero curve crossings!)
    o.append(box(150, 594, 254, 50, "32 KiB Knee (56.8%)", SOFT_BLUE, NAVY, 23, NAVY, rx=8, sw=2.2))
    o.append(line(404, 616, kx_true - 8, ky_true + 10, NAVY, 2.6, head="end"))

    # Our Volume HOTL badge placed cleanly ABOVE the 56.8% plateau
    o.append(box(436, 424, 402, 84, "0.34\u20130.44 pp \u00b7 O(1)/Access", SOFT_TEAL, TEAL, 25, DTEAL,
                 rx=10, sw=2.6, sub="O(N) Pass, Hugs Exact Tree", subsize=23, subc=TEAL))
    o.append(line(600, 508, x_map(13), y_map(56.78) - 12, TEAL, 2.8, head="end"))

    # Top-right Legend Box inside plot (cleanly right of k=0..3 100% ceiling)
    lgx, lgy, lgw, lgh = 392, 92, 456, 152
    o.append(rect(lgx, lgy, lgw, lgh, "#FFFFFF", BORDER, 1.8, 10))
    r1y = lgy + 30
    o.append(line(lgx + 14, r1y, lgx + 54, r1y, NAVY, 4.8))
    o.append(circle(lgx + 34, r1y, 5.5, fill=NAVY, stroke="none", sw=0))
    o.append(ctext(lgx + 64, r1y, "Exact Tree", 23, NAVY, True, anchor="start"))
    o.append(box(lgx + 220, r1y - 18, 222, 36, "10\u201320\u00d7 Too Slow", PALE_RED, CRIMSON,
                 23, CRIMSON, rx=16, sw=1.8))
    r2y = lgy + 76
    o.append(line(lgx + 14, r2y, lgx + 54, r2y, ORANGE, 4.4, dash="10 6"))
    o.append(rect(lgx + 28, r2y - 6, 12, 12, ORANGE, "#FFFFFF", 1.2, 2))
    o.append(ctext(lgx + 64, r2y, "Scalar Warp Clock (O(1)/Access)", 23, DORANGE, True, anchor="start"))
    r3y = lgy + 122
    o.append(line(lgx + 14, r3y, lgx + 54, r3y, TEAL, 2.8, dash="5 5"))
    o.append(circle(lgx + 34, r3y, 8.0, fill="#FFFFFF", stroke=TEAL, sw=3.4))
    o.append(ctext(lgx + 64, r3y, "Our Coupled HRD\u2013HOTL", 23, DTEAL, True, anchor="start"))

    # ---- Right 45%: 3 Chained Visual Icon-Cards (x = 892..1574, w = 682)
    rx0, rw = 892, 682

    # Card 1: Mattson Stack Inclusion (y = 14..234)
    c1y, ch = 14, 220
    o.append(rect(rx0, c1y, rw, ch, "#FFFFFF", NAVY, 2.2, 14))
    o.append(card_header(rx0, c1y, rw, 1, "Mattson Stack Inclusion", NAVY, SOFT_BLUE, 54))
    sx, sy = rx0 + 24, c1y + 68
    for idx, (fc, ec, lb) in enumerate([
        (PALE_TEAL, TEAL, "Hit"),
        (PALE_TEAL, TEAL, "Hit"),
        (PALE_RED, CRIMSON, "Miss"),
        (PALE_RED, CRIMSON, "Miss"),
    ]):
        yy = sy + idx * 34 + (6 if idx >= 2 else 0)
        o.append(box(sx, yy, 136, 30, lb, fc, ec, 23, DTEAL if idx < 2 else CRIMSON, rx=4, sw=1.8))
    o.append(line(sx - 10, sy + 71, sx + 148, sy + 71, ORANGE, 3.0, dash="7 5"))
    o.append(box(rx0 + 186, c1y + 72, 474, 66, "1 Pass = All Cache Sizes", SOFT_BLUE, NAVY,
                 25, NAVY, rx=10, sw=2.0))
    o.append(box(rx0 + 186, c1y + 150, 474, 66, "Search Tree: 10\u201320\u00d7 Too Slow", PALE_RED,
                 CRIMSON, 24, CRIMSON, rx=10, sw=2.0))

    # Connector 1 -> 2
    o.append(line(rx0 + rw / 2, 238, rx0 + rw / 2, 276, TEAL, 4.2, head="end"))

    # Card 2: HOTL: Stopwatch to Footprint Slope (ASPLOS '13)
    c2y = 280
    o.append(rect(rx0, c2y, rw, ch, "#FFFFFF", TEAL, 2.2, 14))
    o.append(card_header(rx0, c2y, rw, 2, "HOTL: Stopwatch to Footprint Slope", DTEAL, SOFT_TEAL, 54,
                         title_size=24, right_tag="ASPLOS '13"))

    # Spelled-out 3 nodes (zero cold FP/RT/MR acronyms!)
    o.append(box(rx0 + 96, c2y + 66, 124, 42, "Footprint", PALE_TEAL, TEAL, 23, DTEAL, rx=16, sw=2.2))
    o.append(box(rx0 + 14, c2y + 164, 144, 42, "Reuse Time", SOFT_BLUE, NAVY, 23, NAVY, rx=16, sw=2.2))
    o.append(box(rx0 + 180, c2y + 164, 130, 42, "Miss Ratio", PALE_AMBER, ORANGE, 23, DORANGE, rx=16, sw=2.2))
    o.append(line(rx0 + 90, c2y + 160, rx0 + 132, c2y + 112, TEAL, 3.0, head="both"))
    o.append(line(rx0 + 186, c2y + 112, rx0 + 232, c2y + 160, ORANGE, 3.0, head="both"))
    o.append(line(rx0 + 160, c2y + 185, rx0 + 178, c2y + 185, CRIMSON, 2.4, dash="4 3"))
    mx_b, ty_b = rx0 + 169, c2y + 185
    o.append(line(mx_b - 5, ty_b - 5, mx_b + 5, ty_b + 5, CRIMSON, 2.6))
    o.append(line(mx_b - 5, ty_b + 5, mx_b + 5, ty_b - 5, CRIMSON, 2.6))

    o.append(rect(rx0 + 322, c2y + 72, 344, 66, SOFT_TEAL, TEAL, 2.0, 10))
    o.append(ctext(rx0 + 336, c2y + 105, "O(1)/Acc", 23, DTEAL, True, anchor="start"))
    o.append(line(rx0 + 442, c2y + 105, rx0 + 474, c2y + 105, DTEAL, 3.0, head="end"))
    o.append(ctext(rx0 + 652, c2y + 105, "O(B) Footprint", 23, DTEAL, True, anchor="end"))
    o.append(box(rx0 + 322, c2y + 150, 344, 66, "Footprint Slope = Miss Ratio", PALE_AMBER, ORANGE,
                 23, DORANGE, rx=10, sw=2.0))

    # Connector 2 -> 3
    o.append(line(rx0 + rw / 2, 504, rx0 + rw / 2, 542, ORANGE, 4.2, head="end"))

    # Card 3: Coupled Sectored HRD + Volume Clock (y = 546..768)
    c3y = 546
    o.append(rect(rx0, c3y, rw, 222, "#FFFFFF", ORANGE, 2.2, 14))
    o.append(card_header(rx0, c3y, rw, 3, "Coupled Sectored HRD + Volume Clock", DORANGE, PALE_AMBER, 54,
                         title_size=25))
    bx, by = rx0 + 22, c3y + 72
    o.append(box(bx, by + 5, 62, 46, "Tag", NAVY, NAVY, 23, "#FFFFFF", rx=5))
    o.append(line(bx + 62, by + 28, bx + 74, by + 28, NAVY, 2.4))
    for s_idx in range(4):
        on = s_idx in (0, 2)
        o.append(box(bx + 74 + s_idx * 66, by, 62, 56, f"S{s_idx}",
                     PALE_TEAL if on else "#FFFFFF", TEAL if on else BORDER,
                     22, DTEAL if on else MUTED, rx=4, sw=2.2))
    o.append(line(bx + 342, by + 28, bx + 382, by + 28, TEAL, 3.4, head="both"))
    o.append(box(bx + 388, by, 250, 56, "5-Int HRD\u2013HOTL", SOFT_TEAL, TEAL, 24, DTEAL, rx=8, sw=2.4))
    o.append(box(rx0 + 22, c3y + 144, 304, 62, "20B / Line, 0 Trees", SOFT_BLUE, NAVY, 24, NAVY, rx=10))
    o.append(box(rx0 + 340, c3y + 144, 324, 62, "0.34\u20130.44 pp \u00b7 O(N) Pass", TEAL, DTEAL, 23, "#FFFFFF", rx=10))

    emit_svg("hotl_bridge", "".join(o))


# ==============================================================================
# 2. v2_hotl_mattson_step{1,2,3}.pdf (p45..p47, 3-step progressive)
# ==============================================================================
def build_mattson() -> None:
    global _ACTIVE_TEXTS

    # ---- Panel 1: Access Tape [A][B][C][D][B][A] -> Reuse Distance = 3
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    x1, y0, cw, ch = 14, 14, 500, 754
    p1.append(rect(x1, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p1.append(card_header(x1, y0, cw, 1, "Reuse Distance", NAVY, SOFT_BLUE, 60))
    p1.append(text(x1 + cw / 2, 110, "Unique blocks between two touches", 24, SLATE))

    tape = ["A", "B", "C", "D", "B", "A"]
    tw_cell, gap = 70, 6
    tx0 = x1 + (cw - (6 * tw_cell + 5 * gap)) / 2
    ty = 222
    ax_start = tx0 + tw_cell / 2
    ax_end = tx0 + 5 * (tw_cell + gap) + tw_cell / 2
    p1.append(path(f"M {ax_start:.1f} {ty - 6:.1f} C {ax_start + 30:.1f} 122, "
                   f"{ax_end - 30:.1f} 122, {ax_end:.1f} {ty - 6:.1f}",
                   ORANGE, 4.2, head="end"))
    p1.append(box(x1 + 124, 128, 252, 42, "Span Between A's", SOFT_AMBER, ORANGE, 23, DORANGE, rx=18, sw=2.0))

    # Ding & Zhong PLDI '03 Fig. 1b idiom: strike earlier duplicate B (i=1), keep final {C, D, B}
    for i, sym in enumerate(tape):
        cx = tx0 + i * (tw_cell + gap)
        if i in (0, 5):
            fc, ec, tc = PALE_AMBER, ORANGE, DORANGE
        elif i == 1:
            fc, ec, tc = GREY2, BORDER, MUTED
        else:
            fc, ec, tc = PALE_TEAL, TEAL, DTEAL
        p1.append(box(cx, ty, tw_cell, 74, sym, fc, ec, 28, tc, rx=8, sw=3.0 if i in (0, 5) else 2.2))
        if i == 1:
            p1.append(line(cx + 12, ty + 60, cx + tw_cell - 12, ty + 14, CRIMSON, 3.0))
            p1.append(text(cx + tw_cell / 2, ty + 100, "repeat", 23, CRIMSON, True))

    # Brace under intervening {B, C, D, B}
    bx_l = tx0 + (tw_cell + gap) + 4
    bx_r = tx0 + 4 * (tw_cell + gap) + tw_cell - 4
    p1.append(brace_down(bx_l, bx_r, ty + 110, h=14, color=TEAL, sw=2.8))

    # 3 Unique Blocks {B, C, D}
    p1.append(text(x1 + cw / 2, 388, "3 Unique Intervening Blocks", 25, DTEAL, True))
    ux0 = x1 + (cw - (3 * 102 + 2 * 18)) / 2
    for j, u_sym in enumerate(["B", "C", "D"]):
        p1.append(box(ux0 + j * 120, 410, 102, 74, u_sym, PALE_TEAL, TEAL, 28, DTEAL, rx=10, sw=2.8))
    p1.append(text(x1 + cw / 2, 526, "Duplicate B counted once", 23, MUTED))

    # Bottom Hero Pill
    p1.append(box(x1 + 26, 566, cw - 52, 174, "Reuse Distance = 3", SOFT_AMBER, ORANGE,
                  32, DORANGE, rx=14, sw=2.8, sub="Hits any LRU cache > 3 blocks", subsize=24, subc=SLATE))

    # ---- Panel 2: Mattson Stack Inclusion Visual (Contiguous Stack + Cut-Lines)
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    x2 = 544
    p2.append(line(518, 391, 540, 391, NAVY, 3.6, head="end"))
    p2.append(rect(x2, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p2.append(card_header(x2, y0, cw, 2, "Mattson Stack Inclusion", DTEAL, SOFT_TEAL, 60))

    sx, sw_stk = x2 + 42, 148
    p2.append(text(sx + sw_stk / 2, 108, "MRU (Newest)", 23, DTEAL, True))

    # Contiguous 6-slot LRU SRAM column (6 x 76px = 456px, y = 124..580)
    sy0, sh_slot = 124, 76
    stack_rows = [
        ("1: Block B", PALE_TEAL, TEAL, DTEAL),
        ("2: Block D", PALE_TEAL, TEAL, DTEAL),
        ("3: Block C", PALE_TEAL, TEAL, DTEAL),
        ("4: Block A \u2605", PALE_AMBER, ORANGE, DORANGE),
        ("5..8: Older", PALE_RED, CRIMSON, CRIMSON),
        ("> 8: Evicted", PALE_RED, CRIMSON, CRIMSON),
    ]
    for r_i, (rlab, rfc, rec, rtc) in enumerate(stack_rows):
        ry_s = sy0 + r_i * sh_slot
        p2.append(box(sx, ry_s, sw_stk, sh_slot, rlab, rfc, rec, 23, rtc,
                      rx=0, sw=3.0 if r_i == 3 else 2.0))

    # Left nested prefix curly brace for 4-Block Cache cutoff
    p2.append(brace_left(sx - 5, sy0 + 4, sy0 + 4 * sh_slot - 4, w=10, color=TEAL, sw=2.8))
    p2.append(text(sx - 28, sy0 + 2 * sh_slot, "Top 4", 23, DTEAL, True, rot=-90))
    p2.append(brace_left(sx - 5, sy0 + 4 * sh_slot + 4, sy0 + 6 * sh_slot - 4, w=10, color=CRIMSON, sw=2.6))
    p2.append(text(sx - 28, sy0 + 5 * sh_slot, "> 4", 23, CRIMSON, True, rot=-90))

    p2.append(text(sx + sw_stk / 2, 610, "LRU (Oldest)", 23, CRIMSON, True))

    # Horizontal Dashed Cut-Lines at 2 Blocks (y=276), 4 Blocks (y=428), 8 Blocks (y=504)
    rx_zone = sx + sw_stk + 8
    zw = x2 + cw - 12 - rx_zone

    p2.append(box(rx_zone + 4, 134, zw - 4, 96, "Block A in Slot 4", SOFT_AMBER, ORANGE, 24, DORANGE,
                  rx=10, sw=2.2, sub="Hit iff Capacity \u2265 4", subsize=23, subc=SLATE))

    y_c2 = sy0 + 2 * sh_slot  # 276
    p2.append(line(sx - 4, y_c2, rx_zone + 6, y_c2, CRIMSON, 3.2, dash="8 5"))
    p2.append(box(rx_zone + 4, y_c2 - 23, zw - 4, 46, "2-Block Cache: A Misses", PALE_RED, CRIMSON, 23, CRIMSON, rx=18, sw=2.2))

    y_c4 = sy0 + 4 * sh_slot  # 428
    p2.append(line(sx - 4, y_c4, rx_zone + 6, y_c4, TEAL, 3.8, dash="8 5"))
    p2.append(box(rx_zone + 4, y_c4 - 23, zw - 4, 46, "4-Block Cache: A Hits", SOFT_TEAL, TEAL, 23, DTEAL, rx=18, sw=2.6))

    y_c8 = sy0 + 5 * sh_slot  # 504
    p2.append(line(sx - 4, y_c8, rx_zone + 6, y_c8, NAVY, 3.2, dash="8 5"))
    p2.append(box(rx_zone + 4, y_c8 - 23, zw - 4, 46, "8-Block Cache: A Hits", SOFT_BLUE, NAVY, 23, NAVY, rx=18, sw=2.2))

    p2.append(box(rx_zone + 4, 542, zw - 4, 80, "Below Cut = Evicted", PALE_RED, CRIMSON, 23, CRIMSON,
                  rx=10, sw=2.2, sub="Slots > Capacity C", subsize=23, subc=DRED))

    # Bottom Hero Badge
    p2.append(box(x2 + 24, 638, cw - 48, 106, "1 Pass = All Cache Sizes", TEAL, DTEAL,
                  28, "#FFFFFF", rx=12, sw=2.4, sub="Nested LRU stack prefixes", subsize=23, subc=SOFT_TEAL))

    # ---- Panel 3: Why Search Trees Bottleneck -> O(1) Stopwatch
    _ACTIVE_TEXTS = []
    p3: list[str] = []
    x3 = 1074
    p3.append(line(1048, 391, 1070, 391, CRIMSON, 3.6, head="end"))
    p3.append(rect(x3, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p3.append(card_header(x3, y0, cw, 3, "Why Search Trees Bottleneck", CRIMSON, SOFT_RED, 60))

    tcx = x3 + cw / 2
    p3.append(rect(x3 + 22, 90, cw - 44, 398, SOFT_RED, CRIMSON, 2.0, 12))
    p3.append(text(tcx, 124, "Balanced Search Tree (M Lines)", 24, DRED, True))

    n_root = (tcx, 168)
    n_l1a, n_l1b = (tcx - 116, 246), (tcx + 116, 246)
    leaves = [(tcx - 172, 326), (tcx - 60, 326), (tcx + 60, 326), (tcx + 172, 326)]

    for pa, pb in [(n_root, n_l1a), (n_l1a, leaves[0]), (n_l1a, leaves[1]), (n_l1b, leaves[3])]:
        p3.append(line(pa[0], pa[1] + 20, pb[0], pb[1] - 20, "#94A3B8", 2.4))

    # Red pointer-hop arrows
    p3.append(line(n_root[0] + 18, n_root[1] + 20, n_l1b[0] - 18, n_l1b[1] - 20, CRIMSON, 4.0, head="end"))
    p3.append(line(n_l1b[0] - 14, n_l1b[1] + 20, leaves[2][0] + 12, leaves[2][1] - 20, CRIMSON, 4.0, head="end"))
    p3.append(path(f"M {leaves[2][0] + 46:.1f} {leaves[2][1]:.1f} "
                   f"C {tcx + 150:.1f} 300, {tcx + 152:.1f} 190, {n_root[0] + 50:.1f} {n_root[1]:.1f}",
                   CRIMSON, 3.0, dash="6 4", head="end"))

    p3.append(box(n_root[0] - 48, n_root[1] - 21, 96, 42, "Root", PALE_RED, CRIMSON, 23, DRED, rx=8, sw=2.6))
    p3.append(box(n_l1a[0] - 44, n_l1a[1] - 21, 88, 42, "Node", "#FFFFFF", "#94A3B8", 23, SLATE, rx=8))
    p3.append(box(n_l1b[0] - 46, n_l1b[1] - 21, 92, 42, "Hop 1", PALE_RED, CRIMSON, 23, CRIMSON, rx=8, sw=2.6))
    for k_lf, (lx_n, ly_n) in enumerate(leaves):
        hot = k_lf == 2
        p3.append(box(lx_n - 46, ly_n - 21, 92, 42, "Hop 2" if hot else "Leaf",
                      PALE_RED if hot else "#FFFFFF", CRIMSON if hot else "#94A3B8",
                      23, CRIMSON if hot else MUTED, rx=8, sw=2.6 if hot else 1.8))

    p3.append(box(x3 + 18, 368, cw - 36, 108,
                  "log M hops/access (O(N log M) trace)\n50.2M sector accesses (23,950 launches)",
                  "#FFFFFF", CRIMSON, 23, DRED, rx=10, sw=2.4,
                  sub="10\u201320\u00d7 slower than Next-Event", subsize=23, subc=CRIMSON))

    p3.append(line(tcx, 494, tcx, 544, TEAL, 4.4, head="end"))
    p3.append(ctext(tcx + 18, 518, "Replace tree", 23, DTEAL, True, anchor="start"))

    p3.append(rect(x3 + 22, 550, cw - 44, 194, SOFT_TEAL, TEAL, 2.6, 14))
    p3.append(stopwatch_icon(x3 + 94, 654, r=44, color=TEAL, bg="#FFFFFF"))
    p3.append(text(x3 + 160, 622, "O(1)/Access Stopwatch", 26, DTEAL, True, anchor="start"))
    p3.append(text(x3 + 160, 666, "1 array timestamp", 24, SLATE, anchor="start"))
    p3.append(text(x3 + 160, 706, "O(N) pass, zero trees", 24, TEAL, True, anchor="start"))

    emit_steps("hotl_mattson", ["".join(p1), "".join(p2), "".join(p3)], emit_full=True)


# ==============================================================================
# 3. v2_hotl_convertible_step{1,2}.pdf (2-step progressive)
# ==============================================================================
def build_convertible() -> None:
    global _ACTIVE_TEXTS

    # ---- Panel 1 (Left Half): Stopwatch Reuse Time -> Denning Sliding-Window Footprint
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    lx, y0, hw, hh = 14, 14, 764, 754
    p1.append(rect(lx, y0, hw, hh, CARD, CARD_EDGE, 2.2, 14))
    p1.append(card_header(lx, y0, hw, 1, "HOTL: O(1) Stopwatch to Window Footprint", NAVY, SOFT_BLUE, 60))

    # Top Sub-card: Access tape [W][X][Y][Z][Y][X] + O(1)/Access Stopwatch
    p1.append(rect(lx + 20, 90, hw - 40, 274, "#FFFFFF", BORDER, 2.0, 12))
    p1.append(text(lx + 40, 126, "Reuse Time: O(1) per Access (No Tree)", 24, DTEAL, True, anchor="start"))

    tape = ["W", "X", "Y", "Z", "Y", "X"]
    tw_c, gap_c = 76, 8
    tx0 = lx + 42
    ty = 176
    for i, sym in enumerate(tape):
        cx = tx0 + i * (tw_c + gap_c)
        hot = sym == "Y"
        p1.append(text(cx + tw_c / 2, ty - 12, f"t={i + 1}", 22, TEAL if hot else MUTED, bold=hot))
        p1.append(box(cx, ty, tw_c, 70, sym, PALE_TEAL if hot else SOFT_BLUE,
                      TEAL if hot else NAVY, 28, DTEAL if hot else NAVY,
                      rx=8, sw=3.2 if hot else 2.0))

    y_c1 = tx0 + 2 * (tw_c + gap_c) + tw_c / 2
    y_c2 = tx0 + 4 * (tw_c + gap_c) + tw_c / 2
    p1.append(line(y_c1, ty + 88, y_c2, ty + 88, TEAL, 4.0, head="both"))
    p1.append(box(lx + 36, ty + 104, 462, 44, "Stopwatch: t=5 \u2212 t=3 (1 intervening tick)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=18, sw=2.2))

    sw_cx, sw_cy = lx + 642, 220
    p1.append(stopwatch_icon(sw_cx, sw_cy, r=42, color=TEAL, bg=SOFT_TEAL))
    p1.append(text(sw_cx, 300, "O(1)/Access", 24, DTEAL, True))
    p1.append(text(sw_cx, 334, "1 Subtract", 23, SLATE))

    p1.append(line(lx + hw / 2, 368, lx + hw / 2, 410, TEAL, 4.0, head="end"))
    p1.append(ctext(lx + hw / 2 + 18, 389, "Denning window model", 23, DTEAL, True, anchor="start"))

    # Bottom Sub-card: All 4 Sliding Windows of width w = 3 ((3+3+2+3)/4 = 2.75 blocks) -> fp(w)
    p1.append(rect(lx + 20, 416, hw - 40, 338, "#FFFFFF", BORDER, 2.0, 12))
    p1.append(text(lx + 36, 446, "Window w = 3: (3+3+2+3)/4 = 2.75 blocks to fp(w)",
                   24, NAVY, True, anchor="start"))

    mx0, m_cw, m_gap = lx + 30, 48, 4
    my = 462
    for i, sym in enumerate(tape):
        p1.append(box(mx0 + i * (m_cw + m_gap), my, m_cw, 38, sym, SOFT_BLUE, NAVY, 23, NAVY, rx=5, sw=1.8))

    win_specs = [
        (0, 508, ORANGE, PALE_AMBER, "3 blocks"),
        (1, 550, ORANGE, PALE_AMBER, "3 blocks"),
        (2, 592, TEAL, PALE_TEAL, "2 blocks"),
        (3, 634, ORANGE, PALE_AMBER, "3 blocks"),
    ]
    w_span = 3 * m_cw + 2 * m_gap
    for start_i, wy, wc, wbg, wlab in win_specs:
        wx = mx0 + start_i * (m_cw + m_gap)
        p1.append(rect(wx, wy, w_span, 34, wbg, wc, 2.4, 6))
        p1.append(ctext(wx + w_span / 2, wy + 17, "w = 3", 23, DORANGE if wc == ORANGE else DTEAL, True))
        p1.append(ctext(mx0 + 6 * (m_cw + m_gap) + 12, wy + 17, wlab, 23, SLATE, True, anchor="start"))

    p1.append(line(lx + 454, 588, lx + 484, 588, NAVY, 3.4, head="end"))

    # Right: Concave Footprint Curve fp(w) (labels cleanly clear of curve!)
    fx0, fy0, fx1, fy1 = lx + 536, 646, lx + 728, 496
    p1.append(line(fx0, fy0, fx1, fy0, SLATE, 2.6, head="end"))
    p1.append(line(fx0, fy0, fx0, fy1, SLATE, 2.6, head="end"))
    p1.append(text((fx0 + fx1) / 2, 680, "Window Width w", 23, NAVY, True))
    p1.append(text(fx0 - 26, (fy0 + fy1) / 2, "Distinct Blocks", 23, NAVY, True, rot=-90))
    p1.append(path(f"M {fx0:.1f} {fy0:.1f} C {fx0 + 36:.1f} {fy0 - 94:.1f}, "
                   f"{fx0 + 108:.1f} {fy0 - 128:.1f}, {fx1 - 10:.1f} {fy1 + 18:.1f}",
                   TEAL, 5.0))
    p1.append(text((fx0 + fx1) / 2 + 8, fy1 - 6, "Footprint fp(w)", 24, DTEAL, True))
    p1.append(text(fx0 + 112, fy0 - 30, "Concave Curve", 23, TEAL, True))

    # Bottom pill clarifying O(B) histogram evaluation (no brute-force window scan)
    p1.append(box(lx + 36, 696, hw - 72, 46,
                  "Computed in O(B) from Histogram (No Window Scan)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=18, sw=2.2))

    # ---- Panel 2 (Right Half): HOTL Convertible Triangle & Geometric Slope = Miss Ratio
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    rx = 810
    p2.append(line(782, 391, 806, 391, TEAL, 3.8, head="end"))
    p2.append(rect(rx, y0, hw, hh, CARD, CARD_EDGE, 2.2, 14))
    p2.append(card_header(rx, y0, hw, 2, "HOTL Convertible Triangle & Curve Slope", DTEAL, SOFT_TEAL, 60))

    # Top Sub-card: 3-Node Convertible Triangle (Yuan-Ding-Denning TACO '19 Fig. 4)
    p2.append(rect(rx + 20, 90, hw - 40, 294, "#FFFFFF", BORDER, 2.0, 12))
    mid_x = rx + hw / 2

    p2.append(box(mid_x - 174, 102, 348, 84, "Window Footprint", SOFT_TEAL, TEAL,
                  25, DTEAL, rx=12, sw=2.8, sub="Working Set Size", subsize=23, subc=SLATE))
    p2.append(box(rx + 28, 282, 266, 86, "Reuse Time", SOFT_BLUE, NAVY,
                  25, NAVY, rx=12, sw=2.8, sub="O(1)/Access", subsize=23, subc=SLATE))
    p2.append(box(rx + hw - 294, 282, 266, 86, "Miss Ratio & RD", SOFT_AMBER, ORANGE,
                  25, DORANGE, rx=12, sw=2.8, sub="Curve Slope", subsize=23, subc=SLATE))

    # Bidirectional Convertible Arms
    p2.append(line(rx + 178, 276, mid_x - 88, 192, TEAL, 4.0, head="both"))
    p2.append(text(rx + 138, 224, "Sliding", 23, DTEAL, True, anchor="end"))
    p2.append(text(rx + 138, 252, "Window", 23, DTEAL, True, anchor="end"))

    p2.append(line(mid_x + 88, 192, rx + hw - 178, 276, ORANGE, 4.0, head="both"))
    p2.append(text(rx + hw - 138, 224, "Curve", 23, DORANGE, True, anchor="start"))
    p2.append(text(rx + hw - 138, 252, "Slope", 23, DORANGE, True, anchor="start"))

    # Bottom crossed-out direct shortcut (Yuan Fig. 4: repeats break direct RI -> RD map!)
    p2.append(line(rx + 302, 318, rx + hw - 302, 318, CRIMSON, 2.8, dash="7 5"))
    p2.append(circle(mid_x, 318, 16, fill=PALE_RED, stroke=CRIMSON, sw=2.4))
    p2.append(ctext(mid_x, 318, "\u00d7", 26, CRIMSON, True))
    p2.append(text(mid_x, 362, "No Direct Map", 23, CRIMSON, True))
    p2.append(box(mid_x - 84, 222, 168, 40, "Convertible", SOFT_TEAL, TEAL, 23, DTEAL, rx=16, sw=2.0))

    # Bottom Sub-card: Geometric Zoom on Concave fp(w) Curve (Slope = Miss Ratio)
    p2.append(rect(rx + 20, 400, hw - 40, 348, "#FFFFFF", BORDER, 2.0, 12))
    p2.append(text(rx + 40, 436, "Geometric Rise-Over-Run at Footprint = Cache Size C",
                   24, NAVY, True, anchor="start"))

    # gx0 = rx + 168 leaves generous 44px gap between rotated "Footprint" and "Size C"
    gx0, gy0, gx1, gy1 = rx + 168, 694, rx + 720, 464
    p2.append(line(gx0, gy0, gx1, gy0, SLATE, 2.8, head="end"))
    p2.append(line(gx0, gy0, gx0, gy1, SLATE, 2.8, head="end"))
    p2.append(text((gx0 + gx1) / 2, 734, "Window Width w", 24, NAVY, True))
    p2.append(text(rx + 48, (gy0 + gy1) / 2, "Footprint", 24, NAVY, True, rot=-90))

    cp0, cp1, cp2, cp3 = (gx0, gy0), (gx0 + 78, 558), (gx0 + 248, 496), (gx1 - 14, 470)

    def bez(t: float) -> tuple[float, float]:
        u = 1.0 - t
        bx = u**3 * cp0[0] + 3 * u**2 * t * cp1[0] + 3 * u * t**2 * cp2[0] + t**3 * cp3[0]
        by = u**3 * cp0[1] + 3 * u**2 * t * cp1[1] + 3 * u * t**2 * cp2[1] + t**3 * cp3[1]
        return bx, by

    pt1 = bez(0.32)
    pt2 = bez(0.62)

    # Shaded Rise-Over-Run Right Triangle
    p2.append(poly([pt1, (pt2[0], pt1[1]), pt2], PALE_AMBER, "none", 0))
    p2.append(line(pt1[0], pt1[1], pt2[0], pt1[1], ORANGE, 4.0))
    p2.append(line(pt2[0], pt1[1], pt2[0], pt2[1], CRIMSON, 4.2))
    p2.append(line(pt1[0], pt1[1], pt2[0], pt2[1], DORANGE, 3.0, dash="6 4"))

    p2.append(path(f"M {cp0[0]:.1f} {cp0[1]:.1f} C {cp1[0]:.1f} {cp1[1]:.1f}, "
                   f"{cp2[0]:.1f} {cp2[1]:.1f}, {cp3[0]:.1f} {cp3[1]:.1f}", TEAL, 5.2))

    # Cache Size C horizontal lookup + vertical drop to w*
    p2.append(line(gx0, pt1[1], pt1[0] - 6, pt1[1], NAVY, 3.2, dash="8 5", head="end"))
    p2.append(ctext(gx0 - 10, pt1[1], "Size C", 24, NAVY, True, anchor="end"))
    p2.append(line(pt1[0], pt1[1], pt1[0], gy0, NAVY, 2.6, dash="7 5"))
    p2.append(text(pt1[0], gy0 + 28, "w*", 23, NAVY, True))
    p2.append(circle(pt1[0], pt1[1], 7.5, fill=NAVY, stroke="#FFFFFF", sw=2.0))
    p2.append(circle(pt2[0], pt2[1], 7.5, fill=CRIMSON, stroke="#FFFFFF", sw=2.0))

    # Clean, non-colliding labels on triangle legs + Hero Slope Callout below
    p2.append(text((pt1[0] + pt2[0]) / 2 + 18, pt1[1] + 28, "+1 Window Step", 23, DORANGE, True))
    p2.append(ctext(pt2[0] + 14, (pt1[1] + pt2[1]) / 2, "Miss Prob. (+1 Block)", 23, CRIMSON, True, anchor="start"))

    p2.append(box(rx + 388, 622, 342, 60, "Slope = Miss Ratio at C",
                  TEAL, DTEAL, 24, "#FFFFFF", rx=10, sw=2.4))

    emit_steps("hotl_convertible", ["".join(p1), "".join(p2)])


# ==============================================================================
# 4. v2_hotl_sectored_step{1,2,3}.pdf + _full.pdf (3-step progressive, Option A)
# ==============================================================================
def build_sectored() -> None:
    global _ACTIVE_TEXTS
    y0, cw, ch = 14, 500, 754

    # ---- Column 1: GPU Line = Two-Level HRD + Two Pitfalls
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    x1 = 14
    p1.append(rect(x1, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p1.append(card_header(x1, y0, cw, 1, "GPU Line = Two-Level HRD", NAVY, SOFT_BLUE, 60, title_size=25))

    # Top sub-card: Two-Level HRD Mapping (Maeda & Xu, HPCA '17)
    p1.append(rect(x1 + 12, 84, cw - 24, 268, "#FFFFFF", NAVY, 2.0, 12))
    p1.append(text(x1 + cw / 2, 114, "Two-Level HRD (Maeda & Xu, HPCA '17)", 23, NAVY, True))
    p1.append(box(x1 + 24, 132, 78, 42, "Tag", NAVY, NAVY, 23, "#FFFFFF", rx=5, sw=2.2))
    p1.append(line(x1 + 102, 153, x1 + 116, 153, NAVY, 2.4))
    for k_s in range(4):
        on_s = k_s in (0, 2)
        p1.append(box(x1 + 116 + k_s * 90, 128, 87, 50,
                      f"\u25a0 S{k_s}" if on_s else f"\u25a1 S{k_s}",
                      PALE_TEAL if on_s else "#FFFFFF",
                      TEAL if on_s else BORDER,
                      22, DTEAL if on_s else MUTED, rx=5, sw=2.2))
    p1.append(box(x1 + 24, 188, cw - 48, 70, "Coarse HRD: Shared Line Tag",
                  SOFT_BLUE, NAVY, 24, NAVY, rx=8, sw=2.2,
                  sub="LRU Eviction Across C Lines", subsize=23, subc=SLATE))
    p1.append(box(x1 + 24, 268, cw - 48, 70, "Fine HRD: 4\u00d732B Data Sectors",
                  SOFT_TEAL, TEAL, 24, DTEAL, rx=8, sw=2.2,
                  sub="Demand Fetch \u00b7 0 Over-Fetch", subsize=23, subc=DTEAL))

    # Middle red sub-card: Pitfall 1: Whole-128B (Coarse Only)
    p1.append(rect(x1 + 12, 362, cw - 24, 190, SOFT_RED, CRIMSON, 2.2, 12))
    p1.append(text(x1 + cw / 2, 392, "Pitfall 1: Whole-128B (Coarse Only)", 23, CRIMSON, True))
    p1.append(box(x1 + 24, 408, 78, 42, "Tag A", NAVY, NAVY, 23, "#FFFFFF", rx=5, sw=2.2))
    p1.append(line(x1 + 102, 429, x1 + 116, 429, NAVY, 2.4))
    p1.append(box(x1 + 116, 404, 87, 50, "\u25a0 S0", PALE_TEAL, TEAL, 22, DTEAL, rx=5, sw=2.2))
    for k_s in (1, 2, 3):
        p1.append(box(x1 + 116 + k_s * 90, 404, 87, 50, f"\u25a0 S{k_s}",
                      "url(#hatchRed)", CRIMSON, 22, DRED, rx=5, sw=2.2))
    p1.append(line(x1 + 340, 456, x1 + 340, 476, CRIMSON, 3.0, head="end"))
    p1.append(box(x1 + 24, 480, cw - 48, 60, "False Hit on Unfetched S1",
                  PALE_RED, CRIMSON, 24, CRIMSON, rx=10, sw=2.4))

    # Bottom amber sub-card: Pitfall 2: Uncoupled HRD (Separate Stacks)
    p1.append(rect(x1 + 12, 564, cw - 24, 192, SOFT_AMBER, ORANGE, 2.2, 12))
    p1.append(text(x1 + cw / 2, 594, "Pitfall 2: Uncoupled HRD (2 Stacks)", 23, DORANGE, True))
    p1.append(box(x1 + 24, 612, 78, 44, "\u00d7 Tag", PALE_RED, CRIMSON, 23, CRIMSON,
                  rx=5, sw=2.4, dash="6 4"))
    p1.append(line(x1 + 109, 606, x1 + 109, 662, ORANGE, 3.2, dash="5 4"))
    p1.append(box(x1 + 116, 608, 87, 52, "\u25a0 S0", PALE_AMBER, ORANGE, 22, DORANGE, rx=5, sw=2.4))
    for k_s in (1, 2, 3):
        p1.append(box(x1 + 116 + k_s * 90, 608, 87, 52, f"\u25a1 S{k_s}",
                      "#FFFFFF", BORDER, 22, MUTED, rx=5, sw=2.0))
    p1.append(box(x1 + 24, 672, cw - 48, 72, "False Hit: Misses Tag Wipe",
                  PALE_AMBER, ORANGE, 24, DORANGE, rx=10, sw=2.4,
                  sub="16.7\u201318.2 pp error", subsize=23, subc=DRED))

    # ---- Column 2: Coupled Sibling Refresh & Max-Gap Law
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    x2 = 544
    p2.append(line(518, 391, 540, 391, TEAL, 3.6, head="end"))
    p2.append(rect(x2, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p2.append(card_header(x2, y0, cw, 2, "Coupled Sibling Refresh", DTEAL, SOFT_TEAL, 60, title_size=25))

    # Top green sub-card: Sibling Refresh (4-Line Cache, "4-Seat Table")
    p2.append(rect(x2 + 12, 84, cw - 24, 258, SOFT_TEAL, TEAL, 2.4, 12))
    p2.append(text(x2 + cw / 2, 114, "Sibling Refresh (4-Line \"4-Seat Table\")", 23, DTEAL, True))
    p2.append(text(x2 + 152, 144, "3 lines", 23, SLATE, True))
    p2.append(text(x2 + 330, 144, "3 lines", 23, SLATE, True))
    p2.append(box(x2 + 24, 154, 98, 62, "A: S1", SOFT_BLUE, NAVY, 23, NAVY, rx=8, sw=2.4))
    p2.append(line(x2 + 124, 185, x2 + 178, 185, SLATE, 3.0, head="end"))
    p2.append(box(x2 + 182, 154, 120, 62, "A: S0 \u2605", PALE_AMBER, ORANGE, 23, DORANGE, rx=8, sw=3.0))
    p2.append(line(x2 + 304, 185, x2 + 358, 185, TEAL, 3.2, head="end"))
    p2.append(box(x2 + 362, 154, 114, 62, "A: S1\n\u2713 HIT", TEAL, DTEAL, 23, "#FFFFFF", rx=8, sw=2.6))
    p2.append(line(x2 + 242, 224, x2 + 242, 218, DORANGE, 2.4))
    p2.append(text(x2 + cw / 2, 245, "Refreshes Tag A to MRU", 23, DORANGE, True))
    t_l, t_r = "Max(3, 3) = 3 < 4", "S1 Survives"
    wl, wr, ag = tw(t_l, 23, True), tw(t_r, 23, True), 46
    sx_row = x2 + (cw - (wl + ag + wr)) / 2
    p2.append(rect(x2 + 22, 258, cw - 44, 72, "#FFFFFF", TEAL, 2.6, 10))
    p2.append(ctext(sx_row, 280, t_l, 23, DTEAL, True, anchor="start"))
    p2.append(line(sx_row + wl + 8, 280, sx_row + wl + ag - 8, 280, TEAL, 3.2, head="end"))
    p2.append(ctext(sx_row + wl + ag, 280, t_r, 23, DTEAL, True, anchor="start"))
    p2.append(ctext(x2 + cw / 2, 311, "Sum = 6 would falsely evict", 23, CRIMSON, False))

    # Middle red sub-card: Parent-Tag Wipe (Any Gap >= 4)
    p2.append(rect(x2 + 12, 354, cw - 24, 262, SOFT_RED, CRIMSON, 2.4, 12))
    p2.append(text(x2 + cw / 2, 384, "Parent-Tag Wipe (Any Gap \u2265 4)", 24, CRIMSON, True))
    p2.append(text(x2 + 184, 415, "4 lines \u2265 4: Wipes 0000", 23, DRED, True))
    p2.append(box(x2 + 24, 426, 98, 64, "A: S1", SOFT_BLUE, NAVY, 23, NAVY, rx=8, sw=2.4))
    p2.append(line(x2 + 124, 458, x2 + 178, 458, CRIMSON, 3.4, head="end"))
    p2.append(box(x2 + 182, 426, 128, 64, "A: S0\nRefills", PALE_AMBER, ORANGE, 23, DORANGE, rx=8, sw=2.4))
    p2.append(line(x2 + 312, 458, x2 + 358, 458, SLATE, 3.0, head="end"))
    p2.append(box(x2 + 362, 426, 114, 64, "A: S1\n\u00d7 MISS", CRIMSON, DRED, 23, "#FFFFFF", rx=8, sw=2.6))
    p2.append(box(x2 + 22, 502, cw - 44, 46, "Type I: Tag-Evict Miss",
                  PALE_RED, CRIMSON, 23, CRIMSON, rx=10, sw=2.2))
    p2.append(box(x2 + 22, 556, cw - 44, 46, "Type II: Tag-Hit Sector Miss",
                  PALE_AMBER, ORANGE, 23, DORANGE, rx=10, sw=2.2))

    # Bottom teal hero card (with crisp vector bidirectional arrow)
    h_l, h_r = "Hit", "Max Line Gap < C"
    hw_l, hw_r, h_ag = tw(h_l, 28, True), tw(h_r, 28, True), 54
    hx0 = x2 + (cw - (hw_l + h_ag + hw_r)) / 2
    p2.append(rect(x2 + 12, 628, cw - 24, 128, TEAL, DTEAL, 2.6, 14))
    p2.append(ctext(hx0, 672, h_l, 28, "#FFFFFF", True, anchor="start"))
    p2.append(line(hx0 + hw_l + 10, 672, hx0 + hw_l + h_ag - 10, 672, "#FFFFFF", 3.4, head="both"))
    p2.append(ctext(hx0 + hw_l + h_ag, 672, h_r, 28, "#FFFFFF", True, anchor="start"))
    p2.append(ctext(x2 + cw / 2, 718, "Drives max(old, \u0394V) per sector", 23, SOFT_TEAL, False))

    # ---- Column 3: Intra-Warp Order Bound (500px layout)
    _ACTIVE_TEXTS = []
    p3: list[str] = []
    x3 = 1074
    p3.append(line(1048, 391, 1070, 391, NAVY, 3.6, head="end"))
    p3.append(rect(x3, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p3.append(card_header(x3, y0, cw, 3, "Intra-Warp Order Bound", NAVY, SOFT_BLUE, 60, title_size=25))

    p3.append(rect(x3 + 12, 86, cw - 24, 228, "#FFFFFF", BORDER, 2.0, 12))
    p3.append(text(x3 + 32, 122, "32-Lane Shuffled Warp", 24, NAVY, True, anchor="start"))
    wx0, wc_w = x3 + 32, 13.62
    for ln_i in range(32):
        p3.append(rect(wx0 + ln_i * wc_w, 140, wc_w - 1.4, 30, PALE_AMBER, ORANGE, 1.3, 2))
    perm = [3, 0, 5, 1, 7, 2, 6, 4]
    for g_idx in range(8):
        x_src = wx0 + (g_idx * 4 + 2) * wc_w
        x_dst = wx0 + (perm[g_idx] * 4 + 2) * wc_w
        p3.append(line(x_src, 174, x_dst, 224, ORANGE, 2.2, head="end"))
    p3.append(box(wx0, 232, 32 * wc_w, 60, "Max Spread \u2264 32 Sectors",
                  SOFT_AMBER, ORANGE, 24, DORANGE, rx=8, sw=2.4))

    p3.append(rect(x3 + 12, 328, cw - 24, 258, "#FFFFFF", BORDER, 2.0, 12))
    p3.append(text(x3 + 32, 364, "Visual Scale Comparison", 25, NAVY, True, anchor="start"))

    bx_bar, full_w = x3 + 32, 436
    warp_w = max(full_w * (32.0 / 4096.0), 10.0)
    p3.append(rect(bx_bar, 390, full_w, 44, GREY2, BORDER, 1.6, 6))
    p3.append(rect(bx_bar, 390, warp_w, 44, ORANGE, DORANGE, 2.2, 3))
    p3.append(line(bx_bar + warp_w + 6, 412, bx_bar + 50, 412, DORANGE, 2.8, head="start"))
    p3.append(ctext(bx_bar + 58, 412, "\u2264 32 Sectors (< 1% Jitter)", 23, DORANGE, True, anchor="start"))

    p3.append(rect(bx_bar, 462, full_w, 54, TEAL, DTEAL, 2.4, 6))
    for seg in range(1, 16):
        sx_g = bx_bar + seg * (full_w / 16.0)
        p3.append(line(sx_g, 464, sx_g, 514, "#34D399", 1.4))
    p3.append(ctext(bx_bar + full_w / 2, 489, "1,024-Line L1 Cache (4,096 Sectors)", 23, "#FFFFFF", True))

    p3.append(text(x3 + cw / 2, 558, "Lane shuffle jitters depth by < 1% of L1", 23, DTEAL, True))

    p3.append(box(x3 + 12, 600, cw - 24, 156, "0 Knee Shift", TEAL, DTEAL,
                  34, "#FFFFFF", rx=14, sw=2.6, sub="0.30\u20130.40 pp spread across 23,950 launches",
                  subsize=23, subc=SOFT_TEAL))

    emit_steps("hotl_sectored", ["".join(p1), "".join(p2), "".join(p3)], emit_full=True)


# ==============================================================================
# 5. v2_hotl_volclock_step{1,2,3}.pdf (3-step progressive)
# ==============================================================================
def build_volclock() -> None:
    global _ACTIVE_TEXTS
    y0, cw, ch = 14, 500, 754

    # ---- Panel 1: Warp Clock vs. Line-Volume Clock
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    x1 = 14
    p1.append(rect(x1, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p1.append(card_header(x1, y0, cw, 1, "Warp vs. Line-Volume Clock", NAVY, SOFT_BLUE, 60))

    p1.append(rect(x1 + 20, 90, cw - 40, 238, "#FFFFFF", BORDER, 2.0, 12))
    p1.append(box(x1 + 42, 108, 224, 48, "Warp 1 (Scattered)", SOFT_AMBER, ORANGE, 23, DORANGE, rx=8, sw=2.2))
    for k in range(4):
        lx_k = x1 + 36 + k * 60
        p1.append(line(x1 + 94 + k * 40, 158, lx_k + 26, 214, ORANGE, 2.4, head="end"))
        p1.append(box(lx_k, 218, 52, 50, f"L{k}", PALE_AMBER, ORANGE, 23, DORANGE, rx=6, sw=2.2))
    p1.append(text(x1 + 150, 304, "Touches 4 Lines", 23, DORANGE, True))

    p1.append(line(x1 + 292, 104, x1 + 292, 314, CARD_EDGE, 2.0))

    p1.append(box(x1 + 308, 108, 156, 48, "Warp 2", SOFT_TEAL, TEAL, 23, DTEAL, rx=8, sw=2.2))
    for k in range(4):
        p1.append(line(x1 + 336 + k * 32, 158, x1 + 386, 214, TEAL, 2.4, head="end"))
    p1.append(box(x1 + 354, 218, 64, 50, "L4", PALE_TEAL, TEAL, 23, DTEAL, rx=6, sw=2.4))
    p1.append(text(x1 + 386, 304, "1 Line", 23, DTEAL, True))

    p1.append(rect(x1 + 20, 344, cw - 40, 186, SOFT_RED, CRIMSON, 2.2, 12))
    p1.append(text(x1 + 38, 380, "Scalar Warp Clock  (Wrong)", 24, CRIMSON, True, anchor="start"))
    p1.append(box(x1 + 38, 398, 132, 58, "+1 Tick", PALE_RED, CRIMSON, 24, CRIMSON, rx=8, sw=2.4))
    p1.append(box(x1 + 178, 398, 132, 58, "+1 Tick", PALE_RED, CRIMSON, 24, CRIMSON, rx=8, sw=2.4))
    p1.append(ctext(x1 + 330, 427, "= 2", 28, CRIMSON, True, anchor="start"))
    p1.append(text(x1 + cw / 2, 504, "Under-counts eviction 4\u00d7", 25, DRED, True))

    p1.append(rect(x1 + 20, 546, cw - 40, 204, SOFT_TEAL, TEAL, 2.6, 12))
    p1.append(text(x1 + 38, 582, "Line-Volume Clock  (Ours)", 25, DTEAL, True, anchor="start"))
    p1.append(box(x1 + 38, 602, 264, 64, "+4  (L0..L3)", TEAL, DTEAL, 26, "#FFFFFF", rx=8, sw=2.4))
    p1.append(box(x1 + 310, 602, 74, 64, "+1", NAVY, NAVY, 25, "#FFFFFF", rx=8, sw=2.4))
    p1.append(ctext(x1 + 398, 634, "= 5", 28, DTEAL, True, anchor="start"))
    p1.append(text(x1 + cw / 2, 718, "Matches true cache-line traffic", 24, DTEAL, True))

    # ---- Panel 2: 5-Int HRD-HOTL Entry (20 Bytes, Zero Trees)
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    x2 = 544
    p2.append(line(518, 391, 540, 391, TEAL, 3.6, head="end"))
    p2.append(rect(x2, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p2.append(card_header(x2, y0, cw, 2, "5-Int HRD\u2013HOTL Entry", DTEAL, SOFT_TEAL, 60))

    p2.append(box(x2 + 22, 92, cw - 44, 66, "Touch Sector S0  (Elapsed Vol = \u0394V)",
                  SOFT_BLUE, NAVY, 24, NAVY, rx=10, sw=2.2))

    # Wide 382px amber broadcast pill: Sibling Refresh: max(old, ΔV)
    p2.append(box(x2 + 104, 180, 382, 50, "Sibling Refresh: max(old, \u0394V)",
                  PALE_AMBER, ORANGE, 23, DORANGE, rx=18, sw=2.2))

    # Clean 5-cell layout: widths [92, 74, 102, 102, 102] so "max(old,\nΔV)" fits cleanly at 23px!
    c_xs = [x2 + 10, x2 + 105, x2 + 182, x2 + 287, x2 + 392]
    c_ws = [92, 74, 102, 102, 102]
    cy_reg, ch_reg = 304, 134

    bus_y = 254
    s0_cx = c_xs[1] + c_ws[1] / 2
    s1_cx = c_xs[2] + c_ws[2] / 2
    s2_cx = c_xs[3] + c_ws[3] / 2
    s3_cx = c_xs[4] + c_ws[4] / 2
    p2.append(line(x2 + 295, 230, x2 + 295, bus_y, ORANGE, 3.4))
    p2.append(line(s0_cx, bus_y, s3_cx, bus_y, ORANGE, 3.4))
    for scx in (s0_cx, s1_cx, s2_cx, s3_cx):
        p2.append(line(scx, bus_y, scx, cy_reg - 4, ORANGE, 3.4, head="end"))

    v_cx = c_xs[0] + c_ws[0] / 2
    p2.append(line(v_cx, 158, v_cx, cy_reg - 4, NAVY, 3.0, head="end"))

    cells_5 = [
        ("Last Vol", ["V"], NAVY, SOFT_BLUE, NAVY),
        ("S0", ["0"], DTEAL, PALE_TEAL, TEAL),
        ("S1 Gap", ["max(old,", "\u0394V)"], DORANGE, PALE_AMBER, ORANGE),
        ("S2 Gap", ["max(old,", "\u0394V)"], DORANGE, PALE_AMBER, ORANGE),
        ("S3 Gap", ["max(old,", "\u0394V)"], DORANGE, PALE_AMBER, ORANGE),
    ]
    for idx, ((top_l, bot_ls, h_col, b_col, s_col), cx_i, cw_i) in enumerate(zip(cells_5, c_xs, c_ws)):
        sw_i = 3.4 if idx == 1 else 2.2
        p2.append(rect(cx_i, cy_reg, cw_i, ch_reg, b_col, s_col, sw_i, 8))
        p2.append(rect(cx_i, cy_reg, cw_i, 46, h_col, s_col, sw_i, 6))
        p2.append(ctext(cx_i + cw_i / 2, cy_reg + 23, top_l, 23, "#FFFFFF", True))
        if len(bot_ls) == 1:
            p2.append(ctext(cx_i + cw_i / 2, cy_reg + 90, bot_ls[0], 28, h_col, True))
        else:
            p2.append(ctext(cx_i + cw_i / 2, cy_reg + 76, bot_ls[0], 23, h_col, True))
            p2.append(ctext(cx_i + cw_i / 2, cy_reg + 106, bot_ls[1], 23, h_col, True))

    p2.append(line(s0_cx, cy_reg + ch_reg + 4, s0_cx, 492, TEAL, 4.0, head="end"))
    p2.append(box(x2 + 22, 498, cw - 44, 74, "Emit max(old, \u0394V), Reset S0 = 0",
                  SOFT_TEAL, TEAL, 24, DTEAL, rx=10, sw=2.6))

    p2.append(box(x2 + 22, 592, cw - 44, 156, "20 Bytes / Line  (Zero Trees)",
                  "#FFFFFF", NAVY, 26, NAVY, rx=12, sw=2.4,
                  sub="O(1) per access \u00b7 O(N) trace pass", subsize=23, subc=TEAL))

    # ---- Panel 3: Visual Convertible Readout to Sectored Miss Curve
    _ACTIVE_TEXTS = []
    p3: list[str] = []
    x3 = 1074
    p3.append(line(1048, 391, 1070, 391, NAVY, 3.6, head="end"))
    p3.append(rect(x3, y0, cw, ch, CARD, CARD_EDGE, 2.2, 14))
    p3.append(card_header(x3, y0, cw, 3, "Convertible Miss-Curve Readout", NAVY, SOFT_BLUE, 60))

    # Top Plot: ox = x3 + 142 leaves generous clearance between rotated "Lines" and "Size C"
    p3.append(rect(x3 + 20, 90, cw - 40, 260, "#FFFFFF", BORDER, 2.0, 12))
    p3.append(text(x3 + 38, 124, "1. Line Footprint Gives Cutoff w*", 24, NAVY, True, anchor="start"))

    ox, oy, ox1, oy1 = x3 + 142, 314, x3 + 458, 150
    p3.append(line(ox, oy, ox1, oy, SLATE, 2.6, head="end"))
    p3.append(line(ox, oy, ox, oy1, SLATE, 2.6, head="end"))
    p3.append(text(x3 + 42, (oy + oy1) / 2, "Lines", 23, NAVY, True, rot=-90))

    q0, q1, q2, q3 = (ox, oy), (ox + 48, 214), (ox + 150, 170), (ox1 - 10, 156)
    t_cut = 0.36
    u_cut = 1.0 - t_cut
    wx_star = u_cut**3 * q0[0] + 3 * u_cut**2 * t_cut * q1[0] + 3 * u_cut * t_cut**2 * q2[0] + t_cut**3 * q3[0]
    wy_star = u_cut**3 * q0[1] + 3 * u_cut**2 * t_cut * q1[1] + 3 * u_cut * t_cut**2 * q2[1] + t_cut**3 * q3[1]

    p3.append(path(f"M {q0[0]:.1f} {q0[1]:.1f} C {q1[0]:.1f} {q1[1]:.1f}, "
                   f"{q2[0]:.1f} {q2[1]:.1f}, {q3[0]:.1f} {q3[1]:.1f}", NAVY, 4.8))
    # Place "Line Footprint" cleanly BELOW the curve with zero line crossing
    p3.append(text(ox + 216, oy - 34, "Line Footprint", 23, NAVY, True))
    p3.append(line(ox, wy_star, wx_star - 6, wy_star, ORANGE, 3.2, dash="8 5", head="end"))
    p3.append(ctext(ox - 10, wy_star, "Size C", 23, DORANGE, True, anchor="end"))
    p3.append(circle(wx_star, wy_star, 7.5, fill=ORANGE, stroke="#FFFFFF", sw=2.0))

    # Drop vertical dashed line from intersection to w* pill (stopping cleanly above Plot 2 title!)
    p3.append(line(wx_star, wy_star + 8, wx_star, 326, ORANGE, 3.4, dash="7 5", head="end"))
    p3.append(box(wx_star - 38, 328, 76, 36, "w*", PALE_AMBER, ORANGE, 23, DORANGE, rx=14, sw=2.2))

    # Bottom Bar/Histogram: Split Sector Gaps at w*
    p3.append(rect(x3 + 20, 370, cw - 40, 236, "#FFFFFF", BORDER, 2.0, 12))
    p3.append(text(x3 + 38, 404, "2. Split Sector Gaps at Cutoff w*", 24, DTEAL, True, anchor="start"))

    by_base = 552
    p3.append(line(x3 + 32, by_base, x3 + 468, by_base, SLATE, 2.6))

    # Resume w* vertical dashed line BELOW the title (y = 420..560) — zero text crossing!
    p3.append(line(wx_star, 420, wx_star, by_base + 10, ORANGE, 3.4, dash="7 5"))

    # Green Hit bars (< w*) to the left of wx_star
    for bx_h, bh_h in ((x3 + 42, 82), (x3 + 90, 116), (x3 + 138, 94)):
        p3.append(rect(bx_h, by_base - bh_h, 40, bh_h, PALE_TEAL, TEAL, 2.4, 4))
    p3.append(text(x3 + 108, by_base + 34, "Hit (< w*)", 23, DTEAL, True))

    # Wiped Miss bars (>= w*, Type I & II) + Cold Sector Miss bar to the right of wx_star
    for bx_m, bh_m in ((wx_star + 12, 86), (wx_star + 62, 58)):
        p3.append(rect(bx_m, by_base - bh_m, 42, bh_m, PALE_AMBER, ORANGE, 2.4, 4))
    p3.append(text(x3 + 278, by_base + 34, "Wiped \u2265 w* (I & II)", 23, DORANGE, True))

    p3.append(rect(x3 + 416, by_base - 102, 48, 102, PALE_RED, CRIMSON, 2.6, 4))
    p3.append(text(x3 + 440, by_base + 34, "Cold", 23, CRIMSON, True))

    # Bottom Hero Accuracy Card
    p3.append(box(x3 + 20, 622, cw - 40, 128, "0.41 pp Error", TEAL, DTEAL,
                  34, "#FFFFFF", rx=14, sw=2.6, sub="O(N) Pass + O(B) Readout",
                  subsize=24, subc=SOFT_TEAL))

    emit_steps("hotl_volclock", ["".join(p1), "".join(p2), "".join(p3)])


# ==============================================================================
# 6. v2_hotl_trace_step{1,2,3}.pdf + _full.pdf (3-step progressive + static full)
# ==============================================================================
def build_trace() -> None:
    global _ACTIVE_TEXTS

    # Single _ACTIVE_TEXTS list across header + all 6 rows + 3 summary pills for full-plate QA
    _ACTIVE_TEXTS = []
    hdr: list[str] = [
        rect(14, 12, 1560, 54, NAVY, NAVY, 2.0, 10),
        ctext(196, 39, "Memory Access", 24, "#FFFFFF", True),
        ctext(536, 39, "Volume Clock", 24, "#FFFFFF", True),
        ctext(964, 39, "Line A  (Tag + 4\u00d732B Sectors)", 24, "#FFFFFF", True),
        ctext(1402, 39, "Result  (2-Line Cache)", 24, "#FFFFFF", True),
    ]

    # Exact 6-bundle ground-truth trace (c=2 lines, Vol = 1 -> 3 -> 5 -> 7 -> 8 -> 9):
    # (num, access_txt, acc_col, acc_bg, vol_prev, vol_val, vol_delta,
    #  tag_txt, tag_on, sec_states, pill_txt, pill_sub, p_fc, p_ec, p_tc)
    rows_spec = [
        (1, "Read A  [S0, S2]", NAVY, SOFT_BLUE, 0, 1, "+1 line",
         "Tag A", True, ["new", "empty", "new", "empty"],
         "Cold Miss", "2 misses", PALE_RED, CRIMSON, CRIMSON),
        (2, "Read B [S0], A [S1]", DORANGE, SOFT_AMBER, 1, 3, "+2 lines",
         "Tag A", True, ["valid", "new", "valid", "empty"],
         "Cold B + S1 Miss", "2 misses", PALE_AMBER, ORANGE, DORANGE),
        (3, "Read C [S0..S2], A [S0]", DTEAL, SOFT_TEAL, 3, 5, "+2 lines",
         "Tag A", True, ["hit", "valid", "valid", "empty"],
         "Hit (Refreshed)", "Gap 1 < 2 (3 C misses)", PALE_TEAL, TEAL, DTEAL),
        (4, "Burst B [S0], D [S0]", SLATE, GREY2, 5, 7, "+2 burst",
         "\u00d7 Tag", False, ["evict", "evict", "evict", "evict"],
         "Tag Evict", "2 misses, Wipes A", PALE_AMBER, ORANGE, DORANGE),
        (5, "Read A  [S2]", CRIMSON, SOFT_RED, 7, 8, "+1 line",
         "Tag A", True, ["empty", "empty", "new", "empty"],
         "Type I Miss", "Tag evicted, refills S2", PALE_RED, CRIMSON, CRIMSON),
        (6, "Read A  [S0]", CRIMSON, SOFT_RED, 8, 9, "+1 line, S0 gap = 2",
         "Tag A", True, ["new", "empty", "valid", "empty"],
         "Type II Miss", "Tag hits, S0 gap 2 \u2265 2", TEAL, DTEAL, "#FFFFFF"),
    ]

    def render_row(idx0: int, spec) -> str:
        (num, acc_t, acc_c, acc_bg, v_prev, v_val, v_dl,
         t_txt, t_on, s_st, p_txt, p_sub, p_fc, p_ec, p_tc) = spec
        ry = 76 + idx0 * 102
        rh = 92
        ro = [rect(14, ry, 1560, rh, CARD if idx0 % 2 == 0 else "#FFFFFF", CARD_EDGE, 1.8, 10)]

        # 1. [Access Icon]
        ro.append(circle(50, ry + rh / 2, 20, fill=acc_c, stroke="none", sw=0))
        ro.append(ctext(50, ry + rh / 2, str(num), 23, "#FFFFFF", True))
        ro.append(box(80, ry + 14, 284, rh - 28, acc_t, acc_bg, acc_c, 24, acc_c, rx=8, sw=2.2))
        ro.append(line(368, ry + rh / 2, 392, ry + rh / 2, SLATE, 2.8, head="end"))

        # 2. [9-Cell Volume Clock Bar] (Vol = 1 -> 3 -> 5 -> 7 -> 8 -> 9)
        vx0, seg_w, seg_g = 398, 18, 3
        for k in range(9):
            if k < v_prev:
                 vfc, vec = PALE_TEAL, TEAL
            elif k < v_val:
                vfc, vec = TEAL, DTEAL
            else:
                vfc, vec = GREY2, BORDER
            ro.append(rect(vx0 + k * (seg_w + seg_g), ry + 16, seg_w, 32, vfc, vec, 1.6, 3))
        ro.append(ctext(vx0 + 194, ry + 32, f"Vol = {v_val}", 23, NAVY, True, anchor="start"))
        dl_col = DORANGE if num == 6 else MUTED
        ro.append(text(542, ry + 76, v_dl, 23, dl_col, True))
        ro.append(line(692, ry + rh / 2, 718, ry + rh / 2, SLATE, 2.8, head="end"))

        # 3. [Compact Tag Badge + 4 Colored Sector Boxes S0..S3]
        tx = 726
        ro.append(box(tx, ry + 21, 78, rh - 42, t_txt,
                      NAVY if t_on else PALE_RED, NAVY if t_on else CRIMSON,
                      23, "#FFFFFF" if t_on else CRIMSON, rx=5, sw=2.4,
                      dash=None if t_on else "6 4"))
        ro.append(line(tx + 78, ry + rh / 2, tx + 96, ry + rh / 2,
                       NAVY if t_on else CRIMSON, 2.4, dash=None if t_on else "4 3"))
        for s_i, st in enumerate(s_st):
            sx_i = tx + 96 + s_i * 96
            if st == "hit":
                sfc, sec, stc, slb = TEAL, DTEAL, "#FFFFFF", f"\u2713 S{s_i}"
            elif st == "new":
                sfc, sec, stc, slb = PALE_AMBER, ORANGE, DORANGE, f"\u25a0 S{s_i}"
            elif st == "valid":
                sfc, sec, stc, slb = PALE_TEAL, TEAL, DTEAL, f"\u25a0 S{s_i}"
            elif st == "evict":
                sfc, sec, stc, slb = PALE_RED, CRIMSON, CRIMSON, f"\u00d7 S{s_i}"
            else:
                sfc, sec, stc, slb = "#FFFFFF", BORDER, MUTED, f"\u25a1 S{s_i}"
            ro.append(box(sx_i, ry + 14, 92, rh - 28, slb, sfc, sec, 23, stc, rx=6, sw=2.4))
        ro.append(line(1208, ry + rh / 2, 1234, ry + rh / 2, SLATE, 2.8, head="end"))

        # 4. [Result Pill]
        sub_col = SOFT_TEAL if p_tc == "#FFFFFF" else SLATE
        ro.append(box(1242, ry + 10, 318, rh - 20, p_txt, p_fc, p_ec, 25, p_tc,
                      rx=14, sw=2.6, sub=p_sub, subsize=23, subc=sub_col))
        return "".join(ro)

    step1_body = render_row(0, rows_spec[0]) + render_row(1, rows_spec[1])
    step2_body = render_row(2, rows_spec[2]) + render_row(3, rows_spec[3])

    badge_y, badge_h = 696, 72
    summary = "".join([
        box(14, badge_y, 504, badge_h, "Whole-128B: 6/12 Misses (Wrong)", PALE_RED, CRIMSON, 24, CRIMSON, rx=12, sw=2.4),
        box(530, badge_y, 504, badge_h, "Scalar Clock: 8/12 Misses (Wrong)", PALE_AMBER, ORANGE, 24, DORANGE, rx=12, sw=2.4),
        box(1046, badge_y, 528, badge_h, "HRD\u2013HOTL: 11/12 (O(1)/Access)", TEAL, DTEAL, 24, "#FFFFFF", rx=12, sw=2.6),
    ])
    step3_body = render_row(4, rows_spec[4]) + render_row(5, rows_spec[5]) + summary

    emit_steps("hotl_trace", [step1_body, step2_body, step3_body], always="".join(hdr), emit_full=True)


def main() -> None:
    build_bridge()
    build_mattson()
    build_convertible()
    build_sectored()
    build_volclock()
    build_trace()
    if WARNINGS:
        print("\n=== QA WARNINGS ===")
        for w in WARNINGS:
            print("  WARN:", w)
        raise SystemExit(f"Failed QA with {len(WARNINGS)} warnings")
    print("\nALL 18 v2_hotl_* SVG->PDF->PNG PLATES PASSED 0-WARNING QA")


if __name__ == "__main__":
    main()
