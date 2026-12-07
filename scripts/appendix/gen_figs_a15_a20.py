#!/usr/bin/env python3
"""Generate publication-grade vector PDFs for Slice 3 (A-15 .. A-20, Part II: Tab-RD)."""

from __future__ import annotations

import sys
from pathlib import Path

from matplotlib.patches import FancyBboxPatch
import matplotlib.pyplot as plt
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from plot_style import (  # noqa: E402
    BLUE,
    BORDER,
    CRIMSON,
    DEEP_NAVY,
    INK,
    NAVY,
    ORANGE,
    PURPLE,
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


# -----------------------------------------------------------------------------
# 1. A-15: Active-Knee L1 MAE & 11-Workload MAE Summary Bar Inset
# -----------------------------------------------------------------------------
def make_fig_a15() -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(4.95, 1.80), gridspec_kw={"width_ratios": [1.04, 1.0], "wspace": 0.48}
    )

    methods = ["Tab-RD\n(Ours)", "HRD", "STM", "Tab-IC", "Tab-Base"]
    colors = [TEAL, "#94A3B8", "#CBD5E1", "#CBD5E1", "#FCA5A5"]
    y = np.arange(len(methods))[::-1]

    # Panel (a): 128B-2KB Active-Knee MAE (exact Table 3.5 arithmetic)
    mae_knee = [0.020, 0.123, 0.136, 0.237, 0.355]
    bars1 = ax1.barh(y, mae_knee, height=0.58, color=colors, edgecolor="white", linewidth=0.6, zorder=3)
    clean_ax(ax1, grid_axis="x")
    ax1.set_yticks(y)
    ax1.set_yticklabels(methods, fontsize=8.4, fontweight="bold")
    ax1.set_xlim(0, 0.79)
    ax1.set_xlabel("Active-Knee L1 MAE (128B–2KB)", fontsize=8.2)
    ax1.set_title("(a) Suite Active-Knee L1 MAE", fontsize=8.8, color=NAVY, pad=4)

    for bar, val, m in zip(bars1, mae_knee, methods):
        weight = "bold" if "Tab-RD" in m else "normal"
        col = TEAL if "Tab-RD" in m else INK
        suffix = " (Best)" if "Tab-RD" in m else (" [6.2x]" if m == "HRD" else (" [6.8x]" if m == "STM" else ""))
        ax1.text(
            val + 0.007,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}{suffix}",
            va="center",
            ha="left",
            fontsize=7.0,
            fontweight=weight,
            color=col,
        )

    ax1.text(
        0.775,
        3.92,
        "6.2x lower vs. HRD\n6.8x lower vs. STM",
        ha="right",
        va="center",
        fontsize=6.05,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.65),
        zorder=5,
    )

    # Panel (b): 11-Workload MAE (excl. 631 init outlier, Table 3.6)
    mae_11 = [0.142, 0.177, 0.194, 0.212, 0.322]
    bars2 = ax2.barh(y, mae_11, height=0.58, color=colors, edgecolor="white", linewidth=0.6, zorder=3)
    clean_ax(ax2, grid_axis="x")
    ax2.set_yticks(y)
    ax2.set_yticklabels(["Tab-RD", "HRD", "STM", "Tab-IC", "Tab-Base"], fontsize=8.2, fontweight="bold")
    ax2.set_xlim(0, 0.65)
    ax2.set_xlabel("11-Workload L1 MAE (no 631)", fontsize=8.2)
    ax2.set_title("(b) Per-App MAE & Win Rate", fontsize=8.8, color=NAVY, pad=4)

    for bar, val, m in zip(bars2, mae_11, methods):
        weight = "bold" if "Tab-RD" in m else "normal"
        col = TEAL if "Tab-RD" in m else INK
        ax2.text(
            val + 0.006,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            ha="left",
            fontsize=7.1,
            fontweight=weight,
            color=col,
        )

    ax2.text(
        0.635,
        3.60,
        "Beats HRD on\n9 / 12 Workloads",
        ha="right",
        va="center",
        fontsize=6.05,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.18", facecolor=SOFT_BLUE, edgecolor=NAVY, linewidth=0.65),
        zorder=5,
    )
    fig.subplots_adjust(left=0.14, right=0.985, top=0.87, bottom=0.19)

    save_pdf(fig, "fig_app_a15_l1_win_summary.pdf")


