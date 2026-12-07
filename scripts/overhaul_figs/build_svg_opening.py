#!/usr/bin/env python3
"""Opening-section SVG schematics (pp. 2..11 + Appendix _full plates, 14 PDFs).

Outputs (fixed 1588x782 canvas, Liberation Sans >= 23px, 0 Type-3 fonts):
  1. ov_speed_wall_step{1,2}.svg    + ov_speed_wall_full.svg    -> v2_ov_speed_wall_*.pdf    (p002-003)
  2. ov_cache_line_step{1,2}.svg    + ov_cache_line_full.svg    -> v2_ov_cache_line_*.pdf    (p004-005)
  3. ov_bottlenecks_step{1,2,3}.svg + ov_bottlenecks_full.svg   -> v2_ov_bottlenecks_*.pdf   (p006-008)
  4. ov_trilogy_map_step{1,2,3}.svg + ov_trilogy_map_full.svg   -> v2_ov_trilogy_map_*.pdf   (p009-011)

Progressive transition law:
  - Future panels (j > s): 100% BLANK WHITE (omitted completely)
  - Past panels   (j < s): opacity 0.30
  - Active panel  (j == s): opacity 1.0, 0.0 px shift
  - _full plates: all panels at opacity 1.0 for Appendix
"""
from __future__ import annotations

import ast
import html
import math
import subprocess
import struct
import zipfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

NPZ_PATH = (
    ROOT.parent
    / "vitabeta_opening"
    / "papers"
    / "sota_sources_and_decks"
    / "miner2_vitabeta_real_data_bundle.npz"
)

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 23
PAST_OP = "0.30"

# Harmonized HKUST-MICS palette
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
WHITE = "#FFFFFF"


# ----------------------------------------------------------------------
# Exact TrueType advance-width loader & Separating-Axis Polygon QA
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
class OrientedBox:
    pts: list[tuple[float, float]]
    label: str


_ACTIVE_TEXTS: list[OrientedBox] | None = None


def _polys_overlap(a: list[tuple[float, float]], b: list[tuple[float, float]], pad: float = 1.0) -> bool:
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


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    return _METRICS[bold].width(s, size)


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ----------------------------------------------------------------------
# Empirical .npz reader (stdlib zipfile + struct, zero numpy dependency)
# ----------------------------------------------------------------------
def _read_npz_array(zf: zipfile.ZipFile, key: str) -> list[float]:
    raw = zf.read(key)
    assert raw[:6] == b"\x93NUMPY"
    ver = raw[6]
    if ver == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    hdr = ast.literal_eval(raw[off:off + hlen].decode("latin1").strip())
    payload = raw[off + hlen:]
    fmt = {"<f8": "d", "<f4": "f", "<i8": "q", "<i4": "i"}[hdr["descr"]]
    n = len(payload) // struct.calcsize(fmt)
    return [float(v) for v in struct.unpack(f"<{n}{fmt}", payload)]


def load_real_x264_trace() -> tuple[list[float], list[float]]:
    with zipfile.ZipFile(NPZ_PATH) as zf:
        inst_m = _read_npz_array(zf, "hb_x264_20B_inst_m.npy")
        ipc = _read_npz_array(zf, "hb_x264_20B_ipc.npy")
    return inst_m, ipc


# ----------------------------------------------------------------------
# SVG Primitives
# ----------------------------------------------------------------------
def rect(x, y, w, h, fill="none", stroke=SLATE, sw=2.0, rx=8, dash=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}"{fo}{st}{a}{o}/>')


def circle(cx, cy, r, fill="none", stroke=SLATE, sw=2.5, dash=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{st}{a}{o}/>'


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT:
        WARNINGS.append(f"font {size}px < {MIN_FONT}px: {s}")
    for bad in ("->",):
        if bad in s:
            WARNINGS.append(f"banned ASCII arrow '{bad}' in: {s}")
    w_px = tw(s, size, bold)
    if _ACTIVE_TEXTS is not None:
        if anchor == "middle":
            lx0, lx1 = -w_px / 2, w_px / 2
        elif anchor == "start":
            lx0, lx1 = 0.0, w_px
        else:
            lx0, lx1 = -w_px, 0.0
        ly0, ly1 = -0.76 * size, 0.18 * size
        local_quad = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
        if rot is None:
            pts = [(x + dx, y + dy) for dx, dy in local_quad]
        else:
            rad = math.radians(rot)
            ca, sa = math.cos(rad), math.sin(rad)
            pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in local_quad]
        xs_p = [p[0] for p in pts]
        ys_p = [p[1] for p in pts]
        if min(xs_p) < 2 or max(xs_p) > W - 2 or min(ys_p) < 2 or max(ys_p) > H - 2:
            WARNINGS.append(f"canvas clip ({min(xs_p):.0f},{min(ys_p):.0f})-({max(xs_p):.0f},{max(ys_p):.0f}): '{s}'")
        for prev in _ACTIVE_TEXTS:
            if _polys_overlap(pts, prev.pts, pad=1.0):
                WARNINGS.append(f"text overlap '{s}' vs '{prev.label}'")
        _ACTIVE_TEXTS.append(OrientedBox(pts, s))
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
    if head == "end":
        m = f' marker-end="url(#ah{color[1:]})"'
    elif head == "start":
        m = f' marker-start="url(#ah{color[1:]})"'
    elif head == "both":
        m = f' marker-start="url(#ah{color[1:]})" marker-end="url(#ah{color[1:]})"'
    elif head == "endsm":
        m = f' marker-end="url(#as{color[1:]})"'
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round"{a}{m}{o}/>')


