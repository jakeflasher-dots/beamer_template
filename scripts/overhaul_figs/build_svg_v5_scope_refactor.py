#!/usr/bin/env python3
"""Build 3 standalone un-faded V5.1 vector slide figures (16:9, 1588x782, 0 Type-3 fonts):

  1. figures/v2_pdf/v5_ov_pre_rtl_scope.pdf
     (OVERVIEW: Chip Design Pipeline: Pre-RTL Exploration Before Writing Circuit Verilog)
  2. figures/v2_pdf/v5_gpu_pareto_standalone.pdf
     (Part I GPUsim: Speed vs. Error of Existing GPU Simulators)
  3. figures/v2_pdf/v5_tabrd_mem_system.pdf
     (Part II Tab-RD: The Simulated Memory System)

Also renders 180-DPI inspection PNGs into /tmp/v5_scope_png/*.png and runs strict
TrueType glyph-width, separating-axis text-overlap, canvas-bounds, PDF page-count,
and Type-3 font checks.
"""
from __future__ import annotations

import html
import json
import math
import re
import struct
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = ROOT / "figures" / "v2_pdf"
TMP_DIR = Path("/tmp/v5_scope_png")
PDF_DIR.mkdir(parents=True, exist_ok=True)
TMP_DIR.mkdir(parents=True, exist_ok=True)

PAPER_ROOT = ROOT.parents[1] / "gpu_simulator_arxiv"
DATA_DIR = PAPER_ROOT / "data"

W, H = 1588, 782
FONT = "Liberation Sans, DejaVu Sans, Arial, sans-serif"
MIN_FONT = 22

# Harmonized HKUST-MICS Academic Palette
WHITE = "#FFFFFF"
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

ARROW_COLORS = (NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED, INK)

BANNED_TOKENS = (
    "->",
    "<-",
    "<=",
    "=>",
    "!",
    "\u2014",
    "\u2190",
    "firewall",
    "Firewall",
    "Private",
    "private",
    "Privacy",
    "privacy",
    "IP Wall",
    "IP ",
    "Client",
    "Vendor",
    "Customer",
    "Proxy",
    "proxy",
    "On-Premise",
    "privacy-safe",
    "Single-Pass",
    "712 MB",
    "77.1%",
    "8 MB",
    "8MB",
    "3-Kernel Geomean",
)


# ==============================================================================
# Exact TrueType Glyph Width & Separating-Axis Polygon Overlap QA
# ==============================================================================
class TTFMetrics:
    def __init__(self, path: str):
        data = Path(path).read_bytes()
        num_tables = struct.unpack_from(">H", data, 4)[0]
        tables: dict[str, tuple[int, int]] = {}
        for i in range(num_tables):
            off = 12 + i * 16
            tag = data[off : off + 4].decode("latin1")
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
            if gid == 0 and ord(ch) in (0x2713, 0x2717, 0x2605):
                aw = int(self.upem * 0.86)
            else:
                aw = self.adv[gid] if gid < len(self.adv) else self.last_adv
            total += aw
        return total * size / self.upem * 1.02


