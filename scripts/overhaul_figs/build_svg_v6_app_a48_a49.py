#!/usr/bin/env python3
"""Generate crisp vector diagrams for Appendix Q&A A-48 and A-49 (0 Type-3 fonts)."""

from __future__ import annotations

import html
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

W, H = 760, 570
FONT = "Liberation Sans, Arial, sans-serif"

NAVY = "#003366"
BLUE = "#0284C7"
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
SOFT_BLUE = "#EFF6FF"
PALE_BLUE = "#DBEAFE"
SOFT_TEAL = "#ECFDF5"
PALE_TEAL = "#D1FAE5"
SOFT_AMBER = "#FFF7ED"
PALE_AMBER = "#FEF3C7"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
WHITE = "#FFFFFF"


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def svg_open() -> str:
    markers = []
    for col in (NAVY, BLUE, TEAL, ORANGE, CRIMSON, SLATE):
        cid = col[1:]
        markers.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.5" refY="5" '
            f'markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">'
            f'<path d="M0,1.2 L9,5 L0,8.8 z" fill="{col}"/></marker>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        f"<defs>{''.join(markers)}</defs>\n"
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{WHITE}"/>\n'
    )


def rect(x: float, y: float, w: float, h: float, fill: str, stroke: str = BORDER, sw: float = 2.0, rx: float = 8.0) -> str:
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{fill}"{st}/>'


def line(x1: float, y1: float, x2: float, y2: float, color: str = SLATE, sw: float = 2.4, dash: str | None = None, head: str | None = None) -> str:
    da = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#ah{color[1:]})"' if head == "end" else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{da}{mk}/>'


def text(x: float, y: float, s: str, size: int = 20, fill: str = INK, bold: bool = False, anchor: str = "middle") -> str:
    wt = ' font-weight="bold"' if bold else ""
    return f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}"{wt} fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>'


def ctext(cx: float, cy: float, s: str, size: int = 20, fill: str = INK, bold: bool = False) -> str:
    return text(cx, cy + 0.35 * size, s, size=size, fill=fill, bold=bold, anchor="middle")


