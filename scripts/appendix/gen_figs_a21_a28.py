#!/usr/bin/env python3
"""Generate publication-grade vector figures for Final Defense Appendix Slice 4 (A-21 .. A-28).

Covers Part III: VitaBeta (Thesis Chapter 4) Q&A Appendix Pages 125..132.
Strictly uses verified Thesis Chapter 4 / unified defense numbers and shared plot_style.py.
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import (
    NAVY,
    DEEP_NAVY,
    TEAL,
    ORANGE,
    BRIGHT_ORANGE,
    BLUE,
    CRIMSON,
    PURPLE,
    SLATE,
    MUTED,
    LIGHT_BG,
    SOFT_SLATE,
    SOFT_TEAL,
    SOFT_WARN,
    SOFT_RED,
    SOFT_BLUE,
    BORDER,
    INK,
    apply_style,
    clean_ax,
    save_pdf,
)


# =============================================================================
# A-21: Pre-Training Source Sensitivity (Table 4.6) Grouped Bar Chart
# =============================================================================
def gen_a21_portability_source() -> None:
    fig, ax = plt.subplots(figsize=(4.45, 2.08))
    clean_ax(ax, "y")

    metrics = ["IPC Err", "Cache Miss", "Cache Lat", "TLB Miss"]
    x = np.arange(len(metrics))
    w = 0.26

    astar = [3.22, 2.63, 1.78, 3.66]   # astar-313B (SPEC06, 1.97x)
    bfs10 = [3.46, 2.37, 1.93, 3.28]   # bfs-10 (GAP Default, 1.95x)
    gcc13 = [3.23, 2.46, 2.09, 2.79]   # gcc-13B (SPEC17, 1.99x)

    b1 = ax.bar(x - w, astar, width=w, color=BLUE, edgecolor=INK, linewidth=0.55,
                label="astar-313B (SPEC06, 1.97x)", zorder=3)
    b2 = ax.bar(x, bfs10, width=w, color=TEAL, edgecolor=INK, linewidth=0.55,
                label="bfs-10 (GAP Def., 1.95x)", zorder=3)
    b3 = ax.bar(x + w, gcc13, width=w, color=ORANGE, edgecolor=INK, linewidth=0.55,
                label="gcc-13B (SPEC17, 1.99x)", zorder=3)

    for bars, col, dx in [(b1, BLUE, -0.02), (b2, TEAL, 0.0), (b3, ORANGE, 0.02)]:
        for r in bars:
            v = r.get_height()
            ax.text(
                r.get_x() + r.get_width() / 2.0 + dx,
                v + 0.08,
                f"{v:.2f}",
                ha="center",
                va="bottom",
                fontsize=6.25,
                fontweight="bold",
                color=col if col != ORANGE else "#B45309",
            )

    # Highlight the 0.23 pp max IPC spread bracket over IPC Err
    ax.plot([-w, w], [4.38, 4.38], color=NAVY, linewidth=1.0, zorder=4)
    ax.plot([-w, -w], [4.16, 4.38], color=NAVY, linewidth=1.0, zorder=4)
    ax.plot([w, w], [4.16, 4.38], color=NAVY, linewidth=1.0, zorder=4)
    ax.text(
        0.38,
        4.54,
        "Max IPC Spread = 0.23 pp\n(3.22% vs. 3.46%)",
        ha="center",
        va="bottom",
        fontsize=7.7,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.17", facecolor=SOFT_BLUE, edgecolor=NAVY, linewidth=0.6),
        zorder=5,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontweight="bold", fontsize=8.4)
    ax.set_ylabel("Geomean Error (%)", fontsize=8.8)
    ax.set_ylim(0, 7.65)
    ax.set_xlim(-0.60, 3.55)
    ax.set_yticks([0, 1.5, 3.0, 4.5, 6.0])
    ax.legend(
        loc="upper center",
        ncol=3,
        fontsize=6.35,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        borderpad=0.20,
        columnspacing=0.45,
        handletextpad=0.25,
        handlelength=0.95,
    )
    fig.subplots_adjust(left=0.125, right=0.988, top=0.96, bottom=0.14)

    save_pdf(fig, "fig_app_a21_portability_source.pdf")


# =============================================================================
# A-22: 8-Backbone Error-vs-Prep Pareto & Latency/Variance Advantage
# =============================================================================
def gen_a22_backbone_cpd() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.50, 4.28), gridspec_kw={"height_ratios": [1.22, 0.98], "hspace": 0.48}
    )

    # Top subplot: Error-vs-Prep Pareto across all 8 real backbones (symlog x-axis)
    clean_ax(ax1, "both")
    ax1.set_xscale("symlog", linthresh=1.0, linscale=1.15)

    # Zero-retrain / fast CPU-GPU front
    ax1.scatter([0.0], [2.78], s=60, marker="D", color=BLUE, edgecolor=INK, linewidth=0.75, zorder=6)
    ax1.scatter([0.50], [3.70], s=74, marker="*", color=TEAL, edgecolor=INK, linewidth=0.75, zorder=6)

    # 36.88h Custom SFT cluster (6 retrained models)
    sft_models = [
        ("SAITS", 2.82, PURPLE),
        ("ImputeFormer (SFT)", 2.95, NAVY),
        ("TimeMixer", 3.68, SLATE),
        ("TimesNet / TEFN", 3.75, ORANGE),
        ("ModernTCN", 4.25, CRIMSON),
    ]
    for _, err, col in sft_models:
        ax1.scatter([36.88], [err], s=34, marker="o", color=col, edgecolor=INK, linewidth=0.55, zorder=5)

    ax1.axvspan(28.0, 48.0, color=SOFT_RED, alpha=0.65, zorder=1)
    ax1.axvline(36.88, color=CRIMSON, linestyle="--", linewidth=0.75, alpha=0.7, zorder=2)
    ax1.plot([0.0, 36.88], [2.78, 2.82], linestyle=":", color=BLUE, linewidth=1.0, zorder=3)

    # Three callouts separated cleanly into distinct vertical + horizontal bands at >=7pt!
    ax1.annotate(
        "VitaBeta-\u03b2 (Pract. O(L) TV)\n0.00h | 2.78% IPC",
        xy=(0.0, 2.78),
        xytext=(0.18, 2.02),
        va="bottom",
        fontsize=7.25,
        fontweight="bold",
        color=BLUE,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=SOFT_BLUE, edgecolor=BLUE, linewidth=0.55),
        arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.75),
        zorder=7,
    )
    ax1.annotate(
        "VitaBeta-\u03b1 (0.50h)\n1.61% Lat \u00b7 \u00b11.80% SD",
        xy=(0.50, 3.70),
        xytext=(-0.05, 4.28),
        va="bottom",
        fontsize=7.2,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.75),
        zorder=7,
    )
    ax1.text(
        26.8,
        3.02,
        "Custom SFT (36.88h):\nSAITS 2.82 \u00b7 IF 2.95 \u00b7 TMix 3.68%\nTNet/TEFN 3.75 \u00b7 ModTCN 4.25%",
        ha="right",
        va="bottom",
        fontsize=6.95,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.17", facecolor="white", edgecolor=CRIMSON, linewidth=0.55),
        zorder=7,
    )

    ax1.set_xlim(-0.08, 55.0)
    ax1.set_ylim(1.85, 5.15)
    ax1.set_xticks([0.0, 0.5, 2.0, 10.0, 36.88])
    ax1.set_xticklabels(["0h", "0.5h", "2h", "10h", "36.9h"], fontsize=8.62)
    ax1.set_yticks([2.0, 3.0, 4.0, 5.0])
    ax1.set_xlabel("GPU Preparation Cost (Hours, symlog scale)", fontsize=8.8, labelpad=1.2)
    ax1.set_ylabel("4x No-Pref IPC (%)", fontsize=8.6)
    ax1.set_title("(a) 8-Backbone Pareto: Zero-Retrain vs. 36.88h SFT", fontsize=9.0, pad=3, x=0.44)

    # Bottom subplot: Explicit row-by-row comparison (y=2: Cache Lat, y=1: IPC SD, y=0: Miss vs TEFN)
    clean_ax(ax2, "x")
    h = 0.34

    # Row y=2: Cache Latency Error (VitaBeta-alpha 1.61% vs VitaBeta-beta 1.92%)
    ax2.barh([2 + h / 2], [1.61], height=h, color=TEAL, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.barh([2 - h / 2], [1.92], height=h, color=BLUE, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.text(1.61 + 0.10, 2 + h / 2, "1.61% VitaBeta-\u03b1 (\u221216% vs. 1D-TV)", va="center", fontsize=8.11, fontweight="bold", color=TEAL)
    ax2.text(1.92 + 0.10, 2 - h / 2, "1.92% VitaBeta-\u03b2 (staircases on ramps)", va="center", fontsize=7.91, color=BLUE)

    # Row y=1: Cross-Trace IPC SD (VitaBeta-alpha +-1.80% vs VitaBeta-beta +-2.20%)
    ax2.barh([1 + h / 2], [1.80], height=h, color=TEAL, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.barh([1 - h / 2], [2.20], height=h, color=BLUE, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.text(2.20 + 0.10, 1 + h / 2, "\u00b11.80% VitaBeta-\u03b1 (\u221218% tighter SD)", va="center", fontsize=8.11, fontweight="bold", color=TEAL)
    ax2.text(2.20 + 0.10, 1 - h / 2, "\u00b12.20% VitaBeta-\u03b2", va="center", fontsize=7.91, color=BLUE)

    # Row y=0: Cache-Miss Error (VitaBeta-alpha 2.10% vs TEFN 5.45%)
    ax2.barh([0 + h / 2], [2.10], height=h, color=TEAL, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.barh([0 - h / 2], [5.45], height=h, color=CRIMSON, edgecolor=INK, linewidth=0.55, zorder=3)
    ax2.text(2.10 + 0.10, 0 + h / 2, "2.10% VitaBeta-\u03b1 (preserves spikes)", va="center", fontsize=8.11, fontweight="bold", color=TEAL)
    ax2.text(5.45 + 0.10, 0 - h / 2, "5.45% TEFN", va="center", fontsize=8.11, fontweight="bold", color=CRIMSON)

    ax2.set_yticks([2, 1, 0])
    ax2.set_yticklabels(["Cache Latency\n(Oscillatory)", "IPC Variance\n(Cross-Trace SD)", "Cache Miss\n(vs. Basis/CNN)"], fontsize=8.71, fontweight="bold")
    ax2.set_xlim(0, 7.25)
    ax2.set_xticks([0, 2, 4, 6])
    ax2.set_xlabel("Error / Standard Deviation (%)", fontsize=8.8, labelpad=1.2)
    ax2.set_title("(b) Neural VitaBeta-\u03b1: Smooth Latency & Tighter SD", fontsize=8.9, pad=3, x=0.42)
    fig.subplots_adjust(left=0.22, right=0.985, top=0.93, bottom=0.10)

    save_pdf(fig, "fig_app_a22_backbone_cpd.pdf")


# =============================================================================
# A-23: Intra-Region Re-SimPoint on 500M GAP Traces & Paradigm Positioning
# =============================================================================
def gen_a23_sampling_fairness() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.45, 4.28), gridspec_kw={"height_ratios": [1.06, 1.06], "hspace": 0.48}
    )

    # Top subplot: Exact Fig. 4.1 Re-SimPoint (1M + 50K warmup) vs SimPoint+VitaBeta on 20 GAP 500M traces
    clean_ax(ax1, "y")
    ratios = ["2x Reduction", "4x Reduction", "10x Reduction"]
    x = np.arange(len(ratios))
    w = 0.35

    rs_err = [5.6, 11.9, 26.4]
    vb_err = [4.2, 6.5, 9.6]
    rs_spd = [1.50, 3.10, 6.60]
    vb_spd = [1.96, 3.92, 9.87]

    ax1.bar(x - w / 2, rs_err, width=w, color=SOFT_RED, edgecolor=CRIMSON, linewidth=0.75, zorder=3,
            label="Re-SimPoint (1M + 50K Warmup)")
    ax1.bar(x + w / 2, vb_err, width=w, color=TEAL, edgecolor=INK, linewidth=0.55, zorder=3,
            label="SimPoint + VitaBeta (Ordered Windows)")

    for i in range(3):
        ax1.text(
            x[i] - w / 2,
            rs_err[i] + 0.7,
            f"{rs_err[i]:.1f}%\n({rs_spd[i]:.2f}x)",
            ha="center",
            va="bottom",
            fontsize=7.97,
            fontweight="bold",
            color=CRIMSON,
        )
        ax1.text(
            x[i] + w / 2,
            vb_err[i] + 0.7,
            f"{vb_err[i]:.1f}%\n({vb_spd[i]:.2f}x)",
            ha="center",
            va="bottom",
            fontsize=7.97,
            fontweight="bold",
            color=TEAL,
        )

    ax1.text(
        -0.46,
        30.5,
        "Warmup Trap:\n>960M warmup > 500M\n→ Speedup < 1.5x!",
        ha="left",
        va="center",
        fontsize=6.55,
        fontweight="bold",
        color="#B45309",
        bbox=dict(boxstyle="round,pad=0.16", facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.6),
        zorder=5,
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(ratios, fontsize=8.0, fontweight="bold")
    ax1.set_ylim(0, 48.0)
    ax1.set_yticks([0, 10, 20, 30])
    ax1.set_ylabel("GAP IPC Error (%)", fontsize=8.8)
    ax1.set_title("(a) Re-SimPoint vs. VitaBeta on 20 GAP Traces", fontsize=8.75, pad=4, x=0.46)
    ax1.legend(loc="upper center", ncol=2, fontsize=6.6, frameon=True, facecolor="white",
               edgecolor=BORDER, borderpad=0.18, columnspacing=0.45)

    # Bottom subplot: Paradigm Positioning Map (clean concise tags, muted baselines vs VitaBeta spotlight!)
    clean_ax(ax2, "both")
    ax2.axhspan(2.50, 3.70, color=SOFT_TEAL, alpha=0.65, zorder=0)
    ax2.axhline(2.50, color=TEAL, linestyle="--", linewidth=0.7, alpha=0.7, zorder=1)

    pts = [
        (1.07, 1.08, "Constable (<1.08x GSL)", SLATE, "s", 44, (0.35, 0.14)),
        (1.45, 1.92, "Re-SimPoint+ (<1.5x)", CRIMSON, "^", 48, (0.42, 2.24)),
        (2.50, 1.72, "SMARTS (needs live ckpts)", SLATE, "D", 44, (4.35, 1.60)),
        (8.20, 0.38, "SimNet (ML only, 30h+/uArch)", CRIMSON, "X", 54, (3.65, 0.28)),
        (9.23, 3.05, "VitaBeta: 9.2x 1C \u00b7 23.9x 4C (\u03c4=1.00)", TEAL, "*", 128, (3.25, 2.66)),
    ]
    for px, py, lbl, col, mk, sz, (tx, ty) in pts:
        is_ours = (col == TEAL)
        ax2.scatter([px], [py], s=sz, marker=mk, color=col, edgecolor=INK, linewidth=0.65, zorder=5)
        ax2.annotate(
            lbl,
            xy=(px, py),
            xytext=(tx, ty),
            fontsize=6.9 if is_ours else 6.45,
            fontweight="bold" if is_ours else "normal",
            color=TEAL if is_ours else (CRIMSON if col == CRIMSON else SLATE),
            bbox=dict(boxstyle="round,pad=0.16" if is_ours else "round,pad=0.12",
                      facecolor=SOFT_TEAL if is_ours else "white",
                      edgecolor=TEAL if is_ours else BORDER,
                      linewidth=0.75 if is_ours else 0.45, alpha=0.96),
            arrowprops=dict(arrowstyle="->", color=col, lw=0.75 if is_ours else 0.6),
            zorder=6,
        )

    ax2.text(
        0.42,
        3.26,
        "Outer: SimPoint / LP (4.3x)",
        va="bottom",
        fontsize=6.9,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.15", facecolor=SOFT_BLUE, edgecolor=NAVY, linewidth=0.55),
        zorder=6,
    )

    ax2.set_xlim(0.3, 10.6)
    ax2.set_ylim(-0.05, 3.82)
    ax2.set_xticks([1, 2, 4, 6, 8, 10])
    ax2.set_xticklabels(["1x", "2x", "4x", "6x", "8x", "10x"], fontsize=8.88)
    ax2.set_yticks([0.4, 1.6, 3.05])
    ax2.set_yticklabels(["Black-Box\nML Only", "uArch-Tied /\nCkpt-Bound", "Unmodified\nSim + DSE"], fontsize=8.58, fontweight="bold")
    ax2.set_xlabel("Effective Intra-Region Speedup (Compounds w/ LP)", fontsize=8.6)
    ax2.set_title("(b) Paradigm Map: Simulator-Executable vs. Surrogates", fontsize=8.85, pad=4, x=0.44)
    fig.subplots_adjust(left=0.18, right=0.985, top=0.93, bottom=0.10)

    save_pdf(fig, "fig_app_a23_sampling_fairness.pdf")


# =============================================================================
# A-24: 126-Trace BERTI Quartiles vs 504-Run Mean & Per-Suite Accuracy
# =============================================================================
def gen_a24_singlecore_504() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.60, 4.24), gridspec_kw={"height_ratios": [1.10, 1.0], "hspace": 0.48}
    )

    # Top subplot: Exact BERTI Cohort (126 traces, Slide V-22) Boxplot + Consolidated 504-Run Mean
    clean_ax(ax1, "y")
    pos = np.array([0.98, 2.34, 3.70])
    bw = 0.34

    # Unified with build_data_panels.py:891-895 (wlo, q1, med, berti_mean, q3, whi, all504_mean)
    stats = [
        (0.10, 0.50, 1.30, 2.28, 2.75, 5.50, 3.46),
        (0.17, 0.79, 2.14, 3.18, 4.27, 8.77, 4.32),
        (0.23, 0.91, 2.51, 3.70, 5.13, 10.84, 5.47),
    ]

    for p, (vmin, q1, med, b_mean, q3, whi, c_mean) in zip(pos, stats):
        ax1.add_patch(
            Rectangle((p - bw / 2, q1), bw, q3 - q1, facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=1.0, zorder=3)
        )
        ax1.plot([p - bw / 2, p + bw / 2], [med, med], color=NAVY, linewidth=1.6, zorder=4)
        ax1.plot([p, p], [vmin, q1], color=SLATE, linewidth=0.85, zorder=2)
        ax1.plot([p, p], [q3, whi], color=SLATE, linewidth=0.85, zorder=2)
        ax1.plot([p - 0.10, p + 0.10], [vmin, vmin], color=SLATE, linewidth=0.85, zorder=2)
        ax1.plot([p - 0.10, p + 0.10], [whi, whi], color=SLATE, linewidth=0.85, zorder=2)

        ax1.scatter([p], [b_mean], marker="D", s=30, color=TEAL, edgecolor=INK, linewidth=0.6, zorder=5)
        ax1.text(p + bw / 2 + 0.06, b_mean + 0.15, f"Mean {b_mean:.2f}%", ha="left", va="center",
                 fontsize=7.6, fontweight="bold", color=TEAL)
        ax1.text(p + bw / 2 + 0.06, max(0.45, med - 0.25), f"Med {med:.2f}%", ha="left", va="center",
                 fontsize=7.6, fontweight="bold", color=NAVY)

    c_means = [s[6] for s in stats]
    ax1.plot(pos, c_means, "--o", color=ORANGE, linewidth=1.35, markersize=5.0, markeredgecolor=INK, zorder=6)
    for p, cm, whi in zip(pos, c_means, [s[5] for s in stats]):
        ax1.text(
            p,
            whi + 0.90,
            f"504-Run: {cm:.2f}%",
            ha="center",
            va="bottom",
            fontsize=7.05,
            fontweight="bold",
            color="#B45309",
            bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.5),
            zorder=7,
        )

    leg_handles = [
        Patch(facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.9, label="IQR Q1: 0.50/0.79/0.91 | Q3: 2.75/4.27/5.13%"),
        Line2D([0], [0], color=NAVY, linewidth=1.6, label="BERTI Median"),
        Line2D([0], [0], marker="D", linestyle="none", color=TEAL, markeredgecolor=INK, markersize=4.6, label="BERTI Mean (126)"),
        Line2D([0], [0], marker="o", linestyle="--", color=ORANGE, markeredgecolor=INK, markersize=4.6, label="504-Run Mean"),
    ]
    ax1.legend(handles=leg_handles, loc="upper left", ncol=2, fontsize=6.7, frameon=True,
               facecolor="white", edgecolor=BORDER, borderpad=0.18, columnspacing=0.45)

    ax1.set_xlim(0.10, 4.82)
    ax1.set_ylim(0, 18.6)
    ax1.set_xticks(pos)
    ax1.set_xticklabels(["2x Budget\n(1.95x Speedup)", "4x Budget\n(3.90x Speedup)", "10x Budget\n(9.23x Speedup)"], fontsize=8.62, fontweight="bold")
    ax1.set_yticks([0, 3, 6, 9, 12, 15])
    ax1.set_ylabel("IPC Error (%)", fontsize=9.2)
    ax1.set_title("(a) Single-Core IPC Quartiles (126 BERTI) vs. 504-Run", fontsize=9.1, pad=4, x=0.47)

    # Bottom subplot: Exact Per-Suite Geomean IPC (2x/4x/10x) & 10x Cache-Latency Error (build_data_panels.py:954-960)
    clean_ax(ax2, "y")
    suites = ["Server (10)", "SPEC17 (49)", "SPEC06 (47)", "GAP (20)"]
    xs = np.arange(len(suites))
    ws = 0.18

    ipc_2x = [1.37, 3.16, 3.68, 5.18]
    ipc_4x = [2.50, 3.96, 4.58, 6.35]
    ipc_10x = [3.96, 5.02, 5.72, 8.55]
    lat_10x = [4.43, 2.65, 3.05, 3.31]

    ax2.bar(xs - 1.5 * ws, ipc_2x, width=ws, color=TEAL, edgecolor=INK, linewidth=0.45, label="IPC 2x", zorder=3)
    ax2.bar(xs - 0.5 * ws, ipc_4x, width=ws, color=BLUE, edgecolor=INK, linewidth=0.45, label="IPC 4x", zorder=3)
    b10 = ax2.bar(xs + 0.5 * ws, ipc_10x, width=ws, color=NAVY, edgecolor=INK, linewidth=0.45, label="IPC 10x", zorder=3)
    bl10 = ax2.bar(xs + 1.5 * ws, lat_10x, width=ws, color=ORANGE, edgecolor=INK, linewidth=0.45, hatch="//", label="Lat 10x", zorder=3)

    for r, v in zip(b10, ipc_10x):
        ax2.text(r.get_x() + r.get_width() / 2 - 0.03, v + 0.18, f"{v:.2f}", ha="center", va="bottom", fontsize=6.7, fontweight="bold", color=NAVY)
    for r, v in zip(bl10, lat_10x):
        ax2.text(r.get_x() + r.get_width() / 2 + 0.05, v + 0.18, f"{v:.2f}", ha="center", va="bottom", fontsize=6.7, fontweight="bold", color="#B45309")

    ax2.set_xticks(xs)
    ax2.set_xticklabels(suites, fontsize=8.75, fontweight="bold")
    ax2.set_ylim(0, 10.8)
    ax2.set_yticks([0, 2, 4, 6, 8, 10])
    ax2.set_ylabel("Geomean Error (%)", fontsize=8.3)
    ax2.legend(loc="upper left", ncol=4, fontsize=8.04, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.20, columnspacing=0.50, handletextpad=0.28)
    ax2.set_title("(b) Per-Suite Geomean IPC & 10x Cache-Latency Error", fontsize=8.8, pad=6.0, x=0.47)
    fig.subplots_adjust(left=0.125, right=0.985, top=0.93, bottom=0.10)

    save_pdf(fig, "fig_app_a24_singlecore_504.pdf")


# =============================================================================
# A-25: Unseen Hardware Prefetcher DSE & Boundary Orphan-Prefetch Schematic
# =============================================================================
def gen_a25_prefetcher_dse() -> None:
    fig = plt.figure(figsize=(4.65, 4.24))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 0.98], width_ratios=[1.25, 0.88], hspace=0.56, wspace=0.46)
    ax1 = fig.add_subplot(gs[0, 0])
    ax_in = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[1, :])

    # Top-left: 1x True vs 10x Pruned Delta-IPC Speedup (exact build_data_panels.py:1015-1017)
    clean_ax(ax1, "y")
    prefs = ["SPP", "Bingo", "BERTI"]
    xp = np.arange(len(prefs))
    wp = 0.35
    true_1x = [34.50, 27.80, 20.28]
    prun_10x = [34.75, 28.20, 20.48]

    ax1.bar(xp - wp / 2, true_1x, width=wp, color=NAVY, edgecolor=INK, linewidth=0.55, label="1x Ground Truth", zorder=3)
    ax1.bar(xp + wp / 2, prun_10x, width=wp, color=TEAL, edgecolor=INK, linewidth=0.55, label="10x Pruned (Reuse T')", zorder=3)

    for i, (vt, vp) in enumerate(zip(true_1x, prun_10x)):
        ax1.text(xp[i] - wp / 2, vt + 0.8, f"+{vt:.1f}", ha="center", va="bottom",
                 fontsize=6.25, fontweight="bold", color=NAVY)
        ax1.plot([xp[i] + wp / 2, xp[i] + wp / 2], [vp + 0.5, vp + 5.6], color=TEAL, linewidth=0.65, zorder=4)
        ax1.text(xp[i] + wp / 2, vp + 6.0, f"+{vp:.1f}", ha="center", va="bottom",
                 fontsize=6.25, fontweight="bold", color=TEAL)

    ax1.text(
        2.60,
        55.0,
        "Kendall's \u03c4 = 1.00\n1.06% Mean (1.43% Max)",
        ha="right",
        va="center",
        fontsize=6.1,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.15", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55),
        zorder=5,
    )

    ax1.set_xticks(xp)
    ax1.set_xticklabels(prefs, fontsize=9.0, fontweight="bold")
    ax1.set_xlim(-0.68, 2.68)
    ax1.set_ylim(0, 84.0)
    ax1.set_yticks([0, 15, 30, 45])
    ax1.set_ylabel("\u0394IPC over No-Pref (%)", fontsize=9.12)
    ax1.legend(loc="upper left", fontsize=6.7, frameon=True, facecolor="white",
               edgecolor=BORDER, borderpad=0.18, handlelength=0.95, handletextpad=0.25)
    ax1.set_title("(a) 1x vs. 10x \u0394IPC (%)", fontsize=9.75, pad=3)

    # Top-right: 1x Suite Gains Horizontal Bars
    clean_ax(ax_in, "x")
    s_names = ["Server", "SPEC06", "SPEC17", "GAP"]
    s_gains = [7.64, 20.15, 29.84, 63.32]
    ys = np.arange(len(s_names))
    s_cols = [SLATE, BLUE, TEAL, ORANGE]
    ax_in.barh(ys, s_gains, height=0.54, color=s_cols, edgecolor=INK, linewidth=0.5, zorder=3)
    for yi, sg, sc in zip(ys, s_gains, s_cols):
        ax_in.text(sg + 1.8, yi, f"+{sg:.2f}%", va="center", fontsize=7.97, fontweight="bold",
                   color=sc if sc != ORANGE else "#B45309")
    ax_in.set_yticks(ys)
    ax_in.set_yticklabels(s_names, fontsize=8.98, fontweight="bold")
    ax_in.set_xlim(0, 96.0)
    ax_in.set_xticks([0, 30, 60])
    ax_in.set_xlabel("1x Suite \u0394IPC (%)", fontsize=8.88)
    ax_in.set_title("(b) 1x Suite Gains", fontsize=9.75, pad=3)

    # Bottom full-width schematic: Boundary Behavior (Coverage <=0.66% vs Accuracy 5.80%)
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 40)
    ax2.axis("off")
    ax2.set_title("(c) Boundary Behavior: Coverage \u22640.66% vs. Accuracy 5.80%", fontsize=8.95, pad=2)

    # Kept Window k
    ax2.add_patch(FancyBboxPatch((0.8, 18.0), 34.0, 13.0, boxstyle="round,pad=0.3,rounding_size=1.3",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=1.0))
    ax2.text(17.8, 26.8, "Kept Window k", ha="center", va="center", fontsize=8.6, fontweight="bold", color=TEAL)
    ax2.text(17.8, 21.4, "Late prefetch (Addr A + \u0394)", ha="center", va="center", fontsize=7.5, color=INK)

    # Pruned Loop Interior (Skipped)
    ax2.add_patch(FancyBboxPatch((37.2, 18.0), 25.6, 13.0, boxstyle="round,pad=0.3,rounding_size=1.3",
                                 facecolor=SOFT_RED, edgecolor=CRIMSON, linewidth=0.95, linestyle="--"))
    ax2.text(50.0, 26.8, "Skipped Loop", ha="center", va="center", fontsize=8.4, fontweight="bold", color=CRIMSON)
    ax2.text(50.0, 21.4, "Demand A + \u0394 cut!", ha="center", va="center", fontsize=7.4, color=CRIMSON)

    # Kept Window k+1
    ax2.add_patch(FancyBboxPatch((65.2, 18.0), 34.0, 13.0, boxstyle="round,pad=0.3,rounding_size=1.3",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=1.0))
    ax2.text(82.2, 26.8, "Kept Window k+1", ha="center", va="center", fontsize=8.6, fontweight="bold", color=TEAL)
    ax2.text(82.2, 21.4, "Warm tables preserved", ha="center", va="center", fontsize=7.5, color=INK)

    # Curved orphan prefetch arrow
    ax2.annotate(
        "",
        xy=(48.5, 31.3),
        xytext=(25.5, 31.3),
        arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.25, connectionstyle="arc3,rad=-0.26"),
    )
    ax2.text(37.0, 36.8, "Orphan Prefetch Across Boundary", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#B45309")

    # Bottom two boxes: Coverage (<=0.66% mean) vs Accuracy (5.80% mean at 10x)
    ax2.add_patch(FancyBboxPatch((0.8, 1.0), 47.6, 13.4, boxstyle="round,pad=0.25,rounding_size=1.2",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.8))
    ax2.text(24.6, 10.2, "Coverage Err: \u22640.66% Mean", ha="center", va="center",
             fontsize=8.2, fontweight="bold", color=TEAL)
    ax2.text(24.6, 4.8, "Captures all miss-heavy shifts", ha="center", va="center",
             fontsize=7.6, color=INK)

    ax2.add_patch(FancyBboxPatch((51.6, 1.0), 47.6, 13.4, boxstyle="round,pad=0.25,rounding_size=1.2",
                                 facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.8))
    ax2.text(75.4, 10.2, "Accuracy Err: 2.3\u20135.8% Mean", ha="center", va="center",
             fontsize=8.2, fontweight="bold", color="#B45309")
    ax2.text(75.4, 4.8, "Boundary orphan prefetches only", ha="center", va="center",
             fontsize=7.4, color=INK)
    fig.subplots_adjust(left=0.115, right=0.985, top=0.93, bottom=0.03)
    ax2.set_position([0.015, 0.015, 0.97, 0.365])

    save_pdf(fig, "fig_app_a25_prefetcher_dse.pdf")


# =============================================================================
# A-26: ChampSim 64B Window Concatenation, ROB Filtering & Boundary BWAcc Fidelity
# =============================================================================
def gen_a26_cache_splicing() -> None:
    fig = plt.figure(figsize=(4.50, 4.28))
    gs = fig.add_gridspec(
        2, 2, height_ratios=[0.98, 1.14], width_ratios=[1.08, 1.0], hspace=0.46, wspace=0.32
    )
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # Top subplot: ChampSim Fixed-Width 64-Byte input_instr Binary Window Concatenation
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 42)
    ax1.axis("off")
    ax1.set_title("(a) ChampSim 64-Byte Window Concatenation (0 Decode Err)", fontsize=8.95, pad=2)

    # Principle 1: Collapse 6 struct sub-boxes into 3 clean blocks!
    fields = [
        (1.5, 23.0, "IP (8B)", NAVY, "white"),
        (26.0, 30.0, "br & regs (8B)", TEAL, "white"),
        (57.5, 41.0, "6 Mem VAs (48B)", DEEP_NAVY, "white"),
    ]
    for fx, fw, flbl, fcol, tcol in fields:
        ax1.add_patch(FancyBboxPatch((fx, 24), fw, 12.2, boxstyle="round,pad=0.2,rounding_size=1.0",
                                     facecolor=fcol, edgecolor=INK, linewidth=0.6))
        ax1.text(fx + fw / 2, 30.1, flbl, ha="center", va="center", fontsize=8.9, fontweight="bold", color=tcol)

    ax1.text(50, 39.2, "Pre-Decoded 64-Byte Record  \u2192  Exact fseek(idx \u00d7 64B)",
             ha="center", va="center", fontsize=8.85, fontweight="bold", color=INK)

    ax1.add_patch(FancyBboxPatch((1.5, 2.2), 46.2, 16.5, boxstyle="round,pad=0.25,rounding_size=1.2",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.9))
    ax1.text(24.6, 13.4, "0 Decode Err \u00b7 <0.5% Br Err", ha="center", va="center",
             fontsize=8.3, fontweight="bold", color=TEAL)
    ax1.text(24.6, 6.8, "0.12% SPEC \u00b7 0.49% GAP @ 2x",
             ha="center", va="center", fontsize=7.55, color=INK)

    ax1.add_patch(FancyBboxPatch((49.5, 2.2), 49.0, 16.5, boxstyle="round,pad=0.25,rounding_size=1.2",
                                 facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.9))
    ax1.text(74.0, 13.4, ">2 MB LLC Tail (<17.5%)", ha="center", va="center",
             fontsize=8.3, fontweight="bold", color="#B45309")
    ax1.text(74.0, 6.8, "Cyclic >2 MB sweeps (bwaves, mcf)",
             ha="center", va="center", fontsize=7.5, color=INK)

    # Bottom-left subplot: Boundary Window Accuracy (BWAcc, 96 SPEC Traces) — exact P5 at 10x!
    clean_ax(ax2, "y")
    metrics = ["2x\nMed", "4x\nMed", "4x\nP5", "10x\nP5"]
    xb = np.arange(len(metrics))
    bw_vals = [96.8, 95.4, 91.2, 85.2]
    b_cols = [TEAL, TEAL, BLUE, NAVY]

    bars = ax2.bar(xb, bw_vals, width=0.52, color=b_cols, edgecolor=INK, linewidth=0.6, zorder=3)
    ax2.axhline(90.0, color=TEAL, linestyle="--", linewidth=0.8, alpha=0.75, zorder=2)

    for b, v, c in zip(bars, bw_vals, b_cols):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            v + 1.5,
            f"{v:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color=c,
        )

    ax2.set_xticks(xb)
    ax2.set_xticklabels(metrics, fontsize=8.25, fontweight="bold")
    ax2.set_ylim(50.0, 110.0)
    ax2.set_yticks([50, 65, 80, 95])
    ax2.set_ylabel("BWAcc (%)", fontsize=8.95)
    ax2.set_title("(b) 96-SPEC BWAcc", fontsize=9.35, pad=4)

    # Bottom-right subplot: 602.gcc ROB Filtering (Why Functional RD != Commit Stall)
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 100)
    ax3.axis("off")
    ax3.set_title("(c) 602.gcc ROB Stall Filter", fontsize=9.35, pad=4)

    ax3.add_patch(FancyBboxPatch((2.0, 53.0), 96.0, 42.0, boxstyle="round,pad=0.3,rounding_size=2.2",
                                 facecolor=SOFT_RED, edgecolor=CRIMSON, linewidth=0.9))
    ax3.text(50.0, 81.5, "4.86B DRAM Burst", ha="center", va="center",
             fontsize=8.35, fontweight="bold", color=CRIMSON)
    ax3.text(50.0, 64.0, "DDR5 stall \u2192 6 PELT Cuts",
             ha="center", va="center", fontsize=7.65, fontweight="bold", color=INK)

    ax3.add_patch(FancyBboxPatch((1.0, 4.0), 98.0, 42.0, boxstyle="round,pad=0.3,rounding_size=2.2",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.9))
    ax3.text(50.0, 32.5, "4.98B L2 Hit (8.5% L1D)", ha="center", va="center",
             fontsize=7.65, fontweight="bold", color=TEAL)
    ax3.text(50.0, 15.0, "ROB hides 9c \u2192 0 False Cuts",
             ha="center", va="center", fontsize=6.85, fontweight="bold", color=INK)
    fig.subplots_adjust(left=0.13, right=0.985, top=0.93, bottom=0.08)
    ax1.set_position([0.015, 0.56, 0.97, 0.40])

    save_pdf(fig, "fig_app_a26_cache_splicing.pdf")


# =============================================================================
# A-27: 4-Core gem5 Full-System NPB-A Speedup & Ruby MESI Sync Physics
# =============================================================================
def gen_a27_multicore_npb() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.35, 4.30), gridspec_kw={"height_ratios": [1.14, 0.98], "hspace": 0.44}
    )

    # Top subplot: Per-benchmark Speedup (log scale) + IPC Error overlay
    clean_ax(ax1, "y")
    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)

    apps = ["LU", "BT", "MG", "SP", "CG", "FT", "EP", "Geo."]
    xa = np.arange(len(apps))
    wa = 0.36
    spd = [3.7, 6.9, 11.6, 15.1, 35.3, 115.4, 245.2, 23.91]
    ipc_e = [9.0, 6.9, 12.3, 13.4, 7.6, 9.9, 12.4, 9.93]

    cols = [ORANGE if a == "LU" else (NAVY if a == "Geo." else TEAL) for a in apps]
    ax1.bar(xa - wa / 2, spd, width=wa, color=cols, edgecolor=INK, linewidth=0.55, zorder=3, label="Speedup (\u00d7, log)")
    ax1.set_yscale("log")
    ax1.axhline(4.31, color=SLATE, linestyle="--", linewidth=0.95, zorder=2, label="LoopPoint Alone (4.31x)")

    ax1_r.plot(xa + wa / 2, ipc_e, "-D", color=CRIMSON, linewidth=1.15, markersize=3.6, zorder=5, label="IPC Error (%)")

    for i, s in enumerate(spd):
        x_off = -0.16 if i == 4 else 0.0
        ax1_r.text(
            xa[i] - wa / 2 + x_off,
            s * 1.15,
            f"{s:.1f}x" if i < 7 else "23.9x",
            transform=ax1.transData,
            ha="center",
            va="bottom",
            fontsize=7.64,
            fontweight="bold",
            color=NAVY if i == 7 else (TEAL if s >= 6.0 else "#B45309"),
            bbox=dict(boxstyle="round,pad=0.09", facecolor="white", edgecolor="none", alpha=0.96),
            zorder=10,
        )

    ax1.set_xticks(xa)
    ax1.set_xticklabels(apps, fontsize=7.3, fontweight="bold")
    ax1.set_ylim(1.0, 2200.0)
    ax1.set_yticks([1, 10, 100])
    ax1.set_yticklabels(["1x", "10x", "100x"], fontsize=9.11)
    ax1.set_ylabel("FS Speedup (\u00d7, log)", fontsize=9.25, color=TEAL)

    # Set right y-axis limit to 18.5 so FT (115.4x) and EP (245.2x) sit cleanly ABOVE the red IPC Error line!
    ax1_r.set_ylim(0, 18.5)
    ax1_r.set_yticks([0, 5, 10, 15])
    ax1_r.set_ylabel("IPC Error (%)", fontsize=9.0, color=CRIMSON)
    ax1.set_title("(a) 4-Core gem5 NPB-A Speedup (23.91x) & IPC Error", fontsize=8.9, pad=4, x=0.49)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.4, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.16)

    # Bottom subplot: X86KvmCPU Boot + PcCountTracker Micro-Checkpoints -> 4C SkyLakeCPU O3 + Ruby MESI
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 41)
    ax2.axis("off")
    ax2.set_title("(b) PcCountTracker Checkpoints & LU Miss vs. IPC Error", fontsize=8.75, pad=2)

    ax2.add_patch(FancyBboxPatch((0.6, 19.0), 43.6, 16.0, boxstyle="round,pad=0.25,rounding_size=1.3",
                                 facecolor=SOFT_SLATE, edgecolor=BORDER, linewidth=0.85))
    ax2.text(22.4, 30.8, "KVM Boot + PcCountTracker", ha="center", va="center", fontsize=7.8, fontweight="bold", color=SLATE)
    ax2.text(22.4, 23.4, "<PC, \u0394inst> micro-ckpts + warmup", ha="center", va="center", fontsize=6.95, color=SLATE)

    ax2.annotate("", xy=(55.8, 27.0), xytext=(44.2, 27.0),
                 arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.35))
    ax2.text(50.0, 32.8, "Switch", ha="center", va="center", fontsize=7.8, fontweight="bold", color=TEAL)

    ax2.add_patch(FancyBboxPatch((55.8, 19.0), 43.6, 16.0, boxstyle="round,pad=0.25,rounding_size=1.3",
                                 facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=1.0))
    ax2.text(77.6, 30.8, "Kept Window: 4C SkyLake O3", ha="center", va="center", fontsize=7.35, fontweight="bold", color=TEAL)
    ax2.text(77.6, 23.4, "Full ROB + 2 MB Ruby MESI", ha="center", va="center", fontsize=7.25, fontweight="bold", color=INK)

    ax2.add_patch(FancyBboxPatch((0.8, 1.2), 98.4, 14.2, boxstyle="round,pad=0.25,rounding_size=1.2",
                                 facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.85))
    ax2.text(
        50.0,
        11.2,
        "LU Wavefront: 37.5% Miss Err (16.3% Wtd)  \u2192  Only 9.0% IPC Err",
        ha="center",
        va="center",
        fontsize=7.9,
        fontweight="bold",
        color="#B45309",
    )
    ax2.text(
        50.0,
        5.2,
        "Per-thread IPC misses M\u2192S sync, but O3 ROB hides L2 hit latency",
        ha="center",
        va="center",
        fontsize=7.45,
        color=INK,
    )
    fig.subplots_adjust(left=0.125, right=0.90, top=0.93, bottom=0.03)
    ax2.set_position([0.015, 0.02, 0.97, 0.39])

    save_pdf(fig, "fig_app_a27_multicore_npb.pdf")


# =============================================================================
# A-28: 64-Worker Cluster Campaign & Eq. 4.10 Amortization Curves
# =============================================================================
def gen_a28_vitabeta_amortization() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.65, 4.24), gridspec_kw={"height_ratios": [0.92, 1.18], "hspace": 0.50}
    )

    # Top subplot: 504-run (126 traces x 4 prefetchers) 64-worker cluster stacked horizontal bar (VitaBeta 10x)
    clean_ax(ax1, "x")
    bh = 0.44

    ax1.barh([1.0], [78.69], height=bh, color=NAVY, edgecolor=INK, linewidth=0.6, zorder=3)
    ax1.text(39.3, 1.0, "Unpruned 1x ChampSim: 78.69h (3.3 Days)", ha="center", va="center",
             fontsize=8.78, fontweight="bold", color="white", zorder=4)

    ax1.barh([0.15], [10.75], left=[0.0], height=bh, color=ORANGE, edgecolor=INK, linewidth=0.55,
             label="Cluster Stage 1\u20134 Prep (~10.75h)", zorder=3)
    ax1.barh([0.15], [8.53], left=[10.75], height=bh, color=TEAL, edgecolor=INK, linewidth=0.55,
             label="504-Run 10x Replay (8.53h)", zorder=3)

    ax1.annotate(
        "19.28h Total (4.08x Net)\nSaves 59.4h @ N=4!",
        xy=(19.28, 0.22),
        xytext=(28.5, 0.26),
        va="center",
        fontsize=7.9,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.6),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.95),
        zorder=5,
    )

    ax1.set_yticks([1.0, 0.15])
    ax1.set_yticklabels(["Baseline 1x\n(504 Runs)", "VitaBeta 10x\n(504 Runs)"], fontsize=8.62, fontweight="bold")
    ax1.set_ylim(-0.48, 1.42)
    ax1.set_xlim(0, 88.0)
    ax1.set_xticks([0, 20, 40, 60, 80])
    ax1.set_xlabel("64-Worker Cluster Wall-Clock Time (Hours)", fontsize=9.25)
    ax1.legend(loc="lower right", ncol=2, fontsize=7.77, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.18, columnspacing=0.55, handletextpad=0.3)
    ax1.set_title("(a) 64-Worker 504-Run Campaign (VitaBeta 10x: 9.23x)", fontsize=8.95, pad=4, x=0.43)

    # Bottom subplot: Net Amortized Speedup S_net(N) vs Sweep Size N = 1..24 (Eq. 4.10)
    clean_ax(ax2, "both")
    n = np.arange(1, 25, dtype=float)
    t_base = 5.00
    t_10x = 5.00 / 9.23
    t_4x = 5.00 / 3.90

    s_vbb_10x = (t_base * n) / (4.42 + t_10x * n)
    s_vba_10x = (t_base * n) / (4.92 + t_10x * n)
    s_vbb_4x = (t_base * n) / (4.42 + t_4x * n)
    s_sft_10x = (t_base * n) / (40.42 + t_10x * n)

    ax2.axhline(1.0, color=SLATE, linestyle=":", linewidth=0.9, zorder=2)
    ax2.text(24.0, 0.78, "Break-Even (1.0x)", ha="right", va="top", fontsize=7.1, fontweight="bold", color=SLATE)

    ax2.plot(n, s_vbb_10x, "-o", markersize=3.1, markevery=2, color=BLUE, linewidth=1.3,
             label="VitaBeta-\u03b2 10x (4.42h, $n_{\\mathrm{b}}=1$)", zorder=5)
    ax2.plot(n, s_vba_10x, "--^", markersize=3.1, markevery=2, color=TEAL, linewidth=1.2,
             label="VitaBeta-\u03b1 10x (4.92h, $n_{\\mathrm{b}}=2$)", zorder=4)
    ax2.plot(n, s_vbb_4x, "-.s", markersize=2.9, markevery=2, color=NAVY, linewidth=1.15,
             label="VitaBeta-\u03b2 4x (4.42h, $n_{\\mathrm{b}}=2$)", zorder=4)
    ax2.plot(n, s_sft_10x, ":D", markersize=2.9, markevery=2, color=CRIMSON, linewidth=1.2,
             label="Custom SFT 10x (40.42h, $n_{\\mathrm{b}}=10$)", zorder=3)

    # Green callout placed at (1.25, 5.9) in open upper-left space so ZERO curves are covered!
    ax2.scatter([2.0], [s_vba_10x[1]], s=36, color=TEAL, edgecolor=INK, zorder=6)
    ax2.annotate(
        "$n_{\\mathrm{break}} = 1$\u2013$2$\n(1.67\u20131.82x @ N=2)",
        xy=(2.0, s_vba_10x[1]),
        xytext=(1.25, 5.9),
        va="bottom",
        fontsize=7.97,
        fontweight="bold",
        color=TEAL,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.75),
        zorder=7,
    )

    ax2.scatter([10.0], [s_sft_10x[9]], s=36, color=CRIMSON, edgecolor=INK, zorder=6)
    ax2.annotate(
        "Custom SFT: $n_{\\mathrm{break}} = 10$",
        xy=(10.0, s_sft_10x[9]),
        xytext=(15.8, 2.28),
        ha="center",
        va="center",
        fontsize=7.15,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_RED, edgecolor=CRIMSON, linewidth=0.5),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.7),
        zorder=7,
    )

    ax2.set_xlim(0.6, 24.5)
    ax2.set_ylim(-0.25, 10.3)
    ax2.set_xticks([1, 2, 4, 8, 12, 16, 20, 24])
    ax2.set_yticks([0, 2, 4, 6, 8])
    ax2.set_xlabel("DSE Hardware Configurations Evaluated (N)", fontsize=9.12)
    ax2.set_ylabel("Per-Trace $S_{\\mathrm{net}}(N)$ (\u00d7)", fontsize=9.12)
    ax2.legend(loc="upper center", ncol=2, fontsize=7.57, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.18, labelspacing=0.15, columnspacing=0.55, handlelength=1.2)
    ax2.set_title("(b) Per-Trace Net Speedup $S_{\\mathrm{net}}(N)$ vs. Sweep Size N", fontsize=8.95, pad=4, x=0.45)
    fig.subplots_adjust(left=0.18, right=0.985, top=0.93, bottom=0.10)

    save_pdf(fig, "fig_app_a28_vitabeta_amortization.pdf")


def main() -> None:
    apply_style()
    gen_a21_portability_source()
    gen_a22_backbone_cpd()
    gen_a23_sampling_fairness()
    gen_a24_singlecore_504()
    gen_a25_prefetcher_dse()
    gen_a26_cache_splicing()
    gen_a27_multicore_npb()
    gen_a28_vitabeta_amortization()
    print("All 8 Slice-4 appendix figures (A-21 .. A-28) regenerated cleanly.")


if __name__ == "__main__":
    main()
