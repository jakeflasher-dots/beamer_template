#!/usr/bin/env python3
"""Generate publication-grade vector PDF figures for Part I GPUsim Dirty-Q&A (A-GPU-1 .. A-GPU-6)."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from plot_style import (
    BLUE,
    BORDER,
    CRIMSON,
    DEEP_NAVY,
    INK,
    MUTED,
    NAVY,
    ORANGE,
    OUT_FIG_DIR,
    SLATE,
    SOFT_BLUE,
    SOFT_RED,
    SOFT_SLATE,
    SOFT_TEAL,
    SOFT_WARN,
    TEAL,
    apply_style,
    clean_ax,
    save_pdf,
)

PNG_OUT_DIR = Path("/tmp/v5_gpu_qa_png")

# Mirror audit_appendix_quality.py banned slide & GPUsim stale tokens
BANNED_TOKENS = [
    "0.319",
    "PolyBench",
    "Rodinia",
    "Pannotia",
    "llm.c",
    "BRITS",
    "LightGBM",
    "512-Bin",
    "512 logarithmic",
    "14.85",
    "16.24",
    "4,096 MSHRs",
    "64 warps/SM",
    "473.astar-153B",
    "403.gcc-16B",
    "77.1%",
    "8 MB",
    "8MB",
    "GPUsim (Ch. 3)",
    "Tab-RD (Ch. 4)",
    "VitaBeta (Ch. 5)",
    "Table 4.9",
    "3-Kernel Geomean",
    "3-Kernel",
    "712 MB",
    "Nginx",
    "Redis",
    "RocksDB",
    "LonestarGPU",
    "PARSEC",
    "32-Window",
    "(L4L)",
    "micro-blur",
    "27-cap",
    "21-size",
    "Single-Pass",
    "Committee Question",
    "Theorem 3.5",
    "Thm. 3.5",
    "Thm 3.5",
    "Fails 3.5",
    "Table 3.6",
    "Fig. 3.15",
    "Ch. 3",
    "Ch. 4",
    "->",
    "=>",
]


def draw_rbox(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    fc: str = "white",
    ec: str = BORDER,
    lw: float = 0.75,
    r: float = 1.6,
    ls: str = "-",
    zorder: int = 2,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(box)
    return box


def draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = NAVY,
    lw: float = 1.05,
    rad: float = 0.0,
    style: str = "-|>",
    ms: float = 9.0,
    zorder: int = 5,
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        p0,
        p1,
        arrowstyle=style,
        mutation_scale=ms,
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linewidth=lw,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def verify_and_render_png(pdf_path: Path) -> None:
    PNG_OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts_out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
    if "Type 3" in fonts_out:
        raise RuntimeError(f"Type-3 font detected in {pdf_path.name}:\n{fonts_out}")

    info_out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    m = re.search(r"^Pages:\s+(\d+)", info_out, flags=re.MULTILINE)
    if not m or int(m.group(1)) != 1:
        raise RuntimeError(f"Expected 1 page in {pdf_path.name}, got:\n{info_out}")

    txt = subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
    norm_txt = " ".join(txt.split())
    for bad in BANNED_TOKENS:
        if bad in norm_txt:
            raise RuntimeError(f"Banned token {bad!r} found in {pdf_path.name} text:\n{norm_txt}")

    for m_o1 in re.finditer(r"O\(1\)", norm_txt):
        after = norm_txt[m_o1.end() : m_o1.end() + 18]
        if not after.startswith("/"):
            raise RuntimeError(
                f"Unqualified O(1) in {pdf_path.name}: ...{norm_txt[max(0, m_o1.start()-10):m_o1.end()+18]}..."
            )

    png_prefix = PNG_OUT_DIR / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"  [VERIFIED] {pdf_path.name} -> {png_prefix}.png (Type3=0, 0 banned tokens)")


# -----------------------------------------------------------------------------
# A-GPU-1: Pre-RTL DSE Validity Under Static ptxas 23-Bit SASS Stall Hints
# -----------------------------------------------------------------------------
def gen_gpu1_dse_ptxas() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.48, 3.94), gridspec_kw={"height_ratios": [1.14, 0.96], "hspace": 0.34}
    )

    # --- Top Panel (a): 128b SASS [127:105] Two-Path Split ---
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 62)
    ax1.axis("off")
    ax1.set_title(
        "(a) 128b SASS [127:105]: Static Math Stall vs. Dynamic Scoreboards",
        fontsize=8.65,
        pad=3,
        loc="left",
        color=NAVY,
    )

    ax1.text(31.5, 59.2, "Upper 23b Control [127:105]", fontsize=6.7, fontweight="bold", color=NAVY, ha="center")
    ax1.text(81.5, 59.2, "Lower 105b [104:0]", fontsize=6.7, fontweight="bold", color=SLATE, ha="center")

    draw_rbox(ax1, 1.0, 48.0, 27.5, 8.8, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.2, zorder=3)
    ax1.text(14.75, 52.4, "4b Stall (0..15c)", fontsize=6.85, fontweight="bold", color=NAVY, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 29.2, 48.0, 34.0, 8.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2, zorder=3)
    ax1.text(46.2, 52.4, "6b Wait + Wr/RdBar", fontsize=6.85, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 63.9, 48.0, 35.1, 8.8, fc=SOFT_SLATE, ec=SLATE, lw=0.75, r=1.2, zorder=3)
    ax1.text(81.45, 52.4, "Opcode + Pred + Regs", fontsize=6.65, fontweight="bold", color=INK, ha="center", va="center", zorder=4)

    draw_arrow(ax1, (15.0, 47.6), (24.5, 39.8), color=NAVY, lw=1.15, rad=0.08, ms=9.0)
    draw_arrow(ax1, (46.2, 47.6), (74.5, 39.8), color=TEAL, lw=1.15, rad=-0.08, ms=9.0)

    # Left Card: Path A (Fixed Math Pipes)
    draw_rbox(ax1, 1.0, 1.8, 47.5, 37.4, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.8, zorder=2)
    draw_rbox(ax1, 2.5, 32.2, 44.5, 5.4, fc=NAVY, ec="none", r=1.1, zorder=3)
    ax1.text(24.75, 34.9, "Path A: Fixed Math Pipes", fontsize=6.85, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    draw_rbox(ax1, 2.5, 17.8, 44.5, 12.8, fc="white", ec=BORDER, lw=0.6, r=1.1, zorder=3)
    ax1.text(24.75, 27.0, "Faster ALU (4c \u2192 2c):", fontsize=6.45, fontweight="bold", color=NAVY, ha="center", va="center", zorder=4)
    ax1.text(24.75, 21.2, "Stall=4 stays RAW-safe (+2c)", fontsize=6.15, color=INK, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 2.5, 3.4, 44.5, 12.8, fc="white", ec=BLUE, lw=0.65, r=1.1, zorder=3)
    ax1.text(24.75, 12.6, "Slower ALU (4c \u2192 6c+):", fontsize=6.45, fontweight="bold", color=BLUE, ha="center", va="center", zorder=4)
    ax1.text(24.75, 6.8, "\u03c4_reg[w,r] = t + L_new floor", fontsize=6.15, fontweight="bold", color=INK, ha="center", va="center", zorder=4)

    # Right Card: Path B (Variable Memory & Scoreboards)
    draw_rbox(ax1, 51.5, 1.8, 47.5, 37.4, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.8, zorder=2)
    draw_rbox(ax1, 53.0, 32.2, 44.5, 5.4, fc=TEAL, ec="none", r=1.1, zorder=3)
    ax1.text(75.25, 34.9, "Path B: Variable Memory", fontsize=6.85, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    draw_rbox(ax1, 53.0, 17.8, 44.5, 12.8, fc="white", ec=TEAL, lw=0.6, r=1.1, zorder=3)
    ax1.text(75.25, 27.0, "B0..B5 + DEPBAR + mbar:", fontsize=6.45, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
    ax1.text(75.25, 21.2, "C_pend[w,b], \u03c4_bar & \u03c1_{k-C}", fontsize=6.15, color=INK, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 53.0, 3.4, 44.5, 12.8, fc="white", ec=TEAL, lw=0.65, r=1.1, zorder=3)
    ax1.text(75.25, 12.6, "Dynamic 20c..800c Wakeups:", fontsize=6.45, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
    ax1.text(75.25, 6.8, "Exact DSE \u00b7 0 recompile", fontsize=6.15, fontweight="bold", color=INK, ha="center", va="center", zorder=4)

    # --- Bottom Panel (b): Pre-RTL Sweep Drift / Gap ---
    clean_ax(ax2, "x")
    regimes = [
        "L1 / L2 / MSHR\n(128B\u2013128MiB)",
        "SMEM / MIO\n(20\u201330c, C=4)",
        "NoC & DRAM\n(160\u2013800c, BW)",
        "Longer ALU\n(+\u03c4_reg guard)",
        "Unbuilt New ISA\n(WGMMA / tcgen05)",
    ]
    ys = np.arange(len(regimes))[::-1]

    ax2.axvspan(-2.5, 4.0, color=SOFT_TEAL, alpha=0.80, zorder=0)
    ax2.axvline(2.0, color=TEAL, lw=0.95, ls="--", zorder=1)

    low_vals = [0.0, 0.0, 1.8, 0.0]
    low_cols = [TEAL, TEAL, TEAL, BLUE]
    low_notes = [
        "0.00% hazard (Exact B0..B5)",
        "0.00% hazard (Ring \u03c1_{k-C})",
        "<2.0% spin drift (Heap Q + mbar)",
        "0.00% RAW err (vs. under-stall)",
    ]
    for i in range(4):
        y = ys[i]
        v = low_vals[i]
        if v > 0:
            ax2.barh(y, v, height=0.52, color=low_cols[i], edgecolor=DEEP_NAVY, lw=0.5, zorder=3)
        ax2.scatter([v], [y], s=36, color=low_cols[i], edgecolor="white", lw=0.7, zorder=4)
        ax2.text(
            max(v + 2.4, 3.4),
            y,
            low_notes[i],
            va="center",
            ha="left",
            fontsize=6.85,
            fontweight="bold",
            color=low_cols[i],
            bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.92),
            zorder=5,
        )

    y_isa = ys[4]
    ax2.barh(y_isa, 49.0, left=50.0, height=0.54, color="#FCA5A5", edgecolor=CRIMSON, lw=0.85, hatch="//", zorder=3)
    ax2.scatter([50.0, 99.0], [y_isa, y_isa], s=30, color=CRIMSON, edgecolor="white", lw=0.65, zorder=4)
    ax2.text(
        26.5,
        y_isa,
        "50%\u201399% gap (Needs ptxas)",
        va="center",
        ha="center",
        fontsize=6.45,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.12", fc=SOFT_RED, ec=CRIMSON, lw=0.5),
        zorder=5,
    )

    ax2.set_yticks(ys)
    ax2.set_yticklabels(regimes, fontsize=7.15, fontweight="bold", color=INK)
    ax2.set_xlim(-2.5, 103.5)
    ax2.set_ylim(-0.62, 4.62)
    ax2.set_xticks([0, 20, 40, 60, 80, 100])
    ax2.set_xlabel("Hazard / Timing Gap Without Binary Recompile (%)", fontsize=7.8, labelpad=1.5)
    ax2.set_title("(b) Pre-RTL Sweep Validity Across Subsystem Knobs", fontsize=8.65, pad=3, loc="left", color=NAVY)

    pdf_path = save_pdf(fig, "fig_app_gpu_dse_ptxas.pdf")
    verify_and_render_png(pdf_path)


# -----------------------------------------------------------------------------
# A-GPU-2: GF(2) XOR Shared-Memory Bank Swizzling & Async TMA / mbarrier
# -----------------------------------------------------------------------------
def gen_gpu2_xor_tma() -> None:
    fig = plt.figure(figsize=(4.48, 3.94))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.00, 0.42, 0.88], hspace=0.34)
    ax1 = fig.add_subplot(gs[0])
    ax_m = fig.add_subplot(gs[1])
    ax2 = fig.add_subplot(gs[2])

    # --- Panel (a): GF(2) XOR Swizzle<3,3,3> 128B/clk Sub-Warp Phase ---
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 50)
    ax1.axis("off")
    ax1.set_title(
        "(a) CuTe GF(2) XOR Swizzle<3,3,3>: 8-Lane (128B/clk) Phases",
        fontsize=8.65,
        pad=2,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax1, 0.8, 1.5, 47.0, 46.5, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.6, zorder=2)
    ax1.text(24.3, 44.2, "Unswizzled / Flat 32-Lane", fontsize=6.9, fontweight="bold", color=CRIMSON, ha="center", va="center", zorder=4)

    for r_i in range(4):
        for c_i in range(4):
            gx = 3.8 + c_i * 6.4
            gy = 32.2 - r_i * 6.7
            is_col0 = c_i == 0
            draw_rbox(
                ax1,
                gx,
                gy,
                5.7,
                5.7,
                fc="#FCA5A5" if is_col0 else "white",
                ec=CRIMSON if is_col0 else BORDER,
                lw=0.8 if is_col0 else 0.45,
                r=0.7,
                zorder=3,
            )
            ax1.text(
                gx + 2.85,
                gy + 2.85,
                f"B{c_i * 4}",
                fontsize=6.0,
                fontweight="bold",
                color=CRIMSON if is_col0 else MUTED,
                ha="center",
                va="center",
                zorder=4,
            )
    ax1.text(38.6, 29.0, "Col read\nhits B0\n8\u00d7!", fontsize=6.4, fontweight="bold", color=CRIMSON, ha="center", va="center", linespacing=1.08)
    draw_rbox(ax1, 2.2, 3.0, 44.2, 7.2, fc="white", ec=CRIMSON, lw=0.6, r=1.0, zorder=3)
    ax1.text(24.3, 6.6, "90.35% APE (+1 pad breaks TMA)", fontsize=5.95, fontweight="bold", color=CRIMSON, ha="center", va="center", zorder=4)

    draw_arrow(ax1, (48.2, 25.0), (51.8, 25.0), color=TEAL, lw=1.25, ms=9.0)

    draw_rbox(ax1, 52.2, 1.5, 47.0, 46.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.6, zorder=2)
    ax1.text(75.7, 44.2, "XOR b = 4(r \u2295 c) \u00b7 0 B Pad", fontsize=6.9, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)

    xor_fills = ["#99F6E4", "#BAE6FD", "#A7F3D0", "#DDD6FE"]
    for r_i in range(4):
        for c_i in range(4):
            gx = 55.2 + c_i * 6.4
            gy = 32.2 - r_i * 6.7
            b_id = 4 * (r_i ^ c_i)
            is_col0 = c_i == 0
            draw_rbox(
                ax1,
                gx,
                gy,
                5.7,
                5.7,
                fc=xor_fills[r_i] if is_col0 else "white",
                ec=TEAL if is_col0 else BORDER,
                lw=0.85 if is_col0 else 0.45,
                r=0.7,
                zorder=3,
            )
            ax1.text(
                gx + 2.85,
                gy + 2.85,
                f"B{b_id}",
                fontsize=5.95,
                fontweight="bold",
                color=DEEP_NAVY if is_col0 else MUTED,
                ha="center",
                va="center",
                zorder=4,
            )
    ax1.text(90.0, 29.0, "Distinct\nbanks\n0 conf.!", fontsize=6.4, fontweight="bold", color=TEAL, ha="center", va="center", linespacing=1.08)
    draw_rbox(ax1, 53.6, 3.0, 44.2, 7.2, fc="white", ec=TEAL, lw=0.65, r=1.0, zorder=3)
    ax1.text(75.7, 6.6, "2.18% APE (41.4\u00d7\u2193, P50 = 0%)", fontsize=6.05, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)

    # --- Panel (b): Async UTMALDG + mbarrier Pipeline Strip ---
    ax_m.set_xlim(0, 100)
    ax_m.set_ylim(0, 24)
    ax_m.axis("off")
    ax_m.set_title(
        "(b) Zero-Address UTMALDG Descriptor & SYNCS.PHASECHK Flow",
        fontsize=8.45,
        pad=1,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax_m, 0.8, 2.0, 31.2, 18.5, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.4, zorder=3)
    ax_m.text(16.4, 14.6, "URk..UR(k+3)", fontsize=6.5, fontweight="bold", color=NAVY, ha="center", va="center", zorder=4)
    ax_m.text(16.4, 7.2, "128b Map (16 dtypes)", fontsize=5.8, color=INK, ha="center", va="center", zorder=4)

    draw_arrow(ax_m, (32.3, 11.2), (35.5, 11.2), color=NAVY, lw=1.0, ms=8.0)

    draw_rbox(ax_m, 35.8, 2.0, 28.4, 18.5, fc=SOFT_WARN, ec=ORANGE, lw=0.75, r=1.4, zorder=3)
    ax_m.text(50.0, 14.6, "32B TMA Sectors", fontsize=6.5, fontweight="bold", color=ORANGE, ha="center", va="center", zorder=4)
    ax_m.text(50.0, 7.2, "tx_bytes \u2212= 32B", fontsize=5.8, color=INK, ha="center", va="center", zorder=4)

    draw_arrow(ax_m, (64.5, 11.2), (67.7, 11.2), color=TEAL, lw=1.0, ms=8.0)

    draw_rbox(ax_m, 68.0, 2.0, 31.2, 18.5, fc=SOFT_TEAL, ec=TEAL, lw=0.80, r=1.4, zorder=3)
    ax_m.text(83.6, 14.6, "SYNCS.PHASECHK", fontsize=6.45, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
    ax_m.text(83.6, 7.2, "tx==0: max(t_arr, t_fill)", fontsize=5.75, fontweight="bold", color=INK, ha="center", va="center", zorder=4)

    # --- Panel (c): Before -> After APE Drops ---
    clean_ax(ax2, "x")
    items = [
        ("SMEM Bank Conf.", 90.35, 2.18, "2.18% (41.4\u00d7\u2193)"),
        ("LDSM Matrix Pipe", 58.36, 0.10, "0.10% (584\u00d7\u2193)"),
        ("TMA Read (n=83)", 28.40, 0.32, "0.32% (0% ST)"),
        ("LDGSTS Copy", 18.75, 0.00, "0.00% (Exact)"),
    ]
    y_pos = np.arange(len(items))[::-1]
    ax2.axvspan(-2.0, 5.0, color=SOFT_TEAL, alpha=0.80, zorder=0)

    for idx, (_lbl, bef, aft, aft_note) in enumerate(items):
        y = y_pos[idx]
        ax2.plot([aft, bef], [y, y], color="#CBD5E1", lw=2.8, solid_capstyle="round", zorder=2)
        draw_arrow(ax2, (bef - 1.2, y), (aft + 1.2, y), color=NAVY, lw=1.1, ms=8.0, zorder=3)
        ax2.scatter([bef], [y], s=32, color=CRIMSON, edgecolor="white", lw=0.65, zorder=4)
        ax2.scatter([aft], [y], s=36, color=TEAL, edgecolor="white", lw=0.65, zorder=5)

        if bef > 50:
            ax2.text(bef + 1.6, y, f"{bef:.1f}%", va="center", ha="left", fontsize=6.8, fontweight="bold", color=CRIMSON)
            ax2.text(
                aft + 2.2,
                y + 0.23,
                aft_note,
                va="bottom",
                ha="left",
                fontsize=6.65,
                fontweight="bold",
                color=TEAL,
                bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.92),
                zorder=6,
            )
        else:
            ax2.text(bef + 1.6, y, f"{bef:.1f}% \u2192 ", va="center", ha="left", fontsize=6.75, fontweight="bold", color=CRIMSON)
            ax2.text(
                bef + 16.5,
                y,
                aft_note,
                va="center",
                ha="left",
                fontsize=6.75,
                fontweight="bold",
                color=TEAL,
                bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.92),
                zorder=6,
            )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([it[0] for it in items], fontsize=7.2, fontweight="bold", color=INK)
    ax2.set_xlim(-2.5, 105.0)
    ax2.set_ylim(-0.55, 3.68)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xlabel("Blackwell Subsystem MAPE (%): Naive (Red) vs. Ours (Teal)", fontsize=7.6, labelpad=1.5)
    ax2.set_title("(c) Measured On-Chip SMEM & Async DMA Error Drops", fontsize=8.45, pad=2, loc="left", color=NAVY)

    pdf_path = save_pdf(fig, "fig_app_gpu_xor_tma.pdf")
    verify_and_render_png(pdf_path)


# -----------------------------------------------------------------------------
# A-GPU-3: Causal L2 Lookahead (+210c/+160c) Invariants & Failure Boundaries
# -----------------------------------------------------------------------------
def gen_gpu3_lookahead_boundaries() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.48, 3.94), gridspec_kw={"height_ratios": [1.08, 1.04], "hspace": 0.30}
    )

    # --- Top Panel (a): Min-Heap Q Timeline vs 30c Cluster DSMEM ---
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 64)
    ax1.axis("off")
    ax1.set_title(
        "(a) Min-Heap Q Ordering (+160/210c) vs. 30c Cluster DSMEM",
        fontsize=8.65,
        pad=2,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax1, 0.8, 21.0, 98.4, 41.5, fc=SOFT_SLATE, ec=BORDER, lw=0.7, r=1.6, zorder=1)
    ax1.text(2.8, 53.0, "SM 0:", fontsize=7.1, fontweight="bold", color=NAVY, va="center")
    ax1.plot([14.2, 95.0], [53.0, 53.0], color=SLATE, lw=0.9, ls="--", zorder=2)
    draw_rbox(ax1, 15.8, 49.0, 29.0, 8.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.1, zorder=3)
    ax1.text(30.3, 53.0, "ATOM/STG @ 100", fontsize=6.5, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
    draw_arrow(ax1, (45.2, 54.4), (83.0, 54.4), color=TEAL, lw=1.0, rad=-0.10, ms=8.0)
    ax1.text(64.5, 58.6, "Local jump to 300", fontsize=6.05, fontweight="bold", color=TEAL, ha="center", va="center")

    ax1.text(2.8, 40.5, "SM 1:", fontsize=7.1, fontweight="bold", color=BLUE, va="center")
    ax1.plot([14.2, 95.0], [40.5, 40.5], color=SLATE, lw=0.9, ls="--", zorder=2)
    draw_rbox(ax1, 42.0, 36.5, 23.5, 8.0, fc=SOFT_BLUE, ec=BLUE, lw=0.85, r=1.1, zorder=3)
    ax1.text(53.75, 40.5, "LDG @ 150", fontsize=6.5, fontweight="bold", color=BLUE, ha="center", va="center", zorder=4)
    draw_rbox(ax1, 69.5, 36.5, 26.8, 8.0, fc="white", ec=NAVY, lw=0.8, r=1.1, zorder=3)
    ax1.text(82.9, 40.5, "Clamp @ 310", fontsize=6.45, fontweight="bold", color=NAVY, ha="center", va="center", zorder=4)
    draw_arrow(ax1, (65.8, 40.5), (69.2, 40.5), color=NAVY, lw=0.95, ms=7.5)

    draw_arrow(ax1, (28.0, 48.7), (31.0, 32.2), color=TEAL, lw=1.05, ms=8.5)
    draw_arrow(ax1, (53.0, 36.2), (53.0, 32.2), color=BLUE, lw=1.05, ms=8.5)

    draw_rbox(ax1, 2.2, 22.8, 95.6, 9.0, fc="white", ec=TEAL, lw=0.9, r=1.2, zorder=3)
    ax1.text(
        50.0,
        27.3,
        "Min-Heap Q (Fill < Req < Wake): Pops t=100 < 150 \u2192 0.00% Drift",
        fontsize=6.25,
        fontweight="bold",
        color=DEEP_NAVY,
        ha="center",
        va="center",
        zorder=4,
    )

    draw_rbox(ax1, 0.8, 1.2, 98.4, 17.2, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.5, ls="--", zorder=2)
    ax1.text(
        50.0,
        13.2,
        "Intra-GPC Cluster DSMEM (SM90/100: ~30c < 160c L2 Floor)",
        fontsize=6.6,
        fontweight="bold",
        color=CRIMSON,
        ha="center",
        va="center",
        zorder=4,
    )
    ax1.text(
        50.0,
        5.8,
        "Bypasses L2 horizon \u2192 Needs 2-tier \u0394_cluster \u2248 30c sub-horizon",
        fontsize=6.25,
        color=INK,
        ha="center",
        va="center",
        zorder=4,
    )

    # --- Bottom Panel (b): Safe Invariants vs True Failure Boundaries ---
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 60)
    ax2.axis("off")
    ax2.set_title(
        "(b) Safe Replay Regimes vs. True Trace-Driven Boundaries",
        fontsize=8.65,
        pad=2,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax2, 0.8, 1.0, 47.8, 57.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.6, zorder=2)
    draw_rbox(ax2, 2.2, 51.2, 45.0, 5.6, fc=TEAL, ec="none", r=1.0, zorder=3)
    ax2.text(24.7, 54.0, "Safe Invariants (0.00%\u20130.49%)", fontsize=6.35, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    safe_cards = [
        ("Cross-SM ATOMG & Evict", "0.00% drift via Q pop order"),
        ("STG + MEMBAR.GL Fence", "Clamps t_req + L2 Write-Ack"),
        ("MoE / KV Ptrs & CGGTY", "NVBit 64b (0.01% LD) \u00b7 \u0394t=1"),
    ]
    for idx, (hdr, sub) in enumerate(safe_cards):
        cy = 35.2 - idx * 16.2
        draw_rbox(ax2, 2.2, cy, 45.0, 14.2, fc="white", ec=TEAL, lw=0.6, r=1.0, zorder=3)
        ax2.text(24.7, cy + 9.9, hdr, fontsize=6.35, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)
        ax2.text(24.7, cy + 4.1, sub, fontsize=5.95, color=INK, ha="center", va="center", zorder=4)

    draw_rbox(ax2, 51.4, 1.0, 47.8, 57.5, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.6, zorder=2)
    draw_rbox(ax2, 52.8, 51.2, 45.0, 5.6, fc=CRIMSON, ec="none", r=1.0, zorder=3)
    ax2.text(75.3, 54.0, "True Trace / Horizon Limits", fontsize=6.35, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    lim_cards = [
        ("Atomic Work-Stealing", "atomicAdd(&q,1) freezes tile map"),
        ("Unbounded Spin-Locks", "Timing-sensitive spin count"),
        ("30c DSMEM & Hot NoC", "Needs 30c tier + bank queues"),
    ]
    for idx, (hdr, sub) in enumerate(lim_cards):
        cy = 35.2 - idx * 16.2
        draw_rbox(ax2, 52.8, cy, 45.0, 14.2, fc="white", ec=CRIMSON, lw=0.6, r=1.0, zorder=3)
        ax2.text(75.3, cy + 9.9, hdr, fontsize=6.35, fontweight="bold", color=CRIMSON, ha="center", va="center", zorder=4)
        ax2.text(75.3, cy + 4.1, sub, fontsize=5.95, color=INK, ha="center", va="center", zorder=4)

    pdf_path = save_pdf(fig, "fig_app_gpu_lookahead_boundaries.pdf")
    verify_and_render_png(pdf_path)


# -----------------------------------------------------------------------------
# A-GPU-4: Why HOTL Matches 16/32-Way Hashed Caches & Phase Shifts Within 0.41 pp
# -----------------------------------------------------------------------------
def gen_gpu4_hotl_ergodicity_sets() -> None:
    fig = plt.figure(figsize=(4.48, 3.94))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 0.88], width_ratios=[1.0, 1.06], hspace=0.44, wspace=0.38)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    clean_ax(ax1, "both")
    w_grid = np.linspace(0.05, 10.0, 200)
    fp_curve = 100.0 * (1.0 - np.exp(-0.42 * w_grid))
    w1, w2 = 1.6, 7.6
    fp1 = 100.0 * (1.0 - np.exp(-0.42 * w1))
    fp2 = 100.0 * (1.0 - np.exp(-0.42 * w2))
    w_mid = 0.5 * (w1 + w2)
    fp_chord = 0.5 * (fp1 + fp2)
    fp_jensen = 100.0 * (1.0 - np.exp(-0.42 * w_mid))

    ax1.plot(w_grid, fp_curve, color=NAVY, lw=2.0, label="Concave fp(w)")
    ax1.plot([w1, w2], [fp1, fp2], color=SLATE, lw=1.15, ls="--", label="2-Phase Chord")
    ax1.scatter([w1, w2], [fp1, fp2], s=26, color=BLUE, zorder=5)
    ax1.plot([w_mid, w_mid], [fp_chord, fp_jensen], color=TEAL, lw=2.2, zorder=6)
    ax1.scatter([w_mid, w_mid], [fp_chord, fp_jensen], s=28, color=TEAL, edgecolor="white", lw=0.6, zorder=7)

    ax1.annotate(
        "\u0394\u00b2fp \u2264 0\n\u22640.41 pp MAE\n(2 KiB reset)",
        xy=(w_mid, 0.5 * (fp_chord + fp_jensen)),
        xytext=(5.1, 26.0),
        fontsize=6.4,
        fontweight="bold",
        color=TEAL,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.15", fc=SOFT_TEAL, ec=TEAL, lw=0.55),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85),
        zorder=8,
    )

    ax1.set_xlim(0, 10.2)
    ax1.set_ylim(0, 106)
    ax1.set_xticks([2, 5, 8])
    ax1.set_xticklabels(["Phase 1", "E[W]", "Phase 2"], fontsize=6.8, fontweight="bold")
    ax1.set_ylabel("Footprint fp(w) (%)", fontsize=7.8)
    ax1.set_xlabel("Volume Window w", fontsize=7.5, labelpad=1.5)
    ax1.set_title("(a) Concave Jensen Bound", fontsize=8.55, pad=3, loc="left", color=NAVY)
    ax1.legend(loc="upper left", fontsize=6.1, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.16, handlelength=1.2)

    clean_ax(ax2, "both")
    xc = np.arange(5)
    cap_lbls = ["8K", "32K", "64K", "128K", "256K"]
    hw_16w = [41.2, 20.4, 14.1, 10.1, 7.7]
    smith_hotl = [40.8, 20.0, 13.8, 9.8, 7.5]
    thrash_1set = [88.5, 82.0, 78.4, 76.2, 75.0]

    ax2.plot(xc, hw_16w, color=NAVY, lw=1.9, marker="o", ms=3.8, label="16-Way XOR HW")
    ax2.plot(xc, smith_hotl, color=TEAL, lw=1.8, ls="--", marker="s", ms=3.5, label="HOTL + Smith (0.41 pp)")
    ax2.plot(xc, thrash_1set, color=CRIMSON, lw=1.5, ls="-.", marker="^", ms=3.6, label="1-Set Unhashed Thrash")

    ax2.annotate(
        ">16 ways in 1 set\n(63 sets empty)",
        xy=(2.2, 78.0),
        xytext=(2.0, 53.0),
        fontsize=6.25,
        fontweight="bold",
        color=CRIMSON,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.14", fc=SOFT_RED, ec=CRIMSON, lw=0.5),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.8),
    )

    ax2.set_xticks(xc)
    ax2.set_xticklabels(cap_lbls, fontsize=6.8, fontweight="bold")
    ax2.set_ylim(0, 104)
    ax2.set_ylabel("Miss Ratio (%)", fontsize=7.8, labelpad=1.5)
    ax2.set_xlabel("L1 Capacity (64 Sets)", fontsize=7.5, labelpad=1.5)
    ax2.set_title("(b) XOR Set Hash vs. Thrash", fontsize=8.55, pad=3, loc="left", color=NAVY)
    ax2.legend(loc="lower left", fontsize=5.8, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14, labelspacing=0.12, handlelength=1.2)

    # --- Panel (c): Orthogonal Separation (sim-locality vs sim-mem) ---
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 44)
    ax3.axis("off")
    ax3.set_title(
        "(c) Clean Role Split: Pure-LRU Working-Set Sizer vs. .EF Timing Cache",
        fontsize=8.55,
        pad=2,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax3, 0.5, 2.0, 43.5, 38.5, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.6, zorder=2)
    draw_rbox(ax3, 1.9, 32.2, 40.7, 6.4, fc=NAVY, ec="none", r=1.0, zorder=3)
    ax3.text(22.25, 35.4, "sim-locality (Demand Sizer)", fontsize=6.15, fontweight="bold", color="white", ha="center", va="center", zorder=4)
    ax3.text(22.25, 22.8, "5-Int Pure-LRU HOTL", fontsize=6.25, fontweight="bold", color=NAVY, ha="center", va="center", zorder=4)
    ax3.text(22.25, 11.2, "0.44 / 0.41 pp vs. Oracle", fontsize=6.15, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)

    ax3.plot([50.0, 50.0], [2.5, 40.0], color=SLATE, lw=0.95, ls="--", zorder=2)
    draw_rbox(ax3, 44.8, 11.5, 10.4, 20.0, fc="white", ec=SLATE, lw=0.7, r=1.2, zorder=4)
    ax3.text(50.0, 21.5, "\u22a5 0\nCross-\nTalk", fontsize=6.05, fontweight="bold", color=SLATE, ha="center", va="center", linespacing=1.05, zorder=5)

    draw_rbox(ax3, 56.0, 2.0, 43.5, 38.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.6, zorder=2)
    draw_rbox(ax3, 57.4, 32.2, 40.7, 6.4, fc=TEAL, ec="none", r=1.0, zorder=3)
    ax3.text(77.75, 35.4, "sim-mem (Cycle Timing)", fontsize=6.15, fontweight="bold", color="white", ha="center", va="center", zorder=4)
    ax3.text(77.75, 22.8, "16-Way XOR + MSHR + .EF", fontsize=6.15, fontweight="bold", color=DEEP_NAVY, ha="center", va="center", zorder=4)
    ax3.text(77.75, 11.2, "1.70% L1 \u00b7 9.94% IPC (NCU)", fontsize=6.15, fontweight="bold", color=TEAL, ha="center", va="center", zorder=4)

    pdf_path = save_pdf(fig, "fig_app_gpu_hotl_ergodicity_sets.pdf")
    verify_and_render_png(pdf_path)


# -----------------------------------------------------------------------------
# A-GPU-5: Forensic NCU Hygiene: Nonzero-Hit SM120, 96 MiB WMAPE & Scoped DRAM
# -----------------------------------------------------------------------------
def gen_gpu5_forensic_hygiene() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.48, 3.94), gridspec_kw={"height_ratios": [1.16, 0.94], "hspace": 0.46}
    )

    clean_ax(ax1, "x")
    rows = [
        "SM120 L1 LD Hit\n(73.9% 0-hit)",
        "SM120 Unified L1\nHit Rate",
        "SM120 Sector MRC\n(pp MAE)",
        "SM120 L2 Read Hit\n(Mean vs. WMAPE)",
    ]
    y = np.arange(len(rows))[::-1]
    h = 0.34

    full_or_base = [0.07, 1.00, 0.42, 6.82]
    strict_or_wmape = [1.50, 1.70, 0.41, 17.01]

    ax1.barh(y + h / 2, full_or_base, height=h, color="#94A3B8", edgecolor=SLATE, lw=0.5, label="All Launches / 21-pt Grid / Mean APE")
    strict_cols = [TEAL, TEAL, TEAL, ORANGE]
    ax1.barh(y - h / 2, strict_or_wmape, height=h, color=strict_cols, edgecolor=DEEP_NAVY, lw=0.55, label="Nonzero-Hit Only / 12-pt L1 / WMAPE")

    top_notes = [
        "0.07% (All 10,382L)",
        "1.00% (All 11,558L)",
        "0.42 pp (21-pt Grid)",
        "6.82% Mean (P50 = 0%)",
    ]
    bot_notes = [
        "1.50% (n=2,714 nonzero, r=0.987)",
        "1.70% (n=4,758 nonzero, r=0.997)",
        "0.41 pp (Strict 12-pt \u2264256KiB)",
        "17.01% WMAPE (96 MiB cliff)",
    ]
    for i in range(len(rows)):
        ax1.text(full_or_base[i] + 0.38, y[i] + h / 2, top_notes[i], va="center", ha="left", fontsize=6.4, fontweight="bold", color=SLATE)
        ax1.text(
            strict_or_wmape[i] + 0.38,
            y[i] - h / 2,
            bot_notes[i],
            va="center",
            ha="left",
            fontsize=6.45,
            fontweight="bold",
            color=ORANGE if i == 3 else TEAL,
        )

    ax1.set_yticks(y)
    ax1.set_yticklabels(rows, fontsize=7.1, fontweight="bold", color=INK)
    ax1.set_xlim(0, 33.2)
    ax1.set_ylim(-0.58, 3.88)
    ax1.set_xticks([0, 5, 10, 15, 20, 25, 30])
    ax1.set_xlabel("Error (% MAPE or pp MAE)", fontsize=7.75, labelpad=1.5)
    ax1.set_title("(a) Zero-Dilution Audit: Strict Subsets vs. Full Cohorts", fontsize=8.65, pad=3, loc="left", color=NAVY)
    ax1.legend(loc="upper right", fontsize=5.95, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.15, labelspacing=0.12)

    # --- Panel (b): Scoped-Out dram__sectors PMU vs User L2 Lookup Miss ---
    clean_ax(ax2, "x")
    d_rows = [
        "User L2 Miss\n(Modeled SASS)",
        "SM86 dram__sectors\n(Scoped PMU)",
        "SM120 dram__sectors\n(Scoped PMU)",
    ]
    yd = np.arange(len(d_rows))[::-1]
    user_share = [99.02, 75.9, 50.7]
    pmu_extra = [0.98, 24.1, 49.3]

    ax2.barh(yd, user_share, height=0.50, color=TEAL, edgecolor=DEEP_NAVY, lw=0.5, label="User Demand Traffic")
    ax2.barh(
        yd,
        pmu_extra,
        left=user_share,
        height=0.50,
        color=[SOFT_TEAL, "#FDBA74", "#FCA5A5"],
        edgecolor=CRIMSON,
        lw=0.65,
        hatch="//",
        label="OS PTW + ECC + Dirty Flush",
    )

    ax2.text(49.5, yd[0], "0.98% SM120 / 7.25% SM86 APE (r = 0.996)", va="center", ha="center", fontsize=6.55, fontweight="bold", color="white")
    ax2.text(38.0, yd[1], "User SASS", va="center", ha="center", fontsize=6.45, fontweight="bold", color="white")
    ax2.text(
        88.0,
        yd[1],
        "+24.1%",
        va="center",
        ha="center",
        fontsize=6.4,
        fontweight="bold",
        color=DEEP_NAVY,
        bbox=dict(boxstyle="round,pad=0.09", fc="white", ec="none", alpha=0.90),
    )
    ax2.text(25.5, yd[2], "User SASS", va="center", ha="center", fontsize=6.45, fontweight="bold", color="white")
    ax2.text(
        75.3,
        yd[2],
        "+49.3% PMU",
        va="center",
        ha="center",
        fontsize=6.4,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.09", fc="white", ec="none", alpha=0.90),
    )

    ax2.set_yticks(yd)
    ax2.set_yticklabels(d_rows, fontsize=7.1, fontweight="bold", color=INK)
    ax2.set_xlim(0, 103)
    ax2.set_ylim(-0.55, 3.12)
    ax2.set_xlabel("Physical DRAM Sector Attribution (%)", fontsize=7.75, labelpad=1.5)
    ax2.set_title("(b) Why Hardware dram__sectors Includes Non-SASS Traffic", fontsize=8.55, pad=3, loc="left", color=NAVY)
    ax2.legend(loc="upper right", ncol=2, fontsize=5.95, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14, columnspacing=0.6)

    pdf_path = save_pdf(fig, "fig_app_gpu_forensic_hygiene.pdf")
    verify_and_render_png(pdf_path)


# -----------------------------------------------------------------------------
# A-GPU-6: GPU Barrier Samplers (Photon/STEM), Akita & MICRO'25 Fairness
# -----------------------------------------------------------------------------
def gen_gpu6_samplers_akita() -> None:
    fig = plt.figure(figsize=(4.48, 3.94))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.10, 0.96], width_ratios=[1.0, 1.12], hspace=0.46, wspace=0.38)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # --- Panel (a): 1-4 Tile LLM Kernel: Photon/STEM & Akita vs GPUsim ---
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 56)
    ax1.axis("off")
    ax1.set_title(
        "(a) 1\u20134 Tile LLM Kernels: Why Samplers & Event Heaps Still Stall",
        fontsize=8.65,
        pad=2,
        loc="left",
        color=NAVY,
    )

    draw_rbox(ax1, 0.8, 38.0, 98.4, 15.5, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.4, zorder=2)
    ax1.text(2.4, 49.0, "Photon / STEM:", fontsize=6.6, fontweight="bold", color=NAVY, va="center")
    ax1.text(28.0, 49.0, "1\u20134 tiles + shared 128K L1 MSHRs (all warps)", fontsize=6.15, color=INK, va="center")
    draw_rbox(ax1, 2.4, 39.6, 17.5, 5.4, fc=BLUE, ec="none", r=0.8, zorder=3)
    ax1.text(11.15, 42.3, "Active 19%", fontsize=5.95, fontweight="bold", color="white", ha="center", va="center", zorder=4)
    draw_rbox(ax1, 20.7, 39.6, 76.8, 5.4, fc="#FCA5A5", ec=CRIMSON, lw=0.6, r=0.8, zorder=3)
    ax1.text(59.1, 42.3, "78.5\u201380.7% Intra-Tile Stalls Remain Inside Slice", fontsize=6.1, fontweight="bold", color=DEEP_NAVY, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 0.8, 19.5, 98.4, 15.5, fc=SOFT_WARN, ec=ORANGE, lw=0.75, r=1.4, zorder=2)
    ax1.text(2.4, 30.5, "Akita / MGPUSim:", fontsize=6.6, fontweight="bold", color=ORANGE, va="center")
    ax1.text(31.2, 30.5, ">870 units; pending 457c MSHRs stay subscribed", fontsize=6.15, color=INK, va="center")
    draw_rbox(ax1, 2.4, 21.1, 95.1, 5.4, fc="white", ec=ORANGE, lw=0.6, r=0.8, zorder=3)
    ax1.text(49.95, 23.8, "Re-enqueues Tick(c, t+1) every cycle \u2192 27\u201389.5 KIPS", fontsize=6.15, fontweight="bold", color=ORANGE, ha="center", va="center", zorder=4)

    draw_rbox(ax1, 0.8, 1.0, 98.4, 15.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.4, zorder=2)
    ax1.text(2.4, 12.0, "GPUsim (Ours):", fontsize=6.6, fontweight="bold", color=TEAL, va="center")
    ax1.text(27.6, 12.0, "O(1)/stall jump \u00b7 552.6 KIPS (21.3\u00d7, 0 churn)", fontsize=6.1, fontweight="bold", color=DEEP_NAVY, va="center")
    draw_rbox(ax1, 2.4, 2.6, 95.1, 5.4, fc=TEAL, ec="none", r=0.8, zorder=3)
    ax1.text(49.95, 5.3, "Stacks Underneath Photon / STEM \u2192 100\u00d7+ Speedup", fontsize=6.2, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    # --- Panel (b): Silicon NCU 80% Stall Lower Bound ---
    clean_ax(ax2, "y")
    gpus = ["SM86\n(IPC 0.228)", "SM120\n(IPC 0.196)"]
    xg = np.arange(len(gpus))
    w = 0.34
    ncu_floor = [77.2, 80.4]
    sim_exact = [78.5, 80.7]

    b1 = ax2.bar(xg - w / 2, ncu_floor, width=w, color=NAVY, edgecolor=DEEP_NAVY, lw=0.5, label="NCU Floor (1\u2212IPC)")
    b2 = ax2.bar(xg + w / 2, sim_exact, width=w, color=TEAL, edgecolor=DEEP_NAVY, lw=0.5, label="GPUsim Exact")

    for rect, val in zip(b1, ncu_floor):
        ax2.text(rect.get_x() + rect.get_width() / 2 - 0.06, val + 2.0, f"{val:.1f}%", ha="center", va="bottom", fontsize=6.25, fontweight="bold", color=NAVY)
    for rect, val in zip(b2, sim_exact):
        ax2.text(rect.get_x() + rect.get_width() / 2 + 0.06, val + 2.0, f"{val:.1f}%", ha="center", va="bottom", fontsize=6.25, fontweight="bold", color=TEAL)

    ax2.set_xticks(xg)
    ax2.set_xticklabels(gpus, fontsize=6.85, fontweight="bold", color=INK)
    ax2.set_xlim(-0.55, 1.55)
    ax2.set_ylim(0, 114)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_ylabel("0-Issue Cycles (%)", fontsize=7.8)
    ax2.set_title("(b) Silicon NCU Stall Proof", fontsize=8.45, pad=3, loc="left", color=NAVY)
    ax2.legend(loc="lower right", fontsize=5.8, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14, labelspacing=0.11)

    # --- Panel (c): MICRO'25 Fairness (84-SM Parity, Zero Banned Suite Names) ---
    clean_ax(ax3, "y")
    m_cats = ["HPC\nPub.", "SM120\nUncal.", "Pre-.EF\nL1", "GPUsim\nSM120"]
    xm = np.arange(len(m_cats))
    m_vals = [15.5, 20.4, 60.7, 9.94]
    m_cols = ["#94A3B8", ORANGE, "#FCA5A5", TEAL]
    m_ecs = [SLATE, ORANGE, CRIMSON, DEEP_NAVY]
    m_lbls = ["13.5\u2013\n17.4%", "20.4%", "60.7%", "9.94%\n(1.7% L1)"]

    bars_m = ax3.bar(xm, m_vals, width=0.50, color=m_cols, edgecolor=m_ecs, lw=0.65)
    for idx, (rect, val, lbl) in enumerate(zip(bars_m, m_vals, m_lbls)):
        tcol = TEAL if idx == 3 else (CRIMSON if idx == 2 else (ORANGE if idx == 1 else SLATE))
        ax3.text(rect.get_x() + rect.get_width() / 2, val + 1.8, lbl, ha="center", va="bottom", fontsize=6.15, fontweight="bold", color=tcol, linespacing=0.92)

    ax3.axhline(10.0, color=TEAL, ls="--", lw=0.8, zorder=1)
    ax3.set_xticks(xm)
    ax3.set_xticklabels(m_cats, fontsize=6.45, fontweight="bold", color=INK)
    ax3.set_xlim(-0.55, 3.55)
    ax3.set_ylim(0, 75)
    ax3.set_ylabel("MAPE (%)", fontsize=7.8, labelpad=1.5)
    ax3.set_title("(c) MICRO'25 Baseline Split", fontsize=8.45, pad=3, loc="left", color=NAVY)

    pdf_path = save_pdf(fig, "fig_app_gpu_samplers_akita.pdf")
    verify_and_render_png(pdf_path)


def main() -> None:
    apply_style()
    gen_gpu1_dse_ptxas()
    gen_gpu2_xor_tma()
    gen_gpu3_lookahead_boundaries()
    gen_gpu4_hotl_ergodicity_sets()
    gen_gpu5_forensic_hygiene()
    gen_gpu6_samplers_akita()
    print(f"All 6 Part I GPUsim Dirty-Q&A figures built and verified in {OUT_FIG_DIR} + {PNG_OUT_DIR}.")


if __name__ == "__main__":
    main()
