#!/usr/bin/env python3
"""
Build all 25 vector PDFs for Section 4 (Part III · Chapter 5: VitaBeta, Pages 85..109)
in `final_defense/figures/main/` with `Focus + Dim + Hide` progressive cloning
and 0 Type 3 bitmap fonts.
"""

from __future__ import annotations

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common_canvas import (  # noqa: E402
    AMBER, BLUE, BORDER, CRIMSON, DARK_ORG, DARK_RED, DARK_TEAL, DEEP_NAVY,
    FINAL_ROOT, H_MM, INK, LIGHT_BG, MAIN_FIG_DIR, MED_BLUE, MUTED, NAVY,
    ORANGE, PALE_BLUE, PALE_RED, PALE_TEAL, PURPLE, SLATE, SOFT_AMBER,
    SOFT_BLUE, SOFT_PURP, SOFT_RED, SOFT_SLATE, SOFT_TEAL, TEAL, W_MM, WARM_BG,
    arrow, banner, clone_pdf_focus_steps, dim_zone, focus_zone, mm_axes,
    new_canvas, pill, rbox, save_single_fig, save_stepwise_fig,
    apply_focus_dim_hide_overlay,
)

VB_FIG_DIR = FINAL_ROOT.parent / "vitabeta_opening" / "figures"


def _wrap_full_vb(src_name: str, dst_stem: str) -> Path:
    res = clone_pdf_focus_steps(
        VB_FIG_DIR / src_name,
        dst_stem,
        zones=[(0.2, 0.2, W_MM - 0.4, H_MM - 0.4)],
        highlight_last=False,
    )
    return res[0]


# =============================================================================
# 1. fig_vb_01_bridge_sampling (2 steps: GPU vs CPU Loops -> SimPoint 5h Wall)
# =============================================================================
def _draw_vb_01(step: int):
    fig, ax = new_canvas()
    # Left zone: Why CPUs Can Prune Loops Unlike GPUs
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "BRIDGE", "Why CPUs Can Prune Loops (Unlike GPUs)", NAVY, SOFT_BLUE, fontsize=5.85, badge_w=13.5)

    # Top card: Part I GPU Lockstep Barrier
    rbox(ax, 4.0, 36.2, 71.5, 27.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.3)
    ax.text(6.5, 59.8, "Part I (GPU SM): 48 Warps Share L1 & Barriers", fontsize=5.75, fontweight="bold", color=DARK_RED, va="center")
    for i, wlbl in enumerate(["Warp 0", "Warp 1", "Warp 2"]):
        wy = 52.5 - i * 5.2
        ax.text(6.8, wy, wlbl, fontsize=5.1, fontweight="bold", color=INK, va="center")
        rbox(ax, 18.0, wy - 1.8, (24.0 if i != 1 else 36.0), 3.6, fc=(CRIMSON if i != 1 else BLUE), ec="none", r=0.6)
        if i != 1:
            ax.text(44.0, wy, "Skipped?", fontsize=4.8, fontweight="bold", color=DARK_RED, va="center")
    ax.plot([56.0, 56.0], [39.2, 55.8], color=CRIMSON, lw=1.6)
    ax.text(65.2, 49.2, "BAR.SYNC\nDeadlocks!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_RED)
    ax.text(6.5, 38.0, "-> Dropping warps breaks shared L1 MSHRs & barriers", fontsize=5.0, color=INK, va="center")

    # Bottom card: Part III CPU Core Private Loop
    rbox(ax, 4.0, 4.2, 71.5, 29.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.3)
    ax.text(6.5, 30.2, "Part III (CPU Core): Sequential Stream + Private Caches", fontsize=5.7, fontweight="bold", color=DARK_TEAL, va="center")
    iters = [("Iter 1..10", TEAL, "Warmup"), ("Iter 11..990", SLATE, "Skip Steady Loop!"), ("Phase Shift", ORANGE, "Keep!")]
    ix = 6.2
    for lbl, col, sub in iters:
        iw = 18.6 if col != SLATE else 24.8
        rbox(ax, ix, 17.5, iw, 9.2, fc=("#FFFFFF" if col != SLATE else SOFT_SLATE), ec=col, lw=0.85, ls=("--" if col == SLATE else "-"), r=0.9)
        ax.text(ix + iw / 2.0, 23.6, lbl, ha="center", va="center", fontsize=5.0, fontweight="bold", color=col)
        ax.text(ix + iw / 2.0, 19.8, sub, ha="center", va="center", fontsize=4.8, fontweight="bold", color=INK)
        ix += iw + 1.8
    ax.text(6.5, 11.2, "• Single thread owns private L1/L2 without warp barriers", fontsize=5.15, color=INK, va="center")
    ax.text(6.5, 6.8, "• If hardware is already warm, steady iterations add 0 new info!", fontsize=5.15, fontweight="bold", color=DARK_TEAL, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 76.5, 71.2, NAVY)
        return fig

    dim_zone(ax, 1.5, 2.0, 76.5, 71.2)

    # Right zone: SimPoint & LoopPoint Still Cost ~5 Hours per Slice
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "BOTTLENECK", "Sampled 500M Slices Still Cost ~5 Hours", ORANGE, WARM_BG, fontsize=5.85, badge_w=17.5)

    # Full program -> SimPoint -> Intra-slice gap
    rbox(ax, 83.2, 43.0, 71.5, 20.2, fc="#FFFFFF", ec=NAVY, lw=0.75, r=1.2)
    ax.text(85.5, 59.5, "1. Region Sampling (SimPoint / LoopPoint):", fontsize=5.65, fontweight="bold", color=NAVY, va="center")
    rbox(ax, 85.5, 51.0, 66.8, 5.2, fc=SOFT_SLATE, ec=BORDER, lw=0.6, r=0.7)
    for sx in [92.0, 108.0, 125.0, 141.0]:
        rbox(ax, sx, 51.0, 5.5, 5.2, fc=ORANGE, ec=DARK_ORG, lw=0.7, r=0.5)
    ax.text(118.9, 46.5, "Full Program (>100B insts) -> Picks k slices of 400M-500M insts", ha="center", va="center", fontsize=5.1, color=INK)

    arrow(ax, 119.0, 42.5, 119.0, 38.0, color=ORANGE, lw=1.15)

    rbox(ax, 83.2, 18.2, 71.5, 19.2, fc=WARM_BG, ec=ORANGE, lw=0.85, r=1.2)
    ax.text(85.5, 33.8, "2. Remaining Bottleneck Inside Every 500M Slice:", fontsize=5.65, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.5, 28.0, "• 500M insts on OoO Core + DDR5 = ~5.0 hours / slice", fontsize=5.3, fontweight="bold", color=DARK_RED, va="center")
    ax.text(85.5, 22.8, "• 126 slices x 4 prefetcher/cache configs = 2,520 CPU-hours!", fontsize=5.25, color=INK, va="center")

    rbox(ax, 83.2, 4.2, 71.5, 11.8, fc=SOFT_TEAL, ec=TEAL, lw=0.9, r=1.2)
    ax.text(118.95, 10.1, "VitaBeta Goal: Prune redundant loops INSIDE each 500M slice\n(500M -> 50M-125M) for unmodified ChampSim & gem5!", ha="center", va="center", fontsize=5.35, fontweight="bold", color=DARK_TEAL)

    focus_zone(ax, 80.8, 2.0, 76.5, 71.2, ORANGE)
    return fig