# -----------------------------------------------------------------------------
# 2. A-16: Signed Read-Latency Curves Across L1 Sizes (Thesis Fig. 3.2b / Tbl 3.3)
# -----------------------------------------------------------------------------
def make_fig_a16() -> None:
    fig, ax = plt.subplots(figsize=(4.50, 2.24))

    sizes = ["128B", "256B", "512B", "1KB", "2KB", "4KB", "8KB", "16KB"]
    x = np.arange(len(sizes))

    ref = np.array([37.41, 36.89, 36.03, 33.44, 25.24, 2.14, 2.14, 2.14])
    tab_base = np.array([38.78, 39.02, 39.40, 39.85, 39.33, 4.80, 4.77, 4.77])
    tab_rd = np.array([38.95, 37.68, 36.64, 35.98, 33.34, 4.81, 4.80, 4.80])
    tab_ic = np.array([29.66, 29.70, 29.23, 25.96, 17.34, 3.63, 3.62, 3.62])
    hrd = np.array([34.40, 34.03, 33.62, 33.21, 31.56, 2.41, 2.13, 2.13])
    stm = np.array([41.85, 40.65, 39.33, 37.62, 33.67, 2.49, 2.49, 2.49])

    ax.fill_between(x[:5], tab_ic[:5], ref[:5], color=ORANGE, alpha=0.13, zorder=1)
    ax.fill_between(x[5:], ref[5:], tab_ic[5:], color=CRIMSON, alpha=0.14, zorder=1)
    ax.axvline(4.5, color=SLATE, linestyle=":", linewidth=0.95, alpha=0.75, zorder=2)

    ax.plot(x, ref, "-o", color=INK, linewidth=1.95, markersize=4.4, label="Ref (11.93 μs)", zorder=6)
    ax.plot(x, tab_rd, "-s", color=TEAL, linewidth=2.0, markersize=4.3, label="Tab-RD (1.37 μs knee)", zorder=7)
    ax.plot(x, hrd, "--^", color="#94A3B8", linewidth=1.15, markersize=3.4, label="HRD (12.07 μs)", zorder=4)
    ax.plot(x, stm, "-.", color="#CBD5E1", linewidth=1.05, label="STM (13.80 μs)", zorder=3)
    ax.plot(x, tab_base, ":", color="#FCA5A5", linewidth=1.2, label="Tab-Base (17.83 μs)", zorder=3)
    ax.plot(x, tab_ic, "--P", color=ORANGE, linewidth=1.7, markersize=4.2, label="Tab-IC (12.38 μs cancel)", zorder=5)

    clean_ax(ax, grid_axis="both")
    ax.set_xticks(x)
    ax.set_xticklabels(sizes, fontsize=9.14, fontweight="bold")
    ax.set_ylim(-1.0, 49.4)
    ax.set_ylabel("Geomean Read Latency (μs)", fontsize=8.45)

    ax.text(1.85, 46.8, "Active Knee (128B–2KB)", fontsize=8.64, fontweight="bold", color=NAVY, ha="center")
    ax.text(6.0, 46.8, "Warm Plateau (≥4KB)", fontsize=8.64, fontweight="bold", color=NAVY, ha="center")

    ax.annotate(
        "Tab-RD Closest in Knee\n1.37 μs MAE (≤1KB)",
        xy=(2.38, 36.39),
        xytext=(4.62, 38.0),
        fontsize=8.37,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.68),
        arrowprops=dict(
            arrowstyle="->",
            color=TEAL,
            lw=0.9,
            shrinkB=1.5,
            connectionstyle="arc3,rad=0.24",
        ),
        zorder=8,
    )

    ax.annotate(
        "Tab-IC: −23% drain",
        xy=(2.2, 27.6),
        xytext=(0.18, 14.8),
        fontsize=8.37,
        fontweight="bold",
        color="#B45309",
        bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.68),
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.85, connectionstyle="arc3,rad=-0.15"),
        zorder=8,
    )

    ax.annotate(
        "+69% @ ≥4KB\ncancels −23%!",
        xy=(5.5, 3.62),
        xytext=(4.78, 16.5),
        fontsize=8.37,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_RED, edgecolor=CRIMSON, linewidth=0.68),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85, connectionstyle="arc3,rad=0.12"),
        zorder=8,
    )

    leg = ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.025, 0.03),
        ncol=2,
        fontsize=5.4,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        handlelength=1.05,
        columnspacing=0.32,
        handletextpad=0.22,
        borderpad=0.16,
    )
    leg.set_zorder(9)

    save_pdf(fig, "fig_app_a16_signed_lat_l2.pdf")


