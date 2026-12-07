#!/usr/bin/env python3
"""
Build Section 1 (Opening & Unified Locality Primers, Pages 2..12) and
Section 5 (Trilogy Synthesis, Pages 110..111) progressive vector PDFs (13 PDFs total).
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common_canvas import (
    AMBER, BORDER, CRIMSON, DARK_ORG, DARK_RED, DARK_TEAL, INK, LIGHT_BG,
    MAIN_FIG_DIR, MUTED, NAVY, ORANGE, PALE_BLUE, PALE_TEAL, SLATE,
    SOFT_AMBER, SOFT_BLUE, SOFT_RED, SOFT_SLATE, SOFT_TEAL, TEAL, WARM_BG,
    arrow, banner, dim_zone, focus_zone, mm_axes, new_canvas, pill, rbox,
    save_stepwise_fig,
)


# =============================================================================
# 1. fig_ov_01_speedwall (Pages 2..3, 2 steps)
# =============================================================================
def _draw_ov_01(step: int):
    fig, ax = new_canvas()

    # Left Zone (x = 1.5 .. 77.5)
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "WHY SIMULATE?", "Test Unbuilt Chips Before $50M+ Silicon", NAVY, SOFT_BLUE, fontsize=6.2, badge_w=19.0)

    rbox(ax, 3.8, 55.2, 71.4, 9.2, fc=WARM_BG, ec=ORANGE, lw=0.65, r=1.3)
    ax.text(5.8, 61.4, "Scientific Analogy:", fontsize=6.1, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(5.8, 57.6, "Like molecular dynamics before synthesizing a catalyst, architects\ntest 100s of cache & queue layouts in software before fabrication.", fontsize=5.65, color=INK, va="center")

    steps_left = [
        (41.2, "1. Sweep 100s of Candidate Knobs", "Cache sizes (KB-MB), sector rules, queue depths, prefetchers", SOFT_BLUE, NAVY),
        (24.8, "2. Software Architectural Simulator", "Predicts execution speed (IPC) & cache misses before Verilog RTL", SOFT_TEAL, TEAL),
        (8.4, "3. Freeze Best 1-2 Designs for Silicon", "Once RTL / silicon masks are built, resizing caches is impossible", WARM_BG, DARK_ORG),
    ]
    for y_bot, hdr, sub, bg, col in steps_left:
        rbox(ax, 5.2, y_bot, 68.6, 11.4, fc=bg, ec=col, lw=0.75, r=1.4)
        ax.text(8.2, y_bot + 7.6, hdr, fontsize=6.4, fontweight="bold", color=col, va="center")
        ax.text(8.2, y_bot + 3.4, sub, fontsize=5.55, color=SLATE, va="center")
    arrow(ax, 39.5, 41.0, 39.5, 36.5, color=NAVY, lw=1.1)
    arrow(ax, 39.5, 24.6, 39.5, 20.1, color=TEAL, lw=1.1)
    pill(ax, 39.5, 4.4, 68.6, 4.4, "Goal: Near-silicon accuracy at interactive exploration speed", fc=NAVY, tc="#FFFFFF", fontsize=5.7)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 72.2, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 1.5, 76.0, 72.2)

    # Right Zone (x = 80.5 .. 157.3)
    rbox(ax, 80.5, 1.5, 76.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.5, 66.2, 74.8, 6.4, "SPEED WALL", "Cycle Sims Run 100,000x Slower Than Silicon", CRIMSON, SOFT_RED, fontsize=6.15, badge_w=17.0)

    ax_bar = mm_axes(fig, 103.5, 21.8, 50.2, 40.2)
    labels = [
        "Open Cycle Sims\n(Accel-Sim, gem5)",
        "Open Trace Sims\n(ChampSim)",
        "Closed Industry\n(NVArchSim, ASIM)",
        "Real GPU / CPU\nSilicon Hardware",
    ]
    speeds = [3.5e4, 1.2e5, 3.0e5, 8.0e10]
    bar_cols = [CRIMSON, "#E11D48", AMBER, TEAL]
    y_pos = np.arange(len(labels))
    ax_bar.barh(y_pos, speeds, height=0.56, color=bar_cols, edgecolor="none", zorder=3)
    ax_bar.set_xscale("log")
    ax_bar.set_xlim(5e3, 8e11)
    ax_bar.set_yticks(y_pos)
    ax_bar.set_yticklabels(labels, fontsize=5.55, fontweight="bold", color=INK)
    ax_bar.set_xlabel("Throughput (Instructions / Second, log scale)", fontsize=5.75, fontweight="bold", color=INK)
    ax_bar.grid(axis="x", linestyle=":", linewidth=0.55, color=BORDER, zorder=1)

    annots = ["~30-54K/s (Weeks)", "~120K/s (Days)", "~300K/s (Closed)", "~100B/s (Seconds)"]
    for yi, sp, txt, col in zip(y_pos, speeds, annots, bar_cols):
        tx = sp * 1.38 if sp < 1e8 else sp / 900.0
        tcol = "#FFFFFF" if sp > 1e8 else (DARK_RED if col in (CRIMSON, "#E11D48") else DARK_ORG)
        ax_bar.text(tx, yi, txt, va="center", ha="left", fontsize=5.4, fontweight="bold", color=tcol, zorder=5)

    rbox(ax, 82.6, 3.4, 72.6, 11.2, fc=SOFT_RED, ec=CRIMSON, lw=0.75, r=1.3)
    ax.text(84.8, 10.8, "Why So Slow?  Every clock tick updates 1,000s of queues & wires!", fontsize=5.85, fontweight="bold", color=DARK_RED, va="center")
    ax.text(84.8, 6.4, "Can program locality unlock industrial speed at cycle accuracy?", fontsize=5.75, fontweight="bold", color=NAVY, va="center")
    focus_zone(ax, 80.5, 1.5, 76.8, 72.2, color=CRIMSON)
    return fig


# =============================================================================
# 2. fig_ov_02_cache_lines (Pages 4..5, 2 steps)
# =============================================================================
def _draw_ov_02(step: int):
    fig, ax = new_canvas()

    # Left Zone
    rbox(ax, 1.5, 1.5, 75.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 73.5, 6.4, "STEP 1", "Why Chips Need Caches: The Memory Speed Gap", NAVY, SOFT_BLUE, fontsize=6.15, badge_w=12.5)

    rbox(ax, 5.0, 32.5, 18.5, 24.0, fc=SOFT_BLUE, ec=NAVY, lw=0.9, r=1.4)
    ax.text(14.25, 47.0, "Compute\nCore", ha="center", va="center", fontsize=7.0, fontweight="bold", color=NAVY)
    ax.text(14.25, 38.0, "1 cycle\nmath", ha="center", va="center", fontsize=5.9, color=SLATE)

    rbox(ax, 30.5, 38.5, 43.5, 23.5, fc=SOFT_TEAL, ec=TEAL, lw=0.9, r=1.4)
    ax.text(52.25, 57.5, "On-Chip SRAM Cache", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DARK_TEAL)
    ax.text(52.25, 52.3, "\"Fast Lab Workbench\"", ha="center", va="center", fontsize=6.1, fontweight="bold", color=TEAL)
    ax.text(52.25, 45.0, "• Latency: ~4 to 30 cycles\n• Capacity: Small (KBs to MBs)", ha="center", va="center", fontsize=5.8, color=INK)
    arrow(ax, 23.8, 49.5, 30.2, 49.5, color=TEAL, lw=1.25, style="<->")
    ax.text(27.0, 53.0, "HIT\nFast!", ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 30.5, 11.5, 43.5, 22.0, fc=SOFT_RED, ec=CRIMSON, lw=0.9, r=1.4)
    ax.text(52.25, 29.2, "Off-Chip DRAM Memory", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DARK_RED)
    ax.text(52.25, 24.2, "\"Distant Supply Warehouse\"", ha="center", va="center", fontsize=6.1, fontweight="bold", color=CRIMSON)
    ax.text(52.25, 17.2, "• Latency: ~200 to 500 cycles\n• Capacity: Huge (16 to 96 GB)", ha="center", va="center", fontsize=5.8, color=INK)
    arrow(ax, 14.25, 32.2, 30.2, 22.5, color=CRIMSON, lw=1.15, rad=0.18, style="<->")
    ax.text(17.5, 21.5, "MISS (100x slower!)", ha="center", va="center", fontsize=5.6, fontweight="bold", color=DARK_RED)

    pill(ax, 39.25, 5.2, 70.0, 4.8, "90% of timing simulation is predicting Cache Hits vs. DRAM Misses", fc=NAVY, tc="#FFFFFF", fontsize=5.65)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 75.5, 72.2, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 1.5, 75.5, 72.2)

    # Right Zone
    rbox(ax, 80.0, 1.5, 77.3, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.0, 66.2, 75.3, 6.4, "STEP 2", "Hardware Moves Fixed-Size Boxes: Cache Lines", TEAL, SOFT_TEAL, fontsize=6.15, badge_w=12.5)

    ax.text(82.8, 61.4, "Hardware never fetches 4 bytes alone; it moves one contiguous box:", fontsize=5.85, fontweight="bold", color=INK, va="center")

    rbox(ax, 82.6, 39.5, 72.2, 18.8, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.3)
    ax.text(84.6, 55.4, "CPU Cache Line:  Addr Tag  +  64B Data Payload (16 x 4B)", fontsize=5.85, fontweight="bold", color=NAVY, va="center")
    rbox(ax, 84.6, 44.2, 11.8, 8.2, fc=NAVY, ec="none", r=0.9)
    ax.text(90.5, 48.3, "Addr Tag\n(\"Box ID\")", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(90.5, 41.2, "~5B Meta", ha="center", va="center", fontsize=4.85, fontweight="bold", color=MUTED)
    ax.plot([97.7, 97.7], [43.6, 52.8], color=BORDER, lw=0.85, ls="--")
    for k in range(8):
        bx = 99.0 + k * 6.75
        fc_cell = PALE_TEAL if k == 2 else SOFT_SLATE
        ec_cell = TEAL if k == 2 else BORDER
        rbox(ax, bx, 44.2, 6.15, 8.2, fc=fc_cell, ec=ec_cell, lw=0.6, r=0.6)
        lbl = "4B" if k != 7 else "..63B"
        ax.text(bx + 3.075, 48.3, lbl, ha="center", va="center", fontsize=4.95, fontweight=("bold" if k == 2 else "normal"), color=INK)
    ax.plot([99.0, 99.0, 152.4, 152.4], [43.6, 42.8, 42.8, 43.6], color=NAVY, lw=0.7)
    ax.text(125.7, 41.2, "64B Data Payload  (Byte Offset 0..63)", ha="center", va="center", fontsize=5.1, fontweight="bold", color=SLATE)

    rbox(ax, 82.6, 17.5, 72.2, 19.2, fc="#FFFFFF", ec=ORANGE, lw=0.8, r=1.3)
    ax.text(84.6, 33.8, "GPU Cache Line:  Shared Tag  +  128B Data (4 x 32B Sectors)", fontsize=5.8, fontweight="bold", color=DARK_ORG, va="center")
    rbox(ax, 84.6, 22.4, 11.8, 8.2, fc=ORANGE, ec="none", r=0.9)
    ax.text(90.5, 26.5, "Shared\nLine Tag", ha="center", va="center", fontsize=5.15, fontweight="bold", color="#FFFFFF")
    ax.text(90.5, 19.3, "~5B Meta", ha="center", va="center", fontsize=4.85, fontweight="bold", color=MUTED)
    ax.plot([97.7, 97.7], [21.8, 31.0], color=BORDER, lw=0.85, ls="--")
    for s in range(4):
        sx = 99.0 + s * 13.55
        rbox(ax, sx, 22.4, 12.75, 8.2, fc=(SOFT_AMBER if s != 2 else SOFT_SLATE), ec=(ORANGE if s != 2 else BORDER), lw=0.7, r=0.8)
        ax.text(sx + 6.375, 26.5, f"Sector {s}\n32 Bytes", ha="center", va="center", fontsize=5.25, fontweight="bold", color=(DARK_ORG if s != 2 else MUTED))
    ax.plot([99.0, 99.0, 152.4, 152.4], [21.8, 21.0, 21.0, 21.8], color=ORANGE, lw=0.7)
    ax.text(125.7, 19.3, "128B Data Payload  (4 x 32B Sectors)", ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_ORG)

    rbox(ax, 82.6, 3.4, 72.2, 11.2, fc=SOFT_TEAL, ec=TEAL, lw=0.7, r=1.3)
    ax.text(84.8, 10.6, "Spatial Locality:  Neighbors in the same box ride along for free!", fontsize=5.95, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(84.8, 6.3, "Temporal Locality:  Re-touching a box before eviction is an instant Hit.", fontsize=5.8, fontweight="bold", color=NAVY, va="center")
    focus_zone(ax, 80.0, 1.5, 77.3, 72.2, color=TEAL)
    return fig


# =============================================================================
# 3. fig_ov_03_reuse_distance (Pages 6..7, 2 steps)
# =============================================================================
def _draw_ov_03(step: int):
    fig, ax = new_canvas()

    # Left Zone
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "MATTSON '70", "Reuse Distance (RD): Distinct Intervening Lines", NAVY, SOFT_BLUE, fontsize=6.1, badge_w=18.0)

    ax.text(4.2, 61.2, "Stream of Cache-Line Touches (most recent moves to top of stack):", fontsize=5.75, fontweight="bold", color=INK, va="center")

    seq = [("t=1", "A", NAVY, SOFT_BLUE), ("t=2", "B", TEAL, SOFT_TEAL), ("t=3", "C", ORANGE, SOFT_AMBER),
           ("t=4", "B", TEAL, SOFT_TEAL), ("t=5", "A", NAVY, PALE_BLUE)]
    for idx, (tlbl, blk, col, bg) in enumerate(seq):
        cx = 11.0 + idx * 14.2
        ax.text(cx, 56.0, tlbl, ha="center", va="center", fontsize=5.6, fontweight="bold", color=SLATE)
        rbox(ax, cx - 5.2, 46.5, 10.4, 7.6, fc=bg, ec=col, lw=(1.2 if idx in (0, 4) else 0.75), r=1.1)
        ax.text(cx, 50.3, f"Line {blk}", ha="center", va="center", fontsize=6.4, fontweight="bold", color=col)

    ax.plot([11.0, 11.0, 67.8, 67.8], [45.5, 42.2, 42.2, 45.5], color=ORANGE, lw=1.1)
    rbox(ax, 12.0, 29.0, 55.0, 11.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.3)
    ax.text(39.5, 36.8, "Intervening accesses:  B, C, B   (3 steps total)", ha="center", va="center", fontsize=5.95, color=INK)
    ax.text(39.5, 32.2, "Distinct cache lines:  { B, C }   =>   RD(A) = 2", ha="center", va="center", fontsize=6.4, fontweight="bold", color=DARK_ORG)

    rbox(ax, 4.2, 12.0, 70.6, 13.8, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.3)
    ax.text(6.6, 21.8, "Book-Stack Intuition (Least-Recently-Used / LRU):", fontsize=6.1, fontweight="bold", color=NAVY, va="center")
    ax.text(6.6, 16.0, "Every time you read a book, place it on TOP of your desk pile.\nReuse Distance = how many OTHER books sit above it right now!", fontsize=5.7, color=SLATE, va="center")

    pill(ax, 39.5, 5.4, 70.6, 4.8, "Hardware-independent property of the workload's memory stream", fc=NAVY, tc="#FFFFFF", fontsize=5.65)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 72.2, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 1.5, 76.0, 72.2)

    # Right Zone
    rbox(ax, 80.5, 1.5, 76.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.5, 66.2, 74.8, 6.4, "ONE PASS", "Stack Inclusion Sizes Every Cache at Once", TEAL, SOFT_TEAL, fontsize=6.15, badge_w=15.5)

    ax.text(98.5, 61.5, "LRU Stack Before t=5:", ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
    stack_rows = [
        (52.8, "Depth 0 (Top):  Line B", "C <= 2 -> MISS", SOFT_TEAL, TEAL, DARK_RED),
        (44.6, "Depth 1:         Line C", "(A was evicted)", SOFT_AMBER, ORANGE, DARK_RED),
        (29.8, "Depth 2 (RD=2): Line A", "C >= 3 -> HIT!", PALE_BLUE, NAVY, DARK_TEAL),
        (21.4, "Depth 3+:  Older Lines", "(Still in cache)", SOFT_SLATE, MUTED, DARK_TEAL),
    ]
    for sy, blbl, rlbl, bg, col, rcol in stack_rows:
        rbox(ax, 82.8, sy, 33.8, 6.8, fc=bg, ec=col, lw=0.8, r=1.0)
        ax.text(84.2, sy + 4.7, blbl, fontsize=5.4, fontweight="bold", color=col, va="center")
        ax.text(84.2, sy + 1.8, rlbl, fontsize=5.0, fontweight="bold", color=rcol, va="center")

    ax.plot([82.2, 117.2], [41.8, 41.8], color=CRIMSON, lw=1.2, ls="--")
    ax.text(99.7, 39.2, "Capacity Cut (C = 2 vs. C >= 3)", ha="center", va="center", fontsize=4.9, fontweight="bold", color=CRIMSON)

    ax_mrc = mm_axes(fig, 126.2, 22.8, 28.2, 34.5)
    caps = [1, 2, 4, 8, 16, 32]
    miss = [0.88, 0.72, 0.35, 0.12, 0.10, 0.09]
    ax_mrc.plot(range(len(caps)), miss, "-o", color=TEAL, lw=1.6, markersize=3.8)
    ax_mrc.axvline(3, color=ORANGE, ls="--", lw=1.0)
    ax_mrc.text(3.15, 0.62, "Working-Set\nKnee!", fontsize=5.3, fontweight="bold", color=DARK_ORG)
    ax_mrc.set_xticks(range(len(caps)))
    ax_mrc.set_xticklabels(["1", "2", "4", "8", "16", "32"], fontsize=5.2)
    ax_mrc.set_ylim(0, 1.0)
    ax_mrc.set_title("Miss-Ratio Curve", fontsize=5.8, fontweight="bold", color=NAVY, pad=3.5)
    ax_mrc.set_xlabel("Capacity C (lines)", fontsize=5.4, fontweight="bold")
    ax_mrc.set_ylabel("Miss Ratio", fontsize=5.4, fontweight="bold")

    rbox(ax, 82.6, 3.4, 72.6, 11.2, fc=SOFT_TEAL, ec=TEAL, lw=0.75, r=1.3)
    ax.text(84.8, 10.6, "Inclusion Law:   Hit at capacity C   <=>   Reuse Distance RD < C", fontsize=5.95, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(84.8, 6.3, "This single locality principle powers all three chapters of my thesis!", fontsize=5.75, fontweight="bold", color=NAVY, va="center")
    focus_zone(ax, 80.5, 1.5, 76.8, 72.2, color=TEAL)
    return fig


# =============================================================================
# 4. fig_ov_04_bottlenecks (Pages 8..10, 3 steps)
# =============================================================================
def _draw_ov_04(step: int):
    fig, ax = new_canvas()

    # Column 1 (always drawn)
    rbox(ax, 1.5, 1.5, 50.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.4, 66.2, 49.0, 6.4, "PART I · CH. 3", "Lockstep GPUs", ORANGE, WARM_BG, fontsize=6.4, badge_w=18.2)
    rbox(ax, 3.5, 44.5, 46.8, 19.2, fc="#FFFFFF", ec=ORANGE, lw=0.75, r=1.3)
    ax.text(26.9, 60.2, "1. ~80% Synchronized Idle Stalls", ha="center", va="center", fontsize=6.1, fontweight="bold", color=DARK_ORG)
    rbox(ax, 5.8, 51.0, 30.2, 5.8, fc=SOFT_AMBER, ec=ORANGE, lw=0.7, r=0.7)
    ax.text(20.9, 53.9, "80% Stalled on Memory", ha="center", va="center", fontsize=5.45, fontweight="bold", color=DARK_ORG)
    rbox(ax, 36.4, 51.0, 11.4, 5.8, fc=PALE_TEAL, ec=TEAL, lw=0.7, r=0.7)
    ax.text(42.1, 53.9, "20%", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_TEAL)
    ax.text(26.9, 47.4, "Cycle sims still tick every queue!", ha="center", va="center", fontsize=5.6, fontweight="bold", color=CRIMSON)

    rbox(ax, 3.5, 16.5, 46.8, 25.0, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.3)
    ax.text(26.9, 38.2, "2. Shared Tag + 4x32B Sectors (128B)", ha="center", va="center", fontsize=5.8, fontweight="bold", color=NAVY)
    rbox(ax, 5.2, 27.6, 7.8, 7.2, fc=NAVY, ec="none", r=0.8)
    ax.text(9.1, 31.2, "Line\nTag", ha="center", va="center", fontsize=5.05, fontweight="bold", color="#FFFFFF")
    ax.plot([14.1, 14.1], [27.0, 35.2], color=BORDER, lw=0.8, ls="--")
    for s, v in enumerate([1, 0, 1, 0]):
        sx = 15.2 + s * 8.4
        rbox(ax, sx, 27.6, 7.8, 7.2, fc=(PALE_TEAL if v else SOFT_SLATE), ec=(TEAL if v else BORDER), lw=0.6, r=0.7)
        ax.text(sx + 3.9, 31.2, f"S{s}\n32B", ha="center", va="center", fontsize=5.05, fontweight="bold", color=(DARK_TEAL if v else MUTED))
    ax.plot([15.2, 15.2, 48.2, 48.2], [27.1, 26.4, 26.4, 27.1], color=TEAL, lw=0.65)
    ax.text(31.7, 25.0, "128B Data (4 x 32B)", ha="center", va="center", fontsize=4.8, fontweight="bold", color=DARK_TEAL)
    ax.text(26.9, 20.0, "CPU whole-line cache models\nerr by 45% to 84% on GPUs!", ha="center", va="center", fontsize=5.45, color=DARK_RED, fontweight="bold")
    pill(ax, 26.9, 7.5, 46.5, 7.5, "Need: Skip idle clocks +\ncouple line tags & 32B sectors", fc=ORANGE, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 50.8, 72.2, color=ORANGE)
        return fig
    dim_zone(ax, 1.5, 1.5, 50.8, 72.2)

    # Column 2 (drawn on step >= 2)
    rbox(ax, 54.0, 1.5, 50.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 54.9, 66.2, 49.0, 6.4, "PART II · CH. 4", "Confidential Memory", NAVY, SOFT_BLUE, fontsize=6.2, badge_w=18.5)
    rbox(ax, 56.0, 38.0, 46.8, 25.7, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.3)
    ax.text(79.4, 60.2, "1. Strict Corporate IP Boundary", ha="center", va="center", fontsize=6.1, fontweight="bold", color=DARK_RED)
    rbox(ax, 58.0, 42.0, 18.5, 14.0, fc=SOFT_BLUE, ec=NAVY, lw=0.65, r=1.0)
    ax.text(67.25, 49.0, "Customer\nBinary &\n10M Trace", ha="center", va="center", fontsize=5.5, fontweight="bold", color=NAVY)
    ax.plot([79.4, 79.4], [40.5, 57.2], color=CRIMSON, lw=1.5, ls="--")
    pill(ax, 79.4, 49.0, 7.2, 5.2, "NO!", fc=CRIMSON, tc="#FFFFFF", fontsize=5.3)
    rbox(ax, 82.3, 42.0, 18.5, 14.0, fc=SOFT_SLATE, ec=SLATE, lw=0.65, r=1.0)
    ax.text(91.55, 49.0, "Architect\ngem5 Cache\nSweeps", ha="center", va="center", fontsize=5.5, fontweight="bold", color=SLATE)

    rbox(ax, 56.0, 16.5, 46.8, 18.8, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.3)
    ax.text(79.4, 31.8, "2. Multi-Config Sweeps Take Weeks", ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
    ax.text(79.4, 23.5, "10M requests x 100+ cache &\nDRAM configs = weeks of CPU time", ha="center", va="center", fontsize=5.65, color=INK)
    pill(ax, 79.4, 7.5, 46.5, 7.5, "Need: 10x shorter confidential\nsynthetic trace preserving locality", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    if step == 2:
        focus_zone(ax, 54.0, 1.5, 50.8, 72.2, color=NAVY)
        return fig
    dim_zone(ax, 54.0, 1.5, 50.8, 72.2)

    # Column 3 (drawn on step == 3)
    rbox(ax, 106.5, 1.5, 50.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 107.4, 66.2, 49.0, 6.4, "PART III · CH. 5", "Out-of-Order CPUs", TEAL, SOFT_TEAL, fontsize=6.2, badge_w=19.0)
    rbox(ax, 108.5, 36.5, 46.8, 27.2, fc="#FFFFFF", ec=TEAL, lw=0.75, r=1.3)
    ax.text(131.9, 60.2, "1. >80% Warm Loop Redundancy", ha="center", va="center", fontsize=6.05, fontweight="bold", color=DARK_TEAL)
    ax_p = mm_axes(fig, 112.5, 41.0, 39.0, 15.0)
    xs = np.linspace(0, 100, 160)
    ys = np.where(xs < 44, 1.65, np.where(xs < 53, 0.72, 1.22)) + np.random.default_rng(7).normal(0, 0.03, 160)
    ax_p.plot(xs, ys, color=NAVY, lw=1.2)
    ax_p.axvspan(0, 44, color=SOFT_AMBER, alpha=0.7)
    ax_p.axvspan(44, 53, color=PALE_TEAL, alpha=0.9)
    ax_p.axvspan(53, 100, color=SOFT_AMBER, alpha=0.7)
    ax_p.set_ylim(0.5, 2.05)
    ax_p.set_xticks([])
    ax_p.set_yticks([])
    ax_p.text(22, 1.84, "Warm Loop", ha="center", fontsize=5.0, fontweight="bold", color=DARK_ORG)
    ax_p.text(48.5, 1.84, "Shift", ha="center", fontsize=5.0, fontweight="bold", color=DARK_TEAL)
    ax_p.text(76, 1.84, "Warm Loop", ha="center", fontsize=5.0, fontweight="bold", color=DARK_ORG)

    rbox(ax, 108.5, 16.5, 46.8, 17.5, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.3)
    ax.text(131.9, 30.5, "2. Cold Cuts Wipe Warm Caches", ha="center", va="center", fontsize=6.05, fontweight="bold", color=DARK_RED)
    ax.text(131.9, 22.5, "Cutting disconnected snippets resets\ncaches & prefetchers (>25% error!)", ha="center", va="center", fontsize=5.6, color=INK)
    pill(ax, 131.9, 7.5, 46.5, 7.5, "Need: Skip steady loops while\ncarrying warm state across windows", fc=TEAL, tc="#FFFFFF", fontsize=5.55)
    focus_zone(ax, 106.5, 1.5, 50.8, 72.2, color=TEAL)
    return fig


# =============================================================================
# 5. fig_ov_05_trilogy_map (Pages 11..12, 2 steps)
# =============================================================================
def _draw_ov_05(step: int):
    fig, ax = new_canvas()
    cards = [
        (1.5, 50.8, ORANGE, WARM_BG, "PART I · CH. 3", "GPUsim (GPUs)",
         "Why Naive Reuse Fails:",
         "• 1 warp instruction touches up to\n  32 cache lines in one burst\n• Evicting a line tag drops all\n  four 32B sectors together",
         "Our Tailored Adaptation:",
         "• Jump across ~80% idle stalls\n• Advance clock by coalesced lines\n• 5 integers couple tags & sectors",
         "21.3x Speedup  |  <=0.44 pp MRC"),
        (54.0, 50.8, NAVY, SOFT_BLUE, "PART II · CH. 4", "Tab-RD (Memory)",
         "Why Naive AI Fails:",
         "• Generative AI predicts base-10\n  digits (+100B = 64B + 36B)\n• Single-digit slips split binary\n  64-byte cache blocks",
         "Our Tailored Adaptation:",
         "• Predict symbolic 1-64 stack depth\n  instead of fragile raw digits\n• Restore exact cached 64B blocks",
         "10x Shorter  |  MEMSYS Best Paper"),
        (106.5, 50.8, TEAL, SOFT_TEAL, "PART III · CH. 5", "VitaBeta (CPUs)",
         "Why Naive Pruning Fails:",
         "• Out-of-order CPUs graduate in\n  bursts: a 200c DRAM miss hides\n  younger 4c L1 cache hits",
         "Our Tailored Adaptation:",
         "• Stack RD separates hits vs misses\n• Keep ordered transition windows\n  carrying warm caches forward",
         "9.2x Single-Core  |  23.9x 4-Core"),
    ]

    shown_cards = cards[:2] if step == 1 else cards
    for idx, (x, w, col, bg, bdg, ttl, h1, b1, h2, b2, kpi) in enumerate(shown_cards):
        rbox(ax, x, 13.5, w, 60.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
        banner(ax, x + 0.9, 66.4, w - 1.8, 6.2, bdg, ttl, col, bg, fontsize=6.15, badge_w=18.2)

        rbox(ax, x + 2.0, 44.2, w - 4.0, 20.2, fc=SOFT_RED, ec=CRIMSON, lw=0.65, r=1.2)
        ax.text(x + 3.6, 61.0, h1, fontsize=5.95, fontweight="bold", color=DARK_RED, va="center")
        ax.text(x + 3.6, 51.5, b1, fontsize=5.5, color=INK, va="center")

        arrow(ax, x + w / 2.0, 43.9, x + w / 2.0, 40.3, color=col, lw=1.1)

        rbox(ax, x + 2.0, 21.0, w - 4.0, 19.0, fc="#FFFFFF", ec=col, lw=0.8, r=1.2)
        ax.text(x + 3.6, 36.8, h2, fontsize=5.95, fontweight="bold", color=(DARK_ORG if col == ORANGE else (DARK_TEAL if col == TEAL else NAVY)), va="center")
        ax.text(x + 3.6, 28.0, b2, fontsize=5.5, color=INK, va="center")

        pill(ax, x + w / 2.0, 16.8, w - 4.0, 4.8, kpi, fc=col, tc="#FFFFFF", fontsize=5.5)

    if step == 1:
        focus_zone(ax, 1.5, 13.5, 50.8, 60.2, color=ORANGE)
        focus_zone(ax, 54.0, 13.5, 50.8, 60.2, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 13.5, 50.8, 60.2)
    dim_zone(ax, 54.0, 13.5, 50.8, 60.2)
    focus_zone(ax, 106.5, 13.5, 50.8, 60.2, color=TEAL)

    rbox(ax, 1.5, 1.5, 155.8, 9.8, fc=SOFT_BLUE, ec=NAVY, lw=0.95, r=1.4)
    ax.text(79.4, 8.2, "Unified Dissertation Validation:  770 Total Workloads Across Silicon & Cycle Simulators", ha="center", va="center", fontsize=6.35, fontweight="bold", color=NAVY)
    ax.text(79.4, 4.1, "625 GPU Workloads (RTX 3090 Ti & 5090)   •   12 SPEC17 Memory Traces (gem5)   •   133 CPU Workloads (ChampSim & 4-Core gem5)", ha="center", va="center", fontsize=5.55, fontweight="bold", color=SLATE)
    return fig


# =============================================================================
# 6. fig_syn_01_trilogy (Pages 110..111, 2 steps)
# =============================================================================
def _draw_syn_01(step: int):
    fig, ax = new_canvas()

    # Top Zone
    rbox(ax, 1.5, 34.0, 155.8, 39.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 66.6, 153.8, 6.2, "SYNTHESIS", "One Mattson Locality Principle Tailored to Three Hardware Regimes", NAVY, SOFT_BLUE, fontsize=6.6, badge_w=17.5)

    col_specs = [
        (3.5, 48.8, ORANGE, WARM_BG, "Part I · Ch. 3: GPUsim (ISCA Sub.)",
         "Atom: 32-Thread Warp + 128B / 4x32B Sectors",
         "Bottleneck: ~80% synchronized idle stalls;\n  whole-line models err 45-84%",
         "Method: Next-event L2 lookahead +\n  5-int coalesced line-volume HOTL"),
        (55.0, 48.8, NAVY, SOFT_BLUE, "Part II · Ch. 4: Tab-RD (MEMSYS Best Paper)",
         "Atom: 64-Byte Binary Cache Block + 5-Col Row",
         "Bottleneck: IP boundary blocks raw traces;\n  base-10 digits (+100B=64B+36B) split lines",
         "Method: Causal GPT-2 + symbolic 64-slot\n  LRU stack 2-way address selector"),
        (106.5, 48.8, TEAL, SOFT_TEAL, "Part III · Ch. 5: VitaBeta (TACO Sub.)",
         "Atom: 64B Line + Out-of-Order 512-ROB Window",
         "Bottleneck: >80% warm loops; in-order ROB\n  exit blurs 4c hits with 200c DRAM misses",
         "Method: RD stall separation (Neural / 1D-TV)\n  + AR(1)-PELT ordered transition windows"),
    ]
    for x, w, col, bg, hdr, r1, r2, r3 in col_specs:
        rbox(ax, x, 35.6, w, 29.6, fc="#FFFFFF", ec=col, lw=0.8, r=1.2)
        rbox(ax, x, 60.0, w, 5.2, fc=bg, ec="none", r=1.0)
        ax.text(x + w / 2.0, 62.6, hdr, ha="center", va="center", fontsize=5.8, fontweight="bold", color=(DARK_ORG if col == ORANGE else (DARK_TEAL if col == TEAL else NAVY)))
        ax.text(x + 2.0, 56.2, r1, fontsize=5.45, fontweight="bold", color=INK, va="center")
        ax.text(x + 2.0, 49.2, r2, fontsize=5.35, color=SLATE, va="center")
        ax.text(x + 2.0, 40.2, r3, fontsize=5.45, fontweight="bold", color=(DARK_ORG if col == ORANGE else (DARK_TEAL if col == TEAL else NAVY)), va="center")

    if step == 1:
        focus_zone(ax, 1.5, 34.0, 155.8, 39.8, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 34.0, 155.8, 39.8)

    # Bottom Zone
    rbox(ax, 1.5, 1.5, 155.8, 30.8, fc=WARM_BG, ec=ORANGE, lw=0.75, r=1.5)
    banner(ax, 2.5, 25.0, 153.8, 6.2, "770 WORKLOADS", "Validated Speedups, Sub-10% Timing Error & Practical Break-Even", TEAL, SOFT_TEAL, fontsize=6.6, badge_w=22.0)

    res_cards = [
        (3.5, 48.8, ORANGE, "625 GPU Workloads (SM86 & SM120)",
         "• Speed: 552.6 KIPS  (21.3x vs. MICRO '25)\n• Accuracy: <=9.9% IPC  |  0.41-0.44 pp MRC\n• Break-Even: Immediate on 1st config (N=1)"),
        (55.0, 48.8, NAVY, "12 SPEC CPU2017 Traces (gem5)",
         "• Compression: 10x shorter (10M -> 1M rows)\n• Accuracy: 0.020 small-L1 MAE (>6x vs. HRD)\n• Privacy: Zero binary/raw export + 4KB hash"),
        (106.5, 48.8, TEAL, "133 CPU Workloads (ChampSim & gem5)",
         "• Speed: 9.2x single-core  |  23.9x 4-core FS\n• Accuracy: 3.5-5.5% IPC  |  tau=1.00 prefetch\n• Break-Even: N=2 configs (N=1 CPU 1D-TV)"),
    ]
    for x, w, col, hdr, body in res_cards:
        rbox(ax, x, 3.2, w, 20.4, fc="#FFFFFF", ec=col, lw=0.75, r=1.2)
        ax.text(x + 2.2, 20.4, hdr, fontsize=5.85, fontweight="bold", color=(DARK_ORG if col == ORANGE else (DARK_TEAL if col == TEAL else NAVY)), va="center")
        ax.text(x + 2.2, 10.6, body, fontsize=5.45, color=INK, va="center")
    focus_zone(ax, 1.5, 1.5, 155.8, 30.8, color=TEAL)
    return fig


def main() -> None:
    built: list[Path] = []
    built += save_stepwise_fig(_draw_ov_01, "fig_ov_01_speedwall", 2)
    built += save_stepwise_fig(_draw_ov_02, "fig_ov_02_cache_lines", 2)
    built += save_stepwise_fig(_draw_ov_03, "fig_ov_03_reuse_distance", 2)
    built += save_stepwise_fig(_draw_ov_04, "fig_ov_04_bottlenecks", 3)
    built += save_stepwise_fig(_draw_ov_05, "fig_ov_05_trilogy_map", 2)
    built += save_stepwise_fig(_draw_syn_01, "fig_syn_01_trilogy", 2)
    print(f"[Sec 1 & 5 OK] Generated {len(built)} vector PDFs in {MAIN_FIG_DIR}")


if __name__ == "__main__":
    main()