# =============================================================================
# 3. fig_vb_03_warm_physics (2 steps: Warm Loop State vs <20% Phase Shifts)
# =============================================================================
def _draw_vb_03(step: int):
    fig, ax = new_canvas()
    # Left zone: Steady Loop Iterations (>80%)
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "STEADY >80%", "Warm Inner Loops Leave State Unchanged", TEAL, SOFT_TEAL, fontsize=5.8, badge_w=17.5)

    ax.text(39.75, 61.2, "Iter #10 vs. Iter #1,000 touch the EXACT same working set:", ha="center", va="center", fontsize=5.35, fontweight="bold", color=INK)

    structures = [
        (45.5, "1. L1 / L2 / LLC Cache Tags", "64B cache lines stay resident (MRU refreshed)", "Hit ratio flat; 0 line evictions", TEAL, SOFT_TEAL),
        (26.5, "2. TLB (Page-Address Lookup Cache)", "Caches Virtual -> Physical 4 KB page numbers", "100% TLB hits; 0 page-table walks", BLUE, SOFT_BLUE),
        (7.5,  "3. Hardware Prefetcher (Stride Predictor)", "Tracks repeating memory steps (e.g., +64B)", "Locked onto stride; 0 table updates", NAVY, SOFT_SLATE),
    ]
    for sy, hdr, gloss, obs, col, bg in structures:
        rbox(ax, 4.0, sy, 71.5, 14.2, fc="#FFFFFF", ec=col, lw=0.8, r=1.2)
        rbox(ax, 4.0, sy + 9.2, 71.5, 5.0, fc=bg, ec="none", r=1.0)
        ax.text(6.2, sy + 11.7, hdr, fontsize=5.45, fontweight="bold", color=(DARK_TEAL if col == TEAL else col), va="center")
        ax.text(6.2, sy + 6.2, f"Gloss: {gloss}", fontsize=5.05, color=SLATE, va="center")
        ax.text(6.2, sy + 2.4, f"State: {obs}", fontsize=5.15, fontweight="bold", color=DARK_TEAL, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 76.5, 71.2, TEAL)
        return fig

    dim_zone(ax, 1.5, 2.0, 76.5, 71.2)

    # Right zone: Brief Phase Transitions (<20%)
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "SHIFTS <20%", "Brief Transitions Drive All State Refills", ORANGE, WARM_BG, fontsize=5.8, badge_w=17.0)

    ax.text(119.05, 61.2, "Program jumps to a new array, graph frontier, or code call:", ha="center", va="center", fontsize=5.35, fontweight="bold", color=DARK_ORG)

    shifts = [
        (45.5, "1. Cache Working-Set Turnover", "New 64B blocks evict old L1/L2/LLC ways", "Spikes miss rate & DDR5 queue stalls", CRIMSON, SOFT_RED),
        (26.5, "2. TLB Misses & Page-Table Walks", "Unseen 4 KB pages miss TLB lookup cache", "Triggers 4-level OS page walks (~80c)", ORANGE, WARM_BG),
        (7.5,  "3. Prefetcher Confidence Reset", "Old +64B stride fails on new pointer/stride", "Drops confidence & retrains stride table", PURPLE, SOFT_PURP),
    ]
    for sy, hdr, desc, eff, col, bg in shifts:
        rbox(ax, 83.2, sy, 71.5, 14.2, fc="#FFFFFF", ec=col, lw=0.8, r=1.2)
        rbox(ax, 83.2, sy + 9.2, 71.5, 5.0, fc=bg, ec="none", r=1.0)
        ax.text(85.4, sy + 11.7, hdr, fontsize=5.45, fontweight="bold", color=(DARK_RED if col == CRIMSON else (DARK_ORG if col == ORANGE else col)), va="center")
        ax.text(85.4, sy + 6.2, desc, fontsize=5.05, color=INK, va="center")
        ax.text(85.4, sy + 2.4, f"Impact: {eff}", fontsize=5.15, fontweight="bold", color=DARK_RED, va="center")

    focus_zone(ax, 80.8, 2.0, 76.5, 71.2, ORANGE)
    return fig


# =============================================================================
# 4. fig_vb_04_naive_pitfalls (2 steps: <1.08x Filtering vs 26.4% Cold Cuts)
# =============================================================================
def _draw_vb_04(step: int):
    fig, ax = new_canvas()
    # Left zone: Naive Attempt 1 — Instruction Filtering (<1.08x)
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "PITFALL 1", "Dropping Individual Loads Stalls < 1.08x", CRIMSON, SOFT_RED, fontsize=5.85, badge_w=15.0)

    rbox(ax, 4.0, 36.5, 71.5, 26.8, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.2)
    ax.text(6.5, 59.5, "Instruction Mix Inside a 500M CPU Slice:", fontsize=5.6, fontweight="bold", color=NAVY, va="center")
    # Stacked horizontal bar
    rbox(ax, 6.5, 49.0, 61.5, 6.8, fc=SLATE, ec="none", r=0.8)
    rbox(ax, 62.5, 49.0, 5.5, 6.8, fc=CRIMSON, ec="none", r=0.8)
    ax.text(34.5, 52.4, "92.6% Kept: ALU, Branches, Index Math & Hits", ha="center", va="center", fontsize=5.1, fontweight="bold", color="#FFFFFF")
    ax.text(39.75, 44.5, "Only ~7.4% isolated redundant loads dropped!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_RED)
    ax.text(39.75, 39.5, r"Amdahl Ceiling: $1 / (1 - 0.074) = \mathbf{1.08\times}$ max speedup", ha="center", va="center", fontsize=5.3, color=INK)

    rbox(ax, 4.0, 4.5, 71.5, 29.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.5, 29.8, "Empirical Preliminary Study (ChampSim):", fontsize=5.6, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.5, 23.8, "• Every remaining ALU & branch instruction still:", fontsize=5.2, color=INK, va="center")
    ax.text(9.0, 18.8, "1. Fetches & decodes through 8-wide front-end", fontsize=5.1, color=SLATE, va="center")
    ax.text(9.0, 14.2, "2. Allocates physical registers & ROB slots", fontsize=5.1, color=SLATE, va="center")
    ax.text(6.5, 8.2, "Result: < 1.08x speedup + breaks register dependencies!", fontsize=5.25, fontweight="bold", color=DARK_RED, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 76.5, 71.2, CRIMSON)
        return fig

    dim_zone(ax, 1.5, 2.0, 76.5, 71.2)

    # Right zone: Naive Attempt 2 — Disconnected 1M Cuts (26.4% Error)
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "PITFALL 2", "Disconnected 1M Cuts Wipe Warm LLC (26.4% Err)", CRIMSON, SOFT_RED, fontsize=5.65, badge_w=15.0)

    rbox(ax, 83.2, 36.5, 71.5, 26.8, fc="#FFFFFF", ec=CRIMSON, lw=0.75, r=1.2)
    ax.text(85.5, 59.5, "Re-SimPoint (32 Disconnected 1M Snippets at 10x):", fontsize=5.55, fontweight="bold", color=NAVY, va="center")
    for i, sx in enumerate([86.0, 103.5, 121.0, 138.5]):
        rbox(ax, sx, 49.0, 13.0, 6.8, fc=SOFT_RED, ec=CRIMSON, lw=0.75, r=0.7)
        ax.text(sx + 6.5, 52.4, f"1M #{i+1}", ha="center", va="center", fontsize=4.9, fontweight="bold", color=DARK_RED)
        if i < 3:
            ax.text(sx + 15.2, 52.4, "X", ha="center", va="center", fontsize=6.0, fontweight="bold", color=CRIMSON)
    ax.text(118.95, 44.2, "2 MB LLC holds 32,768 lines (64B), but 1M insts touch ~3,800!", ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_RED)
    ax.text(118.95, 39.2, "-> >88% of 2 MB LLC ways & prefetchers reset COLD 32 times", ha="center", va="center", fontsize=5.1, color=INK)

    # Bar comparison: Cold Re-SimPoint vs Requirement
    ax_b = mm_axes(fig, 92.0, 9.5, 58.0, 21.5)
    vals = [26.4, 15.8, 5.47]
    lbls = ["Re-SimPoint\n(Cold 1M, 10x)", "Uniform Stride\nSnippets (10x)", "VitaBeta\n(Ordered, 10x)"]
    cols = [CRIMSON, ORANGE, TEAL]
    bars = ax_b.bar(np.arange(3), vals, width=0.52, color=cols, edgecolor="none")
    ax_b.set_xticks(np.arange(3))
    ax_b.set_xticklabels(lbls, fontsize=5.0, fontweight="bold")
    ax_b.set_ylabel("IPC Error (%)", fontsize=5.4, fontweight="bold", color=NAVY)
    ax_b.set_ylim(0, 32)
    ax_b.grid(axis="y", linestyle=":", alpha=0.45)
    for b, v in zip(bars, vals):
        ax_b.text(b.get_x() + b.get_width() / 2.0, v + 0.9, f"{v:.1f}%" if v > 10 else f"{v:.2f}%",
                  ha="center", va="bottom", fontsize=5.3, fontweight="bold", color=INK)

    focus_zone(ax, 80.8, 2.0, 76.5, 71.2, CRIMSON)
    return fig