# -----------------------------------------------------------------------------
# 3. A-17: 631.deepsjeng_s Collapse + Cumulative RD Curve Extended to 2 MB
# -----------------------------------------------------------------------------
def make_fig_a17() -> None:
    fig = plt.figure(figsize=(4.42, 3.98))
    gs = fig.add_gridspec(3, 2, height_ratios=[0.38, 1.05, 1.36], hspace=0.82, wspace=0.46)

    # Top causal flow banner spanning both columns (zero border collision)
    ax_flow = fig.add_subplot(gs[0, :])
    ax_flow.set_xlim(0, 100)
    ax_flow.set_ylim(0, 10)
    ax_flow.axis("off")

    steps = [
        (0.4, 22.8, "+4B Write Sweep\n15/16 Hits ($\\mathrm{RD}_0{=}0$)", SOFT_BLUE, NAVY),
        (25.4, 23.0, "Fixed Context\nOp=1, Size=4, PC", SOFT_SLATE, SLATE),
        (50.6, 24.4, "OOD Decimal Addr\nCorrupts $P(\\mathrm{RD}\\mid\\dots)$", SOFT_WARN, "#B45309"),
        (77.2, 22.4, "88% Path-0 RFO\n+ Dirty-WB Storm", SOFT_RED, CRIMSON),
    ]
    for x0, w, txt, bg, fg in steps:
        box = FancyBboxPatch(
            (x0, 0.8),
            w,
            8.4,
            boxstyle="round,pad=0.18,rounding_size=0.8",
            facecolor=bg,
            edgecolor=fg if fg != "#B45309" else ORANGE,
            linewidth=0.8,
        )
        ax_flow.add_patch(box)
        ax_flow.text(x0 + w / 2, 5.0, txt, ha="center", va="center", fontsize=6.45, fontweight="bold", color=fg)

    for xa in [23.4, 48.6, 75.2]:
        ax_flow.annotate(
            "",
            xy=(xa + 1.9, 5.0),
            xytext=(xa, 5.0),
            arrowprops=dict(arrowstyle="-|>,head_width=0.20,head_length=0.28", color=SLATE, lw=0.95),
        )

    # Middle-Left: 631.deepsjeng_s L1 Miss Ratio
    ax_m = fig.add_subplot(gs[1, 0])
    m_names = ["Ref", "Tab-Base", "Tab-RD", "Tab-IC", "HRD", "STM"]
    m_vals = [0.063, 0.878, 0.879, 0.498, 0.063, 0.061]
    m_cols = [INK, CRIMSON, CRIMSON, ORANGE, BLUE, PURPLE]
    xm = np.arange(len(m_names))
    bm = ax_m.bar(xm, m_vals, width=0.60, color=m_cols, edgecolor="white", linewidth=0.5, zorder=3)
    clean_ax(ax_m, grid_axis="y")
    ax_m.set_xticks(xm)
    ax_m.set_xticklabels(m_names, fontsize=6.4, fontweight="bold", rotation=22, ha="right", rotation_mode="anchor")
    ax_m.tick_params(axis="x", pad=1.2)
    ax_m.set_ylim(0, 1.14)
    ax_m.set_ylabel("L1 Miss Ratio", fontsize=8.3, labelpad=1.5)
    ax_m.set_title("(a) L1 Miss Ratio", fontsize=8.6, color=NAVY, pad=3.5)
    for idx_m, (b, v) in enumerate(zip(bm, m_vals)):
        dx = -0.20 if idx_m == 1 else (0.20 if idx_m == 2 else (-0.16 if idx_m == 4 else (0.16 if idx_m == 5 else 0.0)))
        ax_m.text(b.get_x() + b.get_width() / 2 + dx, v + 0.025, f"{v:.3f}", ha="center", va="bottom", fontsize=6.15, fontweight="bold")

    # Middle-Right: 631.deepsjeng_s Read Latency (us)
    ax_l = fig.add_subplot(gs[1, 1])
    l_vals = [24.82, 38.27, 38.28, 23.47, 24.82, 7.20]
    l_cols = [INK, CRIMSON, ORANGE, SLATE, BLUE, CRIMSON]
    bl = ax_l.bar(xm, l_vals, width=0.60, color=l_cols, edgecolor="white", linewidth=0.5, zorder=3)
    clean_ax(ax_l, grid_axis="y")
    ax_l.set_xticks(xm)
    ax_l.set_xticklabels(m_names, fontsize=6.4, fontweight="bold", rotation=22, ha="right", rotation_mode="anchor")
    ax_l.tick_params(axis="x", pad=1.2)
    ax_l.set_ylim(0, 48.5)
    ax_l.set_ylabel("Read Latency (μs)", fontsize=8.1, labelpad=1.5)
    ax_l.set_title("(b) Read Latency (+54%)", fontsize=8.6, color=NAVY, pad=3.5)
    for idx_l, (b, v) in enumerate(zip(bl, l_vals)):
        dx = -0.16 if idx_l == 1 else (0.16 if idx_l == 2 else 0.0)
        ax_l.text(b.get_x() + b.get_width() / 2 + dx, v + 0.9, f"{v:.1f}", ha="center", va="bottom", fontsize=6.3, fontweight="bold")

    # Bottom spanning: Cumulative RD Capture Curve (Table 4.9 -> 2 MB Fenwick extension)
    ax_c = fig.add_subplot(gs[2, :])
    rd_labels = ["0", "1", "2", "4", "8", "16", "32", "64\n4K", "512\n32K", "4K\n256K", "32K\n2M"]
    xc = np.arange(len(rd_labels))
    mean_tbl39 = [28.9, 39.9, 44.9, 58.1, 68.4, 79.9, 87.5, 94.7]
    min_tbl39 = [2.3, 5.0, 9.8, 21.3, 37.5, 57.7, 77.0, 87.3]
    max_tbl39 = [100.0] * 8
    ext_mean = [94.7, 97.6, 99.1, 99.8]

    ax_c.axvspan(-0.3, 7.0, color=SOFT_TEAL, alpha=0.55, zorder=0)
    ax_c.axvspan(7.0, 10.3, color=SOFT_BLUE, alpha=0.55, zorder=0)
    ax_c.axvline(7.0, color=TEAL, linestyle="--", linewidth=1.1, zorder=2)

    ax_c.fill_between(xc[:8], min_tbl39, max_tbl39, color=TEAL, alpha=0.14, label="12-App Min–Max Band", zorder=1)
    ax_c.plot(xc[:8], mean_tbl39, "-o", color=TEAL, linewidth=2.0, markersize=4.4, label="Measured 10M Mean", zorder=4)
    ax_c.plot(xc[7:], ext_mean, "--s", color=NAVY, linewidth=1.8, markersize=4.2, label="Log-Far Fenwick Extension", zorder=4)

    clean_ax(ax_c, grid_axis="both")
    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(rd_labels, fontsize=6.45, fontweight="bold")
    ax_c.set_ylim(0, 109)
    ax_c.set_ylabel("Finite Reuse (%)", fontsize=8.5, labelpad=1.5)
    ax_c.set_xlabel("0-Based Reuse Distance RD₀ (64B Cache Blocks / Capacity)", fontsize=8.5)
    ax_c.set_title("(c) Cumulative RD Capture & Log-Far Fenwick Stack", fontsize=8.7, color=NAVY, pad=4)

    ax_c.annotate(
        "28.9% at RD₀=0",
        xy=(0, 28.9),
        xytext=(0.45, 9.5),
        fontsize=7.2,
        fontweight="bold",
        color=TEAL,
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.8),
    )
    ax_c.annotate(
        "94.7% ≤ 64 (4KB)\nExact-Near (1..64)",
        xy=(7, 94.7),
        xytext=(2.3, 82.0),
        fontsize=7.3,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.20", facecolor="white", edgecolor=TEAL, linewidth=0.65),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85),
    )
    ax_c.text(
        8.68,
        74.5,
        "Log-Far [2ᵏ, 2ᵏ⁺¹)\n+ O(log M)/acc Fenwick\n(vs. O(M)/acc scan)",
        ha="center",
        va="center",
        fontsize=6.45,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor=NAVY, linewidth=0.65),
    )
    ax_c.legend(loc="lower right", fontsize=6.4, frameon=True, facecolor="white", edgecolor=BORDER)
    fig.subplots_adjust(left=0.115, right=0.985, top=0.965, bottom=0.105)
    ax_flow.set_position([0.015, 0.845, 0.97, 0.135])

    save_pdf(fig, "fig_app_a17_deepsjeng_scaling.pdf")


