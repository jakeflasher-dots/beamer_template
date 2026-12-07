#!/usr/bin/env python3
"""
Build Section 3 (Part II · Ch. 4 Tab-RD: Memory Workload Synthesis, Pages 60..83)
progressive & spacious vector PDFs (24 PDFs total).
"""

from __future__ import annotations

from pathlib import Path
import shutil
import sys

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common_canvas import (
    AMBER, BLUE, BORDER, CRIMSON, DARK_ORG, DARK_RED, DARK_TEAL, FINAL_ROOT,
    INK, LIGHT_BG, MAIN_FIG_DIR, MUTED, NAVY, ORANGE, PALE_BLUE, PALE_RED,
    PALE_TEAL, PURPLE, SLATE, SOFT_AMBER, SOFT_BLUE, SOFT_PURP, SOFT_RED,
    SOFT_SLATE, SOFT_TEAL, TEAL, WARM_BG, arrow, banner, clone_pdf_focus_steps,
    dim_zone, focus_zone, mm_axes, new_canvas, pill, rbox, save_single_fig,
    save_stepwise_fig, verify_pdf_no_type3,
)

TABRD_FIG_DIR = FINAL_ROOT.parent / "tabrd_opening" / "figures"


def _copy_verified(src: Path, dst_stem: str) -> Path:
    dst = MAIN_FIG_DIR / f"{dst_stem}.pdf"
    shutil.copy2(src, dst)
    verify_pdf_no_type3(dst)
    return dst