def emit(stem: str, body: str) -> None:
    svg_p = SVG_DIR / f"{stem}.svg"
    pdf_p = PDF_DIR / f"{stem}.pdf"
    png_p = PNG_DIR / stem
    svg_p.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_p), str(svg_p)], check=True)
    subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_p), str(png_p)], check=True)
    fonts = subprocess.run(["pdffonts", str(pdf_p)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    assert type3 == 0, f"Type 3 font in {pdf_p}"
    print(f"Built {pdf_p.name} (Type3=0)")


def build_a48() -> None:
    o: list[str] = []
    # Zone 1: Physical Floor (y=10..176)
    o.append(rect(12, 10, 736, 166, SOFT_BLUE, NAVY, 2.0, 10))
    o.append(text(28, 38, "1. Physical Lower-Bound Floor L_L2_hit (Locked Clocks)", 21, NAVY, True, "start"))
    nodes = [
        (28, 56, 128, 58, "SM L1 Miss", "t_req", WHITE, NAVY),
        (184, 56, 152, 58, "Req Crossbar", "SM \u2192 L2", PALE_BLUE, BLUE),
        (364, 56, 164, 58, "24\u201348 L2 Slices", "XOR-Hashed", SOFT_TEAL, TEAL),
        (556, 56, 176, 58, "Fill Crossbar", "\u2265 t_req + L_L2", PALE_TEAL, DTEAL),
    ]
    for nx, ny, nw, nh, t1, t2, bg, ec in nodes:
        o.append(rect(nx, ny, nw, nh, bg, ec, 2.0, 7))
        o.append(ctext(nx + nw / 2, ny + 21, t1, 18, INK, True))
        o.append(ctext(nx + nw / 2, ny + 43, t2, 17, SLATE, False))
    o.append(line(156, 85, 182, 85, NAVY, 2.6, head="end"))
    o.append(line(336, 85, 362, 85, BLUE, 2.6, head="end"))
    o.append(line(528, 85, 554, 85, TEAL, 2.6, head="end"))
    o.append(rect(28, 126, 338, 38, WHITE, NAVY, 1.8, 6))
    o.append(ctext(197, 145, "SM86 (3090 Ti): 210c Floor", 18, NAVY, True))
    o.append(rect(380, 126, 352, 38, WHITE, TEAL, 1.8, 6))
    o.append(ctext(556, 145, "SM120 (5090): 160c GPC (<260c Die)", 18, DTEAL, True))

    # Zone 2: Dynamic Per-Workload Arrival Equation & Bars (y=190..446)
    o.append(rect(12, 190, 736, 256, CARD, BORDER, 2.0, 10))
    o.append(text(28, 218, "2. Dynamic Workload Fill Latency in Global Heap Q (Eq. 5.3)", 21, DTEAL, True, "start"))
    o.append(rect(28, 230, 704, 42, SOFT_TEAL, TEAL, 2.0, 7))
    o.append(ctext(380, 251, "t_fill(r) = max( t_req + L_L2_hit ,  t_MSHR_ready ,  t_bw_ready )", 20, DTEAL, True))

    # Timeline axis & 3 dynamic bars
    x0 = 216
    xf = x0 + 130
    o.append(line(xf, 282, xf, 425, NAVY, 2.2, dash="5,4"))
    o.append(line(x0, 284, x0, 425, SLATE, 2.0))
    o.append(text(xf, 441, "Floor (160c / 210c)", 16, NAVY, True))

    bars = [
        (290, "Unloaded L2 Hit", 130, PALE_TEAL, TEAL, "160c / 210c", DTEAL),
        (336, "In-Flight MSHR", 285, PALE_AMBER, ORANGE, "210c\u2013646c (merge)", DORANGE),
        (382, "GDDR Burst Queue", 410, PALE_RED, CRIMSON, "466c\u2013820c+ (FIFO \u0394_ser)", DRED),
    ]
    for by, lbl, bw, bg, ec, rtxt, tc in bars:
        o.append(text(x0 - 10, by + 22, lbl, 18, INK, True, "end"))
        o.append(rect(x0, by, bw, 34, bg, ec, 2.0, 5))
        o.append(ctext(x0 + bw / 2, by + 17, rtxt, 17, tc, True))

    # Zone 3: Why NUCA Crossbar Jitter Averages Out (y=458..558)
    o.append(rect(12, 458, 736, 100, SOFT_AMBER, ORANGE, 2.0, 10))
    o.append(text(28, 486, "3. Why Hop Jitter Averages Out Without Flit Stepping", 20, DORANGE, True, "start"))
    o.append(text(28, 516, "\u2022 XOR slice hashing + multi-sector DEPBAR.LE waits average local vs. remote hops", 18, INK, False, "start"))
    o.append(text(28, 542, "\u2022 Buys 160\u2013210c lookahead (>20\u00d7 speedup, +1.37% sync) at <10% IPC Mean APE", 18, DTEAL, True, "start"))

    emit("v6_app_a48_l2_floor", "".join(o))


def build_a49() -> None:
    o: list[str] = []
    # Card 1: Ground Truth #1 — Real Silicon NCU Hardware Counters (y=10..286)
    o.append(rect(12, 10, 736, 274, SOFT_TEAL, TEAL, 2.2, 10))
    o.append(rect(12, 10, 736, 44, PALE_TEAL, TEAL, 2.0, 10))
    o.append(ctext(380, 32, "Ground Truth 1: Held-Out Silicon NCU Counters (Fixed 128 KB L1)", 20, DTEAL, True))

    o.append(text(28, 78, "Slide 31 (44.5% \u2192 1.5%) Compares Directly Against RTX 5090 NCU Silicon:", 19, NAVY, True, "start"))

    # Visual bar comparison: Whole-Line MSHR vs 4-Bit Sector MSHR vs NCU
    rows = [
        (96, "Global L1 Lookup Hit", "44.50% APE", 430, "1.50% APE (0.00% P50)", 26),
        (156, "Global L1 Lookup Miss", "6.09% APE", 96, "0.19% APE (0.00% P50)", 14),
        (216, "Unified L1 Hit Rate", "60.72% APE", 510, "1.70% APE (0.42% P50)", 28),
    ]
    for ry, metric, bad_lbl, bad_w, good_lbl, good_w in rows:
        o.append(text(28, ry + 18, metric, 18, INK, True, "start"))
        xb = 248
        # Bad bar (CPU Line / Naive)
        bw_vis = min(225, bad_w // 2)
        o.append(rect(xb, ry, bw_vis, 22, PALE_RED, CRIMSON, 1.8, 4))
        o.append(text(xb + bw_vis + 8, ry + 17, f"Textbook: {bad_lbl}", 17, DRED, True, "start"))
        # Good bar (Ours vs Silicon NCU)
        o.append(rect(xb, ry + 26, good_w, 22, TEAL, DTEAL, 1.8, 4))
        o.append(text(xb + good_w + 8, ry + 43, f"Ours vs. NCU: {good_lbl}", 17, DTEAL, True, "start"))

    # Card 2: Ground Truth #2 — Exact O(log M) Sectored Stack Tree for Multi-Size MRC (y=298..558)
    o.append(rect(12, 298, 736, 260, SOFT_BLUE, NAVY, 2.2, 10))
    o.append(rect(12, 298, 736, 44, PALE_BLUE, NAVY, 2.0, 10))
    o.append(ctext(380, 320, "Ground Truth 2: Exact Sectored Stack Tree (12 Unbuilt Cache Sizes)", 20, NAVY, True))

    o.append(text(28, 366, "Why a Second Ground Truth? Physical Silicon Cannot Resize 128 KB SRAM:", 19, NAVY, True, "start"))
    o.append(rect(28, 382, 336, 98, SOFT_RED, CRIMSON, 2.0, 8))
    o.append(ctext(196, 408, "Tick-Gap HOTL (\u0394t_gap)", 19, DRED, True))
    o.append(ctext(196, 438, "18.17 pp Sector MRC MAE", 20, CRIMSON, True))
    o.append(ctext(196, 464, "(19.56 pp Line MAE on SM120)", 17, SLATE, False))

    o.append(line(368, 431, 396, 431, TEAL, 3.0, head="end"))

    o.append(rect(400, 382, 332, 98, WHITE, TEAL, 2.2, 8))
    o.append(ctext(566, 408, "Coupled HRD\u2013HOTL (Ours)", 19, DTEAL, True))
    o.append(ctext(566, 438, "0.41 pp MAE (44.3\u00d7 Lower)", 20, TEAL, True))
    o.append(ctext(566, 464, "(0.44 pp on SM86 \u00b7 O(1)/access)", 17, DTEAL, False))

    o.append(rect(28, 494, 704, 50, WHITE, NAVY, 1.8, 7))
    o.append(ctext(380, 519, "At c = 128 KB, Both Agree: 0.41 pp Tree Curve + 1.50%\u20131.70% Silicon NCU APE", 17, NAVY, True))

    emit("v6_app_a49_dual_gt", "".join(o))


if __name__ == "__main__":
    build_a48()
    build_a49()