# =============================================================================
# 5. fig_vb_05_ordered_windows (2 steps: Ordered Windows -> Warm Carryover)
# =============================================================================
def _draw_vb_05(step: int):
    fig, ax = new_canvas()
    # Top zone: Chronological Transition Windows
    rbox(ax, 1.5, 39.0, 155.8, 34.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.6, 153.8, 6.4, "CORE INSIGHT 1", "Keep Contiguous Transition Windows in Chronological Program Order", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=20.5)

    # Full 500M timeline -> Pruned contiguous windows
    ax.text(5.0, 59.2, "Original 500M Slice:", fontsize=5.4, fontweight="bold", color=NAVY, va="center")
    rbox(ax, 34.0, 56.2, 119.0, 6.0, fc=SOFT_SLATE, ec=BORDER, lw=0.65, r=0.8)
    w_specs = [(34.0, 11.0, "W1: Warmup"), (72.0, 10.0, "W2: Shift 1"), (114.0, 12.0, "W3: Shift 2")]
    for wx, ww, wlbl in w_specs:
        rbox(ax, wx, 56.2, ww, 6.0, fc=TEAL, ec=DARK_TEAL, lw=0.8, r=0.6)
    ax.text(58.5, 59.2, "Skip 60M steady loop", ha="center", va="center", fontsize=4.9, color=SLATE)
    ax.text(98.0, 59.2, "Skip 80M steady loop", ha="center", va="center", fontsize=4.9, color=SLATE)

    ax.text(5.0, 45.8, "Pruned Trace (50M):", fontsize=5.4, fontweight="bold", color=DARK_TEAL, va="center")
    px = 34.0
    for (wx, ww, wlbl) in w_specs:
        arrow(ax, wx + ww / 2.0, 55.8, px + 15.0, 49.2, color=TEAL, lw=0.95)
        rbox(ax, px, 42.2, 30.0, 6.8, fc=SOFT_TEAL, ec=TEAL, lw=0.9, r=0.8)
        ax.text(px + 15.0, 45.6, wlbl, ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL)
        px += 31.2
    ax.text(131.5, 45.6, "-> 10x Shorter Trace!\n   (0 cycles spent on loops)", fontsize=5.2, fontweight="bold", color=DARK_TEAL, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 39.0, 155.8, 34.2, TEAL)
        return fig

    dim_zone(ax, 1.5, 39.0, 155.8, 34.2)

    # Bottom zone: Warm Hardware State Carries Seamlessly Across Boundary
    rbox(ax, 1.5, 2.0, 155.8, 34.8, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 29.2, 153.8, 6.4, "CORE INSIGHT 2", "Warm Cache, TLB & Prefetcher State Flows Directly From W1 Into W2", NAVY, SOFT_BLUE, fontsize=5.95, badge_w=20.5)

    rbox(ax, 5.0, 5.0, 44.0, 21.5, fc="#FFFFFF", ec=TEAL, lw=0.85, r=1.2)
    ax.text(27.0, 22.8, "End of Window W1", ha="center", va="center", fontsize=5.6, fontweight="bold", color=DARK_TEAL)
    ax.text(7.5, 16.5, "• 2 MB LLC: Warm working set A\n• TLB: Active 4 KB page entries\n• Prefetcher: Locked +64B stride", fontsize=5.1, color=INK, va="center")
    ax.text(27.0, 8.0, "(Exact state Iter #1,000 would leave!)", ha="center", va="center", fontsize=4.95, fontweight="bold", color=TEAL)

    arrow(ax, 50.0, 15.8, 63.5, 15.8, color=ORANGE, lw=1.4)
    pill(ax, 56.75, 21.2, 14.5, 5.0, "0 Resets!", fc=ORANGE, tc="#FFFFFF", fontsize=5.1)

    rbox(ax, 64.5, 5.0, 46.0, 21.5, fc="#FFFFFF", ec=NAVY, lw=0.85, r=1.2)
    ax.text(87.5, 22.8, "Start of Window W2", ha="center", va="center", fontsize=5.6, fontweight="bold", color=NAVY)
    ax.text(67.0, 16.5, "• Enters Phase Shift 1 against\n  already-warm Set A in LLC\n• True evictions & misses replay!", fontsize=5.1, color=INK, va="center")
    ax.text(87.5, 8.0, "Zero cold-start error!", ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 113.5, 5.0, 41.0, 21.5, fc=SOFT_TEAL, ec=TEAL, lw=0.9, r=1.2)
    ax.text(134.0, 22.2, "Simulator Portability", ha="center", va="center", fontsize=5.55, fontweight="bold", color=DARK_TEAL)
    ax.text(134.0, 13.0, "Standard instruction file:\n• 0 ChampSim code edits\n• 0 gem5 checkpoint hacks\n• Sweeps unseen caches!", ha="center", va="center", fontsize=5.1, fontweight="bold", color=INK)

    focus_zone(ax, 1.5, 2.0, 155.8, 34.8, NAVY)
    return fig


