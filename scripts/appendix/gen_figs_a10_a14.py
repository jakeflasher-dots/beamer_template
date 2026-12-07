#!/usr/bin/env python3
"""Generate publication-grade vector PDF figures for Final Defense Appendix Slice 2 (A-10 .. A-14)."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[3]
ARXIV_DATA_DIR = REPO_ROOT / "gpu_simulator_arxiv" / "data"
THESIS_GPU_DATA_DIR = REPO_ROOT / "thesis" / "manuscript" / "figures" / "gpu" / "data"

sys.path.insert(0, str(SCRIPT_DIR))

from plot_style import (  # noqa: E402
    NAVY,
    DEEP_NAVY,
    TEAL,
    ORANGE,
    BLUE,
    CRIMSON,
    SLATE,
    BORDER,
    INK,
    SOFT_SLATE,
    SOFT_TEAL,
    SOFT_WARN,
    SOFT_BLUE,
    apply_style,
    clean_ax,
    save_pdf,
)


def make_fig_a10_ablation_drops() -> None:
    """A-10: Horizontal paired/dumbbell plot of exact Before-vs-After APE drops across 6 subsystems."""
    fig, ax = plt.subplots(figsize=(3.55, 3.38))
    clean_ax(ax, grid_axis="x")

    items = [
        ("TMA Async\nRead Sectors", 100.00, 0.32, "0.32%", "UR CUtensorMap", "100%"),
        ("SM120 Shared\nBank Conflicts", 90.35, 2.18, "2.18%", "128B split (2c / 1c)", "90.4%"),
        ("L2 Write-Stream\nProbe (0 RFO)", 84.21, 0.00, "0.00%", "0 RFO write-validate", "84.2%"),
        ("SM86 Local\nSpill Load", 75.85, 1.80, "1.80%", "32b word-interleaved", "75.9%"),
        ("SM120 L1\nHit Sectors", 44.50, 1.50, "1.50%", "4-bit sector MSHR", "44.5%"),
        ("SM120 Grid-Wave\nElapsed IPC", 20.40, 9.94, "9.94%", "$\\Delta C_{\\mathrm{wave}}$ tail", "20.4%"),
    ]

    n = len(items)
    y_pos = np.arange(n)[::-1]

    # Shaded <10% silicon accuracy zone
    ax.axvspan(0, 10.0, color=SOFT_TEAL, alpha=0.85, zorder=0)
    ax.plot([10.0, 10.0], [-0.62, n - 0.38], color=TEAL, linestyle="--", linewidth=0.95, alpha=0.85, zorder=1)
    ax.text(
        10.5,
        n - 0.42,
        "<10% Target",
        fontsize=7.3,
        fontweight="bold",
        color=TEAL,
        ha="left",
        va="center",
    )

    for idx, (_label, before, after, after_str, mech_note, before_str) in enumerate(items):
        y = y_pos[idx]
        # Track & directional arrow
        ax.plot([after, before], [y, y], color="#CBD5E1", linewidth=3.1, solid_capstyle="round", zorder=2)
        ax.annotate(
            "",
            xy=(after + 1.4, y),
            xytext=(before - 1.4, y),
            arrowprops=dict(
                arrowstyle="-|>,head_length=0.34,head_width=0.19",
                color=NAVY,
                lw=1.25,
                shrinkA=0,
                shrinkB=0,
            ),
            zorder=3,
        )
        ax.scatter([before], [y], s=40, color=CRIMSON, edgecolor="white", linewidth=0.75, zorder=4)
        ax.scatter([after], [y], s=44, color=TEAL, edgecolor="white", linewidth=0.75, zorder=5)

        # Post-fix green pill value cleanly below with solid white halo so dashed line never cuts digits
        ax.text(
            0.35 if idx == 5 else max(after - 0.35, 0.2),
            y - 0.24,
            after_str,
            fontsize=7.25,
            fontweight="bold",
            color=TEAL,
            ha="left",
            va="top",
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=1.0),
            zorder=7,
        )

        # Before value + mechanism note placed cleanly with zero collisions
        if before >= 70.0:
            mid_x = 0.5 * (12.0 + before)
            ax.text(
                mid_x,
                y + 0.19,
                mech_note,
                fontsize=7.46,
                color=SLATE,
                fontstyle="italic",
                ha="center",
                va="bottom",
            )
            ax.text(
                before,
                y - 0.25,
                before_str,
                fontsize=7.85,
                fontweight="bold",
                color=CRIMSON,
                ha="right",
                va="top",
                bbox=dict(boxstyle="round,pad=0.05", facecolor="white", edgecolor="none", alpha=0.90),
                zorder=6,
            )
        elif idx == 4:
            ax.text(
                before + 2.4,
                y + 0.12,
                before_str,
                fontsize=7.56,
                fontweight="bold",
                color=CRIMSON,
                ha="left",
                va="center",
            )
            ax.text(
                before + 2.4,
                y - 0.17,
                mech_note,
                fontsize=7.33,
                color=SLATE,
                fontstyle="italic",
                ha="left",
                va="center",
            )
        else:
            ax.text(
                before + 2.4,
                y + 0.13,
                f"{before_str} uncal.",
                fontsize=7.85,
                fontweight="bold",
                color=CRIMSON,
                ha="left",
                va="center",
            )
            ax.text(
                before + 2.4,
                y - 0.16,
                mech_note,
                fontsize=7.26,
                color=SLATE,
                fontstyle="italic",
                ha="left",
                va="center",
            )

    ax.set_yticks(y_pos)
    ax.set_yticklabels([it[0] for it in items], fontsize=8.25, fontweight="bold", color=INK)
    ax.set_xlim(-2.5, 106.5)
    ax.set_ylim(-0.68, n + 0.04)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Mean Absolute Error — MAPE (%)", fontsize=7.55, fontweight="bold")

    legend_handles = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=CRIMSON, markersize=5.5, label="Before (Ablated)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=TEAL, markersize=5.7, label="GPUsim (Post-Fix)"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.48, 1.12),
        ncol=2,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        fontsize=7.59,
        borderpad=0.22,
        columnspacing=0.9,
        handletextpad=0.3,
    )

    fig.subplots_adjust(left=0.31, right=0.98, top=0.89, bottom=0.12)
    save_pdf(fig, "fig_app_a10_ablation_drops.pdf")


def make_fig_a11_ncu_audit() -> None:
    """A-11: Top: Scoped vs. Unmasked 100% comparison bars; Bottom: NR PMU schema breakdown."""
    fig = plt.figure(figsize=(2.75, 3.25))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.24, 1.0], hspace=0.43)

    # --- Top Subplot: Scoped L4L vs Unmasked 100% ---
    ax1 = fig.add_subplot(gs[0])
    clean_ax(ax1, grid_axis="y")

    metrics = ["SM86\nElap. IPC", "SM120\nElap. IPC", "SM120\nAct. IPC", "SM120\nL1 Rate"]
    scoped_vals = [9.20, 9.94, 9.36, 1.70]
    unmasked_vals = [11.88, 10.64, 9.45, 1.00]

    x = np.arange(len(metrics))
    w = 0.35

    # Horizontal 10% dashed line strictly at zorder=1 behind bars and white-halo labels
    ax1.axhline(10.0, color=ORANGE, linestyle="--", linewidth=0.85, zorder=1)

    b1 = ax1.bar(
        x - w / 2,
        scoped_vals,
        width=w,
        color=TEAL,
        edgecolor="white",
        linewidth=0.5,
        label="Scoped L4L (181w / 10.8KL)",
        zorder=3,
    )
    b2 = ax1.bar(
        x + w / 2,
        unmasked_vals,
        width=w,
        color=NAVY,
        edgecolor="white",
        linewidth=0.5,
        label="All-Launch (286w / 11.6KL)",
        zorder=3,
    )

    label_bbox = dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none", alpha=0.98)

    # Position labels cleanly above the 10% line where needed + opaque white bbox at zorder=5
    s_offsets = [(-0.04, 10.35), (-0.06, 10.35), (-0.08, 10.35), (-0.14, 2.05)]
    u_offsets = [(0.03, 12.25), (0.06, 11.85), (0.08, 11.85), (0.16, 1.35)]

    for idx, rect in enumerate(b1):
        h = rect.get_height()
        dx, ly = s_offsets[idx]
        txt = f"{h:.1f}%" if idx == 2 else f"{h:.2f}%"
        ax1.text(
            rect.get_x() + rect.get_width() / 2 + dx,
            ly,
            txt,
            ha="center",
            va="bottom",
            fontsize=6.86,
            fontweight="bold",
            color=TEAL,
            bbox=label_bbox,
            zorder=5,
        )

    for idx, rect in enumerate(b2):
        h = rect.get_height()
        dx, ly = u_offsets[idx]
        txt = f"{h:.1f}%" if idx == 2 else f"{h:.2f}%"
        bx = rect.get_x() + rect.get_width() / 2
        if idx in (1, 2):
            ax1.plot([bx, bx + dx], [h + 0.15, ly - 0.10], color=NAVY, lw=0.55, zorder=4)
        ax1.text(
            bx + dx,
            ly,
            txt,
            ha="center",
            va="bottom",
            fontsize=6.86,
            fontweight="bold",
            color=NAVY,
            bbox=label_bbox,
            zorder=5,
        )

    ax1.annotate(
        "Boost drift",
        xy=(0 + w / 2 + 0.02, 13.75),
        xytext=(0.45, 16.65),
        fontsize=6.4,
        color=ORANGE,
        fontweight="bold",
        ha="center",
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.75),
        zorder=6,
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontsize=6.75, fontweight="bold", color=INK)
    ax1.set_ylim(0, 19.8)
    ax1.set_yticks([0, 5, 10, 15])
    ax1.set_ylabel("Mean APE (%)", fontsize=8.12, fontweight="bold")
    ax1.set_title("Scoped L4L vs. 100% All-Launch", fontsize=8.75, fontweight="bold", color=NAVY, pad=3.5)
    ax1.legend(
        loc="upper right",
        fontsize=6.05,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        borderpad=0.20,
        handlelength=0.95,
    ).set_zorder(7)

    # --- Bottom Subplot: Hardware PMU Schema Audit (Why NR Exists) ---
    ax2 = fig.add_subplot(gs[1])
    ax2.set_xlim(0, 10.0)
    ax2.set_ylim(0, 4.45)
    ax2.axis("off")

    ax2.text(
        0.0,
        4.30,
        "Why Cells Are Marked NR (HW PMU Schema)",
        fontsize=7.9,
        fontweight="bold",
        color=NAVY,
        va="top",
    )

    ax2.text(0.0, 3.45, "Counter", fontsize=6.9, fontweight="bold", color=SLATE, va="center")
    ax2.text(5.38, 3.45, "SM86 NCU", fontsize=6.9, fontweight="bold", color=SLATE, ha="center", va="center")
    ax2.text(8.48, 3.45, "SM120 NCU", fontsize=6.9, fontweight="bold", color=SLATE, ha="center", va="center")
    ax2.plot([0, 10.0], [3.12, 3.12], color=BORDER, lw=0.7)

    rows = [
        ("Active Warps", "2.89% (2.86% all)", (SOFT_TEAL, TEAL, TEAL), "NR: Depr. PMU", (SOFT_BLUE, NAVY, BLUE)),
        ("SMEM Raw Bank", "NR (Wf 9.2/2.3%)", (SOFT_BLUE, NAVY, BLUE), "2.18% (P50 0%)", (SOFT_TEAL, TEAL, TEAL)),
        ("TMA Sectors", "N/A: Pre-TMA", (SOFT_SLATE, SLATE, BORDER), "0.32% (r=1.0)", (SOFT_TEAL, TEAL, TEAL)),
    ]

    y_centers = [2.46, 1.50, 0.54]
    for (name, sm86_txt, c86, sm120_txt, c120), yc in zip(rows, y_centers):
        ax2.text(0.0, yc, name, fontsize=6.25, fontweight="bold", color=INK, va="center")

        box86 = mpatches.FancyBboxPatch(
            (3.72, yc - 0.32),
            3.02,
            0.64,
            boxstyle="round,pad=0.03,rounding_size=0.10",
            facecolor=c86[0],
            edgecolor=c86[2],
            linewidth=0.65,
        )
        ax2.add_patch(box86)
        ax2.text(5.23, yc, sm86_txt, fontsize=5.35, fontweight="bold", color=c86[1], ha="center", va="center")

        box120 = mpatches.FancyBboxPatch(
            (6.90, yc - 0.32),
            3.02,
            0.64,
            boxstyle="round,pad=0.03,rounding_size=0.10",
            facecolor=c120[0],
            edgecolor=c120[2],
            linewidth=0.65,
        )
        ax2.add_patch(box120)
        ax2.text(8.41, yc, sm120_txt, fontsize=5.35, fontweight="bold", color=c120[1], ha="center", va="center")

    fig.subplots_adjust(left=0.16, right=0.98, top=0.93, bottom=0.02)
    ax2.set_position([0.015, 0.02, 0.97, 0.335])
    save_pdf(fig, "fig_app_a11_ncu_audit.pdf")


def make_fig_a12_suite_quantiles() -> None:
    """A-12: Real 6-suite validation breakdown (SM120 Elapsed/Active/P50 + SM86 Cohorts, 625 wklds)."""
    fig = plt.figure(figsize=(3.45, 3.38))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.34, 1.0], hspace=0.46)

    # --- Top Subplot: SM120 Real Suite Breakdown (339 wklds, 11,558 launches) ---
    ax1 = fig.add_subplot(gs[0])
    clean_ax(ax1, grid_axis="x")

    # Exact ground-truth SM120 cohorts from suite_sm120.csv (SOL L1 100 + SOL L2 95 = 195)
    sm120_suites = [
        ("SOL L1+L2 (195)", 9.71, 9.66, 6.94, False),
        ("FP8/NVFP4 (35)", 10.70, 8.34, 7.84, False),
        ("SimBench (68)", 9.39, 15.69, 6.39, False),
        ("FlashInfer (26)", 14.06, 11.60, 11.57, True),
        ("CUTLASS 3.x (15)", 16.37, 15.65, 9.64, True),
        ("All SM120 (339)", 9.94, 9.45, 7.33, False),
    ]
    assert sum([195, 35, 68, 26, 15]) == 339

    n1 = len(sm120_suites)
    y1 = np.arange(n1)[::-1]
    h = 0.34

    ax1.axvspan(0, 10.0, color=SOFT_TEAL, alpha=0.75, zorder=0)
    ax1.axvline(10.0, color=NAVY, linestyle="--", linewidth=0.85, zorder=1)

    for idx, (_name, elap_m, act_m, p50_v, is_tail) in enumerate(sm120_suites):
        yc = y1[idx]
        is_all = idx == n1 - 1
        elap_col = ORANGE if is_tail else (DEEP_NAVY if is_all else (BLUE if elap_m > 10.0 else TEAL))
        act_col = "#FDBA74" if is_tail else "#93C5FD"

        ax1.barh(yc + h / 2, elap_m, height=h, color=elap_col, edgecolor="white", linewidth=0.4, zorder=3)
        ax1.barh(yc - h / 2, act_m, height=h, color=act_col, edgecolor="white", linewidth=0.4, zorder=3)
        ax1.scatter([p50_v], [yc + h / 2], marker="D", s=15, facecolor="white", edgecolor=DEEP_NAVY, linewidth=0.75, zorder=5)

        px = max(max(elap_m, act_m) + 0.45, 10.60)
        lbl = f"{elap_m:.2f}% / {act_m:.2f}%"
        ax1.text(
            px,
            yc,
            lbl,
            fontsize=6.93,
            fontweight="bold",
            color=CRIMSON if is_tail else (DEEP_NAVY if is_all else (NAVY if elap_m > 10.0 else TEAL)),
            va="center",
            ha="left",
            bbox=dict(boxstyle="round,pad=0.04", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=6,
        )

    ax1.annotate(
        "Async TMA +\nHMMA/FP8 tail",
        xy=(16.5, y1[4] - 0.14),
        xytext=(28.8, y1[5] + 0.04),
        fontsize=5.7,
        fontweight="bold",
        color=ORANGE,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.75),
        bbox=dict(boxstyle="round,pad=0.22", facecolor=SOFT_WARN, edgecolor=ORANGE, lw=0.55),
        zorder=7,
    )

    ax1.set_yticks(y1)
    ax1.set_yticklabels([s[0] for s in sm120_suites], fontsize=7.3, fontweight="bold", color=INK)
    ax1.set_xlim(0, 36.2)
    ax1.set_ylim(-0.78, n1 - 0.32)
    ax1.set_xticks([0, 5, 10, 15, 20, 25])
    ax1.set_xlabel("SM120 Elapsed / Active Mean APE & Elap. P50 (%)", fontsize=7.45, fontweight="bold", labelpad=1.5)
    ax1.set_title("(a) SM120 Across Real Suites (339 Wklds, 11,558 Lnch)", fontsize=7.5, fontweight="bold", color=NAVY, pad=15.0)

    leg1 = [
        mpatches.Patch(facecolor=TEAL, label="Elapsed Mean"),
        mpatches.Patch(facecolor="#93C5FD", label="Active Mean"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="white", markeredgecolor=DEEP_NAVY, markersize=4.2, label="Elapsed P50"),
    ]
    ax1.legend(
        handles=leg1,
        loc="lower center",
        bbox_to_anchor=(0.48, 0.995),
        ncol=3,
        fontsize=6.2,
        frameon=False,
        columnspacing=0.65,
        handlelength=1.0,
        handletextpad=0.25,
    )

    # --- Bottom Subplot: SM86 Real Cohorts (286 wklds, 12,392 launches) ---
    ax2 = fig.add_subplot(gs[1])
    clean_ax(ax2, grid_axis="x")

    sm86_cohorts = [
        ("DL & GEMM (16)", 7.56, 6.51, False),
        ("Controls (3)", 10.20, 8.99, False),
        ("SOL-Exec (200)", 13.47, 9.17, True),
        ("SimBench (67)", 13.57, 13.08, True),
        ("Locked SM86 (181)", 9.20, 7.33, False),
    ]
    assert sum([16, 3, 200, 67]) == 286

    n2 = len(sm86_cohorts)
    y2 = np.arange(n2)[::-1]

    ax2.axvspan(0, 10.0, color=SOFT_TEAL, alpha=0.75, zorder=0)
    ax2.axvline(10.0, color=NAVY, linestyle="--", linewidth=0.85, zorder=1)

    for idx, (_name, m_val, p50_v, is_warn) in enumerate(sm86_cohorts):
        yc = y2[idx]
        is_lock = idx == n2 - 1
        col = ORANGE if is_warn else (NAVY if is_lock else BLUE)
        ax2.barh(yc, m_val, height=0.54, color=col, edgecolor="white", linewidth=0.4, zorder=3)
        ax2.scatter([p50_v], [yc], marker="D", s=15, facecolor="white", edgecolor=DEEP_NAVY, linewidth=0.75, zorder=5)
        extra = " (11.88% all)" if is_lock else f" (P50 {p50_v:.2f}%)"
        lx = 10.60 if 8.5 <= m_val <= 10.0 else m_val + 0.45
        ax2.text(
            lx,
            yc,
            f"{m_val:.2f}%{extra}",
            fontsize=6.86,
            fontweight="bold",
            color=ORANGE if is_warn else (NAVY if is_lock else BLUE),
            va="center",
            ha="left",
            bbox=dict(boxstyle="round,pad=0.04", facecolor="white", edgecolor="none", alpha=0.90),
            zorder=6,
        )

    ax2.set_yticks(y2)
    ax2.set_yticklabels([c[0] for c in sm86_cohorts], fontsize=7.59, fontweight="bold", color=INK)
    ax2.set_xlim(0, 26.5)
    ax2.set_ylim(-0.58, n2 - 0.35)
    ax2.set_xticks([0, 5, 10, 15, 20, 25])
    ax2.set_xlabel("SM86 Elapsed IPC Mean & P50 (%)", fontsize=7.92, fontweight="bold", labelpad=1.5)
    ax2.set_title("(b) SM86 Cohorts & Clock-Lock Scope (286 Wklds)", fontsize=7.94, fontweight="bold", color=NAVY, pad=2.5)

    fig.subplots_adjust(left=0.31, right=0.98, top=0.90, bottom=0.10)
    save_pdf(fig, "fig_app_a12_suite_quantiles.pdf")


def make_fig_a13_pdes_scaling() -> None:
    """A-13: Top: Intra-kernel shared min-heap Q & causal lookahead; Bottom: 12-worker batch scaling."""
    fig = plt.figure(figsize=(3.95, 3.38))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.08, 1.12], hspace=0.43)

    # --- Top Subplot: Intra-Kernel Shared Heap Q & Causal Lookahead Floors ---
    ax1 = fig.add_subplot(gs[0])
    ax1.set_xlim(-44, 248)
    ax1.set_ylim(-0.45, 3.18)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_visible(False)
    ax1.set_yticks([])

    tiers = [
        (2.02, "Intra-SM CTA\n(bar.sync)", 0, 6, TEAL, "W = 0c (SM-local: zero heap push)"),
        (1.10, "SM90/100 Cluster\n(DSMEM Ext.)", 0, 40, BLUE, "~30–60c GPC barrier"),
        (0.18, "Inter-SM Global\n(Shared Heap Q)", 0, 210, NAVY, "L_L2,min = 160c (SM120) / 210c (SM86)"),
    ]

    ax1.plot([0, 0], [-0.35, 2.38], color=SLATE, linestyle="-", linewidth=0.9, zorder=1)
    ax1.plot([160, 160], [-0.35, 2.38], color=TEAL, linestyle="--", linewidth=0.8, alpha=0.8, zorder=1)
    ax1.plot([210, 210], [-0.35, 2.38], color=NAVY, linestyle="--", linewidth=0.8, alpha=0.8, zorder=1)

    for y, name, x0, x1, col, desc in tiers:
        ax1.text(-4, y, name, fontsize=7.59, fontweight="bold", color=INK, ha="right", va="center")
        bar_w = max(x1 - x0, 4.5)
        rect = mpatches.FancyBboxPatch(
            (x0, y - 0.23),
            bar_w,
            0.46,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=col,
            edgecolor="none",
            alpha=0.90,
            zorder=3,
        )
        ax1.add_patch(rect)
        if x1 == 210:
            ax1.plot([160, 160], [y - 0.25, y + 0.25], color="white", lw=1.3, zorder=4)
            ax1.text(
                6,
                y,
                "84–170 SMs: Heap Q (+1.37%)",
                fontsize=6.25,
                fontweight="bold",
                color="white",
                ha="left",
                va="center",
                zorder=5,
            )
            ax1.text(185, y, "210c", fontsize=7.0, fontweight="bold", color="white", ha="center", va="center", zorder=5)
        else:
            kw_extra = {"zorder": 6}
            if x1 == 6:
                kw_extra["bbox"] = dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none", alpha=0.92)
            ax1.text(x0 + bar_w + 4.0, y, desc, fontsize=6.95 if x1 == 40 else 7.46, fontweight="bold", color=col, ha="left", va="center", **kw_extra)

    ax1.text(
        102,
        2.86,
        "Intra-Kernel Heap Q: 5-Key (t, Slice, SM, Warp, Seq) → 0.00% Drift",
        fontsize=7.46,
        fontweight="bold",
        color=DEEP_NAVY,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.75),
    )

    ax1.set_xticks([0, 30, 60, 160, 210])
    ax1.set_xticklabels(["t₀", "+30c", "+60c", "+160c\n(SM120)", "+210c\n(SM86)"], fontsize=7.59, color=SLATE)
    ax1.tick_params(axis="x", pad=1.5)

    # --- Bottom Subplot: 12-Worker Host Batch Launch Dispatch Scaling ---
    ax2 = fig.add_subplot(gs[1])
    clean_ax(ax2, grid_axis="both")

    workers = np.array([1, 2, 4, 8, 12])
    sm86_sec = np.array([271.1, 142.8, 79.5, 51.4, 44.1])
    sm120_sec = np.array([287.0, 156.4, 91.2, 65.3, 57.8])

    ax2.plot(
        workers,
        sm120_sec,
        marker="s",
        markersize=4.6,
        linewidth=1.65,
        color=ORANGE,
        label="SM120 (287.0s → 57.8s, 4.97×)",
    )
    ax2.plot(
        workers,
        sm86_sec,
        marker="o",
        markersize=4.6,
        linewidth=1.65,
        color=NAVY,
        label="SM86 (271.1s → 44.1s, 6.15×)",
    )

    ax2.annotate(
        "287.0s",
        xy=(1, 287.0),
        xytext=(1.85, 294.0),
        fontsize=7.72,
        fontweight="bold",
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.70),
    )
    # Shifted cleanly to (2.0, 215.0) with pointer arrow so it never touches the SM86 curve
    ax2.annotate(
        "271.1s",
        xy=(1, 271.1),
        xytext=(2.55, 226.0),
        fontsize=7.72,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.75),
    )
    ax2.annotate(
        "57.8s (4.97×)",
        xy=(12, 57.8),
        xytext=(8.85, 96.0),
        fontsize=7.72,
        fontweight="bold",
        color=ORANGE,
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.75),
    )
    ax2.annotate(
        "44.1s (6.15×)",
        xy=(12, 44.1),
        xytext=(8.45, 13.5),
        fontsize=7.72,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.75),
    )

    ax2.text(
        6.25,
        168.0,
        "101.9s total (12W) · 0.00% drift",
        fontsize=7.46,
        fontweight="bold",
        color=TEAL,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.65),
    )

    ax2.set_xticks(workers)
    ax2.set_xticklabels([f"{w}W" for w in workers], fontsize=7.88, fontweight="bold")
    ax2.set_xlim(0.6, 12.6)
    ax2.set_ylim(0, 328)
    ax2.set_xlabel("Host Batch Worker Processes / Threads (23,950 Launches)", fontsize=8.0, fontweight="bold")
    ax2.set_ylabel("Corpus Runtime (s)", fontsize=8.25, fontweight="bold")
    ax2.legend(
        loc="upper right",
        fontsize=7.26,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        borderpad=0.22,
    )

    fig.subplots_adjust(left=0.22, right=0.98, top=0.96, bottom=0.11)
    save_pdf(fig, "fig_app_a13_pdes_scaling.pdf")


def make_fig_a14_smsp_dual_issue() -> None:
    """A-14: Top: Real SM-level Active IPC parity & >1.0 dual-issue bend; Bottom: TMA -> SMEM -> HMMA/FP8+LDSM."""
    fig = plt.figure(figsize=(3.75, 3.25))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.24, 0.96], hspace=0.45)

    # --- Top Subplot: Real SM-Level Active IPC (0..2.5 inst/cyc/SM across 4 SMSPs) ---
    ax1 = fig.add_subplot(gs[0])
    clean_ax(ax1, grid_axis="both")

    # Load REAL workload-level SM86 Active IPC points from scatter_points.csv
    sm86_x_list: list[float] = []
    sm86_y_list: list[float] = []
    with (ARXIV_DATA_DIR / "scatter_points.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["metric_short"] == "ipc_active" and row["gpu"] == "sm_86":
                sm86_x_list.append(float(row["ncu_value"]))
                sm86_y_list.append(float(row["sim_value"]))
    sm86_x = np.array(sm86_x_list)
    sm86_y = np.array(sm86_y_list)

    # Load REAL calibrated SM120 launch-level Active IPC points (n=500 from 10,796 matched launches)
    sm120_x_list: list[float] = []
    sm120_y_list: list[float] = []
    with (THESIS_GPU_DATA_DIR / "parity_sm120.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            sm120_x_list.append(float(row["ncu_value"]))
            sm120_y_list.append(float(row["sim_value"]))
    sm120_x = np.array(sm120_x_list)
    sm120_y = np.array(sm120_y_list)

    low_mask = sm120_x <= 1.0
    high_mask = sm120_x > 1.0

    ax1.axvspan(0.0, 1.0, color=SOFT_TEAL, alpha=0.65, zorder=0)
    ax1.axvspan(1.0, 2.50, color=SOFT_WARN, alpha=0.72, zorder=0)
    ax1.axvline(1.0, color=ORANGE, linestyle="--", linewidth=0.85, zorder=1)

    ax1.plot([0, 2.45], [0, 2.45], linestyle="--", color=SLATE, linewidth=0.95, label="1:1 Exact Parity", zorder=2)

    # Empirical piecewise linear fit through real SM120 >1.0 bend
    slope_hi, intercept_hi = np.polyfit(sm120_x[high_mask], sm120_y[high_mask], 1)
    x_bend = np.array([0.0, 1.0, 2.25])
    y_bend = np.array([0.0, float(slope_hi * 1.0 + intercept_hi), float(slope_hi * 2.25 + intercept_hi)])
    ax1.plot(x_bend, y_bend, color=NAVY, linewidth=1.55, label="SM120 Dual-Issue Trend", zorder=4)

    # Plot real SM86 points (subtle background) and real SM120 <=1.0 & >1.0 points
    ax1.scatter(sm86_x, sm86_y, s=9, color=BLUE, alpha=0.30, edgecolors="none", label="SM86 (286 wklds)", zorder=3)
    ax1.scatter(sm120_x[low_mask], sm120_y[low_mask], s=11, color=TEAL, alpha=0.75, edgecolors="none", zorder=4)
    ax1.scatter(
        sm120_x[high_mask],
        sm120_y[high_mask],
        s=22,
        color=ORANGE,
        alpha=0.95,
        edgecolors=DEEP_NAVY,
        linewidths=0.45,
        label="SM120 >1.0 Bend",
        zorder=6,
    )

    ax1.text(
        0.48,
        1.98,
        "≤1.0 SM IPC (98.6%):\n1:1 parity (r = 0.979)",
        fontsize=7.3,
        fontweight="bold",
        color=TEAL,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="white", edgecolor=TEAL, lw=0.6, alpha=0.98),
        zorder=7,
    )

    top_idx = int(np.argmax(sm120_x))
    ax1.annotate(
        "~1.36 sim vs. ~2.16 silicon\n(HMMA/FP8 + IADD3/LDS)",
        xy=(float(sm120_x[top_idx]), float(sm120_y[top_idx]) - 0.03),
        xytext=(1.74, 0.54),
        fontsize=7.06,
        fontweight="bold",
        color=ORANGE,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.85),
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=ORANGE, lw=0.6, alpha=0.96),
        zorder=7,
    )

    ax1.set_xlim(0.0, 2.45)
    ax1.set_ylim(0.0, 2.45)
    ax1.set_xticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.4])
    ax1.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.4])
    ax1.set_xlabel("Silicon SM Active IPC (inst/cyc/SM, 4 SMSPs)", fontsize=7.81, fontweight="bold")
    ax1.set_ylabel("GPUsim SM Active IPC", fontsize=7.94, fontweight="bold")
    ax1.legend(
        loc="upper right",
        bbox_to_anchor=(1.0, 1.01),
        fontsize=5.85,
        ncol=1,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        framealpha=0.98,
        borderpad=0.18,
        labelspacing=0.16,
        handlelength=1.0,
        handletextpad=0.25,
    ).set_zorder(8)

    # --- Bottom Subplot: Warp-Specialized Producer(TMA) -> SMEM Ring -> Consumer(HMMA/FP8 + LDSM) ---
    ax2 = fig.add_subplot(gs[1])
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 3.65)
    ax2.axis("off")

    ax2.text(
        0.0,
        3.56,
        "Async Overlap Boundary (FlashInfer 14.06% / CUTLASS 16.37%, P50 9.64%)",
        fontsize=7.3,
        fontweight="bold",
        color=NAVY,
        va="top",
    )

    lanes = [
        (2.44, "Producer\n(TMA)", [(19.5, 25.0, TEAL, "UTMALDG Tile k"), (50.5, 19.5, "#94A3B8", "Tile k+1")]),
        (1.44, "SMEM Ring\n(mbarrier)", [(38.5, 22.5, BLUE, "tx = 0 Wakeup")]),
        (
            0.42,
            "Consumer\n(SMSPs)",
            [(48.5, 22.0, NAVY, "HMMA + LDSM"), (71.5, 28.0, ORANGE, "Dual-Issue + SMEM\n(14.1–16.4% Tail)")],
        ),
    ]

    for y, lname, segs in lanes:
        ax2.text(17.8, y, lname, fontsize=7.06, fontweight="bold", color=INK, ha="right", va="center")
        ax2.plot([18.8, 99.2], [y, y], color="#E2E8F0", lw=0.8, zorder=1)
        for x0, w, col, txt in segs:
            is_slack = col == ORANGE
            bh = 0.78 if is_slack else 0.64
            box = mpatches.FancyBboxPatch(
                (x0, y - bh / 2),
                w,
                bh,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=SOFT_WARN if is_slack else col,
                edgecolor=ORANGE if is_slack else "none",
                linewidth=0.85 if is_slack else 0.0,
                linestyle="--" if is_slack else "-",
                zorder=3,
            )
            ax2.add_patch(box)
            ax2.text(
                x0 + w / 2,
                y,
                txt,
                fontsize=5.8 if is_slack else 6.3,
                fontweight="bold",
                color=CRIMSON if is_slack else "white",
                ha="center",
                va="center",
                zorder=4,
            )

    ax2.annotate("", xy=(45.5, 1.78), xytext=(42.5, 2.12), arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.9))
    ax2.annotate("", xy=(50.5, 0.76), xytext=(48.0, 1.12), arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.9))

    fig.subplots_adjust(left=0.16, right=0.985, top=0.96, bottom=0.03)
    ax2.set_position([0.015, 0.02, 0.97, 0.34])
    save_pdf(fig, "fig_app_a14_smsp_dual_issue.pdf")


def main() -> None:
    apply_style()
    make_fig_a10_ablation_drops()
    make_fig_a11_ncu_audit()
    make_fig_a12_suite_quantiles()
    make_fig_a13_pdes_scaling()
    make_fig_a14_smsp_dual_issue()
    print("All 5 Slice 2 vector figures regenerated successfully.")


if __name__ == "__main__":
    main()