# =============================================================================
# 3. fig_trd_03_tabular_req (Pages 64..65, 2 steps)
# =============================================================================
def _draw_trd_03(step: int):
    fig, ax = new_canvas()

    # Left: Continuous Noise vs Discrete Tabular GPT-2
    rbox(ax, 1.5, 1.5, 76.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 74.0, 6.4, "TABULAR AI", "Why Discrete Digit Tokens Beat Continuous GANs", NAVY, SOFT_BLUE, fontsize=5.95, badge_w=17.5)

    rbox(ax, 4.0, 41.2, 71.0, 22.5, fc=SOFT_RED, ec=CRIMSON, lw=0.8, r=1.2)
    ax.text(6.2, 59.8, "Continuous GANs / VAEs Add Smooth Gaussian Blur:", fontsize=5.8, fontweight="bold", color=DARK_RED, va="center")
    ax.text(6.2, 51.0, "• Treat integer addresses as continuous floating-point numbers\n• Small +-20B Gaussian noise pushes Addr 3,700 -> 3,720,\n  crossing the 64-byte block boundary (3,712) -> FALSE MISSES!", fontsize=5.3, color=INK, va="center")

    rbox(ax, 4.0, 12.2, 71.0, 26.5, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.2)
    ax.text(6.2, 34.8, "REaLTabFormer: Causal GPT-2 Over Discrete Base-10 Digits:", fontsize=5.75, fontweight="bold", color=NAVY, va="center")
    ax.text(6.2, 27.6, "• Formats trace as an ordered 5-column integer table\n• Encodes each field into discrete digit tokens: [3] [6] [7] [2]", fontsize=5.3, color=INK, va="center")
    for k, tok in enumerate(["Op: [0]", "Addr: [0..03672]", "Size: [08]", "PC: [0063]"]):
        rbox(ax, 6.2 + k * 17.0, 14.8, 16.0, 7.2, fc="#FFFFFF", ec=NAVY, lw=0.65, r=0.7)
        ax.text(14.2 + k * 17.0, 18.4, tok, ha="center", va="center", fontsize=4.8, fontweight="bold", color=NAVY)
    pill(ax, 39.5, 5.2, 71.0, 4.8, "Captures joint intra-row & multi-row correlations—yet digits lack 64B sense!", fc=NAVY, tc="#FFFFFF", fontsize=5.35)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 76.0, 72.2, color=NAVY)
        return fig
    dim_zone(ax, 1.5, 1.5, 76.0, 72.2)

    # Right: Two Physical Requirements for gem5 Timing Fidelity
    rbox(ax, 80.3, 1.5, 77.0, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 81.3, 66.2, 75.0, 6.4, "2 REQUIREMENTS", "What a Synthetic Trace Must Preserve in gem5", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=21.5)

    rbox(ax, 82.8, 39.0, 72.0, 24.8, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(85.0, 60.0, "Requirement 1: Bursty Request Arrival Spacing", fontsize=5.8, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(85.0, 50.5, "• Real programs issue dense bursts of overlapping reads & writes\n• Dense bursts fill the 4 L1 MSHRs, 8 write buffers & DDR3 queues,\n  creating realistic bank queueing and row-buffer conflicts!", fontsize=5.3, color=INK, va="center")

    rbox(ax, 82.8, 12.2, 72.0, 24.2, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.2)
    ax.text(85.0, 32.6, "Requirement 2: Exact 64-Byte Cache-Block Reuse", fontsize=5.8, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(85.0, 22.8, "• Hardware L1/L2 caches slice addresses into 64-byte Block IDs\n  (Block = floor(Address / 64)) and ignore byte offsets inside the line\n• Re-touching the same 64B Block ID hits in SRAM (~4-10 cycles)!", fontsize=5.25, color=INK, va="center")
    pill(ax, 118.8, 5.2, 72.0, 4.8, "Let us test what happens when GPT-2 predicts raw IC & raw addresses!", fc=TEAL, tc="#FFFFFF", fontsize=5.45)

    focus_zone(ax, 80.3, 1.5, 77.0, 72.2, color=TEAL)
    return fig


# =============================================================================
# 11. fig_trd_11_reconstruct (Pages 79..80, 2 steps — RESTORED MISSING LINK!)
# =============================================================================
def _draw_trd_11(step: int):
    fig, ax = new_canvas()

    # Left: Path 1 (94.7% Stack Selector RD <= 64)
    rbox(ax, 1.5, 1.5, 81.5, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 79.5, 6.4, "PATH 1 (94.7%)", "2-Way Stack Selector Restores Exact 64B Blocks", TEAL, SOFT_TEAL, fontsize=5.95, badge_w=20.0)

    ax.text(4.2, 61.5, "Question: gem5 needs a real byte address! How does RD = 3 become 3,672?", fontsize=5.55, fontweight="bold", color=NAVY, va="center")

    # GPT-2 output box
    rbox(ax, 4.0, 34.5, 25.5, 23.5, fc="#FFFFFF", ec=NAVY, lw=0.8, r=1.1)
    ax.text(16.75, 54.6, "1. GPT-2 Row", ha="center", va="center", fontsize=5.5, fontweight="bold", color=NAVY)
    ax.text(16.75, 49.4, "Op=Read, 8B, PC=63", ha="center", va="center", fontsize=4.85, color=SLATE)
    rbox(ax, 5.4, 42.2, 22.7, 5.4, fc=SOFT_RED, ec=CRIMSON, lw=0.65, r=0.6)
    ax.text(16.75, 44.9, "Noisy Addr: 3,872 (X)", ha="center", va="center", fontsize=4.75, fontweight="bold", color=DARK_RED)
    rbox(ax, 5.4, 35.8, 22.7, 5.4, fc=PALE_TEAL, ec=TEAL, lw=0.75, r=0.6)
    ax.text(16.75, 38.5, "Predicted RD = 3!", ha="center", va="center", fontsize=4.95, fontweight="bold", color=DARK_TEAL)

    arrow(ax, 29.8, 38.5, 34.5, 38.5, color=TEAL, lw=1.1)

    # 64-Slot Stack lookup
    rbox(ax, 35.0, 29.0, 25.5, 29.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.1)
    ax.text(47.75, 54.8, "2. 64-Slot Stack", ha="center", va="center", fontsize=5.45, fontweight="bold", color=DARK_TEAL)
    for idx_s, (sl, bg, ec) in enumerate([
        ("Slot 1: 3,712 (Blk 58)", "#FFFFFF", BORDER),
        ("Slot 2: 2,138 (Blk 33)", "#FFFFFF", BORDER),
        ("Slot 3: 3,672 (Blk 57!)", PALE_TEAL, TEAL),
        ("Slots 4..64 (4 KB)", SOFT_SLATE, BORDER),
    ]):
        sy = 47.6 - idx_s * 4.4
        rbox(ax, 36.4, sy, 22.7, 3.8, fc=bg, ec=ec, lw=0.65, r=0.5)
        ax.text(47.75, sy + 1.9, sl, ha="center", va="center", fontsize=4.55, fontweight="bold", color=(DARK_TEAL if idx_s == 2 else INK))

    arrow(ax, 60.8, 39.8, 64.5, 39.8, color=TEAL, lw=1.1)

    # Output gem5 Row
    rbox(ax, 65.0, 34.5, 16.0, 23.5, fc=PALE_TEAL, ec=TEAL, lw=0.9, r=1.1)
    ax.text(73.0, 54.0, "3. Selector\n(RD <= 64)", ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_TEAL)
    ax.text(73.0, 44.5, "Emits\n3,672!\n(Blk 57)", ha="center", va="center", fontsize=5.3, fontweight="bold", color=NAVY)
    ax.text(73.0, 37.2, "Promotes\nto Slot 1", ha="center", va="center", fontsize=4.65, color=DARK_TEAL, fontweight="bold")

    rbox(ax, 4.0, 12.2, 77.0, 14.5, fc="#FFFFFF", ec=TEAL, lw=0.75, r=1.2)
    ax.text(6.2, 22.8, "Why This Works:", fontsize=5.75, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(6.2, 16.8, "• Bypasses GPT-2's noisy +200B address slip completely on 94.7% of finite reuses!\n• External 64-slot stack remembers exact blocks across all 1,000,000 rows.", fontsize=5.2, color=INK, va="center")
    pill(ax, 42.25, 5.2, 77.0, 4.8, "8 / 8 swept L1 cache sizes in gem5 see the exact intended hit or miss!", fc=TEAL, tc="#FFFFFF", fontsize=5.45)

    if step == 1:
        focus_zone(ax, 1.5, 1.5, 81.5, 72.2, color=TEAL)
        return fig
    dim_zone(ax, 1.5, 1.5, 81.5, 72.2)

    # Right: Path 0 (5.3% Tail RD > 64 / inf) + Keyed 4 KB Page-Hash Privacy
    rbox(ax, 85.2, 1.5, 72.1, 72.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 86.2, 66.2, 70.1, 6.4, "PATH 0 + PRIVACY", "5.3% Tail Fallback & Keyed Page Hashing", NAVY, SOFT_BLUE, fontsize=5.85, badge_w=22.0)

    rbox(ax, 87.5, 40.5, 67.5, 23.2, fc=WARM_BG, ec=ORANGE, lw=0.8, r=1.2)
    ax.text(89.5, 59.8, "1. Path 0 Fallback (When Predicted RD > 64 or Cold):", fontsize=5.7, fontweight="bold", color=DARK_ORG, va="center")
    ax.text(89.5, 49.5, "• Occurs on only 5.3% of finite reuses + initial cold misses\n• Selector keeps GPT-2's generated byte address A_tilde\n• Pushes floor(A_tilde / 64) onto Slot 1 to seed future stack hits!", fontsize=5.25, color=INK, va="center")

    rbox(ax, 87.5, 12.2, 67.5, 25.8, fc=SOFT_BLUE, ec=NAVY, lw=0.85, r=1.2)
    ax.text(89.5, 34.2, "2. Keyed 4 KB Page Hashing Masks Raw Address Prefixes:", fontsize=5.65, fontweight="bold", color=NAVY, va="center")
    ax.text(89.5, 23.5, "• Every 4 KB OS page holds 64 aligned 64B blocks (4,096 = 64 x 64B)\n• Applying a secret keyed 4 KB page permutation pi_K before export\n  hides memorized segment addresses with ZERO change to RD!", fontsize=5.2, color=INK, va="center")
    pill(ax, 121.25, 5.2, 67.5, 4.8, "Row index t sets IC = t -> Ready for unmodified gem5 replay!", fc=NAVY, tc="#FFFFFF", fontsize=5.4)

    focus_zone(ax, 85.2, 1.5, 72.1, 72.2, color=NAVY)
    return fig


# =============================================================================
# 14. fig_trd_14_limits_bridge (Page 83 — Scope & Bridge to Part III)
# =============================================================================
def _build_trd_14():
    fig, ax = new_canvas()
    rbox(ax, 1.5, 19.5, 155.8, 54.2, fc=LIGHT_BG, ec=BORDER, lw=0.65, r=1.6)
    banner(ax, 2.5, 66.2, 153.8, 6.4, "PART II LIMITS", "Three Workload Boundaries of Synthetic Memory Traces", ORANGE, WARM_BG, fontsize=6.15, badge_w=20.5)

    lims = [
        (4.0, 49.0, ORANGE, WARM_BG, "1. Large Cache Tiles (> 4 KB)",
         "• 64-slot stack covers 4 KB (64x64B)\n• Larger 32 KB - 2 MB working sets\n  fall back to Path-0 raw digits,\n  lifting 8-16 KB plateau latency"),
        (55.0, 49.0, CRIMSON, SOFT_RED, "2. Linear Stride Prefetchers",
         "• Unseen +4B array sweeps (e.g.,\n  deepsjeng init) never repeat blocks\n• Out-of-distribution address digits\n  break contiguous prefetcher strides"),
        (106.0, 49.0, NAVY, SOFT_BLUE, "3. Compute-Bound Spacing",
         "• Dropping IC sets uniform spacing\n  (IC = t) to keep queues active\n• Packs sparse misses on compute\n  loops (+12% geomean latency bias)"),
    ]
    for lx, lw_c, col, bg, hdr, bdy in lims:
        rbox(ax, lx, 21.8, lw_c, 42.2, fc="#FFFFFF", ec=col, lw=0.8, r=1.3)
        rbox(ax, lx, 57.5, lw_c, 6.5, fc=bg, ec="none", r=1.1)
        ax.text(lx + lw_c / 2.0, 60.75, hdr, ha="center", va="center", fontsize=5.75, fontweight="bold", color=(DARK_RED if col == CRIMSON else (DARK_ORG if col == ORANGE else NAVY)))
        ax.text(lx + 2.4, 39.0, bdy, fontsize=5.35, color=INK, va="center")

    # Explicit Causal Bridge to Part III (VitaBeta)
    rbox(ax, 1.5, 1.5, 155.8, 15.5, fc=SOFT_TEAL, ec=TEAL, lw=1.0, r=1.5)
    pill(ax, 22.0, 9.25, 36.0, 9.5, "CAUSAL BRIDGE\nTO PART III (CH. 5)", fc=TEAL, tc="#FFFFFF", fontsize=5.8)
    ax.text(43.0, 11.8, "What when architects DO have CPU traces and must evaluate 2 MB caches, prefetchers & OoO cores?", fontsize=5.55, fontweight="bold", color=DARK_TEAL, va="center")
    ax.text(43.0, 6.4, "Instead of synthesizing rows, how do we prune >80% of steady loops without cold resets? -> VitaBeta!", fontsize=5.45, fontweight="bold", color=NAVY, va="center")
    return save_single_fig(fig, "fig_trd_14_limits_bridge")


def main() -> None:
    built: list[Path] = []
    # 1. Motivation (top vs bottom progressive clone of fig_open_01.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_01.pdf", "fig_trd_01_motivation",
        zones=[(0.5, 37.2, 157.8, 37.5), (0.5, 0.5, 157.8, 36.2)],
        focus_colors=["DC2626", "0D8A72"],
    )
    # 2. Statistical Limits (top vs bottom progressive clone of fig_open_02.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_02.pdf", "fig_trd_02_stat_limits",
        zones=[(0.5, 39.2, 157.8, 35.5), (0.5, 0.5, 157.8, 38.2)],
        focus_colors=["003366", "DC2626"],
    )
    # 3. Tabular Sequence & Two Requirements (native 2-step)
    built += save_stepwise_fig(_draw_trd_03, "fig_trd_03_tabular_req", 2)
    # 4. Tab-IC (clean copy of fig_open_05.pdf)
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_05.pdf", "fig_trd_04_tab_ic"))
    # 5. Tab-Base (left vs right progressive clone of fig_open_06.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_06.pdf", "fig_trd_05_tab_base",
        zones=[(0.5, 0.5, 78.5, 74.2), (80.0, 0.5, 78.3, 74.2)],
        focus_colors=["D95F0E", "DC2626"],
    )
    # 6. Root Cause 1: Radix Mismatch (top vs bottom progressive clone of fig_open_07.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_07.pdf", "fig_trd_06_radix_mismatch",
        zones=[(0.5, 52.0, 157.8, 22.8), (0.5, 0.5, 157.8, 50.8)],
        focus_colors=["003366", "DC2626"],
    )
    # 7. Root Cause 2: Cross-Entropy Mismatch (left vs right progressive clone of fig_open_08.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_08.pdf", "fig_trd_07_ce_mismatch",
        zones=[(0.5, 0.5, 76.5, 74.2), (78.5, 0.5, 79.8, 74.2)],
        focus_colors=["D95F0E", "DC2626"],
    )
    # 8. Shift-Invariant Stack RD (Col 1 vs Cols 2-3 progressive clone of fig_open_09.pdf)
    built += clone_pdf_focus_steps(
        TABRD_FIG_DIR / "fig_open_09.pdf", "fig_trd_08_stack_rd",
        zones=[(0.5, 0.5, 51.5, 74.2), (53.0, 0.5, 105.3, 74.2)],
        focus_colors=["003366", "0D8A72"],
    )
    # 9. Worked 9-Request Stack Trace (native pre-built 3 steps from tabrd_opening)
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_10_step1.pdf", "fig_trd_09_trace9_step1"))
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_10_step2.pdf", "fig_trd_09_trace9_step2"))
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_10.pdf", "fig_trd_09_trace9"))
    # 10. Cap 64 Coverage
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_11.pdf", "fig_trd_10_cap64"))
    # 11. Restored 2-Way Stack Address Reconstruction + Keyed Page-Hash Privacy (native 2-step)
    built += save_stepwise_fig(_draw_trd_11, "fig_trd_11_reconstruct", 2)
    # 12 & 13. 2 Ultra-Lean Evaluations
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_15.pdf", "fig_trd_12_eval1_setup"))
    built.append(_copy_verified(TABRD_FIG_DIR / "fig_open_results_2x2.pdf", "fig_trd_13_eval2_results"))
    # 14. Scope Boundaries & Bridge to Part III
    built.append(_build_trd_14())

    print(f"[Sec 3 OK] Generated {len(built)} vector PDFs in {MAIN_FIG_DIR}")


if __name__ == "__main__":
    main()