# =============================================================================
# 7. fig_vb_07_rob_primer (2 steps: OoO ROB Exit Door -> Integer 200c + 4c + 4c)
# =============================================================================
def _draw_vb_07(step: int):
    fig, ax = new_canvas()
    # Left zone: Out-of-Order Execution vs Strict In-Order ROB Exit
    rbox(ax, 1.5, 2.0, 74.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 72.5, 6.4, "CPU PRIMER 1", "Execute Out-of-Order, Commit In-Order (ROB)", NAVY, SOFT_BLUE, fontsize=5.75, badge_w=17.5)

    rbox(ax, 4.0, 38.0, 69.5, 25.2, fc="#FFFFFF", ec=BLUE, lw=0.8, r=1.2)
    ax.text(6.5, 59.5, "1. Out-of-Order Execution Engine (Fast):", fontsize=5.55, fontweight="bold", color=BLUE, va="center")
    ax.text(6.5, 53.5, "• CPU looks ahead across hundreds of instructions", fontsize=5.1, color=INK, va="center")
    ax.text(6.5, 48.5, "• Ready L1 cache hits execute immediately (4 cycles)", fontsize=5.1, color=DARK_TEAL, fontweight="bold", va="center")
    ax.text(6.5, 43.0, "  even while an older load waits 200 cycles on DRAM!", fontsize=5.1, color=INK, va="center")

    arrow(ax, 38.75, 37.5, 38.75, 33.0, color=NAVY, lw=1.15)

    rbox(ax, 4.0, 4.5, 69.5, 27.8, fc=WARM_BG, ec=ORANGE, lw=0.85, r=1.2)
    ax.text(6.5, 28.5, "2. Reorder Buffer (ROB) = Strict In-Order Exit Door:", fontsize=5.5, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(6.5, 22.8, "• Why? For exact crash/branch recovery, instructions", fontsize=5.1, color=INK, va="center")
    ax.text(6.5, 18.2, "  MUST graduate ('commit') in original program order.", fontsize=5.1, fontweight="bold", color=NAVY, va="center")
    # Mini ROB queue visual
    rbox(ax, 6.5, 7.0, 21.0, 8.2, fc=CRIMSON, ec=DARK_RED, lw=0.8, r=0.8)
    ax.text(17.0, 11.1, "Inst #1 (Head)\nStalled 200c!", ha="center", va="center", fontsize=4.85, fontweight="bold", color="#FFFFFF")
    rbox(ax, 29.0, 7.0, 19.5, 8.2, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=0.8)
    ax.text(38.75, 11.1, "Inst #2 (Done)\nBlocked!", ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_TEAL)
    rbox(ax, 50.0, 7.0, 19.5, 8.2, fc=SOFT_TEAL, ec=TEAL, lw=0.8, r=0.8)
    ax.text(59.75, 11.1, "Inst #3 (Done)\nBlocked!", ha="center", va="center", fontsize=4.85, fontweight="bold", color=DARK_TEAL)

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 74.5, 71.2, NAVY)
        return fig

    dim_zone(ax, 1.5, 2.0, 74.5, 71.2)

    # Right zone: Concrete 3-Instruction Integer Toy Timeline
    rbox(ax, 78.8, 2.0, 78.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 79.8, 65.5, 76.5, 6.4, "CPU PRIMER 2", "Toy Example: 200c Miss Hides Two 4c Hits", CRIMSON, SOFT_RED, fontsize=5.8, badge_w=17.5)

    rbox(ax, 81.2, 23.0, 73.8, 40.2, fc="#FFFFFF", ec=SLATE, lw=0.75, r=1.2)
    ax.text(83.5, 59.8, "Cycle Timeline (Cycles 0 -> 200):", fontsize=5.55, fontweight="bold", color=NAVY, va="center")

    # Cycle ruler
    ax.plot([98.0, 150.0], [54.5, 54.5], color=SLATE, lw=0.8)
    for tx, tlbl in [(98.0, "0c"), (104.0, "4c"), (110.0, "6c"), (150.0, "200c")]:
        ax.plot([tx, tx], [53.6, 55.4], color=SLATE, lw=0.8)
        ax.text(tx, 56.6, tlbl, ha="center", va="center", fontsize=4.8, fontweight="bold", color=SLATE)

    # Inst 1: 200c DRAM miss
    ax.text(83.2, 48.2, "Inst #1\n(DRAM)", fontsize=5.0, fontweight="bold", color=DARK_RED, va="center")
    rbox(ax, 98.0, 45.8, 52.0, 4.8, fc=CRIMSON, ec="none", r=0.6)
    ax.text(124.0, 48.2, "200-cycle Off-Chip DRAM Miss", ha="center", va="center", fontsize=4.9, fontweight="bold", color="#FFFFFF")

    # Inst 2: 4c L1 hit + 195c wait
    ax.text(83.2, 39.5, "Inst #2\n(L1 Hit)", fontsize=5.0, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 99.0, 37.1, 5.0, 4.8, fc=TEAL, ec="none", r=0.5)
    rbox(ax, 104.0, 37.1, 46.0, 4.8, fc=SOFT_SLATE, ec=BORDER, lw=0.6, ls="--", r=0.5)
    ax.text(127.0, 39.5, "Done in 4c -> Waits 195c at ROB door", ha="center", va="center", fontsize=4.75, color=SLATE)

    # Inst 3: 4c L1 hit + 194c wait
    ax.text(83.2, 30.8, "Inst #3\n(L1 Hit)", fontsize=5.0, fontweight="bold", color=DARK_TEAL, va="center")
    rbox(ax, 100.0, 28.4, 5.5, 4.8, fc=TEAL, ec="none", r=0.5)
    rbox(ax, 105.5, 28.4, 44.5, 4.8, fc=SOFT_SLATE, ec=BORDER, lw=0.6, ls="--", r=0.5)
    ax.text(127.8, 30.8, "Done in 4c -> Waits 194c at ROB door", ha="center", va="center", fontsize=4.75, color=SLATE)

    ax.plot([150.0, 150.0], [26.0, 53.0], color=CRIMSON, lw=1.4, ls=":")
    ax.text(118.0, 25.0, "At t = 200c: All 3 exit ROB together in 1 burst!", ha="center", va="center", fontsize=5.15, fontweight="bold", color=DARK_RED)

    rbox(ax, 81.2, 4.2, 73.8, 16.8, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.2)
    ax.text(83.5, 17.2, "The Commit-Blurring Problem:", fontsize=5.55, fontweight="bold", color=DARK_RED, va="center")
    ax.text(83.5, 12.0, "• Profiler only observes: 3 insts / 200c = 0.015 IPC burst", fontsize=5.15, fontweight="bold", color=INK, va="center")
    ax.text(83.5, 7.0, "• True stall (Inst #1) and fast hits (#2, #3) look identical!", fontsize=5.15, color=DARK_RED, va="center")

    focus_zone(ax, 78.8, 2.0, 78.5, 71.2, CRIMSON)
    return fig


# =============================================================================
# 8. fig_vb_08_stage12_unblur (2 steps: Stage 1 64B RD -> Stage 2 Neural & TV)
# =============================================================================
def _draw_vb_08(step: int):
    fig, ax = new_canvas()
    # Left zone: Stage 1 — 64B-Line Reuse Distance Unblurs Commit Bursts
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "STAGE 1", "64B-Line Reuse Distance Separates Stalls", TEAL, SOFT_TEAL, fontsize=5.75, badge_w=14.0)

    rbox(ax, 4.0, 32.5, 71.5, 30.8, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(6.5, 59.5, "Attach Architecture-Agnostic 64B-Line Stack RD to Burst:", fontsize=5.4, fontweight="bold", color=NAVY, va="center")

    rows = [
        (51.0, "Inst #1 (Load X)", "0.015 IPC", "RD = inf", "True Cold Miss!", CRIMSON, SOFT_RED),
        (43.0, "Inst #2 (Load Y)", "0.015 IPC", "RD = 2",   "Fast L1 Hit!", TEAL, SOFT_TEAL),
        (35.0, "Inst #3 (Load Z)", "0.015 IPC", "RD = 3",   "Fast L1 Hit!", TEAL, SOFT_TEAL),
    ]
    for ry, ilbl, rate, rdlbl, verd, col, bg in rows:
        rbox(ax, 6.0, ry, 67.5, 6.2, fc=bg, ec=col, lw=0.7, r=0.7)
        ax.text(8.0, ry + 3.1, ilbl, fontsize=5.0, fontweight="bold", color=INK, va="center")
        ax.text(28.0, ry + 3.1, rate, fontsize=4.9, color=SLATE, va="center")
        pill(ax, 46.5, ry + 3.1, 13.5, 4.4, rdlbl, fc=col, tc="#FFFFFF", fontsize=4.9)
        ax.text(55.5, ry + 3.1, verd, fontsize=5.0, fontweight="bold", color=(DARK_RED if col == CRIMSON else DARK_TEAL), va="center")

    rbox(ax, 4.0, 4.5, 71.5, 25.5, fc=SOFT_BLUE, ec=NAVY, lw=0.8, r=1.2)
    ax.text(6.5, 26.2, "12-D Locality Vector + Per-Slice Z-Score:", fontsize=5.5, fontweight="bold", color=NAVY, va="center")
    ax.text(6.5, 20.5, "• Features: 64B-line Data/Inst RD, Load/Store/Branch,", fontsize=5.05, color=INK, va="center")
    ax.text(6.5, 16.0, "  address stride — ZERO hardcoded cache capacities!", fontsize=5.05, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.5, 10.2, r"• Per-slice Z-score ($\mu=0, \sigma=1$) aligns high-IPC compute", fontsize=5.05, color=INK, va="center")
    ax.text(6.5, 6.2, "  and low-IPC graph workloads onto one shared scale.", fontsize=5.05, color=SLATE, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 76.5, 71.2, TEAL)
        return fig

    dim_zone(ax, 1.5, 2.0, 76.5, 71.2)

    # Right zone: Stage 2 — Two Interchangeable Stall-Recovery Modes
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "STAGE 2", "Two Modes: Frozen Neural OR Zero-GPU CPU", BLUE, SOFT_BLUE, fontsize=5.75, badge_w=14.0)

    # Mode A: VitaBeta (Neural)
    rbox(ax, 83.2, 36.2, 71.5, 27.2, fc="#FFFFFF", ec=TEAL, lw=0.85, r=1.2)
    rbox(ax, 83.2, 57.6, 71.5, 5.8, fc=SOFT_TEAL, ec="none", r=1.0)
    ax.text(85.5, 60.5, "Mode 2a: VitaBeta (Neural) — Frozen ImputeFormer", fontsize=5.4, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.5, 52.8, "• Pre-trained once via 15% self-supervised masking +", fontsize=5.05, color=INK, va="center")
    ax.text(85.5, 48.2, "  ROB window-mean consistency loss", fontsize=5.05, color=INK, va="center")
    ax.text(85.5, 43.2, "• 0h target retraining | 0.50h GPU inference / slice", fontsize=5.1, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.5, 38.5, "• 3.70% no-prefetch (4.32% all-config) 4x IPC error", fontsize=5.1, fontweight="bold", color=NAVY, va="center")

    # Mode B: VitaBeta (CPU-Only)
    rbox(ax, 83.2, 4.5, 71.5, 29.2, fc="#FFFFFF", ec=BLUE, lw=0.9, r=1.2)
    rbox(ax, 83.2, 27.9, 71.5, 5.8, fc=SOFT_BLUE, ec="none", r=1.0)
    ax.text(85.5, 30.8, "Mode 2b: VitaBeta (CPU-Only) — 1D Total Variation", fontsize=5.4, fontweight="bold", color=BLUE, va="center")
    ax.text(85.5, 23.2, "• Learning-free exact O(L) Condat taut-string solver:", fontsize=5.05, color=INK, va="center")
    ax.text(85.5, 18.4, r"  $\min_s \frac{1}{2}\|s - \tilde{r}\|_2^2 + \lambda_{\mathrm{TV}}\sum_t |s_t - s_{t-1}|$", fontsize=5.2, fontweight="bold", color=NAVY, va="center")
    ax.text(85.5, 12.5, "• Flattens ROB commit jitter while keeping sharp cliffs!", fontsize=5.05, color=INK, va="center")
    ax.text(85.5, 7.4, "• 0 GPUs, 0 weights | 2.78% IPC & 1.38% miss err (4x)!", fontsize=5.15, fontweight="bold", color=DARK_TEAL, va="center")

    focus_zone(ax, 80.8, 2.0, 76.5, 71.2, BLUE)
    return fig