# -----------------------------------------------------------------------------
# 4. A-18: 3-Tier Uncore Hardware Parameter Sweep Validity Chart
# -----------------------------------------------------------------------------
def make_fig_a18() -> None:
    fig, ax = plt.subplots(figsize=(3.75, 4.10))

    knobs = [
        "L1 Size ≤ 4KB\n(64B Lines)",
        "Set Assoc.\n(2 / 4 / 8-Way)",
        "8-Entry WB &\nBurst DDR3",
        "LRU / PLRU /\nFIFO (≤64 Blk)",
        "MSHR & Sparse\nCompute (ΔIC=1)",
        "Cache > 4KB\n(256KB Local L2)",
        "SRRIP / Hawkeye\n(>64-Blk Scans)",
        "32B / 128B\nLine Sizes",
        "SPP / Bingo /\nBERTI Prefetch",
    ][::-1]

    # Capped at 74% for Unsupported so right-aligned tier badge has zero overlap!
    vals = [2.0, 4.9, 4.1, 4.9, 12.0, 18.1, 32.0, 74.0, 74.0][::-1]
    labels = [
        "0.020 MAE (Supported)",
        "0.020 MAE / 4.9% Filter",
        "1.37–2.72 μs MAE",
        "4.9% 4KB Filter Err",
        "+12.0% Lat (ΔIC=1)",
        "+18.1% Local L2 Err",
        "Scan Flushes Slot 64",
        "No Sector Mask",
        "No Spatial ΔAddr",
    ][::-1]
    cols = ([TEAL] * 4 + [ORANGE] * 3 + [CRIMSON] * 2)[::-1]

    y = np.arange(len(knobs))

    ax.axhspan(4.5, 8.55, color=SOFT_TEAL, alpha=0.65, zorder=0)
    ax.axhspan(1.5, 4.5, color=SOFT_WARN, alpha=0.65, zorder=0)
    ax.axhspan(-0.55, 1.5, color=SOFT_RED, alpha=0.65, zorder=0)

    bars = ax.barh(y, vals, height=0.58, color=cols, edgecolor="white", linewidth=0.6, zorder=3)
    clean_ax(ax, grid_axis="x")
    ax.axvline(10.0, color=TEAL, linestyle="--", linewidth=0.85, alpha=0.8, zorder=2)
    ax.axvline(25.0, color=ORANGE, linestyle="--", linewidth=0.85, alpha=0.8, zorder=2)

    ax.set_yticks(y)
    ax.set_yticklabels(knobs, fontsize=8.45, fontweight="bold")
    ax.set_xlim(0, 122)
    ax.set_xticks([10, 25, 50, 74])
    ax.set_xticklabels(["10%", "25%", "50%", "Invalid"], fontsize=7.15)
    ax.set_xlabel("Replay Distortion / Validity Bound", fontsize=7.95)

    for b, v, lbl, c in zip(bars, vals, labels, cols):
        if v < 50:
            bg_tint = SOFT_TEAL if c == TEAL else SOFT_WARN
            ax.text(
                v + 1.8,
                b.get_y() + b.get_height() / 2,
                lbl,
                va="center",
                ha="left",
                fontsize=7.3,
                fontweight="bold",
                color=c if c != ORANGE else "#B45309",
                bbox=dict(boxstyle="round,pad=0.07", facecolor=bg_tint, edgecolor="none", alpha=0.92),
                zorder=5,
            )
        else:
            ax.text(
                37.0,
                b.get_y() + b.get_height() / 2,
                lbl,
                va="center",
                ha="center",
                fontsize=7.6,
                fontweight="bold",
                color="white",
            )

    # Unobstructed right-edge tier labels
    ax.text(119.5, 8.12, "SUPPORTED", ha="right", va="center", fontsize=7.3, fontweight="bold", color=TEAL)
    ax.text(119.5, 4.12, "DEGRADED", ha="right", va="center", fontsize=7.3, fontweight="bold", color="#B45309")
    ax.text(119.5, 1.12, "UNSUPPORTED", ha="right", va="center", fontsize=7.3, fontweight="bold", color=CRIMSON)
    fig.subplots_adjust(left=0.35, right=0.985, top=0.935, bottom=0.10)

    save_pdf(fig, "fig_app_a18_knob_validity.pdf")


