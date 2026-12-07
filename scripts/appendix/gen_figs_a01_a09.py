#!/usr/bin/env python3
"""Generate publication-grade vector PDF figures for Appendix Slides A-01 .. A-09."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt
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

REPO_ROOT = Path("/home/jakeshea/5090_branch_1016")
MRC_DATA_DIR = REPO_ROOT / "gpu_simulator_arxiv" / "data"


# -----------------------------------------------------------------------------
# A-01: End-to-End Preprocessing Cost, Replay Speedup & Break-Even (n_break)
# -----------------------------------------------------------------------------
def gen_a01_breakeven() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.55, 3.95), gridspec_kw={"height_ratios": [1.0, 1.08], "hspace": 0.46}
    )

    # Top panel: GPU Corpus DSE cumulative hours vs N = 1..32
    n_gpu = np.arange(1, 33)
    t_ncu = 17.0 * n_gpu
    t_micro25 = 8.30 + 2.63 * n_gpu
    t_accelsim = 8.30 + 1.25 * n_gpu
    t_gpusim = 8.30 + (101.9 / 3600.0) * n_gpu

    ax1.plot(n_gpu, t_ncu, color="#94A3B8", lw=1.35, ls="--", label="Nsight Compute (17.0h/pass)")
    ax1.plot(n_gpu, t_micro25, color="#94A3B8", lw=1.25, ls="-.", label="MICRO'25 (2.63h/cfg + 8.3h)")
    ax1.plot(n_gpu, t_accelsim, color=SLATE, lw=1.25, ls=":", label="Accel-Sim (1.25h/cfg + 8.3h)")
    ax1.plot(n_gpu, t_gpusim, color=TEAL, lw=2.2, marker="o", markevery=[0, 7, 15, 31], ms=4.2,
             label="GPUsim 12T (101.9s/cfg, N = 1)")

    ax1.scatter([1], [t_gpusim[0]], color=TEAL, s=38, zorder=6, edgecolor="white", lw=0.8)
    ax1.annotate(
        "Break-even N = 1\n(8.33h vs. 9.55h+)",
        xy=(1.15, t_gpusim[0]),
        xytext=(5.8, 2.55),
        fontsize=8.12,
        fontweight="bold",
        color=TEAL,
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.9),
        bbox=dict(boxstyle="round,pad=0.18", fc=SOFT_TEAL, ec=TEAL, lw=0.6),
    )

    ax1.set_yscale("log")
    ax1.set_xlim(1, 32)
    ax1.set_ylim(1.9, 4800)
    ax1.set_xticks([1, 4, 8, 16, 24, 32])
    ax1.set_ylabel("Cumul. Hours", fontsize=9.15)
    ax1.set_xlabel("Evaluated GPU Configurations (N)", fontsize=8.78, labelpad=1.5)
    ax1.set_title("(a) GPU Multi-SM Corpus DSE (625 Workloads)", fontsize=9.64, pad=4, loc="left", color=NAVY)
    clean_ax(ax1, "both")
    ax1.legend(loc="upper left", fontsize=7.33, frameon=True, facecolor="white", edgecolor=BORDER, ncol=1, handlelength=1.55, borderpad=0.22, labelspacing=0.14)

    # Bottom panel: CPU ChampSim / gem5 cumulative hours vs N = 1..100
    n_cpu = np.logspace(0, 2, 200)
    t_champ_pref = 5.00 * n_cpu
    t_champ_nopref = 3.54 * n_cpu
    t_vb_beta = 4.42 + 0.91 * n_cpu
    t_vb_alpha = 4.92 + 0.91 * n_cpu
    t_sft = 40.42 + 0.91 * n_cpu
    t_tabrd = 2.73 + 0.004 * n_cpu

    ax2.plot(n_cpu, t_champ_nopref, color="#94A3B8", lw=1.45, ls="--", label="1x ChampSim (3.54–5.0h)")
    ax2.plot(n_cpu, t_champ_pref, color="#CBD5E1", lw=0.95, ls=":")
    ax2.plot(n_cpu, t_vb_beta, color=TEAL, lw=2.1, label="VitaBeta-β (4.42h, n = 1–2)")
    ax2.plot(n_cpu, t_vb_alpha, color=NAVY, lw=1.6, ls="-.", label="VitaBeta-α (4.92h, n = 2)")
    ax2.plot(n_cpu, t_sft, color=CRIMSON, lw=1.3, ls="--", alpha=0.80, label="Custom SFT (40.4h, n = 10)")
    ax2.plot(n_cpu, t_tabrd, color=ORANGE, lw=1.95, label="Tab-RD (2.73h; N = 1 IP-Bound)")

    ax2.axvspan(60, 100, color=SOFT_WARN, alpha=0.80, zorder=0)
    ax2.axvline(60, color=ORANGE, lw=0.7, ls=":", alpha=0.8)

    ax2.scatter([2], [4.42 + 0.91 * 2], color=TEAL, s=32, zorder=6, edgecolor="white", lw=0.7)
    ax2.annotate(
        "$n_{\\mathrm{break}} = 1$–$2$\n(VitaBeta)",
        xy=(2, 6.24),
        xytext=(2.35, 1.12),
        fontsize=7.99,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.85),
        bbox=dict(boxstyle="round,pad=0.17", fc=SOFT_BLUE, ec=NAVY, lw=0.55),
    )

    ax2.scatter([10], [40.42 + 0.91 * 10], color=CRIMSON, s=28, zorder=6, edgecolor="white", lw=0.7)
    ax2.annotate(
        "SFT: n = 10",
        xy=(10, 49.5),
        xytext=(16, 125),
        fontsize=7.85,
        fontweight="bold",
        color=CRIMSON,
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85),
        bbox=dict(boxstyle="round,pad=0.16", fc=SOFT_RED, ec=CRIMSON, lw=0.55),
    )

    ax2.text(
        77, 6.8, "Open: 60–100\n(N = 1 IP-Bound)", fontsize=7.59, fontweight="bold",
        color=ORANGE, ha="center", va="bottom",
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=ORANGE, lw=0.55)
    )

    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlim(1, 100)
    ax2.set_ylim(0.75, 4200)
    ax2.set_xticks([1, 2, 5, 10, 20, 60, 100])
    ax2.get_xaxis().set_major_formatter(plt.ScalarFormatter())
    ax2.set_ylabel("Cumul. Hours", fontsize=9.15)
    ax2.set_xlabel("Swept CPU / Uncore Configurations (N, Log)", fontsize=8.78, labelpad=1.5)
    ax2.set_title("(b) CPU ChampSim & Uncore gem5 Break-Even", fontsize=9.76, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "both")
    ax2.legend(loc="upper left", fontsize=6.75, frameon=True, facecolor="white", edgecolor=BORDER, ncol=1, handlelength=1.45, borderpad=0.18, labelspacing=0.11)

    save_pdf(fig, "fig_app_a01_breakeven.pdf")


# -----------------------------------------------------------------------------
# A-02: Engine Throughput (KIPS vs Effective MIPS) & 770-Workload Error Audit
# -----------------------------------------------------------------------------
def gen_a02_throughput_scope() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(4.20, 3.78), gridspec_kw={"height_ratios": [0.92, 1.18], "hspace": 0.48}
    )

    engines = [
        "Tab-RD + gem5\n(Uncore)",
        "VitaBeta + CS\n(1C OoO CPU)",
        "GPUsim 1T\n(SIMT GPU)",
    ]
    y_pos = np.arange(len(engines))
    raw_rate = [0.074, 0.18, 0.553]
    eff_rate = [0.74, 1.66, 17.68]

    h = 0.33
    ax1.barh(y_pos + h / 2, raw_rate, height=h, color="#94A3B8", edgecolor=SLATE, lw=0.45, label="Raw Host Sim Rate")
    ax1.barh(y_pos - h / 2, eff_rate, height=h, color=TEAL, edgecolor=NAVY, lw=0.5, label="Effective Thread / Pruned Rate")

    ax1.set_xscale("log")
    ax1.set_xlim(0.03, 280)
    ax1.set_ylim(-0.55, 3.35)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(engines, fontsize=8.05, fontweight="bold", color=INK)
    ax1.set_xlabel("Throughput (Million Ops / Sec, Log)", fontsize=8.78, labelpad=1.5)
    ax1.set_title("(a) Raw Sim Rate vs. Effective Throughput", fontsize=9.64, pad=4, loc="left", color=NAVY)
    clean_ax(ax1, "x")

    raw_notes = ["74K req/s", "0.18 MIPS", "553 KIPS"]
    eff_notes = ["0.74M eq/s (10×)", "1.7 MIPS (9.2×)", "17.7M op/s (32L×4s)"]
    for i in range(len(engines)):
        ax1.text(raw_rate[i] * 1.16, y_pos[i] + h / 2, raw_notes[i], va="center", ha="left", fontsize=7.66, color=SLATE, fontweight="bold")
        ax1.text(eff_rate[i] * 1.16, y_pos[i] - h / 2, eff_notes[i], va="center", ha="left", fontsize=7.72, color=TEAL, fontweight="bold")

    ax1.legend(loc="upper left", bbox_to_anchor=(0.0, 1.02), ncol=2, columnspacing=0.8, handlelength=1.4,
               fontsize=7.33, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.20)

    # Bottom panel: 770-Workload Error Scope Audit
    categories = [
        "Tab-RD (12)",
        "VitaBeta 4C (7)",
        "VitaBeta 1C (126)",
        "GPUsim SM120 (339)",
        "GPUsim SM86 (286)",
    ]
    y2 = np.arange(len(categories))
    headline_err = [2.0, 9.57, 4.32, 9.94, 9.20]
    p50_or_best = [2.0, 7.80, 3.46, 7.33, 7.33]
    tail_err = [18.1, 37.5, 35.3, 17.01, 16.50]
    tail_labels = [
        ">4KB L2 (18.1%)",
        "LU MESI (37.5% miss, 9% IPC)",
        "Server 10× TLB (30.5–40.1%)",
        "Async TMA / 96M (≤17.0%)",
        "Boost drift (16.5%)",
    ]

    ax2.axvspan(0, 10.0, color=SOFT_TEAL, alpha=0.75, zorder=0)
    ax2.axvline(10.0, color=TEAL, lw=1.2, ls="--", zorder=2)
    ax2.text(9.4, 4.48, "<10% Target", color=TEAL, fontsize=6.9, fontweight="bold", ha="right", va="bottom")

    ax2.barh(y2, headline_err, height=0.52, color=TEAL, edgecolor=NAVY, lw=0.5, zorder=3, label="Headline Mean (<10%)")
    ax2.scatter(p50_or_best, y2 + 0.28, marker="v", color="white", edgecolor=NAVY, s=15, lw=0.95, zorder=5, label="Median (P50)")

    for i in range(len(categories)):
        ax2.plot([headline_err[i], tail_err[i]], [y2[i], y2[i]], color=ORANGE, lw=1.05, ls=":", zorder=3)
        ax2.scatter([tail_err[i]], [y2[i]], marker="D", color=CRIMSON, s=22, zorder=5,
                    label="Bounded >10% Tail" if i == 0 else None)
        if headline_err[i] > 6.0:
            ax2.text(headline_err[i] - 0.35, y2[i] - 0.02, f"{headline_err[i]:.2f}%",
                     fontsize=6.8, fontweight="bold", color="white", ha="right", va="center", zorder=6)
        else:
            lbl_h = f"{headline_err[i]:.2f}%" if headline_err[i] > 3 else "2.0 pp"
            ax2.text(headline_err[i] + 0.68, y2[i], lbl_h,
                     fontsize=6.9, fontweight="bold", color=NAVY, ha="left", va="center", zorder=6,
                     bbox=dict(boxstyle="round,pad=0.11", fc="white", ec="none", alpha=0.98))
        if tail_err[i] > 28 or i == 0:
            ax2.text(13.2, y2[i] + 0.35, tail_labels[i], fontsize=6.5, color=CRIMSON, fontweight="bold", ha="left", va="center")
        else:
            ax2.text(tail_err[i] + 0.85, y2[i], tail_labels[i], fontsize=6.5, color=CRIMSON, fontweight="bold", ha="left", va="center")

    ax2.set_xlim(0, 62.0)
    ax2.set_ylim(-0.65, 5.10)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(categories, fontsize=8.1, fontweight="bold", color=INK)
    ax2.set_xlabel("Error (% MAPE / MAE Across 770 Workloads)", fontsize=8.4, labelpad=1.5)
    ax2.set_title("(b) Headline <10% Accuracy vs. Bounded Tail Regimes", fontsize=9.2, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "x")
    ax2.legend(loc="lower right", fontsize=6.0, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.18, labelspacing=0.14)
    fig.subplots_adjust(left=0.265, right=0.985, top=0.935, bottom=0.10)

    save_pdf(fig, "fig_app_a02_throughput_scope.pdf")


# -----------------------------------------------------------------------------
# A-03: Worked rt_t vs RD_t Walkthrough (Thesis Table 2.1) & HRD Failure
# -----------------------------------------------------------------------------
def gen_a03_rt_vs_rd() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(3.95, 3.65), gridspec_kw={"height_ratios": [1.14, 0.94], "hspace": 0.42}
    )

    trace = ["A", "B", "C", "A", "B", "D", "A", "C"]
    colors = {"A": NAVY, "B": TEAL, "C": ORANGE, "D": PURPLE}
    xs = np.arange(1, 9)

    ax1.set_xlim(0.35, 8.65)
    ax1.set_ylim(-1.42, 2.02)
    ax1.axis("off")
    ax1.set_title("(a) Table 2.1 Trace (n = 8): Reuse Time rt vs. Stack Distance RD", fontsize=9.64, pad=2, loc="left", color=NAVY)

    ax1.plot([0.7, 8.3], [0.12, 0.12], color=BORDER, lw=1.4, zorder=1)

    for t, blk in zip(xs, trace):
        c = colors[blk]
        box = FancyBboxPatch(
            (t - 0.27, -0.15), 0.54, 0.54,
            boxstyle="round,pad=0.03,rounding_size=0.08",
            fc=c, ec="white", lw=1.0, zorder=4
        )
        ax1.add_patch(box)
        ax1.text(t, 0.12, blk, color="white", fontweight="bold", fontsize=10.13, ha="center", va="center", zorder=5)
        ax1.text(t, -0.36, f"t={t}", color=SLATE, fontsize=8.18, fontweight="bold", ha="center", va="center")

    arc1 = FancyArrowPatch((1.05, 0.43), (3.95, 0.43), connectionstyle="arc3,rad=-0.40",
                           arrowstyle="->,head_width=2.8,head_length=3.3", color=NAVY, lw=1.3, zorder=3)
    ax1.add_patch(arc1)
    ax1.text(2.5, 1.05, "rt = 2 · RD = 2\n{B, C}", fontsize=7.92, fontweight="bold", color=NAVY,
             ha="center", va="center", bbox=dict(boxstyle="round,pad=0.15", fc=SOFT_BLUE, ec=NAVY, lw=0.55))

    arc2 = FancyArrowPatch((4.05, 0.43), (6.95, 0.43), connectionstyle="arc3,rad=-0.40",
                           arrowstyle="->,head_width=2.8,head_length=3.3", color=TEAL, lw=1.3, zorder=3)
    ax1.add_patch(arc2)
    ax1.text(5.5, 1.05, "rt = 2 · RD = 2\n{B, D}", fontsize=7.92, fontweight="bold", color=TEAL,
             ha="center", va="center", bbox=dict(boxstyle="round,pad=0.15", fc=SOFT_TEAL, ec=TEAL, lw=0.55))

    arc3 = FancyArrowPatch((3.0, -0.50), (8.0, -0.50), connectionstyle="arc3,rad=0.18",
                           arrowstyle="->,head_width=3.0,head_length=3.6", color=CRIMSON, lw=1.55, zorder=3)
    ax1.add_patch(arc3)
    ax1.text(5.5, -1.14, "t=3→8 (C): rt = 4 refs ≠ RD = 3 distinct {A,B,D}",
             fontsize=7.59, fontweight="bold", color=CRIMSON, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.17", fc=SOFT_RED, ec=CRIMSON, lw=0.6))

    ax1.text(4.5, 1.76, "rt: O(1)/acc + O(N) pass  |  RD: O(log M)/acc tree",
             fontsize=7.65, fontweight="bold", color=SLATE, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", fc=SOFT_SLATE, ec=BORDER, lw=0.55))

    # Bottom panel: Why uncoupled HRD fails in BOTH Part II and Part I
    regimes = [
        "Part II Uncore\nL1 MAE",
        "Part II Uncore\nL2 Miss",
        "Part I SM86\nSector MRC",
        "Part I SM120\nSector MRC",
    ]
    x = np.arange(len(regimes))
    w = 0.34
    hrd_err = [12.3, 32.9, 16.72, 18.17]
    ours_err = [2.0, 6.7, 0.44, 0.41]

    b1 = ax2.bar(x - w / 2, hrd_err, width=w, color="#FCA5A5", edgecolor=CRIMSON, lw=0.65, label="Uncoupled HRD / Warp-Tick")
    b2 = ax2.bar(x + w / 2, ours_err, width=w, color=TEAL, edgecolor=DEEP_NAVY, lw=0.65, label="Coupled Locality (Ours)")

    for idx_b, (rect, val) in enumerate(zip(b1, hrd_err)):
        fmt_h = f"{val:.2f}" if idx_b >= 2 else f"{val:.1f}"
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.65, fmt_h, ha="center", va="bottom",
                 fontsize=7.1, fontweight="bold", color=CRIMSON)
    for rect, val in zip(b2, ours_err):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.65, f"{val:.2f}" if val < 1 else f"{val:.1f}",
                 ha="center", va="bottom", fontsize=7.1, fontweight="bold", color=TEAL)

    ax2.text(2.45, 29.2, "38–44× lower GPU err\n6.2× lower CPU L1 err",
             fontsize=6.85, fontweight="bold", color=TEAL, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", fc=SOFT_TEAL, ec=TEAL, lw=0.55))

    ax2.set_ylim(0, 46.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels(regimes, fontsize=7.05, fontweight="bold", color=INK)
    ax2.set_ylabel("Miss-Ratio Error (pp)", fontsize=8.91)
    ax2.set_title("(b) Uncoupled HRD / Warp-Tick vs. Coupled Locality", fontsize=9.64, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "y")
    ax2.legend(loc="upper right", fontsize=6.9, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.20, labelspacing=0.14)
    fig.subplots_adjust(left=0.14, right=0.985, top=0.94, bottom=0.12)
    ax1.set_position([0.015, 0.525, 0.97, 0.425])

    save_pdf(fig, "fig_app_a03_rt_vs_rd.pdf")


# -----------------------------------------------------------------------------
# A-04: Practitioner Decision Guide & Orthogonal Multiplicative Composition
# -----------------------------------------------------------------------------
def _draw_stage_box(ax: plt.Axes, x: float, y: float, w: float, h: float,
                    title: str, sub: str, fc: str, ec: str, title_color: str = "white", muted: bool = False) -> None:
    body = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.035",
                          fc=fc, ec=BORDER if muted else ec, lw=0.65 if muted else 1.0, zorder=3)
    ax.add_patch(body)
    hdr_h = h * 0.38
    hdr = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.012,rounding_size=0.03",
                         fc="#94A3B8" if muted else ec, ec="#94A3B8" if muted else ec, lw=0.5, zorder=4)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hdr_h / 2, title, color=title_color, fontsize=6.15,
            fontweight="bold", ha="center", va="center", zorder=5)
    ax.text(x + w / 2, y + (h - hdr_h) / 2, sub, color=SLATE if muted else INK,
            fontsize=5.85, fontweight="bold" if not muted else "normal",
            ha="center", va="center", zorder=5, linespacing=1.18)


def gen_a04_composition() -> None:
    fig, ax = plt.subplots(figsize=(4.45, 3.95))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 9.05)
    ax.axis("off")

    lanes = [
        {
            "y": 6.18,
            "tag": "1. Out-of-Order CPU Stack (Validated Part III)",
            "tag_c": NAVY,
            "b1": ("SimPoint / LoopPoint", "Outer sampling\n4.3–10× macro", SOFT_SLATE, SLATE, True),
            "op": "×",
            "b2": ("VitaBeta (Ours)", "Intra-slice PELT\n3.9–9.2× 1C · 5.6× 4C", SOFT_TEAL, TEAL, False),
            "out": ("23.91× Net Speedup", "9.6% 4C gem5 err\n<4.5% 1C @ 4×", SOFT_WARN, ORANGE, False),
        },
        {
            "y": 3.12,
            "tag": "2. Multi-SM GPU Core & Cache DSE (Part I + §6.4)",
            "tag_c": TEAL,
            "b1": ("Wave Pruning (§6.4)", "CTA wave & launch\ncount reduction", SOFT_SLATE, SLATE, True),
            "op": "×",
            "b2": ("GPUsim + HOTL (Ours)", "21.3× PDES engine\nOnline Sectored MRC", SOFT_TEAL, TEAL, False),
            "out": ("100×+ DSE (§6.4)", "<10% IPC error\n0.41 pp Sector MRC", SOFT_WARN, ORANGE, False),
        },
        {
            "y": 0.08,
            "tag": "3. Cross-Vendor IP-Bound Synthesis (Part II + §6.4)",
            "tag_c": ORANGE,
            "b1": ("IP-Bound Trace", "x86 / CUDA binary\nunder IP restriction", SOFT_SLATE, SLATE, True),
            "op": "→",
            "b2": ("Tab-RD (Ours)", "(Op,Size,PC,RD≤64)\n64-slot stack walk", SOFT_BLUE, NAVY, False),
            "out": ("N = 1 Trace Proxy", "0 IP / addr leak\n10× shorter gem5", SOFT_TEAL, TEAL, False),
        },
    ]

    for lane in lanes:
        y = lane["y"]
        ax.text(0.08, y + 2.45, lane["tag"], fontsize=8.11, fontweight="bold", color=lane["tag_c"], ha="left", va="center")
        _draw_stage_box(ax, 0.04, y, 3.04, 2.12, lane["b1"][0], lane["b1"][1], lane["b1"][2], lane["b1"][3], muted=lane["b1"][4])
        ax.text(3.25, y + 1.06, lane["op"], fontsize=11.0, fontweight="bold", color=lane["tag_c"], ha="center", va="center")
        _draw_stage_box(ax, 3.44, y, 3.16, 2.12, lane["b2"][0], lane["b2"][1], lane["b2"][2], lane["b2"][3], muted=lane["b2"][4])
        arr = FancyArrowPatch((6.62, y + 1.06), (6.92, y + 1.06), arrowstyle="->,head_width=2.8,head_length=3.1",
                              color=lane["out"][3], lw=1.35)
        ax.add_patch(arr)
        _draw_stage_box(ax, 6.94, y, 3.02, 2.12, lane["out"][0], lane["out"][1], lane["out"][2], lane["out"][3], muted=lane["out"][4])

    save_pdf(fig, "fig_app_a04_composition.pdf")


# -----------------------------------------------------------------------------
# A-05: DQ-1 Flagship — GPUsim Locality Baseline Fairness (ZERO CLONES!)
# -----------------------------------------------------------------------------
def gen_a05_dq1_fairness() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(3.95, 3.68), gridspec_kw={"height_ratios": [1.04, 1.10], "hspace": 0.38}
    )

    # Top subplot: Zero clone boxes! Use [Tag 0 + 32B] -> [...] -> [Tag 7 + 32B]
    ax1.set_xlim(0, 10.0)
    ax1.set_ylim(0, 4.75)
    ax1.axis("off")
    ax1.set_title("(a) Why Flat-32B Fails Under BOTH Normalizations (C = 256B)",
                  fontsize=9.3, pad=2, loc="left", color=NAVY)

    # Row 1: Physical Hardware (c = 2 line tags x 4x32B sectors — collapsed cleanly!)
    r1_bg = FancyBboxPatch((0.04, 3.22), 9.92, 1.34, boxstyle="round,pad=0.02,rounding_size=0.08",
                           fc=SOFT_TEAL, ec=TEAL, lw=0.95)
    ax1.add_patch(r1_bg)
    ax1.text(0.16, 4.14, "Sectored L1 (c=2):", fontsize=7.3, fontweight="bold", color=TEAL)
    ax1.text(0.16, 3.55, "2 Line Tags · 4×32B", fontsize=6.8, color=INK, fontweight="bold")

    # Tag A: compact metadata badge [Tag A] + explicit 4 sectors [s0:1] [s1:1] [s2:0] [s3:0], Tag B compact
    ax1.add_patch(FancyBboxPatch((3.32, 3.44), 0.86, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc=NAVY, ec=NAVY, lw=0.6))
    ax1.text(3.75, 3.89, "Tag A", color="white", fontsize=6.35, fontweight="bold", ha="center", va="center")
    for s_idx, (sx, is_val) in enumerate([(4.28, True), (5.00, True), (5.72, False), (6.44, False)]):
        ax1.add_patch(FancyBboxPatch((sx, 3.44), 0.65, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05",
                                     fc=TEAL if is_val else "white", ec=TEAL, lw=0.6))
        ax1.text(sx + 0.325, 3.89, f"s{s_idx}\n{'1' if is_val else '0'}",
                 color="white" if is_val else MUTED, fontsize=6.5, fontweight="bold", ha="center", va="center", linespacing=0.95)

    ax1.add_patch(FancyBboxPatch((7.22, 3.44), 2.62, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc="white", ec=NAVY, lw=0.65))
    ax1.text(8.53, 3.89, "Tag B + s0..s3\n(2nd 128B Line)", color=NAVY, fontsize=6.5, fontweight="bold", ha="center", va="center", linespacing=0.95)

    # Row 2: Equal-Byte Flat-32B — Collapsed [Tag 0 + 32B] -> [...] -> [Tag 7 + 32B]!
    r2_bg = FancyBboxPatch((0.04, 1.63), 9.92, 1.34, boxstyle="round,pad=0.02,rounding_size=0.08",
                           fc=SOFT_RED, ec=CRIMSON, lw=0.85)
    ax1.add_patch(r2_bg)
    ax1.text(0.16, 2.55, "1. Equal-Byte 32B:", fontsize=7.2, fontweight="bold", color=CRIMSON)
    ax1.text(0.16, 1.96, "4c = 8 bogus tags!", fontsize=6.8, color=INK, fontweight="bold")

    ax1.add_patch(FancyBboxPatch((3.32, 1.85), 1.82, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc="white", ec=CRIMSON, lw=0.75))
    ax1.text(4.23, 2.30, "Tag 0 + 32B\n(Unsect.)", color=CRIMSON, fontsize=6.4, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax1.text(5.46, 2.30, "···", color=CRIMSON, fontsize=9.2, fontweight="bold", ha="center", va="center")
    ax1.add_patch(FancyBboxPatch((5.78, 1.85), 1.26, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc="white", ec=CRIMSON, lw=0.75))
    ax1.text(6.41, 2.30, "Tag 7\n+ 32B", color=CRIMSON, fontsize=6.5, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax1.text(8.54, 2.30, "25.0 pp Error\n(4× extra tags)", color=CRIMSON, fontsize=7.0, fontweight="bold", ha="center", va="center", linespacing=1.0)

    # Row 3: Equal-Tag Flat-32B (c = 2 tags -> 64B only!)
    r3_bg = FancyBboxPatch((0.04, 0.04), 9.92, 1.34, boxstyle="round,pad=0.02,rounding_size=0.08",
                           fc=SOFT_WARN, ec=ORANGE, lw=0.85)
    ax1.add_patch(r3_bg)
    ax1.text(0.16, 0.96, "2. Equal-Tag 32B:", fontsize=7.2, fontweight="bold", color=ORANGE)
    ax1.text(0.16, 0.37, "c = 2 tags (64B)", fontsize=6.8, color=INK, fontweight="bold")

    ax1.add_patch(FancyBboxPatch((3.32, 0.26), 1.38, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc="white", ec=ORANGE, lw=0.75))
    ax1.text(4.01, 0.71, "Tag 0\n+ 32B", color=ORANGE, fontsize=6.55, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax1.add_patch(FancyBboxPatch((4.84, 0.26), 1.38, 0.90, boxstyle="round,pad=0.01,rounding_size=0.05", fc="white", ec=ORANGE, lw=0.75))
    ax1.text(5.53, 0.71, "Tag 1\n+ 32B", color=ORANGE, fontsize=6.55, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax1.text(8.12, 0.71, "192B (75%) Lost!\nSelf-evicts 128B warp",
             color=ORANGE, fontsize=6.6, fontweight="bold", ha="center", va="center", linespacing=1.0)

    # Bottom subplot: 6-scheme Fairness Audit
    methods = [
        "Exact Tree (Olken)",
        "Sectored HOTL (Ours)",
        "Warp-Tick 128B Ctrl",
        "Warp-Tick Naive (Δt=1)",
        "Flat-32B / Indep. HRD",
        "Flat-128B Whole-Line",
    ]
    sm86_mae = [0.00, 0.44, 15.65, 16.72]
    sm120_mae = [0.00, 0.41, 19.56, 18.17]
    trace_mae = [25.0, 41.7]

    y_corp = np.arange(4)
    y_tr = np.array([4, 5])
    y = np.arange(len(methods))
    bh = 0.35

    ax2.axhspan(0.52, 1.48, color=SOFT_TEAL, alpha=0.92, zorder=0)
    ax2.barh(y_corp + bh / 2, sm86_mae, height=bh, color=NAVY, alpha=0.82, label="SM86 (286 wklds)", zorder=3)
    ax2.barh(y_corp - bh / 2, sm120_mae, height=bh, color=ORANGE, alpha=0.82, label="SM120 (339 wklds)", zorder=3)
    ax2.barh([1 + bh / 2], [0.44], height=bh, color=TEAL, zorder=4)
    ax2.barh([1 - bh / 2], [0.41], height=bh, color=TEAL, alpha=0.82, zorder=4)
    ax2.barh(y_tr, trace_mae, height=0.52, color="#FCA5A5", hatch="//", edgecolor=CRIMSON, lw=0.6,
             label="Worked c=2 Trace", zorder=3)

    notes = [
        "0.00 pp ref (10–20×)",
        "0.44 / 0.41 pp (+2%)",
        "15.65 / 19.56 pp Line",
        "16.72 / 18.17 pp Sec",
        "25.0 pp (4c bogus tags)",
        "41.7 pp (v = 1111)",
    ]
    xmax_all = [0.00, 0.44, 19.56, 18.17, 25.0, 41.7]
    for i in range(len(methods)):
        xmax = xmax_all[i]
        c_txt = TEAL if i == 1 else (SLATE if i == 0 else CRIMSON)
        ax2.text(xmax + 0.8, y[i], notes[i], va="center", ha="left", fontsize=7.19,
                 fontweight="bold" if i in (0, 1) else "normal", color=c_txt)

    ax2.set_xlim(0, 96.0)
    ax2.set_yticks(y)
    ax2.set_yticklabels(methods, fontsize=8.0, fontweight="bold", color=INK)
    ax2.set_xlabel("MRC Error (pp)", fontsize=8.4, labelpad=1.5)
    ax2.set_title("(b) Controlled Fairness Audit Across All 6 Schemes", fontsize=9.3, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "x")
    ax2.legend(loc="lower right", fontsize=6.15, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.18, labelspacing=0.14)
    fig.subplots_adjust(left=0.33, right=0.985, top=0.94, bottom=0.10)
    ax1.set_position([0.015, 0.545, 0.97, 0.405])

    save_pdf(fig, "fig_app_a05_dq1_fairness.pdf")


# -----------------------------------------------------------------------------
# A-06: Online Sectored HOTL Theory — Finite-Trace Monotonicity & 64-Bin Exactness
# -----------------------------------------------------------------------------
def _load_mrc_curves() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    caps_default = np.array([1, 2, 4, 8, 16, 32, 64, 128, 224, 256, 512, 768, 896, 960, 1024, 2048], dtype=float)
    sm86_exact = np.array([0.9152, 0.7312, 0.7052, 0.6163, 0.6124, 0.5960, 0.5944, 0.5942, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674])
    sm86_hotl = np.array([0.9284, 0.7467, 0.7297, 0.6400, 0.6170, 0.5973, 0.5943, 0.5942, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674, 0.5674])
    sm120_exact = np.array([0.9628, 0.9397, 0.9227, 0.9186, 0.8927, 0.8910, 0.8893, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881])
    sm120_hotl = np.array([0.9715, 0.9482, 0.9310, 0.9244, 0.8965, 0.8921, 0.8895, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881, 0.8881])

    try:
        p86 = MRC_DATA_DIR / "sm86_coalesced_mrc_report.json"
        p120 = MRC_DATA_DIR / "sm120_coalesced_mrc_report.json"
        if p86.exists() and p120.exists():
            d86 = json.loads(p86.read_text())
            d120 = json.loads(p120.read_text())
            caps = np.array(d86["capacity_lines"][1:17], dtype=float)
            h86 = d86["reuse_interval_hotl"]
            h120 = d120["reuse_interval_hotl"]
            sm86_exact = np.array(h86["exact_sector_miss_references"][1:17], dtype=float) / h86["sector_references"]
            sm86_hotl = np.array(h86["sector_miss_references"][1:17], dtype=float) / h86["sector_references"]
            sm120_exact = np.array(h120["exact_sector_miss_references"][1:17], dtype=float) / h120["sector_references"]
            sm120_hotl = np.array(h120["sector_miss_references"][1:17], dtype=float) / h120["sector_references"]
            return caps, sm86_exact * 100.0, sm86_hotl * 100.0, sm120_exact * 100.0, sm120_hotl * 100.0
    except Exception:
        pass
    return caps_default, sm86_exact * 100.0, sm86_hotl * 100.0, sm120_exact * 100.0, sm120_hotl * 100.0


def gen_a06_hotl_theory() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(3.95, 3.65), gridspec_kw={"height_ratios": [1.0, 1.06], "hspace": 0.46}
    )

    w_steps = np.array([1, 2, 3, 4, 5])
    delta_fp = np.array([0.40, 0.10, 1.0 / 6.0, 1.0 / 3.0, 1.00]) * 100.0
    c_steps = np.array([1, 2, 3, 4, 5])
    gpusim_monotone = np.array([50.0, 50.0, 50.0, 50.0, 50.0])

    ax1.plot(w_steps, delta_fp, color=CRIMSON, lw=1.8, ls="--", marker="s", ms=4.2,
             label="Classic Finite Δfp(w) [Non-Monotone]")
    ax1.plot(c_steps, gpusim_monotone, color=TEAL, lw=2.1, marker="o", ms=4.3,
             label="Fill-Time $\\widehat{\\mathrm{mr}}(c)$ & Exact LRU (50%)")

    label_coords = [
        (1.04, 24.5, "40%"),
        (2.00, 18.0, "10%"),
        (2.96, 24.5, "16.7%"),
        (3.84, 36.5, "33.3%"),
        (4.60, 96.5, "100%"),
    ]
    for lx, ly, ltxt in label_coords:
        ax1.text(lx, ly, ltxt, fontsize=7.66, fontweight="bold", color=CRIMSON, ha="center")

    ax1.annotate(
        "Shrinking (n−w)\njumps to 100%!",
        xy=(4.35, 56.0),
        xytext=(2.35, 64.0),
        fontsize=7.72,
        fontweight="bold",
        color=CRIMSON,
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85),
        bbox=dict(boxstyle="round,pad=0.17", fc=SOFT_RED, ec=CRIMSON, lw=0.55),
    )
    ax1.text(5.12, 8.0, "0 / 23,950 violations", fontsize=7.66, fontweight="bold",
             color=TEAL, ha="right", va="bottom", bbox=dict(boxstyle="round,pad=0.16", fc=SOFT_TEAL, ec=TEAL, lw=0.55))

    ax1.set_xlim(0.75, 5.25)
    ax1.set_ylim(0, 128)
    ax1.set_xticks([1, 2, 3, 4, 5])
    ax1.set_xticklabels(["w,c = 1", "2", "3", "4", "5"], fontsize=8.17)
    ax1.set_ylabel("Miss Ratio (%)", fontsize=9.03)
    ax1.set_title("(a) Trace <B,A,A,A,A,C>: Finite $\\Delta\\mathrm{fp}(w)$ vs. Monotone $\\widehat{\\mathrm{mr}}(c)$", fontsize=9.52, pad=4, loc="left", color=NAVY)
    clean_ax(ax1, "both")
    ax1.legend(loc="upper left", fontsize=7.39, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.20, labelspacing=0.14)

    # Bottom panel: SM86 & SM120 Sector MRC (128B .. 256 KiB)
    caps_lines, s86_ex, s86_ho, s120_ex, s120_ho = _load_mrc_curves()
    caps_kib = caps_lines * 0.125

    ax2.plot(caps_kib, s120_ex, color=ORANGE, lw=1.9, label="SM120 Exact LRU")
    ax2.plot(caps_kib, s120_ho, color=DEEP_NAVY, lw=1.35, ls="--", marker="^", ms=3.4, markevery=2,
             label="SM120 HOTL (0.41 pp)")
    ax2.plot(caps_kib, s86_ex, color=NAVY, lw=1.9, label="SM86 Exact LRU")
    ax2.plot(caps_kib, s86_ho, color=TEAL, lw=1.45, ls="--", marker="o", ms=3.4, markevery=2,
             label="SM86 HOTL (0.44 pp)")

    ax2.axvline(128.0, color=SLATE, lw=1.0, ls=":")
    ax2.text(114.0, 51.2, "128 KiB\nPhysical L1", fontsize=7.0, fontweight="bold", color=SLATE,
             ha="right", va="center", bbox=dict(boxstyle="round,pad=0.11", fc="white", ec=BORDER, lw=0.5))

    ax2.set_xscale("log", base=2)
    ax2.set_xlim(0.10, 360.0)
    ax2.set_ylim(44, 102)
    ax2.set_xticks([0.125, 0.5, 2, 8, 32, 128, 256])
    ax2.set_xticklabels(["128B", "512B", "2K", "8K", "32K", "128K", "256K"], fontsize=7.15)
    ax2.set_xlabel("Sectored L1 Capacity (128B Lines: 1 Tag + 4×32B)", fontsize=8.35, labelpad=1.5)
    ax2.set_ylabel("Sector Miss (%)", fontsize=9.03)
    ax2.set_title("(b) Empirical L1 Sector MRC (128B–256KiB)", fontsize=9.46, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "both")
    ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.61), fontsize=6.4, frameon=True, facecolor="white", edgecolor=BORDER, ncol=2, columnspacing=0.50, handlelength=1.1, borderpad=0.18)
    fig.subplots_adjust(left=0.145, right=0.985, top=0.935, bottom=0.10)

    save_pdf(fig, "fig_app_a06_hotl_theory.pdf")


# -----------------------------------------------------------------------------
# A-07: Theorem 3.5.1 Coupled Path-Max Proof & Theorem 3.5.2 Batch Envelope
# -----------------------------------------------------------------------------
def gen_a07_theorems() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(3.95, 3.65), gridspec_kw={"height_ratios": [1.08, 0.98], "hspace": 0.42}
    )

    ax1.set_xlim(0, 10.0)
    ax1.set_ylim(0, 4.9)
    ax1.axis("off")
    ax1.set_title("(a) Non-Inclusion Witness <A0, B0, C0, A2, A0> (c = 2 Lines)",
                  fontsize=9.35, pad=2, loc="left", color=NAVY)

    # Principle 2: Mute setup steps t=1 & t=4; spotlight ONLY t=2,3 (Eviction Reset) & t=5 (Path-Max)!
    steps = [
        (0.06, 1.82, "t=1: A0", "Cold Alloc", "A[1000]", "Miss", SOFT_SLATE, "#94A3B8"),
        (2.10, 2.38, "t=2,3: B0,C0", "Evicts Tag A!", "A → v = 0000\n(s0 wiped!)", "$\\mathrm{rd}_{\\mathrm{line}} = 2$", SOFT_RED, CRIMSON),
        (4.70, 1.84, "t=4: A2", "Re-alloc A", "A[0010]\n(s0 = 0)", "Miss (s2)", SOFT_SLATE, "#94A3B8"),
        (6.76, 3.18, "t=5: Req A0", "Path-Max Delta", "$\\mathrm{SD}_{\\mathrm{line}} = 0$\n$d_{\\mathrm{fill}}(s_0) = 2$", "HRD: False HIT\nOurs: max=2 MISS", SOFT_TEAL, TEAL),
    ]

    for idx, (sx, bw, hdr, sub, body, foot, fc, ec) in enumerate(steps):
        is_mute = (ec == "#94A3B8")
        card = FancyBboxPatch((sx, 0.22), bw, 4.34, boxstyle="round,pad=0.015,rounding_size=0.08",
                              fc=fc, ec=BORDER if is_mute else ec, lw=0.7 if is_mute else 1.05)
        ax1.add_patch(card)
        hbar = FancyBboxPatch((sx, 3.86), bw, 0.70, boxstyle="round,pad=0.015,rounding_size=0.06",
                              fc=ec, ec=ec, lw=0.6)
        ax1.add_patch(hbar)
        ax1.text(sx + bw / 2, 4.21, hdr, color="white", fontsize=7.85, fontweight="bold", ha="center", va="center")
        ax1.text(sx + bw / 2, 3.42, sub, color=SLATE if is_mute else ec, fontsize=7.66, fontweight="bold", ha="center", va="center")
        ax1.text(sx + bw / 2, 2.24, body, color=SLATE if is_mute else INK, fontsize=7.46,
                 fontweight="normal" if is_mute else "bold", ha="center", va="center", linespacing=1.22)
        ax1.text(sx + bw / 2, 0.80, foot, color=SLATE if is_mute else ec, fontsize=7.39, fontweight="bold", ha="center", va="center", linespacing=1.15)
        if idx < 3:
            nx = steps[idx + 1][0]
            arr = FancyArrowPatch((sx + bw + 0.02, 2.38), (nx - 0.02, 2.38),
                                  arrowstyle="->,head_width=2.5,head_length=2.8", color=SLATE, lw=1.05)
            ax1.add_patch(arr)

    groups = [
        "Perm. Bound\nMean Spread",
        "Sectored HOTL\nMAE (Ours)",
        "Perm. Bound\nWorst Launch",
        "Naive Warp-Tick\nMRC Error",
    ]
    xg = np.arange(len(groups))
    w = 0.34
    v_sm86 = [0.30, 0.44, 2.52, 16.72]
    v_sm120 = [0.40, 0.41, 3.07, 18.17]

    b86 = ax2.bar(xg - w / 2, v_sm86, width=w, color=["#94A3B8", TEAL, "#94A3B8", "#FCA5A5"], edgecolor=INK, lw=0.45)
    b120 = ax2.bar(xg + w / 2, v_sm120, width=w, color=["#CBD5E1", ORANGE, "#CBD5E1", "#FCA5A5"], hatch="//", edgecolor=INK, lw=0.45)

    for idx, (rect, val) in enumerate(zip(b86, v_sm86)):
        dx = -0.04 if idx == 3 else 0.0
        ax2.text(rect.get_x() + rect.get_width() / 2 + dx, val * 1.13, f"{val:.2f}", ha="center", va="bottom",
                 fontsize=6.6, fontweight="bold", color=INK)
    for idx, (rect, val) in enumerate(zip(b120, v_sm120)):
        dx = 0.04 if idx == 3 else 0.0
        ax2.text(rect.get_x() + rect.get_width() / 2 + dx, val * 1.13, f"{val:.2f}", ha="center", va="bottom",
                 fontsize=6.6, fontweight="bold", color=SLATE)

    ax2.set_yscale("log")
    ax2.set_ylim(0.15, 58.0)
    ax2.set_xticks(xg)
    ax2.set_xticklabels(groups, fontsize=6.95, fontweight="bold", color=INK)
    ax2.set_ylabel("MRC Spread / MAE (pp)", fontsize=8.66)
    ax2.set_title("(b) Intra-Warp Permutation Spread vs. Warp-Tick",
                  fontsize=9.46, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "y")

    p_86 = mpatches.Patch(facecolor=TEAL, edgecolor=INK, label="SM86 (18.3M refs)")
    p_120 = mpatches.Patch(facecolor=ORANGE, hatch="//", edgecolor=INK, label="SM120 (31.5M refs)")
    ax2.legend(handles=[p_86, p_120], loc="upper left", fontsize=7.52, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.20)
    fig.subplots_adjust(left=0.145, right=0.985, top=0.94, bottom=0.11)
    ax1.set_position([0.015, 0.535, 0.97, 0.415])

    save_pdf(fig, "fig_app_a07_theorems.pdf")


# -----------------------------------------------------------------------------
# A-08: Zero-Leakage Calibration Firewall (42 clock64() Probes -> 625 Held-Out)
# -----------------------------------------------------------------------------
def gen_a08_calibration_firewall() -> None:
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(3.40, 3.55), gridspec_kw={"height_ratios": [0.72, 1.28], "hspace": 0.42}
    )

    ax1.set_xlim(0, 10.0)
    ax1.set_ylim(0, 4.70)
    ax1.axis("off")
    ax1.set_title("(a) Zero-Leakage Calibration Audit", fontsize=9.21, pad=3, loc="left", color=NAVY)

    b_cal = FancyBboxPatch((0.04, 0.25), 4.26, 3.35, boxstyle="round,pad=0.02,rounding_size=0.10",
                           fc=SOFT_WARN, ec=ORANGE, lw=0.95)
    ax1.add_patch(b_cal)
    ax1.text(2.17, 2.85, "42 clock64() Probes", fontsize=7.3, fontweight="bold", color=ORANGE, ha="center", va="center")
    ax1.text(2.17, 1.35, "Scalar microbenchmarks\n0 corpus overlap", fontsize=6.8, color=INK, ha="center", va="center", linespacing=1.20)

    ax1.plot([4.85, 4.85], [0.15, 3.72], color=CRIMSON, lw=1.5, ls="--", zorder=2)
    ax1.text(4.85, 4.25, "FROZEN JSON", fontsize=6.6, fontweight="bold", color=CRIMSON, ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", fc=SOFT_RED, ec=CRIMSON, lw=0.55), zorder=5)
    arr = FancyArrowPatch((4.34, 1.92), (5.36, 1.92), arrowstyle="->,head_width=2.8,head_length=3.0", color=CRIMSON, lw=1.25)
    ax1.add_patch(arr)

    b_test = FancyBboxPatch((5.42, 0.25), 4.54, 3.35, boxstyle="round,pad=0.02,rounding_size=0.10",
                            fc=SOFT_TEAL, ec=TEAL, lw=0.95)
    ax1.add_patch(b_test)
    ax1.text(7.69, 2.85, "625 Held-Out Workloads", fontsize=7.0, fontweight="bold", color=TEAL, ha="center", va="center")
    ax1.text(7.69, 1.35, "471 real + 154 stress\n0 per-kernel knobs", fontsize=6.8, color=INK, ha="center", va="center", linespacing=1.20)

    suites = [
        "CUTLASS (15)",
        "FlashInfer (26)",
        "FP8/NVFP4 (35)",
        "All SM120 (339)",
        "SOL L1/L2 (195)",
        "Microbench (68)",
        "Locked SM86 (181)",
    ]
    ys = np.arange(len(suites))[::-1]
    ipc_mape = [16.37, 14.06, 10.70, 9.94, 9.71, 9.39, 9.20]
    ipc_p50 = [9.64, 11.57, 7.84, 7.33, 6.94, 6.39, 7.33]
    bar_cols = [CRIMSON, CRIMSON, ORANGE, NAVY, TEAL, TEAL, NAVY]

    ax2.axvspan(0, 10.0, color=SOFT_TEAL, alpha=0.60, zorder=0)
    ax2.axvline(10.0, color=TEAL, lw=1.15, ls="--", zorder=2)

    ax2.barh(ys, ipc_mape, height=0.58, color=bar_cols, alpha=0.92, zorder=3)
    ax2.scatter(ipc_p50, ys, marker="D", s=13, facecolor="white", edgecolor=DEEP_NAVY, linewidth=0.75, zorder=5)

    for i, (val, p50) in enumerate(zip(ipc_mape, ipc_p50)):
        lx = max(val + 0.45, 10.45)
        txt_col = CRIMSON if val >= 14.0 else (ORANGE if val > 10.0 else (NAVY if bar_cols[i] == NAVY else TEAL))
        ax2.text(lx, ys[i], f"{val:.2f}% [{p50:.2f}%]", va="center", ha="left",
                 fontsize=6.35, fontweight="bold", color=txt_col,
                 bbox=dict(boxstyle="round,pad=0.04", fc="white", ec="none", alpha=0.92), zorder=6)

    p_real = mpatches.Patch(facecolor=TEAL, alpha=0.92, label="Suite ≤10%")
    p_corp = mpatches.Patch(facecolor=NAVY, alpha=0.92, label="All SM120/86")
    p_tail = mpatches.Patch(facecolor=CRIMSON, alpha=0.92, label="Async >10%")
    p_med = mpatches.Circle((0, 0), radius=0.1, facecolor="white", edgecolor=DEEP_NAVY, label="P50 [in brackets]")

    ax2.set_xlim(0, 36.5)
    ax2.set_xticks([0, 10, 20, 30])
    ax2.set_ylim(-0.58, 6.62)
    ax2.set_yticks(ys)
    ax2.set_yticklabels(suites, fontsize=7.15, fontweight="bold", color=INK)
    ax2.set_xlabel("Elapsed IPC Mean [P50] (%)", fontsize=7.85, labelpad=1.5)
    ax2.set_title("(b) Held-Out Suite Elapsed IPC & P50", fontsize=8.65, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "x")
    from matplotlib.lines import Line2D
    p_med_d = Line2D([0], [0], marker="D", color="w", markerfacecolor="white", markeredgecolor=DEEP_NAVY, markersize=4.0, label="Elapsed P50")
    ax2.legend(handles=[p_real, p_corp, p_tail, p_med_d], loc="lower right", bbox_to_anchor=(1.01, -0.02),
               fontsize=5.65, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.15, labelspacing=0.12, handlelength=0.95)
    fig.subplots_adjust(left=0.35, right=0.985, top=0.935, bottom=0.10)
    ax1.set_position([0.015, 0.655, 0.97, 0.295])

    save_pdf(fig, "fig_app_a08_calibration_firewall.pdf")


# -----------------------------------------------------------------------------
# A-09: Per-Benchmark Throughput (KIPS), Memory RSS & Speedup Factorization
# -----------------------------------------------------------------------------
def gen_a09_speedup_rss() -> None:
    fig = plt.figure(figsize=(4.50, 3.95))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 0.96], width_ratios=[1.20, 0.90], hspace=0.48, wspace=0.36)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    kernels = ["BF16 GEMM", "BF16 RMSNorm", "BF16 SiLU", "3-Family\nGeomean"]
    xk = np.arange(len(kernels))
    w = 0.19

    k_micro = [25.2, 11.8, 58.4, 25.9]
    k_as84 = [31.1, 47.1, 108.1, 54.3]
    k_as46 = [39.9, 68.1, 148.2, 73.9]
    k_ours = [256.3, 708.4, 929.4, 552.6]

    # Principle 2: Mute baseline bars; spotlight GPUsim 84-SM!
    ax1.bar(xk - 1.5 * w, k_micro, width=w, color="#FCA5A5", edgecolor=CRIMSON, lw=0.45, label="MICRO'25 (25.9 KIPS)")
    ax1.bar(xk - 0.5 * w, k_as84, width=w, color="#94A3B8", edgecolor=SLATE, lw=0.45, label="Accel-Sim 84-SM (54.3 KIPS)")
    ax1.bar(xk + 0.5 * w, k_as46, width=w, color="#CBD5E1", edgecolor=SLATE, lw=0.45, label="Accel-Sim 46-SM (73.9 KIPS)")
    b_ours = ax1.bar(xk + 1.5 * w, k_ours, width=w, color=TEAL, edgecolor=DEEP_NAVY, lw=0.65, label="GPUsim 84-SM (552.6 KIPS)")

    speedup_lbls = ["10.2×", "59.7×", "15.9×", "21.3×"]
    for rect, val, sp in zip(b_ours, k_ours, speedup_lbls):
        ax1.text(rect.get_x() + rect.get_width() / 2, val * 1.12, f"{val:.0f}\n({sp})",
                 ha="center", va="bottom", fontsize=7.33, fontweight="bold", color=TEAL, linespacing=0.95)

    ax1.set_yscale("log")
    ax1.set_ylim(6, 48000)
    ax1.set_xticks(xk)
    ax1.set_xticklabels(kernels, fontsize=6.9, fontweight="bold", color=INK)
    ax1.set_ylabel("Throughput (KIPS)", fontsize=8.78)
    ax1.set_title("(a) 3-Family Speed (Log KIPS, 84-SM Parity)", fontsize=9.25, pad=4, loc="left", color=NAVY)
    clean_ax(ax1, "y")
    ax1.legend(loc="upper left", fontsize=7.19, frameon=True, facecolor="white", edgecolor=BORDER, ncol=2, columnspacing=0.65, handlelength=1.35, borderpad=0.20)

    stages = ["MICRO'25\nC++", "GPUsim\nΔt = 1", "GPUsim\nEvent"]
    xs = np.arange(len(stages))
    kips_fac = [25.9, 115.1, 552.6]
    cols_fac = ["#CBD5E1", NAVY, TEAL]

    bars_f = ax2.bar(xs, kips_fac, width=0.50, color=cols_fac, edgecolor=INK, lw=0.5)
    for rect, val in zip(bars_f, kips_fac):
        ax2.text(rect.get_x() + rect.get_width() / 2, val * 1.14, f"{val:.1f}",
                 ha="center", va="bottom", fontsize=7.66, fontweight="bold", color=INK)

    ax2.annotate("×4.4\nstructs", xy=(0.82, 110), xytext=(0.05, 360),
                 fontsize=7.33, fontweight="bold", color=NAVY, ha="center",
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.75))
    ax2.annotate("×4.8\nstall-skip", xy=(1.82, 520), xytext=(0.98, 920),
                 fontsize=7.33, fontweight="bold", color=TEAL, ha="center",
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.75))

    ax2.set_yscale("log")
    ax2.set_ylim(10, 3200)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(stages, fontsize=7.72, fontweight="bold", color=INK)
    ax2.set_ylabel("KIPS (Log)", fontsize=8.42)
    ax2.set_title("(b) 21.3× = 4.4× × 4.8×", fontsize=9.09, pad=4, loc="left", color=NAVY)
    clean_ax(ax2, "y")

    rss_eng = ["MICRO'25", "AccelSim", "GPUsim"]
    xr = np.arange(len(rss_eng))
    rss_vals = [641.2, 533.4, 59.4]
    bars_r = ax3.bar(xr, rss_vals, width=0.50, color=["#CBD5E1", "#94A3B8", TEAL], edgecolor=INK, lw=0.5)
    for i, (rect, val) in enumerate(zip(bars_r, rss_vals)):
        lbl = f"{val:.0f}" if i < 2 else "59.4\n(10.8×↓)"
        ax3.text(rect.get_x() + rect.get_width() / 2, val + 18, lbl,
                 ha="center", va="bottom", fontsize=7.59, fontweight="bold",
                 color=TEAL if i == 2 else SLATE, linespacing=0.95)

    ax3.set_ylim(0, 810)
    ax3.set_xticks(xr)
    ax3.set_xticklabels(rss_eng, fontsize=6.1, fontweight="bold", color=INK, rotation=10, ha="center")
    ax3.set_ylabel("Peak RSS (MiB)", fontsize=8.42)
    ax3.set_title("(c) Host Memory RSS", fontsize=9.09, pad=4, loc="left", color=NAVY)
    clean_ax(ax3, "y")

    save_pdf(fig, "fig_app_a09_speedup_rss.pdf")


def main() -> None:
    apply_style()
    gen_a01_breakeven()
    gen_a02_throughput_scope()
    gen_a03_rt_vs_rd()
    gen_a04_composition()
    gen_a05_dq1_fairness()
    gen_a06_hotl_theory()
    gen_a07_theorems()
    gen_a08_calibration_firewall()
    gen_a09_speedup_rss()
    print("All 9 figures (A-01 .. A-09) regenerated cleanly.")


if __name__ == "__main__":
    main()
