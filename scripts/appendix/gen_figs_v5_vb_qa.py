#!/home/jakeshea/isca/.venv-plots/bin/python3
"""Generate publication-grade vector figures for V5 Final Defense Appendix:
Cross-Thesis (`A-CT1`), Part III · VitaBeta (`A-VB1..5`), Chair Foundations (`A-BC1..2`),
and Restored/Upgraded VitaBeta & Cross-Thesis Archive Plates (`v5_appx_vb_*.pdf`).

Strict Ownership & Hygiene Gates:
  - Emits ONLY `figures/appendix/fig_app_{ct,vb,abc}_*.pdf` (+ literal `#135` aliases
    `fig_app_{act1,avb1..5,abc1..2}.pdf`) and `figures/appendix/v5_appx_vb_*.pdf`,
    plus 150-DPI PNGs in `/tmp/v5_vb_qa_png/`.
  - Enforces 0 Type-3 fonts (`pdf.fonttype = 42`), 0 clipping/overlap, 0 ASCII arrows,
    0 banned Appendix tokens (`audit_appendix_quality.py`), and 100% ground-truth numbers
    from `vitabeta.tex` (Thesis Ch. 4), `00_vitabeta`, and `03_BASIC_CONCEPTS_QA.md`.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

# Auto-reexec into the plotting virtualenv if invoked with system python3
_VENV_PY = Path("/home/jakeshea/isca/.venv-plots/bin/python3")
try:
    import matplotlib as mpl  # noqa: F401
    import numpy as np  # noqa: F401
except ImportError:
    if _VENV_PY.exists() and Path(sys.prefix) != _VENV_PY.parent.parent:
        os.execv(str(_VENV_PY), [str(_VENV_PY), *sys.argv])
    raise

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot_style import (  # noqa: E402
    BLUE,
    BORDER,
    CRIMSON,
    DEEP_NAVY,
    INK,
    LIGHT_BG,
    MUTED,
    NAVY,
    ORANGE,
    SLATE,
    SOFT_BLUE,
    SOFT_RED,
    SOFT_SLATE,
    SOFT_TEAL,
    SOFT_WARN,
    TEAL,
    apply_style,
    clean_ax,
)

FINAL_ROOT = Path(__file__).resolve().parents[2]
OUT_FIG_DIR = FINAL_ROOT / "figures" / "appendix"
PNG_DIR = Path("/tmp/v5_vb_qa_png")

DTEAL = "#065F46"
DORANGE = "#9A3412"
DRED = "#991B1B"
AMBER = "#D97706"
PALE_BLUE = "#DBEAFE"
PALE_TEAL = "#D1FAE5"
PALE_AMBER = "#FEF3C7"
PALE_RED = "#FEE2E2"

# Exact banned token lists from scripts/audit_appendix_quality.py
BANNED_GLOBAL_SUBSTRS = [
    "firewall",
    "splicing",
    "spliced",
    "splice",
    "unblur",
    "seam physics",
    "privacy-safe",
    "0.319",
    "VitaBeta-alpha",
    "VitaBeta-beta",
    "PolyBench",
    "Rodinia",
    "Pannotia",
    "llm.c",
    "BRITS",
    "LightGBM",
    "512-Bin",
    "512-bin",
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
]

BANNED_VB_SLICE_SUBSTRS = [
    "Table 5.",
    "Tables 5.",
    "Fig. 5.",
    "Figs. 5.",
    "Eq. 5.",
    "§5.",
    "Chapter 5",
    "Ch. 5",
]

ASCII_ARROWS = ["->", "<-", "<->", "=>"]


def configure_mathtext() -> None:
    apply_style()
    mpl.rcParams["mathtext.fontset"] = "dejavusans"
    mpl.rcParams["mathtext.default"] = "regular"


def save_and_verify(
    fig: plt.Figure,
    primary_name: str,
    alias_name: str | None = None,
    is_vb_slice: bool = False,
    pad_inches: float = 0.035,
) -> list[Path]:
    """Save vector PDF, optionally copy to alias, render 150-DPI PNG, and audit fonts/text."""
    OUT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    out_path = OUT_FIG_DIR / primary_name
    fig.savefig(out_path, format="pdf", bbox_inches="tight", pad_inches=pad_inches)
    plt.close(fig)

    written = [out_path]
    if alias_name and alias_name != primary_name:
        alias_path = OUT_FIG_DIR / alias_name
        shutil.copy2(out_path, alias_path)
        written.append(alias_path)

    _audit_pdf(out_path, is_vb_slice=is_vb_slice)

    png_prefix = PNG_DIR / out_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(out_path), str(png_prefix)],
        check=True,
    )
    print(f"  [OK] {out_path.name}" + (f" (+ {alias_name})" if alias_name else "") + " [Type3=0]")
    return written


def _audit_pdf(pdf_path: Path, is_vb_slice: bool = False) -> None:
    fonts_out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
    type3 = sum(1 for ln in fonts_out.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type-3 font detected in {pdf_path.name}!\n{fonts_out}")

    txt = subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
    flat = " ".join(txt.split())
    for bad in BANNED_GLOBAL_SUBSTRS:
        if bad.lower() in flat.lower():
            raise RuntimeError(f"Banned token {bad!r} found in {pdf_path.name}!")
    if is_vb_slice:
        for bad_vb in BANNED_VB_SLICE_SUBSTRS:
            if bad_vb in flat:
                raise RuntimeError(f"Banned VitaBeta token {bad_vb!r} found in {pdf_path.name}!")
    for arr in ASCII_ARROWS:
        if arr in flat:
            raise RuntimeError(f"ASCII arrow {arr!r} found in {pdf_path.name}!")


def rbox(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    fc: str = "white",
    ec: str = BORDER,
    lw: float = 0.85,
    r: float = 1.4,
    ls: str = "-",
    alpha: float = 1.0,
    zorder: int = 2,
) -> FancyBboxPatch:
    p = FancyBboxPatch(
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
    ax.add_patch(p)
    return p


def hdr_strip(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    fc: str = SOFT_BLUE,
    tc: str = NAVY,
    accent: str = NAVY,
    fs: float = 8.4,
    zorder: int = 3,
) -> None:
    rbox(ax, x, y, w, h, fc=fc, ec="none", lw=0.0, r=1.2, zorder=zorder)
    ax.plot([x + 0.5, x + w - 0.5], [y, y], color=accent, linewidth=1.35, zorder=zorder + 1)
    ax.text(
        x + w / 2.0,
        y + h / 2.0,
        title,
        ha="center",
        va="center",
        fontsize=fs,
        fontweight="bold",
        color=tc,
        zorder=zorder + 2,
    )


def arrow(
    ax: plt.Axes,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    color: str = SLATE,
    lw: float = 1.15,
    rad: float = 0.0,
    style: str = "-|>",
    ms: float = 9.0,
    ls: str = "-",
    zorder: int = 5,
) -> None:
    arr = FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        arrowstyle=style,
        mutation_scale=ms,
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        zorder=zorder,
    )
    ax.add_patch(arr)


# =============================================================================
# 1. A-CT1: Unified Locality Thesis vs. Pairwise Swap & Orthogonal Composition
# =============================================================================
def gen_act1_composition() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    ax1 = fig.add_axes([0.165, 0.575, 0.815, 0.365])
    ax2 = fig.add_axes([0.015, 0.015, 0.970, 0.430])

    # --- Top (a): 2D Architectural Regime Phase Diagram ---
    clean_ax(ax1, "both")
    ax1.set_xlim(0.45, 3.55)
    ax1.set_ylim(0.45, 3.65)
    ax1.set_xticks([1.0, 2.0, 3.0])
    ax1.set_xticklabels(["IP-Restricted\nMem Trace", "Standalone\n500M/400M Slice", "Live SASS\nKernel Binary"], fontsize=7.2, fontweight="bold")
    ax1.set_yticks([1.0, 2.0, 3.0])
    ax1.set_yticklabels(["DRAM\nQueue", "512-ROB +\nPrefetchers", "32-Lane SIMT\n+ Barriers"], fontsize=7.2, fontweight="bold")
    ax1.set_xlabel("Workload & RTL Observability", fontsize=8.0, labelpad=1.8)
    ax1.set_ylabel("Pipeline & Sync Coupling", fontsize=8.0, labelpad=1.8)
    ax1.set_title("(a) One Locality Conservation Law Across Three Hardware Regimes", fontsize=8.5, pad=3.5, x=0.45)

    # Diagonal unifying locality trajectory
    ax1.plot([0.92, 2.0, 3.12], [0.95, 2.0, 3.10], linestyle="--", color=NAVY, linewidth=1.1, alpha=0.50, zorder=2)

    # Three completely disjoint callout boxes pointing cleanly to their star markers!
    regimes = [
        (0.92, 0.95, "Tab-RD (Ch. 3)\n64-Slot · 10\u00d7 · 0.020 MAE", BLUE, SOFT_BLUE, (2.18, 0.96)),
        (2.00, 2.00, "VitaBeta (Ch. 4)\nGAM+PELT · 9.2\u00d7 / 23.9\u00d7", TEAL, SOFT_TEAL, (1.16, 2.18)),
        (3.12, 3.10, "GPUsim (Ch. 5)\nNext-Event+HOTL · 21.3\u00d7", ORANGE, SOFT_WARN, (1.96, 3.24)),
    ]
    for rx, ry, rlbl, rcol, rbg, (tx, ty) in regimes:
        ax1.scatter([rx], [ry], s=85, marker="*", color=rcol, edgecolor=INK, linewidth=0.7, zorder=6)
        ax1.annotate(
            rlbl,
            xy=(rx, ry),
            xytext=(tx, ty),
            ha="center",
            va="center",
            fontsize=6.6,
            fontweight="bold",
            color=DORANGE if rcol == ORANGE else (DTEAL if rcol == TEAL else NAVY),
            bbox=dict(boxstyle="round,pad=0.17", facecolor=rbg, edgecolor=rcol, linewidth=0.75),
            arrowprops=dict(arrowstyle="-|>", color=rcol, lw=0.85),
            zorder=7,
        )

    # --- Bottom (b): Pairwise Swap Failure (X) vs Orthogonal Composition (Check) ---
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 56)
    ax2.axis("off")
    ax2.set_title("(b) Direct Domain Swap (\u2717) vs. Orthogonal Composition (\u2713)", fontsize=8.55, pad=2)

    rows = [
        ("Tab-RD \u2192 ChampSim / GPUsim", "\u2717 Swap", "11-col trace lacks opcodes, branches & reg IDs", SOFT_RED, CRIMSON, DRED),
        ("VitaBeta \u2192 GPU Warps", "\u2717 Swap", "Pruning warp loops deadlocks BAR.SYNC & 4b MSHR", SOFT_RED, CRIMSON, DRED),
        ("HOTL Hist. \u2192 Tab-RD", "\u2717 Swap", r"Aggregate MRC loses 64-slot stack order $S_t[\mathrm{RD}]$", SOFT_RED, CRIMSON, DRED),
        ("LoopPoint \u00d7 VitaBeta (4C)", "\u2713 23.91\u00d7", "4.31\u00d7 macro-clusters \u00d7 5.55\u00d7 intra-slice (gem5 FS)", SOFT_TEAL, TEAL, DTEAL),
        ("PELT Waves + HOTL + GPUsim", "\u2713 100\u00d7+", r"CTA-wave PELT + instant $vt(C_{\mathrm{L2}})$ warmup (Ch. 6)", PALE_TEAL, DTEAL, NAVY),
    ]
    rh = 9.4
    gap = 1.4
    for idx, (lhs, badge_txt, rhs, bg, ec, tc) in enumerate(rows):
        yy = 45.2 - idx * (rh + gap)
        rbox(ax2, 0.6, yy, 98.8, rh, fc=bg, ec=ec, lw=0.75, r=1.1)
        ax2.text(1.8, yy + rh / 2.0, lhs, va="center", ha="left", fontsize=6.7, fontweight="bold", color=INK)
        pill_fc = CRIMSON if "\u2717" in badge_txt else TEAL
        rbox(ax2, 35.6, yy + 1.3, 13.8, rh - 2.6, fc=pill_fc, ec="none", r=0.9, zorder=4)
        ax2.text(42.5, yy + rh / 2.0, badge_txt, va="center", ha="center", fontsize=6.6, fontweight="bold", color="white", zorder=5)
        ax2.text(50.8, yy + rh / 2.0, rhs, va="center", ha="left", fontsize=6.2, color=tc if "\u2713" in badge_txt else INK)

    return save_and_verify(fig, "fig_app_ct_1_composition.pdf", alias_name="fig_app_act1.pdf", is_vb_slice=False)


# =============================================================================
# 2. A-VB1: ChampSim 64B fseek Concatenation Safety & >2 MB Streaming Tail
# =============================================================================
def gen_avb1_fseek_safety() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    ax1 = fig.add_axes([0.015, 0.515, 0.970, 0.435])
    ax2 = fig.add_axes([0.015, 0.015, 0.970, 0.445])

    # --- Top (a): Exact 64-Byte input_instr Layout & 1-ROB Drain ---
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 56)
    ax1.axis("off")
    ax1.set_title("(a) ChampSim 64-Byte Record (0 Value Exec) & 1-ROB Boundary Drain", fontsize=8.55, pad=2)

    segs = [
        (1.0, 13.5, "IP\n8B", NAVY, "white"),
        (15.0, 8.5, "Br\n2B", BLUE, "white"),
        (24.0, 12.5, "Reg IDs\n2B+4B", TEAL, "white"),
        (37.0, 24.5, "2 Dst Mem VAs\n16B (Resolved)", DORANGE, "white"),
        (62.0, 37.0, "4 Src Mem VAs\n32B (Pre-Resolved)", DEEP_NAVY, "white"),
    ]
    for sx, sw, slbl, sfc, stc in segs:
        rbox(ax1, sx, 36.2, sw, 13.8, fc=sfc, ec=INK, lw=0.65, r=1.0)
        ax1.text(sx + sw / 2.0, 43.1, slbl, ha="center", va="center", fontsize=6.8, fontweight="bold", color=stc)

    ax1.text(50.0, 53.0, "sizeof(input_instr) = 64B  \u2192  fseek(idx \u00d7 64B)  (0 Register Value Math)",
             ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY)

    # Boundary timeline below with generous clearance for jump arc + label above it!
    rbox(ax1, 1.0, 2.2, 34.0, 21.5, fc=SOFT_TEAL, ec=TEAL, lw=0.95, r=1.2)
    ax1.text(18.0, 17.5, r"Kept Window $W_k$", ha="center", va="center", fontsize=7.5, fontweight="bold", color=DTEAL)
    ax1.text(18.0, 8.8, "71K..24M insts (\u2265256 floor)\nWarm L2/LLC & Bingo AT\u2192PHT", ha="center", va="center", fontsize=6.45, color=INK)

    rbox(ax1, 37.0, 2.2, 24.0, 21.5, fc=SOFT_WARN, ec=ORANGE, lw=0.95, r=1.2, ls="--")
    ax1.text(49.0, 17.5, "fseek Jump", ha="center", va="center", fontsize=7.5, fontweight="bold", color=DORANGE)
    ax1.text(49.0, 8.8, "\u2264512-inst ROB drain\n(<0.7% edge ops)", ha="center", va="center", fontsize=6.45, color=INK)

    rbox(ax1, 63.0, 2.2, 36.0, 21.5, fc=SOFT_BLUE, ec=NAVY, lw=0.95, r=1.2)
    ax1.text(81.0, 17.5, r"Kept Window $W_{k+1}$", ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
    ax1.text(81.0, 8.8, "0 crashes · 0.12\u20130.49% BP err\n1.000 Spearman prefetcher \u03c1", ha="center", va="center", fontsize=6.45, color=INK)

    # Clean arc from y=24.8 peaking around y=28.0, with text cleanly ABOVE at y=31.8!
    arrow(ax1, 34.5, 24.8, 63.5, 24.8, color=ORANGE, lw=1.2, rad=-0.13)
    ax1.text(49.0, 31.8, "Skip 500K steady loop", ha="center", va="center", fontsize=6.85, fontweight="bold", color=DORANGE)

    # --- Bottom (b): Cyclic >2 MB Streaming Array Tag Rotation + Tail Bars ---
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 52)
    ax2.axis("off")
    ax2.set_title("(b) Failure Mode: Cyclic >2 MB Streaming Arrays Rotate 2 MB LLC Tags", fontsize=8.5, pad=2)

    # Narrower left card (w=41.0) so right bar-chart y-tick labels sit in crisp white space!
    rbox(ax2, 0.8, 2.5, 41.2, 44.5, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.3)
    ax2.text(21.4, 42.6, "Cyclic >2 MB Array vs. 2 MB LLC", ha="center", va="center", fontsize=6.95, fontweight="bold", color=DRED)

    tiles = [("A", 2.4, SOFT_TEAL, TEAL), ("B", 12.4, "white", SLATE), ("C", 22.4, "white", SLATE), ("D", 32.4, PALE_AMBER, ORANGE)]
    for tname, tx, tfc, tec in tiles:
        ls_t = "--" if tname in ("B", "C") else "-"
        rbox(ax2, tx, 27.5, 7.8, 10.5, fc=tfc, ec=tec, lw=0.9, r=0.9, ls=ls_t)
        ax2.text(tx + 3.9, 32.75, tname, ha="center", va="center", fontsize=7.8, fontweight="bold",
                 color=MUTED if tname in ("B", "C") else INK)
    arrow(ax2, 10.3, 32.75, 12.3, 32.75, color=SLATE, lw=0.85, ms=6.5)
    arrow(ax2, 20.3, 32.75, 22.3, 32.75, color=SLATE, lw=0.85, ms=6.5)
    arrow(ax2, 30.3, 32.75, 32.3, 32.75, color=SLATE, lw=0.85, ms=6.5)
    ax2.text(21.4, 22.6, "Skip [B, C]  \u2192  [A] stays warm!", ha="center", va="center", fontsize=6.8, fontweight="bold", color=DRED)
    ax2.text(21.4, 14.5, "Full run: [B, C, D] evict [A]\nPruned: wrong 2 MB slice kept", ha="center", va="center", fontsize=6.35, color=INK)
    ax2.text(21.4, 6.2, "bwaves · GemsFDTD · roms · mcf", ha="center", va="center", fontsize=6.35, fontweight="bold", color=NAVY)

    ax_b = fig.add_axes([0.655, 0.080, 0.325, 0.325])
    clean_ax(ax_b, "x")
    lbls = ["BERTI Med (10\u00d7)", "504-Run Mean", "605.mcf (4\u00d7)", "605.mcf (10\u00d7)", "Streaming Max"]
    vals = [2.51, 5.47, 9.45, 14.12, 17.50]
    bcols = [TEAL, BLUE, ORANGE, CRIMSON, DRED]
    yy = np.arange(len(lbls))[::-1]
    ax_b.barh(yy, vals, height=0.58, color=bcols, edgecolor=INK, linewidth=0.5, zorder=3)
    for yi, v, c in zip(yy, vals, bcols):
        prefix = "\u2264" if v > 17.0 else ""
        ax_b.text(v + 0.45, yi, f"{prefix}{v:.2f}%", va="center", ha="left", fontsize=6.6, fontweight="bold", color=c)
    ax_b.set_yticks(yy)
    ax_b.set_yticklabels(lbls, fontsize=6.65, fontweight="bold")
    ax_b.set_xlim(0, 25.5)
    ax_b.set_xticks([0, 6, 12, 18])
    ax_b.set_xlabel("IPC Error (%)", fontsize=7.5, labelpad=1.2)

    return save_and_verify(fig, "fig_app_vb_1_fseek_safety.pdf", alias_name="fig_app_avb1.pdf", is_vb_slice=True)


# =============================================================================
# 3. A-VB2: Neural vs. 0-GPU Condat 1D-TV, Zero-Shot Physics & 10x JVM TLB Outlier
# =============================================================================
def gen_avb2_neural_tv_tlb() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 1.00], width_ratios=[1.0, 1.0], hspace=0.50, wspace=0.36)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # --- Top (a): 4x No-Prefetch Trade-Off Across Backbones ---
    clean_ax(ax1, "y")
    models = [
        "CPU-Only\n1D-TV (0h)",
        "In-Domain IF\n(36.9h SFT)",
        "Zero-Shot IF\nbfs-10 (0.5h)",
        "ModernTCN\n(1D-CNN)",
        "TEFN\n(Basis)",
    ]
    xm = np.arange(len(models))
    w = 0.25
    ipc_v = [2.78, 2.95, 3.70, 4.25, 3.75]
    ipc_sd = [2.20, 1.50, 1.80, 3.20, 1.70]
    miss_v = [1.38, 1.40, 2.10, 4.55, 5.45]
    lat_v = [1.92, 1.35, 1.61, 6.40, 6.67]

    ax1.bar(xm - w, ipc_v, width=w, yerr=ipc_sd, capsize=2.0, error_kw=dict(lw=0.75, ecolor=INK),
            color=BLUE, edgecolor=INK, linewidth=0.5, label="IPC Err (\u00b1SD)", zorder=3)
    ax1.bar(xm, miss_v, width=w, color=TEAL, edgecolor=INK, linewidth=0.5, label="Cache-Miss Err", zorder=3)
    ax1.bar(xm + w, lat_v, width=w, color=ORANGE, edgecolor=INK, linewidth=0.5, label="Demand-Lat Err", zorder=3)

    ax1.text(xm[0] - w, 2.78 + 2.20 + 0.25, "2.78\u00b12.2", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=NAVY)
    ax1.text(xm[1] - w, 2.95 + 1.50 + 0.25, "2.95", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=NAVY)
    ax1.text(xm[2] - w, 3.70 + 1.80 + 0.25, "3.70\u00b11.8", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=DTEAL)
    ax1.text(xm[2] + w + 0.03, 1.61 + 0.22, "1.61%\nLat", ha="center", va="bottom", fontsize=6.1, fontweight="bold", color=DORANGE)
    ax1.text(xm[3] + w, 6.40 + 0.25, "6.40%", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=CRIMSON)
    ax1.text(xm[4] + w, 6.67 + 0.25, "6.67%", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=CRIMSON)

    ax1.axvspan(2.55, 4.55, color=SOFT_RED, alpha=0.50, zorder=1)
    # Place Seed spread cleanly at y=8.35 and legend cleanly above at y=9.9..11.3 (zero collision!)
    ax1.text(0.88, 8.35, "Seed spread: 0.23 pp (astar 3.22 / bfs 3.46 / gcc 3.23%)",
             ha="center", va="center", fontsize=6.15, fontweight="bold", color=DTEAL,
             bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55), zorder=6)

    ax1.set_xticks(xm)
    ax1.set_xticklabels(models, fontsize=6.95, fontweight="bold")
    ax1.set_ylim(0, 11.45)
    ax1.set_yticks([0, 3, 6, 9])
    ax1.set_ylabel("4\u00d7 Error (%)", fontsize=8.1)
    ax1.set_title("(a) 4\u00d7 No-Prefetch: In-Domain 1D-TV vs. Zero-Shot IF & CNN Blur", fontsize=8.6, pad=4)
    ax1.legend(loc="upper center", ncol=3, fontsize=6.35, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.15, columnspacing=0.55, handletextpad=0.25)

    # --- Bottom-Left (b): 10x Server JVM GC / Node.js TLB Outlier ---
    clean_ax(ax2, "y")
    prefs = ["BERTI", "Bingo", "SPP"]
    xp = np.arange(3)
    wp = 0.34
    tlb_m = [40.1, 30.5, 33.8]
    tlb_l = [13.8, 10.7, 16.6]
    bm = ax2.bar(xp - wp / 2, tlb_m, width=wp, color=PALE_RED, edgecolor=CRIMSON, linewidth=0.65, label="TLB Miss", zorder=3)
    bl = ax2.bar(xp + wp / 2, tlb_l, width=wp, color=PALE_AMBER, edgecolor=DORANGE, linewidth=0.65, label="TLB Lat", zorder=3)
    for r, v in zip(bm, tlb_m):
        ax2.text(r.get_x() + r.get_width() / 2 - 0.02, v + 1.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=6.35, fontweight="bold", color=CRIMSON)
    for r, v in zip(bl, tlb_l):
        ax2.text(r.get_x() + r.get_width() / 2 + 0.05, v + 1.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=6.25, fontweight="bold", color=DORANGE)

    ax2.set_xticks(xp)
    ax2.set_xticklabels(prefs, fontsize=7.5, fontweight="bold")
    ax2.set_ylim(0, 56.0)
    ax2.set_yticks([0, 15, 30, 45])
    ax2.set_ylabel("10\u00d7 TLB Error (%)", fontsize=7.9)
    ax2.set_title("(b) 10\u00d7 Server GC TLB Outlier", fontsize=8.3, pad=3)
    ax2.legend(loc="upper right", ncol=2, fontsize=6.1, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14, columnspacing=0.35)

    # --- Bottom-Right (c): Why IPC Stays <=4.0% & <=4x Mitigation ---
    clean_ax(ax3, "y")
    ratios = ["2\u00d7", "4\u00d7 (Rule)", "10\u00d7"]
    xr = np.arange(3)
    wr = 0.36
    s_ipc = [1.37, 2.50, 4.00]
    s_mis = [3.50, 4.70, 9.77]
    bi = ax3.bar(xr - wr / 2, s_ipc, width=wr, color=TEAL, edgecolor=INK, linewidth=0.55, label="Server IPC", zorder=3)
    bs = ax3.bar(xr + wr / 2, s_mis, width=wr, color=BLUE, edgecolor=INK, linewidth=0.55, label="Cache Miss", zorder=3)
    for r, v in zip(bi, s_ipc):
        ax3.text(r.get_x() + r.get_width() / 2 - 0.06, v + 0.25, f"{v:.2f}", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=DTEAL)
    for r, v in zip(bs, s_mis):
        ax3.text(r.get_x() + r.get_width() / 2 + 0.05, v + 0.25, f"{v:.2f}", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=NAVY)
    ax3.text(1.0, 12.2, ">99% STLB hits mask ~236c walks\nUse \u03c1 \u2264 4\u00d7 or Eq. 4.2 TLB anchor",
             ha="center", va="center", fontsize=6.05, fontweight="bold", color=NAVY,
             bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_BLUE, edgecolor=BLUE, linewidth=0.5))
    ax3.set_xticks(xr)
    ax3.set_xticklabels(ratios, fontsize=7.4, fontweight="bold")
    ax3.set_ylim(0, 15.6)
    ax3.set_yticks([0, 4, 8, 12])
    ax3.set_ylabel("Server Error (%)", fontsize=7.9)
    ax3.set_title("(c) STLB Masking & \u22644\u00d7 Rule", fontsize=8.3, pad=3)
    ax3.legend(loc="upper left", ncol=2, fontsize=6.1, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14, columnspacing=0.35)

    fig.subplots_adjust(left=0.11, right=0.985, top=0.93, bottom=0.07)
    return save_and_verify(fig, "fig_app_vb_2_neural_tv_tlb.pdf", alias_name="fig_app_avb2.pdf", is_vb_slice=True)


# =============================================================================
# 4. A-VB3: Empirical vs. Analytical Cache Scope & Core-Width Re-Anchoring
# =============================================================================
def gen_avb3_scope_portability() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.12, 1.00], hspace=0.40)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # --- Top (a): Measured 48 KB Anchor vs Analytical Power-Law & 32 KB Tile Cliff ---
    clean_ax(ax1, "both")
    xs = np.arange(5)
    xlbls = ["16 KB\n(Proj.)", "32 KB\n(Proj.)", "48 KB\n(Measured)", "64 KB\n(Proj.)", "128 KB\n(Proj.)"]
    y10 = [8.55, 6.85, 5.47, 4.95, 4.85]
    y4 = [6.60, 5.10, 4.32, 4.00, 3.85]
    y2 = [4.90, 4.30, 3.46, 2.95, 2.90]

    ax1.axvspan(1.74, 2.26, color=PALE_TEAL, alpha=0.80, zorder=1)
    ax1.axvspan(-0.35, 1.05, color=SOFT_RED, alpha=0.42, zorder=0)

    ax1.plot(xs, y10, "--o", color=ORANGE, linewidth=1.25, markersize=4.2, label="10\u00d7 Analytical Proj.")
    ax1.plot(xs, y4, "--s", color=BLUE, linewidth=1.15, markersize=3.8, label="4\u00d7 Analytical Proj.")
    ax1.plot(xs, y2, "--^", color=NAVY, linewidth=1.10, markersize=3.8, label="2\u00d7 Analytical Proj.")

    ax1.scatter([2, 2, 2], [5.47, 4.32, 3.46], s=78, marker="*", color=TEAL, edgecolor=INK, linewidth=0.65, zorder=6,
                label="Measured (504 Runs)")

    ax1.annotate(
        "32 KB Tile Cliff:\n4.85% \u2192 8.55%",
        xy=(0.0, 8.55),
        xytext=(0.52, 9.15),
        fontsize=6.6,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor=CRIMSON, linewidth=0.65),
        arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=0.85),
        zorder=7,
    )
    ax1.annotate(
        "504 ChampSim Runs\n5.47% / 4.32% / 3.46%",
        xy=(2.0, 5.47),
        xytext=(2.62, 6.45),
        fontsize=6.45,
        fontweight="bold",
        color=DTEAL,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.65),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.85),
        zorder=7,
    )

    ax1.set_xlim(-0.35, 4.35)
    ax1.set_ylim(2.0, 11.4)
    ax1.set_xticks(xs)
    ax1.set_xticklabels(xlbls, fontsize=6.95, fontweight="bold")
    ax1.set_yticks([3, 5, 7, 9, 11])
    ax1.set_ylabel("L1D IPC Error (%)", fontsize=8.1)
    ax1.set_title(r"(a) Measured 48 KB Anchor vs. $\mathrm{err}(C_0)(C/C_0)^{-k}$ & Tile Cliff", fontsize=8.55, pad=4)
    # Put legend cleanly at upper right (y=8.5..11.2, above curves at 64K/128K which sit below y=5.0!)
    ax1.legend(loc="upper right", ncol=2, fontsize=6.05, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.15, columnspacing=0.40, handletextpad=0.25)

    # --- Bottom (b): 3-Tier Epistemic & Re-Anchoring Contract ---
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 48)
    ax2.axis("off")
    ax2.set_title("(b) 3-Tier Epistemic Scope & Core-Width Re-Anchoring Contract", fontsize=8.6, pad=2)

    tiers = [
        (
            "1. Measured Uncore Reuse",
            "0.00h Prep",
            "48K L1D + 512K L2 + 4 Prefetchers + DDR4\u2192DDR5 (RD=\u221e invariant)",
            SOFT_TEAL,
            TEAL,
            DTEAL,
        ),
        (
            "2. Analytical Sensitivity",
            "Power-Law",
            "16\u2013128K L1D & 256K\u20132M L2 (<8.6% smooth; calibrate <32K tile cliffs)",
            SOFT_BLUE,
            BLUE,
            NAVY,
        ),
        (
            "3. ROB 128..1024 / Width",
            "3.54h Pass",
            "NOT claimed blind: 0h retrain + 1 Stage-1 pass/width (N=2: 5.5\u20136.0h vs 10h)",
            SOFT_WARN,
            ORANGE,
            DORANGE,
        ),
    ]
    for idx, (tname, tpill, tdesc, bg, ec, tc) in enumerate(tiers):
        yy = 33.0 - idx * 15.2
        rbox(ax2, 0.8, yy, 98.4, 13.0, fc=bg, ec=ec, lw=0.85, r=1.2)
        ax2.text(2.4, yy + 9.2, tname, va="center", ha="left", fontsize=7.25, fontweight="bold", color=tc)
        rbox(ax2, 41.5, yy + 7.0, 16.5, 4.6, fc=ec, ec="none", r=0.8, zorder=4)
        ax2.text(49.75, yy + 9.3, tpill, va="center", ha="center", fontsize=6.45, fontweight="bold", color="white", zorder=5)
        ax2.text(2.4, yy + 3.5, tdesc, va="center", ha="left", fontsize=6.6, color=INK)

    fig.subplots_adjust(left=0.11, right=0.985, top=0.93, bottom=0.02)
    ax2.set_position([0.015, 0.01, 0.97, 0.41])
    return save_and_verify(fig, "fig_app_vb_3_scope_portability.pdf", alias_name="fig_app_avb3.pdf", is_vb_slice=True)


# =============================================================================
# 5. A-VB4: Why Not Fewer LoopPoint Clusters (k=4)? 4-Core gem5 Bias & Coherence
# =============================================================================
def gen_avb4_multicore_looppoint() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.02, 1.12], width_ratios=[1.00, 1.04], hspace=0.46, wspace=0.48)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # --- Top-Left (a): Cutting k=18 -> k=4 Deletes Macro-Phases Below BIC Knee ---
    clean_ax(ax1, "both")
    ks = np.array([2, 4, 8, 12, 18, 24, 30], dtype=float)
    err_k = np.array([34.0, 26.4, 14.5, 7.8, 4.2, 4.0, 3.9])
    ax1.plot(ks, err_k, "-o", color=NAVY, linewidth=1.25, markersize=3.8, zorder=4)
    ax1.scatter([4.0], [26.4], s=55, color=CRIMSON, edgecolor=INK, zorder=6)
    ax1.scatter([18.0], [4.2], s=75, marker="*", color=TEAL, edgecolor=INK, zorder=6)
    ax1.axvspan(1.5, 6.5, color=SOFT_RED, alpha=0.50, zorder=1)

    ax1.annotate("k=4 (<BIC Knee)\nDeletes phases\n(26.4% err)", xy=(4.0, 26.4), xytext=(9.2, 24.5),
                 fontsize=6.15, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.13", facecolor="white", edgecolor=CRIMSON, linewidth=0.55),
                 arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=0.75))
    ax1.annotate("BIC Knee k=18\nAll 18 RIDs kept", xy=(18.0, 4.2), xytext=(13.8, 13.5),
                 fontsize=6.15, fontweight="bold", color=DTEAL,
                 bbox=dict(boxstyle="round,pad=0.13", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55),
                 arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.75))

    ax1.set_xlim(1.0, 31.5)
    ax1.set_ylim(0, 38.0)
    ax1.set_xticks([4, 12, 18, 30])
    ax1.set_yticks([0, 10, 20, 30])
    ax1.set_xlabel("Active LoopPoint Clusters (k)", fontsize=7.6, labelpad=1.2)
    ax1.set_ylabel("Macro Error (%)", fontsize=7.8, labelpad=1.2)
    ax1.set_title("(a) Sub-Knee k=4 vs. BIC k=18", fontsize=8.2, pad=3)

    # --- Top-Right (b): Multiplicative Speedup (Keep 18 RIDs x 5.55x Intra-Slice) ---
    clean_ax(ax2, "x")
    s_lbls = ["LP Alone\n(18 RIDs)", "LP\u00d7VB\n(5 Apps)", "LP\u00d7VB\n(7-App GM)", "EP / FT\n(Clamp)"]
    s_vals = [4.31, 11.0, 23.91, 45.8]
    s_cols = [SLATE, BLUE, TEAL, DORANGE]
    ys = np.arange(len(s_lbls))[::-1]
    ax2.barh(ys, s_vals, height=0.56, color=s_cols, edgecolor=INK, linewidth=0.5, zorder=3)
    notes = ["4.31\u00d7", "11.0\u00d7", "23.91\u00d7 (5.55\u00d7)", "45.4\u201346.1\u00d7 RID"]
    for yi, v, nt, c in zip(ys, s_vals, notes, s_cols):
        ax2.text(v + 1.2, yi, nt, va="center", ha="left", fontsize=6.25, fontweight="bold",
                 color=DTEAL if c == TEAL else c)
    ax2.set_yticks(ys)
    ax2.set_yticklabels(s_lbls, fontsize=6.7, fontweight="bold")
    ax2.set_xlim(0, 86.0)
    ax2.set_xticks([0, 20, 40, 60, 80])
    ax2.set_xlabel("gem5 FS Speedup (\u00d7)", fontsize=7.6, labelpad=1.2)
    ax2.set_title("(b) 18 RIDs \u00d7 4\u00d7 Intra-Slice", fontsize=8.2, pad=3)

    # --- Bottom (c): Unweighted Cancellation vs Weighted Ruby MESI Wavefront ---
    clean_ax(ax3, "y")
    groups = ["LoopPoint\n(4.31\u00d7)", "LP+VB Unw.\n(7-App GM)", "LP+VB Wtd.\n(18 RIDs)", "LU Outlier\n(Ruby MESI)"]
    xg = np.arange(len(groups))
    wg = 0.25
    g_ipc = [4.2, 9.9, 9.6, 9.0]
    g_mis = [13.3, 9.0, 16.3, 37.5]
    g_lat = [7.6, 8.0, 8.3, 21.9]

    bi = ax3.bar(xg - wg, g_ipc, width=wg, color=NAVY, edgecolor=INK, linewidth=0.5, label="IPC Err", zorder=3)
    bm = ax3.bar(xg, g_mis, width=wg, color=ORANGE, edgecolor=INK, linewidth=0.5, label="L1/L2 Miss Err", zorder=3)
    bl = ax3.bar(xg + wg, g_lat, width=wg, color=TEAL, edgecolor=INK, linewidth=0.5, label="Cache-Lat Err", zorder=3)

    for bars, tcol in [(bi, NAVY), (bm, DORANGE), (bl, DTEAL)]:
        for r in bars:
            v = r.get_height()
            ax3.text(r.get_x() + r.get_width() / 2, v + 0.65, f"{v:.1f}", ha="center", va="bottom",
                     fontsize=6.25, fontweight="bold", color=tcol)

    # Point arrow cleanly ABOVE the "9.0" bar label (y=12.8) so it never touches the digits!
    ax3.annotate(
        "Opposite-sign\ncancellation (13.3\u21929.0%)",
        xy=(1.0, 13.0),
        xytext=(0.55, 26.0),
        ha="center",
        fontsize=6.35,
        fontweight="bold",
        color=DTEAL,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.80),
    )
    ax3.annotate(
        "M\u2192S wavefront (37.5%)\nROB hides to 9.0% IPC",
        xy=(2.87, 36.2),
        xytext=(2.00, 33.8),
        ha="center",
        fontsize=6.35,
        fontweight="bold",
        color=CRIMSON,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_RED, edgecolor=CRIMSON, linewidth=0.55),
        arrowprops=dict(arrowstyle="-|>", color=CRIMSON, lw=0.80),
    )

    ax3.set_xticks(xg)
    ax3.set_xticklabels(groups, fontsize=7.0, fontweight="bold")
    ax3.set_ylim(0, 45.5)
    ax3.set_yticks([0, 10, 20, 30, 40])
    ax3.set_ylabel("4-Core Error (%)", fontsize=8.0)
    ax3.set_title("(c) /proc/$PID/maps Spin-Mask + PcCountTracker Warmup & MESI Bias", fontsize=8.3, pad=3)
    ax3.legend(loc="upper left", ncol=3, fontsize=6.25, frameon=True, facecolor="white", edgecolor=BORDER,
               borderpad=0.14, columnspacing=0.45)

    fig.subplots_adjust(left=0.11, right=0.985, top=0.93, bottom=0.08)
    return save_and_verify(fig, "fig_app_vb_4_multicore_looppoint.pdf", alias_name="fig_app_avb4.pdf", is_vb_slice=True)


# =============================================================================
# 6. A-VB5: Unweighted N_kept/C_kept IPC Bias, Floor Clamp & <1 pp Margins
# =============================================================================
def gen_avb5_ipc_bias_floor() -> list[Path]:
    fig = plt.figure(figsize=(4.95, 4.18))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 1.04], width_ratios=[1.0, 1.0], hspace=0.48, wspace=0.34)
    ax1 = fig.add_subplot(gs[0, :])
    ax2 = fig.add_subplot(gs[1, 0])
    ax3 = fig.add_subplot(gs[1, 1])

    # --- Top (a): Symmetric Plateau-Straddling Window [b - h_b(lam*), b + h_b(lam*)] ---
    clean_ax(ax1, "y")
    x = np.linspace(0, 100, 400)
    y = np.where(x < 45.3, 3.15, np.where(x > 46.7, 1.05, 3.15 - (x - 45.3) / 1.4 * 2.10))

    ax1.axvspan(0, 23, color=SOFT_SLATE, alpha=0.70, zorder=1)
    ax1.axvspan(23, 46, color=PALE_TEAL, alpha=0.82, zorder=1)
    ax1.axvspan(46, 69, color=PALE_BLUE, alpha=0.82, zorder=1)
    ax1.axvspan(69, 100, color=SOFT_SLATE, alpha=0.70, zorder=1)

    ax1.plot(x, y, color=NAVY, linewidth=2.0, zorder=4)
    ax1.axvline(46.0, color=CRIMSON, linestyle="--", linewidth=1.2, zorder=5)
    ax1.axvline(23.0, color=TEAL, linewidth=1.1, zorder=4)
    ax1.axvline(69.0, color=BLUE, linewidth=1.1, zorder=4)

    arrow(ax1, 23.5, 0.52, 45.6, 0.52, color=DTEAL, lw=1.1, style="<->", ms=8)
    arrow(ax1, 46.4, 0.52, 68.5, 0.52, color=NAVY, lw=1.1, style="<->", ms=8)
    ax1.text(34.5, 0.72, r"$-h_b(\lambda^\star)$: 50%" + "\nHigh-IPC Plateau", ha="center", va="bottom", fontsize=6.4, fontweight="bold", color=DTEAL)
    ax1.text(57.5, 1.32, r"$+h_b(\lambda^\star)$: 50%" + "\nLow-IPC Plateau", ha="center", va="bottom", fontsize=6.4, fontweight="bold", color=NAVY)
    ax1.text(11.5, 2.05, "Pruned\nPlateau", ha="center", va="center", fontsize=6.5, color=SLATE, fontweight="bold")
    ax1.text(84.5, 1.82, "Pruned\nPlateau", ha="center", va="center", fontsize=6.5, color=SLATE, fontweight="bold")

    ax1.text(
        84.5,
        3.25,
        "Alg. 4.1 Floor Clamp:\n" + r"$U_0 \geq B \rightarrow$ SM(0) (9.23$\times$)",
        ha="center",
        va="center",
        fontsize=5.95,
        fontweight="bold",
        color=DORANGE,
        bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_WARN, edgecolor=ORANGE, linewidth=0.6),
        zorder=6,
    )

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0.2, 4.05)
    ax1.set_xticks([0, 23, 46, 69, 100])
    ax1.set_xticklabels(["0", r"$b - h_b$", "Cliff b", r"$b + h_b$", "L"], fontsize=7.2, fontweight="bold")
    ax1.set_yticks([1.0, 2.0, 3.0])
    ax1.set_ylabel("Local IPC", fontsize=8.2)
    ax1.set_title(r"(a) Symmetric $[b - h_b(\lambda^\star),\, b + h_b(\lambda^\star)]$ Straddles Equal Plateaus (71K–24M)", fontsize=8.25, pad=4)

    # --- Bottom-Left (b): Denominator Flip (BERTI vs No-Pref vs 4-Config) ---
    clean_ax(ax2, "y")
    cfgs = ["BERTI\nOnly", "No-Pref\n(Stage 1)", "4-Config\n(504 Runs)"]
    xc = np.arange(3)
    wc = 0.34
    e_4x = [3.18, 3.70, 4.32]
    e_10x = [3.70, 4.72, 5.47]
    b4 = ax2.bar(xc - wc / 2, e_4x, width=wc, color=TEAL, edgecolor=INK, linewidth=0.5, label="4\u00d7", zorder=3)
    b10 = ax2.bar(xc + wc / 2, e_10x, width=wc, color=BLUE, edgecolor=INK, linewidth=0.5, label="10\u00d7", zorder=3)
    for r, v in zip(b4, e_4x):
        ax2.text(r.get_x() + r.get_width() / 2 - 0.03, v + 0.14, f"{v:.2f}", ha="center", va="bottom", fontsize=6.3, fontweight="bold", color=DTEAL)
    for r, v in zip(b10, e_10x):
        ax2.text(r.get_x() + r.get_width() / 2 + 0.04, v + 0.14, f"{v:.2f}", ha="center", va="bottom", fontsize=6.3, fontweight="bold", color=NAVY)
    ax2.set_xticks(xc)
    ax2.set_xticklabels(cfgs, fontsize=7.0, fontweight="bold")
    ax2.set_ylim(0, 7.2)
    ax2.set_yticks([0, 2, 4, 6])
    ax2.set_ylabel("IPC Error (%)", fontsize=8.0)
    ax2.set_title("(b) BERTI Denominator Flip", fontsize=8.35, pad=3)
    ax2.legend(loc="upper left", ncol=2, fontsize=6.2, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14)

    # --- Bottom-Right (c): <1 pp Prefetcher Margin Tuning Protocol ---
    clean_ax(ax3, "y")
    pr = ["2\u00d7\n(Fine)", "4\u00d7\n(Fine)", "10\u00d7\n(Mean)", "10\u00d7 GAP\n(Max)"]
    xp = np.arange(4)
    p_err = [0.32, 0.62, 1.06, 9.22]
    p_cols = [TEAL, TEAL, BLUE, ORANGE]
    ax3.axhspan(0, 1.0, color=SOFT_TEAL, alpha=0.65, zorder=1)
    ax3.axhline(1.0, color=TEAL, linestyle="--", linewidth=0.8, zorder=2)
    bp = ax3.bar(xp, p_err, width=0.50, color=p_cols, edgecolor=INK, linewidth=0.5, zorder=3)
    for r, v, c in zip(bp, p_err, p_cols):
        ax3.text(r.get_x() + r.get_width() / 2, v + 0.28, f"{v:.2f}%", ha="center", va="bottom",
                 fontsize=6.35, fontweight="bold",
                 color=DTEAL if c == TEAL else (DORANGE if c == ORANGE else NAVY),
                 bbox=dict(boxstyle="round,pad=0.05", facecolor="white", edgecolor="none", alpha=0.88),
                 zorder=5)
    ax3.text(0.65, 5.8, "Use 2\u00d7\u20134\u00d7 (<0.62%)\nfor <1 pp deltas!", ha="center", va="center",
             fontsize=6.25, fontweight="bold", color=DTEAL,
             bbox=dict(boxstyle="round,pad=0.14", facecolor=SOFT_TEAL, edgecolor=TEAL, linewidth=0.55))
    ax3.set_xticks(xp)
    ax3.set_xticklabels(pr, fontsize=6.9, fontweight="bold")
    ax3.set_ylim(0, 11.4)
    ax3.set_yticks([0, 3, 6, 9])
    ax3.set_ylabel("\u0394IPC Error (%)", fontsize=8.0)
    ax3.set_title("(c) Fine vs. Coarse Screening", fontsize=8.35, pad=3)

    fig.subplots_adjust(left=0.11, right=0.985, top=0.93, bottom=0.07)
    return save_and_verify(fig, "fig_app_vb_5_ipc_bias_floor.pdf", alias_name="fig_app_avb5.pdf", is_vb_slice=True)


# =============================================================================
# 7. A-BC1: Chair Primer — Virtual Page Walks (TLB), VIPT 48 KB L1D & MESI vs GPU
# =============================================================================
def gen_abc1_tlb_vipt_mesi() -> list[Path]:
    fig, ax = plt.subplots(figsize=(4.95, 4.18))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # --- Band 1 (y=68..99): Virtual Address -> TLB -> 4-Level CR3 Radix Walk ---
    rbox(ax, 0.6, 68.0, 98.8, 31.2, fc=LIGHT_BG, ec=BORDER, lw=0.8, r=1.5)
    hdr_strip(ax, 0.6, 92.2, 98.8, 7.0, "(a) Virtual-to-Physical Translation & 4-Level Page Walk (~236c)", SOFT_BLUE, NAVY, NAVY, fs=7.95)

    rbox(ax, 2.0, 80.5, 22.0, 9.6, fc=PALE_BLUE, ec=NAVY, lw=0.8, r=0.9)
    ax.text(13.0, 85.3, "36-bit VPN\n(Page #)", ha="center", va="center", fontsize=6.4, fontweight="bold", color=NAVY)
    rbox(ax, 24.4, 80.5, 14.8, 9.6, fc=PALE_TEAL, ec=TEAL, lw=0.8, r=0.9)
    ax.text(31.8, 85.3, "12b Offset\n(4 KB)", ha="center", va="center", fontsize=6.3, fontweight="bold", color=DTEAL)

    arrow(ax, 39.6, 85.3, 43.8, 85.3, color=NAVY, lw=1.0, ms=7.5)
    rbox(ax, 44.2, 80.5, 27.0, 9.6, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=0.9)
    ax.text(57.7, 85.3, "64-Entry DTLB (1c)\n1,536-Entry STLB (~7c)", ha="center", va="center", fontsize=6.3, fontweight="bold", color=DTEAL)

    arrow(ax, 71.6, 85.3, 75.8, 85.3, color=TEAL, lw=1.0, ms=7.5)
    rbox(ax, 76.2, 80.5, 21.6, 9.6, fc=PALE_TEAL, ec=DTEAL, lw=0.85, r=0.9)
    ax.text(87.0, 85.3, ">99% Steady\nTLB Hit!", ha="center", va="center", fontsize=6.45, fontweight="bold", color=DTEAL)

    ax.text(12.2, 73.8, "STLB Miss (GC):", ha="center", va="center", fontsize=6.45, fontweight="bold", color=CRIMSON)
    nodes = ["CR3", "PML4", "PDPT", "PD", "PT", "~236c Stall"]
    nx = 23.2
    for i, nd in enumerate(nodes):
        nw = 20.6 if i == 5 else 8.8
        fc_n = SOFT_RED if i == 5 else SOFT_WARN
        ec_n = CRIMSON if i == 5 else ORANGE
        tc_n = DRED if i == 5 else DORANGE
        rbox(ax, nx, 69.8, nw, 8.0, fc=fc_n, ec=ec_n, lw=0.8, r=0.8)
        ax.text(nx + nw / 2.0, 73.8, nd, ha="center", va="center", fontsize=6.4, fontweight="bold", color=tc_n)
        if i < 5:
            arrow(ax, nx + nw + 0.15, 73.8, nx + nw + 1.85, 73.8, color=ORANGE, lw=0.85, ms=6.2)
        nx += nw + 2.0

    # --- Band 2 (y=34..65.5): Why Sunny Cove L1D Is 48 KB (12-Way VIPT) ---
    rbox(ax, 0.6, 34.0, 98.8, 31.5, fc=LIGHT_BG, ec=BORDER, lw=0.8, r=1.5)
    hdr_strip(ax, 0.6, 58.5, 98.8, 7.0, "(b) Why Sunny Cove L1D Is 48 KB: 12-Way VIPT (Zero Aliasing)", SOFT_TEAL, DTEAL, TEAL, fs=7.95)

    rbox(ax, 2.2, 46.8, 22.0, 9.2, fc=SOFT_BLUE, ec=NAVY, lw=0.8, r=0.9)
    ax.text(13.2, 51.4, "VPN [47:12]\n\u2192 1c DTLB Tag", ha="center", va="center", fontsize=6.45, fontweight="bold", color=NAVY)

    rbox(ax, 24.8, 46.8, 22.0, 9.2, fc=PALE_TEAL, ec=TEAL, lw=0.95, r=0.9)
    ax.text(35.8, 51.4, "Set [11:6] (6b)\n64 Sets (Untransl.)", ha="center", va="center", fontsize=6.45, fontweight="bold", color=DTEAL)

    rbox(ax, 47.4, 46.8, 14.5, 9.2, fc=SOFT_SLATE, ec=SLATE, lw=0.8, r=0.9)
    ax.text(54.65, 51.4, "Byte [5:0]\n64B Line", ha="center", va="center", fontsize=6.4, fontweight="bold", color=INK)

    arrow(ax, 62.3, 51.4, 66.8, 51.4, color=TEAL, lw=1.1, ms=8)
    rbox(ax, 67.2, 46.2, 30.5, 10.4, fc=SOFT_TEAL, ec=DTEAL, lw=0.95, r=1.0)
    ax.text(82.45, 51.4, "12 Ways \u00d7 4 KB/Way\n= 48 KB Parallel Lookup", ha="center", va="center", fontsize=6.7, fontweight="bold", color=DTEAL)

    rbox(ax, 2.2, 36.2, 95.5, 8.2, fc="white", ec=TEAL, lw=0.7, r=0.9)
    ax.text(50.0, 40.3, "64 sets \u00d7 64B = 4,096 B (1 OS Page)  \u21d2  Index bits [11:6] stay identical across VA\u2192PA!",
            ha="center", va="center", fontsize=6.2, fontweight="bold", color=INK)

    # --- Band 3 (y=0.8..31.5): CPU Ruby MESI Directory vs GPU Incoherent L1TEX + L2 ---
    rbox(ax, 0.6, 0.8, 98.8, 30.8, fc=LIGHT_BG, ec=BORDER, lw=0.8, r=1.5)
    hdr_strip(ax, 0.6, 24.6, 98.8, 7.0, "(c) Multi-Core CPU MESI Directory vs. 170-SM GPU Coherence", SOFT_WARN, DORANGE, ORANGE, fs=7.95)

    rbox(ax, 2.2, 2.8, 46.5, 19.8, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=1.1)
    ax.text(25.45, 18.8, "4\u201364 CPU Cores: Ruby MESI Directory", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DRED)
    ax.text(25.45, 11.8, "Tracks per-64B sharer bitvectors;\nshared write sends M\u2192S / I invalidations", ha="center", va="center", fontsize=6.4, color=INK)
    ax.text(25.45, 5.2, "Hardware-coherent private L1D (LU 37.5%)", ha="center", va="center", fontsize=6.3, fontweight="bold", color=CRIMSON)

    rbox(ax, 50.8, 2.8, 46.9, 19.8, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.1)
    ax.text(74.25, 18.8, "170 GPU SMs: Incoherent L1TEX + L2", ha="center", va="center", fontsize=6.9, fontweight="bold", color=DTEAL)
    ax.text(74.25, 11.8, "0 cross-SM L1 snoops; shared L2 uses\n32B Sector Write-Validate (0 DRAM RFO)", ha="center", va="center", fontsize=6.4, color=INK)
    ax.text(74.25, 5.2, "Coherent at kernel / barrier boundaries", ha="center", va="center", fontsize=6.3, fontweight="bold", color=DTEAL)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return save_and_verify(fig, "fig_app_abc_1_tlb_vipt_mesi.pdf", alias_name="fig_app_abc1.pdf", is_vb_slice=False)


# =============================================================================
# 8. A-BC2: Chair Primer — Causal GPT-2 vs Bidirectional Router & Fair Metrics
# =============================================================================
def gen_abc2_causal_bidir_metrics() -> list[Path]:
    fig, ax = plt.subplots(figsize=(4.95, 4.18))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # --- Top Half (y=50..99): Causal GPT-2 + 64-Slot Stack vs Bidirectional O(WC) Router ---
    rbox(ax, 0.6, 50.0, 48.2, 49.0, fc=LIGHT_BG, ec=BLUE, lw=0.9, r=1.5)
    hdr_strip(ax, 0.6, 91.8, 48.2, 7.2, "(a) Tab-RD: Causal GPT-2 + Stack", SOFT_BLUE, NAVY, BLUE, fs=7.8)

    mx0, my0, cs = 3.2, 66.5, 4.8
    ax.text(mx0 + 2 * cs, 88.2, "Causal Mask (\u2264 t)", ha="center", va="center", fontsize=6.6, fontweight="bold", color=NAVY)
    for r in range(4):
        for c in range(4):
            allowed = c <= r
            fc_m = BLUE if allowed else "white"
            rbox(ax, mx0 + c * cs, my0 + (3 - r) * cs, cs - 0.5, cs - 0.5, fc=fc_m, ec=NAVY if allowed else BORDER, lw=0.55, r=0.4)
            if not allowed:
                ax.text(mx0 + c * cs + (cs - 0.5) / 2, my0 + (3 - r) * cs + (cs - 0.5) / 2, "\u00d7",
                        ha="center", va="center", fontsize=6.2, color=MUTED)

    arrow(ax, 23.2, 76.0, 26.8, 76.0, color=BLUE, lw=1.0, ms=7.5)
    rbox(ax, 27.2, 66.5, 19.8, 19.0, fc=SOFT_TEAL, ec=TEAL, lw=0.85, r=1.0)
    ax.text(37.1, 81.8, "64-Slot Stack", ha="center", va="center", fontsize=6.7, fontweight="bold", color=DTEAL)
    ax.text(37.1, 74.0, r"$S_t[\mathrm{RD}] \rightarrow$ Exact" + "\n64B Block ID\n(94.7% hits)", ha="center", va="center", fontsize=6.25, color=INK)

    rbox(ax, 2.2, 52.0, 45.0, 11.8, fc="white", ec=BLUE, lw=0.7, r=0.9)
    ax.text(24.7, 57.9, "Forward open-loop rollout (t \u2192 t+1):\nSymbolic RD stops teacher-forced 64B drift",
            ha="center", va="center", fontsize=6.1, fontweight="bold", color=NAVY)

    # Right Top: VitaBeta Bidirectional O(WC) Router
    rbox(ax, 51.2, 50.0, 48.2, 49.0, fc=LIGHT_BG, ec=TEAL, lw=0.9, r=1.5)
    hdr_strip(ax, 51.2, 91.8, 48.2, 7.2, "(b) VitaBeta: Bidirectional O(W\u00b7C)", SOFT_TEAL, DTEAL, TEAL, fs=7.8)

    rbox(ax, 53.2, 82.2, 44.2, 6.8, fc=SOFT_BLUE, ec=BLUE, lw=0.8, r=0.8)
    ax.text(75.3, 85.6, "Offline Slice W = 512 (Past & Future)", ha="center", va="center", fontsize=6.45, fontweight="bold", color=NAVY)

    rbox(ax, 55.2, 72.0, 40.2, 6.8, fc=SOFT_WARN, ec=ORANGE, lw=0.9, r=0.8)
    ax.text(75.3, 75.4, r"C = 8 Routers: $\mathcal{O}(WC)$ ($64\times < W^2$)", ha="center", va="center", fontsize=6.45, fontweight="bold", color=DORANGE)

    for fx in (58, 66, 75.3, 84, 92):
        tx = 62 + (fx - 58) * (26.6 / 34.0)
        ax.plot([fx, tx], [82.2, 78.8], color=BLUE, linewidth=0.75)
        ax.plot([tx, fx], [72.0, 68.6], color=TEAL, linewidth=0.75)

    rbox(ax, 53.2, 65.5, 44.2, 3.2, fc=PALE_TEAL, ec=TEAL, lw=0.7, r=0.5)
    rbox(ax, 52.8, 52.0, 45.0, 11.8, fc="white", ec=TEAL, lw=0.7, r=0.9)
    ax.text(75.3, 57.9, "15% SSL Mask + GAM Loss  |  Fallback:\n0-GPU Condat 1D-TV (Practical O(L))",
            ha="center", va="center", fontsize=6.15, fontweight="bold", color=DTEAL)

    # --- Bottom Half (y=0.8..47.2): Fair Architectural Evaluation Metrics Cheat-Sheet ---
    rbox(ax, 0.6, 0.8, 98.8, 46.2, fc=LIGHT_BG, ec=NAVY, lw=0.85, r=1.5)
    hdr_strip(ax, 0.6, 40.0, 98.8, 7.0, "(c) Why Speedup, IPC & Near-Zero Miss Curves Need Distinct Means", SOFT_BLUE, NAVY, NAVY, fs=7.85)

    cards = [
        (
            2.0,
            "1. Geomean (Speedup)",
            r"$\left(\prod S_i\right)^{1/n}$",
            "Baseline-invariant for\nratios: 21.3\u00d7, 10\u00d7,\n9.23\u00d7, 23.91\u00d7\n(Arith. mean flips rank!)",
            SOFT_BLUE,
            BLUE,
            NAVY,
        ),
        (
            34.6,
            "2. H-Mean IPC = A-CPI",
            r"$\sum N_i \,/\, \sum C_i$",
            "Equal 500M-inst slices\nsum cycles linearly;\nfast loops never mask\n200c DRAM stalls",
            SOFT_TEAL,
            TEAL,
            DTEAL,
        ),
        (
            67.2,
            "3. pp MAE vs. % APE",
            r"$|\hat{m} - m|$ (pp)",
            "At 16 KB L1 (MR=0.000),\n0.001 miss = \u221e% APE!\npp MAE (0.020, 0.41 pp)\nis zero-denom. exact",
            SOFT_WARN,
            ORANGE,
            DORANGE,
        ),
    ]
    for cx, ctitle, cform, cbody, cbg, cec, ctc in cards:
        rbox(ax, cx, 2.6, 30.8, 35.4, fc="white", ec=cec, lw=0.85, r=1.2)
        rbox(ax, cx + 1.2, 29.8, 28.4, 6.8, fc=cbg, ec="none", r=0.8)
        ax.text(cx + 15.4, 33.2, ctitle, ha="center", va="center", fontsize=6.75, fontweight="bold", color=ctc)
        rbox(ax, cx + 3.0, 22.6, 24.8, 6.0, fc=cbg, ec=cec, lw=0.6, r=0.7)
        ax.text(cx + 15.4, 25.6, cform, ha="center", va="center", fontsize=6.9, fontweight="bold", color=INK)
        ax.text(cx + 15.4, 12.0, cbody, ha="center", va="center", fontsize=6.25, color=INK)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return save_and_verify(fig, "fig_app_abc_2_causal_bidir_metrics.pdf", alias_name="fig_app_abc2.pdf", is_vb_slice=False)


# =============================================================================
# ARCHIVE PLATE 1: v5_appx_vb_m19_table41_resimpoint.pdf (#135 §0.2 M-19 Upgrade)
# =============================================================================
def gen_archive_m19_table41_resimpoint() -> list[Path]:
    fig = plt.figure(figsize=(10.20, 4.98))
    ax_bg = fig.add_axes([0, 0, 1, 1])
    ax_bg.set_xlim(0, 200)
    ax_bg.set_ylim(0, 100)
    ax_bg.axis("off")

    # Left Card: Constable Hardware Bypass vs Software Filter Wall + Thesis Table 4.1
    rbox(ax_bg, 1.4, 2.0, 96.2, 96.0, fc=LIGHT_BG, ec=BORDER, lw=0.9, r=1.8)
    hdr_strip(ax_bg, 1.4, 89.8, 96.2, 8.2, "(a) Constable Load Bypass vs. Trace Filter Wall (Thesis Table 4.1)", SOFT_RED, DRED, CRIMSON, fs=8.5)

    rbox(ax_bg, 3.4, 51.5, 92.2, 36.2, fc="white", ec=BORDER, lw=0.8, r=1.3)
    ax_bg.text(5.4, 83.8, "1. Silicon Hardware: Constable (ISCA '24)  \u2192  \u221215.4% Energy, 0 Trace Speedup",
               ha="left", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
    p1_boxes = [("Fetch 8W", 5.4, 16.5), ("Dispatch + xPRF", 24.4, 23.0), ("Bypass AGU/L1D", 49.9, 22.0), ("512-ROB Commit", 74.4, 19.2)]
    for bl, bx, bw in p1_boxes:
        fc_b = SOFT_BLUE if "Bypass" in bl else SOFT_SLATE
        ec_b = BLUE if "Bypass" in bl else NAVY
        rbox(ax_bg, bx, 72.8, bw, 7.6, fc=fc_b, ec=ec_b, lw=0.75, r=0.8)
        ax_bg.text(bx + bw / 2, 76.6, bl, ha="center", va="center", fontsize=6.85, fontweight="bold", color=NAVY)
    arrow(ax_bg, 22.1, 76.6, 24.2, 76.6, color=NAVY, lw=0.9, ms=6.5)
    arrow(ax_bg, 47.6, 76.6, 49.7, 76.6, color=BLUE, lw=0.9, ms=6.5)
    arrow(ax_bg, 72.1, 76.6, 74.2, 76.6, color=BLUE, lw=0.9, ms=6.5)

    ax_bg.text(5.4, 67.5, "2. Software Trace Filtering (~73% Non-Memory ALU / Branch):",
               ha="left", va="center", fontsize=7.5, fontweight="bold", color=DRED)
    rbox(ax_bg, 5.4, 54.0, 43.2, 10.2, fc=SOFT_RED, ec=CRIMSON, lw=0.85, r=0.9)
    ax_bg.text(27.0, 59.1, "Drop 8.9% Stable Loads (GSL)\nAmdahl Ceiling = 1/(1\u22120.089) = 1.10\u00d7", ha="center", va="center",
               fontsize=6.95, fontweight="bold", color=DRED)
    rbox(ax_bg, 50.4, 54.0, 43.2, 10.2, fc=SOFT_WARN, ec=ORANGE, lw=0.85, r=0.9)
    ax_bg.text(72.0, 59.1, "Even Dropping 100% of Loads (~27%)\nCaps Speedup \u2264 1.37\u00d7 & Breaks RAW!", ha="center", va="center",
               fontsize=6.95, fontweight="bold", color=DORANGE)

    # Bottom-left subbox: Thesis Table 4.1 + VitaBeta contrast
    rbox(ax_bg, 3.4, 4.2, 92.2, 45.0, fc="white", ec=NAVY, lw=0.85, r=1.3)
    rbox(ax_bg, 3.4, 41.8, 92.2, 7.4, fc=NAVY, ec="none", r=1.1)
    cols_x = [5.4, 52.0, 63.8, 75.5, 87.5]
    hdrs = ["Heuristic / Method (20 GAP)", "Speedup", "IPC Err", "Miss Err", "Lat Err"]
    for idx_c, (cx, ch) in enumerate(zip(cols_x, hdrs)):
        ax_bg.text(cx, 45.5, ch, ha="left" if idx_c == 0 else "center", va="center", fontsize=7.2, fontweight="bold", color="white")

    t41_rows = [
        ("Global Stable Loads (GSL)", "1.06\u00d7", "5.88%", "0.06%", "0.41%", SOFT_SLATE, CRIMSON),
        ("Reuse-Distance (RD) Filtering", "1.08\u00d7", "2.94%", "2.94%", "0.68%", "white", CRIMSON),
        ("Footprint-Based Filtering", "1.06\u00d7", "4.16%", "7.46%", "2.42%", SOFT_SLATE, CRIMSON),
        ("VitaBeta 2\u00d7 (Ordered Windows)", "1.96\u00d7", "4.20%", "1.46%", "1.27%", SOFT_TEAL, DTEAL),
        ("VitaBeta 10\u00d7 (Ordered Windows)", "9.87\u00d7", "9.60%", "4.01%*", "2.97%*", PALE_TEAL, DTEAL),
    ]
    for r_i, (mname, sp, ie, me, le, rbg, scol) in enumerate(t41_rows):
        ry = 34.6 - r_i * 7.2
        rbox(ax_bg, 4.2, ry, 90.6, 6.6, fc=rbg, ec="none", r=0.5)
        is_vb = "VitaBeta" in mname
        ax_bg.text(5.4, ry + 3.3, mname, ha="left", va="center", fontsize=7.1, fontweight="bold" if is_vb else "normal",
                   color=DTEAL if is_vb else INK)
        ax_bg.text(52.0, ry + 3.3, sp, ha="center", va="center", fontsize=7.3, fontweight="bold", color=scol)
        ax_bg.text(63.8, ry + 3.3, ie, ha="center", va="center", fontsize=7.1, fontweight="bold" if is_vb else "normal", color=INK)
        ax_bg.text(75.5, ry + 3.3, me, ha="center", va="center", fontsize=7.1, color=INK)
        ax_bg.text(87.5, ry + 3.3, le, ha="center", va="center", fontsize=7.1, color=INK)
    ax_bg.text(49.5, 5.4, "*10\u00d7 Miss/Lat across 126-trace consolidated suite (Table 4.5); GAP 2\u00d7 from Fig. 4.6.",
               ha="center", va="center", fontsize=6.3, color=SLATE)

    # Right Card: Sub-Window Re-SimPoint Granularity Blowup (1M -> 100K/50K/10K) + Fig. 4.1
    rbox(ax_bg, 100.4, 2.0, 98.2, 96.0, fc=LIGHT_BG, ec=BORDER, lw=0.9, r=1.8)
    hdr_strip(ax_bg, 100.4, 89.8, 98.2, 8.2, "(b) Re-SimPoint Sub-Window Warmup Blowup & GAP Comparison", SOFT_TEAL, DTEAL, TEAL, fs=8.5)

    # Shift left edge to 0.598 so y-tick labels sit comfortably inside the right card!
    ax_r1 = fig.add_axes([0.598, 0.545, 0.376, 0.295])
    clean_ax(ax_r1, "x")
    gran_lbls = [
        "VitaBeta 4\u00d7\n(Contiguous)",
        "1M Slices\n(k = 125)",
        "100K Slices\n(k = 1,250)",
        "50K Slices\n(k = 2,500)",
        "10K Slices\n(k = 12,500)",
    ]
    yg = np.arange(len(gran_lbls))[::-1]
    detail_m = np.array([125.0, 125.0, 125.0, 125.0, 125.0])
    warmup_m = np.array([0.0, 6.25, 62.5, 125.0, 625.0])

    ax_r1.barh(yg, detail_m, height=0.56, color=[TEAL, BLUE, BLUE, BLUE, BLUE], edgecolor=INK, linewidth=0.5, label="Detail Budget (125M)", zorder=3)
    ax_r1.barh(yg, warmup_m, left=detail_m, height=0.56, color=CRIMSON, edgecolor=INK, linewidth=0.5, alpha=0.85, label="50K/Cut Warmup Tax", zorder=3)
    ax_r1.axvline(500.0, color=DRED, linestyle="--", linewidth=1.0, zorder=4)
    ax_r1.text(508.0, 3.85, "Full 500M\nRegion!", ha="left", va="center", fontsize=6.7, fontweight="bold", color=DRED)

    cap_notes = [
        "0M tax \u2192 3.92\u00d7 (6.5% err)",
        "+6.3M \u2192 3.10\u00d7 (11.9% err)",
        "+62.5M \u2192 \u22642.67\u00d7 cap",
        "+125M \u2192 \u22642.00\u00d7 (noisy BBV)",
        "+625M = 750M (>500M!)",
    ]
    for yi, tot, nt in zip(yg, detail_m + warmup_m, cap_notes):
        tx_pos = tot + 10.0 if tot < 500 else 280.0
        tcol = "white" if tot > 500 else (DTEAL if tot == 125.0 else INK)
        ax_r1.text(tx_pos, yi, nt, va="center", ha="left", fontsize=6.55, fontweight="bold", color=tcol, zorder=5)

    ax_r1.set_yticks(yg)
    ax_r1.set_yticklabels(gran_lbls, fontsize=6.95, fontweight="bold")
    ax_r1.set_xlim(0, 790.0)
    ax_r1.set_xticks([0, 125, 250, 500, 750])
    ax_r1.set_xlabel("Simulated Instructions per 500M Region @ 4\u00d7 (Millions)", fontsize=7.6, labelpad=1.5)
    ax_r1.set_title("Why Finer Re-SimPoint Granularity Fails (00_vitabeta \u00a72.1)", fontsize=8.3, pad=3)
    # Place legend in the open white area around y=2.0 (right of +62.5M bar!) so 10K bar stays 100% clear!
    ax_r1.legend(loc="center right", bbox_to_anchor=(0.995, 0.56), fontsize=6.4, frameon=True,
                 facecolor="white", edgecolor=BORDER, borderpad=0.16)

    ax_r2 = fig.add_axes([0.598, 0.085, 0.376, 0.325])
    clean_ax(ax_r2, "y")
    rx = np.arange(3)
    rw = 0.33
    rs_err = [5.6, 11.9, 26.4]
    vb_err = [4.2, 6.5, 9.6]
    rs_sp = [1.50, 3.10, 6.60]
    vb_sp = [1.96, 3.92, 9.87]

    ax_r2.bar(rx - rw / 2, rs_err, width=rw, color=PALE_RED, edgecolor=CRIMSON, linewidth=0.75, label="Re-SimPoint (1M + 50K)", zorder=3)
    ax_r2.bar(rx + rw / 2, vb_err, width=rw, color=TEAL, edgecolor=INK, linewidth=0.6, label="SimPoint + VitaBeta", zorder=3)
    for i in range(3):
        ax_r2.text(rx[i] - rw / 2, rs_err[i] + 0.7, f"{rs_err[i]:.1f}%\n({rs_sp[i]:.2f}\u00d7)",
                   ha="center", va="bottom", fontsize=6.85, fontweight="bold", color=CRIMSON)
        ax_r2.text(rx[i] + rw / 2, vb_err[i] + 0.7, f"{vb_err[i]:.1f}%\n({vb_sp[i]:.2f}\u00d7)",
                   ha="center", va="bottom", fontsize=6.85, fontweight="bold", color=DTEAL)

    ax_r2.set_xticks(rx)
    ax_r2.set_xticklabels(["2\u00d7 (k=250)", "4\u00d7 (k=125)", "10\u00d7 (k=50)"], fontsize=7.6, fontweight="bold")
    ax_r2.set_ylim(0, 36.5)
    ax_r2.set_yticks([0, 10, 20, 30])
    ax_r2.set_ylabel("GAP IPC Error (%)", fontsize=7.9)
    ax_r2.set_title("Thesis Fig. 4.1: Cold-LLC Blowup (26.4% @ k=50) vs. VitaBeta", fontsize=8.3, pad=3)
    ax_r2.legend(loc="upper left", fontsize=6.7, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.15)

    return save_and_verify(fig, "v5_appx_vb_m19_table41_resimpoint.pdf", is_vb_slice=True, pad_inches=0.02)


# =============================================================================
# ARCHIVE PLATE 2: v5_appx_vb_m30_2x_4x_10x.pdf (#135 §0.2 M-30 Upgrade)
# =============================================================================
def gen_archive_m30_2x_4x_10x() -> list[Path]:
    fig = plt.figure(figsize=(10.20, 4.98))
    ax_bg = fig.add_axes([0, 0, 1, 1])
    ax_bg.set_xlim(0, 200)
    ax_bg.set_ylim(0, 100)
    ax_bg.axis("off")

    rbox(ax_bg, 1.4, 2.0, 101.6, 96.0, fc=LIGHT_BG, ec=BORDER, lw=0.9, r=1.8)
    hdr_strip(ax_bg, 1.4, 89.8, 101.6, 8.2, "(a) Restored 2\u00d7 Five-Metric & Speedup Benchmark (Thesis Fig. 4.6)", SOFT_BLUE, NAVY, NAVY, fs=8.5)

    ax_l = fig.add_axes([0.058, 0.135, 0.410, 0.685])
    clean_ax(ax_l, "y")
    ax_lr = ax_l.twinx()
    ax_lr.spines["top"].set_visible(False)

    cats = ["IPC\nErr", "Cache\nMiss", "Cache\nLat.", "TLB\nMiss", "TLB\nLat.", "Speedup\n(\u00d7)"]
    xc = np.arange(6)
    wc = 0.25

    gap_2x = [4.04, 1.46, 1.27, 6.67, 4.30]
    s06_2x = [2.50, 1.90, 1.93, 4.56, 6.13]
    s17_2x = [2.25, 1.06, 0.97, 1.79, 2.40]

    b_gap = ax_l.bar(xc[:5] - wc, gap_2x, width=wc, color=BLUE, edgecolor=INK, linewidth=0.5, label="GAP (20)", zorder=3)
    b_s06 = ax_l.bar(xc[:5], s06_2x, width=wc, color=TEAL, edgecolor=INK, linewidth=0.5, label="SPEC CPU2006 (47)", zorder=3)
    b_s17 = ax_l.bar(xc[:5] + wc, s17_2x, width=wc, color=ORANGE, edgecolor=INK, linewidth=0.5, label="SPEC CPU2017 (49)", zorder=3)

    for bars, col, dx in [(b_gap, NAVY, -0.02), (b_s06, DTEAL, 0.0), (b_s17, DORANGE, 0.02)]:
        for r in bars:
            v = r.get_height()
            ax_l.text(r.get_x() + r.get_width() / 2 + dx, v + 0.14, f"{v:.2f}", ha="center", va="bottom",
                      fontsize=6.1, fontweight="bold", color=col)

    ax_l.axvline(4.52, color=SLATE, linestyle="--", linewidth=0.9, zorder=4)
    sp_2x = [2.02, 1.99, 2.01]
    sp_cols = [BLUE, TEAL, ORANGE]
    sp_offs = [-wc - 0.02, 0.0, wc + 0.02]
    sp_dy = [0.05, 0.21, 0.05]  # Stagger middle 1.99x with subtle leader tick so 2.02x / 1.99x / 2.01x never crowd!
    for sv, sc, so, sdy, tc in zip(sp_2x, sp_cols, sp_offs, sp_dy, [NAVY, DTEAL, DORANGE]):
        ax_lr.bar([5.0 + so], [sv], width=wc, color=sc, edgecolor=INK, linewidth=0.5, zorder=3)
        ax_lr.text(5.0 + so, sv + sdy, f"{sv:.2f}\u00d7", ha="center", va="bottom", fontsize=5.95, fontweight="bold", color=tc)
    ax_lr.plot([5.0, 5.0], [2.00, 2.18], color=DTEAL, linewidth=0.65, zorder=5)

    ax_l.text(
        1.85,
        7.55,
        "Server (10) @ 2\u00d7: 1.37% IPC · 3.50% Miss · 2.20% Lat · 2.00\u00d7",
        ha="center",
        va="center",
        fontsize=6.35,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.15", facecolor=SOFT_BLUE, edgecolor=BLUE, linewidth=0.6),
        zorder=6,
    )

    ax_l.set_xticks(xc)
    ax_l.set_xticklabels(cats, fontsize=7.5, fontweight="bold")
    ax_l.set_xlim(-0.55, 5.55)
    ax_l.set_ylim(0, 8.6)
    ax_l.set_yticks([0, 2, 4, 6, 8])
    ax_l.set_ylabel("2\u00d7 Relative Error (%)", fontsize=8.3)
    ax_lr.set_ylim(0, 2.85)
    ax_lr.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])
    ax_lr.set_ylabel("Within-Region Speedup (\u00d7)", fontsize=8.1)
    ax_l.legend(loc="upper left", ncol=3, fontsize=6.55, frameon=True, facecolor="white", edgecolor=BORDER,
                borderpad=0.15, columnspacing=0.45)

    # Right Panel: 2x -> 4x -> 10x Consolidated (504 Runs) + Detector/Backbone 5-Metric Ablations
    rbox(ax_bg, 104.8, 2.0, 93.8, 96.0, fc=LIGHT_BG, ec=BORDER, lw=0.9, r=1.8)
    hdr_strip(ax_bg, 104.8, 89.8, 93.8, 8.2, "(b) 2\u00d7 / 4\u00d7 / 10\u00d7 Scaling (504 Runs) & Stage-2/3 Ablations", SOFT_TEAL, DTEAL, TEAL, fs=8.5)

    ax_rt = fig.add_axes([0.578, 0.545, 0.392, 0.295])
    clean_ax(ax_rt, "y")
    ratios = ["2\u00d7 (1.95\u00d7)", "4\u00d7 (3.90\u00d7)", "10\u00d7 (9.23\u00d7)"]
    xr = np.arange(3)
    wr = 0.175
    c_ipc = [3.46, 4.32, 5.47]
    c_mis = [2.37, 3.08, 4.01]
    c_lat = [1.93, 2.41, 2.97]
    c_prf = [0.32, 0.62, 1.06]
    c_cov = [0.23, 0.40, 0.66]

    b1 = ax_rt.bar(xr - 2 * wr, c_ipc, width=wr, color=NAVY, edgecolor=INK, linewidth=0.45, label="IPC", zorder=3)
    b2 = ax_rt.bar(xr - wr, c_mis, width=wr, color=BLUE, edgecolor=INK, linewidth=0.45, label="Cache Miss", zorder=3)
    b3 = ax_rt.bar(xr, c_lat, width=wr, color=TEAL, edgecolor=INK, linewidth=0.45, label="Cache Lat.", zorder=3)
    b4 = ax_rt.bar(xr + wr, c_prf, width=wr, color=ORANGE, edgecolor=INK, linewidth=0.45, label="Pref. \u0394IPC", zorder=3)
    b5 = ax_rt.bar(xr + 2 * wr, c_cov, width=wr, color=AMBER, edgecolor=INK, linewidth=0.45, label="Pref. Cov.", zorder=3)

    for bars, tcol in [(b1, NAVY), (b2, BLUE), (b3, DTEAL), (b4, DORANGE), (b5, DORANGE)]:
        for r in bars:
            v = r.get_height()
            ax_rt.text(r.get_x() + r.get_width() / 2, v + 0.14, f"{v:.2f}", ha="center", va="bottom",
                       fontsize=5.8, fontweight="bold", color=tcol)

    ax_rt.set_xticks(xr)
    ax_rt.set_xticklabels(ratios, fontsize=7.5, fontweight="bold")
    ax_rt.set_ylim(0, 7.2)
    ax_rt.set_yticks([0, 2, 4, 6])
    ax_rt.set_ylabel("504-Run Error (%)", fontsize=7.9)
    ax_rt.set_title("126 Traces \u00d7 4 Configs = 504 Runs (Tables 4.4\u20134.5)", fontsize=8.4, pad=3)
    ax_rt.legend(loc="upper left", ncol=5, fontsize=6.0, frameon=True, facecolor="white", edgecolor=BORDER,
                 borderpad=0.14, columnspacing=0.35, handletextpad=0.2)

    ax_rb = fig.add_axes([0.578, 0.090, 0.392, 0.320])
    clean_ax(ax_rb, "y")
    ab_lbls = [
        "TMix + AR\n(2\u00d7, 1.96\u00d7)",
        "TMix + L\u2082\n(2\u00d7, 2.04\u00d7)",
        "TNet + L\u2082\n(2\u00d7, 1.99\u00d7)",
        "CPU-Only\n(4\u00d7, 3.80\u00d7)",
        "Neural IF\n(4\u00d7, 3.89\u00d7)",
    ]
    xa = np.arange(5)
    wa = 0.26
    ab_ipc = [2.18, 2.87, 3.03, 2.78, 3.70]
    ab_mis = [1.25, 1.39, 1.79, 1.38, 2.10]
    ab_lat = [1.40, 1.42, 2.36, 1.92, 1.61]

    ba1 = ax_rb.bar(xa - wa, ab_ipc, width=wa, color=NAVY, edgecolor=INK, linewidth=0.45, label="IPC Err", zorder=3)
    ba2 = ax_rb.bar(xa, ab_mis, width=wa, color=TEAL, edgecolor=INK, linewidth=0.45, label="Cache-Miss Err", zorder=3)
    ba3 = ax_rb.bar(xa + wa, ab_lat, width=wa, color=ORANGE, edgecolor=INK, linewidth=0.45, label="Cache-Lat Err", zorder=3)

    for bars, tcol, dx in [(ba1, NAVY, -0.02), (ba2, DTEAL, 0.0), (ba3, DORANGE, 0.02)]:
        for r in bars:
            v = r.get_height()
            ax_rb.text(r.get_x() + r.get_width() / 2 + dx, v + 0.12, f"{v:.2f}", ha="center", va="bottom",
                       fontsize=5.8, fontweight="bold", color=tcol)

    ax_rb.plot([2.5, 2.5], [0, 4.10], color=SLATE, linestyle="--", linewidth=0.8, zorder=2)
    ax_rb.set_xticks(xa)
    ax_rb.set_xticklabels(ab_lbls, fontsize=6.85, fontweight="bold")
    ax_rb.set_ylim(0, 5.05)
    ax_rb.set_yticks([0, 1.5, 3.0, 4.5])
    ax_rb.set_ylabel("Geomean Error (%)", fontsize=7.9)
    ax_rb.set_title("2\u00d7 CPD Pairing (Table 4.7) & 4\u00d7 Stage-2 Modes (Fig. 4.10)", fontsize=8.4, pad=3)
    ax_rb.legend(loc="upper left", ncol=3, fontsize=6.2, frameon=True, facecolor="white", edgecolor=BORDER,
                 borderpad=0.14, columnspacing=0.45)

    return save_and_verify(fig, "v5_appx_vb_m30_2x_4x_10x.pdf", is_vb_slice=True, pad_inches=0.02)


# =============================================================================
# ARCHIVE PLATE 3: v5_appx_vb_alg41_eq42.pdf (#135 Part A M-VB-NEW-3 Optional PDF)
# =============================================================================
def gen_archive_alg41_eq42() -> list[Path]:
    fig = plt.figure(figsize=(10.20, 4.98))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Left Column: Complete Thesis Algorithm 4.1 ScaleAndMerge Pseudocode
    rbox(ax, 1.4, 2.0, 104.0, 96.0, fc=LIGHT_BG, ec=NAVY, lw=0.9, r=1.8)
    hdr_strip(ax, 1.4, 89.8, 104.0, 8.2, "(a) Thesis Algorithm 4.1: Complete ScaleAndMerge Pseudocode", SOFT_BLUE, NAVY, NAVY, fs=8.6)

    rbox(ax, 3.2, 4.2, 100.4, 83.6, fc="white", ec=BORDER, lw=0.8, r=1.2)
    alg_lines = [
        ("Require:", r"Cuts $\mathcal{C} = \{b_1 < \dots < b_m\}$, PTS $s_{1:L}$, $\rho \geq 1$, $w_{\min}{=}128, \alpha{=}64, g{=}32, \epsilon{=}0.02$", NAVY, True, None),
        ("Ensure:", r"Disjoint merged keep-list $\mathcal{M}^\star$ matching budget $B = \lfloor L/\rho \rfloor$ (or closest)", DTEAL, True, None),
        (" 1:", r"$B \leftarrow \lfloor L/\rho \rfloor$ ;  for each $b \in \mathcal{C}$:  $\Delta_b \leftarrow |\mathrm{med}(s_{b:b+g-1}) - \mathrm{med}(s_{b-g:b-1})|,\; w_b \leftarrow w_{\min} + \alpha\Delta_b$", INK, False, None),
        (" 2:", r"Procedure SM($\lambda$):   [Edge Clamp + Deterministic Left-to-Right Union Merge]", NAVY, True, None),
        (" 3:", r"    for each $b \in \mathcal{C}$ do  $h_b(\lambda) \leftarrow \max(w_{\min}, \lfloor \lambda w_b \rfloor)$", INK, False, None),
        (" 4:", r"    Collect $[\max(1, b - h_b(\lambda)),\, \min(L, b + h_b(\lambda))]$ ; sort & merge overlaps $\rightarrow \mathcal{M}$", INK, False, None),
        (" 5:", r"    $U \leftarrow \sum_{[p,q] \in \mathcal{M}} (q - p + 1)$ ;  return $(\mathcal{M}, U)$", INK, False, None),
        (" 6:", r"$(\mathcal{M}, U) \leftarrow \mathrm{SM}(1)$ ;  $(\mathcal{M}^\star, U^\star) \leftarrow (\mathcal{M}, U)$ ;  if $|U - B| \leq \epsilon B$ then return $\mathcal{M}$", INK, False, None),
        (" 7:", r"if $U > B$ then   [Hyper-Phasic Shrink & Infeasible 256-Inst Floor Guard]", DRED, True, SOFT_RED),
        (" 8:", r"    $(\mathcal{M}_0, U_0) \leftarrow \mathrm{SM}(0)$ ;  if $|U_0 - B| \leq \epsilon B$ then return $\mathcal{M}_0$", DRED, False, None),
        (" 9:", r"    if $|U_0 - B| < |U^\star - B|$ then $(\mathcal{M}^\star, U^\star) \leftarrow (\mathcal{M}_0, U_0)$", DRED, False, None),
        ("10:", r"    if $U_0 \geq B$ then return $\mathcal{M}^\star$   [Safe Floor Clamp: Preserves 512-ROB Warmup!]", DRED, True, SOFT_RED),
        ("11:", r"    $(\lambda_{\mathrm{lo}}, \lambda_{\mathrm{hi}}) \leftarrow (0, 1)$", INK, False, None),
        ("12:", r"else $(\lambda_{\mathrm{lo}}, \lambda_{\mathrm{hi}}) \leftarrow (1, 2)$ ; while $U < B$ and $\lambda_{\mathrm{hi}} < 2^{16}$: double $\lambda_{\mathrm{hi}}$, track $\mathcal{M}^\star$", INK, False, None),
        ("13:", r"while $(\lambda_{\mathrm{hi}} - \lambda_{\mathrm{lo}}) / \lambda_{\mathrm{hi}} > \epsilon$ do   [~20 Bisection Steps on Monotone $U(\lambda)$]", DTEAL, True, SOFT_TEAL),
        ("14:", r"    $\lambda \leftarrow (\lambda_{\mathrm{lo}} + \lambda_{\mathrm{hi}})/2$ ;  $(\mathcal{M}, U) \leftarrow \mathrm{SM}(\lambda)$ ;  update closest $(\mathcal{M}^\star, U^\star)$", INK, False, None),
        ("15:", r"    if $|U - B| \leq \epsilon B$ then return $\mathcal{M}$ ;  else Narrow $(\lambda_{\mathrm{lo}}, \lambda_{\mathrm{hi}})$", INK, False, None),
        ("16:", r"return $\mathcal{M}^\star$", NAVY, True, None),
    ]
    for idx, (lno, code_txt, col, is_b, row_bg) in enumerate(alg_lines):
        yy = 83.8 - idx * 4.45
        if row_bg is not None:
            rbox(ax, 4.0, yy - 1.6, 98.8, 4.1, fc=row_bg, ec="none", r=0.4)
        ax.text(4.8, yy + 0.4, lno, ha="left", va="center", fontsize=6.5, fontweight="bold", color=col)
        ax.text(13.8, yy + 0.4, code_txt, ha="left", va="center", fontsize=6.25, fontweight="bold" if is_b else "normal", color=col)

    # Right Column: Eq. 4.2 Multi-Anchor Huber Loss + Huber Curve
    rbox(ax, 107.2, 2.0, 91.4, 96.0, fc=LIGHT_BG, ec=TEAL, lw=0.9, r=1.8)
    hdr_strip(ax, 107.2, 89.8, 91.4, 8.2, "(b) Multi-Anchor Huber Formulation (Thesis Eq. 4.2, \u00a74.3.1)", SOFT_TEAL, DTEAL, TEAL, fs=8.5)

    rbox(ax, 109.2, 57.5, 87.4, 30.3, fc="white", ec=TEAL, lw=0.85, r=1.2)
    ax.text(152.9, 84.0, "Generalizing Group-Average Matching to Off-Core Subsystems:",
            ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY)
    rbox(ax, 110.8, 72.5, 84.2, 8.6, fc=SOFT_TEAL, ec=TEAL, lw=0.75, r=0.9)
    ax.text(
        152.9,
        76.8,
        r"$\mathcal{L}_{\mathrm{AC}}^{\mathrm{multi}} = \sum_{a \in \mathcal{A}} \sum_{k=1}^{K} \frac{|\mathcal{G}_k|}{L}\,\rho_\delta\!\left(\mu_k(s^{(a)}) - \tilde{r}_k^{(a)}\right)$",
        ha="center",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color=DTEAL,
    )

    channels = [
        ("IPC (Default)", "Used in all Ch. 4 evals", SOFT_TEAL, TEAL),
        ("L2 TLB Miss", "Exposes GC 4-level walks", SOFT_WARN, ORANGE),
        ("LLC MPKI", "Captures >2 MB sweeps", SOFT_BLUE, BLUE),
        ("MESI Coh.", "Tracks 4C M\u2192S sync", SOFT_RED, CRIMSON),
    ]
    for ci, (cname, csub, cbg, cec) in enumerate(channels):
        cx = 111.2 + (ci % 2) * 42.2
        cy = 65.2 if ci < 2 else 58.6
        rbox(ax, cx, cy, 40.6, 5.8, fc=cbg, ec=cec, lw=0.65, r=0.7)
        ax.text(cx + 20.3, cy + 2.9, f"{cname}: {csub}", ha="center", va="center", fontsize=6.4, fontweight="bold", color=INK)

    # Raised bottom from 0.165 -> 0.200 so x-label never touches the bottom Epistemic Scope box!
    ax_h = fig.add_axes([0.585, 0.200, 0.375, 0.295])
    clean_ax(ax_h, "both")
    e = np.linspace(-3.0, 3.0, 300)
    delta = 1.0
    l2 = 0.5 * e**2
    l1 = np.abs(e)
    huber = np.where(np.abs(e) <= delta, 0.5 * e**2, delta * (np.abs(e) - 0.5 * delta))
    ax_h.plot(e, l2, "--", color=CRIMSON, linewidth=1.15, label="Quadratic L\u2082 (500c DRAM spikes dominate)")
    ax_h.plot(e, l1, ":", color=SLATE, linewidth=1.15, label="Pure L\u2081 (Non-smooth kink at 0)")
    ax_h.plot(e, huber, "-", color=TEAL, linewidth=1.8, label=r"Huber $\rho_\delta(x)$ (Smooth + Linear Tail)")
    ax_h.set_xlim(-3.0, 3.0)
    ax_h.set_ylim(0, 4.6)
    ax_h.set_xticks([-2, -1, 0, 1, 2])
    ax_h.set_yticks([0, 2, 4])
    ax_h.set_xlabel(r"Group Residual $\mu_k(s) - \tilde{r}_k$", fontsize=7.6, labelpad=1.0)
    ax_h.set_ylabel("Penalty", fontsize=7.6)
    ax_h.legend(loc="upper center", fontsize=6.15, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.14)

    rbox(ax, 109.2, 4.0, 87.4, 7.2, fc=SOFT_WARN, ec=ORANGE, lw=0.75, r=0.9)
    ax.text(152.9, 7.6, "Scope: Eq. 4.2 formulated in Ch. 4 \u00a74.3.1; empirical Ch. 4 runs use IPC-only Eq. 4.1.",
            ha="center", va="center", fontsize=6.35, fontweight="bold", color=DORANGE)

    return save_and_verify(fig, "v5_appx_vb_alg41_eq42.pdf", is_vb_slice=True, pad_inches=0.02)


# =============================================================================
# ARCHIVE PLATE 4: v5_appx_vb_ct_speed_wall_full.pdf (#135 Part A M-CT-NEW-4)
# =============================================================================
def gen_archive_ct_speed_wall() -> list[Path]:
    src_svg = FINAL_ROOT / "figures" / "v2_svg" / "ov_speed_wall_full.svg"
    out_pdf = OUT_FIG_DIR / "v5_appx_vb_ct_speed_wall_full.pdf"
    svg_txt = src_svg.read_text(encoding="utf-8").replace("loopPoint", "LoopPoint")
    with tempfile.NamedTemporaryFile(mode="w", suffix=".svg", encoding="utf-8", delete=False) as tf:
        tf.write(svg_txt)
        tmp_svg = Path(tf.name)
    try:
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(out_pdf), str(tmp_svg)], check=True)
    finally:
        tmp_svg.unlink(missing_ok=True)
    _audit_pdf(out_pdf, is_vb_slice=False)
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(out_pdf), str(PNG_DIR / out_pdf.stem)],
        check=True,
    )
    print(f"  [OK] {out_pdf.name} [Type3=0, LoopPoint capitalized]")
    return [out_pdf]


# =============================================================================
# ARCHIVE PLATE 5: v5_appx_vb_ct_symbols_positioning.pdf (#135 Part A M-CT-NEW-8)
# =============================================================================
def gen_archive_ct_symbols_positioning() -> list[Path]:
    fig = plt.figure(figsize=(10.20, 4.98))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Top Half: Thesis Table 2.3 Overloaded Symbol Disambiguation
    rbox(ax, 1.4, 51.0, 197.2, 47.2, fc=LIGHT_BG, ec=NAVY, lw=0.9, r=1.8)
    hdr_strip(ax, 1.4, 90.2, 197.2, 8.0, "(a) Master Symbol Disambiguation Across Thesis Chapters 2\u20135 (Table 2.3)", SOFT_BLUE, NAVY, NAVY, fs=8.8)

    rbox(ax, 3.0, 82.8, 194.0, 6.2, fc=NAVY, ec="none", r=0.8)
    s_cols = [5.0, 32.0, 85.0, 141.0]
    s_hdrs = ["Symbol", "Ch. 2\u20133 (Tab-RD)", "Ch. 4 (VitaBeta)", "Ch. 5 (GPUsim)"]
    for cx, ch in zip(s_cols, s_hdrs):
        ax.text(cx, 85.9, ch, ha="left", va="center", fontsize=7.4, fontweight="bold", color="white")

    sym_rows = [
        (r"$b_t$", r"64B cache-block ID $\lfloor a_t / 64 \rfloor$", r"Boundary index $b_j \in \mathcal{C}$ (PELT)", r"Coalesced warp line count $|\mathcal{B}_t| \in [1..32]$"),
        (r"$B$", "Cache block bytes (64B CPU)", r"Kept instruction budget $\lfloor L / \rho \rfloor$", r"Warp access batch $\mathcal{B}_t$ (128B lines)"),
        (r"$\mathrm{RD}_0$ vs. $\mathrm{RD}_1$", "0-based (Eq. 2.2) vs. 1-based slot [1..64]", r"1-based $\log_2(1 + \mathrm{RD})$ (Stage-1 Dim 11)", r"Coupled $\mathrm{max}_k\,\mathrm{rd}_{\mathrm{line}}(\ell, t_k)$ (Thm. 5.5.1)"),
        (r"$rt_t$ vs. $V_t$", r"Scalar inter-reference step gap $\Delta t - 1$", "N/A (uses LRU stack RD)", r"Cumulative coalesced volume $V_t = \sum b_r$"),
        (r"$\tilde{r}_k$ vs. $s_t$", "N/A (non-speculative memory trace)", "Z-scored ROB batch IPC vs. per-inst PTS", "N/A (uses 23-bit SASS + MAX timestamps)"),
    ]
    for ri, (sym, c23, c4, c5) in enumerate(sym_rows):
        ry = 76.2 - ri * 6.1
        rbox(ax, 3.0, ry, 194.0, 5.6, fc="white" if ri % 2 == 0 else SOFT_SLATE, ec="none", r=0.5)
        ax.text(5.0, ry + 2.8, sym, ha="left", va="center", fontsize=7.2, fontweight="bold", color=NAVY)
        ax.text(32.0, ry + 2.8, c23, ha="left", va="center", fontsize=6.9, color=INK)
        ax.text(85.0, ry + 2.8, c4, ha="left", va="center", fontsize=6.9, color=DTEAL)
        ax.text(141.0, ry + 2.8, c5, ha="left", va="center", fontsize=6.9, color=DORANGE)

    # Bottom Half: Thesis Table 2.2 Comparative Positioning Matrix
    rbox(ax, 1.4, 2.0, 197.2, 47.0, fc=LIGHT_BG, ec=TEAL, lw=0.9, r=1.8)
    hdr_strip(ax, 1.4, 41.0, 197.2, 8.0, "(b) Comparative Positioning Against Prior Simulation Paradigms (Table 2.2)", SOFT_TEAL, DTEAL, TEAL, fs=8.8)

    rbox(ax, 3.0, 33.6, 194.0, 6.2, fc=DTEAL, ec="none", r=0.8)
    p_cols = [5.0, 42.0, 82.0, 136.0]
    p_hdrs = ["Prior Family", "Representative Tools", "Key Structural Limitation", "Advancement in This Dissertation"]
    for cx, ch in zip(p_cols, p_hdrs):
        ax.text(cx, 36.7, ch, ha="left", va="center", fontsize=7.4, fontweight="bold", color="white")

    pos_rows = [
        ("Statistical Synth.", "WEST, STM, HRD, Mocktails", "Marginal histograms miss joint (Op,Size,PC)", "Tab-RD: Causal GPT-2 + 64-slot stack (0.020 MAE)"),
        ("Tabular Gen. LMs", "GReaT, REaLTabFormer", "Decimal digit tokens break 64B block identity", "Tab-RD: Drops IC (\u221220% train) + exact stack mux"),
        ("Region Sampling", "SimPoint, SMARTS, LoopPoint", "Replays 80%+ redundant steady loops inside slice", "VitaBeta: GAM + AR(1)-PELT (9.23\u00d7 1C, 23.91\u00d7 4C)"),
        ("ML CPI Surrogates", "Ithemal, SimNet, Concorde", "Scalar CPI only; cannot test new C++ prefetchers", "VitaBeta: Native 64B trace for unmodified C++ sim"),
        ("Cycle GPU + RD", "GPGPU-Sim, Accel-Sim, MICRO'25", "Polls 80% empty SM stalls; unsectored 128B RD", "GPUsim: Next-Event + 5-int HOTL (21.3\u00d7, 0.41 pp)"),
    ]
    for ri, (pfam, ptools, plim, padv) in enumerate(pos_rows):
        ry = 27.0 - ri * 6.0
        rbox(ax, 3.0, ry, 194.0, 5.5, fc="white" if ri % 2 == 0 else SOFT_TEAL, ec="none", r=0.5)
        ax.text(5.0, ry + 2.75, pfam, ha="left", va="center", fontsize=7.1, fontweight="bold", color=NAVY)
        ax.text(42.0, ry + 2.75, ptools, ha="left", va="center", fontsize=6.85, color=SLATE)
        ax.text(82.0, ry + 2.75, plim, ha="left", va="center", fontsize=6.85, color=CRIMSON)
        ax.text(136.0, ry + 2.75, padv, ha="left", va="center", fontsize=6.85, fontweight="bold", color=DTEAL)

    return save_and_verify(fig, "v5_appx_vb_ct_symbols_positioning.pdf", is_vb_slice=False, pad_inches=0.02)


def main() -> None:
    configure_mathtext()
    print("=== Building 8 Part-C Dirty-Q&A & Chair-Primer Vector Figures ===")
    all_pdfs: list[Path] = []
    all_pdfs += gen_act1_composition()
    all_pdfs += gen_avb1_fseek_safety()
    all_pdfs += gen_avb2_neural_tv_tlb()
    all_pdfs += gen_avb3_scope_portability()
    all_pdfs += gen_avb4_multicore_looppoint()
    all_pdfs += gen_avb5_ipc_bias_floor()
    all_pdfs += gen_abc1_tlb_vipt_mesi()
    all_pdfs += gen_abc2_causal_bidir_metrics()

    print("\n=== Building 5 Restored/Upgraded Archive Plates (v5_appx_vb_*.pdf) ===")
    all_pdfs += gen_archive_m19_table41_resimpoint()
    all_pdfs += gen_archive_m30_2x_4x_10x()
    all_pdfs += gen_archive_alg41_eq42()
    all_pdfs += gen_archive_ct_speed_wall()
    all_pdfs += gen_archive_ct_symbols_positioning()

    print(f"\nSUCCESS: Built and verified {len(all_pdfs)} PDF files (0 Type-3 fonts, 0 banned tokens).")


if __name__ == "__main__":
    main()