# -----------------------------------------------------------------------------
# 5. A-19: Keyed 4 KB Page-Permutation Schematic & Mattson Invariance Proof
# -----------------------------------------------------------------------------
def make_fig_a19() -> None:
    fig = plt.figure(figsize=(4.35, 3.92))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.56, 1.0], hspace=0.26)

    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.0, 101.0)
    ax.axis("off")

    # Top Privacy Guard Banner (concise & clean)
    ax.add_patch(
        FancyBboxPatch(
            (3.0, 84.5),
            94.0,
            12.5,
            boxstyle="round,pad=0.2,rounding_size=0.9",
            facecolor=SOFT_SLATE,
            edgecolor=BORDER,
            lw=0.75,
        )
    )
    ax.text(
        50,
        90.75,
        "Privacy Guards:  (1) 5% Bootstrap DCR Critic ($Q_{\\delta}$)  •  (2) Strip PC Column",
        ha="center",
        va="center",
        fontsize=6.6,
        fontweight="bold",
        color=INK,
    )

    # Principle 2 Delta Spotlight: Spotlight ONLY [47:12] Page Prefix -> Keyed π_K; dim unchanged 12b Intra-Page Offset!
    ax.text(3.5, 79.8, "Stack-Reconstructed 48-Bit Address $\\hat{A}_t$ (4096 B Page = 64 × 64B):", fontsize=7.4, fontweight="bold", color=INK)

    # Left Delta Column (Spotlighted!)
    ax.add_patch(FancyBboxPatch((3.5, 62.8), 50.0, 13.8, boxstyle="round,pad=0.18,rounding_size=0.85", facecolor=SOFT_RED, edgecolor=CRIMSON, lw=0.95))
    ax.text(28.5, 69.7, "Page Prefix ⌊$\\hat{A}_t / 4096$⌋ [47:12]\n(5.3% Path-0 Leak Risk)", ha="center", va="center", fontsize=7.0, fontweight="bold", color=CRIMSON)

    ax.add_patch(FancyBboxPatch((3.5, 42.0), 50.0, 13.8, boxstyle="round,pad=0.2,rounding_size=1.0", facecolor=SOFT_BLUE, edgecolor=NAVY, lw=1.05))
    ax.text(28.5, 48.9, "Keyed Bijection $\\pi_K$ (Delta)\n128-bit AES / SipHash PRP", ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY)

    ax.add_patch(FancyBboxPatch((3.5, 22.0), 50.0, 13.0, boxstyle="round,pad=0.18,rounding_size=0.85", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=1.0))
    ax.text(28.5, 28.5, "Permuted Page $\\pi_K$(⌊$\\hat{A}_t / 4096$⌋)\n0% Virtual Prefix Leakage!", ha="center", va="center", fontsize=7.2, fontweight="bold", color=TEAL)

    ax.annotate("", xy=(28.5, 56.2), xytext=(28.5, 62.5), arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=1.15))
    ax.annotate("", xy=(28.5, 35.4), xytext=(28.5, 41.7), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.15))

    # Right Unchanged Pass-Through Region (Muted Single Card — Zero Redundant Clones!)
    ax.add_patch(FancyBboxPatch((56.0, 22.0), 40.5, 54.4, boxstyle="round,pad=0.2,rounding_size=1.0", facecolor=SOFT_SLATE, edgecolor=BORDER, lw=0.75, linestyle="--"))
    ax.text(76.25, 62.0, "Unchanged Pass-Through\nBits [11:0] ($\\hat{A}_t$ mod 4096)", ha="center", va="center", fontsize=7.4, fontweight="bold", color=SLATE)
    ax.text(76.25, 46.5, "• Line $\\ell_t$ [11:6] (0..63)\n• Byte Offset [5:0]", ha="center", va="center", fontsize=7.5, color=SLATE)
    ax.text(76.25, 31.0, "Preserves 64B alignment\n& intra-page locality", ha="center", va="center", fontsize=7.4, fontweight="bold", color=TEAL)

    # Crisp 1-Line Invariance Proof Strip
    ax.add_patch(
        FancyBboxPatch(
            (3.0, 2.0),
            94.0,
            15.0,
            boxstyle="round,pad=0.22,rounding_size=0.95",
            facecolor="#F0FDF4",
            edgecolor=TEAL,
            lw=0.95,
        )
    )
    ax.text(
        50,
        9.5,
        "$B'_t = 64\\cdot\\pi_K(P_t) + \\ell_t$  ⇒  $\\mathrm{RD}'_t \\equiv \\mathrm{RD}_t$  (0.000 MRC Error)",
        ha="center",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color=DEEP_NAVY,
    )

    # Bottom subplot: Quantitative comparison across sharing modes (zero legend collision!)
    ax2 = fig.add_subplot(gs[1])
    modes = ["Raw 10M\nPin Trace", "Block-Hashed\n10M Trace", "Default\nTab-RD (1M)", "Hardened\nTab-RD + $\\pi_K$"]
    xm = np.arange(len(modes))
    width = 0.34

    addr_leak = [100.0, 0.0, 5.3, 0.0]
    loop_iso = [100.0, 100.0, 0.0, 0.0]

    b1 = ax2.bar(xm - width / 2, addr_leak, width, color=CRIMSON, label="Raw VA Prefix Exposure (%)", zorder=3)
    b2 = ax2.bar(xm + width / 2, loop_iso, width, color=ORANGE, label="1:1 Loop-Graph Isomorphism (%)", zorder=3)

    clean_ax(ax2, grid_axis="y")
    ax2.set_xticks(xm)
    ax2.set_xticklabels(modes, fontsize=7.6, fontweight="bold")
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("Exposure (%)", fontsize=7.8)
    ax2.set_title("Why Raw Hashing Fails vs. Hardened Tab-RD (10x Faster + 0% Leak)", fontsize=7.8, color=NAVY, pad=5)

    for bars_grp, dx in [(b1, -0.028), (b2, 0.028)]:
        for b in bars_grp:
            v = b.get_height()
            ax2.text(
                b.get_x() + b.get_width() / 2 + dx,
                v + 2.2,
                f"{v:.1f}%" if v == 5.3 else f"{int(v)}%",
                ha="center",
                va="bottom",
                fontsize=6.4,
                fontweight="bold",
                color=TEAL if v == 0 else INK,
            )

    ax2.annotate(
        "0% VA Leak + 0% Loop Graph\n+ 10x Replay + 0.020 MAE!",
        xy=(3.0, 6.0),
        xytext=(1.75, 42.0),
        fontsize=7.3,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85, connectionstyle="arc3,rad=-0.12"),
    )

    ax2.legend(loc="upper right", fontsize=6.6, frameon=True, facecolor="white", edgecolor=BORDER)

    fig.subplots_adjust(left=0.145, right=0.985, top=0.97, bottom=0.10)
    ax.set_position([0.015, 0.44, 0.97, 0.53])
    ax2.set_position([0.145, 0.085, 0.84, 0.285])
    save_pdf(fig, "fig_app_a19_privacy_pagehash.pdf")