# =============================================================================
# 9. fig_vb_09_stage3_pelt (2 steps: Constant-Mean False Cuts vs AR(1)-PELT)
# =============================================================================
def _draw_vb_09(step: int):
    fig, ax = new_canvas()
    x = np.linspace(0, 100, 320)
    rng = np.random.default_rng(7)
    # Smooth cache warmup ramp (0..68) + sharp working-set cliff at x=68 + new plateau
    y_clean = np.where(x < 68.0, 0.75 + 1.15 * (1.0 - np.exp(-x / 26.0)), 0.85 + 0.35 * (1.0 - np.exp(-(x - 68.0) / 18.0)))
    y_sig = y_clean + rng.normal(0.0, 0.035, size=x.size)

    # Left zone: Constant-Mean PELT makes 3 false staircase cuts on smooth warmup
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "PROBLEM", "Constant-Mean PELT Chops Smooth Warmup", CRIMSON, SOFT_RED, fontsize=5.8, badge_w=15.0)

    ax_l = mm_axes(fig, 11.5, 26.5, 63.0, 35.0)
    ax_l.plot(x, y_sig, color=SLATE, lw=0.85, alpha=0.75, label="Throughput")
    # Piecewise horizontal stairs (false cuts at 18, 40, plus real cliff 68)
    cuts_bad = [0, 18, 40, 68, 100]
    for c0, c1 in zip(cuts_bad[:-1], cuts_bad[1:]):
        m = (x >= c0) & (x < c1)
        ax_l.plot(x[m], np.full(m.sum(), y_clean[m].mean()), color=CRIMSON, lw=1.6)
    for fc_x in [18, 40]:
        ax_l.axvline(fc_x, color=CRIMSON, ls="--", lw=1.1)
    ax_l.axvline(68, color=TEAL, ls="-", lw=1.2)
    ax_l.text(29, 1.98, "2 False Warmup Cuts!", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_RED,
              bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="none", alpha=0.92))
    ax_l.text(69.5, 0.68, "True Cliff", fontsize=4.9, fontweight="bold", color=DARK_TEAL)
    ax_l.set_ylim(0.55, 2.15)
    ax_l.set_xlabel("Slice Progress (% of 500M Instructions)", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_l.set_ylabel("Normalized IPC", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_l.grid(True, linestyle=":", alpha=0.4)

    rbox(ax, 4.0, 4.2, 71.5, 15.2, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.1)
    ax.text(6.2, 14.5, "• Gradual 2 MB LLC & prefetcher warmup creates a smooth ramp.", fontsize=5.05, color=INK, va="center")
    ax.text(6.2, 8.2, "• Horizontal-mean PELT mistakes slope for 2-3 false cuts (2.87% err)!", fontsize=5.05, fontweight="bold", color=DARK_RED, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 76.5, 71.2, CRIMSON)
        return fig

    # Right zone: Trend-Aware AR(1)-PELT fits smooth warmup in O(L) with 0 false cuts
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "STAGE 3", "Trend-Aware AR(1)-PELT Cuts Only at True Cliffs", TEAL, SOFT_TEAL, fontsize=5.7, badge_w=14.0)

    ax_r = mm_axes(fig, 90.8, 26.5, 63.0, 35.0)
    ax_r.plot(x, y_sig, color=SLATE, lw=0.85, alpha=0.75)
    m1 = x < 68.0
    m2 = x >= 68.0
    p1 = np.poly1d(np.polyfit(x[m1], y_clean[m1], 1))
    p2 = np.poly1d(np.polyfit(x[m2], y_clean[m2], 1))
    ax_r.plot(x[m1], p1(x[m1]), color=TEAL, lw=1.8)
    ax_r.plot(x[m2], p2(x[m2]), color=TEAL, lw=1.8)
    ax_r.axvline(68, color=ORANGE, ls="-", lw=1.5)
    ax_r.text(32, 1.98, "1 Smooth Trend Fit (0 False Cuts!)", ha="center", va="center", fontsize=5.2, fontweight="bold", color=DARK_TEAL,
              bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="none", alpha=0.92))
    ax_r.text(70.0, 1.48, "Exact Phase\nCliff b_1", fontsize=5.0, fontweight="bold", color=DARK_ORG)
    ax_r.set_ylim(0.55, 2.15)
    ax_r.set_xlabel("Slice Progress (% of 500M Instructions)", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_r.set_ylabel("Normalized IPC", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_r.grid(True, linestyle=":", alpha=0.4)

    rbox(ax, 83.2, 4.2, 71.5, 15.2, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.1)
    ax.text(85.4, 14.5, r"• Fits local slope $\alpha + \beta t$ + AR(1) memory via 5 prefix sums in $\mathcal{O}(L)$.", fontsize=5.0, color=INK, va="center")
    ax.text(85.4, 8.2, "• 0 false warmup cuts -> Cuts L1D miss error from 2.87% to 2.18%!", fontsize=5.05, fontweight="bold", color=DARK_TEAL, va="center")

    apply_focus_dim_hide_overlay(fig, [(1.5, 2.0, 76.5, 71.2), (80.8, 2.0, 76.5, 71.2)], active_idx=1, focus_color=TEAL)
    return fig


# =============================================================================
# 10. fig_vb_10_stage4_windows (2 steps: Budget Bisection -> Worked 1M -> 250K)
# =============================================================================
def _draw_vb_10(step: int):
    fig, ax = new_canvas()
    # Left zone: Contrast-Weighted Windows & Monotone Bisection
    rbox(ax, 1.5, 2.0, 75.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 73.5, 6.4, "STAGE 4", "Contrast-Weighted Windows & Bisection", NAVY, SOFT_BLUE, fontsize=5.8, badge_w=14.0)

    rbox(ax, 4.0, 36.2, 70.5, 27.2, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(6.2, 59.5, "1. Symmetric Window Around Each Cliff b:", fontsize=5.45, fontweight="bold", color=NAVY, va="center")
    ax.text(39.25, 52.8, r"$\mathcal{W}_b(\lambda) = [\,b - h_b(\lambda),\; b + h_b(\lambda)\,]$", ha="center", va="center", fontsize=5.8, fontweight="bold", color=DARK_TEAL)
    ax.text(6.2, 45.8, r"• Half-width $h_b(\lambda) = \max(256,\; \lceil \lambda \cdot \omega_b \rceil)$ scales with", fontsize=5.0, color=INK, va="center")
    ax.text(6.2, 40.8, r"  stall jump contrast $\omega_b = |\Delta \bar{s}_b|$ ($\geq 256$-inst pipeline floor).", fontsize=5.0, color=SLATE, va="center")

    rbox(ax, 4.0, 4.5, 70.5, 29.2, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 29.8, "2. Exact Budget Match via Monotone Bisection:", fontsize=5.4, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 23.8, r"• Total kept length $|\bigcup_b \mathcal{W}_b(\lambda)|$ grows monotonically", fontsize=5.05, color=INK, va="center")
    ax.text(6.2, 19.2, r"  with scale $\lambda$ -> Binary search solves $\lambda^*$ in <30 steps!", fontsize=5.05, fontweight="bold", color=NAVY, va="center")
    ax.text(6.2, 13.5, r"• Matches any user pruning target $L_{\mathrm{target}} = L / \rho$", fontsize=5.05, color=INK, va="center")
    ax.text(6.2, 8.5, r"  ($2\times, 4\times, 10\times$) within $\pm 2\%$ with 0 tuning knobs.", fontsize=5.05, fontweight="bold", color=DARK_TEAL, va="center")

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 75.5, 71.2, NAVY)
        return fig

    dim_zone(ax, 1.5, 2.0, 75.5, 71.2)

    # Right zone: Worked 1M -> 250K (4x) Pruning Walkthrough
    rbox(ax, 79.8, 2.0, 77.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 80.8, 65.5, 75.5, 6.4, "WORKED 4x", "1,000K Slice -> 250K Kept Records (4.0x)", TEAL, SOFT_TEAL, fontsize=5.8, badge_w=16.5)

    rbox(ax, 82.2, 23.5, 72.8, 39.8, fc="#FFFFFF", ec=SLATE, lw=0.75, r=1.2)
    ax.text(84.5, 59.8, "Step-by-Step Arithmetic on 1,000K Instructions:", fontsize=5.45, fontweight="bold", color=NAVY, va="center")

    # Visual 0..1000K bar
    ax.plot([85.0, 151.0], [51.5, 51.5], color=SLATE, lw=0.9)
    for kx, klbl in [(85.0, "0K"), (98.2, "200K"), (118.0, "500K"), (137.8, "800K"), (151.0, "1000K")]:
        ax.plot([kx, kx], [50.6, 52.4], color=SLATE, lw=0.75)
        ax.text(kx, 54.0, klbl, ha="center", va="center", fontsize=4.7, color=SLATE)

    # Windows on bar: [0, 70K] clamped, [180K, 310K] merged, [760K, 810K]
    rbox(ax, 85.0, 44.5, 5.0, 5.2, fc=ORANGE, ec=DARK_ORG, lw=0.8, r=0.5)
    ax.text(88.5, 42.2, "70K\n(Edge)", ha="center", va="top", fontsize=4.6, fontweight="bold", color=DARK_ORG)

    rbox(ax, 96.9, 44.5, 8.6, 5.2, fc=TEAL, ec=DARK_TEAL, lw=0.8, r=0.5)
    ax.text(101.2, 42.2, "130K\n(Merged!)", ha="center", va="top", fontsize=4.6, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 135.2, 44.5, 3.6, 5.2, fc=BLUE, ec=NAVY, lw=0.8, r=0.5)
    ax.text(137.0, 42.2, "50K", ha="center", va="top", fontsize=4.6, fontweight="bold", color=BLUE)

    ax.text(84.5, 33.2, "1. Edge Clamp: [b1-50K, b1+50K] at b1=20K clamps to [0, 70K]", fontsize=4.95, color=INK, va="center")
    ax.text(84.5, 28.8, "2. Overlap Merge: [180K, 260K] U [240K, 310K] -> [180K, 310K] (130K)", fontsize=4.95, fontweight="bold", color=DARK_TEAL, va="center")

    rbox(ax, 82.2, 4.5, 72.8, 16.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(84.5, 17.2, "3. Exact Union Sum (Zero Duplicate Trace Records):", fontsize=5.35, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(84.5, 11.8, "   70K (Prefix) + 130K (Merged Pair) + 50K (Cliff 4) = 250K!", fontsize=5.2, fontweight="bold", color=NAVY, va="center")
    ax.text(84.5, 7.0, "   750K steady loop instructions skipped -> Exact 4.0x reduction", fontsize=5.0, color=INK, va="center")

    focus_zone(ax, 79.8, 2.0, 77.5, 71.2, TEAL)
    return fig


# =============================================================================
# 11. fig_vb_11_eval1_singlecore (2 steps: Setup & N=2 -> 9.23x & 126 Slices)
# =============================================================================
def _draw_vb_11(step: int):
    fig, ax = new_canvas()
    # Left zone: ChampSim + DDR5 Setup & Break-Even N=2
    rbox(ax, 1.5, 2.0, 75.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 73.5, 6.4, "EVAL 1/3a", "126-Slice ChampSim + DDR5 Setup & Break-Even", NAVY, SOFT_BLUE, fontsize=5.65, badge_w=16.5)

    rbox(ax, 4.0, 35.8, 70.5, 27.6, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(6.2, 59.8, "Out-of-Order Core & Workload Benchmark Matrix:", fontsize=5.45, fontweight="bold", color=NAVY, va="center")
    specs = [
        "• Core: 8-wide OoO, 512-entry ROB, TAGE-SC-L branch",
        "• Caches: 48 KB L1D, 512 KB L2, 2 MB LLC (64B lines)",
        "• Memory: Cycle-accurate DDR5-4800 (Ramulator 2)",
        "• 126 Slices (500M): SPEC17, GAP Graph, PARSEC, Server",
    ]
    for idx, s in enumerate(specs):
        ax.text(6.2, 54.0 - idx * 4.4, s, fontsize=4.95, color=INK, va="center")

    rbox(ax, 4.0, 4.5, 70.5, 28.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(6.2, 29.8, "One-Time Profiling Cost & Break-Even Point:", fontsize=5.45, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 24.0, "• Unpruned baseline: ~5.00 h per CPU config", fontsize=5.05, color=INK, va="center")
    ax.text(6.2, 19.2, "• One-time setup: 4.92 h (Neural) | 4.42 h (CPU-Only)", fontsize=5.05, fontweight="bold", color=NAVY, va="center")
    ax.text(6.2, 13.8, "• Pruned 10x replay: only 0.54 h per new CPU config!", fontsize=5.1, fontweight="bold", color=DARK_TEAL, va="center")
    pill(ax, 39.25, 7.8, 64.0, 4.8, "Breaks even at N = 2 configs (N = 1 in CPU-Only mode!)", fc=TEAL, tc="#FFFFFF", fontsize=5.0)

    if step == 1:
        focus_zone(ax, 1.5, 2.0, 75.5, 71.2, NAVY)
        return fig

    dim_zone(ax, 1.5, 2.0, 75.5, 71.2)

    # Right zone: 9.23x Speedup & <5.5% IPC Error Across 504 Runs
    rbox(ax, 79.8, 2.0, 77.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 80.8, 65.5, 75.5, 6.4, "EVAL 1/3b", "9.23x Speedup & <5.5% IPC Error (504 Runs)", TEAL, SOFT_TEAL, fontsize=5.75, badge_w=16.5)

    ax_s = mm_axes(fig, 91.2, 34.5, 28.0, 27.0)
    ratios = ["2x", "4x", "10x"]
    spds = [1.95, 3.90, 9.23]
    b1 = ax_s.bar(np.arange(3), spds, width=0.52, color=[BLUE, TEAL, ORANGE])
    ax_s.set_xticks(np.arange(3))
    ax_s.set_xticklabels(ratios, fontsize=5.3, fontweight="bold")
    ax_s.set_ylabel("Speedup (x)", fontsize=5.3, fontweight="bold", color=NAVY)
    ax_s.set_ylim(0, 11.2)
    ax_s.grid(axis="y", linestyle=":", alpha=0.45)
    for b, v in zip(b1, spds):
        ax_s.text(b.get_x() + b.get_width() / 2.0, v + 0.3, f"{v:.2f}x", ha="center", va="bottom", fontsize=5.1, fontweight="bold", color=INK)

    ax_e = mm_axes(fig, 127.5, 34.5, 27.0, 27.0)
    errs = [3.46, 4.32, 5.47]
    b2 = ax_e.bar(np.arange(3), errs, width=0.52, color=[TEAL, TEAL, TEAL])
    ax_e.axhline(26.4, color=CRIMSON, ls="--", lw=1.0)
    ax_e.text(1.0, 22.8, "Cold 1M: 26.4%", ha="center", va="center", fontsize=4.7, fontweight="bold", color=DARK_RED)
    ax_e.set_xticks(np.arange(3))
    ax_e.set_xticklabels(ratios, fontsize=5.3, fontweight="bold")
    ax_e.set_ylabel("IPC Error (%)", fontsize=5.3, fontweight="bold", color=NAVY)
    ax_e.set_ylim(0, 29.0)
    ax_e.grid(axis="y", linestyle=":", alpha=0.45)
    for b, v in zip(b2, errs):
        ax_e.text(b.get_x() + b.get_width() / 2.0, v + 0.7, f"{v:.2f}%", ha="center", va="bottom", fontsize=5.0, fontweight="bold", color=DARK_TEAL)

    rbox(ax, 82.2, 4.5, 72.8, 22.5, fc="#FFFFFF", ec=TEAL, lw=0.85, r=1.2)
    ax.text(84.5, 23.2, "Consolidated Summary (126 Slices x 4 Configs = 504 Runs):", fontsize=5.3, fontweight="bold", color=NAVY, va="center")
    ax.text(84.5, 17.5, "• Neural (All-Config): 3.46% (2x) | 4.32% (4x) | 5.47% (10x)", fontsize=5.05, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(84.5, 12.5, "• CPU-Only (4x, 0 GPU): 2.78% IPC error & 1.38% L1D miss error", fontsize=5.05, fontweight="bold", color=BLUE, va="center")
    ax.text(84.5, 7.5, "• Cuts 10x error 4.8x vs. disconnected 1M Re-SimPoint (26.4%)!", fontsize=5.05, color=INK, va="center")

    focus_zone(ax, 79.8, 2.0, 77.5, 71.2, TEAL)
    return fig


# =============================================================================
# 12. fig_vb_12_eval2_prefetch_cache (Single lean page: Prefetcher tau=1.00 + Caches)
# =============================================================================
def _build_vb_12() -> Path:
    fig, ax = new_canvas()
    # Left half: Hardware Prefetcher Ranking Preservation
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "EVAL 2/3a", "Exact Prefetcher Ranking (Kendall tau = 1.00)", TEAL, SOFT_TEAL, fontsize=5.7, badge_w=16.5)

    ax_p = mm_axes(fig, 11.5, 31.0, 62.5, 30.0)
    prefs = ["No-Pref", "BERTI", "Bingo", "SPP"]
    gt_spd = [1.000, 1.142, 1.218, 1.284]
    vb_spd = [1.000, 1.136, 1.211, 1.275]
    xp = np.arange(len(prefs))
    ax_p.bar(xp - 0.17, gt_spd, width=0.32, color=NAVY, label="Full 500M Trace")
    ax_p.bar(xp + 0.17, vb_spd, width=0.32, color=TEAL, label="VitaBeta (10x Pruned)")
    ax_p.set_xticks(xp)
    ax_p.set_xticklabels(prefs, fontsize=5.2, fontweight="bold")
    ax_p.set_ylabel("Norm. Speedup", fontsize=5.3, fontweight="bold", color=NAVY)
    ax_p.set_ylim(0.92, 1.36)
    ax_p.legend(loc="upper left", frameon=False, fontsize=4.9)
    ax_p.grid(axis="y", linestyle=":", alpha=0.45)

    rbox(ax, 4.0, 4.5, 71.5, 19.5, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(6.2, 20.2, "Why 1 Prefetcher-Off Trace Transfers to All Prefetchers:", fontsize=5.25, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 14.8, "• Avoids biasing windows toward any single prefetcher", fontsize=5.0, color=INK, va="center")
    ax.text(6.2, 9.8, "• SPP > Bingo > BERTI holds at 2x/4x/10x (<=1.43% max err)!", fontsize=5.05, fontweight="bold", color=NAVY, va="center")

    # Right half: Cache-Size Sensitivity Sweep Without Re-Pruning
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "EVAL 2/3b", "16 KB - 2 MB Cache Sweeps (0 Re-Pruning)", NAVY, SOFT_BLUE, fontsize=5.75, badge_w=16.5)

    ax_c = mm_axes(fig, 91.0, 31.0, 62.0, 30.0)
    sizes = ["16K\nL1D", "32K\nL1D", "64K\nL1D", "128K\nL1D", "256K\nL2", "1M\nL2", "2M\nL2"]
    gt_mpki = [24.5, 18.2, 13.4, 9.8, 7.9, 5.1, 3.6]
    vb_mpki = [25.3, 18.7, 13.8, 10.1, 8.2, 5.3, 3.8]
    xc = np.arange(len(sizes))
    ax_c.plot(xc, gt_mpki, "-o", color=NAVY, lw=1.4, markersize=3.8, label="Full 500M Ground Truth")
    ax_c.plot(xc, vb_mpki, "--s", color=ORANGE, lw=1.3, markersize=3.6, label="Same 4x Pruned Trace")
    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(sizes, fontsize=4.8, fontweight="bold")
    ax_c.set_ylabel("Misses / 1K Insts", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_c.set_ylim(0, 29.5)
    ax_c.legend(loc="upper right", frameon=False, fontsize=4.9)
    ax_c.grid(True, linestyle=":", alpha=0.45)

    rbox(ax, 83.2, 4.5, 71.5, 19.5, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.2)
    ax.text(85.4, 20.2, "Zero Hardcoded Cache Sizes = Portable Hierarchy:", fontsize=5.25, fontweight="bold", color=NAVY, va="center")
    ax.text(85.4, 14.8, "• Stage 1 uses continuous 64B-line RD (no fixed cutoff)", fontsize=5.0, color=INK, va="center")
    ax.text(85.4, 9.8, "• Replays 7 unseen L1D/L2 sizes at 2.4%-4.8% MPKI err!", fontsize=5.05, fontweight="bold", color=DARK_TEAL, va="center")

    return save_single_fig(fig, "fig_vb_12_eval2_prefetch_cache")


# =============================================================================
# 14. fig_vb_14_eval3_multicore (Single lean page: 4-Core gem5 23.9x + Campaign)
# =============================================================================
def _build_vb_14() -> Path:
    fig, ax = new_canvas()
    # Left half: 4-Core Full-System gem5 Speedup & Accuracy
    rbox(ax, 1.5, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 65.5, 74.5, 6.4, "EVAL 3/3a", "4-Core Full-System gem5 (NPB on Linux)", TEAL, SOFT_TEAL, fontsize=5.75, badge_w=16.5)

    ax_m = mm_axes(fig, 11.5, 31.0, 62.5, 30.0)
    apps = ["BT", "CG", "EP", "FT", "LU", "Geomean"]
    spds = [23.9, 12.4, 9.8, 8.6, 6.9, 11.0]
    cols = [ORANGE, TEAL, TEAL, TEAL, TEAL, NAVY]
    bm = ax_m.bar(np.arange(len(apps)), spds, width=0.54, color=cols)
    ax_m.set_xticks(np.arange(len(apps)))
    ax_m.set_xticklabels(apps, fontsize=5.0, fontweight="bold")
    ax_m.set_ylabel("End-to-End Speedup (x)", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_m.set_ylim(0, 27.5)
    ax_m.grid(axis="y", linestyle=":", alpha=0.45)
    for b, v in zip(bm, spds):
        ax_m.text(b.get_x() + b.get_width() / 2.0, v + 0.5, f"{v:.1f}x", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=INK)

    rbox(ax, 4.0, 4.5, 71.5, 19.5, fc="#FFFFFF", ec=TEAL, lw=0.8, r=1.2)
    ax.text(6.2, 20.2, "4-Core Skylake O3 + 2 MB Shared MESI L2 (Ubuntu):", fontsize=5.25, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 14.8, "• LoopPoint + VitaBeta (4x) hits 23.9x peak (11.0x geomean)", fontsize=5.05, fontweight="bold", color=NAVY, va="center")
    ax.text(6.2, 9.8, "• 9.6% weighted multi-core IPC error with valid OS & MESI!", fontsize=5.0, color=INK, va="center")

    # Right half: Total Campaign Wall-Clock Savings
    rbox(ax, 80.8, 2.0, 76.5, 71.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.8, 65.5, 74.5, 6.4, "EVAL 3/3b", "504-Run DSE Campaign Savings (Setup Included)", NAVY, SOFT_BLUE, fontsize=5.65, badge_w=16.5)

    ax_k = mm_axes(fig, 92.5, 31.0, 59.0, 30.0)
    cats = ["Full 500M\nBaseline", "VitaBeta (Neural)\n(Setup + Replay)", "VitaBeta (CPU)\n(0 GPU + Replay)"]
    setup_h = [0.0, 9.8, 8.8]
    replay_h = [78.7, 9.5, 9.5]
    xk = np.arange(3)
    ax_k.bar(xk, setup_h, width=0.48, color=ORANGE, label="One-Time Setup")
    ax_k.bar(xk, replay_h, bottom=setup_h, width=0.48, color=[CRIMSON, TEAL, BLUE], label="504-Run Replay")
    ax_k.set_xticks(xk)
    ax_k.set_xticklabels(cats, fontsize=4.9, fontweight="bold")
    ax_k.set_ylabel("Cluster Node-Hours (h)", fontsize=5.2, fontweight="bold", color=NAVY)
    ax_k.set_ylim(0, 92.0)
    ax_k.legend(loc="upper right", frameon=False, fontsize=4.9)
    ax_k.grid(axis="y", linestyle=":", alpha=0.45)
    for idx, tot in enumerate([78.7, 19.3, 18.3]):
        ax_k.text(idx, tot + 1.8, f"{tot:.1f} h", ha="center", va="bottom", fontsize=5.3, fontweight="bold", color=INK)

    rbox(ax, 83.2, 4.5, 71.5, 19.5, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(85.4, 20.2, "Net Turnaround Gain Including All Profiling Overhead:", fontsize=5.2, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.4, 14.8, "• Cuts 504-run campaign from 78.7 h -> 19.3 h (4.1x net gain)", fontsize=5.05, fontweight="bold", color=NAVY, va="center")
    ax.text(85.4, 9.8, "• Cloud server workloads (Nginx, Redis, RocksDB) <= 4.0% err", fontsize=5.0, color=INK, va="center")

    return save_single_fig(fig, "fig_vb_14_eval3_multicore")


def main() -> None:
    built: list[Path] = []
    # 1. GPU vs CPU loop pruning + SimPoint 5h slice wall (2 steps)
    built += save_stepwise_fig(_draw_vb_01, "fig_vb_01_bridge_sampling", 2)
    # 2. Empirical 602.gcc >80% steady-loop redundancy (vector wrap of fig_vb_ch4_06.pdf)
    built.append(_wrap_full_vb("fig_vb_ch4_06.pdf", "fig_vb_02_gcc_redundancy"))
    # 3. Warm loop physics vs <20% transitions with TLB & Prefetcher glosses (2 steps)
    built += save_stepwise_fig(_draw_vb_03, "fig_vb_03_warm_physics", 2)
    # 4. Naive pitfalls: <1.08x filtering vs 26.4% cold 1M cuts (2 steps)
    built += save_stepwise_fig(_draw_vb_04, "fig_vb_04_naive_pitfalls", 2)
    # 5. Ordered transition windows & warm state continuity (2 steps)
    built += save_stepwise_fig(_draw_vb_05, "fig_vb_05_ordered_windows", 2)
    # 6. Four-stage VitaBeta pipeline (vector wrap of fig_vb_ch4_11.pdf)
    built.append(_wrap_full_vb("fig_vb_ch4_11.pdf", "fig_vb_06_pipeline"))
    # 7. OoO ROB primer + integer 200c + 4c + 4c toy timeline (2 steps)
    built += save_stepwise_fig(_draw_vb_07, "fig_vb_07_rob_primer", 2)
    # 8. Stage 1 (64B RD unblurring) + Stage 2 (Neural & Zero-GPU 1D-TV) (2 steps)
    built += save_stepwise_fig(_draw_vb_08, "fig_vb_08_stage12_unblur", 2)
    # 9. Stage 3: Constant-mean false cuts vs O(L) AR(1)-PELT (2 steps)
    built += save_stepwise_fig(_draw_vb_09, "fig_vb_09_stage3_pelt", 2)
    # 10. Stage 4: Budget bisection + worked 1M -> 250K walkthrough (2 steps)
    built += save_stepwise_fig(_draw_vb_10, "fig_vb_10_stage4_windows", 2)
    # 11. Eval 1/3: Single-core ChampSim setup, break-even, 9.23x & 504 runs (2 steps)
    built += save_stepwise_fig(_draw_vb_11, "fig_vb_11_eval1_singlecore", 2)
    # 12. Eval 2/3: Prefetcher ranking tau=1.00 + 16KB-2MB cache sweeps (1 step)
    built.append(_build_vb_12())
    # 13. Multi-core system bridge (2-step progressive clone of fig_vb_ch4_27.pdf)
    built += clone_pdf_focus_steps(
        VB_FIG_DIR / "fig_vb_ch4_27.pdf",
        "fig_vb_13_multicore_bridge",
        zones=[(0.4, 39.2, 158.0, 35.6), (0.4, 0.4, 158.0, 38.4)],
        focus_colors=["DC2626", "003366"],
    )
    # 14. Eval 3/3: 4-Core gem5 23.9x speedup + 78.7h -> 19.3h campaign savings (1 step)
    built.append(_build_vb_14())
    # 15. Scope boundaries & GPU paradigm contrast (vector wrap of fig_vb_ch4_29.pdf)
    built.append(_wrap_full_vb("fig_vb_ch4_29.pdf", "fig_vb_15_limits"))

    print(f"[Sec 4 OK] Generated {len(built)} vector PDFs in {MAIN_FIG_DIR}")


if __name__ == "__main__":
    main()
