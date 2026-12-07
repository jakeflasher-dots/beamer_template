#!/usr/bin/env python3
"""
Build Section 2B (Part I · Ch. 3 GPUsim: Unpacked Cache Pitfalls, Sectored Locality &
3 Ultra-Lean Evaluations, Pages 35..58) progressive & spacious vector PDFs (24 PDFs total).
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
# 12. fig_gpu_12_line_anatomy (Page 35)
# =============================================================================
def _build_gpu_12():
    fig, ax = new_canvas()
    # Left: Tag vs Sector Eviction & Fill Rules
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "ANATOMY", "L1/TEX & L2 Tag-Sector Rules", NAVY, SOFT_BLUE, fontsize=6.1, badge_w=16.0)

    rbox(ax, 4.2, 42.5, 70.6, 21.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(6.4, 60.2, "1. Tag Hit + Invalid Sector  ->  32B Sector Miss Only", fontsize=5.8, fontweight="bold", color=NAVY, va="center")
    rbox(ax, 6.4, 47.6, 10.6, 8.6, fc=NAVY, ec="none", r=0.8)
    ax.text(11.7, 51.9, "Tag l\n(Hit!)", ha="center", va="center", fontsize=5.2, fontweight="bold", color="#FFFFFF")
    ax.text(11.7, 44.4, "~5B Meta", ha="center", va="center", fontsize=4.75, fontweight="bold", color=MUTED)
    ax.plot([18.2, 18.2], [47.0, 56.6], color=BORDER, lw=0.8, ls="--")
    for s, (lbl, bg, ec, tc) in enumerate([
        ("S0: V=1", PALE_TEAL, TEAL, DARK_TEAL),
        ("S1: V=0\nFetch 32B!", SOFT_AMBER, ORANGE, DARK_ORG),
        ("S2: V=1", PALE_TEAL, TEAL, DARK_TEAL),
        ("S3: V=0", SOFT_SLATE, BORDER, MUTED),
    ]):
        sx = 19.4 + s * 13.4
        rbox(ax, sx, 47.6, 12.6, 8.6, fc=bg, ec=ec, lw=0.75, r=0.7)
        ax.text(sx + 6.3, 51.9, lbl, ha="center", va="center", fontsize=4.8, fontweight="bold", color=tc)
    ax.plot([19.4, 19.4, 72.2, 72.2], [47.0, 46.2, 46.2, 47.0], color=NAVY, lw=0.7)
    ax.text(45.8, 44.4, "128B Data Payload  (4 x 32B Sectors)", ha="center", va="center", fontsize=4.9, fontweight="bold", color=SLATE)

    rbox(ax, 4.2, 13.0, 70.6, 26.8, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.4, 36.2, "2. Parent Line-Tag Eviction  ->  Clears ALL 4 Sectors!", fontsize=5.8, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.4, 29.8, "Because all 4 sectors share ONE address tag, evicting Tag l to make\nroom for a new line wipes S0..S3 valid bits to 0 simultaneously.", fontsize=5.35, color=INK, va="center")
    ax.text(6.4, 18.8, "Whole-line CPU models assume S0..S3 always fill & evict as 128B\nblocks -> mispredicts GPU L1/L2 traffic by 45% to 84%!", fontsize=5.35, fontweight="bold", color=DARK_RED, va="center")
    pill(ax, 39.5, 5.2, 70.6, 4.8, "We must model per-sector MSHRs, .EF hints, and Write-Validate", fc=NAVY, tc="#FFFFFF", fontsize=5.5)

    # Right: Async Copy & DEPBAR FIFO Completion
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "ASYNC FIFO", "Tracking Out-of-Order Fills in DEPBAR", TEAL, SOFT_TEAL, fontsize=6.1, badge_w=17.5)

    rbox(ax, 83.0, 38.5, 71.6, 25.2, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.2, 60.0, "Async Copy (LDGSTS) Counts Down Pending 32B Sectors:", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 85.2, 43.2, 20.5, 11.8, fc=WARM_BG, ec=ORANGE, lw=0.75, r=0.9)
    ax.text(95.45, 49.1, "Copy #1 (Miss)\n4 sectors ->\ndone @ t=467", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_ORG)
    rbox(ax, 108.5, 43.2, 20.5, 11.8, fc=SOFT_TEAL, ec=TEAL, lw=0.75, r=0.9)
    ax.text(118.75, 49.1, "Copy #2 (L2 Hit)\n2 sectors ->\ndone @ t=220", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_TEAL)
    rbox(ax, 131.8, 43.2, 20.5, 11.8, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=0.9)
    ax.text(142.05, 49.1, "Per-Warp FIFO\n[467, 220]\nin issue order", ha="center", va="center", fontsize=5.0, fontweight="bold", color=NAVY)

    rbox(ax, 83.0, 13.0, 71.6, 22.8, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.2, 32.0, "Exact Prefix-Max Wakeup on DEPBAR.LE SB0, cnt:", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.2, 22.2, "• Younger L2 hit (#2 @ t=220) can return BEFORE older DRAM miss (#1)\n• Waiting until <= 1 group remains requires oldest #1 to finish:\n  t_wake = max( oldest K - cnt completion times ) = 467!", fontsize=5.3, color=INK, va="center")
    pill(ax, 118.8, 5.2, 71.6, 4.8, "Preserves multi-stage async pipeline overlap with 0 cycle drift", fc=TEAL, tc="#FFFFFF", fontsize=5.5)
    return save_single_fig(fig, "fig_gpu_12_line_anatomy")


# =============================================================================
# 13. fig_gpu_13_pitfall1_mshr (Pages 36..37, 2 steps — Pattern 2.1!)
# =============================================================================
def _draw_gpu_13(step: int):
    fig, ax = new_canvas()

    # Persistent Top Gloss Banner
    rbox(ax, 1.5, 64.5, 155.8, 9.2, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.3)
    ax.text(79.4, 70.6, "Plain-English Gloss:   MSHR (Miss Status Holding Register) = An \"In-Flight Miss Tracker\" Clipboard", ha="center", va="center", fontsize=6.1, fontweight="bold", color=NAVY)
    ax.text(79.4, 66.6, "Records cache misses already being fetched from L2/DRAM so later warps asking for the same data merge instead of sending duplicate requests.", ha="center", va="center", fontsize=5.35, color=SLATE)

    # Left: Red Naive CPU Tag-Only MSHR
    rbox(ax, 1.5, 1.5, 76.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 54.8, 74.0, 6.2, "NAIVE CPU", "Tag-Only MSHR Causes False Merge Hit", CRIMSON, SOFT_RED, fontsize=5.95, badge_w=17.5)

    rows_cpu = [
        (42.0, "t=10: Warp 0 reads S0", "Allocates MSHR [Tag l] -> Fetches S0 only", WARM_BG, ORANGE),
        (30.2, "t=14: Warp 1 reads S0", "Tag == l -> Valid merge onto pending S0", SOFT_TEAL, TEAL),
        (16.2, "t=18: Warp 2 reads S2!", "Tag == l ONLY -> FALSE MERGE HIT!\n(Thinks S2 is arriving, but S2 was NEVER requested!)", PALE_RED, CRIMSON),
    ]
    for ry, r1, r2, bg, col in rows_cpu:
        h = 11.8 if "t=18" in r1 else 9.8
        rbox(ax, 4.0, ry, 71.0, h, fc=bg, ec=col, lw=0.8, r=1.0)
        ax.text(6.0, ry + h - 3.0, r1, fontsize=5.6, fontweight="bold", color=(DARK_RED if col == CRIMSON else INK), va="center")
        ax.text(6.0, ry + 3.2, r2, fontsize=5.15, color=INK, va="center")

    pill(ax, 39.5, 7.2, 71.0, 6.8, "Result: 44.5% L1 Global Hit Error vs. Silicon NCU!", fc=CRIMSON, tc="#FFFFFF", fontsize=5.65)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 60.8, color=CRIMSON)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.0, 60.8)

    # Right: Green Real GPU 4-Bit Per-Sector MSHR
    rbox(ax, 80.3, 1.5, 77.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 81.3, 54.8, 75.0, 6.2, "REAL GPU", "4-Bit Per-Sector MSHR Cuts Error to 1.5%", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=16.5)

    rows_gpu = [
        (42.0, "t=10: Warp 0 reads S0", "MSHR [Tag l | mask = 1000] -> Fetches S0 (32B)", WARM_BG, ORANGE),
        (30.2, "t=14: Warp 1 reads S0", "Checks bit[0] == 1 -> Clean Merge Hit on S0", SOFT_TEAL, TEAL),
        (16.2, "t=18: Warp 2 reads S2!", "Checks bit[2] == 0 -> Sets mask = 1010\nand issues a SEPARATE 32B L2 fetch for S2!", PALE_TEAL, TEAL),
    ]
    for ry, r1, r2, bg, col in rows_gpu:
        h = 11.8 if "t=18" in r1 else 9.8
        rbox(ax, 82.8, ry, 72.0, h, fc=bg, ec=col, lw=0.8, r=1.0)
        ax.text(84.8, ry + h - 3.0, r1, fontsize=5.6, fontweight="bold", color=DARK_TEAL, va="center")
        ax.text(84.8, ry + 3.2, r2, fontsize=5.15, color=INK, va="center")

    pill(ax, 118.8, 7.2, 72.0, 6.8, "Result: 1.50% L1 Hit Error & 0.19% Miss Error on Blackwell!", fc=TEAL, tc="#FFFFFF", fontsize=5.65)
    focus_zone(ax, 80.3, 1.5, 77.0, 60.8, color=TEAL)
    return fig


# =============================================================================
# 14. fig_gpu_14_pitfall2_ef (Pages 38..39, 2 steps)
# =============================================================================
def _draw_gpu_14(step: int):
    fig, ax = new_canvas()

    # Left: Evict-First (.EF) Streaming Insertion
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "STREAMING (.EF)", "Evict-First Hints Protect Reusable Tiles", ORANGE, WARM_BG, fontsize=6.0, badge_w=21.5)

    rbox(ax, 4.2, 39.5, 70.6, 24.0, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.4, 59.8, "Naive Pure-LRU Cache (60.7% L1 Hit Error!):", fontsize=5.85, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.4, 51.0, "• One-pass AI weight scans (>128 KiB) insert at Most-Recently-Used\n• Pushes hot, reusable shared tiles out of L1 before next reuse!", fontsize=5.35, color=INK, va="center")
    for k, (wl, bg, ec) in enumerate([("MRU: Stream!", PALE_RED, CRIMSON), ("Stream", PALE_RED, CRIMSON), ("...", SOFT_SLATE, BORDER), ("Evicted Tile!", SOFT_RED, CRIMSON)]):
        rbox(ax, 6.4 + k * 16.8, 41.2, 15.6, 5.4, fc=bg, ec=ec, lw=0.65, r=0.6)
        ax.text(14.2 + k * 16.8, 43.9, wl, ha="center", va="center", fontsize=4.8, fontweight="bold", color=DARK_RED)

    rbox(ax, 4.2, 12.2, 70.6, 24.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.4, 33.2, "Real GPU Policy:  .CA (Cache-All) vs. .EF (Evict-First):", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.4, 25.0, "• Compiler tags streaming loads as LDG.EF (default on Blackwell!)\n• Inserts streaming lines at the Victim (LRU) slot so hot .CA tiles stay!", fontsize=5.35, color=INK, va="center")
    for k, (wl, bg, ec, tc) in enumerate([("MRU: .CA Tile", PALE_TEAL, TEAL, DARK_TEAL), (".CA Tile B", PALE_TEAL, TEAL, DARK_TEAL), ("...", SOFT_SLATE, BORDER, MUTED), ("LRU: .EF Stream", WARM_BG, ORANGE, DARK_ORG)]):
        rbox(ax, 6.4 + k * 16.8, 14.2, 15.6, 5.8, fc=bg, ec=ec, lw=0.7, r=0.6)
        ax.text(14.2 + k * 16.8, 17.1, wl, ha="center", va="center", fontsize=4.75, fontweight="bold", color=tc)
    pill(ax, 39.5, 5.2, 70.6, 4.8, "Cuts Unified L1 Hit Error from 60.7% down to 1.7%!", fc=TEAL, tc="#FFFFFF", fontsize=5.6)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 72.2, color=ORANGE)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.0, 72.2)

    # Right: Same-SM Store Residency vs Cross-SM Shared-L2 Coherence
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "STORE RULES", "Same-SM L1 Residency vs. L2 Coherence", TEAL, SOFT_TEAL, fontsize=6.0, badge_w=18.5)

    rbox(ax, 83.0, 38.5, 71.6, 25.0, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.2, 59.8, "1. Same-SM Global Store -> Readback Hits Private L1:", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 85.5, 43.2, 20.5, 11.2, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=0.9)
    ax.text(95.75, 48.8, "SM 0 Issues\nSTG S0, S1", ha="center", va="center", fontsize=5.2, fontweight="bold", color=NAVY)
    arrow(ax, 106.5, 48.8, 111.5, 48.8, color=TEAL, lw=1.0)
    rbox(ax, 112.0, 43.2, 18.5, 11.2, fc=PALE_TEAL, ec=TEAL, lw=0.75, r=0.9)
    ax.text(121.25, 48.8, "SM 0 L1\nV = 1100", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL)
    arrow(ax, 131.0, 48.8, 135.5, 48.8, color=TEAL, lw=1.0)
    rbox(ax, 136.0, 43.2, 16.5, 11.2, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=0.9)
    ax.text(144.25, 48.8, "LDG S0\n32c Hit!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 83.0, 12.2, 71.6, 23.8, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(85.2, 32.2, "2. Why GPUs Omit L1 Snooping (Coherent at Shared L2):", fontsize=5.8, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.2, 21.8, "• Snooping 170 private L1 caches on every write would flood wires\n• Private L1s do NOT snoop each other automatically\n• Explicit fences (MEMBAR.GL) & atomics invalidate L1 to sync at L2!", fontsize=5.35, color=INK, va="center")
    pill(ax, 118.8, 5.2, 71.6, 4.8, "Faithfully captures both intra-SM reuse and cross-SM L2 barriers", fc=NAVY, tc="#FFFFFF", fontsize=5.5)

    focus_zone(ax, 80.3, 1.5, 77.0, 72.2, color=TEAL)
    return fig


# =============================================================================
# 15. fig_gpu_15_pitfall3_wv (Pages 40..41, 2 steps — Pattern 2.2!)
# =============================================================================
def _draw_gpu_15(step: int):
    fig, ax = new_canvas()

    # Left: Full-Sector Write-Validate vs CPU Read-For-Ownership (RFO)
    rbox(ax, 1.5, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 75.0, 6.4, "L2 WRITE-VAL", "Overwriting a Full 32B Sector: 0 DRAM Reads!", CRIMSON, SOFT_RED, fontsize=5.95, badge_w=19.5)

    rbox(ax, 4.0, 41.2, 72.0, 22.8, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.2, 60.2, "Naive CPU Read-For-Ownership (RFO) -> 84.2% L2 Error!", fontsize=5.8, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.2, 54.6, "Warp overwrites 32B Sector S0; CPU first reads ALL 128B from DRAM:", fontsize=5.25, color=INK, va="center")
    rbox(ax, 6.2, 43.5, 10.2, 7.6, fc=NAVY, ec="none", r=0.7)
    ax.text(11.3, 47.3, "Tag l", ha="center", va="center", fontsize=5.2, fontweight="bold", color="#FFFFFF")
    ax.plot([17.5, 17.5], [43.0, 51.6], color=BORDER, lw=0.8, ls="--")
    for s in range(4):
        sx = 18.7 + s * 13.7
        wasted = (s > 0)
        rbox(ax, sx, 43.5, 12.9, 7.6, fc=(PALE_TEAL if not wasted else PALE_RED), ec=(TEAL if not wasted else CRIMSON), lw=0.7, r=0.6)
        ax.text(sx + 6.45, 47.3, ("S0: New" if not wasted else "32B Old\nWASTED!"), ha="center", va="center", fontsize=4.75, fontweight="bold", color=(DARK_TEAL if not wasted else DARK_RED))

    rbox(ax, 4.0, 13.0, 72.0, 25.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 35.2, "Real GPU L2 Full-Sector Write-Validate (Jouppi '93):", fontsize=5.85, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 6.2, 23.2, 10.2, 7.6, fc=NAVY, ec="none", r=0.7)
    ax.text(11.3, 27.0, "Tag l", ha="center", va="center", fontsize=5.2, fontweight="bold", color="#FFFFFF")
    ax.plot([17.5, 17.5], [22.7, 31.3], color=BORDER, lw=0.8, ls="--")
    for s in range(4):
        sx = 18.7 + s * 13.7
        on = (s == 0)
        rbox(ax, sx, 23.2, 12.9, 7.6, fc=(PALE_TEAL if on else "#FFFFFF"), ec=(TEAL if on else BORDER), lw=0.75, r=0.6)
        ax.text(sx + 6.45, 27.0, ("S0: V=1\nDirty!" if on else "V = 0\n(0 Read)"), ha="center", va="center", fontsize=4.8, fontweight="bold", color=(DARK_TEAL if on else MUTED))
    ax.text(6.2, 17.5, "Boundary Precision: Full 32B sector writes skip DRAM reads completely;\nsub-32B partial byte writes still require sector read-merge.", fontsize=5.15, color=INK, va="center")
    pill(ax, 40.0, 5.2, 72.0, 4.8, "Eliminates phantom DRAM reads: 84.2% -> 0.0% write-stream error!", fc=TEAL, tc="#FFFFFF", fontsize=5.5)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 77.0, 72.2, color=CRIMSON)
        return fig
    dim_zone(ax, 1.5, 1.5, 77.0, 72.2)

    # Right: 8-Cycle SM Store Coalescer
    rbox(ax, 81.0, 1.5, 76.3, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 82.0, 66.2, 74.3, 6.4, "COALESCER", "Merging 4 Sector Writes Prevents Self-Hits", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=17.5)

    rbox(ax, 83.5, 40.5, 71.3, 23.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(85.7, 59.8, "Without Store Coalescer (57.9% L2 Write-Hit Error):", fontsize=5.8, fontweight="bold", color=DARK_RED, va="center")
    ax.text(85.7, 53.6, "A cold 128B warp store sends 4 separate 32B packets (S0..S3):", fontsize=5.3, color=INK, va="center")
    rbox(ax, 85.7, 43.0, 29.0, 7.6, fc=WARM_BG, ec=ORANGE, lw=0.7, r=0.8)
    ax.text(100.2, 46.8, "Pkt S0: Miss (allocs Tag l)", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_ORG)
    arrow(ax, 115.2, 46.8, 119.5, 46.8, color=CRIMSON, lw=1.0)
    rbox(ax, 120.0, 43.0, 32.5, 7.6, fc=PALE_RED, ec=CRIMSON, lw=0.75, r=0.8)
    ax.text(136.25, 46.8, "Pkts S1..S3: 3 FALSE Hits!", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_RED)

    rbox(ax, 83.5, 13.0, 71.3, 24.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(85.7, 34.0, "With 8-Cycle SM Store Coalescer (8.1% Mean, 0.0% Median):", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 85.7, 21.8, 22.0, 8.8, fc="#FFFFFF", ec=NAVY, lw=0.75, r=0.8)
    ax.text(96.7, 26.2, "8-Cycle Buffer\nCollects S0..S3", ha="center", va="center", fontsize=5.0, fontweight="bold", color=NAVY)
    arrow(ax, 108.2, 26.2, 113.0, 26.2, color=TEAL, lw=1.0)
    rbox(ax, 113.5, 21.8, 39.0, 8.8, fc=PALE_TEAL, ec=TEAL, lw=0.8, r=0.8)
    ax.text(133.0, 26.2, "1 Merged Packet (mask=1111)\n1 Cold Miss, 0 False Self-Hits!", ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_TEAL)
    ax.text(85.7, 16.5, "Matches hardware L2 lookup counters cleanly on streaming GEMM outputs.", fontsize=5.2, color=INK, va="center")
    pill(ax, 119.15, 5.2, 71.3, 4.8, "Cuts Blackwell L2 Write Error from 57.9% down to 8.1%!", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    focus_zone(ax, 81.0, 1.5, 76.3, 72.2, color=TEAL)
    return fig


# =============================================================================
# 16. fig_gpu_16_pitfall4_spill_tma (Pages 42..43, 2 steps — Pattern 2.3!)
# =============================================================================
def _draw_gpu_16(step: int):
    fig, ax = new_canvas()

    # Left: Word-Interleaved Register Spills (Base + 128k + 4t)
    rbox(ax, 1.5, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 75.0, 6.4, "LOCAL SPILLS", "Interleaving 32 Thread Spills Into 1 Line", NAVY, SOFT_BLUE, fontsize=6.0, badge_w=19.0)

    rbox(ax, 4.0, 43.2, 72.0, 20.6, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.2, 60.2, "CPU Private Stacks (4 KiB Apart)  ->  32 Cache Misses!", fontsize=5.8, fontweight="bold", color=DARK_RED, va="center")
    for i, (tl, ad) in enumerate([("T0 Spill", "Base + 0 KB"), ("T1 Spill", "Base + 4 KB"), ("...", "..."), ("T31 Spill", "Base + 124 KB")]):
        bx = 6.2 + i * 17.2
        rbox(ax, bx, 45.8, 16.0, 10.2, fc="#FFFFFF", ec=CRIMSON, lw=0.65, r=0.7)
        ax.text(bx + 8.0, 52.8, tl, ha="center", va="center", fontsize=5.0, fontweight="bold", color=DARK_RED)
        ax.text(bx + 8.0, 48.2, ad, ha="center", va="center", fontsize=4.65, color=SLATE)

    rbox(ax, 4.0, 12.2, 72.0, 28.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 37.2, "GPU Interleaved Formula:   Addr(k, t) = Base + 128*k + 4*t", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 31.8, "• Spill variable k jumps +128B (next line); Thread t=0..31 shifts +4B!\n• All 32 threads' 4B spills (32 x 4B = 128B) pack side-by-side:", fontsize=5.2, color=INK, va="center")
    for s in range(4):
        sx = 6.2 + s * 17.2
        rbox(ax, sx, 16.2, 16.2, 9.8, fc=PALE_TEAL, ec=TEAL, lw=0.75, r=0.8)
        ax.text(sx + 8.1, 22.8, f"S{s} (32B)", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL)
        ax.text(sx + 8.1, 18.4, f"T{s*8}..T{s*8+7}", ha="center", va="center", fontsize=4.9, fontweight="bold", color=NAVY)
    pill(ax, 40.0, 5.2, 72.0, 4.8, "1 Warp Spill = 1 Single 128B Cache Line  (0.00% median error!)", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 77.0, 72.2, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 77.0, 72.2)

    # Right: Blackwell Hardware TMA + mbarrier & 8-Lane SMEM Phases
    rbox(ax, 81.0, 1.5, 76.3, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 82.0, 66.2, 74.3, 6.4, "BLACKWELL TMA", "Hardware Tensor Memory Accelerator & SMEM", TEAL, SOFT_TEAL, fontsize=5.9, badge_w=21.5)

    rbox(ax, 83.5, 34.8, 71.3, 29.0, fc="#FFFFFF", ec=TEAL, lw=0.85, r=1.2)
    ax.text(85.7, 60.2, "1. Async TMA Streams 32B Sectors Directly Into Shared Mem:", fontsize=5.7, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.7, 54.4, "Plain-English Gloss: TMA is a dedicated copy engine freeing threads\nfrom computing addresses while copying 2D/3D tensor tiles via L2:", fontsize=5.15, color=SLATE, va="center")
    rbox(ax, 85.7, 38.0, 20.5, 10.8, fc=SOFT_PURP, ec=PURPLE, lw=0.75, r=0.8)
    ax.text(95.95, 43.4, "1 Elected Thread\nIssues UTMALDG", ha="center", va="center", fontsize=4.9, fontweight="bold", color=PURPLE)
    arrow(ax, 106.7, 43.4, 111.0, 43.4, color=TEAL, lw=1.0)
    rbox(ax, 111.5, 38.0, 19.5, 10.8, fc=SOFT_TEAL, ec=TEAL, lw=0.75, r=0.8)
    ax.text(121.25, 43.4, "Streams 32B\nto Shared Mem", ha="center", va="center", fontsize=4.9, fontweight="bold", color=DARK_TEAL)
    arrow(ax, 131.5, 43.4, 135.5, 43.4, color=ORANGE, lw=1.0)
    rbox(ax, 136.0, 38.0, 16.8, 10.8, fc=WARM_BG, ec=ORANGE, lw=0.8, r=0.8)
    ax.text(144.4, 43.4, "mbarrier\ntx -= 32B\n0 => Wake!", ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_ORG)

    rbox(ax, 83.5, 12.2, 71.3, 20.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(85.7, 28.8, "2. 32-Bank Shared Memory: 8-Lane (128B/cyc) Crossbar Phases:", fontsize=5.7, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.7, 19.8, "• Checking all 32 lanes at once over-counts bank conflicts (90.4% err!)\n• Splitting wide loads into four 8-lane (32B-per-phase) hardware\n  wavefronts cuts bank-conflict error from 90.4% down to 2.2%!", fontsize=5.2, color=INK, va="center")
    pill(ax, 119.15, 5.2, 71.3, 4.8, "0.32% TMA sector error & 2.18% SMEM conflict error on RTX 5090!", fc=TEAL, tc="#FFFFFF", fontsize=5.5)

    focus_zone(ax, 81.0, 1.5, 76.3, 72.2, color=TEAL)
    return fig


# =============================================================================
# 17. fig_gpu_17_locality_dilemma (Page 44)
# =============================================================================
def _build_gpu_17():
    fig, ax = new_canvas()
    cols = [
        (1.5, 50.8, CRIMSON, SOFT_RED, "OPTION 1", "Exact Search Trees",
         "Mechanism:\n• Balanced AVL / Fenwick tree\n  counts distinct blocks per touch\n• Augmented range-max needed\n  for 4x32B sector survival",
         "Fatal Bottleneck:\n• O(log M) pointer chasing on\n  1 to 32 lines per warp!\n• Slows 553 KIPS engine 10-20x",
         "Accurate, but 10-20x Too Slow!"),
        (54.0, 50.8, ORANGE, WARM_BG, "OPTION 2", "CPU Scalar HOTL",
         "Mechanism:\n• Replaces search tree with\n  plain step subtraction in O(1)\n• Advances clock by +1 tick\n  per instruction",
         "Fatal Bottleneck:\n• Collapses 32-line GPU warp\n  gathers into 1 single step!\n• Ignores 128B/32B coupling",
         "Fast, but 17-18 pp MRC Error!"),
        (106.5, 50.8, TEAL, SOFT_TEAL, "OURS (CH. 3)", "Sectored Volume HOTL",
         "Mechanism:\n• Advances virtual clock V_t by\n  unique coalesced 128B lines\n• 5 integers per active line\n  couple tag & 4 sectors in O(1)",
         "Best of Both Worlds:\n• Zero trees (flat hash + 64 bins)\n• Exact coupled survival law\n  across all cache sizes at once",
         "<=0.44 pp Error at <2.1% Cost!"),
    ]
    for x, w, col, bg, bdg, ttl, b1, b2, kpi in cols:
        rbox(ax, x, 1.5, w, 72.2, fc=LIGHT_BG, ec=(TEAL if col == TEAL else BORDER), lw=(1.0 if col == TEAL else 0.65), r=1.5)
        banner(ax, x + 0.9, 66.2, w - 1.8, 6.4, bdg, ttl, col, bg, fontsize=6.05, badge_w=17.5)
        rbox(ax, x + 2.2, 38.5, w - 4.4, 25.0, fc="#FFFFFF", ec=col, lw=0.75, r=1.2)
        ax.text(x + 4.0, 51.0, b1, fontsize=5.45, color=INK, va="center")
        rbox(ax, x + 2.2, 12.5, w - 4.4, 23.5, fc=bg, ec=col, lw=0.75, r=1.2)
        ax.text(x + 4.0, 24.2, b2, fontsize=5.45, color=INK, va="center")
        pill(ax, x + w / 2.0, 6.2, w - 4.4, 5.6, kpi, fc=col, tc="#FFFFFF", fontsize=5.55)
    return save_single_fig(fig, "fig_gpu_17_locality_dilemma")


# =============================================================================
# 18. fig_gpu_18_hotl_primer (Pages 45..46, 2 steps)
# =============================================================================
def _draw_gpu_18(step: int):
    fig, ax = new_canvas()

    # Left: Reuse Time & Sliding-Window Footprint
    rbox(ax, 1.5, 1.5, 76.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.5, 6.4, "STEP 1", "O(1) Reuse Time & Sliding-Window Footprint", NAVY, SOFT_BLUE, fontsize=6.0, badge_w=13.5)

    rbox(ax, 4.0, 41.5, 71.5, 22.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(6.2, 59.8, "1. Plain Reuse Time (rt) Needs Zero Search Trees:", fontsize=5.85, fontweight="bold", color=NAVY, va="center")
    ax.text(6.2, 51.5, "• Stream:   A (t=1)  ->  B (t=2)  ->  B (t=3)  ->  C (t=4)  ->  A (t=5)\n• Instead of counting distinct {B, C}, simply subtract timestamps:\n  rt(A) = 5 - 1 - 1 = 3 elapsed steps   (1 hash lookup = O(1)!)", fontsize=5.35, color=INK, va="center")

    rbox(ax, 4.0, 12.2, 71.5, 26.8, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(6.2, 35.2, "2. Window Footprint fp(w) = Avg Distinct Lines in Length-w Window:", fontsize=5.7, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(6.2, 24.5, "• Slide a window of length w across the trace\n• Block A is MISSING from a length-w window iff that window sits\n  entirely inside a reuse-time gap rt > w!\n• Counting reuse-time histogram bins gives exact fp(w) with 0 trees!", fontsize=5.3, color=INK, va="center")
    pill(ax, 39.75, 5.2, 71.5, 4.8, "Replaces O(log M) tree updates with O(1) integer subtraction!", fc=NAVY, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.5, 72.2, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.5, 72.2)

    # Right: Denning-Ding Slope & Fill-Time Inversion (HOTL)
    rbox(ax, 80.5, 1.5, 76.8, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.5, 66.2, 74.8, 6.4, "STEP 2", "Footprint Slope = Miss Rate (Xiang-Ding HOTL)", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=13.5)

    ax_fp = mm_axes(fig, 91.5, 29.0, 60.5, 32.5)
    ws = np.linspace(0, 20, 120)
    fps = 8.0 * (1.0 - np.exp(-ws / 5.5))
    ax_fp.plot(ws, fps, color=NAVY, lw=1.8, label="Footprint fp(w)")
    ax_fp.axhline(5.2, color=TEAL, ls="--", lw=1.0)
    ax_fp.axvline(5.78, color=ORANGE, ls="--", lw=1.0)
    ax_fp.scatter([5.78], [5.2], color=CRIMSON, s=36, zorder=5)
    ax_fp.text(0.8, 5.55, "Target Cache C", fontsize=5.3, fontweight="bold", color=DARK_TEAL)
    ax_fp.text(6.2, 1.8, "Fill Time vt(C)\nfp(vt) = C", fontsize=5.3, fontweight="bold", color=DARK_ORG)
    ax_fp.set_xlabel("Window Length w (elapsed steps)", fontsize=5.5, fontweight="bold")
    ax_fp.set_ylabel("Distinct Lines fp(w)", fontsize=5.5, fontweight="bold")
    ax_fp.set_ylim(0, 8.8)

    rbox(ax, 82.8, 3.5, 72.2, 19.2, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.0, 19.2, "Why Slope Gives Miss Rate:", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.0, 11.2, "• Extending a window by +1 step adds +1 new block iff that touch MISSES!\n• Invert fp(vt) = C to find fill time vt(C): any reuse gap rt >= vt(C) misses.\n• Challenge: Multi-line warps & 4x32B sectors break scalar HOTL!", fontsize=5.2, color=INK, va="center")

    focus_zone(ax, 80.5, 1.5, 76.8, 72.2, color=TEAL)
    return fig


# =============================================================================
# 19. fig_gpu_19_coupled_law (Pages 47..48, 2 steps)
# =============================================================================
def _draw_gpu_19(step: int):
    fig, ax = new_canvas()

    # Left: Coupled 5-Access Counterexample <A0, B0, C0, A2, A0>
    rbox(ax, 1.5, 1.5, 78.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 76.0, 6.4, "THEOREM 3.5.1", "Why Sibling Sectors Fool Uncoupled & HRD Models", CRIMSON, SOFT_RED, fontsize=5.85, badge_w=20.5)

    ax.text(4.2, 62.4, "2-Line Cache (c = 2 line tags = 256B, 8 sectors) on < A0, B0, C0, A2, A0 >:", fontsize=5.4, fontweight="bold", color=INK, va="center")
    trace_rows = [
        (51.4, "1-3. Touch A0, B0, C0:", "3rd line C0 EVICTS Tag A! (A0 valid bit wiped to 0)", SOFT_RED, CRIMSON),
        (40.8, "4. Sibling Touch A2:", "Re-allocates Tag A at MRU with mask [0,0,1,0] (A0 still 0!)", WARM_BG, ORANGE),
        (27.6, "5. Re-Touch Target A0:", "• 2D HRD sees Tag RD(A)=0 < 2 & Sector RD=3 < 8 -> FALSE HIT!\n• Hardware Reality: A0 valid bit is 0 -> CACHE MISS!", PALE_RED, CRIMSON),
    ]
    for ry, r1, r2, bg, col in trace_rows:
        h = 11.6 if "5." in r1 else 9.2
        rbox(ax, 4.0, ry, 73.0, h, fc=bg, ec=col, lw=0.75, r=1.0)
        ax.text(6.0, ry + h - 2.8, r1, fontsize=5.45, fontweight="bold", color=INK, va="center")
        ax.text(6.0, ry + 3.0, r2, fontsize=5.05, color=INK, va="center")

    rbox(ax, 4.0, 4.0, 73.0, 21.4, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 21.8, "Exact Coupled Survival Law (Path-Maximum):", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 14.5, "Sector s hits at capacity c  IFF  parent line tag l stayed < c across\nEVERY intermediate touch tau_1 .. tau_p to line l:", fontsize=5.25, color=INK, va="center")
    ax.text(40.5, 7.2, "rd_sec(l, s)  =  max_{k = 1..p}  rd_line(l, tau_k)  =  max(2, 0) = 2 >= c  (MISS!)", ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_TEAL)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 78.0, 72.2, color=CRIMSON)
        return fig
    dim_zone(ax, 1.5, 1.5, 78.0, 72.2)

    # Right: Theorem 3.5.2 Intra-Warp Thread-Order Envelope
    rbox(ax, 82.0, 1.5, 75.3, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 83.0, 66.2, 73.3, 6.4, "THEOREM 3.5.2", "Intra-Warp Lane Order Shifts RD by < 32 Lines", TEAL, SOFT_TEAL, fontsize=5.85, badge_w=20.5)

    rbox(ax, 84.5, 39.5, 70.3, 24.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(86.7, 59.8, "Question: In what order do 32 threads enter the cache?", fontsize=5.7, fontweight="bold", color=NAVY, va="center")
    ax.text(86.7, 50.2, "• Hardware coalescer merges 32 threads into b_r in [1, 32] unique lines\n• Permuting the order of those b_r lines inside one warp burst can\n  shift any line's reuse distance by at most (b_r - 1) <= 31 lines!", fontsize=5.3, color=INK, va="center")

    rbox(ax, 84.5, 13.0, 70.3, 24.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(86.7, 33.2, "Negligible Drift at Physical GPU Cache Sizes:", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(86.7, 22.8, "• Physical L1 is 32 to 128 KiB (256 to 1,024 lines): 31 lines is tiny!\n• Across 23,950 kernel launches, randomizing intra-warp lane order\n  shifts sectored miss ratios by only 0.30 pp (SM86) & 0.40 pp (SM120)!", fontsize=5.25, color=INK, va="center")
    pill(ax, 119.65, 5.2, 70.3, 4.8, "Sets a tight <0.40 pp theoretical floor on GPU locality profiling", fc=TEAL, tc="#FFFFFF", fontsize=5.5)

    focus_zone(ax, 82.0, 1.5, 75.3, 72.2, color=TEAL)
    return fig


# =============================================================================
# 20. fig_gpu_20_volume_5int (Pages 49..50, 2 steps)
# =============================================================================
def _draw_gpu_20(step: int):
    fig, ax = new_canvas()

    # Left: Warp-Tick vs Coalesced Line-Volume Clock V_t
    rbox(ax, 1.5, 1.5, 75.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 73.5, 6.4, "VOLUME CLOCK", "Advance Time by Coalesced 128B Lines (V_t)", ORANGE, WARM_BG, fontsize=5.95, badge_w=20.0)

    rbox(ax, 4.0, 39.5, 70.5, 24.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.2, 60.0, "1. Naive Warp-Tick (+1 per instruction) -> 17-18 pp Error!", fontsize=5.75, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.2, 53.5, "Burst 1 touches 4 lines {l0,l1,l2,l3}; Burst 2 touches {l4}; Burst 3 re-touches l0:", fontsize=5.1, color=INK, va="center")
    for k, (tl, bl) in enumerate([("t=1 (4 lines)", "l0, l1, l2, l3"), ("t=2 (1 line)", "l4"), ("t=3 (2 lines)", "l0, l5")]):
        rbox(ax, 6.2 + k * 23.0, 44.2, 21.6, 7.6, fc="#FFFFFF", ec=CRIMSON, lw=0.65, r=0.7)
        ax.text(17.0 + k * 23.0, 49.6, tl, ha="center", va="center", fontsize=4.8, fontweight="bold", color=DARK_RED)
        ax.text(17.0 + k * 23.0, 46.2, bl, ha="center", va="center", fontsize=4.8, color=INK)
    ax.text(39.25, 41.5, "Warp-tick gap = 3 - 1 - 1 = 1 (skips l1..l3!  fp(1) = 2.33 > 1!)", ha="center", va="center", fontsize=5.15, fontweight="bold", color=CRIMSON)

    rbox(ax, 4.0, 12.2, 70.5, 25.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 33.6, "2. Coalesced Line-Volume Clock:   V_t = V_{t-1} + b_r", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    for v_i, ll in enumerate(["v=1\nl0", "v=2\nl1", "v=3\nl2", "v=4\nl3", "v=5\nl4", "v=6\nl0!", "v=7\nl5"]):
        vx = 6.2 + v_i * 9.6
        rbox(ax, vx, 21.5, 8.8, 8.8, fc=(PALE_TEAL if "l0" in ll else "#FFFFFF"), ec=TEAL, lw=0.7, r=0.6)
        ax.text(vx + 4.4, 25.9, ll, ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_TEAL)
    ax.text(6.2, 16.2, "Volume gap dV(l0) = 6 - 1 - 1 = 4 intervening lines {l1..l4} -> fp_L(1) = 1.000!", fontsize=5.15, fontweight="bold", color=DARK_TEAL, va="center")
    pill(ax, 39.25, 5.2, 70.5, 4.8, "Cuts 32B sector MRC error 38x-44x (18.2 pp -> 0.41 pp)!", fc=ORANGE, tc="#FFFFFF", fontsize=5.55)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 75.5, 72.2, color=ORANGE)
        return fig
    dim_zone(ax, 1.5, 1.5, 75.5, 72.2)

    # Right: O(1) 5-Integer State Machine (20 Bytes / Active Line)
    rbox(ax, 79.8, 1.5, 77.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 80.8, 66.2, 75.5, 6.4, "5 INTEGERS", "O(1) Coupled State Machine (20 Bytes / Line)", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=17.5)

    rbox(ax, 82.5, 44.5, 72.0, 19.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(118.5, 60.4, "Per-Line Shadow Entry (5 x 32-bit ints = 20 Bytes):", ha="center", va="center", fontsize=5.75, fontweight="bold", color=NAVY)
    boxes_5 = [("v_prev", "Last line\nvolume", NAVY, "#FFFFFF"),
               ("rt_0", "Max gap\nSector 0", SOFT_TEAL, DARK_TEAL),
               ("rt_1", "Max gap\nSector 1", SOFT_AMBER, DARK_ORG),
               ("rt_2", "Max gap\nSector 2", SOFT_TEAL, DARK_TEAL),
               ("rt_3", "Max gap\nSector 3", SOFT_AMBER, DARK_ORG)]
    for idx, (bh, bs, bg, tc) in enumerate(boxes_5):
        bx = 84.8 + idx * 13.7
        rbox(ax, bx, 46.8, 12.8, 10.6, fc=bg, ec=(NAVY if idx == 0 else TEAL), lw=0.75, r=0.8)
        ax.text(bx + 6.4, 54.4, bh, ha="center", va="center", fontsize=5.3, fontweight="bold", color=tc)
        ax.text(bx + 6.4, 49.6, bs, ha="center", va="center", fontsize=4.55, color=(tc if idx == 0 else INK))

    steps_3 = [
        (32.5, "Step 1 (Line Gap):", "dV = v - v_prev - 1   ->   add +1 to Line Histogram N_L[dV]", SOFT_BLUE, NAVY),
        (21.5, "Step 2 (Broadcast):", "For ALL 4 sectors s=0..3:   rt_s <- max( rt_s, dV )   (remembers eviction!)", WARM_BG, DARK_ORG),
        (10.5, "Step 3 (Emit & Reset):", "Requested s in M_req emit N_S[rt_s] += 1 and reset rt_s <- 0; invert fp_L!", SOFT_TEAL, DARK_TEAL),
    ]
    for sy, sh, sb, bg, col in steps_3:
        rbox(ax, 82.5, sy, 72.0, 9.6, fc=bg, ec=col, lw=0.75, r=1.0)
        ax.text(84.5, sy + 6.8, sh, fontsize=5.45, fontweight="bold", color=col, va="center")
        ax.text(84.5, sy + 2.8, sb, fontsize=5.0, color=INK, va="center")

    pill(ax, 118.5, 4.8, 72.0, 4.6, "64-bin log histograms + Smith set map -> <2.1% simulation overhead!", fc=TEAL, tc="#FFFFFF", fontsize=5.45)
    focus_zone(ax, 79.8, 1.5, 77.5, 72.2, color=TEAL)
    return fig


# =============================================================================
# 21. fig_gpu_21_trace6 (Pages 51..53, 3 steps)
# =============================================================================
def _draw_gpu_21(step: int):
    fig, ax = new_canvas()
    rbox(ax, 1.5, 64.5, 155.8, 9.2, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.3)
    ax.text(79.4, 70.6, "Worked 6-Step Sectored Trace on a 2-Line Cache (Capacity c = 2 Lines = 256 Bytes)", ha="center", va="center", fontsize=6.15, fontweight="bold", color=NAVY)
    ax.text(79.4, 66.6, "Tracking Shadow 5-Integer Entry on Line A:   [ v_prev  |  rt_0 (S0),  rt_1 (S1),  rt_2 (S2),  rt_3 (S3) ]", ha="center", va="center", fontsize=5.45, fontweight="bold", color=DARK_TEAL)

    # Col 1: Steps 1..2
    rbox(ax, 1.5, 1.5, 50.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 54.8, 48.0, 6.2, "STEPS 1..2", "Cold Fill & Gap = 1", NAVY, SOFT_BLUE, fontsize=5.9, badge_w=17.5)
    rbox(ax, 3.8, 34.5, 45.4, 18.2, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.1)
    ax.text(5.6, 49.0, "Step 1 (v=1): Req A{S0, S2}", fontsize=5.55, fontweight="bold", color=NAVY, va="center")
    ax.text(5.6, 41.2, "• Cold MISS on S0, S2\n• Cache: [ A(1010) ]\n• State A: [v=1 | 0, inf, 0, inf]", fontsize=5.15, color=INK, va="center")
    rbox(ax, 3.8, 13.5, 45.4, 18.8, fc=SOFT_BLUE, ec=NAVY, lw=0.75, r=1.1)
    ax.text(5.6, 28.6, "Step 2 (v=2,3): B{S0}, A{S1}", fontsize=5.55, fontweight="bold", color=NAVY, va="center")
    ax.text(5.6, 20.2, "• B loads at v=2; A touched at v=3\n• Line gap dV(A) = 3 - 1 - 1 = 1\n• Broadcasts rt_0 <- max(0,1) = 1!", fontsize=5.1, color=INK, va="center")
    pill(ax, 26.5, 6.5, 45.4, 6.0, "Untouched S0 records gap = 1", fc=NAVY, tc="#FFFFFF", fontsize=5.35)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 50.0, 60.8, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 50.0, 60.8)

    # Col 2: Steps 3..4
    rbox(ax, 54.0, 1.5, 50.8, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 55.0, 54.8, 48.8, 6.2, "STEPS 3..4", "Warm Hit & Eviction", ORANGE, WARM_BG, fontsize=5.9, badge_w=17.5)
    rbox(ax, 56.3, 34.5, 46.2, 18.2, fc=SOFT_TEAL, ec=TEAL, lw=0.75, r=1.1)
    ax.text(58.1, 49.0, "Step 3 (v=4,5): C{S0}, A{S0}", fontsize=5.55, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(58.1, 41.2, "• dV(A) = 5 - 3 - 1 = 1 < c=2\n• S0 emits rt_0 = 1 -> HIT!\n• Resets rt_0 <- 0", fontsize=5.15, color=INK, va="center")
    rbox(ax, 56.3, 13.5, 46.2, 18.8, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.1)
    ax.text(58.1, 28.6, "Step 4 (v=6,7): B{S0}, D{S0}", fontsize=5.55, fontweight="bold", color=DARK_RED, va="center")
    ax.text(58.1, 20.2, "• Cache holds [ D, B ] (2 lines)\n• Tag A is EVICTED!\n• Hardware clears ALL 4 valid bits", fontsize=5.15, color=INK, va="center")
    pill(ax, 79.4, 6.5, 46.2, 6.0, "2 intervening lines {B, D} after v=5", fc=ORANGE, tc="#FFFFFF", fontsize=5.35)

    if step == 2:
        focus_zone(ax, 54.0, 1.5, 50.8, 60.8, color=ORANGE)
        return fig
    dim_zone(ax, 54.0, 1.5, 50.8, 60.8)

    # Col 3: Steps 5..6
    rbox(ax, 107.3, 1.5, 50.0, 60.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 108.3, 54.8, 48.0, 6.2, "STEPS 5..6", "Broadcast Catches Miss!", TEAL, SOFT_TEAL, fontsize=5.8, badge_w=17.5)
    rbox(ax, 109.6, 34.5, 45.4, 18.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.1)
    ax.text(111.4, 49.0, "Step 5 (v=8): Return to A{S2}", fontsize=5.5, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(111.4, 41.2, "• Line gap dV(A) = 8 - 5 - 1 = 2!\n• Broadcasts rt_0 <- max(0, 2) = 2\n  onto idle sibling S0!", fontsize=5.1, color=INK, va="center")
    rbox(ax, 109.6, 13.5, 45.4, 18.8, fc=PALE_TEAL, ec=TEAL, lw=0.85, r=1.1)
    ax.text(111.4, 28.6, "Step 6 (v=9): Touch A{S0}!", fontsize=5.55, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(111.4, 20.2, "• Tag A is in cache (dV=0), YET\n  saved rt_0 = 2 >= c catches\n  S0's post-eviction MISS!", fontsize=5.1, color=INK, va="center")
    pill(ax, 132.3, 6.5, 45.4, 6.0, "Matches Exact LRU (11/12 misses)!", fc=TEAL, tc="#FFFFFF", fontsize=5.35)

    focus_zone(ax, 107.3, 1.5, 50.0, 60.8, color=TEAL)
    return fig


# =============================================================================
# 22. fig_gpu_22_mrc_knees (Page 54)
# =============================================================================
def _build_gpu_22():
    fig, ax = new_canvas()
    caps_kb = ["1", "2", "4", "8", "16", "32", "64", "128", "256"]
    xs = np.arange(len(caps_kb))

    # Left: Ampere SM86 MRC
    rbox(ax, 1.5, 1.5, 76.2, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.2, 6.4, "AMPERE SM86", "RTX 3090 Ti: 32 KiB L1 Working-Set Knee", NAVY, SOFT_BLUE, fontsize=6.0, badge_w=20.0)
    ax_a = mm_axes(fig, 12.0, 20.5, 61.5, 41.0)
    exact_a = [0.84, 0.76, 0.65, 0.51, 0.36, 0.18, 0.16, 0.15, 0.145]
    ours_a  = [0.845, 0.755, 0.645, 0.505, 0.355, 0.184, 0.162, 0.151, 0.146]
    wtick_a = [0.85, 0.81, 0.76, 0.69, 0.60, 0.46, 0.31, 0.19, 0.15]
    ax_a.plot(xs, exact_a, "-o", color=NAVY, lw=1.8, markersize=4.0, label="Exact Sectored LRU (15x slower)")
    ax_a.plot(xs, ours_a, "--s", color=TEAL, lw=1.6, markersize=3.6, label="GPUsim Volume HOTL (0.44 pp MAE)")
    ax_a.plot(xs, wtick_a, ":^", color=CRIMSON, lw=1.5, markersize=3.8, label="Warp-Tick dt=1 (16.7 pp MAE)")
    ax_a.axvline(5, color=TEAL, ls="--", lw=1.0)
    ax_a.text(5.15, 0.55, "True Knee:\n32 KiB", fontsize=5.3, fontweight="bold", color=DARK_TEAL)
    ax_a.annotate("False 8x knee shift!", xy=(7, 0.19), xytext=(4.2, 0.05),
                  fontsize=5.1, fontweight="bold", color=CRIMSON, arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.8))
    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(caps_kb, fontsize=5.2)
    ax_a.set_ylim(0, 0.96)
    ax_a.set_xlabel("Per-SM L1 Cache Capacity (KiB)", fontsize=5.5, fontweight="bold")
    ax_a.set_ylabel("32B Sector Miss Ratio", fontsize=5.5, fontweight="bold")
    ax_a.legend(loc="upper right", fontsize=4.85, frameon=True)
    pill(ax, 39.6, 5.5, 71.2, 5.2, "Ampere caches tiles in L1 (.CA default) -> sharp knee at 32 KiB", fc=NAVY, tc="#FFFFFF", fontsize=5.45)

    # Right: Blackwell SM120 MRC
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "BLACKWELL SM120", "RTX 5090: TMA Bypass Flattens L1 at 16 KiB", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=23.5)
    ax_b = mm_axes(fig, 91.0, 20.5, 62.0, 41.0)
    exact_b = [0.95, 0.93, 0.91, 0.895, 0.886, 0.885, 0.885, 0.884, 0.884]
    ours_b  = [0.952, 0.928, 0.908, 0.893, 0.885, 0.884, 0.884, 0.884, 0.884]
    wtick_b = [0.96, 0.95, 0.94, 0.93, 0.92, 0.91, 0.90, 0.89, 0.886]
    # Also show L2 working-set drop annotation!
    ax_b.plot(xs, exact_b, "-o", color=NAVY, lw=1.8, markersize=4.0, label="Exact Sectored LRU")
    ax_b.plot(xs, ours_b, "--s", color=TEAL, lw=1.6, markersize=3.6, label="GPUsim Volume HOTL (0.41 pp MAE)")
    ax_b.axvline(4, color=ORANGE, ls="--", lw=1.0)
    ax_b.text(4.2, 0.72, "L1 Flattens @ 16 KiB!\n(88.6% streaming tail)", fontsize=5.3, fontweight="bold", color=DARK_ORG)
    rbox_in = ax_b.text(0.4, 0.30, "Architectural Discovery:\nBlackwell TMA streams tiles\nstraight from 96 MiB L2 into\nShared Mem, bypassing L1!",
                        fontsize=5.2, fontweight="bold", color=NAVY, bbox=dict(boxstyle="round,pad=0.35", fc=SOFT_BLUE, ec=NAVY, lw=0.7))
    ax_b.set_xticks(xs)
    ax_b.set_xticklabels(caps_kb, fontsize=5.2)
    ax_b.set_ylim(0.15, 1.02)
    ax_b.set_xlabel("Per-SM L1 Cache Capacity (KiB)", fontsize=5.5, fontweight="bold")
    ax_b.set_ylabel("32B Sector Miss Ratio", fontsize=5.5, fontweight="bold")
    ax_b.legend(loc="lower right", fontsize=4.95, frameon=True)
    pill(ax, 118.8, 5.5, 72.0, 5.2, "<2.1% profiling cost vs. 10-20x tree slowdown across 625 workloads", fc=TEAL, tc="#FFFFFF", fontsize=5.45)
    return save_single_fig(fig, "fig_gpu_22_mrc_knees")


# =============================================================================
# 23. fig_gpu_23_eval1_setup (Page 55 — Lean Eval 1/3)
# =============================================================================
def _build_gpu_23():
    fig, ax = new_canvas()

    # Top zero-tuning calibration strip
    rbox(ax, 1.5, 63.5, 155.8, 10.2, fc=SOFT_SLATE, ec=NAVY, lw=0.75, r=1.4)
    pill(ax, 27.5, 68.6, 48.0, 6.8, "1. 42 clock64() Microbenchmarks", fc=NAVY, tc="#FFFFFF", fontsize=5.6)
    arrow(ax, 52.2, 68.6, 56.8, 68.6, color=TEAL, lw=1.1)
    pill(ax, 81.8, 68.6, 48.0, 6.8, "2. Freeze SM86 & SM120 Latencies", fc=TEAL, tc="#FFFFFF", fontsize=5.6)
    arrow(ax, 106.5, 68.6, 111.0, 68.6, color=ORANGE, lw=1.1)
    pill(ax, 133.5, 68.6, 43.5, 6.8, "3. 625 Unseen Workloads (0 Tuning!)", fc=ORANGE, tc="#FFFFFF", fontsize=5.55)

    # Left: SM86 vs SM120 Hardware Table
    rbox(ax, 1.5, 1.5, 76.5, 59.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 2.5, 53.8, 74.5, 6.2, "SILICON TARGETS", "RTX 3090 Ti (SM86) vs. RTX 5090 (SM120)", NAVY, SOFT_BLUE, fontsize=5.9, badge_w=21.5)

    rows_hw = [
        ("GPU Cores & Clock", "84 SMs (1,350 MHz lock)", "170 SMs (2,602 MHz lock)"),
        ("Sub-Core Math", "4c ALU | 29c LDSM", "2c ALU (2x) | 20c LDSM"),
        ("Default L1 Policy", "128 KiB Cache-All (.CA)", "128 KiB Evict-First (.EF)"),
        ("Shared On-Chip L2", "6 MiB (210c min hit)", "96 MiB (16x!  160c min)"),
        ("Off-Chip DRAM", "24 GB GDDR6X (466c)", "32 GB GDDR7 (550c)"),
        ("Async & Tensor", "LDGSTS + BF16 MMA", "Hardware TMA + FP8/FP4"),
    ]
    rbox(ax, 3.8, 47.6, 71.8, 5.0, fc=NAVY, ec="none", r=0.7)
    ax.text(14.5, 50.1, "Subsystem", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(39.0, 50.1, "Ampere SM86", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(62.5, 50.1, "Blackwell SM120", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    for idx, (c1, c2, c3) in enumerate(rows_hw):
        ry = 41.2 - idx * 6.4
        rbox(ax, 3.8, ry, 71.8, 5.8, fc=("#FFFFFF" if idx % 2 == 0 else SOFT_BLUE), ec=BORDER, lw=0.45, r=0.5)
        ax.text(5.0, ry + 2.9, c1, fontsize=4.95, fontweight="bold", color=NAVY, va="center")
        ax.text(27.5, ry + 2.9, c2, fontsize=4.85, color=INK, va="center")
        ax.text(50.2, ry + 2.9, c3, fontsize=4.85, fontweight="bold", color=DARK_TEAL, va="center")
    pill(ax, 39.75, 5.0, 71.8, 4.6, "Shared Base: 4 Sub-Cores, 48 warps, 256 KiB RF, 4x32B sectors", fc=NAVY, tc="#FFFFFF", fontsize=5.3)

    # Right: 625-Workload AI Corpus
    rbox(ax, 80.5, 1.5, 76.8, 59.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.5)
    banner(ax, 81.5, 53.8, 74.8, 6.2, "625 WORKLOADS", "23,950 Launches Across 6 Modern AI Suites", ORANGE, WARM_BG, fontsize=5.9, badge_w=21.0)

    suites = [
        ("SOL-ExecBench L1", "169", "Single AI ops (GQA, RoPE, Mamba)"),
        ("SOL-ExecBench L2", "148", "Fused Transformer & MoE blocks"),
        ("SOL-Exec Quant", "69", "FP8 & NVFP4 quantized kernels"),
        ("FlashInfer", "51", "Paged KV-cache & MLA decode"),
        ("CUTLASS 3.x", "34", "Async TMA & BF16/FP8 GEMMs"),
        ("Arch Microbenches", "154", "Cache, SMEM, scoreboard stress"),
    ]
    rbox(ax, 82.8, 47.6, 72.2, 5.0, fc=NAVY, ec="none", r=0.7)
    ax.text(96.0, 50.1, "Suite", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(114.5, 50.1, "Count", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(136.5, 50.1, "Primary Focus", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    for idx, (s1, s2, s3) in enumerate(suites):
        ry = 41.2 - idx * 6.4
        rbox(ax, 82.8, ry, 72.2, 5.8, fc=("#FFFFFF" if idx % 2 == 0 else WARM_BG), ec=BORDER, lw=0.45, r=0.5)
        ax.text(84.2, ry + 2.9, s1, fontsize=4.95, fontweight="bold", color=INK, va="center")
        ax.text(114.5, ry + 2.9, s2, ha="center", fontsize=5.0, fontweight="bold", color=DARK_ORG, va="center")
        ax.text(120.5, ry + 2.9, s3, fontsize=4.85, color=SLATE, va="center")
    pill(ax, 118.9, 5.0, 72.2, 4.6, "Total 625 workloads simulated in 102 sec (12T) vs. 17 hours in NCU!", fc=TEAL, tc="#FFFFFF", fontsize=5.3)
    return save_single_fig(fig, "fig_gpu_23_eval1_setup")


# =============================================================================
# 24. fig_gpu_24_eval2_speedup (Page 56 — Lean Eval 2/3)
# =============================================================================
def _build_gpu_24():
    fig, ax = new_canvas()
    # Left: Throughput & Speedup Comparison
    rbox(ax, 1.5, 1.5, 76.2, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.2, 6.4, "SPEEDUP", "552.6 KIPS Geomean (21.3x Faster Than MICRO '25)", TEAL, SOFT_TEAL, fontsize=5.85, badge_w=15.5)

    ax_sp = mm_axes(fig, 21.0, 21.0, 52.0, 40.5)
    sims = ["MICRO '25\n(1.0x Base)", "Accel-Sim\n(2.1x)", "MGPUSim\n(2.3x)", "NVArchSim\n(Closed)", "GPUsim\n(21.3x!)"]
    kips = [25.9, 54.3, 60.0, 180.0, 552.6]
    cols = [CRIMSON, "#E11D48", AMBER, PURPLE, TEAL]
    y = np.arange(len(sims))
    ax_sp.barh(y, kips, height=0.56, color=cols)
    ax_sp.set_xlim(0, 680)
    ax_sp.set_yticks(y)
    ax_sp.set_yticklabels(sims, fontsize=5.4, fontweight="bold")
    ax_sp.set_xlabel("Simulation Throughput (Warp KIPS -> Higher Faster)", fontsize=5.45, fontweight="bold")
    ax_sp.grid(axis="x", linestyle=":", linewidth=0.55, color=BORDER)
    for yi, kv, col in zip(y, kips, cols):
        ax_sp.text(kv + 10, yi, f"{kv:.1f}K" if kv < 100 else f"{kv:.0f}K", va="center", fontsize=5.3, fontweight="bold", color=(DARK_TEAL if col == TEAL else col))
    pill(ax, 39.6, 5.5, 71.2, 5.2, "Peaks at 929 KIPS (59.7x speedup) on barrier- & memory-bound ops!", fc=TEAL, tc="#FFFFFF", fontsize=5.4)

    # Right: Why So Fast? Skipped Stall Breakdown + Memory Footprint
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "MECHANISM", "Why Next-Event Wins: ~80% Skipped Stalls & 9.9x Less RAM", NAVY, SOFT_BLUE, fontsize=5.7, badge_w=18.0)

    rbox(ax, 82.8, 37.5, 72.0, 26.0, fc="#FFFFFF", ec=ORANGE, lw=0.8, r=1.2)
    ax.text(85.0, 59.8, "1. Direct Idle-Cycle Skipping (0.00% Engine Jump Drift):", fontsize=5.75, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.0, 50.0, "• Ampere (SM86):  78.5% of SM cycles have 0 instructions issued\n• Blackwell (SM120):  80.7% of SM cycles have 0 instructions issued\n• GPUsim jumps straight across DRAM, L2, Tensor & barrier waits!", fontsize=5.3, color=INK, va="center")

    rbox(ax, 82.8, 13.0, 72.0, 22.0, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=1.2)
    ax.text(85.0, 31.2, "2. Compact Rust Engine + Offline Coalesced Traces:", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.0, 21.8, "• Speedup factorizes into 4.4x algorithmic event jumping x 4.8x\n  cache-friendly Rust data layout (59 MB RAM vs. 588 MB C++!)\n• Immediate payoff on the very 1st DSE config (N_break = 1)", fontsize=5.25, color=INK, va="center")
    pill(ax, 118.8, 5.5, 72.0, 5.2, "625-workload sweep: 9.3 min (1 thread) -> 102 sec (12-thread PDES)", fc=NAVY, tc="#FFFFFF", fontsize=5.4)
    return save_single_fig(fig, "fig_gpu_24_eval2_speedup")


# =============================================================================
# 25. fig_gpu_25_eval3_accuracy (Page 57 — Lean Eval 3/3)
# =============================================================================
def _build_gpu_25():
    fig, ax = new_canvas()
    # Left: Hardware Nsight Compute (NCU) Counter Validation
    rbox(ax, 1.5, 1.5, 77.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 75.5, 6.4, "SILICON NCU", "Dynamic Hardware Counter & IPC Fidelity", NAVY, SOFT_BLUE, fontsize=6.0, badge_w=19.0)

    counters = [
        ("Global LD/ST Insts & Sectors", "0.00%", "0.00%", "Exact coalescing"),
        ("Unified L1 Hit Rate", "0.00%", "1.70%", ".EF + 4b MSHR"),
        ("Global L1 Misses -> L2", "0.00%", "0.19%", "0 sibling waste"),
        ("Shared Mem Bank Conflicts", "0.00%*", "2.18%", "8-lane phases"),
        ("Blackwell TMA Sectors", "N/A", "0.32%", "128b descriptor"),
        ("L2 Lookups & Write-Val", "0.00%", "6.82%", "0-RFO writes"),
        ("Active / Elapsed IPC", "7.3% P50", "6.2% P50", "9.2/9.9% Mean"),
    ]
    rbox(ax, 3.8, 59.2, 73.0, 5.0, fc=NAVY, ec="none", r=0.7)
    ax.text(19.5, 61.7, "Hardware NCU Counter", ha="center", va="center", fontsize=4.95, fontweight="bold", color="#FFFFFF")
    ax.text(43.0, 61.7, "SM86", ha="center", va="center", fontsize=4.95, fontweight="bold", color="#FFFFFF")
    ax.text(53.5, 61.7, "SM120", ha="center", va="center", fontsize=4.95, fontweight="bold", color="#FFFFFF")
    ax.text(67.5, 61.7, "Key Rule", ha="center", va="center", fontsize=4.95, fontweight="bold", color="#FFFFFF")
    for idx, (cn, e86, e120, note) in enumerate(counters):
        ry = 53.0 - idx * 6.0
        rbox(ax, 3.8, ry, 73.0, 5.4, fc=("#FFFFFF" if idx % 2 == 0 else SOFT_TEAL), ec=BORDER, lw=0.45, r=0.5)
        ax.text(5.0, ry + 2.7, cn, fontsize=4.8, fontweight="bold", color=INK, va="center")
        ax.text(43.0, ry + 2.7, e86, ha="center", fontsize=4.85, fontweight="bold", color=DARK_TEAL, va="center")
        ax.text(53.5, ry + 2.7, e120, ha="center", fontsize=4.85, fontweight="bold", color=DARK_TEAL, va="center")
        ax.text(59.5, ry + 2.7, note, fontsize=4.6, color=SLATE, va="center")
    pill(ax, 40.3, 5.2, 73.0, 4.8, "8/12 Ampere & 10/12 Blackwell counters achieve 0.00% median error!", fc=NAVY, tc="#FFFFFF", fontsize=5.4)

    # Right: Online Sectored MRC Accuracy & Mechanism Ablation Highlights
    rbox(ax, 81.2, 1.5, 76.1, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 82.2, 66.2, 74.1, 6.4, "ONLINE MRC", "38x-44x Lower MRC Error at <2.1% Cost", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=18.5)

    ax_m = mm_axes(fig, 95.5, 38.5, 57.5, 23.5)
    models = ["Whole-128B", "Flat-32B", "Warp-Tick\n(dt = 1)", "GPUsim\nVolume HOTL"]
    errs = [19.56, 15.65, 18.17, 0.41]
    mcols = [CRIMSON, AMBER, "#E11D48", TEAL]
    mx = np.arange(len(models))
    ax_m.bar(mx, errs, width=0.52, color=mcols)
    ax_m.set_ylim(0, 24.5)
    ax_m.set_xticks(mx)
    ax_m.set_xticklabels(models, fontsize=5.1, fontweight="bold")
    ax_m.set_ylabel("Sector MRC MAE (pp)", fontsize=5.2, fontweight="bold")
    for xi, ev, c in zip(mx, errs, mcols):
        ax_m.text(xi, ev + 0.8, f"{ev:.2f} pp", ha="center", fontsize=5.1, fontweight="bold", color=(DARK_TEAL if c == TEAL else c))

    rbox(ax, 83.2, 12.2, 72.1, 19.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(85.2, 27.6, "Ablation Proof (Why Every GPU Cache Rule Matters):", fontsize=5.65, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.2, 19.2, "• Drop L2 Write-Validate:  84.2% err   • Drop .EF policy:  60.7% err\n• Drop 4-bit Sector MSHR:  44.5% err   • Drop Coalescer:  57.9% err", fontsize=5.15, color=INK, va="center")
    pill(ax, 119.25, 5.2, 72.1, 4.8, "0.41-0.44 pp 32B sector MAE (<2.1% overhead vs. 15x tree slowdown)", fc=TEAL, tc="#FFFFFF", fontsize=5.35)
    return save_single_fig(fig, "fig_gpu_25_eval3_accuracy")


# =============================================================================
# 26. fig_gpu_26_limits_bridge (Page 58 — Scope & Bridge to Part II)
# =============================================================================
def _build_gpu_26():
    fig, ax = new_canvas()
    rbox(ax, 1.5, 19.5, 155.8, 54.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 153.8, 6.4, "PART I LIMITS", "Candid Scope Boundaries of GPUsim", ORANGE, WARM_BG, fontsize=6.2, badge_w=20.0)

    lims = [
        (4.0, 49.0, CRIMSON, SOFT_RED, "1. Heavy Async Overlap",
         "• FlashInfer & CUTLASS overlap\n  TMA copies with Tensor Cores\n• Fewer all-idle SM cycles narrows\n  speedup (59.7x -> 10.2x) and\n  lifts mean IPC error to ~15%"),
        (55.0, 49.0, ORANGE, WARM_BG, "2. Cluster DSMEM & New ISA",
         "• Datacenter SM90/SM100 cluster\n  shared memory (~30c) needs a\n  2-tier lookahead horizon\n• Brand-new unbuilt opcodes need\n  an early compiler/ISA frontend"),
        (106.0, 49.0, NAVY, SOFT_BLUE, "3. Trace & Clock Discipline",
         "• Requires unstripped SASS binaries\n  and locked GPU core clocks\n  (preventing DVFS boost drift)\n• Online HOTL sizes hardware L1/L2,\n  not software Shared Memory"),
    ]
    for lx, lw_c, col, bg, hdr, bdy in lims:
        rbox(ax, lx, 21.8, lw_c, 42.2, fc="#FFFFFF", ec=col, lw=0.8, r=1.3)
        rbox(ax, lx, 57.5, lw_c, 6.5, fc=bg, ec="none", r=1.1)
        ax.text(lx + lw_c / 2.0, 60.75, hdr, ha="center", va="center", fontsize=5.8, fontweight="bold", color=(DARK_RED if col == CRIMSON else (DARK_ORG if col == ORANGE else NAVY)))
        ax.text(lx + 2.4, 39.0, bdy, fontsize=5.35, color=INK, va="center")

    # Explicit Causal Bridge to Part II (Tab-RD)
    rbox(ax, 1.5, 1.5, 155.8, 15.5, fc=SOFT_BLUE, ec=NAVY, lw=1.0, r=1.5)
    pill(ax, 22.0, 9.25, 36.0, 9.5, "CAUSAL BRIDGE\nTO PART II (CH. 4)", fc=NAVY, tc="#FFFFFF", fontsize=5.8)
    ax.text(43.0, 11.8, "In Part I, we could instrument open CUDA binaries directly on local GPUs.", fontsize=6.0, fontweight="bold", color=NAVY, va="center")
    ax.text(43.0, 6.4, "What happens when strict corporate IP rules FORBID sharing binaries or raw memory traces at all?  ->  Tab-RD!", fontsize=5.85, fontweight="bold", color=DARK_ORG, va="center")
    return save_single_fig(fig, "fig_gpu_26_limits_bridge")


def main() -> None:
    built: list[Path] = []
    built.append(_build_gpu_12())
    built += save_stepwise_fig(_draw_gpu_13, "fig_gpu_13_pitfall1_mshr", 2)
    built += save_stepwise_fig(_draw_gpu_14, "fig_gpu_14_pitfall2_ef", 2)
    built += save_stepwise_fig(_draw_gpu_15, "fig_gpu_15_pitfall3_wv", 2)
    built += save_stepwise_fig(_draw_gpu_16, "fig_gpu_16_pitfall4_spill_tma", 2)
    built.append(_build_gpu_17())
    built += save_stepwise_fig(_draw_gpu_18, "fig_gpu_18_hotl_primer", 2)
    built += save_stepwise_fig(_draw_gpu_19, "fig_gpu_19_coupled_law", 2)
    built += save_stepwise_fig(_draw_gpu_20, "fig_gpu_20_volume_5int", 2)
    built += save_stepwise_fig(_draw_gpu_21, "fig_gpu_21_trace6", 3)
    built.append(_build_gpu_22())
    built.append(_build_gpu_23())
    built.append(_build_gpu_24())
    built.append(_build_gpu_25())
    built.append(_build_gpu_26())
    print(f"[Sec 2B OK] Generated {len(built)} vector PDFs in {MAIN_FIG_DIR}")


if __name__ == "__main__":
    main()