# -----------------------------------------------------------------------------
# 6. A-20: Accuracy-Cost Pareto & Producer vs. Vendor Break-Even Economics
# -----------------------------------------------------------------------------
def make_fig_a20() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.80, 3.88), gridspec_kw={"height_ratios": [1.05, 1.05], "hspace": 0.56}
    )

    pts = [
        ("HRD\n(54.6s CPU)", 54.63 / 60.0, 0.123, BLUE, "^", (0.95, 0.205)),
        ("STM\n(4m 03s CPU)", 243.31 / 60.0, 0.136, PURPLE, "D", (1.95, 0.308)),
        ("Tab-Base (19 tok)\n(2h 00m)", 120.17, 0.355, CRIMSON, "v", (22.0, 0.355)),
        ("Tab-IC (27 tok)\n(3h 12m)", 191.63, 0.237, ORANGE, "P", (62.0, 0.238)),
        ("Tab-RD (21 tok)\n(2h 44m, 0.020 MAE)", 163.70, 0.020, TEAL, "s", (48.0, 0.095)),
    ]

    ax1.plot([54.63 / 60.0, 163.70], [0.123, 0.020], "--", color=TEAL, lw=1.2, alpha=0.7, zorder=2)

    for label, t_min, mae, col, mk, txt_pos in pts:
        sz = 68 if "Tab-RD" in label else 48
        ax1.scatter([t_min], [mae], s=sz, color=col, marker=mk, edgecolors="white", linewidths=0.7, zorder=5)
        ax1.annotate(
            label,
            xy=(t_min, mae),
            xytext=txt_pos,
            fontsize=7.1,
            fontweight="bold" if "Tab-RD" in label else "normal",
            color=col if col != ORANGE else "#B45309",
            arrowprops=dict(arrowstyle="->", color=col, lw=0.75),
            zorder=6,
        )

    # Roadmap star separated cleanly above Pareto line
    ax1.scatter([13.5], [0.020], s=62, facecolors="white", edgecolors=TEAL, marker="*", linewidths=1.3, zorder=6)
    ax1.annotate(
        "",
        xy=(15.0, 0.020),
        xytext=(145.0, 0.020),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.1, ls=":"),
        zorder=4,
    )
    ax1.annotate(
        "11-Tok + LoRA Roadmap\n(~12–15m, 21→11 tok)",
        xy=(13.5, 0.020),
        xytext=(17.5, 0.188),
        ha="center",
        fontsize=7.0,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.18", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.65),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.75),
        zorder=7,
    )

    clean_ax(ax1, grid_axis="both")
    ax1.set_xscale("log")
    ax1.set_xlim(0.6, 320.0)
    ax1.set_ylim(-0.025, 0.430)
    ax1.set_yticks([0.0, 0.1, 0.2, 0.3, 0.4])
    ax1.set_xticks([1, 5, 15, 60, 180])
    ax1.set_xticklabels(["1 min", "5 min", "15 min", "1 hr", "3 hr"], fontsize=8.64, fontweight="bold")
    ax1.set_ylabel("Active L1 MAE", fontsize=7.8)
    ax1.set_title("(a) Synthesis Cost vs. Active L1 Accuracy Pareto (6.2x–6.8x Jump)", fontsize=8.7, color=NAVY, pad=6)

    # Bottom subplot: Producer vs. Vendor Wall-Clock Break-Even
    n = np.linspace(0, 120, 241)
    raw_10m = 2.25 * n
    producer_tabrd = 163.7 + 0.225 * n
    vendor_tabrd = 0.225 * n
    vitabeta_inhouse = 2.25 + 0.244 * n

    ax2.axvspan(60, 100, color=SOFT_WARN, alpha=0.65, zorder=0)
    ax2.plot(n, raw_10m, "-", color=CRIMSON, lw=1.8, label="Raw 10M gem5 (Blocked at boundary!)", zorder=4)
    ax2.plot(n, producer_tabrd, "-", color=NAVY, lw=1.85, label="Tab-RD Total (Producer 2h44m + 10x gem5)", zorder=5)
    ax2.plot(n, vendor_tabrd, "-", color=TEAL, lw=2.1, label="External Vendor (0s Train, 10x Fast from n=1!)", zorder=6)
    ax2.plot(n, vitabeta_inhouse, "--", color=PURPLE, lw=1.55, label="In-House VitaBeta (Part III: $n_{\\mathrm{break}} = 2$)", zorder=4)

    clean_ax(ax2, grid_axis="both")
    ax2.set_xlim(0, 120)
    ax2.set_ylim(0, 340)
    ax2.set_yticks([0, 100, 200, 300])
    ax2.set_xlabel("Number of Swept gem5 Uncore Configurations (n)", fontsize=8.4)
    ax2.set_ylabel("Wall-Clock (min)", fontsize=7.8)
    ax2.set_title("(b) Privacy Boundary Economics (0s Vendor Cost) vs. In-House Break-Even", fontsize=8.5, color=NAVY, pad=6)

    ax2.annotate(
        "Single-Org Break-Even\n$n_{\\mathrm{break}} = 60$–$100$ sweeps",
        xy=(80.8, 181.9),
        xytext=(68.0, 258.0),
        fontsize=7.2,
        fontweight="bold",
        color="#9A3412",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="white", edgecolor=ORANGE, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.85),
        zorder=7,
    )

    ax2.annotate(
        "Across Privacy Boundary: 0s vendor GPU cost\n(Raw 10M blocked; VitaBeta n=2 in-house)",
        xy=(35.0, 7.9),
        xytext=(52.0, 56.0),
        fontsize=7.0,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.18", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.7),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.85),
        zorder=7,
    )

    leg = ax2.legend(
        loc="upper left",
        fontsize=6.1,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        handlelength=1.35,
        borderpad=0.18,
    )
    leg.set_zorder(10)
    fig.subplots_adjust(left=0.145, right=0.985, top=0.92, bottom=0.10)

    save_pdf(fig, "fig_app_a20_tabrd_economics.pdf")


def main() -> None:
    apply_style()
    make_fig_a15()
    make_fig_a16()
    make_fig_a17()
    make_fig_a18()
    make_fig_a19()
    make_fig_a20()
    print("All 6 polished vector PDFs (A-15 .. A-20) generated successfully.")


if __name__ == "__main__":
    main()
