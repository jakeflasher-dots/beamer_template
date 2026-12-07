#!/usr/bin/env python3
"""
Build Section 2A (Part I · Ch. 3 GPUsim: Primers & Next-Event Engine, Pages 14..34)
progressive & spacious vector PDFs (21 PDFs total).
"""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common_canvas import (
    AMBER, BLUE, BORDER, CRIMSON, DARK_ORG, DARK_RED, DARK_TEAL, INK, LIGHT_BG,
    MAIN_FIG_DIR, MUTED, NAVY, ORANGE, PALE_BLUE, PALE_RED, PALE_TEAL, PURPLE,
    SLATE, SOFT_AMBER, SOFT_BLUE, SOFT_PURP, SOFT_RED, SOFT_SLATE, SOFT_TEAL,
    TEAL, WARM_BG, arrow, banner, dim_zone, focus_zone, mm_axes, new_canvas,
    pill, rbox, save_single_fig, save_stepwise_fig,
)


# =============================================================================
# 1. fig_gpu_01_motivation (Page 14, single spacious 2-panel slide)
# =============================================================================
def _build_gpu_01():
    fig, ax = new_canvas()

    # Top workflow strip
    rbox(ax, 1.5, 62.5, 155.8, 11.2, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.4)
    pill(ax, 27.5, 68.1, 47.0, 7.2, "1. Architect Unbuilt GPU\n(Queue depths, L1/L2 sizes)", fc=NAVY, tc="#FFFFFF", fontsize=5.6)
    arrow(ax, 51.8, 68.1, 56.5, 68.1, color=TEAL, lw=1.1)
    pill(ax, 81.5, 68.1, 48.0, 7.2, "2. Pre-RTL Software Sim\n(Before months of Verilog RTL)", fc=TEAL, tc="#FFFFFF", fontsize=5.6)
    arrow(ax, 106.3, 68.1, 111.0, 68.1, color=ORANGE, lw=1.1)
    pill(ax, 133.5, 68.1, 43.0, 7.2, "3. Tape Out Silicon\n(Too late to resize caches!)", fc=ORANGE, tc="#FFFFFF", fontsize=5.6)

    # Left: Core Timing Bottleneck
    rbox(ax, 1.5, 1.5, 76.2, 58.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 52.8, 74.2, 6.2, "PROBLEM 1", "Core Timing: Polling 80% Idle GPU Stalls", CRIMSON, SOFT_RED, fontsize=6.05, badge_w=17.5)
    rbox(ax, 4.0, 34.5, 71.2, 16.2, fc="#FFFFFF", ec=NAVY, lw=0.7, r=1.2)
    ax.text(6.0, 47.0, "Streaming Multiprocessor (SM) = One GPU Core", fontsize=6.0, fontweight="bold", color=NAVY, va="center")
    ax.text(6.0, 40.5, "• Modern GPUs pack 84 to 170 SMs on one chip\n• Resident threads stall ~80% of cycles waiting on memory", fontsize=5.55, color=INK, va="center")

    rbox(ax, 4.0, 14.2, 71.2, 18.0, fc=SOFT_RED, ec=CRIMSON, lw=0.7, r=1.2)
    ax.text(6.0, 28.4, "Cycle-Stepped Simulators (Accel-Sim, MICRO '25):", fontsize=5.95, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.0, 20.8, "• Tick ~76 pipeline queues per SM on EVERY clock edge\n• Capped at 26 to 54 KIPS (weeks for full design sweeps!)", fontsize=5.55, color=INK, va="center")
    pill(ax, 39.6, 7.2, 71.2, 7.6, "GPUsim Goal 1: Jump across idle stalls -> >500 KIPS (>20x faster)", fc=TEAL, tc="#FFFFFF", fontsize=5.6)

    # Right: Sectored Cache Sizing Bottleneck
    rbox(ax, 80.3, 1.5, 77.0, 58.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 81.3, 52.8, 75.0, 6.2, "PROBLEM 2", "Cache Sizing: 10-20x Tree Cost vs. 18 pp Error", ORANGE, WARM_BG, fontsize=6.0, badge_w=17.5)
    rbox(ax, 82.8, 34.5, 72.0, 16.2, fc="#FFFFFF", ec=NAVY, lw=0.7, r=1.2)
    ax.text(84.8, 47.0, "Miss-Ratio Curve (MRC) = Miss Rate vs. Cache Size", fontsize=5.95, fontweight="bold", color=NAVY, va="center")
    ax.text(84.8, 40.5, "• Finds the working-set knee across 20+ cache capacities\n• GPU caches couple shared line tags with four 32B sectors", fontsize=5.55, color=INK, va="center")

    rbox(ax, 82.8, 14.2, 72.0, 18.0, fc=WARM_BG, ec=ORANGE, lw=0.7, r=1.2)
    ax.text(84.8, 28.4, "Prior Locality Profilers Fail on GPUs:", fontsize=5.95, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(84.8, 20.8, "• Exact search trees slow simulation down 10x to 20x\n• Fast CPU scalar footprint models shift knees up to 8x (18 pp err)", fontsize=5.5, color=INK, va="center")
    pill(ax, 118.8, 7.2, 72.0, 7.6, "GPUsim Goal 2: O(1) 5-integer sectored MRC -> <0.45 pp error", fc=NAVY, tc="#FFFFFF", fontsize=5.6)
    return save_single_fig(fig, "fig_gpu_01_motivation")


# =============================================================================
# 2. fig_gpu_02_hierarchy (Pages 15..16, 2 steps)
# =============================================================================
def _draw_gpu_02(step: int):
    fig, ax = new_canvas()

    # Left Zone: Software Thread Hierarchy
    rbox(ax, 1.5, 1.5, 74.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 72.5, 6.4, "SOFTWARE", "CUDA Hierarchy: Threads to 32-Lane Warps", NAVY, SOFT_BLUE, fontsize=6.1, badge_w=17.0)

    rbox(ax, 4.5, 51.0, 68.5, 12.6, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.2)
    ax.text(38.75, 59.8, "1. Kernel Grid  (Thousands of Parallel Threads)", ha="center", va="center", fontsize=6.1, fontweight="bold", color=NAVY)
    for k, lbl in enumerate(["CTA 0 (Block)", "CTA 1 (Block)", "... CTA N-1"]):
        rbox(ax, 7.0 + k * 21.8, 52.8, 19.8, 4.8, fc=SOFT_BLUE, ec=NAVY, lw=0.6, r=0.8)
        ax.text(16.9 + k * 21.8, 55.2, lbl, ha="center", va="center", fontsize=5.3, fontweight="bold", color=NAVY)
    arrow(ax, 38.75, 50.8, 38.75, 47.0, color=NAVY, lw=1.1)

    rbox(ax, 4.5, 33.2, 68.5, 13.4, fc="#FFFFFF", ec=TEAL, lw=0.75, r=1.2)
    ax.text(38.75, 43.2, "2. Inside One Thread Block (CTA <= 32 Warps)", ha="center", va="center", fontsize=6.05, fontweight="bold", color=DARK_TEAL)
    rbox(ax, 7.0, 35.0, 29.0, 5.6, fc=SOFT_TEAL, ec=TEAL, lw=0.65, r=0.8)
    ax.text(21.5, 37.8, "Warps 0..31", ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_TEAL)
    rbox(ax, 38.0, 35.0, 32.5, 5.6, fc=WARM_BG, ec=ORANGE, lw=0.65, r=0.8)
    ax.text(54.25, 37.8, "Shared Mem + BAR.SYNC", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_ORG)
    arrow(ax, 38.75, 33.0, 38.75, 29.2, color=TEAL, lw=1.1)

    rbox(ax, 4.5, 10.8, 68.5, 18.0, fc=SOFT_TEAL, ec=TEAL, lw=0.9, r=1.3)
    ax.text(38.75, 25.4, "3. Warp = 32 Threads in Lockstep (SIMT)", ha="center", va="center", fontsize=6.3, fontweight="bold", color=DARK_TEAL)
    ax.text(38.75, 20.8, "Single-Instruction, Multiple-Threads: 1 instruction, 32 data slots", ha="center", va="center", fontsize=5.35, color=INK)
    for k, tl in enumerate(["T0", "T1", "T2", "...", "T31"]):
        rbox(ax, 8.5 + k * 12.5, 12.6, 10.5, 5.2, fc="#FFFFFF", ec=TEAL, lw=0.65, r=0.7)
        ax.text(13.75 + k * 12.5, 15.2, tl, ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_TEAL)

    pill(ax, 38.75, 5.2, 68.5, 4.8, "Hardware Scheduler assigns whole CTAs onto GPU Cores (SMs)", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 74.5, 72.2, color=NAVY)
        return fig

    dim_zone(ax, 1.5, 1.5, 74.5, 72.2)

    # Right Zone: GPU Silicon Die & Memory Hierarchy
    rbox(ax, 78.8, 1.5, 78.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 79.8, 66.2, 76.5, 6.4, "SILICON DIE", "GPU Cores (SMs), 32B Crossbar & Shared L2", TEAL, SOFT_TEAL, fontsize=6.1, badge_w=17.5)

    # SMs row
    for idx, (sx, lbl, sub) in enumerate([
        (81.5, "SM 0 (GPU Core)", "4 Sub-Cores + 128KB L1"),
        (107.2, "SM 1 (GPU Core)", "4 Sub-Cores + 128KB L1"),
        (132.9, "... SM 83 / 169", "84 (3090Ti) / 170 (5090)"),
    ]):
        rbox(ax, sx, 49.0, 22.8, 14.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.1)
        ax.text(sx + 11.4, 58.6, lbl, ha="center", va="center", fontsize=5.6, fontweight="bold", color=NAVY)
        ax.text(sx + 11.4, 52.8, sub, ha="center", va="center", fontsize=5.0, color=SLATE)
        arrow(ax, sx + 11.4, 48.8, sx + 11.4, 43.2, color=ORANGE, lw=1.0, style="<->")

    # Crossbar
    rbox(ax, 81.5, 34.5, 74.2, 8.4, fc=WARM_BG, ec=ORANGE, lw=0.85, r=1.2)
    ax.text(118.6, 39.9, "Chip-Wide Interconnect Crossbar  (1 Packet = 32 Bytes)", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_ORG)
    ax.text(118.6, 36.4, "Minimum L2 Hit Round-Trip:  210 cycles (Ampere)  |  160 cycles (Blackwell)", ha="center", va="center", fontsize=5.25, color=INK)
    arrow(ax, 118.6, 34.3, 118.6, 29.8, color=TEAL, lw=1.1, style="<->")

    # Shared L2
    rbox(ax, 81.5, 20.5, 74.2, 9.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(118.6, 26.3, "Shared On-Chip L2 Cache  (6 MiB Ampere  ->  96 MiB Blackwell, 16x!)", ha="center", va="center", fontsize=5.85, fontweight="bold", color=DARK_TEAL)
    ax.text(118.6, 22.6, "All SMs share L2 slices (Shared Tag + 4 x 32B Sectors = 128B)", ha="center", va="center", fontsize=5.3, color=INK)
    arrow(ax, 118.6, 20.3, 118.6, 15.8, color=CRIMSON, lw=1.1, style="<->")

    # Off-Chip GDDR
    rbox(ax, 81.5, 4.0, 74.2, 11.4, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.2)
    ax.text(118.6, 11.5, "Off-Chip GDDR6X / GDDR7 Memory  (466 to 550 cycles)", ha="center", va="center", fontsize=5.95, fontweight="bold", color=DARK_RED)
    ax.text(118.6, 6.8, "1 Hardware Memory Pin Burst = 32-bit channel x 8 transfers = 32 Bytes!", ha="center", va="center", fontsize=5.4, fontweight="bold", color=NAVY)

    focus_zone(ax, 78.8, 1.5, 78.5, 72.2, color=TEAL)
    return fig


# =============================================================================
# 3. fig_gpu_03_sectors (Pages 17..18, 2 steps)
# =============================================================================
def _draw_gpu_03(step: int):
    fig, ax = new_canvas()

    # Left Zone: Why Not Monolithic 128B or Pure 32B?
    rbox(ax, 1.5, 1.5, 74.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 72.5, 6.4, "DILEMMA", "Over-Fetch Waste vs. Tag Storage Explosion", CRIMSON, SOFT_RED, fontsize=6.05, badge_w=15.5)

    rbox(ax, 4.2, 37.5, 69.0, 26.0, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.3)
    ax.text(6.4, 59.8, "Bad Option A: CPU-Style Whole 128B Fetch", fontsize=6.1, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.4, 54.8, "Suppose a warp only needs 32 bytes (8 floats):", fontsize=5.5, color=INK, va="center")
    rbox(ax, 6.4, 43.4, 9.8, 7.6, fc=NAVY, ec="none", r=0.8)
    ax.text(11.3, 47.2, "Line\nTag", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.plot([17.3, 17.3], [42.9, 51.5], color=BORDER, lw=0.8, ls="--")
    for s in range(4):
        sx = 18.5 + s * 13.3
        used = (s == 0)
        rbox(ax, sx, 43.4, 12.5, 7.6, fc=(PALE_TEAL if used else PALE_RED), ec=(TEAL if used else CRIMSON), lw=0.7, r=0.7)
        ax.text(sx + 6.25, 47.2, ("32B\nUsed" if used else "32B\nWASTED"), ha="center", va="center", fontsize=5.0, fontweight="bold", color=(DARK_TEAL if used else DARK_RED))
    ax.text(38.7, 39.8, "Wastes 96 / 128 Bytes (75%) of precious DRAM bandwidth!", ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_RED)

    rbox(ax, 4.2, 10.5, 69.0, 24.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.3)
    ax.text(6.4, 31.0, "Bad Option B: Separate 32B Cache Lines", fontsize=6.1, fontweight="bold", color=DARK_ORG, va="center")
    for s in range(4):
        sx = 6.4 + s * 16.4
        rbox(ax, sx, 19.5, 6.2, 7.6, fc=ORANGE, ec="none", r=0.6)
        ax.text(sx + 3.1, 23.3, f"Tag\n#{s}", ha="center", va="center", fontsize=4.85, fontweight="bold", color="#FFFFFF")
        rbox(ax, sx + 6.6, 19.5, 8.8, 7.6, fc="#FFFFFF", ec=ORANGE, lw=0.6, r=0.6)
        ax.text(sx + 11.0, 23.3, "32B", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_ORG)
    ax.text(38.7, 14.2, "4x more address tags! (3.15 million tags across a 96 MiB L2!)", ha="center", va="center", fontsize=5.45, fontweight="bold", color=DARK_ORG)

    pill(ax, 38.7, 5.2, 69.0, 4.8, "Question: How can GPUs save 4x tag area with 0 wasted traffic?", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 74.5, 72.2, color=CRIMSON)
        return fig

    dim_zone(ax, 1.5, 1.5, 74.5, 72.2)

    # Right Zone: One Shared Tag + 4x32B Sectors (128B Data) with Explicit Arithmetic
    rbox(ax, 78.8, 1.5, 78.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 79.8, 66.2, 76.5, 6.4, "GPU SOLUTION", "One Shared Tag + Four 32B Sectors (128B)", TEAL, SOFT_TEAL, fontsize=6.0, badge_w=19.0)

    # Explicit byte arithmetic card
    rbox(ax, 81.5, 46.8, 73.2, 17.2, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.3)
    ax.text(84.0, 60.6, "Explicit Byte Arithmetic  (float A[]: 4 Bytes per number)", fontsize=6.05, fontweight="bold", color=NAVY, va="center")
    ax.text(84.0, 55.0, "•  8 threads  x  4 Bytes  =   32 Bytes   =   1 Sector  (1 DRAM burst)", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(84.0, 49.8, "• 32 threads  x  4 Bytes  =  128 Bytes   =   1 Cache Line  (4 Sectors)", fontsize=5.75, fontweight="bold", color=DARK_ORG, va="center")

    # Sectored cache line anatomy
    rbox(ax, 81.5, 21.0, 73.2, 23.2, fc="#FFFFFF", ec=TEAL, lw=0.9, r=1.3)
    ax.text(118.1, 41.5, "Inside One GPU L1 / L2 Cache Line  (Shared Tag + 128B Data)", ha="center", va="center", fontsize=5.85, fontweight="bold", color=DARK_TEAL)
    rbox(ax, 83.6, 28.2, 12.2, 10.4, fc=NAVY, ec="none", r=0.9)
    ax.text(89.7, 33.4, "Shared Tag\n(Bits 63:7)", ha="center", va="center", fontsize=5.05, fontweight="bold", color="#FFFFFF")
    ax.text(89.7, 25.5, "~5B Meta", ha="center", va="center", fontsize=4.8, fontweight="bold", color=MUTED)
    ax.plot([97.1, 97.1], [27.6, 39.0], color=BORDER, lw=0.85, ls="--")
    sec_states = [("S0 (32B)", "V=1 [Valid]", PALE_TEAL, TEAL, DARK_TEAL),
                  ("S1 (32B)", "V=0 [Empty]", SOFT_SLATE, BORDER, MUTED),
                  ("S2 (32B)", "V=1 [Valid]", PALE_TEAL, TEAL, DARK_TEAL),
                  ("S3 (32B)", "V=0 [Empty]", SOFT_SLATE, BORDER, MUTED)]
    for s, (slbl, vlbl, bg, ec, tc) in enumerate(sec_states):
        sx = 98.4 + s * 13.8
        rbox(ax, sx, 28.2, 13.0, 10.4, fc=bg, ec=ec, lw=0.75, r=0.9)
        ax.text(sx + 6.5, 35.4, slbl, ha="center", va="center", fontsize=5.3, fontweight="bold", color=tc)
        ax.text(sx + 6.5, 30.6, vlbl, ha="center", va="center", fontsize=4.85, fontweight="bold", color=tc)
    ax.plot([98.4, 98.4, 152.8, 152.8], [27.6, 26.8, 26.8, 27.6], color=TEAL, lw=0.75)
    ax.text(125.6, 25.5, "128B Data Payload  (4 x 32B Sectors)", ha="center", va="center", fontsize=4.95, fontweight="bold", color=DARK_TEAL)
    ax.text(118.1, 22.6, "Fetches ONLY requested 32B sectors; untouched sectors stay V=0!", ha="center", va="center", fontsize=5.3, fontweight="bold", color=INK)

    rbox(ax, 81.5, 3.5, 73.2, 14.8, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.3)
    ax.text(84.0, 14.6, "Crucial Hardware Coupling Rule:", fontsize=6.0, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(84.0, 8.4, "• Demand Fill: Each 32B sector loads independently on miss (0B waste)\n• Tag Eviction: Evicting the shared line tag drops ALL 4 sectors!", fontsize=5.45, color=INK, va="center")

    focus_zone(ax, 78.8, 1.5, 78.5, 72.2, color=TEAL)
    return fig


# =============================================================================
# 4. fig_gpu_04_coalescing (Pages 19..21, 3 steps — Pattern 1!)
# =============================================================================
def _draw_gpu_04(step: int):
    fig, ax = new_canvas()

    # Persistent Top Legend & Byte Ruler Bar
    rbox(ax, 1.5, 64.8, 155.8, 9.0, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.3)
    ax.text(79.4, 70.8, "Warp Coalescing Ruler:   float A[] = 4 Bytes/element   |   8 threads x 4B = 32B (1 Sector)   |   32 threads x 4B = 128B (1 Line)",
            ha="center", va="center", fontsize=5.85, fontweight="bold", color=NAVY)
    rbox(ax, 6.0, 65.6, 52.0, 3.2, fc=NAVY, ec="none", r=0.6)
    ax.text(32.0, 67.2, "Line 0 (Tag l_0: Bytes 0..127)", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    rbox(ax, 58.6, 65.6, 52.0, 3.2, fc=SLATE, ec="none", r=0.6)
    ax.text(84.6, 67.2, "Line 1 (Tag l_1: Bytes 128..255)", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    rbox(ax, 113.0, 65.6, 42.0, 3.2, fc=TEAL, ec="none", r=0.6)
    ax.text(134.0, 67.2, "Hardware Traffic & Efficiency", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")

    # Row 1: Aligned Contiguous A[tid] (y = 43.8 .. 63.2)
    rbox(ax, 1.5, 43.8, 155.8, 19.4, fc=LIGHT_BG, ec=BORDER, lw=0.6, r=1.4)
    ax.text(4.0, 60.2, "1. Aligned Contiguous:   A[tid]   (Threads 0..31 read Bytes 0..127)", fontsize=6.0, fontweight="bold", color=DARK_TEAL, va="center")
    for s in range(8):
        sx = 6.0 + s * 13.0
        active = (s < 4)
        rbox(ax, sx, 46.8, 12.6, 7.2, fc=(PALE_TEAL if active else "#FFFFFF"), ec=(TEAL if active else BORDER), lw=0.75, r=0.6)
        ax.text(sx + 6.3, 50.4, (f"S{s} (32B)" if active else "V = 0"), ha="center", va="center", fontsize=5.2, fontweight="bold", color=(DARK_TEAL if active else MUTED))
        if active:
            ax.text(sx + 6.3, 56.8, f"T{s*8}..{s*8+7}", ha="center", va="center", fontsize=5.1, fontweight="bold", color=NAVY)
            arrow(ax, sx + 6.3, 55.6, sx + 6.3, 54.1, color=NAVY, lw=0.85)
    for b_idx in range(9):
        ax.text(6.0 + b_idx * 13.0, 45.1, f"{b_idx*32}", ha="center", va="center", fontsize=4.8, color=SLATE)
    rbox(ax, 113.0, 45.6, 42.2, 15.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(134.1, 57.6, "1 Tag  •  4 Sectors", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_TEAL)
    ax.text(134.1, 52.6, "128B / 128B Used", ha="center", va="center", fontsize=5.6, fontweight="bold", color=INK)
    ax.text(134.1, 48.0, "100% Useful (0B Waste)", ha="center", va="center", fontsize=5.5, fontweight="bold", color=TEAL)

    if step == 1:
        focus_zone(ax, 1.5, 43.8, 155.8, 19.4, color=TEAL)
        return fig
    dim_zone(ax, 1.5, 43.8, 155.8, 19.4)

    # Row 2: Shifted +32B Misaligned A[tid + 8] (y = 22.8 .. 42.2)
    rbox(ax, 1.5, 22.8, 155.8, 19.4, fc=LIGHT_BG, ec=BORDER, lw=0.6, r=1.4)
    ax.text(4.0, 39.2, "2. Shifted +32B Misaligned:   A[tid + 8]   (+8 floats x 4B = +32B shift -> Bytes 32..159)", fontsize=5.95, fontweight="bold", color=DARK_ORG, va="center")
    for s in range(8):
        sx = 6.0 + s * 13.0
        active = (1 <= s <= 4)
        sec_lbl = f"S{s % 4} (32B)" if active else "V = 0"
        rbox(ax, sx, 25.4, 12.6, 7.2, fc=(SOFT_AMBER if active else "#FFFFFF"), ec=(ORANGE if active else BORDER), lw=0.75, r=0.6)
        ax.text(sx + 6.3, 29.0, sec_lbl, ha="center", va="center", fontsize=5.2, fontweight="bold", color=(DARK_ORG if active else MUTED))
        if active:
            g = s - 1
            ax.text(sx + 6.3, 35.6, f"T{g*8}..{g*8+7}", ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_ORG)
            arrow(ax, sx + 6.3, 34.4, sx + 6.3, 32.7, color=DARK_ORG, lw=0.85)
    rbox(ax, 113.0, 24.6, 42.2, 15.8, fc=WARM_BG, ec=ORANGE, lw=0.85, r=1.2)
    ax.text(134.1, 36.6, "2 Tags  •  4 Sectors", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_ORG)
    ax.text(134.1, 31.6, "Fetches 4 x 32B = 128B", ha="center", va="center", fontsize=5.6, fontweight="bold", color=INK)
    ax.text(134.1, 27.0, "0 Bytes Over-Fetched!", ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_TEAL)

    if step == 2:
        focus_zone(ax, 1.5, 22.8, 155.8, 19.4, color=ORANGE)
        return fig
    dim_zone(ax, 1.5, 22.8, 155.8, 19.4)

    # Row 3: Strided Gather A[tid * 32] (y = 1.8 .. 21.2)
    rbox(ax, 1.5, 1.8, 155.8, 19.4, fc=LIGHT_BG, ec=BORDER, lw=0.6, r=1.4)
    ax.text(4.0, 18.2, "3. Strided Gather:   A[tid * 32]   (32 floats x 4B = 128B stride -> 32 separate cache lines!)", fontsize=5.95, fontweight="bold", color=DARK_RED, va="center")
    line_boxes = [(6.0, "Line l_0 (128B)", "T0"), (40.5, "Line l_1 (128B)", "T1"), (80.0, "Line l_31 (128B)", "T31")]
    for lx, llbl, tlbl in line_boxes:
        for q in range(4):
            qx = lx + q * 6.8
            hit = (q == 0)
            rbox(ax, qx, 5.2, 6.4, 6.8, fc=(PALE_RED if hit else "#FFFFFF"), ec=(CRIMSON if hit else BORDER), lw=0.65, r=0.5)
            ax.text(qx + 3.2, 8.6, ("S0" if hit else "0"), ha="center", va="center", fontsize=5.0, fontweight="bold", color=(DARK_RED if hit else MUTED))
        ax.text(lx + 3.2, 14.6, tlbl, ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_RED)
        arrow(ax, lx + 3.2, 13.5, lx + 3.2, 12.1, color=DARK_RED, lw=0.8)
        ax.text(lx + 13.6, 3.2, llbl, ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_RED)
    ax.text(74.0, 8.6, ". . .", ha="center", va="center", fontsize=8.5, fontweight="bold", color=DARK_RED)

    rbox(ax, 113.0, 3.6, 42.2, 15.8, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.2)
    ax.text(134.1, 15.6, "32 Tags  •  32 Sectors", ha="center", va="center", fontsize=6.0, fontweight="bold", color=DARK_RED)
    ax.text(134.1, 10.6, "Only 4B / 32B Used", ha="center", va="center", fontsize=5.6, fontweight="bold", color=INK)
    ax.text(134.1, 6.0, "12.5% Useful (32x tags!)", ha="center", va="center", fontsize=5.45, fontweight="bold", color=CRIMSON)

    focus_zone(ax, 1.5, 1.8, 155.8, 19.4, color=CRIMSON)
    return fig


# =============================================================================
# 5. fig_gpu_05_sm_mechanics (Pages 22..23, 2 steps)
# =============================================================================
def _draw_gpu_05(step: int):
    fig, ax = new_canvas()

    # Left Zone: 4 In-Order Sub-Cores + Zero-Cycle Warp Switching
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "INSIDE 1 SM", "4 In-Order Sub-Cores & 0-Cycle Switching", NAVY, SOFT_BLUE, fontsize=6.05, badge_w=17.5)

    for k in range(4):
        sx = 4.0 + k * 18.0
        rbox(ax, sx, 40.5, 16.6, 22.8, fc=("#FFFFFF" if k > 0 else SOFT_BLUE), ec=NAVY, lw=(1.0 if k == 0 else 0.65), r=1.1)
        ax.text(sx + 8.3, 59.8, f"Sub-Core {k}\n(SMSP {k})", ha="center", va="center", fontsize=5.3, fontweight="bold", color=NAVY)
        ax.text(sx + 8.3, 52.0, "12 Warps\nIn-Order\nScheduler", ha="center", va="center", fontsize=4.9, color=INK)
        rbox(ax, sx + 1.4, 42.0, 13.8, 5.8, fc=SOFT_TEAL, ec=TEAL, lw=0.6, r=0.7)
        ax.text(sx + 8.3, 44.9, "Math+Tensor", ha="center", va="center", fontsize=4.8, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 4.0, 12.2, 71.0, 25.0, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.3)
    ax.text(6.4, 33.4, "Zero-Cycle Warp Context Switching (256 KiB On-Chip RF):", fontsize=5.95, fontweight="bold", color=DARK_ORG, va="center")
    for w_idx, (wlbl, st, bg, ec, tc) in enumerate([
        ("Warp 0", "Waiting on DRAM", SOFT_RED, CRIMSON, DARK_RED),
        ("Warp 4", "ISSUING NOW!", PALE_TEAL, TEAL, DARK_TEAL),
        ("Warp 8", "Ready in RF", "#FFFFFF", NAVY, NAVY),
    ]):
        wx = 6.4 + w_idx * 22.8
        rbox(ax, wx, 20.5, 21.2, 9.2, fc=bg, ec=ec, lw=0.75, r=0.9)
        ax.text(wx + 10.6, 26.8, wlbl, ha="center", va="center", fontsize=5.4, fontweight="bold", color=tc)
        ax.text(wx + 10.6, 22.8, st, ha="center", va="center", fontsize=4.9, fontweight="bold", color=tc)
    ax.text(6.4, 15.6, "All resident warps keep registers live on-chip -> switch in 0 cycles!", fontsize=5.45, fontweight="bold", color=INK, va="center")
    pill(ax, 39.5, 5.2, 71.0, 4.8, "2-bank register file + 4-slot operand reuse cache replace old collectors", fc=NAVY, tc="#FFFFFF", fontsize=5.45)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 72.2, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.0, 72.2)

    # Right Zone: Static Stall Counts & 6 Scoreboards
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "ISSUE RULES", "Compiler Stall Counts & 6 Scoreboards", TEAL, SOFT_TEAL, fontsize=6.1, badge_w=17.5)

    rbox(ax, 82.8, 46.8, 72.0, 16.8, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.2)
    ax.text(85.0, 60.0, "1. Fixed-Latency Math  ->  Compiler Stall Count (0..15 cycles)", fontsize=5.85, fontweight="bold", color=NAVY, va="center")
    ax.text(85.0, 52.8, "Math / Tensor latencies are known at compile time (e.g., 4 cycles).\nInstruction encodes exact wait count directly -> zero runtime guessing!", fontsize=5.4, color=INK, va="center")

    rbox(ax, 82.8, 20.5, 72.0, 23.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.3)
    ax.text(85.0, 40.8, "2. Variable-Latency Memory  ->  6 Scoreboards (B0..B5)", fontsize=5.95, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.0, 35.8, "Plain-English Gloss: A Scoreboard is a per-warp checklist counting\nhow many requested 32B sectors are still in flight:", fontsize=5.35, color=INK, va="center")
    rbox(ax, 85.2, 23.0, 20.5, 8.8, fc="#FFFFFF", ec=ORANGE, lw=0.75, r=0.9)
    ax.text(95.45, 27.4, "Load 4 Sectors\nB0 = 4 -> 3..1", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_ORG)
    arrow(ax, 106.2, 27.4, 110.8, 27.4, color=TEAL, lw=1.0)
    rbox(ax, 111.3, 23.0, 20.5, 8.8, fc="#FFFFFF", ec=NAVY, lw=0.75, r=0.9)
    ax.text(121.55, 27.4, "Keep Issuing\nIndep. Math!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=NAVY)
    arrow(ax, 132.3, 27.4, 136.5, 27.4, color=TEAL, lw=1.0)
    rbox(ax, 137.0, 23.0, 15.8, 8.8, fc=PALE_TEAL, ec=TEAL, lw=0.8, r=0.9)
    ax.text(144.9, 27.4, "B0 == 0\nWake!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 82.8, 3.8, 72.0, 14.0, fc="#FFFFFF", ec=SLATE, lw=0.7, r=1.2)
    ax.text(85.0, 14.2, "Shared Across All 4 Sub-Cores Inside the SM:", fontsize=5.8, fontweight="bold", color=NAVY, va="center")
    ax.text(85.0, 8.2, "• 128 KiB Sectored L1 Cache  • 32-Bank Shared Memory  • CTA Barriers", fontsize=5.45, color=SLATE, fontweight="bold", va="center")

    focus_zone(ax, 80.3, 1.5, 77.0, 72.2, color=TEAL)
    return fig


# =============================================================================
# 6. fig_gpu_06_gpu_vs_cpu (Page 24, single spacious 2-col contrast)
# =============================================================================
def _build_gpu_06():
    fig, ax = new_canvas()
    # Left: Out-of-Order CPU Core
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "PART III: CPU", "Speculative Out-of-Order CPU Core", NAVY, SOFT_BLUE, fontsize=6.15, badge_w=18.0)

    rbox(ax, 4.2, 39.5, 70.6, 24.0, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.3)
    ax.text(6.4, 59.8, "Complex Speculative Pipeline:", fontsize=6.05, fontweight="bold", color=NAVY, va="center")
    ax.text(6.4, 50.0, "• Branch predictor guesses jumps hundreds of instructions ahead\n• Register renaming + 512-entry Reorder Buffer (ROB)\n• Single thread owns private L1 / L2 caches with no warp barrier", fontsize=5.5, color=INK, va="center")

    rbox(ax, 4.2, 12.0, 70.6, 24.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.3)
    ax.text(6.4, 32.5, "Why Loop Pruning Works on CPUs (Part III - VitaBeta):", fontsize=6.0, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.4, 22.0, "• No 32-thread lockstep hardware barrier inside a single-thread slice\n• Skipping 60M already-warm loop iterations never deadlocks the core\n• Warm cache & prefetcher state carries straight into the next phase!", fontsize=5.45, color=INK, va="center")
    pill(ax, 39.5, 5.2, 70.6, 4.8, "CPU Acceleration Strategy: Prune >80% redundant steady loops", fc=TEAL, tc="#FFFFFF", fontsize=5.6)

    # Right: Lockstep SIMT GPU Sub-Core
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "PART I: GPU", "Deterministic Lockstep GPU Sub-Core", ORANGE, WARM_BG, fontsize=6.15, badge_w=17.0)

    rbox(ax, 83.0, 39.5, 71.6, 24.0, fc="#FFFFFF", ec=ORANGE, lw=0.8, r=1.3)
    ax.text(85.2, 59.8, "Clean Non-Speculative In-Order Pipeline:", fontsize=6.05, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.2, 50.0, "• ZERO branch speculation, ZERO register renaming, ZERO ROB\n• Static compiler stall counts + 6 scoreboards make wakeup exact\n• Up to 48 warps share BAR.SYNC barriers & L1 sector miss trackers", fontsize=5.5, color=INK, va="center")

    rbox(ax, 83.0, 12.0, 71.6, 24.5, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.3)
    ax.text(85.2, 32.5, "Why We CANNOT Drop Warps or Loops on GPUs:", fontsize=6.0, fontweight="bold", color=DARK_RED, va="center")
    ax.text(85.2, 22.0, "• Dropping 1 warp prevents BAR.SYNC from ever reaching 100% -> Deadlock!\n• Co-resident warps merge 32B requests inside shared L1/L2 MSHRs\n• Modern AI kernels run short 1-4 tile waves with ~80% intra-tile stalls", fontsize=5.4, color=INK, va="center")
    pill(ax, 118.8, 5.2, 71.6, 4.8, "GPU Acceleration Strategy: Jump across idle stalls with 0 warp drops!", fc=ORANGE, tc="#FFFFFF", fontsize=5.55)
    return save_single_fig(fig, "fig_gpu_06_gpu_vs_cpu")


# =============================================================================
# 7. fig_gpu_07_two_insights (Page 25)
# =============================================================================
def _build_gpu_07():
    fig, ax = new_canvas()
    rbox(ax, 1.5, 14.5, 76.0, 59.2, fc=LIGHT_BG, ec=ORANGE, lw=0.85, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "INSIGHT 1", "Synchronized All-Warp Stalls (~80% Idle)", ORANGE, WARM_BG, fontsize=6.1, badge_w=16.5)
    ax.text(5.0, 59.5, "Hardware Observation:", fontsize=6.0, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(5.0, 52.0, "• Register-heavy AI warps execute the same kernel in lockstep\n• All warps issue short load bursts, then stall TOGETHER on DRAM\n• No SM register or queue changes until the earliest wakeup!", fontsize=5.5, color=INK, va="center")
    rbox(ax, 4.5, 17.5, 70.0, 24.5, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(7.0, 38.0, "Engine Solution (Pillar 1): Next-Event + L2 Lookahead", fontsize=5.9, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(7.0, 28.0, "• Replace 76 shift queues/SM with 6 warp readiness timestamps\n• Bound cross-SM shared-L2 jumps by minimum L2 hit latency\n• 0.00% cycle drift vs. cycle stepping  ->  552.6 KIPS (21.3x!)", fontsize=5.45, color=INK, va="center")

    rbox(ax, 80.3, 14.5, 77.0, 59.2, fc=LIGHT_BG, ec=NAVY, lw=0.85, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "INSIGHT 2", "Coupled Line Tags & Multi-Line Warp Bursts", NAVY, SOFT_BLUE, fontsize=6.05, badge_w=16.5)
    ax.text(83.8, 59.5, "Hardware Observation:", fontsize=6.0, fontweight="bold", color=NAVY, va="center")
    ax.text(83.8, 52.0, "• 1 warp instruction touches b_r in [1, 32] distinct 128B lines\n• Sectors fetch on demand, but parent tag eviction clears all 4\n• Sibling sector touches hide prior evictions from CPU models!", fontsize=5.5, color=INK, va="center")
    rbox(ax, 83.3, 17.5, 71.0, 24.5, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.8, 38.0, "Locality Solution (Pillar 2): Volume-Clock Sectored HOTL", fontsize=5.85, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.8, 28.0, "• Advance virtual clock by unique coalesced 128B lines (V_t)\n• 5 integers per active line (20B) couple tags & 4 sectors in O(1)\n• <= 0.44 pp MRC error across 625 workloads at <2.1% overhead!", fontsize=5.45, color=INK, va="center")

    rbox(ax, 1.5, 1.5, 155.8, 10.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.4)
    ax.text(79.4, 6.75, "Closed-Loop Synergy:  Fast sectored cache timing feeds core wakeup timestamps while online O(1) MRCs size L1/L2 knees in one run!",
            ha="center", va="center", fontsize=5.95, fontweight="bold", color=DARK_TEAL)
    return save_single_fig(fig, "fig_gpu_07_two_insights")


# =============================================================================
# 8. fig_gpu_08_cycle_wall (Page 26)
# =============================================================================
def _build_gpu_08():
    fig, ax = new_canvas()

    # Left: Stall fraction bars
    rbox(ax, 1.5, 1.5, 74.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 72.5, 6.4, "80% IDLE", "Why Cycle-Stepped Loops Waste Host CPU", CRIMSON, SOFT_RED, fontsize=6.05, badge_w=15.5)

    ax_st = mm_axes(fig, 19.5, 42.0, 52.0, 19.5)
    gpus = ["Blackwell\n(RTX 5090)", "Ampere\n(RTX 3090 Ti)"]
    idle = [80.7, 78.5]
    active = [19.3, 21.5]
    y = np.arange(2)
    ax_st.barh(y, idle, height=0.52, color=SOFT_AMBER, edgecolor=ORANGE, lw=0.9, hatch="//", label="All 4 Sub-Cores Stalled")
    ax_st.barh(y, active, left=idle, height=0.52, color=PALE_TEAL, edgecolor=TEAL, lw=0.9, label="Active Issue")
    ax_st.set_xlim(0, 100)
    ax_st.set_yticks(y)
    ax_st.set_yticklabels(gpus, fontsize=5.6, fontweight="bold")
    ax_st.set_xlabel("% of Active SM Clock Cycles", fontsize=5.6, fontweight="bold")
    ax_st.text(40, 0, "80.7% Stalled", ha="center", va="center", fontsize=5.7, fontweight="bold", color=DARK_ORG, bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="none"))
    ax_st.text(39, 1, "78.5% Stalled", ha="center", va="center", fontsize=5.7, fontweight="bold", color=DARK_ORG, bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="none"))

    rbox(ax, 4.2, 12.0, 69.0, 22.5, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.2)
    ax.text(6.4, 30.8, "KIPS = Thousand Simulated Instructions per Second", fontsize=5.85, fontweight="bold", color=NAVY, va="center")
    ax.text(6.4, 21.0, "• 170 SMs x 76 stage queues = 12,920 array shifts EVERY clock!\n• Even Akita/MGPUSim event heaps re-tick every cycle when\n  pending MSHRs are non-empty (stalling at 27-90 KIPS).", fontsize=5.4, color=INK, va="center")
    pill(ax, 38.7, 5.2, 69.0, 4.8, "Host CPUs spend ~80% of runtime stepping empty memory waits!", fc=CRIMSON, tc="#FFFFFF", fontsize=5.5)

    # Right: Speed vs Error Pareto
    rbox(ax, 78.8, 1.5, 78.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 79.8, 66.2, 76.5, 6.4, "PARETO", "Simulator Speed (KIPS) vs. Silicon IPC Error", TEAL, SOFT_TEAL, fontsize=6.05, badge_w=14.5)

    ax_p = mm_axes(fig, 91.5, 19.5, 61.5, 42.5)
    pts = [
        ("GPGPU-Sim", 2.0, 55.0, CRIMSON, "o", (3.2, 52.0)),
        ("MICRO '25", 25.9, 20.4, CRIMSON, "s", (10.0, 26.0)),
        ("Accel-Sim", 54.3, 32.0, "#E11D48", "^", (22.0, 38.0)),
        ("MGPUSim", 60.0, 11.5, AMBER, "D", (24.0, 15.0)),
        ("NVArchSim\n(Closed)", 180.0, 17.0, PURPLE, "P", (85.0, 22.5)),
        ("GPUsim (Ours)\n552.6 KIPS (21.3x)", 552.6, 9.6, TEAL, "*", (125.0, 5.2)),
    ]
    ax_p.set_xscale("log")
    ax_p.set_xlim(1.2, 1200.0)
    ax_p.set_ylim(0, 65)
    ax_p.grid(True, linestyle=":", linewidth=0.55, color=BORDER)
    for name, xv, yv, col, mk, (lx, ly) in pts:
        sz = 130 if mk == "*" else 42
        ax_p.scatter([xv], [yv], s=sz, color=col, marker=mk, zorder=5)
        ax_p.annotate(name, xy=(xv, yv), xytext=(lx, ly),
                      fontsize=(5.8 if mk == "*" else 5.2),
                      fontweight="bold", color=(DARK_TEAL if mk == "*" else col),
                      arrowprops=dict(arrowstyle="->", color=col, lw=0.7))
    ax_p.set_xlabel("Host Simulation Speed (Warp KIPS, log scale -> Faster)", fontsize=5.55, fontweight="bold")
    ax_p.set_ylabel("Mean Silicon IPC Error (% -> Lower Better)", fontsize=5.5, fontweight="bold")

    pill(ax, 118.0, 5.2, 73.0, 4.8, "Open-source GPUsim exceeds 500 KIPS with <10% mean IPC error", fc=TEAL, tc="#FFFFFF", fontsize=5.55)
    return save_single_fig(fig, "fig_gpu_08_cycle_wall")


# =============================================================================
# 9. fig_gpu_09_before_after_sm (Pages 27..28, 2 steps)
# =============================================================================
def _draw_gpu_09(step: int):
    fig, ax = new_canvas()

    # Left: Before — Cycle-Stepped 76 Shift Queues
    rbox(ax, 1.5, 1.5, 75.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 73.5, 6.4, "BEFORE", "Cycle-Stepped SM: 76 Shift Queues Every Tick", CRIMSON, SOFT_RED, fontsize=6.0, badge_w=15.0)

    rbox(ax, 4.2, 41.0, 70.0, 22.5, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.3)
    ax.text(6.4, 59.8, "Accel-Sim & MICRO '25 Spatial Pipeline:", fontsize=5.95, fontweight="bold", color=DARK_RED, va="center")
    q_boxes = ["Fetch/Decode\nLatches", "Register Bank\nShift Queues", "40 Math/Tensor\nStage Slots", "MIO / Memory\nLatch Arrays"]
    for i, ql in enumerate(q_boxes):
        qx = 6.2 + i * 16.8
        rbox(ax, qx, 43.8, 15.6, 11.8, fc="#FFFFFF", ec=CRIMSON, lw=0.65, r=0.8)
        ax.text(qx + 7.8, 49.7, ql, ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_RED)

    rbox(ax, 4.2, 12.2, 70.0, 26.0, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.3)
    ax.text(6.4, 34.6, "During a 466-Cycle DRAM Stall:", fontsize=5.95, fontweight="bold", color=DARK_RED, va="center")
    for k, cl in enumerate(["Clk 10\nIdle Shift", "Clk 11\nIdle Shift", "Clk 12\nIdle Shift", "...", "Clk 466\nIdle Shift"]):
        cx = 6.4 + k * 13.4
        rbox(ax, cx, 21.8, 12.2, 9.2, fc=(SOFT_SLATE if cl == "..." else SOFT_AMBER), ec=ORANGE, lw=0.65, r=0.7)
        ax.text(cx + 6.1, 26.4, cl, ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_ORG)
    ax.text(6.4, 16.0, "466 clocks x 76 queues = 35,416 wasted array updates per stall!", fontsize=5.45, fontweight="bold", color=CRIMSON, va="center")
    pill(ax, 39.2, 5.2, 70.0, 4.8, "Host Complexity: O(Total Clock Cycles) -> Capped at 26-54 KIPS", fc=CRIMSON, tc="#FFFFFF", fontsize=5.5)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 75.5, 72.2, color=CRIMSON)
        return fig
    dim_zone(ax, 1.5, 1.5, 75.5, 72.2)

    # Right: After — GPUsim 6 Readiness Timestamps + C_pend
    rbox(ax, 79.8, 1.5, 77.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 80.8, 66.2, 75.5, 6.4, "AFTER (OURS)", "GPUsim: 6 Readiness Timestamps & Sector Count", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=19.5)

    rbox(ax, 82.4, 34.5, 72.4, 29.2, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.3)
    ax.text(84.6, 60.2, "Zero Shift Queues!  6 Timestamps per Active Warp:", fontsize=5.95, fontweight="bold", color=DARK_TEAL, va="center")
    ts_items = [
        ("1. Compiler Stall", "tau_stall (static 0..15c)"),
        ("2. Sub-Core Port", "tau_port (math/tensor II)"),
        ("3. Shared Queue", "tau_mio (4-slot release)"),
        ("4. SMEM / L1", "tau_mem (bank wavefronts)"),
        ("5. CTA Barrier", "tau_bar (BAR.SYNC release)"),
        ("6. Scoreboards", "tau_sb (wakes when C_pend==0)"),
    ]
    for idx, (th, td) in enumerate(ts_items):
        col_i, row_i = idx % 2, idx // 2
        bx = 84.6 + col_i * 35.0
        by = 50.2 - row_i * 7.2
        rbox(ax, bx, by, 33.4, 6.0, fc="#FFFFFF", ec=TEAL, lw=0.65, r=0.8)
        ax.text(bx + 1.5, by + 4.1, th, fontsize=5.1, fontweight="bold", color=NAVY, va="center")
        ax.text(bx + 1.5, by + 1.6, td, fontsize=4.65, color=SLATE, va="center")

    rbox(ax, 82.4, 12.2, 72.4, 19.8, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.3)
    ax.text(118.6, 28.4, "Warp Readiness Formula:   t_ready(w) = max( tau_1 .. tau_6 )", ha="center", va="center", fontsize=5.85, fontweight="bold", color=NAVY)
    rbox(ax, 85.5, 15.2, 18.0, 9.0, fc=PALE_TEAL, ec=TEAL, lw=0.75, r=0.9)
    ax.text(94.5, 19.7, "Issue @\nt = 10", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_TEAL)
    arrow(ax, 104.2, 19.7, 131.5, 19.7, color=ORANGE, lw=1.5)
    ax.text(117.8, 22.8, "1 Constant-Time Jump!", ha="center", va="center", fontsize=5.5, fontweight="bold", color=DARK_ORG)
    ax.text(117.8, 16.5, "(456 empty clocks skipped)", ha="center", va="center", fontsize=5.0, color=SLATE)
    rbox(ax, 132.2, 15.2, 19.5, 9.0, fc=WARM_BG, ec=ORANGE, lw=0.8, r=0.9)
    ax.text(141.95, 19.7, "Wake @\nt = 467", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_ORG)

    pill(ax, 118.6, 5.2, 72.4, 4.8, "Single-SM Proposition 1:  0.00% cycle drift vs. cycle-by-cycle stepping!", fc=TEAL, tc="#FFFFFF", fontsize=5.5)
    focus_zone(ax, 79.8, 1.5, 77.5, 72.2, color=TEAL)
    return fig


# =============================================================================
# 10. fig_gpu_10_lookahead (Pages 29..31, 3 steps)
# =============================================================================
def _draw_gpu_10(step: int):
    fig, ax = new_canvas()

    # Step 1 (Top / Left): Causality Hazard Across Shared L2
    rbox(ax, 1.5, 48.0, 155.8, 25.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 66.4, 153.8, 6.2, "STEP 1: HAZARD", "Why Two SMs Sharing L2 Cannot Jump Blindly Past Each Other", NAVY, SOFT_BLUE, fontsize=6.1, badge_w=22.0)

    rbox(ax, 4.5, 50.2, 42.0, 14.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.1)
    ax.text(25.5, 60.8, "SM 0 @ Cycle 200", ha="center", va="center", fontsize=5.8, fontweight="bold", color=NAVY)
    ax.text(25.5, 54.4, "Requests Sector S0 (Miss)\n& Sector S1 (Hit in L2)", ha="center", va="center", fontsize=5.3, color=INK)

    rbox(ax, 50.0, 50.2, 42.0, 14.2, fc="#FFFFFF", ec=ORANGE, lw=0.8, r=1.1)
    ax.text(71.0, 60.8, "SM 1 @ Cycle 210", ha="center", va="center", fontsize=5.8, fontweight="bold", color=DARK_ORG)
    ax.text(71.0, 54.4, "Requests SAME Sector S0!\nMust merge in L2 MSHR", ha="center", va="center", fontsize=5.3, color=INK)

    arrow(ax, 25.5, 64.5, 112.0, 64.5, color=NAVY, lw=1.0, rad=-0.08)
    arrow(ax, 92.3, 57.3, 96.4, 57.3, color=ORANGE, lw=1.1)
    rbox(ax, 96.8, 50.2, 58.0, 14.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.1)
    ax.text(125.8, 60.8, "Shared L2 MSHR Merge Rule:", ha="center", va="center", fontsize=5.8, fontweight="bold", color=DARK_RED)
    ax.text(125.8, 54.4, "If SM 0 jumped straight to t=667 alone,\nit would corrupt L2 state at t=210!", ha="center", va="center", fontsize=5.3, color=INK)

    if step == 1:
        focus_zone(ax, 1.5, 48.0, 155.8, 25.8, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 48.0, 155.8, 25.8)

    # Step 2 (Bottom Left): Safe Horizon Clamp (t_req + L_L2,hit)
    rbox(ax, 1.5, 1.5, 76.5, 44.5, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 38.6, 74.5, 6.2, "STEP 2: HORIZON", "Clamp Jumps by Min L2 Hit Latency", ORANGE, WARM_BG, fontsize=6.0, badge_w=22.5)

    rbox(ax, 4.0, 22.8, 71.5, 14.0, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(39.75, 33.2, "Physical Lower Bound:  L_L2,hit = 210c (SM86) / 160c (SM120)", ha="center", va="center", fontsize=5.65, fontweight="bold", color=DARK_ORG)
    ax.text(39.75, 26.8, "No shared-L2 reply can physically return faster than t_req + L_L2,hit!\nEvery stalled SM clamps its jump at t_horizon = t_req + L_L2,hit.", ha="center", va="center", fontsize=5.3, color=INK)

    # Timeline bar
    ax.plot([7.0, 72.0], [12.5, 12.5], color=NAVY, lw=1.2)
    for tx, tlbl, col in [(10.0, "t=200\nReq", NAVY), (38.0, "t=410\nHorizon!", ORANGE), (67.0, "t=667\nDRAM", TEAL)]:
        ax.scatter([tx], [12.5], s=40, color=col, zorder=5)
        ax.text(tx, 7.2, tlbl, ha="center", va="center", fontsize=5.2, fontweight="bold", color=col)
    arrow(ax, 11.5, 15.2, 36.5, 15.2, color=ORANGE, lw=1.2)
    ax.text(24.0, 18.2, "Safe Clamp (+210c)", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_ORG)

    if step == 2:
        focus_zone(ax, 1.5, 1.5, 76.5, 44.5, color=ORANGE)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.5, 44.5)

    # Step 3 (Bottom Right): Global Min-Heap Wakeup & Store Rules
    rbox(ax, 80.5, 1.5, 76.8, 44.5, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 81.5, 38.6, 74.8, 6.2, "STEP 3: WAKEUP", "Exact Global Heap & Operation Rules", TEAL, SOFT_TEAL, fontsize=6.0, badge_w=22.0)

    rbox(ax, 82.8, 22.8, 72.2, 14.0, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.0, 33.4, "Global Event Heap Pops DRAM Fill @ t = 667:", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.0, 26.8, "• Wakes BOTH SM 0 & SM 1 in exact integer-cycle order (0.00% drift!)\n• Shared-memory heap needs 0 null messages (+1.4% sync cost)", fontsize=5.3, color=INK, va="center")

    rbox(ax, 82.8, 3.5, 72.2, 17.2, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.2)
    ax.text(85.0, 17.8, "Three Clean L2 Wakeup Classes:", fontsize=5.7, fontweight="bold", color=NAVY, va="center")
    ax.text(85.0, 10.2, "1. Reads & Returning Atomics:  horizon = t_req + L_L2,hit\n2. Non-Blocking Stores (STG):  never wake a warp (+infinity)\n3. Fenced Stores (STG+MEMBAR):  wait at t_req until L2 ack", fontsize=5.2, color=INK, va="center")

    focus_zone(ax, 80.5, 1.5, 76.8, 44.5, color=TEAL)
    return fig


# =============================================================================
# 11. fig_gpu_11_gemm_tile (Pages 32..34, 3 steps)
# =============================================================================
def _draw_gpu_11(step: int):
    fig, ax = new_canvas()

    # Persistent Top Header
    rbox(ax, 1.5, 64.5, 155.8, 9.2, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.3)
    ax.text(79.4, 70.6, "Worked Walkthrough:  One 514-Cycle BF16 Tensor Core GEMM Tile on RTX 3090 Ti (SM86)", ha="center", va="center", fontsize=6.2, fontweight="bold", color=NAVY)
    ax.text(79.4, 66.6, "4 Warps (128 Threads)  •  Cycle-Stepped Engine: 514 Clocks (39,064 queue shifts)  vs.  GPUsim: 20 Event Steps (0 Cycle Error!)", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_TEAL)

    # Phase 1 Card (Left: x = 1.5 .. 51.5)
    rbox(ax, 1.5, 1.5, 50.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 54.8, 48.0, 6.2, "CYCLES 0..10", "1. Async Copy Burst", NAVY, SOFT_BLUE, fontsize=5.95, badge_w=19.0)
    rbox(ax, 3.8, 35.5, 45.4, 17.2, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.2)
    ax.text(5.8, 49.0, "Active Issue (t = 0..3):", fontsize=5.7, fontweight="bold", color=NAVY, va="center")
    ax.text(5.8, 41.5, "• 4 warps issue async global\n  to shared-mem copies (LDGSTS)\n• Pending sectors C_pend = 4", fontsize=5.25, color=INK, va="center")
    arrow(ax, 26.5, 35.2, 26.5, 30.8, color=NAVY, lw=1.0)
    rbox(ax, 3.8, 14.5, 45.4, 16.0, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.2)
    ax.text(5.8, 27.0, "Short Jump (t = 4 -> 10):", fontsize=5.7, fontweight="bold", color=NAVY, va="center")
    ax.text(5.8, 19.8, "• Pointer math + 6c static wait\n• Reaches DEPBAR @ cycle 10\n  in 1 direct jump!", fontsize=5.25, color=INK, va="center")
    pill(ax, 26.5, 6.8, 45.4, 6.4, "5 issue clocks + 1 jump", fc=NAVY, tc="#FFFFFF", fontsize=5.45)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 50.0, 60.8, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 50.0, 60.8)

    # Phase 2 Card (Middle: x = 54.0 .. 104.8)
    rbox(ax, 54.0, 1.5, 50.8, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 55.0, 54.8, 48.8, 6.2, "CYCLES 10..467", "2. 457c DRAM Stall", ORANGE, WARM_BG, fontsize=5.95, badge_w=21.0)
    rbox(ax, 56.3, 35.5, 46.2, 17.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(58.3, 49.0, "Jump 1: Horizon (10 -> 210):", fontsize=5.65, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(58.3, 41.5, "• All 4 warps blocked on DEPBAR\n• Leaps 200 cycles to L2 lookahead\n  floor (t = 210) in O(1)", fontsize=5.25, color=INK, va="center")
    arrow(ax, 79.4, 35.2, 79.4, 30.8, color=ORANGE, lw=1.0)
    rbox(ax, 56.3, 14.5, 46.2, 16.0, fc="#FFFFFF", ec=ORANGE, lw=0.8, r=1.2)
    ax.text(58.3, 27.0, "Jump 2: DRAM Wake (210 -> 467):", fontsize=5.6, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(58.3, 19.8, "• SM sleeps in global min-heap\n• GDDR6X returns all 4 x 32B\n  sectors at cycle 467!", fontsize=5.25, color=INK, va="center")
    pill(ax, 79.4, 6.8, 46.2, 6.4, "2 jumps skip 457 empty clocks!", fc=ORANGE, tc="#FFFFFF", fontsize=5.45)

    if step == 2:
        focus_zone(ax, 54.0, 1.5, 50.8, 60.8, color=ORANGE)
        return fig
    dim_zone(ax, 54.0, 1.5, 50.8, 60.8)

    # Phase 3 Card (Right: x = 107.3 .. 157.3)
    rbox(ax, 107.3, 1.5, 50.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 108.3, 54.8, 48.0, 6.2, "CYCLES 467..514", "3. Tensor Core Math", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=22.0)
    rbox(ax, 109.6, 35.5, 45.4, 17.2, fc="#FFFFFF", ec=TEAL, lw=0.75, r=1.2)
    ax.text(111.6, 49.0, "SMEM Load (t = 467..497):", fontsize=5.65, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(111.6, 41.5, "• DEPBAR & BAR.SYNC release\n• LDSM loads tiles from 32-bank\n  Shared Memory (29c jump)", fontsize=5.25, color=INK, va="center")
    arrow(ax, 132.3, 35.2, 132.3, 30.8, color=TEAL, lw=1.0)
    rbox(ax, 109.6, 14.5, 45.4, 16.0, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=1.2)
    ax.text(111.6, 27.0, "BF16 Tensor MMA (497..514):", fontsize=5.65, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(111.6, 19.8, "• HMMA matrix multiply issues\n• Exact finish at Cycle 514\n  (matches cycle sim to the tick!)", fontsize=5.25, color=INK, va="center")
    pill(ax, 132.3, 6.8, 45.4, 6.4, "Total: 20 steps = 514c (0% err)", fc=TEAL, tc="#FFFFFF", fontsize=5.45)

    focus_zone(ax, 107.3, 1.5, 50.0, 60.8, color=TEAL)
    return fig


def main() -> None:
    built: list[Path] = []
    built.append(_build_gpu_01())
    built += save_stepwise_fig(_draw_gpu_02, "fig_gpu_02_hierarchy", 2)
    built += save_stepwise_fig(_draw_gpu_03, "fig_gpu_03_sectors", 2)
    built += save_stepwise_fig(_draw_gpu_04, "fig_gpu_04_coalescing", 3)
    built += save_stepwise_fig(_draw_gpu_05, "fig_gpu_05_sm_mechanics", 2)
    built.append(_build_gpu_06())
    built.append(_build_gpu_07())
    built.append(_build_gpu_08())
    built += save_stepwise_fig(_draw_gpu_09, "fig_gpu_09_before_after_sm", 2)
    built += save_stepwise_fig(_draw_gpu_10, "fig_gpu_10_lookahead", 3)
    built += save_stepwise_fig(_draw_gpu_11, "fig_gpu_11_gemm_tile", 3)
    print(f"[Sec 2A OK] Generated {len(built)} vector PDFs in {MAIN_FIG_DIR}")


if __name__ == "__main__":
    main()
