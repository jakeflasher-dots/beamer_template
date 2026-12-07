#!/usr/bin/env python3
r"""
Build publication-grade, 1:1 physical-scale figure for Unified Dissertation Synthesis (Page 100):
  - final_defense/figures/fig_dissertation_synthesis.pdf
  - final_defense/figures/png/fig_dissertation_synthesis.png

Canvas geometry matches \TabRDOpenFullFig exactly: 158.8 mm x 75.2 mm (6.2520 in x 2.9606 in).
Pure Liberation Sans (pdf.fonttype = 42, zero Type-3 fonts, zero DejaVuSans fallback fonts;
scoped stixsans mathtext for crisp arrows and mathematical symbols).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

MM_TO_IN = 1.0 / 25.4
W_MM, H_MM = 158.8, 75.2

OUT_DIR = "/home/jakeshea/5090_branch_1016/presentation/final_defense/figures"
PNG_DIR = os.path.join(OUT_DIR, "png")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

# Unified HKUST-MICS Academic Palette
NAVY       = "#003366"
DEEP_NAVY  = "#0B1F3A"
INK        = "#0F172A"
SLATE      = "#334155"
MUTED      = "#64748B"
BORDER     = "#CBD5E1"
SOFT_SLATE = "#F1F5F9"
SOFT_BLUE  = "#EFF6FF"
PALE_BLUE  = "#DBEAFE"
BLUE       = "#0284C7"

TEAL       = "#0D8A72"
DARK_TEAL  = "#065F46"
SOFT_TEAL  = "#ECFDF5"
PALE_TEAL  = "#CCFBF1"

ORANGE     = "#D95F0E"
DARK_ORG   = "#9A3412"
AMBER      = "#D97706"
DARK_AMBER = "#92400E"
SOFT_AMBER = "#FEF3C7"
WARM_BG    = "#FFF7ED"

CRIMSON    = "#DC2626"

plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Liberation Sans",
    "mathtext.sf": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic",
    "mathtext.bf": "Liberation Sans:bold",
    "mathtext.cal": "Liberation Sans:italic",
    "hatch.linewidth": 0.72,
})


def draw_rbox(ax, x, y, w, h, fc="#FFFFFF", ec=BORDER, lw=0.55, r=0.9, ls="-", zorder=2, alpha=1.0):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        alpha=alpha, zorder=zorder,
    )
    ax.add_patch(box)
    return box


def draw_arrow(ax, x1, y1, x2, y2, color=NAVY, lw=0.90, hl=2.1, hw=1.45, zorder=6):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=f"-|>,head_length={hl},head_width={hw}",
        color=color, linewidth=lw, zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def stix_text(ax, x, y, s, **kwargs):
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        return ax.text(x, y, s, **kwargs)


def build_synthesis():
    fig = plt.figure(figsize=(W_MM * MM_TO_IN, H_MM * MM_TO_IN), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W_MM)
    ax.set_ylim(0, H_MM)
    ax.axis("off")

    # Column geometry (exact 1:1 physical mm, zero outer frame)
    # Left axis: x = 0.4 .. 22.8 (w = 22.4, xc = 11.6)
    # Col 1 (GPU) : x = 24.0 ..  67.4 (w = 43.4, xc =  45.7)
    # Col 2 (Mem) : x = 69.6 .. 113.0 (w = 43.4, xc =  91.3)
    # Col 3 (CPU) : x = 115.2 .. 158.6 (w = 43.4, xc = 136.9)
    cols = [
        (24.0, 43.4, 45.7, ORANGE, DARK_ORG, WARM_BG, "PART I · GPUsim (Ch. 5)"),
        (69.6, 43.4, 91.3, NAVY, NAVY, SOFT_BLUE, "PART II · Tab-RD (Ch. 3)"),
        (115.2, 43.4, 136.9, TEAL, DARK_TEAL, SOFT_TEAL, "PART III · VitaBeta (Ch. 4)"),
    ]

    for cx, cw, _, _, _, cbg, _ in cols:
        draw_rbox(ax, cx, 3.0, cw, 64.2, fc=cbg, ec="none", r=1.1, alpha=0.48, zorder=1)

    draw_rbox(ax, 0.4, 68.0, 22.4, 6.2, fc=DEEP_NAVY, ec="none", r=1.0, zorder=2)
    ax.text(11.6, 71.1, "4 Core Axes", ha="center", va="center",
            fontsize=6.1, fontweight="bold", color="#FFFFFF", zorder=4)

    for idx, (cx, cw, xc, col, dcol, cbg, pil_lbl) in enumerate(cols):
        hdr_fc = NAVY if idx == 1 else (ORANGE if idx == 0 else TEAL)
        draw_rbox(ax, cx, 68.0, cw, 6.2, fc=hdr_fc, ec="none", r=0.9, zorder=3)
        ax.text(xc, 71.1, pil_lbl, ha="center", va="center",
                fontsize=6.2, fontweight="bold", color="#FFFFFF", zorder=4)

    rows_meta = [
        (52.4, 14.4, "1. Hardware\nGranularity", ORANGE, WARM_BG),
        (36.8, 14.4, "2. Locality\nAbstraction", NAVY, SOFT_BLUE),
        (21.2, 14.4, "3. Acceleration\nMechanism", TEAL, SOFT_TEAL),
        (3.4,  16.6, "4. Validated\nSpeedup &\nAccuracy", DEEP_NAVY, SOFT_SLATE),
    ]
    for ry, rh, rtitle, rcol, rbg in rows_meta:
        draw_rbox(ax, 0.4, ry, 22.4, rh, fc=rbg, ec=BORDER, lw=0.45, r=0.9, zorder=2)
        ax.add_patch(Rectangle((0.4, ry), 1.1, rh, facecolor=rcol, edgecolor="none", zorder=3))
        ax.text(12.1, ry + rh / 2.0, rtitle,
                ha="center", va="center", fontsize=6.0, fontweight="bold",
                color=INK, linespacing=1.06, zorder=4)

    # =========================================================================
    # ROW 1 (y = 52.4 .. 66.8): HARDWARE GRANULARITY
    # =========================================================================
    for cx, cw, _, col, _, _, _ in cols:
        draw_rbox(ax, cx + 0.4, 52.4, cw - 0.8, 14.4, fc="#FFFFFF", ec=col, lw=0.55, r=0.9, zorder=2)

    draw_rbox(ax, 24.85, 60.2, 14.65, 4.6, fc=WARM_BG, ec=ORANGE, lw=0.45, r=0.5, zorder=3)
    ax.text(32.175, 62.5, "In-Order SIMT", ha="center", va="center", fontsize=5.9, fontweight="bold", color=DARK_ORG, zorder=4)
    draw_rbox(ax, 40.00, 60.2, 7.40, 4.6, fc=NAVY, ec=INK, lw=0.45, r=0.5, zorder=3)
    ax.text(43.70, 62.5, "1 Tag", ha="center", va="center", fontsize=5.9, fontweight="bold", color="#FFFFFF", zorder=4)
    draw_rbox(ax, 47.85, 60.2, 18.70, 4.6, fc=PALE_TEAL, ec=TEAL, lw=0.5, r=0.5, zorder=3)
    ax.text(57.20, 62.5, "4×32B (128B)", ha="center", va="center", fontsize=5.9, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(45.7, 55.8, "Post-Volta SM86 / SM120",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK, zorder=4)

    draw_rbox(ax, 70.3, 60.2, 14.8, 4.6, fc=SOFT_SLATE, ec=SLATE, lw=0.45, r=0.5, zorder=3)
    ax.text(77.7, 62.5, "10M Mem Trace", ha="center", va="center", fontsize=5.15, fontweight="bold", color=INK, zorder=4)
    draw_arrow(ax, 85.3, 62.5, 87.7, 62.5, color=TEAL, lw=0.85, hl=1.5, hw=1.1)
    draw_rbox(ax, 87.9, 60.2, 9.4, 4.6, fc=PALE_BLUE, ec=NAVY, lw=0.45, r=0.5, zorder=3)
    ax.text(92.6, 62.5, "64B Line", ha="center", va="center", fontsize=5.75, fontweight="bold", color=NAVY, zorder=4)
    draw_arrow(ax, 97.5, 62.5, 99.6, 62.5, color=NAVY, lw=0.80, hl=1.5, hw=1.1)
    draw_rbox(ax, 99.8, 60.2, 12.4, 4.6, fc=SOFT_TEAL, ec=TEAL, lw=0.45, r=0.5, zorder=3)
    ax.text(106.0, 62.5, "L1/L2/DDR3", ha="center", va="center", fontsize=5.75, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(91.3, 55.8, "Multi-Config Cache + DRAM",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK, zorder=4)

    draw_rbox(ax, 116.1, 60.2, 10.3, 4.6, fc=SOFT_AMBER, ec=AMBER, lw=0.45, r=0.5, zorder=3)
    ax.text(121.25, 62.5, "512-ROB", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_AMBER, zorder=4)
    draw_rbox(ax, 126.9, 60.2, 17.2, 4.6, fc=SOFT_BLUE, ec=BLUE, lw=0.45, r=0.5, zorder=3)
    ax.text(135.5, 62.5, "SPP/Bingo/Berti", ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY, zorder=4)
    draw_rbox(ax, 144.6, 60.2, 13.1, 4.6, fc=PALE_TEAL, ec=TEAL, lw=0.45, r=0.5, zorder=3)
    ax.text(151.15, 62.5, "4-Core MESI", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(136.9, 55.8, "Speculative OoO CPU + MESI",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK, zorder=4)

    # =========================================================================
    # ROW 2 (y = 36.8 .. 51.2): LOCALITY ABSTRACTION
    # =========================================================================
    for cx, cw, _, col, _, _, _ in cols:
        draw_rbox(ax, cx + 0.4, 36.8, cw - 0.8, 14.4, fc="#FFFFFF", ec=col, lw=0.55, r=0.9, zorder=2)

    draw_rbox(ax, 25.1, 44.6, 41.2, 4.8, fc=WARM_BG, ec=ORANGE, lw=0.45, r=0.6, zorder=3)
    ax.text(45.7, 47.0, r"Volume Clock: $V_t = V_{t-1} + b_t$ ($1..32$)",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color=DARK_ORG, zorder=4)
    stix_text(ax, 45.7, 40.3, r"Coupled 2-Level HRD–HOTL (5-Int, $\mathcal{O}(1)$/acc)",
              ha="center", va="center", fontsize=5.35, fontweight="bold", color=NAVY, zorder=4)

    draw_rbox(ax, 70.7, 44.6, 41.2, 4.8, fc=SOFT_BLUE, ec=NAVY, lw=0.45, r=0.6, zorder=3)
    stix_text(ax, 91.3, 47.0, r"1-Based Slot: Hit$_C$ $\Leftrightarrow$ Slot $\leq C$ ($\leq 64$)",
              ha="center", va="center", fontsize=5.75, fontweight="bold", color=NAVY, zorder=4)
    ax.text(91.3, 40.3, "64B Symbolic LRU Stack S[Slot]",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY, zorder=4)

    draw_rbox(ax, 116.3, 44.6, 41.2, 4.8, fc=SOFT_TEAL, ec=TEAL, lw=0.45, r=0.6, zorder=3)
    stix_text(ax, 136.9, 47.0, r"(RD$_t$, Stride$_t$, PC$_t$) in 512-ROB",
              ha="center", va="center", fontsize=6.1, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(136.9, 40.3, "Stall Recovery + AR(1)-PELT",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_TEAL, zorder=4)

    # =========================================================================
    # ROW 3 (y = 21.2 .. 35.6): ACCELERATION MECHANISM
    # =========================================================================
    for cx, cw, _, col, _, _, _ in cols:
        draw_rbox(ax, cx + 0.4, 21.2, cw - 0.8, 14.4, fc="#FFFFFF", ec=col, lw=0.55, r=0.9, zorder=2)

    stix_text(ax, 45.7, 30.6, r"$\mathcal{O}(1)$/Stall Jump + L2 Lookahead",
              ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_ORG, zorder=4)
    ax.text(45.7, 25.4, "Skips 78.5–80.7% idle SM clocks",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK, zorder=4)

    ax.text(91.3, 30.6, "GPT-2 Row Coupling + 64-Slot Binary Stack",
            ha="center", va="center", fontsize=5.35, fontweight="bold", color=NAVY, zorder=4)
    stix_text(ax, 91.3, 25.4, r"10M $\rightarrow$ 1M Stream (10× Faster Sweeps)",
              ha="center", va="center", fontsize=5.65, fontweight="bold", color=INK, zorder=4)

    ax.text(136.9, 30.6, "Ordered Phase-Transition Windows",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_TEAL, zorder=4)
    stix_text(ax, 136.9, 25.4, r"Zero-refit across 126 CPU traces",
              ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK, zorder=4)

    # =========================================================================
    # ROW 4 (y = 3.4 .. 20.0): VALIDATED SPEEDUP (BARS) & ACCURACY METRICS
    # =========================================================================
    for cx, cw, _, col, _, _, _ in cols:
        draw_rbox(ax, cx + 0.4, 3.4, cw - 0.8, 16.6, fc="#FFFFFF", ec=col, lw=0.65, r=0.9, zorder=2)

    w_track = 40.4
    max_sp = 25.0

    bx1, by, bh = 25.5, 13.6, 4.9
    draw_rbox(ax, bx1, by, w_track, bh, fc=SOFT_SLATE, ec=BORDER, lw=0.4, r=0.5, zorder=3)
    w_g = w_track * (21.3 / max_sp)
    ax.add_patch(Rectangle((bx1, by), w_g, bh, facecolor="#FDBA74", edgecolor=DARK_ORG, lw=0.55, hatch="///", zorder=4))
    ax.text(bx1 + 1.8, by + bh / 2.0, "21.3× (552.6 KIPS, 3-Fam)",
            ha="left", va="center", fontsize=5.65, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.07", facecolor="#FFFFFF", edgecolor="none", alpha=0.92), zorder=5)
    ax.text(45.7, 9.5, "0.41–0.84 pp MRC MAE (625 Wkls)",
            ha="center", va="center", fontsize=5.85, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(45.7, 5.7, "9.2–9.9% Elapsed IPC Error (6.7–9.5% Active)",
            ha="center", va="center", fontsize=5.2, fontweight="bold", color=NAVY, zorder=4)

    bx2 = 71.1
    draw_rbox(ax, bx2, by, w_track, bh, fc=SOFT_SLATE, ec=BORDER, lw=0.4, r=0.5, zorder=3)
    w_m = w_track * (10.0 / max_sp)
    ax.add_patch(Rectangle((bx2, by), w_m, bh, facecolor="#93C5FD", edgecolor=NAVY, lw=0.55, hatch="///", zorder=4))
    ax.text(bx2 + w_m / 2.0, by + bh / 2.0, "10×",
            ha="center", va="center", fontsize=6.0, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.07", facecolor="#FFFFFF", edgecolor="none", alpha=0.92), zorder=5)
    stix_text(ax, bx2 + w_m + (w_track - w_m) / 2.0, by + bh / 2.0, r"10M $\rightarrow$ 1M Trace",
              ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY,
              bbox=dict(boxstyle="round,pad=0.07", facecolor="#FFFFFF", edgecolor="none", alpha=0.92), zorder=5)
    ax.text(91.3, 9.5, "0.020 Small-L1 MAE (6.2× < HRD)",
            ha="center", va="center", fontsize=5.8, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(91.3, 5.7, "4.9% L2 Filter Err (@4KB L1, 12 SPEC)",
            ha="center", va="center", fontsize=5.55, fontweight="bold", color=NAVY, zorder=4)

    bx3 = 116.7
    draw_rbox(ax, bx3, by, w_track, bh, fc=SOFT_SLATE, ec=BORDER, lw=0.4, r=0.5, zorder=3)
    w_c4 = w_track * (23.9 / max_sp)
    w_c1 = w_track * (9.23 / max_sp)
    ax.add_patch(Rectangle((bx3, by), w_c4, bh, facecolor=PALE_TEAL, edgecolor=TEAL, lw=0.55, hatch="///", zorder=4))
    ax.add_patch(Rectangle((bx3, by), w_c1, bh, facecolor="#6EE7B7", edgecolor=DARK_TEAL, lw=0.55, zorder=4))
    ax.text(bx3 + w_track / 2.0, by + bh / 2.0, "9.2× on SimPoint | 23.9× Raw (4.3× × 5.6×)",
            ha="center", va="center", fontsize=4.95, fontweight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.07", facecolor="#FFFFFF", edgecolor="none", alpha=0.93), zorder=5)
    ax.text(136.9, 9.5, "5.47% 1-Core / 9.6% 4-Core IPC Error",
            ha="center", va="center", fontsize=5.65, fontweight="bold", color=DARK_TEAL, zorder=4)
    stix_text(ax, 136.9, 5.7, r"$\tau$ = 1.00 Prefetch Rank (126 1-Core) · 133 Wkls",
              ha="center", va="center", fontsize=5.15, fontweight="bold", color=NAVY, zorder=4)

    out_pdf = os.path.join(OUT_DIR, "fig_dissertation_synthesis.pdf")
    out_png = os.path.join(PNG_DIR, "fig_dissertation_synthesis.png")
    fig.savefig(out_pdf)
    fig.savefig(out_png, dpi=250)
    fig.savefig("/tmp/synth_v4.png", dpi=250)
    plt.close(fig)
    print(f"Saved {out_pdf}, {out_png}, and /tmp/synth_v4.png")


if __name__ == "__main__":
    build_synthesis()