_METRICS = {
    False: TTFMetrics("/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
    True: TTFMetrics("/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
}


@dataclass
class OrientedBox:
    pts: list[tuple[float, float]]
    label: str


WARNINGS: list[str] = []
_ACTIVE_TEXTS: list[OrientedBox] = []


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


def read_paper_text(path: Path) -> str:
    """Read committed HEAD version in gpu_simulator_arxiv to avoid working-tree drift."""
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


# ==============================================================================
# SVG Primitives
# ==============================================================================
def svg_open() -> str:
    defs = []
    for c in ARROW_COLORS:
        cid = c[1:]
        defs.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="6.8" markerHeight="6.8" orient="auto-start-reverse">'
            f'<path d="M0,0.9 L9.5,5 L0,9.1 z" fill="{c}"/></marker>'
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


def circle(cx, cy, r, fill=TEAL, stroke=WHITE, sw=2.0):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke and stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{st}/>'


def poly(pts, fill, stroke=SLATE, sw=2.0, fop=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke and stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<polygon points="{p}" fill="{fill}"{fo}{st} stroke-linejoin="round"/>'


def star_pts(cx, cy, r_out=15.0, r_in=6.8):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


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
    st = f' stroke="{color}" stroke-width="{sw}"' if color and color != "none" and sw > 0 else ' stroke="none"'
    return f'<path d="{d}" fill="{fill}"{fo}{st} stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>'


def icon_check(cx, cy, r=7.5, color=WHITE, sw=2.8):
    return path(
        f"M{cx - 0.65 * r:.1f},{cy + 0.05 * r:.1f} "
        f"L{cx - 0.15 * r:.1f},{cy + 0.58 * r:.1f} "
        f"L{cx + 0.72 * r:.1f},{cy - 0.52 * r:.1f}",
        color=color,
        sw=sw,
    )


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT:
        WARNINGS.append(f"font {size}px < {MIN_FONT}px: '{s}'")
    for bad in BANNED_TOKENS:
        if bad in s:
            WARNINGS.append(f"banned token '{bad}' in: '{s}'")
    w_px = tw(s, size, bold)
    if anchor == "middle":
        lx0, lx1 = -w_px / 2, w_px / 2
    elif anchor == "start":
        lx0, lx1 = 0.0, w_px
    else:
        lx0, lx1 = -w_px, 0.0
    ly0, ly1 = -0.74 * size, 0.18 * size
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
        WARNINGS.append(
            f"canvas clip ({min(xs_p):.0f},{min(ys_p):.0f})-({max(xs_p):.0f},{max(ys_p):.0f}): '{s}'"
        )
    for prev in _ACTIVE_TEXTS:
        if _polys_overlap(pts, prev.pts, pad=0.8):
            WARNINGS.append(f"text overlap '{s}' vs '{prev.label}'")
    _ACTIVE_TEXTS.append(OrientedBox(pts, s))

    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (
        f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
        f'font-size="{size}"{wt}{it} fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>'
    )


def ctext(cx, cy, s, size=24, fill=INK, bold=False, **kw):
    return text(cx, cy + 0.35 * size, s, size=size, fill=fill, bold=bold, **kw)


def inline_arrow_pair(
    cx: float,
    cy: float,
    left_s: str,
    right_s: str,
    size: float = 22,
    tc: str = INK,
    arrow_col: str = TEAL,
    bold: bool = True,
    arrow_len: float = 26,
    gap: float = 8,
    max_w: float | None = None,
) -> str:
    """Render 'left_s ──▶ right_s' centered at (cx, cy) using a crisp vector SVG arrow."""
    wl = tw(left_s, size, bold)
    wr = tw(right_s, size, bold)
    tot = wl + gap + arrow_len + gap + wr
    if max_w is not None and tot > max_w - 8:
        WARNINGS.append(f"overflow inline_arrow_pair w={max_w:.0f}: '{left_s} -> {right_s}' ({tot:.0f}px)")
    x0 = cx - tot / 2
    ax1 = x0 + wl + gap
    ax2 = ax1 + arrow_len
    return (
        ctext(x0, cy, left_s, size=size, fill=tc, bold=bold, anchor="start")
        + line(ax1, cy, ax2, cy, color=arrow_col, sw=2.6, head="end")
        + ctext(ax2 + gap, cy, right_s, size=size, fill=tc, bold=bold, anchor="start")
    )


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
    lh = size * 1.16
    slh = subsize * 1.16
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


def hdr_band(x, y, w, title, fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=24, h=46, solid=False):
    if tw(title, size, True) > w - 18:
        WARNINGS.append(f"overflow hdr w={w:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
    if solid:
        return (
            path(
                f"M{x:.1f},{y + 10:.1f} a10,10 0 0 1 10,-10 H{x + w - 10:.1f} "
                f"a10,10 0 0 1 10,10 V{y + h:.1f} H{x:.1f} Z",
                color="none",
                sw=0,
                fill=fill,
            )
            + ctext(x + w / 2, y + h / 2, title, size=size, fill=tc, bold=True)
        )
    return (
        rect(x, y, w, h, fill=fill, stroke="none", sw=0, rx=10)
        + line(x + 4, y + h, x + w - 4, y + h, color=accent, sw=2.8)
        + ctext(x + w / 2, y + h / 2, title, size=size, fill=tc, bold=True)
    )


def emit_pdf(stem: str, body: str) -> Path:
    svg_path = TMP_DIR / f"{stem}.svg"
    pdf_path = PDF_DIR / f"{stem}.pdf"
    png_prefix = TMP_DIR / stem
    svg_path.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)

    # Verify Pages == 1
    pinfo = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    m_pg = re.search(r"^Pages:\s+(\d+)", pinfo, flags=re.MULTILINE)
    pages = int(m_pg.group(1)) if m_pg else -1
    if pages != 1:
        raise RuntimeError(f"{pdf_path.name} expected Pages=1, got {pages}")

    # Verify Type 3 == 0
    fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type 3 font detected in {pdf_path.name}:\n{fonts}")

    # Render 180 DPI PNG to /tmp/v5_scope_png/
    subprocess.run(
        ["pdftoppm", "-png", "-r", "180", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    print(f"  [OK] {pdf_path} | Pages={pages} | Type3={type3} -> {png_prefix}.png")
    return pdf_path


# ==============================================================================
# FIGURE 1: v5_ov_pre_rtl_scope.pdf
# ==============================================================================
def build_v5_ov_pre_rtl_scope() -> None:
    global _ACTIVE_TEXTS
    _ACTIVE_TEXTS = []
    o: list[str] = []

    # ------------------------------------------------------------------
    # TOP ~66% OF CANVAS (y = 14 .. 522, h = 508): Main 5-Stage Pipeline
    # ------------------------------------------------------------------
    # 1. Left Green Hero Box: 1. Pre-RTL Exploration (Our Scope)
    lx, ly, lw, lh = 14, 14, 878, 508
    o.append(rect(lx, ly, lw, lh, fill=SOFT_TEAL, stroke=TEAL, sw=2.8, rx=12))
    o.append(
        hdr_band(
            lx,
            ly,
            lw,
            "1. Pre-RTL Exploration (Our Scope)",
            fill=TEAL,
            tc=WHITE,
            accent=TEAL,
            size=25,
            h=48,
            solid=True,
        )
    )

    # Left Sub-Card: Workloads & Traces (x = 26 .. 286, w = 260, y = 76 .. 508, h = 432)
    wx, wy, ww, wh = 26, 76, 260, 432
    o.append(rect(wx, wy, ww, wh, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(hdr_band(wx, wy, ww, "Workloads & Traces", fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=23, h=42))

    # Card 1: AI GPU Kernels
    o.append(
        box(
            wx + 8,
            132,
            ww - 16,
            112,
            "AI GPU Kernels",
            sub="Control Bit Hints\n32-Lane Addrs",
            fill=SOFT_BLUE,
            stroke=NAVY,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=INK,
            rx=8,
        )
    )

    # Card 2: Long Memory Traces (10M -> 1M Synth via crisp vector arrow)
    c2_x, c2_y, c2_w, c2_h = wx + 8, 256, ww - 16, 112
    o.append(rect(c2_x, c2_y, c2_w, c2_h, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=8))
    o.append(ctext(c2_x + c2_w / 2, c2_y + 38, "Long Memory Traces", size=23, fill=DTEAL, bold=True))
    o.append(
        inline_arrow_pair(
            c2_x + c2_w / 2,
            c2_y + 76,
            "10M",
            "1M Synth",
            size=22,
            tc=INK,
            arrow_col=TEAL,
            bold=True,
            arrow_len=26,
            max_w=c2_w,
        )
    )

    # Card 3: Sampled CPU Slices (500M -> <20% Phases via crisp vector arrow)
    c3_x, c3_y, c3_w, c3_h = wx + 8, 380, ww - 16, 112
    o.append(rect(c3_x, c3_y, c3_w, c3_h, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=8))
    o.append(ctext(c3_x + c3_w / 2, c3_y + 38, "Sampled CPU Slices", size=23, fill=DORANGE, bold=True))
    o.append(
        inline_arrow_pair(
            c3_x + c3_w / 2,
            c3_y + 76,
            "500M",
            "<20% Phases",
            size=22,
            tc=INK,
            arrow_col=ORANGE,
            bold=True,
            arrow_len=20,
            gap=5,
            max_w=c3_w,
        )
    )

    # Feed arrow from Workloads & Traces -> Software Architecture Model
    o.append(line(288, 292, 310, 292, color=ORANGE, sw=3.6, head="end"))

    # Right Sub-Card: Software Architecture Model (x = 312 .. 880, w = 568, y = 76 .. 508, h = 432)
    mx, my, mw, mh = 312, 76, 568, 432
    o.append(rect(mx, my, mw, mh, fill=WHITE, stroke=TEAL, sw=2.2, rx=10))
    o.append(hdr_band(mx, my, mw, "Software Architecture Model", fill=PALE_TEAL, tc=DTEAL, accent=TEAL, size=23, h=42))

    # 3 clean hardware blocks side-by-side inside Software Architecture Model
    # mw = 568 -> inner x = 324 .. 868 (544px): 3 * 176 + 2 * 8 = 544px
    hw_blocks = [
        (
            324,
            "SM & CPU\nCores",
            "SM = GPU Core\nIn-Order &\nOut-of-Order",
            SOFT_BLUE,
            NAVY,
            NAVY,
            "core",
        ),
        (
            508,
            "On-Chip L1 / L2\nCaches",
            "128B Sectored\n& 64B Lines",
            SOFT_TEAL,
            TEAL,
            DTEAL,
            "cache",
        ),
        (
            692,
            "GDDR / DDR\nDRAM",
            "Miss & Memory\nQueues",
            SOFT_AMBER,
            ORANGE,
            DORANGE,
            "dram",
        ),
    ]
    for bx, btitle, bsub, bfill, bstroke, btc, kind in hw_blocks:
        bw, bh = 176, 304
        by = 132
        o.append(rect(bx, by, bw, bh, fill=bfill, stroke=bstroke, sw=2.2, rx=8))
        t_lns = btitle.split("\n")
        for t_ln in t_lns:
            if tw(t_ln, 22, True) > bw - 8:
                WARNINGS.append(f"overflow hw title w={bw}: '{t_ln}'")
        o.append(ctext(bx + bw / 2, by + 27, t_lns[0], size=22, fill=btc, bold=True))
        o.append(ctext(bx + bw / 2, by + 54, t_lns[1], size=22, fill=btc, bold=True))

        # Crisp mini hardware schematic icon in middle (compact height for 2-3 sub lines)
        iy0 = by + 72
        if kind == "core":
            for r in range(2):
                for c in range(3):
                    o.append(
                        rect(
                            bx + 22 + c * 46,
                            iy0 + r * 44,
                            40,
                            36,
                            fill=WHITE,
                            stroke=NAVY,
                            sw=1.8,
                            rx=4,
                        )
                    )
            o.append(rect(bx + 22, iy0 + 92, bw - 44, 20, fill=PALE_BLUE, stroke=NAVY, sw=1.6, rx=3))
        elif kind == "cache":
            for r in range(4):
                ry = iy0 + r * 28
                o.append(rect(bx + 18, ry, 18, 22, fill=NAVY, stroke=NAVY, sw=1.4, rx=2))
                for s in range(4):
                    o.append(
                        rect(
                            bx + 42 + s * 29,
                            ry,
                            27,
                            22,
                            fill=PALE_TEAL if (r + s) % 3 != 1 else WHITE,
                            stroke=TEAL,
                            sw=1.4,
                            rx=1,
                        )
                    )
        else:
            for b_i in range(6):
                o.append(
                    rect(
                        bx + 21 + b_i * 23,
                        iy0 + 2,
                        18.5,
                        76,
                        fill=WHITE,
                        stroke=ORANGE,
                        sw=1.6,
                        rx=2,
                    )
                )
                o.append(
                    rect(
                        bx + 21 + b_i * 23,
                        iy0 + 84,
                        18.5,
                        28,
                        fill=PALE_AMBER,
                        stroke=DORANGE,
                        sw=1.5,
                        rx=2,
                    )
                )

        s_lns = bsub.split("\n")
        for s_ln in s_lns:
            if tw(s_ln, 22, False) > bw - 10:
                WARNINGS.append(f"overflow hw sub w={bw}: '{s_ln}'")
        if len(s_lns) == 3:
            o.append(ctext(bx + bw / 2, by + 216, s_lns[0], size=22, fill=INK, bold=False))
            o.append(ctext(bx + bw / 2, by + 246, s_lns[1], size=22, fill=SLATE, bold=False))
            o.append(ctext(bx + bw / 2, by + 276, s_lns[2], size=22, fill=SLATE, bold=False))
        else:
            o.append(ctext(bx + bw / 2, by + 236, s_lns[0], size=22, fill=INK, bold=False))
            o.append(ctext(bx + bw / 2, by + 268, s_lns[1], size=22, fill=SLATE, bold=False))

    # Interconnect links between Core <-> Cache <-> DRAM
    o.append(line(500, 284, 508, 284, color=NAVY, sw=2.6))
    o.append(line(684, 284, 692, 284, color=TEAL, sw=2.6))

    # Bottom caption pill inside Software Architecture Model
    o.append(
        box(
            mx + 12,
            448,
            mw - 24,
            48,
            "Resize & Sweep 100+ Configs in Software",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.0,
            size=23,
            tc=DTEAL,
            rx=8,
        )
    )

    # 2. Red Dashed Gate: Write RTL (x = 892 .. 968, center = 930)
    gx_c = 930
    o.append(line(gx_c, 22, gx_c, 198, color=CRIMSON, sw=3.2, dash="8 6"))
    o.append(line(gx_c, 286, gx_c, 514, color=CRIMSON, sw=3.2, dash="8 6"))
    o.append(
        box(
            895,
            202,
            70,
            80,
            "Write\nRTL",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.4,
            size=23,
            tc=CRIMSON,
            rx=8,
        )
    )
    o.append(line(894, 344, 964, 344, color=SLATE, sw=3.2, head="end"))

    # 3. Right Slate Box: 2-5. Post-RTL Implementation (Architecture Frozen)
    # x = 968 .. 1574 (w = 606), y = 14 .. 522 (h = 508)
    rx, ry, rw, rh = 968, 14, 606, 508
    o.append(rect(rx, ry, rw, rh, fill=GREY2, stroke=BORDER, sw=2.2, rx=12))
    o.append(
        hdr_band(
            rx,
            ry,
            rw,
            "2\u20135. Post-RTL Implementation (Architecture Frozen)",
            fill=GREY,
            tc=SLATE,
            accent=SLATE,
            size=23,
            h=48,
        )
    )

    # Spacious 2x2 sequential hardware pipeline inside Right Slate Box:
    post_cards = [
        (984, 78, "2. Circuit RTL", "Verilog Logic", "kHz Signals", MUTED, False),
        (1286, 78, "3. FPGA Emul.", "Gate Arrays", "Weeks to Map", MUTED, False),
        (984, 310, "4. Layout", "Place & Route", "Chip Masks", MUTED, False),
        (1286, 310, "5. Silicon Die", "Fixed Chip", "Cannot Resize", CRIMSON, True),
    ]
    for sx, sy, st_hdr, mid_lbl, bot_lbl, bot_col, is_end in post_cards:
        sw_c, sh_c = 272, 192
        o.append(
            rect(
                sx,
                sy,
                sw_c,
                sh_c,
                fill=WHITE,
                stroke=CRIMSON if is_end else BORDER,
                sw=2.2 if is_end else 1.8,
                rx=10,
            )
        )
        o.append(ctext(sx + sw_c / 2, sy + 30, st_hdr, size=24, fill=CRIMSON if is_end else SLATE, bold=True))
        o.append(
            box(
                sx + 16,
                sy + 56,
                sw_c - 32,
                76,
                mid_lbl,
                fill=SOFT_RED if is_end else GREY2,
                stroke=CRIMSON if is_end else BORDER,
                size=24,
                tc=DRED if is_end else SLATE,
                bold=is_end,
                rx=6,
            )
        )
        o.append(ctext(sx + sw_c / 2, sy + 162, bot_lbl, size=23, fill=bot_col, bold=is_end))

    # Stage 2 -> Stage 3 -> Stage 4 -> Stage 5 arrows
    o.append(line(1258, 174, 1284, 174, color=SLATE, sw=2.8, head="end"))
    o.append(path("M 1422,270 L 1422,290 L 1120,290 L 1120,308", color=SLATE, sw=2.6, head="end"))
    o.append(line(1258, 406, 1284, 406, color=CRIMSON, sw=2.8, head="end"))

    # ------------------------------------------------------------------
    # BOTTOM ~28% OF CANVAS (y = 538 .. 768, h = 230): Visual Contrast Strip
    # ------------------------------------------------------------------
    by0, bh0 = 538, 230

    # Left Bottom Card: Software Pre-RTL DSE (x = 14 .. 784, w = 770)
    o.append(rect(14, by0, 770, bh0, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            14,
            by0,
            770,
            "Software Pre-RTL DSE (Design-Space Exploration)",
            fill=SOFT_TEAL,
            tc=DTEAL,
            accent=TEAL,
            size=24,
            h=46,
        )
    )

    # Left-to-right causal flow: 3 Config Knobs -> Minutes-Hours / Sweep
    knob_specs = [
        (30, 134, "Cache\nSizes", SOFT_BLUE, NAVY, NAVY),
        (170, 138, "Memory\nQueues", SOFT_TEAL, TEAL, DTEAL),
        (314, 144, "Core\nSchedulers", SOFT_AMBER, ORANGE, DORANGE),
    ]
    for kx, kw_k, klbl, kbg, kst, ktc in knob_specs:
        o.append(box(kx, 598, kw_k, 92, klbl, fill=kbg, stroke=kst, size=22, tc=ktc, rx=8))

    o.append(line(462, 644, 488, 644, color=TEAL, sw=3.4, head="end"))
    o.append(
        box(
            492,
            598,
            276,
            92,
            "Minutes\u2013Hours / Sweep",
            sub="100+ Hardware Configs",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=22,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=8,
        )
    )

    o.append(
        box(
            30,
            702,
            738,
            52,
            "Edit Cache Sizes, Memory Queues & Core Schedulers in 1 File",
            fill=WHITE,
            stroke=TEAL,
            sw=2.0,
            size=22,
            tc=DTEAL,
            rx=8,
        )
    )

    # Right Bottom Card: Why Speed & Accuracy Both Matter (x = 804 .. 1574, w = 770)
    o.append(rect(804, by0, 770, bh0, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            804,
            by0,
            770,
            "Why Speed & Accuracy Both Matter",
            fill=SOFT_RED,
            tc=CRIMSON,
            accent=CRIMSON,
            size=24,
            h=46,
        )
    )

    # Row 1: Speed failure
    o.append(
        box(
            820,
            598,
            396,
            72,
            "Too Slow (Weeks / Sweep)",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            sw=2.2,
            size=24,
            tc=DORANGE,
            rx=8,
        )
    )
    o.append(line(1220, 634, 1254, 634, color=CRIMSON, sw=3.2, head="end"))
    o.append(
        box(
            1258,
            598,
            300,
            72,
            "Miss Design Window",
            fill=PALE_RED,
            stroke=CRIMSON,
            sw=2.2,
            size=24,
            tc=CRIMSON,
            rx=8,
        )
    )

    # Row 2: Accuracy failure
    o.append(
        box(
            820,
            682,
            396,
            72,
            "Wrong Cache Sizing (4\u20138\u00d7 Error)",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.2,
            size=23,
            tc=CRIMSON,
            rx=8,
        )
    )
    o.append(line(1220, 718, 1254, 718, color=CRIMSON, sw=3.2, head="end"))
    o.append(
        box(
            1258,
            682,
            300,
            72,
            "Freeze Wrong Silicon",
            fill=PALE_RED,
            stroke=DRED,
            sw=2.2,
            size=24,
            tc=DRED,
            rx=8,
        )
    )

    emit_pdf("v5_ov_pre_rtl_scope", "".join(o))


# ==============================================================================
# FIGURE 2: v5_gpu_pareto_standalone.pdf
# ==============================================================================
def build_v5_gpu_pareto_standalone() -> None:
    global _ACTIVE_TEXTS
    _ACTIVE_TEXTS = []

    spd_all = json.loads(read_paper_text(DATA_DIR / "speed_comparison_summary.json"))
    gm = spd_all["geomean"]
    cw = spd_all["cohort_workloads"]
    ours_kips = float(gm["ours_replay_kips"])
    as84_kips = float(gm["accelsim_84sm_kips"])
    m25_kips = float(gm["micro25_kips"])
    ours_rng = (
        min(float(v["ours_replay_kips"]) for v in cw.values()),
        max(float(v["ours_replay_kips"]) for v in cw.values()),
    )
    as_rng = (12.5, max(float(v["accelsim_84sm_kips"]) for v in cw.values()))
    m25_rng = (
        min(float(v["micro25_kips"]) for v in cw.values()),
        max(float(v["micro25_kips"]) for v in cw.values()),
    )

    o: list[str] = []

    # ------------------------------------------------------------------
    # LEFT COLUMN (~36% width: x = 14 .. 582, w = 568, 100% un-faded)
    # ------------------------------------------------------------------
    lx, ly, lw_l, lh_top = 14, 14, 568, 476
    o.append(rect(lx, ly, lw_l, lh_top, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            lx,
            ly,
            lw_l,
            "Measured Idle Stall Share (3 Kernel Families)",
            fill=SOFT_RED,
            tc=CRIMSON,
            accent=CRIMSON,
            size=23,
            h=46,
        )
    )

    # Full-Corpus Summary Strip
    o.append(
        box(
            28,
            74,
            136,
            82,
            "Active\n19\u201322%",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.2,
            size=23,
            tc=DTEAL,
            rx=8,
        )
    )
    o.append(
        box(
            170,
            74,
            398,
            82,
            "78.5% SM86 / 80.7% SM120\nIdle Stalls",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.2,
            size=23,
            tc=CRIMSON,
            rx=8,
        )
    )

    # 3 Horizontal Stacked Active-vs-Stalled Bars (green = active, red = stalled)
    fams = [
        ("BF16 GEMM", 27.7, 72.3),
        ("BF16 RMSNorm", 16.3, 83.7),
        ("BF16 SiLU", 14.2, 85.8),
    ]
    for idx, (fname, act_p, stl_p) in enumerate(fams):
        fy = 172 + idx * 102
        fw_card, fh_card = 540, 90
        fx = 28
        o.append(rect(fx, fy, fw_card, fh_card, fill=WHITE, stroke=BORDER, sw=1.8, rx=8))
        o.append(text(fx + 14, fy + 30, fname, size=23, fill=NAVY, bold=True, anchor="start"))
        o.append(
            text(
                fx + fw_card - 14,
                fy + 30,
                f"{act_p:.1f}% active issue",
                size=22,
                fill=DTEAL,
                bold=True,
                anchor="end",
            )
        )
        bar_x, bar_y, bar_w, bar_h = fx + 14, fy + 44, fw_card - 28, 34
        w_act = bar_w * act_p / 100.0
        w_stl = bar_w - w_act
        o.append(rect(bar_x, bar_y, w_act, bar_h, fill=TEAL, stroke=DTEAL, sw=1.6, rx=0))
        o.append(rect(bar_x + w_act, bar_y, w_stl, bar_h, fill=PALE_RED, stroke=CRIMSON, sw=1.6, rx=0))
        o.append(
            ctext(
                bar_x + w_act + w_stl / 2,
                bar_y + bar_h / 2,
                f"{stl_p:.1f}% stalled",
                size=23,
                fill=CRIMSON,
                bold=True,
            )
        )

    # Bottom Card: Concise 3-Row Visual Taxonomy Badge
    by_tax, bh_tax = 504, 264
    o.append(rect(lx, by_tax, lw_l, bh_tax, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            lx,
            by_tax,
            lw_l,
            "Simulator Architecture Taxonomy",
            fill=SOFT_BLUE,
            tc=NAVY,
            accent=NAVY,
            size=23,
            h=46,
        )
    )

    tax_rows = [
        (562, "Cycle-Driven: 0.8\u201354 KIPS", SOFT_RED, CRIMSON, CRIMSON, "circle"),
        (628, "Closed / Sampled: NVArchSim / Photon", GREY2, SLATE, SLATE, "square"),
        (694, "GPUsim (Ours): Next-Event + HOTL", SOFT_TEAL, TEAL, DTEAL, "star"),
    ]
    for ry_t, rtxt, rbg, rst, rtc, rshape in tax_rows:
        o.append(rect(28, ry_t, 540, 56, fill=rbg, stroke=rst, sw=2.2 if rshape == "star" else 1.8, rx=8))
        mcx, mcy = 56, ry_t + 28
        if rshape == "circle":
            o.append(circle(mcx, mcy, 9, fill=CRIMSON, stroke=WHITE, sw=2.0))
        elif rshape == "square":
            o.append(rect(mcx - 8, mcy - 8, 16, 16, fill=SLATE, stroke=WHITE, sw=1.8, rx=2))
        else:
            o.append(poly(star_pts(mcx, mcy, 13, 5.8), fill=TEAL, stroke=NAVY, sw=1.8))
        o.append(ctext(78, mcy, rtxt, size=23, fill=rtc, bold=True, anchor="start"))

    # ------------------------------------------------------------------
    # RIGHT COLUMN (~62% width: x = 600 .. 1574, w = 974, 100% un-faded)
    # ------------------------------------------------------------------
    rx, ry, rw_r, rh_r = 600, 14, 974, 754
    o.append(rect(rx, ry, rw_r, rh_r, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            rx,
            ry,
            rw_r,
            "Simulator Speed vs. Mean IPC / Cycle Error (Higher & Right = Better)",
            fill=SOFT_BLUE,
            tc=NAVY,
            accent=NAVY,
            size=24,
            h=46,
        )
    )

    px0, py0, pw, ph = 720, 82, 824, 598
    o.append(rect(px0, py0, pw, ph, fill=WHITE, stroke="none", rx=4))

    def x_px(kips: float) -> float:
        lo, hi = math.log10(0.45), math.log10(3200.0)
        return px0 + (math.log10(kips) - lo) / (hi - lo) * pw

    def y_px(err_pct: float) -> float:
        return py0 + 24 + (err_pct / 96.0) * (ph - 36)

    # Shaded green target region (KIPS >= 210, err <= 14%)
    gx = x_px(210.0)
    gy = y_px(14.0)
    o.append(
        rect(
            gx,
            py0 + 4,
            px0 + pw - gx,
            gy - (py0 + 4),
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=1.8,
            rx=6,
            dash="6 4",
            fop=0.65,
        )
    )

    # Grid lines & ticks
    for xv, xlbl in ((1, "1"), (10, "10"), (100, "100"), (1000, "1,000")):
        xx = x_px(xv)
        o.append(line(xx, py0, xx, py0 + ph, color=GRID, sw=1.6))
        o.append(line(xx, py0 + ph, xx, py0 + ph + 8, color=SLATE, sw=2.2))
        o.append(text(xx, py0 + ph + 34, xlbl, size=23, fill=INK, bold=True))

    for yv in (0, 20, 40, 60, 80, 95):
        yy = y_px(yv)
        o.append(line(px0, yy, px0 + pw, yy, color=GRID, sw=1.6))
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 14, yy, f"{yv}%", size=23, fill=INK, bold=True, anchor="end"))

    o.append(line(px0, py0, px0, py0 + ph, color=SLATE, sw=2.5))
    o.append(line(px0, py0 + ph, px0 + pw, py0 + ph, color=SLATE, sw=2.5))
    o.append(ctext(px0 + pw / 2, 746, "Simulator Speed (KIPS, log scale)", size=24, fill=NAVY, bold=True))
    o.append(text(636, py0 + ph / 2, "Mean IPC / Cycle Error (%)", size=24, fill=NAVY, bold=True, rot=-90))

    def draw_pt(xv, xlo, xhi, yv, ylo, yhi, col, shape="circle"):
        cx, cy = x_px(xv), y_px(yv)
        o.append(line(x_px(xlo), cy, x_px(xhi), cy, color=col, sw=2.8))
        if yhi > ylo:
            o.append(line(cx, y_px(ylo), cx, y_px(yhi), color=col, sw=2.8))
        if shape == "circle":
            o.append(circle(cx, cy, 9.5, fill=col, stroke=WHITE, sw=2.2))
        elif shape == "square":
            o.append(rect(cx - 8.5, cy - 8.5, 17, 17, fill=col, stroke=WHITE, sw=2.0, rx=2))
        elif shape == "tri":
            o.append(poly([(cx, cy - 11), (cx - 10, cy + 8), (cx + 10, cy + 8)], fill=col, stroke=WHITE, sw=2.0))
        elif shape == "diamond":
            o.append(
                poly(
                    [(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)],
                    fill=col,
                    stroke=WHITE,
                    sw=2.0,
                )
            )
        elif shape == "star":
            o.append(poly(star_pts(cx, cy, 17, 7.5), fill=TEAL, stroke=NAVY, sw=2.2))
        return cx, cy

    # 1. GPGPU-Sim [Cycle] (x_px(1.55) = 835 -> keep Accel-Sim right of 850!)
    c1x, c1y = draw_pt(1.55, 0.8, 3.0, 64.5, 35.0, 94.0, CRIMSON, "circle")
    o.append(line(c1x + 11, c1y + 6, 882, 560, color=CRIMSON, sw=2.2))
    o.append(
        box(
            884,
            524,
            326,
            72,
            "GPGPU-Sim [Cycle]",
            sub="0.8\u20133 KIPS, 35\u201394%",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=23,
            subsize=22,
            tc=CRIMSON,
            subc=INK,
            rx=7,
        )
    )

    # 2. Accel-Sim [Cycle] (placed at x = 852..1142, cleanly right of c1x=835 and left of c2x=1169!)
    c2x, c2y = draw_pt(as84_kips, as_rng[0], as_rng[1], 38.0, 15.0, 61.0, ORANGE, "square")
    o.append(line(c2x - 10, c2y + 8, 1142, 412, color=ORANGE, sw=2.2))
    o.append(
        box(
            852,
            378,
            290,
            72,
            "Accel-Sim [Cycle]",
            sub="12.5\u201354 KIPS, 15\u201361%",
            fill=SOFT_AMBER,
            stroke=ORANGE,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
            rx=7,
        )
    )

    # 3. MICRO '25 [Cycle]
    c3x, c3y = draw_pt(m25_kips, m25_rng[0], m25_rng[1], 20.4, 13.4, 20.4, CRIMSON, "tri")
    o.append(line(c3x - 10, c3y + 4, 1006, 266, color=CRIMSON, sw=2.2))
    o.append(
        box(
            738,
            230,
            268,
            72,
            "MICRO '25 [Cycle]",
            sub="25.9 KIPS, 20.4%",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=23,
            subsize=22,
            tc=CRIMSON,
            subc=INK,
            rx=7,
        )
    )

    # 4. MGPUSim [Event-Tick]
    c4x, c4y = draw_pt(49.16, 27.0, 89.5, 10.05, 8.1, 12.0, BLUE, "diamond")
    o.append(line(c4x - 12, c4y, 1044, 136, color=BLUE, sw=2.2))
    o.append(
        box(
            738,
            100,
            306,
            72,
            "MGPUSim [Event-Tick]",
            sub="27\u201390 KIPS, 8\u201312%",
            fill=SOFT_BLUE,
            stroke=BLUE,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=INK,
            rx=7,
        )
    )

    # 5. NVArchSim [Cycle] (leader drops cleanly through open corridor x=1212 between c2x=1169 and GPUsim box x=1246!)
    c5x, c5y = draw_pt(86.6, 30.0, 250.0, 17.0, 14.0, 20.0, MUTED, "square")
    o.append(line(c5x, c5y + 18, 1222, 392, color=MUTED, sw=2.2))
    o.append(
        box(
            1196,
            394,
            304,
            72,
            "NVArchSim [Cycle]",
            sub="30\u2013250 KIPS, ~17%",
            fill=GREY2,
            stroke=SLATE,
            size=23,
            subsize=22,
            tc=SLATE,
            subc=INK,
            rx=7,
        )
    )

    # 6. GPUsim (Ours) Star Highlight
    cox, coy = draw_pt(ours_kips, ours_rng[0], ours_rng[1], 9.36, 6.70, 12.43, TEAL, "star")
    o.append(line(cox, coy + 18, 1402, 214, color=TEAL, sw=3.0, head="start"))
    o.append(
        box(
            1244,
            216,
            294,
            108,
            "GPUsim: 552.6 KIPS",
            sub="315\u2013556K (625 Wklds)\n6.7\u20139.9% IPC (21.3\u00d7)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=8,
        )
    )

    emit_pdf("v5_gpu_pareto_standalone", "".join(o))


# ==============================================================================
# FIGURE 3: v5_tabrd_mem_system.pdf
# ==============================================================================
def build_v5_tabrd_mem_system() -> None:
    global _ACTIVE_TEXTS
    _ACTIVE_TEXTS = []
    o: list[str] = []

    # ------------------------------------------------------------------
    # TOP COMPACT HANDOFF RIBBON + WHY SYNTHESIZE STRIP (y = 10 .. 252, h = 242)
    # ------------------------------------------------------------------
    tx, ty, tw_c, th_c = 16, 10, 1556, 242
    o.append(rect(tx, ty, tw_c, th_c, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            tx,
            ty,
            tw_c,
            "1. Compact 10\u00d7 Memory Trace Synthesis for Fast Multi-Config Sweeps",
            fill=SOFT_BLUE,
            tc=NAVY,
            accent=NAVY,
            size=24,
            h=42,
        )
    )

    # Row A: Unified Trace Synthesis Ribbon (x = 30 .. 1558, y = 62 .. 150, h = 88)
    o.append(
        box(
            30,
            62,
            418,
            88,
            "Full 10M Reference Trace (Intel Pin)",
            sub="(IC, Op, Addr, Size, PC)",
            fill=WHITE,
            stroke=NAVY,
            sw=2.2,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=SLATE,
            rx=9,
        )
    )
    o.append(line(450, 106, 480, 106, color=TEAL, sw=3.6, head="end"))
    o.append(
        box(
            482,
            62,
            336,
            88,
            "Tab-RD Synthesizer",
            sub="GPT-2 + 64-Slot Stack",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=24,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=9,
        )
    )

    # Clean green compression arrow + badge ("10x Compress")
    o.append(box(826, 62, 166, 38, "10\u00d7 Compress", fill=PALE_TEAL, stroke=TEAL, sw=2.0, size=22, tc=DTEAL, rx=8, pad=4))
    o.append(line(820, 122, 996, 122, color=TEAL, sw=4.2, head="end"))

    o.append(
        box(
            1000,
            62,
            558,
            88,
            "1M Synthetic Packet Stream (tick, R/W, Addr, Size)",
            sub="10\u00d7 Shorter  \u00b7  Replay Across 96+ gem5 Configs",
            fill=WHITE,
            stroke=TEAL,
            sw=2.6,
            size=22,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=9,
        )
    )

    # Row B: Compact Visual "Why Synthesize 10M -> 1M?" Contrast Strip (y = 160 .. 242, h = 82)
    o.append(
        box(
            30,
            160,
            234,
            82,
            "Why Synthesize\n10M \u2192 1M?",
            fill=SOFT_BLUE,
            stroke=NAVY,
            sw=2.2,
            size=22,
            tc=NAVY,
            rx=8,
        )
    )
    o.append(line(266, 201, 284, 201, color=NAVY, sw=2.8, head="end"))
    o.append(
        box(
            288,
            160,
            308,
            82,
            "\u2717 First 10%:",
            sub="Startup Only",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.0,
            size=22,
            subsize=22,
            tc=DRED,
            subc=CRIMSON,
            subbold=True,
            rx=8,
        )
    )
    o.append(
        box(
            606,
            160,
            494,
            82,
            "\u2717 1-in-10 Subsample:",
            sub="Breaks 64B Reuse & Drains Queues",
            fill=SOFT_RED,
            stroke=CRIMSON,
            sw=2.0,
            size=22,
            subsize=22,
            tc=DRED,
            subc=CRIMSON,
            subbold=True,
            rx=8,
        )
    )
    o.append(
        box(
            1110,
            160,
            448,
            82,
            "\u2713 Tab-RD:",
            sub="Whole-Trace Reuse + Burst Pacing",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.6,
            size=22,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=8,
        )
    )

    # ------------------------------------------------------------------
    # MAIN ARCHITECTURAL BLOCK DIAGRAM (~65% height: y = 264 .. 770, h = 506)
    # ------------------------------------------------------------------
    o_top = list(o)
    o = []
    bx0, by0, bw0, bh0 = 16, 264, 1556, 506
    o.append(rect(bx0, by0, bw0, bh0, fill=CARD, stroke=CARD_EDGE, sw=2.2, rx=12))
    o.append(
        hdr_band(
            bx0,
            by0,
            bw0,
            "2. Unmodified gem5 Memory-Hierarchy DSE Pipeline & Evaluated Metrics",
            fill=SOFT_TEAL,
            tc=DTEAL,
            accent=TEAL,
            size=24,
            h=44,
        )
    )

    hy, hh = 320, 330  # bottom = 650 -> clean 28px vertical channel above Metrics (y = 678)

    # Block 1: TrafficGen / TraceCPU (x = 30 .. 218, w = 188)
    o.append(rect(30, hy, 188, hh, fill=SOFT_TEAL, stroke=TEAL, sw=2.5, rx=10))
    o.append(ctext(124, hy + 28, "TrafficGen /", size=24, fill=DTEAL, bold=True))
    o.append(ctext(124, hy + 56, "TraceCPU", size=24, fill=DTEAL, bold=True))
    o.append(ctext(124, hy + 90, "Injects Packet:", size=22, fill=INK, bold=True))
    pkt_fields = ["tick = t", "R / W Op", "Byte Addr", "Size (1..8B)"]
    for pi, plbl in enumerate(pkt_fields):
        o.append(
            box(
                44,
                hy + 112 + pi * 51,
                160,
                42,
                plbl,
                fill=WHITE,
                stroke=TEAL,
                sw=1.8,
                size=22,
                tc=NAVY if pi == 2 else SLATE,
                rx=6,
            )
        )

    o.append(line(218, hy + hh / 2, 242, hy + hh / 2, color=TEAL, sw=3.6, head="end"))

    # Block 2: Non-Blocking L1D (128B-16KB Sweep, 2-Way LRU) (x = 244 .. 734, w = 490)
    l1x, l1w = 244, 490
    o.append(rect(l1x, hy, l1w, hh, fill=SOFT_BLUE, stroke=NAVY, sw=2.6, rx=10))
    o.append(ctext(l1x + l1w / 2, hy + 26, "Non-Blocking L1D (128B\u201316KB Sweep)", size=23, fill=NAVY, bold=True))
    o.append(ctext(l1x + l1w / 2, hy + 52, "2-Way Set-Associative LRU", size=22, fill=SLATE, bold=True))

    # Left inside L1D: 2-Way Tag & 64B Data + Hit (~2 cyc)
    o.append(
        box(
            l1x + 14,
            hy + 70,
            174,
            134,
            "2-Way Tag\n& 64B Data",
            sub="Way 0 | Way 1\nLRU Set",
            fill=WHITE,
            stroke=NAVY,
            sw=2.2,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=SLATE,
            rx=8,
        )
    )
    o.append(line(l1x + 101, hy + 204, l1x + 101, hy + 230, color=TEAL, sw=3.0, head="end"))
    o.append(
        box(
            l1x + 14,
            hy + 232,
            174,
            84,
            "Hit (~2 cyc)",
            sub="Fast Return",
            fill=PALE_TEAL,
            stroke=TEAL,
            sw=2.3,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=DTEAL,
            subbold=True,
            rx=8,
        )
    )

    # Right inside L1D: Miss -> 4 MSHRs + 8-Slot Write Buffer
    o.append(line(l1x + 188, hy + 120, l1x + 216, hy + 120, color=ORANGE, sw=3.2, head="end"))
    mshr_x, mshr_y, mshr_w, mshr_h = l1x + 218, hy + 70, 258, 120
    o.append(rect(mshr_x, mshr_y, mshr_w, mshr_h, fill=PALE_AMBER, stroke=ORANGE, sw=2.3, rx=8))
    o.append(
        inline_arrow_pair(
            mshr_x + mshr_w / 2,
            mshr_y + 30,
            "Miss",
            "4 MSHRs",
            size=23,
            tc=DORANGE,
            arrow_col=DORANGE,
            bold=True,
            arrow_len=24,
            max_w=mshr_w,
        )
    )
    o.append(ctext(mshr_x + mshr_w / 2, mshr_y + 68, "4 In-Flight 64B", size=22, fill=INK, bold=True))
    o.append(ctext(mshr_x + mshr_w / 2, mshr_y + 96, "Line Fills", size=22, fill=INK, bold=True))

    o.append(
        path(
            f"M {l1x + 188},{hy + 174} L {l1x + 202},{hy + 174} "
            f"L {l1x + 202},{hy + 260} L {l1x + 216},{hy + 260}",
            color=SLATE,
            sw=2.6,
            head="end",
        )
    )
    o.append(
        box(
            l1x + 218,
            hy + 204,
            258,
            112,
            "8-Slot Write Buffer",
            sub="Drains dirty\nevictions",
            fill=WHITE,
            stroke=NAVY,
            sw=2.2,
            size=23,
            subsize=22,
            tc=NAVY,
            subc=SLATE,
            rx=8,
        )
    )

    o.append(line(734, hy + hh / 2, 758, hy + hh / 2, color=NAVY, sw=3.4, head="end"))

    # Block 3: L2 Crossbar (Switch) (x = 760 .. 892, w = 132)
    xbx, xbw = 760, 132
    o.append(rect(xbx, hy, xbw, hh, fill=GREY2, stroke=NAVY, sw=2.3, rx=10))
    o.append(ctext(xbx + xbw / 2, hy + 30, "L2", size=23, fill=NAVY, bold=True))
    o.append(ctext(xbx + xbw / 2, hy + 58, "Crossbar", size=23, fill=NAVY, bold=True))
    for gx_sw in (xbx + 32, xbx + 66, xbx + 100):
        o.append(line(gx_sw, hy + 88, gx_sw, hy + 264, color=NAVY, sw=2.4))
    for gy_sw in (hy + 118, hy + 176, hy + 234):
        o.append(line(xbx + 18, gy_sw, xbx + xbw - 18, gy_sw, color=BLUE, sw=2.4))
    for gx_sw, gy_sw in ((xbx + 32, hy + 118), (xbx + 66, hy + 176), (xbx + 100, hy + 234), (xbx + 32, hy + 234)):
        o.append(circle(gx_sw, gy_sw, 5.5, fill=TEAL, stroke=WHITE, sw=1.4))
    o.append(ctext(xbx + xbw / 2, hy + 300, "Switch", size=23, fill=SLATE, bold=True))

    o.append(line(892, hy + hh / 2, 916, hy + hh / 2, color=NAVY, sw=3.4, head="end"))

    # Block 4: Unified L2 (256 KB) (x = 918 .. 1122, w = 204)
    l2x, l2w = 918, 204
    o.append(rect(l2x, hy, l2w, hh, fill=SOFT_BLUE, stroke=NAVY, sw=2.4, rx=10))
    o.append(ctext(l2x + l2w / 2, hy + 28, "Unified L2", size=24, fill=NAVY, bold=True))
    o.append(ctext(l2x + l2w / 2, hy + 56, "(256 KB)", size=23, fill=NAVY, bold=True))
    o.append(
        box(
            l2x + 14,
            hy + 80,
            l2w - 28,
            72,
            "8-Way LRU",
            sub="Tag + 64B Data",
            fill=WHITE,
            stroke=NAVY,
            size=23,
            subsize=22,
            tc=NAVY,
            rx=7,
        )
    )
    o.append(
        box(
            l2x + 14,
            hy + 162,
            l2w - 28,
            72,
            "20 MSHRs",
            sub="Non-blocking",
            fill=PALE_AMBER,
            stroke=ORANGE,
            size=23,
            subsize=22,
            tc=DORANGE,
            rx=7,
        )
    )
    o.append(
        box(
            l2x + 14,
            hy + 244,
            l2w - 28,
            72,
            "8 Write Bufs",
            sub="Dirty writeback",
            fill=WHITE,
            stroke=SLATE,
            size=23,
            subsize=22,
            tc=INK,
            rx=7,
        )
    )

    o.append(line(1122, hy + hh / 2, 1146, hy + hh / 2, color=NAVY, sw=3.4, head="end"))

    # Block 5: DRAMCtrl (x = 1148 .. 1348, w = 200)
    dcx, dcw = 1148, 200
    o.append(rect(dcx, hy, dcw, hh, fill=GREY2, stroke=NAVY, sw=2.4, rx=10))
    o.append(ctext(dcx + dcw / 2, hy + 34, "DRAMCtrl", size=24, fill=NAVY, bold=True))
    o.append(box(dcx + 14, hy + 72, dcw - 28, 70, "Read Q: 32", fill=PALE_AMBER, stroke=ORANGE, size=23, tc=DORANGE, rx=7))
    o.append(box(dcx + 14, hy + 154, dcw - 28, 70, "Write Q: 64", fill=WHITE, stroke=SLATE, size=23, tc=INK, rx=7))
    o.append(
        box(
            dcx + 14,
            hy + 236,
            dcw - 28,
            80,
            "Open-Row\nFirst",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=23,
            tc=DTEAL,
            rx=7,
        )
    )

    o.append(line(1348, hy + hh / 2, 1372, hy + hh / 2, color=NAVY, sw=3.4, head="end"))

    # Block 6: DDR3-1600 (8 Banks & Row Buffers) (x = 1374 .. 1558, w = 184)
    drx, drw = 1374, 184
    o.append(rect(drx, hy, drw, hh, fill=SOFT_BLUE, stroke=NAVY, sw=2.4, rx=10))
    o.append(ctext(drx + drw / 2, hy + 28, "DDR3-1600", size=24, fill=NAVY, bold=True))
    o.append(ctext(drx + drw / 2, hy + 58, "8 Banks", size=23, fill=INK, bold=True))
    for bi in range(8):
        bkx = drx + 14 + bi * 19.8
        o.append(rect(bkx, hy + 82, 16, 130, fill=WHITE, stroke=NAVY, sw=1.6, rx=2))
        o.append(rect(bkx, hy + 220, 16, 46, fill=PALE_TEAL, stroke=TEAL, sw=1.6, rx=2))
    o.append(ctext(drx + drw / 2, hy + 300, "Row Buffers", size=23, fill=DTEAL, bold=True))

    # ------------------------------------------------------------------
    # BOTTOM READOUT STRIP: 2 Evaluated DSE Metrics (y = 678 .. 758, h = 80)
    # ------------------------------------------------------------------
    # Clean orthogonal tap arrows across 28px channel (y = 650 .. 678)
    o.append(line(489, hy + hh, 489, 676, color=AMBER, sw=2.8, head="end"))
    o.append(
        path(
            f"M {l2x + l2w / 2:.1f},{hy + hh} L {l2x + l2w / 2:.1f},662 L 788,662 L 788,676",
            color=AMBER,
            sw=2.6,
            head="end",
        )
    )

    o.append(
        box(
            30,
            678,
            828,
            80,
            "Evaluated Metric (1): L1 / L2 Miss Ratio",
            sub="Across 2\u2013256 L1 lines (128B\u201316KB, ~4 KB trace working set)",
            fill=PALE_AMBER,
            stroke=AMBER,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DORANGE,
            subc=INK,
            subbold=True,
            rx=9,
        )
    )

    o.append(line(dcx + dcw / 2, hy + hh, dcx + dcw / 2, 676, color=TEAL, sw=2.8, head="end"))
    o.append(line(drx + drw / 2, hy + hh, drx + drw / 2, 676, color=TEAL, sw=2.8, head="end"))
    o.append(
        box(
            876,
            678,
            682,
            80,
            "Evaluated Metric (2): Avg. Read Latency (\u03bcs)",
            sub="End-to-end MSHR, L2 crossbar & DDR3 row-buffer queuing",
            fill=SOFT_TEAL,
            stroke=TEAL,
            sw=2.4,
            size=23,
            subsize=22,
            tc=DTEAL,
            subc=INK,
            subbold=True,
            rx=9,
        )
    )

    o_bot = list(o)
    emit_pdf("v5_tabrd_mem_system_step1", f"<g>{''.join(o_top)}</g>")
    emit_pdf("v5_tabrd_mem_system_step2", f"<g opacity=\"0.34\">{''.join(o_top)}</g><g>{''.join(o_bot)}</g>")
    emit_pdf("v5_tabrd_mem_system", "".join(o_top) + "".join(o_bot))


def main() -> None:
    print("Building V5.1 standalone scope/pareto/mem-system figures...")
    build_v5_ov_pre_rtl_scope()
    build_v5_gpu_pareto_standalone()
    build_v5_tabrd_mem_system()
    if WARNINGS:
        print("\n[QA WARNINGS DETECTED]:")
        for w in WARNINGS:
            print(f"  - {w}")
        sys.exit(1)
    print("\nAll 3 V5.1 PDFs built with 0 warnings, Pages=1, Type3=0.")


if __name__ == "__main__":
    main()