def path(d, color=SLATE, sw=2.6, fill="none", dash=None, head=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{color}" stroke-width="{sw}"' if color != "none" and sw > 0 else ' stroke="none"'
    m = ""
    if head == "end":
        m = f' marker-end="url(#ah{color[1:]})"'
    elif head == "both":
        m = f' marker-start="url(#ah{color[1:]})" marker-end="url(#ah{color[1:]})"'
    elif head == "endsm":
        m = f' marker-end="url(#as{color[1:]})"'
    return (f'<path d="{d}" fill="{fill}"{fo}{st} '
            f'stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>')


def poly(pts, fill, stroke=SLATE, sw=2.0, op=None, fop=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<polygon points="{p}" fill="{fill}"{fo}{st} stroke-linejoin="round"{o}/>'


def box(x, y, w, h, label="", fill=WHITE, stroke=SLATE, size=24, tc=INK, bold=True,
        rx=8, sw=2.2, sub=None, subsize=23, subc=None, dash=None):
    out = [rect(x, y, w, h, fill, stroke, sw, rx, dash)]
    lines = label.split("\n") if label else []
    lh = size * 1.18
    sub_h = subsize * 1.22 if sub else 0.0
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


def arrow_pill(x, y, w, h, left_s: str, right_s: str, fill=SOFT_TEAL, stroke=TEAL,
               tc=DTEAL, size=24, rx=12, sw=2.4, arrow_len=34) -> str:
    """Rounded pill with crisp vector SVG arrow between left_s and right_s."""
    w_l = tw(left_s, size, True)
    w_r = tw(right_s, size, True)
    gap = 14
    tot = w_l + gap + arrow_len + gap + w_r
    if tot > w - 12:
        WARNINGS.append(f"overflow arrow_pill w={w:.0f}: '{left_s} -> {right_s}' ({tot:.0f}px)")
    x_start = x + (w - tot) / 2
    cy = y + h / 2
    ax1 = x_start + w_l + gap
    ax2 = ax1 + arrow_len
    return (
        rect(x, y, w, h, fill, stroke, sw, rx)
        + ctext(x_start, cy, left_s, size=size, fill=tc, bold=True, anchor="start")
        + line(ax1, cy, ax2, cy, tc, 3.2, head="end")
        + ctext(ax2 + gap, cy, right_s, size=size, fill=tc, bold=True, anchor="start")
    )


def panel_header(x, y, w, num: int, title: str, accent=NAVY, soft=SOFT_BLUE, h=56) -> str:
    return "".join([
        path(f"M{x:.1f},{y + 14:.1f} a14,14 0 0 1 14,-14 H{x + w - 14:.1f} "
             f"a14,14 0 0 1 14,14 V{y + h:.1f} H{x:.1f} Z", color="none", sw=0, fill=soft),
        line(x + 2, y + h, x + w - 2, y + h, CARD_EDGE, 2.0),
        circle(x + 32, y + h / 2, 18, fill=accent, stroke="none", sw=0),
        ctext(x + 32, y + h / 2, str(num), size=23, fill=WHITE, bold=True),
        ctext(x + 60, y + h / 2, title, size=25, fill=accent, bold=True, anchor="start"),
    ])


def brace_h(x1, x2, y, h=11, up=False, color=SLATE, sw=2.4) -> str:
    s = -1.0 if up else 1.0
    m = (x1 + x2) / 2
    dy = h * s
    d = (f"M{x1:.1f},{y:.1f} Q{x1:.1f},{y + dy:.1f} {x1 + 10:.1f},{y + dy:.1f} "
         f"L{m - 10:.1f},{y + dy:.1f} Q{m:.1f},{y + dy:.1f} {m:.1f},{y + 2 * dy:.1f} "
         f"Q{m:.1f},{y + dy:.1f} {m + 10:.1f},{y + dy:.1f} L{x2 - 10:.1f},{y + dy:.1f} "
         f"Q{x2:.1f},{y + dy:.1f} {x2:.1f},{y:.1f}")
    return path(d, color=color, sw=sw)


def brace_v(x, y1, y2, w=11, right=False, color=SLATE, sw=2.4) -> str:
    s = 1.0 if right else -1.0
    m = (y1 + y2) / 2
    dx = w * s
    d = (f"M{x:.1f},{y1:.1f} Q{x + dx:.1f},{y1:.1f} {x + dx:.1f},{y1 + 10:.1f} "
         f"L{x + dx:.1f},{m - 10:.1f} Q{x + dx:.1f},{m:.1f} {x + 2 * dx:.1f},{m:.1f} "
         f"Q{x + dx:.1f},{m:.1f} {x + dx:.1f},{m + 10:.1f} L{x + dx:.1f},{y2 - 10:.1f} "
         f"Q{x + dx:.1f},{y2:.1f} {x:.1f},{y2:.1f}")
    return path(d, color=color, sw=sw)


def defs() -> str:
    cols = {NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED}
    ms = []
    for c in sorted(cols):
        ms.append(
            f'<marker id="ah{c[1:]}" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="11" '
            f'markerHeight="11" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0,1.0 L10,5 L0,9.0 z" fill="{c}"/></marker>'
            f'<marker id="as{c[1:]}" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="8" '
            f'markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0,1.0 L10,5 L0,9.0 z" fill="{c}"/></marker>'
        )
    ms.append(
        '<pattern id="hatchAmber" width="10" height="10" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><rect width="10" height="10" fill="#FEF3C7"/>'
        '<line x1="0" y1="0" x2="0" y2="10" stroke="#F59E0B" stroke-width="2.6"/></pattern>'
    )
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
    print(f"Built {pdf_p.name:34s} | Type3={type3}")
    return png_p


def emit_steps_with_full(stem: str, panels: list[str], always: str = "", emit_full: bool = True) -> list[Path]:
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
# 1. ov_speed_wall_step{1,2} + _full (p002-003: Why Are Simulators So Slow?)
# ==============================================================================
def build_speed_wall() -> None:
    global _ACTIVE_TEXTS

    # ---- Panel 1 (Left): (a) GPU Simulators (Warp KIPS, uniform scale)
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    lx, y0, pw_card, ph_card = 14, 14, 768, 754
    p1.append(rect(lx, y0, pw_card, ph_card, CARD, CARD_EDGE, 2.2, 14))
    p1.append(panel_header(lx, y0, pw_card, 1, "GPU Simulators  (5-Min Silicon Run)", NAVY, SOFT_BLUE, 56))

    px0, px1 = 140, 756
    py0, py1 = 574, 108  # log10(IPS) from 3.0 (1K) to 10.8
    u_min, u_max = 3.0, 10.8

    def yg(ips: float) -> float:
        u = math.log10(ips)
        return py0 - ((u - u_min) / (u_max - u_min)) * (py0 - py1)

    p1.append(rect(px0, py1, px1 - px0, py0 - py1, WHITE, "none", 0, 0))
    for exp_v, tlab in ((3, "1K"), (4, "10K"), (5, "100K"), (6, "1M"), (8, "100M"), (10, "10B")):
        yy = yg(10.0 ** exp_v)
        p1.append(line(px0, yy, px1, yy, GREY, 1.5))
        p1.append(ctext(px0 - 10, yy, tlab, 23, SLATE, anchor="end"))
    p1.append(text(40, (py0 + py1) / 2, "Warp Throughput (K = Warp KIPS)", 24, NAVY, True, rot=-90))

    # Real GPU Silicon line (25B IPS)
    y_sil = yg(2.5e10)
    p1.append(rect(px0, y_sil - 10, px1 - px0, 20, PALE_TEAL, "none", 0, 0, fop=0.65))
    p1.append(line(px0, y_sil, px1, y_sil, TEAL, 4.0))
    p1.append(box(px0 + 18, y_sil + 10, 412, 42, "Real GPU: ~25B IPS (5 Min)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=16, sw=2.0))

    # Separator cleanly below callout boxes and paused across tilted x-label band
    xs_g = [194, 288, 382, 476, 594, 698]
    x_sep_g = 534
    p1.append(line(x_sep_g, 334, x_sep_g, py0, SLATE, 2.2, dash="7 5"))
    p1.append(line(x_sep_g, 698, x_sep_g, 756, SLATE, 2.2, dash="7 5"))

    # Part I Goal horizontal target line at 553 KIPS (21.3x MICRO'25)
    y_goal = yg(5.53e5)
    p1.append(line(px0 + 8, y_goal, x_sep_g - 8, y_goal, NAVY, 3.4, dash="9 5"))
    p1.append(circle(336, y_goal, 8.5, fill=NAVY, stroke=WHITE, sw=2.2))

    gpu_bars = [
        ("GPGPU-Sim", 2.0e3, "2K", CRIMSON, PALE_RED),
        ("MICRO '25", 2.6e4, "26K", CRIMSON, PALE_RED),
        ("Accel-Sim", 5.43e4, "54K", ORANGE, PALE_AMBER),
        ("MGPUSim", 6.0e4, "60K", ORANGE, PALE_AMBER),
        ("Photon", 1.6e5, "160K", BLUE, PALE_BLUE),
        ("NVArchSim", 3.2e5, "320K", AMBER, "url(#hatchAmber)"),
    ]
    bw = 54
    for (blab, bval, vtxt, ec, fc), bx in zip(gpu_bars, xs_g):
        by = yg(bval)
        p1.append(rect(bx - bw / 2, by, bw, py0 - by, fc, ec, 2.4, 4))
        p1.append(text(bx, by - 10, vtxt, 23, DORANGE if ec == AMBER else INK, True))
        p1.append(text(bx + 12, py0 + 28, blab, 23, DORANGE if ec == AMBER else INK, True,
                       anchor="end", rot=-32))

    # Axes
    p1.append(line(px0, py0, px1 + 8, py0, SLATE, 2.8, head="end"))
    p1.append(line(px0, py0, px0, py1 - 8, SLATE, 2.8, head="end"))

    # Callout 1: Part I Goal -> points to 553K target marker (336, y_goal)
    p1.append(box(156, 206, 362, 82, "Part I Goal: 553K (21.3\u00d7)",
                  SOFT_BLUE, NAVY, 24, NAVY, rx=10, sw=2.6,
                  sub="Full-trace cycle fidelity", subsize=23, subc=SLATE))
    p1.append(line(336, 288, 336, y_goal - 12, NAVY, 3.2, head="end"))

    # Callout 2: NVArchSim (Closed) -> points directly to NVArchSim bar (xs_g[5] = 698)!
    y_nvas = yg(3.2e5)
    p1.append(box(534, 234, 224, 84, "NVArchSim",
                  SOFT_AMBER, AMBER, 24, DORANGE, rx=10, sw=2.4,
                  sub="Closed (up to 250\u00d7)", subsize=23, subc=DORANGE))
    p1.append(line(684, 318, xs_g[5], y_nvas - 36, DORANGE, 3.0, head="end"))

    # Bottom category pills
    p1.append(box(144, 704, 378, 50, "Full-Trace Cycle (1 mo\u20131.5 yr)",
                  SOFT_RED, CRIMSON, 23, CRIMSON, rx=12, sw=2.0))
    p1.append(box(542, 704, 220, 50, "Sampled / Closed",
                  SOFT_AMBER, ORANGE, 23, DORANGE, rx=12, sw=2.0))

    # ---- Panel 2 (Right): (b) Memory & CPU Simulators (Uniform Effective IPS)
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    rx = 806
    p2.append(rect(rx, y0, pw_card, ph_card, CARD, CARD_EDGE, 2.2, 14))
    p2.append(panel_header(rx, y0, pw_card, 2, "Memory & CPU  (20-Min Silicon Run)", DTEAL, SOFT_TEAL, 56))

    cx0, cx1 = 934, 1550
    v_min, v_max = 4.0, 10.2  # 10K to ~16B IPS

    def yc(ips: float) -> float:
        u = math.log10(ips)
        return py0 - ((u - v_min) / (v_max - v_min)) * (py0 - py1)

    p2.append(rect(cx0, py1, cx1 - cx0, py0 - py1, WHITE, "none", 0, 0))
    for exp_v, tlab in ((4, "10K"), (5, "100K"), (6, "1M"), (7, "10M"), (8, "100M"), (9, "1B")):
        yy = yc(10.0 ** exp_v)
        p2.append(line(cx0, yy, cx1, yy, GREY, 1.5))
        p2.append(ctext(cx0 - 10, yy, tlab, 23, SLATE, anchor="end"))
    p2.append(text(832, (py0 + py1) / 2, "Effective IPS (Inst/s)", 24, NAVY, True, rot=-90))

    # Real CPU Silicon line (5B IPS)
    y_cpu_sil = yc(5.0e9)
    p2.append(rect(cx0, y_cpu_sil - 10, cx1 - cx0, 20, PALE_TEAL, "none", 0, 0, fop=0.65))
    p2.append(line(cx0, y_cpu_sil, cx1, y_cpu_sil, TEAL, 4.0))
    p2.append(box(cx0 + 18, y_cpu_sil + 10, 412, 42, "Real CPU: ~5B IPS (20 Min)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=16, sw=2.0))

    # Closed industrial Intel ASIM dashed line (15M IPS)
    y_asim = yc(1.5e7)
    p2.append(line(cx0, y_asim, cx1, y_asim, AMBER, 2.8, dash="8 5"))
    p2.append(ctext(cx1 - 8, y_asim - 16, "Intel ASIM: 10\u201325M (Closed)", 23, DORANGE, True, anchor="end"))

    # Separator cleanly below Goal box and paused across tilted x-label band
    xs_c = [982, 1074, 1204, 1300, 1396, 1492]
    x_sep_c = 1134
    p2.append(line(x_sep_c, 304, x_sep_c, py0, SLATE, 2.2, dash="7 5"))
    p2.append(line(x_sep_c, 698, x_sep_c, 756, SLATE, 2.2, dash="7 5"))

    # Target zone line for Parts II-III Goal (cleanly above 130K/750K, arrow left of Intel ASIM text!)
    y_goal_c = yc(5.0e6)
    p2.append(line(x_sep_c + 12, y_goal_c, 1344, y_goal_c, NAVY, 3.0, dash="9 5"))
    p2.append(circle(1196, y_goal_c, 8.0, fill=NAVY, stroke=WHITE, sw=2.2))

    # Uniform IPS labels: Sniper/ZSim (750K) visually & numerically below SimPoint (1.8M); HRD removed from SMARTS!
    cpu_bars = [
        ("gem5", 3.0e4, "30K", CRIMSON, PALE_RED),
        ("ChampSim", 1.8e5, "180K", ORANGE, PALE_AMBER),
        ("LoopPoint", 1.3e5, "130K", BLUE, PALE_BLUE),
        ("Sniper/ZSim", 7.5e5, "750K", SLATE, GREY),
        ("SimPoint", 1.8e6, "1.8M", NAVY, PALE_BLUE),
        ("SMARTS", 3.0e6, "3.0M", TEAL, PALE_TEAL),
    ]
    for (blab, bval, vtxt, ec, fc), bx in zip(cpu_bars, xs_c):
        by = yc(bval)
        p2.append(rect(bx - bw / 2, by, bw, py0 - by, fc, ec, 2.4, 4))
        p2.append(text(bx, by - 10, vtxt, 23, INK, True))
        p2.append(text(bx + 12, py0 + 28, blab, 23, INK, True, anchor="end", rot=-32))

    # Axes
    p2.append(line(cx0, py0, cx1 + 8, py0, SLATE, 2.8, head="end"))
    p2.append(line(cx0, py0, cx0, py1 - 8, SLATE, 2.8, head="end"))

    # Parts II-III Goal callout (zero cold DSE or OoO!)
    p2.append(box(948, 200, 586, 84, "Parts II\u2013III Goal: 10\u201324\u00d7 Speedup",
                  SOFT_BLUE, NAVY, 24, NAVY, rx=10, sw=2.6,
                  sub="Fast Compact Trace Sweeps & CPU Replay", subsize=23, subc=DTEAL))
    p2.append(line(1196, 284, 1196, y_goal_c - 11, NAVY, 3.2, head="end"))

    # Bottom category pills
    p2.append(box(936, 704, 188, 50, "Full-Trace",
                  SOFT_RED, CRIMSON, 23, CRIMSON, rx=12, sw=2.0))
    p2.append(box(1144, 704, 416, 50, "Sampled / Parallel Tools",
                  SOFT_BLUE, NAVY, 23, NAVY, rx=12, sw=2.0))

    emit_steps_with_full("ov_speed_wall", ["".join(p1), "".join(p2)], emit_full=EMIT_FULL)


# ==============================================================================
# 2. ov_cache_line_step{1,2} + _full (p004-005: Primer 1/2 & 2/2)
# ==============================================================================
def build_cache_line() -> None:
    global _ACTIVE_TEXTS

    # ---- Panel 1 (Left): Memory Hierarchy (glossed) + CPU 64B vs GPU 128B Sectored Line
    _ACTIVE_TEXTS = []
    p1: list[str] = []
    lx, y0, lw, lh = 14, 14, 756, 754
    p1.append(rect(lx, y0, lw, lh, CARD, CARD_EDGE, 2.2, 14))
    p1.append(panel_header(lx, y0, lw, 1, "Memory Hierarchy & Cache Lines", NAVY, SOFT_BLUE, 54))

    # Latency ladder (glossed L1 SRAM, L2 SRAM, Main Memory Off-Chip DRAM; CPU ~4c / GPU ~32c)
    x_bar, k_lat = 362, 0.36
    p1.append(text(x_bar, 92, "Access Latency (cycles)", 23, SLATE, True, anchor="start"))
    p1.append(line(x_bar, 100, x_bar, 378, BORDER, 2.0))

    ladder = [
        ("Core Registers", None, 124, 1, 1, NAVY, SOFT_BLUE, "1c"),
        ("L1 Cache", "Fast On-Chip SRAM", 196, 4, 32, NAVY, SOFT_BLUE, "CPU ~4c / GPU ~32c"),
        ("L2 Cache", "Shared On-Chip SRAM", 268, 30, 200, TEAL, SOFT_TEAL, "30\u2013200c"),
        ("Main Memory", "Off-Chip DRAM", 352, 200, 550, ORANGE, SOFT_AMBER, "200\u2013550c"),
    ]
    for title, gloss, cy, lo, hi, col, bg, lab in ladder:
        bh = 60 if gloss else 46
        p1.append(box(28, cy - bh / 2, 312, bh, title, bg, col, 24, col, rx=8, sw=2.4,
                      sub=gloss, subsize=23, subc=SLATE))
        w_hi = max(hi * k_lat, 8.0)
        w_lo = max(lo * k_lat, 6.0)
        p1.append(rect(x_bar, cy - 13, w_hi, 26, col, "none", 0, 4, fop=0.30))
        p1.append(rect(x_bar, cy - 13, w_lo, 26, col, "none", 0, 4))
        p1.append(ctext(x_bar + w_hi + 10, cy, lab, 23, col, True, anchor="start"))

    for ya, yb in ((148, 166), (226, 238), (298, 322)):
        p1.append(line(184, ya, 184, yb, SLATE, 2.4))

    # On-chip vs off-chip boundary
    p1.append(line(26, 308, 756, 308, SLATE, 2.2, dash="8 5"))
    p1.append(text(750, 298, "Chip boundary", 23, SLATE, False, anchor="end", italic=True))

    # CPU 64B cache line
    p1.append(line(28, 388, 754, 388, CARD_EDGE, 1.8))
    p1.append(text(28, 418, "CPU 64B Cache Line", 24, NAVY, True, anchor="start"))
    p1.append(box(446, 394, 306, 38, "Fetched all-or-nothing", SOFT_BLUE, NAVY, 23, NAVY, rx=16, sw=2.0))
    cx_d, cy_c, cw_cpu, ch_c = 114, 440, 19.5, 36
    p1.append(box(28, cy_c, 72, ch_c, "Tag", SOFT_BLUE, NAVY, 23, NAVY, rx=5, sw=2.4))
    p1.append(text(64, 504, "~5B", 23, MUTED, False))
    for i in range(16):
        p1.append(rect(cx_d + i * cw_cpu, cy_c, cw_cpu, ch_c, NAVY, NAVY, 1.4, 0, fop=0.22))
    p1.append(rect(cx_d, cy_c, 16 * cw_cpu, ch_c, "none", NAVY, 2.8, 0))
    p1.append(box(446, cy_c, 306, ch_c, "1 Valid Bit (Whole 64B)",
                  WHITE, BORDER, 23, SLATE, bold=False, rx=6, sw=1.8))
    p1.append(brace_h(cx_d, cx_d + 16 * cw_cpu, 480, h=7, color=SLATE))
    p1.append(text(cx_d + 8 * cw_cpu, 516, "64B Data Block (16 \u00d7 4B)", 23, SLATE, True))

    # GPU 128B sectored cache line
    p1.append(line(28, 528, 754, 528, CARD_EDGE, 1.8))
    p1.append(text(28, 554, "GPU 128B Sectored Line", 24, DTEAL, True, anchor="start"))
    p1.append(text(344, 554, "Active threads request S0 & S2 only", 23, DORANGE, True, anchor="start"))

    gx, gy, gw_w, gh_g = 114, 608, 19.5, 38
    p1.append(box(28, gy, 72, gh_g, "Tag", SOFT_BLUE, NAVY, 23, NAVY, rx=5, sw=2.4))
    p1.append(text(64, 672, "~5B", 23, MUTED, False))
    valid = [1, 0, 1, 0]
    for s in range(4):
        for j in range(8):
            idx = s * 8 + j
            xx = gx + idx * gw_w
            if valid[s]:
                p1.append(rect(xx, gy, gw_w, gh_g, TEAL, TEAL, 1.4, 0, fop=0.26))
                p1.append(line(xx + gw_w / 2, 566, xx + gw_w / 2, gy - 4, ORANGE, 2.0, head="endsm"))
            else:
                p1.append(rect(xx, gy, gw_w, gh_g, WHITE, BORDER, 1.4, 0))
        scx = gx + s * 8 * gw_w + 4 * gw_w
        p1.append(text(scx, 672, f"S{s}", 23, DTEAL if valid[s] else MUTED, True))
        p1.append(box(scx - 21, 682, 42, 34, str(valid[s]),
                      TEAL if valid[s] else WHITE, TEAL if valid[s] else BORDER,
                      23, WHITE if valid[s] else MUTED, rx=5, sw=2.2))
    p1.append(rect(gx, gy, 32 * gw_w, gh_g, "none", TEAL, 2.8, 0))
    for s in (1, 2, 3):
        sx_d = gx + s * 8 * gw_w
        p1.append(line(sx_d, gy - 6, sx_d, gy + gh_g + 6, TEAL, 3.2, dash="6 4"))
    p1.append(ctext(64, 699, "Valid bit", 23, SLATE, True))
    s3_l = gx + 24 * gw_w + 4
    s3_r = gx + 32 * gw_w - 4
    p1.append(brace_h(s3_l, s3_r, gy - 6, h=6, up=True, color=SLATE))
    p1.append(text((s3_l + s3_r) / 2, 584, "8 \u00d7 4B = 32B", 23, SLATE, True))
    p1.append(brace_h(gx, gx + 32 * gw_w, 721, h=6.5, color=DTEAL))
    p1.append(text(gx + 16 * gw_w, 756, "128B Data (4 \u00d7 32B Sectors)", 23, DTEAL, True))

    # ---- Panel 2 (Right): Reuse Distance (Slot 3 vs RD = 2 reconciled + Top HIT / Bot MISS + 1 Pass)
    _ACTIVE_TEXTS = []
    p2: list[str] = []
    rx, rw = 788, 786
    p2.append(rect(rx, y0, rw, lh, CARD, CARD_EDGE, 2.2, 14))
    p2.append(panel_header(rx, y0, rw, 2, "Reuse Distance & Miss-Ratio Curve", DTEAL, SOFT_TEAL, 54))

    # Reference trace [W][X][Y][Z][Y][X] (arc cleanly below label!)
    p2.append(text(rx + 24, 160, "Trace:", 24, NAVY, True, anchor="start"))
    tape = ["W", "X", "Y", "Z", "Y", "X"]
    tx0, tcw, tgap = rx + 112, 56, 6
    ty_t = 124
    for i, sym in enumerate(tape):
        hot = sym == "X"
        p2.append(box(tx0 + i * (tcw + tgap), ty_t, tcw, 54, sym,
                      PALE_AMBER if hot else SOFT_BLUE, ORANGE if hot else NAVY,
                      26, DORANGE if hot else NAVY, rx=6, sw=2.8 if hot else 2.0))
    x1_c = tx0 + 1 * (tcw + tgap) + tcw / 2
    x2_c = tx0 + 5 * (tcw + tgap) + tcw / 2
    p2.append(path(f"M{x1_c:.1f},{ty_t - 4:.1f} Q{(x1_c + x2_c) / 2:.1f},{ty_t - 34:.1f} {x2_c:.1f},{ty_t - 4:.1f}",
                   ORANGE, 3.2, head="end"))
    p2.append(text((x1_c + x2_c) / 2 + 24, 92, "{Y, Z} between \u21d2 RD = 2", 23, DORANGE, True))
    t_end = tx0 + 6 * (tcw + tgap)
    p2.append(line(t_end + 8, ty_t + 27, t_end + 66, ty_t + 27, SLATE, 2.8, head="end"))
    p2.append(text(t_end + 74, ty_t + 35, "time", 23, SLATE, False, anchor="start", italic=True))

    # 4-Slot LRU Stack (reconciling 1-based Slot = 3 and 0-based RD = 2; Green HIT on TOP, Red MISS BELOW!)
    sx, sy, sw_s, sh_s = rx + 154, 240, 186, 76
    p2.append(text(sx + sw_s / 2, 222, "LRU Stack (Before 2nd X)", 23, NAVY, True))

    stack_spec = [
        ("Slot 1 (MRU):  Y", PALE_TEAL, TEAL, DTEAL),
        ("Slot 2:  Z", PALE_TEAL, TEAL, DTEAL),
        ("Slot 3:  X \u2605", PALE_AMBER, ORANGE, DORANGE),
        ("Slot 4 (LRU):  W", PALE_RED, CRIMSON, CRIMSON),
    ]
    for r_i, (rlab, rfc, rec, rtc) in enumerate(stack_spec):
        ry_s = sy + r_i * sh_s
        p2.append(box(sx, ry_s, sw_s, sh_s, rlab, rfc, rec, 23, rtc,
                      rx=0, sw=3.2 if r_i == 2 else 2.2))

    # Left brace on Slots 1..2 showing RD = 2 intervening lines
    p2.append(brace_v(sx - 6, sy + 4, sy + 2 * sh_s - 4, w=11, right=False, color=ORANGE, sw=2.8))
    p2.append(text(sx - 32, sy + sh_s - 10, "RD = 2", 24, DORANGE, True, anchor="end"))
    p2.append(text(sx - 32, sy + sh_s + 20, "intervening", 23, DORANGE, False, anchor="end"))

    # Reconciliation pill directly beneath stack
    p2.append(box(rx + 22, 562, 326, 86, "Slot = 3  (1-Based)",
                  SOFT_AMBER, ORANGE, 24, DORANGE, rx=10, sw=2.4,
                  sub="RD = 2 intervening (0-Based)", subsize=23, subc=SLATE))

    # Right side of stack: TOP = Green HIT (C >= 3) on Slots 1..3; BOTTOM = Red MISS (C <= 2)!
    p2.append(brace_v(sx + sw_s + 6, sy + 4, sy + 3 * sh_s - 4, w=11, right=True, color=TEAL, sw=3.0))
    p2.append(box(sx + sw_s + 32, sy + 54, 152, 82, "HIT",
                  SOFT_TEAL, TEAL, 26, DTEAL, rx=10, sw=2.6,
                  sub="C \u2265 3", subsize=24, subc=DTEAL))

    # Eviction cut line for small caches C <= 2 & red MISS bracket below
    y_cut3 = sy + 3 * sh_s
    p2.append(line(sx - 6, y_cut3, sx + sw_s + 24, y_cut3, CRIMSON, 3.0, dash="8 5"))
    p2.append(brace_v(sx + sw_s + 6, sy + 3 * sh_s + 4, sy + 4 * sh_s - 4, w=11, right=True, color=CRIMSON, sw=2.8))
    p2.append(box(sx + sw_s + 32, sy + 3 * sh_s - 4, 152, 82, "MISS",
                  SOFT_RED, CRIMSON, 26, CRIMSON, rx=10, sw=2.6,
                  sub="C \u2264 2", subsize=24, subc=DRED))

    # Right sub-plot: MRC(C) step curve
    ox, oy, ytop = 1356, 568, 256
    xs_m = lambda c: ox + c * 32
    ys_m = lambda mr: oy - mr * 290
    p2.append(text(1462, 222, "MRC(C)", 25, DTEAL, True))
    p2.append(line(ox, oy, ox, ytop - 14, SLATE, 2.6, head="end"))
    p2.append(line(ox, oy, 1564, oy, SLATE, 2.6, head="end"))
    p2.append(text(ox - 16, (oy + ytop) / 2, "Miss Ratio", 23, NAVY, True, rot=-90))
    for c in range(1, 7):
        p2.append(line(xs_m(c), oy, xs_m(c), oy + 7, SLATE, 2.0))
        p2.append(text(xs_m(c), oy + 30, str(c), 23, SLATE, bold=(c == 3)))
    p2.append(text(1462, oy + 66, "Cache Size C", 23, NAVY, True))

    mrs = [0.95, 0.88, 0.30, 0.27, 0.255, 0.245]
    d_mrc = f"M{xs_m(1):.1f},{ys_m(mrs[0]):.1f}"
    for c in range(2, 7):
        d_mrc += f" H{xs_m(c):.1f} V{ys_m(mrs[c - 1]):.1f}"
    d_mrc += f" H{xs_m(6) + 14:.1f}"
    p2.append(line(xs_m(3), oy, xs_m(3), ys_m(mrs[2]), ORANGE, 2.4, dash="6 4"))
    p2.append(path(d_mrc, TEAL, 4.2))
    for c in range(1, 7):
        p2.append(circle(xs_m(c), ys_m(mrs[c - 1]), 4.8, fill=TEAL, stroke="none", sw=0))
    p2.append(circle(xs_m(3), ys_m(mrs[2]), 10.0, fill="none", stroke=ORANGE, sw=3.4))
    p2.append(text(xs_m(3) + 12, ys_m(mrs[2]) - 18, "Knee C*", 23, DORANGE, True, anchor="start"))

    # Bottom Hero Payoff Pill: 1 Trace Pass -> All Cache Sizes C
    p2.append(arrow_pill(rx + 22, 682, rw - 44, 66,
                         "1 Trace Pass", "All Cache Sizes C",
                         fill=SOFT_TEAL, stroke=TEAL, tc=DTEAL, size=25, rx=14, sw=2.6, arrow_len=44))

    emit_steps_with_full("ov_cache_line", ["".join(p1), "".join(p2)], emit_full=EMIT_FULL)


# ==============================================================================
# 3. ov_bottlenecks_step{1,2,3} + _full (p006-008: Three Bottlenecks)
# ==============================================================================
def _three_col_header(x: float, c: str, title: str, sub: str) -> str:
    cw = 500
    return "".join([
        rect(x, 16, cw, 750, WHITE, c, 2.5, 14),
        path(f"M{x:.1f},{30:.1f} a14,14 0 0 1 14,-14 H{x + cw - 14:.1f} "
             f"a14,14 0 0 1 14,14 V104 H{x:.1f} Z", color="none", sw=0, fill=c),
        text(x + cw / 2, 54, title, 26, WHITE, True),
        text(x + cw / 2, 90, sub, 23, WHITE, False),
    ])


def build_bottlenecks() -> None:
    global _ACTIVE_TEXTS

    # ---- Column 1: GPU Design (Modern AI GPUs)
    _ACTIVE_TEXTS = []
    c1: list[str] = [_three_col_header(22, ORANGE, "1. GPU Design", "Modern AI GPUs")]
    x1 = 22

    # Sub-card A: ~80% Idle Memory Stalls
    c1.append(rect(x1 + 16, 118, 468, 198, CARD, CARD_EDGE, 2.0, 12))
    c1.append(text(x1 + 250, 152, "Modern GPUs Stall ~80% of Cycles", 23, DORANGE, True))
    bx0, bw_tot = x1 + 154, 314
    for idx_g, (glab, sp) in enumerate([("Gen 2 GPU", 80.7), ("Gen 1 GPU", 78.5)]):
        gy = 172 + idx_g * 58
        w_st = bw_tot * (sp / 100.0)
        c1.append(ctext(bx0 - 10, gy + 21, glab, 23, INK, True, anchor="end"))
        c1.append(rect(bx0, gy, w_st, 42, PALE_AMBER, ORANGE, 2.2, 4))
        c1.append(rect(bx0 + w_st, gy, bw_tot - w_st, 42, PALE_TEAL, TEAL, 2.2, 4))
        c1.append(ctext(bx0 + w_st / 2, gy + 21, f"{sp:.1f}% Idle", 23, DORANGE, True))
    c1.append(text(bx0, 304, "0%", 23, SLATE))
    c1.append(text(bx0 + bw_tot / 2, 304, "50%", 23, SLATE))
    c1.append(text(bx0 + bw_tot - 16, 304, "100%", 23, SLATE))

    # Sub-card B: Pipeline stages polled every idle cycle
    c1.append(rect(x1 + 16, 330, 468, 186, SOFT_RED, CRIMSON, 2.2, 12))
    c1.append(text(x1 + 250, 366, "Pipeline stages polled every idle cycle", 23, DRED, True))
    for k in range(5):
        kx = x1 + 30 + k * 90
        act = k == 0
        c1.append(box(kx, 386, 82, 68, "Issue" if act else "Idle",
                      PALE_TEAL if act else WHITE, TEAL if act else CRIMSON,
                      23, DTEAL if act else CRIMSON, rx=6, sw=2.2))
    c1.append(text(x1 + 250, 494, "76 stage arrays updated on empty ticks", 23, CRIMSON, True))

    # Sub-card C: Sectored Cache Modeling Bottleneck
    c1.append(rect(x1 + 16, 530, 468, 220, CARD, NAVY, 2.2, 12))
    c1.append(box(x1 + 28, 540, 68, 36, "Tag", SOFT_BLUE, NAVY, 23, NAVY, rx=5, sw=2.4))
    c1.append(text(x1 + 62, 608, "~5B", 23, MUTED, False))
    sx0, sw_b = x1 + 112, 90
    for s in range(4):
        on = s in (0, 2)
        c1.append(box(sx0 + s * sw_b, 540, sw_b, 36, f"S{s}",
                      PALE_TEAL if on else WHITE, TEAL if on else BORDER,
                      23, DTEAL if on else MUTED, rx=0, sw=1.8))
    c1.append(rect(sx0, 540, 4 * sw_b, 36, "none", TEAL, 2.4, 0))
    for s in (1, 2, 3):
        c1.append(line(sx0 + s * sw_b, 540, sx0 + s * sw_b, 576, TEAL, 2.4, dash="5 3"))
    c1.append(path(f"M{sx0 + 2},580 L{sx0 + 2},586 L{sx0 + 4 * sw_b - 2},586 L{sx0 + 4 * sw_b - 2},580",
                   DTEAL, 2.0))
    c1.append(text(sx0 + 2 * sw_b, 610, "128B Data (4 \u00d7 32B)", 23, DTEAL, True))
    c1.append(box(x1 + 28, 622, 444, 54, "Whole-line RD errs 44\u201384%",
                  PALE_RED, CRIMSON, 24, CRIMSON, rx=10, sw=2.2))
    c1.append(box(x1 + 28, 684, 444, 54, "Exact tree 10\u201320\u00d7 slow",
                  PALE_AMBER, ORANGE, 24, DORANGE, rx=10, sw=2.2))

    # ---- Column 2: Memory System Sweeps (Long Traces & Slow Sweeps)
    _ACTIVE_TEXTS = []
    c2: list[str] = [_three_col_header(544, NAVY, "2. Memory System Sweeps", "Long Traces & 64B Cache Lines")]
    x2 = 544

    # Sub-card A: 10M-Request Trace -> gem5 Cache & DRAM Sweep
    c2.append(rect(x2 + 16, 118, 468, 278, CARD, CARD_EDGE, 2.0, 12))
    c2.append(text(x2 + 250, 152, "Long Trace Replay Across 100+ Designs", 23, NAVY, True))
    c2.append(box(x2 + 26, 174, 188, 94, "10M-Request\nTrace", SOFT_BLUE, NAVY, 24, NAVY, rx=8, sw=2.2))
    c2.append(line(x2 + 216, 221, x2 + 256, 221, ORANGE, 3.6, head="end"))
    c2.append(box(x2 + 260, 174, 212, 94, "gem5 Cache &\nDRAM Sweep", SOFT_TEAL, TEAL, 23, DTEAL, rx=8, sw=2.2))
    c2.append(box(x2 + 26, 286, 446, 94, "100+ Configs: Hours \u21d2 Weeks",
                  SOFT_AMBER, ORANGE, 24, DORANGE, rx=10, sw=2.2,
                  sub="1B+ packet events across sweeps", subsize=23, subc=SLATE))

    # Sub-card B: Full trace replay 10x too slow
    c2.append(rect(x2 + 16, 410, 468, 206, CARD, CARD_EDGE, 2.0, 12))
    c2.append(text(x2 + 250, 446, "Full trace replay 10\u00d7 too slow", 24, DORANGE, True))
    c2.append(ctext(x2 + 158, 492, "1 Design", 23, INK, True, anchor="end"))
    c2.append(rect(x2 + 170, 472, 74, 40, PALE_AMBER, ORANGE, 2.2, 5))
    c2.append(ctext(x2 + 256, 492, "Hours", 23, DORANGE, True, anchor="start"))

    c2.append(ctext(x2 + 158, 554, "100+ Sweeps", 23, INK, True, anchor="end"))
    c2.append(rect(x2 + 170, 534, 296, 42, PALE_RED, CRIMSON, 2.4, 5))
    c2.append(ctext(x2 + 318, 555, "Weeks\u2013Months", 23, CRIMSON, True))

    # Sub-card C: Decimal tokens split 64B cache lines
    c2.append(box(x2 + 16, 630, 468, 120, "Decimal tokens split 64B cache lines",
                  SOFT_RED, CRIMSON, 24, CRIMSON, rx=12, sw=2.4,
                  sub="1 digit slip breaks cache-line locality", subsize=23, subc=DRED))

    # ---- Column 3: Out-of-Order CPU Slices (REAL 625.x264 500M trace data!)
    _ACTIVE_TEXTS = []
    c3: list[str] = [_three_col_header(1066, TEAL, "3. Out-of-Order CPU Slices", "Real 500M Slice (625.x264)")]
    x3 = 1066

    inst_m, ipc_vals = load_real_x264_trace()
    c3.append(rect(x3 + 12, 118, 476, 432, WHITE, CARD_EDGE, 2.0, 12))

    # Badges above plot area (23px, generous padding, zero curve collision!)
    c3.append(box(x3 + 18, 128, 314, 44, ">80% repeating warm loops",
                  PALE_AMBER, ORANGE, 23, DORANGE, rx=16, sw=2.0))
    c3.append(box(x3 + 338, 128, 144, 44, "Phase shifts",
                  PALE_TEAL, TEAL, 23, DTEAL, rx=16, sw=2.0))

    ax0, ax1 = x3 + 82, x3 + 468
    ay0, ay1 = 468, 190  # IPC 0..5.4
    xm = lambda m: ax0 + (m / 500.0) * (ax1 - ax0)
    ym = lambda v: ay0 - (v / 5.4) * (ay0 - ay1)

    # Shade real warm loop plateaus vs phase shifts on 625.x264
    for m_lo, m_hi, bg in [
        (0, 22, PALE_TEAL),
        (22, 82, PALE_AMBER),
        (82, 118, PALE_TEAL),
        (118, 344, PALE_AMBER),
        (344, 392, PALE_TEAL),
        (392, 500, PALE_AMBER),
    ]:
        c3.append(rect(xm(m_lo), ay1, xm(m_hi) - xm(m_lo), ay0 - ay1, bg, "none", 0, 0, fop=0.60))

    for y_tick in (1, 3, 5):
        yy = ym(y_tick)
        c3.append(line(ax0, yy, ax1, yy, GREY, 1.4))
        c3.append(ctext(ax0 - 10, yy, str(y_tick), 23, SLATE, anchor="end"))
    c3.append(text(x3 + 38, (ay0 + ay1) / 2, "IPC", 24, NAVY, True, rot=-90))

    for x_tick, xlab in ((0, "0"), (250, "250M"), (500, "500M")):
        xx = xm(x_tick)
        c3.append(line(xx, ay0, xx, ay0 + 7, SLATE, 2.0))
        anc = "end" if x_tick == 500 else ("start" if x_tick == 0 else "middle")
        c3.append(text(xx, ay0 + 30, xlab, 23, SLATE, True, anchor=anc))
    c3.append(text((ax0 + ax1) / 2, 536, "Instructions (Real 625.x264)", 23, NAVY, True))

    # Plot real empirical 49-window IPC trajectory
    d_real = " ".join(
        f"{'M' if i == 0 else 'L'}{xm(mv):.1f},{ym(iv):.1f}"
        for i, (mv, iv) in enumerate(zip(inst_m, ipc_vals))
    )
    c3.append(path(d_real, NAVY, 3.4))
    c3.append(line(ax0, ay0, ax1 + 6, ay0, SLATE, 2.6, head="end"))
    c3.append(line(ax0, ay0, ax0, ay1 - 6, SLATE, 2.6, head="end"))

    # Bottom Sub-card: 512-entry Reorder Buffer hides individual stalls
    c3.append(rect(x3 + 16, 562, 468, 188, SOFT_AMBER, ORANGE, 2.4, 12))
    rob_x0 = x3 + 34
    for r_k in range(10):
        is_miss = r_k in (0, 5)
        c3.append(rect(rob_x0 + r_k * 43, 578, 39, 36,
                       CRIMSON if is_miss else PALE_TEAL,
                       DRED if is_miss else TEAL, 2.0, 4))
    c3.append(text(x3 + 250, 658, "512-entry Reorder Buffer", 25, DORANGE, True))
    c3.append(text(x3 + 250, 694, "hides individual stalls", 25, DORANGE, True))
    c3.append(text(x3 + 250, 732, "Equal effort wasted on flat loops", 23, SLATE, False))

    emit_steps_with_full("ov_bottlenecks", ["".join(c1), "".join(c2), "".join(c3)], emit_full=EMIT_FULL)


# ==============================================================================
# 4. ov_trilogy_map_step{1,2,3} + _full (p009-011: One Locality Idea, 3 Machines)
# ==============================================================================
def _trilogy_frame(x: float, c: str, title: str, sub: str, results: list[tuple[str, str]], num_size: int = 42, x_fracs: tuple[float, float] = (0.27, 0.73)) -> str:
    cw = 500
    o = [
        rect(x, 16, cw, 750, WHITE, c, 2.5, 14),
        path(f"M{x:.1f},{30:.1f} a14,14 0 0 1 14,-14 H{x + cw - 14:.1f} "
             f"a14,14 0 0 1 14,14 V104 H{x:.1f} Z", color="none", sw=0, fill=c),
        text(x + cw / 2, 54, title, 27, WHITE, True),
        text(x + cw / 2, 90, sub, 23, WHITE, False),
        line(x + 20, 618, x + cw - 20, 618, BORDER, 2.0),
    ]
    for j, (num, cap) in enumerate(results):
        cx = x + cw * (x_fracs[0] if j == 0 else x_fracs[1])
        o.append(text(cx, 684, num, num_size, c, True))
        o.append(text(cx, 730, cap, 23, SLATE, True))
    return "".join(o)


def build_trilogy_map() -> None:
    global _ACTIVE_TEXTS

    # ---- Card 1 (p009): Part I GPUsim
    _ACTIVE_TEXTS = []
    x1 = 22
    c1: list[str] = [_trilogy_frame(x1, NAVY, "Part I \u00b7 GPUsim", "GPU core & cache simulator",
                                    [("21.3\u00d7", "speedup"), ("0.41 pp", "MRC error")])]
    tx, ty, sw_s, th = x1 + 20, 176, 94, 46
    c1.append(text(x1 + 20, 136, "32-lane warp", 24, DORANGE, True, anchor="start"))
    c1.append(box(tx, ty, 68, th, "Tag", SOFT_BLUE, NAVY, 23, NAVY, rx=5, sw=2.4))
    c1.append(text(tx + 34, 256, "~5B", 23, MUTED, False))
    s0 = tx + 82
    c1.append(rect(s0, ty, 4 * sw_s, th, SOFT_TEAL, "none", 0, 0))
    for s in range(4):
        c1.append(ctext(s0 + s * sw_s + sw_s / 2, ty + th / 2, f"S{s}", 24, DTEAL, True))
        for j in range(8):
            xx = s0 + s * sw_s + 8 + j * (sw_s - 16) / 7
            c1.append(line(xx, 144, xx, ty - 4, ORANGE, 2.0, head="endsm"))
    for s in (1, 2, 3):
        c1.append(line(s0 + s * sw_s, ty, s0 + s * sw_s, ty + th, TEAL, 2.8, dash="6 4"))
    c1.append(rect(s0, ty, 4 * sw_s, th, "none", TEAL, 2.5, 0))
    c1.append(path(f"M{s0 + 2},{ty + th + 6} L{s0 + 2},{ty + th + 12} "
                   f"L{s0 + 4 * sw_s - 2},{ty + th + 12} L{s0 + 4 * sw_s - 2},{ty + th + 6}",
                   DTEAL, 2.0))
    c1.append(text(s0 + 2 * sw_s, 258, "128B Data (4 \u00d7 32B)", 23, DTEAL, True))

    # Clock waveform with O(1) stall jump
    hi, lo = 354, 384
    d = f"M{x1 + 20},{lo}"
    xx = x1 + 20
    for _ in range(4):
        d += f" H{xx + 12} V{hi} H{xx + 24} V{lo}"
        xx += 24
    busy1_end = xx
    idle_end = xx + 230
    d += f" H{idle_end}"
    xx = idle_end
    for _ in range(4):
        d += f" H{xx + 12} V{hi} H{xx + 24} V{lo}"
        xx += 24
    c1.append(path(d, NAVY, 3.0))
    mid = (busy1_end + idle_end) / 2
    c1.append(path(f"M{busy1_end + 4},{hi - 6} Q{mid},{hi - 118} {idle_end - 4},{hi - 6}",
                   ORANGE, 4.0, head="end"))
    c1.append(text(mid, hi - 10, "O(1) stall jump", 24, DORANGE, True))
    c1.append(text(mid, lo + 30, "idle core clocks", 23, SLATE, False))

    # 5-int per-line state -> HRD–HOTL MRC
    labs = [
        ("Line Vol", 104, NAVY, SOFT_BLUE),
        ("S0 Gap", 91, DTEAL, SOFT_TEAL),
        ("S1 Gap", 91, DTEAL, SOFT_TEAL),
        ("S2 Gap", 91, DTEAL, SOFT_TEAL),
        ("S3 Gap", 91, DTEAL, SOFT_TEAL),
    ]
    cx_cur = x1 + 16
    for lb, bw_j, col_j, bg_j in labs:
        c1.append(box(cx_cur, 444, bw_j, 58, lb, bg_j, col_j, 23, col_j, rx=0, sw=2.4))
        cx_cur += bw_j
    c1.append(line(x1 + 250, 504, x1 + 250, 534, TEAL, 3.4, head="end"))
    c1.append(arrow_pill(x1 + 16, 538, 468, 62,
                         "5 ints/line", "HRD\u2013HOTL MRC",
                         fill=SOFT_TEAL, stroke=TEAL, tc=DTEAL, size=24, rx=12, sw=2.4, arrow_len=36))

    # ---- Card 2 (p010): Part II Tab-RD (Compact trace synthesis: Long 10M -> GPT-2 + 64-Slot Stack -> 10x Shorter 1M Trace)
    _ACTIVE_TEXTS = []
    x2 = 544
    c2: list[str] = [_trilogy_frame(x2, TEAL, "Part II \u00b7 Tab-RD", "Compact trace synthesis",
                                    [("10\u00d7", "faster sweeps"), ("0.020 (2.0%)", "L1 MRC error")],
                                    num_size=34, x_fracs=(0.22, 0.68))]

    # Synthesizer container: Long 10M Trace -> GPT-2 + 64-Slot Stack + Mux
    cz_x, cz_y, cz_w, cz_h = x2 + 12, 118, 336, 484
    c2.append(rect(cz_x, cz_y, cz_w, cz_h, CARD, NAVY, 2.2, 12))
    c2.append(text(cz_x + cz_w / 2, 148, "GPT-2 + 64-Slot Stack", 23, NAVY, True))

    # Long 10M Trace -> GPT-2
    c2.append(box(cz_x + 10, 162, 188, 50, "Long 10M Trace", SOFT_BLUE, NAVY, 23, NAVY, rx=6, sw=2.2))
    c2.append(line(cz_x + 200, 187, cz_x + 220, 187, TEAL, 3.0, head="end"))
    c2.append(box(cz_x + 222, 162, 104, 50, "GPT-2", SOFT_TEAL, TEAL, 25, DTEAL, rx=6, sw=2.6))

    # Two branches from GPT-2: Slot 3 (RD = 2) and slipped raw address 3872
    c2.append(line(cz_x + 236, 212, cz_x + 108, 240, TEAL, 2.8, head="end"))
    c2.append(line(cz_x + 282, 212, cz_x + 282, 240, CRIMSON, 2.8, head="end"))
    c2.append(box(cz_x + 10, 244, 196, 46, "Slot 3 (RD = 2)", SOFT_TEAL, TEAL, 23, DTEAL, rx=6, sw=2.4))
    c2.append(box(cz_x + 216, 244, 110, 46, "3872", SOFT_RED, CRIMSON, 23, CRIMSON, rx=6, sw=2.4))
    c2.append(text(cz_x + 271, 316, "slip +200B", 23, CRIMSON, True))

    # 64-slot stack (Slot 3 -> Blk 57)
    sx, sy, sw_k, sh_k = cz_x + 24, 362, 204, 42
    c2.append(text(sx + sw_k / 2, 350, "64-slot stack", 23, DTEAL, True))
    s_rows = [
        ("1:  Blk 58", False),
        ("2:  Blk 33", False),
        ("3:  Blk 57 (3672)", True),
        ("...", False),
        ("64:  Blk 12", False),
    ]
    for r_i, (rlab, hot) in enumerate(s_rows):
        ry = sy + r_i * sh_k
        c2.append(box(sx, ry, sw_k, sh_k, rlab,
                      PALE_TEAL if hot else WHITE, TEAL if hot else BORDER,
                      23, DTEAL if hot else SLATE, rx=0, sw=2.8 if hot else 1.8))
    y_slot3 = sy + 2.5 * sh_k
    c2.append(path(f"M{cz_x + 12},{290} L{cz_x + 12},{y_slot3:.1f} L{sx - 4},{y_slot3:.1f}",
                   TEAL, 3.0, head="end"))

    # 2-way mux
    mx0, mx1, mt, mb = cz_x + 266, cz_x + 312, 376, 524
    c2.append(poly([(mx0, mt), (mx1, mt + 24), (mx1, mb - 24), (mx0, mb)], WHITE, SLATE, 2.8))
    y_in0 = 408
    c2.append(path(f"M{cz_x + 248},{324} L{cz_x + 248},{y_in0} L{mx0 - 4},{y_in0}",
                   CRIMSON, 2.8, head="end"))
    c2.append(ctext(mx0 + 14, y_in0, "0", 23, CRIMSON, True))
    c2.append(line(sx + sw_k, y_slot3, mx0 - 4, y_slot3, TEAL, 3.4, head="end"))
    c2.append(ctext(mx0 + 14, y_slot3, "1", 23, DTEAL, True))

    xm_sel = (mx0 + mx1) / 2
    c2.append(line(xm_sel, mb + 24, xm_sel, mb - 8, SLATE, 2.4, head="endsm"))
    c2.append(text(xm_sel - 8, mb + 52, "Slot \u2264 64", 23, SLATE, True))

    # Synthesized 10x Shorter 1M Trace output feeding gem5 sweeps
    yo_mux = (mt + mb) / 2
    c2.append(line(mx1, yo_mux, x2 + 362, yo_mux, TEAL, 4.0, head="end"))
    c2.append(box(x2 + 366, 170, 122, 134, "gem5\nSweeps\n10\u00d7\nFaster",
                  SOFT_BLUE, NAVY, 23, NAVY, rx=10, sw=2.4))
    c2.append(box(x2 + 366, yo_mux - 84, 122, 168, "10\u00d7\nShorter\n1M Trace\n(3672)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=10, sw=2.8))
    c2.append(line(x2 + 427, yo_mux - 86, x2 + 427, 308, NAVY, 2.8, head="end"))

    # ---- Card 3 (p011): Part III VitaBeta (9.2x (+SimPoint) · 24x Raw (5.6x +LoopPoint))
    _ACTIVE_TEXTS = []
    x3 = 1066
    c3: list[str] = [_trilogy_frame(x3, ORANGE, "Part III \u00b7 VitaBeta", "Phase-aware trace pruning",
                                    [("9.2\u00d7", "+SimPoint"), ("24\u00d7 Raw", "5.6\u00d7 +LoopPoint")],
                                    num_size=36, x_fracs=(0.24, 0.72))]

    cx, cy, r1, r2, n_seg = x3 + 104, 224, 82, 50, 28
    for k in range(n_seg):
        a0 = math.radians(-90 - 180 / n_seg + k * 360 / n_seg)
        a1 = math.radians(-90 + 180 / n_seg + k * 360 / n_seg)
        pts = [
            (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
            (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)),
            (cx + r2 * math.cos(a1), cy + r2 * math.sin(a1)),
            (cx + r2 * math.cos(a0), cy + r2 * math.sin(a0)),
        ]
        fc_s = CRIMSON if k == 0 else (TEAL if k <= 8 else GREY)
        d_s = (f"M{pts[0][0]:.1f},{pts[0][1]:.1f} A{r1},{r1} 0 0 1 {pts[1][0]:.1f},{pts[1][1]:.1f} "
               f"L{pts[2][0]:.1f},{pts[2][1]:.1f} A{r2},{r2} 0 0 0 {pts[3][0]:.1f},{pts[3][1]:.1f} Z")
        c3.append(path(d_s, WHITE, 1.8, fill=fc_s))
    c3.append(ctext(cx, cy, "ROB", 25, DORANGE, True))
    c3.append(text(cx, cy + r1 + 30, "512-entry ring", 23, SLATE, True))

    # ROB Head: DRAM miss (RD = inf); Younger ops: L1 hits (RD <= 4)
    c3.append(path(f"M{cx + 6},{cy - r1 - 2} L{cx + 34},{cy - r1 - 14} L{x3 + 206},{cy - r1 - 14}",
                   CRIMSON, 2.4))
    c3.append(box(x3 + 210, 120, 276, 68, "DRAM miss (RD = \u221e)",
                  SOFT_RED, CRIMSON, 23, CRIMSON, rx=8, sw=2.2,
                  sub="ROB head stalls commit", subsize=23, subc=SLATE))

    am = math.radians(-90 + 4.5 * 360 / n_seg)
    px_r, py_r = cx + r1 * math.cos(am), cy + r1 * math.sin(am)
    c3.append(path(f"M{px_r + 2:.1f},{py_r:.1f} L{x3 + 206},{236}", TEAL, 2.4))
    c3.append(box(x3 + 210, 204, 276, 68, "L1 hits (RD \u2264 4)",
                  SOFT_TEAL, TEAL, 23, DTEAL, rx=8, sw=2.2,
                  sub="Younger ops blocked", subsize=23, subc=SLATE))

    # Explicit locality connector: RD splits ROB stalls -> phase windows
    c3.append(line(x3 + 250, 344, x3 + 250, 362, DORANGE, 3.0))
    c3.append(arrow_pill(x3 + 16, 362, 468, 54,
                         "RD splits ROB stalls", "phase windows",
                         fill=SOFT_AMBER, stroke=ORANGE, tc=DORANGE, size=23, rx=12, sw=2.4, arrow_len=30))
    c3.append(line(x3 + 250, 416, x3 + 250, 436, DORANGE, 3.0, head="endsm"))

    # Phase-window IPC waveform (>80% skipped)
    ax0, ax1, ay, at = x3 + 52, x3 + 480, 566, 444
    c3.append(line(ax0, ay, ax0, at, SLATE, 2.5, head="endsm"))
    c3.append(line(ax0, ay, ax1, ay, SLATE, 2.5, head="endsm"))
    c3.append(text(ax0 - 14, (ay + at) / 2, "IPC", 23, NAVY, True, rot=-90))

    segs = [("t", ax0 + 8, ax0 + 58), ("p", ax0 + 58, ax0 + 170, 504),
            ("t", ax0 + 170, ax0 + 218), ("p", ax0 + 218, ax0 + 326, 530),
            ("t", ax0 + 326, ax0 + 374), ("p", ax0 + 374, ax0 + 420, 496)]
    for s in segs:
        if s[0] == "t":
            c3.append(rect(s[1], at + 6, s[2] - s[1], ay - at - 8, SOFT_TEAL, TEAL, 2.0, 0, dash="5 4"))
    zig = {
        ax0 + 8: [522, 474, 538, 484, 544, 504],
        ax0 + 170: [504, 544, 474, 550, 492, 530],
        ax0 + 326: [530, 474, 546, 480, 520, 496],
    }
    d_w = ""
    for s in segs:
        if s[0] == "t":
            ys_z = zig[s[1]]
            step = (s[2] - s[1]) / (len(ys_z) - 1)
            for j, yv in enumerate(ys_z):
                d_w += f"{'M' if not d_w else 'L'}{s[1] + j * step:.1f},{yv} "
        else:
            d_w += f"L{s[2]},{s[3]} "
    c3.append(path(d_w, ORANGE, 3.0))
    for s in segs:
        if s[0] == "p" and s[2] - s[1] > 80:
            m = (s[1] + s[2]) / 2
            c3.append(path(f"M{s[1] + 6},{s[3] - 8} Q{m},{s[3] - 50} {s[2] - 6},{s[3] - 8}",
                           SLATE, 2.4, dash="6 4", head="endsm"))
    c3.append(text((ax0 + ax1) / 2, 602, ">80% skipped", 24, SLATE, True))

    emit_steps_with_full("ov_trilogy_map", ["".join(c1), "".join(c2), "".join(c3)], emit_full=EMIT_FULL)


EMIT_FULL = True


def main() -> None:
    global EMIT_FULL
    import sys as _sys
    args = [a for a in _sys.argv[1:] if a != "--steps-only"]
    if "--steps-only" in _sys.argv[1:]:
        EMIT_FULL = False
    builders = {
        "speed_wall": build_speed_wall,
        "cache_line": build_cache_line,
        "bottlenecks": build_bottlenecks,
        "trilogy_map": build_trilogy_map,
    }
    for key in (args or list(builders)):
        builders[key]()
    if WARNINGS:
        print("\n=== QA WARNINGS ===")
        for w in WARNINGS:
            print("  WARN:", w)
        raise SystemExit(f"Failed QA with {len(WARNINGS)} warnings")
    print("\nALL REQUESTED v2_ov_* SVG->PDF->PNG PLATES PASSED 0-WARNING QA")


if __name__ == "__main__":
    main()
