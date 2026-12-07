#!/usr/bin/env python3
"""
Shared Publication-Grade Vector Canvas & Progressive Page-Cloning Engine
for the PhD Final Defense Overhaul (`final_defense/figures/main/`).

Capabilities:
  1. Native Matplotlib 158.8 mm x 75.2 mm canvas (`Liberation Sans`, `pdf.fonttype=42`,
     0 Type 3 bitmap fonts) with generous whitespace, rounded semantic cards, byte/cycle
     rulers, and `save_progressive_fig()` for `Focus + Dim + Hide` page cloning:
       - Unspoken future zones (`j > step`): 100% hidden (`alpha=1.0` clean mask)
       - Spoken prior zones (`j < step`): Softly dimmed (`alpha=0.68` context veil)
       - Active focus zone (`j == step`): Full contrast + subtle accent focus frame
  2. Vector-Preserving `clone_pdf_focus_steps()` via `pdflatex` + TikZ:
     Takes any existing clean vector PDF, crops/scales to 158.8 mm x 75.2 mm without
     rasterizing, and emits `step1..stepK` progressive PDFs with exact `Focus + Dim + Hide`
     masks and 0 Type 3 fonts.
"""

from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Callable, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

FINAL_ROOT = Path(__file__).resolve().parents[2]
MAIN_FIG_DIR = FINAL_ROOT / "figures" / "main"
MAIN_FIG_DIR.mkdir(parents=True, exist_ok=True)

MM_TO_IN = 1.0 / 25.4
W_MM, H_MM = 158.8, 75.2

# Unified HKUST / MICS Academic Palette
NAVY       = "#003366"
DEEP_NAVY  = "#0B1F3A"
INK        = "#0F172A"
SLATE      = "#334155"
MUTED      = "#64748B"
BORDER     = "#CBD5E1"
LIGHT_BG   = "#F8FAFC"
SOFT_SLATE = "#F1F5F9"

BLUE       = "#0284C7"
MED_BLUE   = "#2563EB"
SOFT_BLUE  = "#EFF6FF"
PALE_BLUE  = "#DBEAFE"

TEAL       = "#0D8A72"
DARK_TEAL  = "#065F46"
SOFT_TEAL  = "#ECFDF5"
PALE_TEAL  = "#D1FAE5"

ORANGE     = "#D95F0E"
DARK_ORG   = "#9A3412"
AMBER      = "#D97706"
SOFT_AMBER = "#FEF3C7"
WARM_BG    = "#FFFBEB"

CRIMSON    = "#DC2626"
DARK_RED   = "#991B1B"
SOFT_RED   = "#FEF2F2"
PALE_RED   = "#FEE2E2"

PURPLE     = "#4F46E5"
SOFT_PURP  = "#EEF2FF"


def configure_rcparams() -> None:
    plt.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "custom",
        "mathtext.rm": "Liberation Sans",
        "mathtext.sf": "Liberation Sans",
        "mathtext.it": "Liberation Sans:italic",
        "mathtext.bf": "Liberation Sans:bold",
        "mathtext.cal": "Liberation Sans:italic",
        "axes.edgecolor": SLATE,
        "axes.linewidth": 0.70,
        "xtick.labelsize": 6.4,
        "ytick.labelsize": 6.4,
    })


configure_rcparams()


def new_canvas() -> tuple[plt.Figure, plt.Axes]:
    """Create a 1:1 158.8mm x 75.2mm coordinate canvas in physical millimeters."""
    fig = plt.figure(figsize=(W_MM * MM_TO_IN, H_MM * MM_TO_IN), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], frameon=False)
    ax.set_xlim(0.0, W_MM)
    ax.set_ylim(0.0, H_MM)
    ax.axis("off")
    return fig, ax


def mm_axes(fig: plt.Figure, x_mm: float, y_mm: float, w_mm: float, h_mm: float, zorder: int = 5) -> plt.Axes:
    ax = fig.add_axes([x_mm / W_MM, y_mm / H_MM, w_mm / W_MM, h_mm / H_MM], zorder=zorder)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SLATE)
    ax.spines["bottom"].set_color(SLATE)
    ax.tick_params(colors=INK, width=0.6, length=2.4, pad=1.8)
    return ax


def rbox(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    fc: str = "#FFFFFF",
    ec: str = BORDER,
    lw: float = 0.65,
    r: float = 1.3,
    ls: str = "-",
    zorder: int = 2,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
        alpha=alpha, zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def banner(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    badge: str,
    title: str,
    color: str = NAVY,
    soft_bg: str = SOFT_BLUE,
    fontsize: float = 7.4,
    badge_w: float = 14.0,
    zorder: int = 3,
) -> None:
    rbox(ax, x, y, w, h, fc=soft_bg, ec="none", r=1.2, zorder=zorder)
    ax.plot([x + 0.4, x + w - 0.4], [y, y], color=color, lw=1.0, zorder=zorder + 1)
    if badge:
        rbox(ax, x + 1.2, y + (h - 4.2) / 2.0, badge_w, 4.2, fc=color, ec="none", r=0.9, zorder=zorder + 1)
        ax.text(
            x + 1.2 + badge_w / 2.0, y + h / 2.0, badge,
            ha="center", va="center", fontsize=5.8, fontweight="bold", color="#FFFFFF", zorder=zorder + 2,
        )
        tx = x + 1.2 + badge_w + 1.8
    else:
        tx = x + 2.0
    tcol = DARK_ORG if color == ORANGE else (DARK_TEAL if color == TEAL else (DARK_RED if color == CRIMSON else color))
    ax.text(
        tx, y + h / 2.0, title,
        ha="left", va="center", fontsize=fontsize, fontweight="bold", color=tcol, zorder=zorder + 2,
    )


def pill(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str,
    fc: str = NAVY,
    tc: str = "#FFFFFF",
    ec: str = "none",
    lw: float = 0.5,
    fontsize: float = 6.3,
    bold: bool = True,
    r: float = 1.1,
    zorder: int = 4,
) -> None:
    rbox(ax, cx - w / 2.0, cy - h / 2.0, w, h, fc=fc, ec=ec, lw=lw, r=r, zorder=zorder)
    ax.text(
        cx, cy, text,
        ha="center", va="center",
        fontsize=fontsize, fontweight=("bold" if bold else "normal"),
        color=tc, zorder=zorder + 1,
    )


def arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = NAVY,
    lw: float = 1.1,
    rad: float = 0.0,
    ls: str = "-",
    zorder: int = 6,
    style: str = "-|>",
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=f"{style},head_length=3.5,head_width=2.3",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def verify_pdf_no_type3(pdf_path: Path) -> None:
    out = subprocess.run(
        ["pdffonts", str(pdf_path)], check=True, capture_output=True, text=True
    ).stdout
    for ln in out.splitlines()[2:]:
        if "Type 3" in ln:
            raise RuntimeError(f"Type 3 bitmap font detected in {pdf_path}:\n{out}")


ZoneSpec = tuple[float, float, float, float]  # (x_mm, y_mm, w_mm, h_mm)


def apply_focus_dim_hide_overlay(
    fig: plt.Figure,
    zones: Sequence[ZoneSpec],
    active_idx: int,
    focus_color: str = ORANGE,
    dim_alpha: float = 0.66,
    highlight_box: bool = True,
) -> None:
    """
    Overlay progressive Focus + Dim + Hide masks over `zones` (0-indexed):
      - j > active_idx: 100% hidden (`#FFFFFF`, alpha=1.0)
      - j < active_idx: softly dimmed (`#FFFFFF`, alpha=dim_alpha)
      - j == active_idx: crisp full contrast + optional subtle accent frame
    """
    ov = fig.add_axes([0.0, 0.0, 1.0, 1.0], frameon=False, zorder=200)
    ov.set_xlim(0.0, W_MM)
    ov.set_ylim(0.0, H_MM)
    ov.axis("off")

    for j, (zx, zy, zw, zh) in enumerate(zones):
        if j > active_idx:
            ov.add_patch(
                Rectangle(
                    (zx - 0.35, zy - 0.35), zw + 0.70, zh + 0.70,
                    facecolor="#FFFFFF", edgecolor="none", alpha=1.0, zorder=205,
                )
            )
        elif j < active_idx:
            ov.add_patch(
                Rectangle(
                    (zx - 0.25, zy - 0.25), zw + 0.50, zh + 0.50,
                    facecolor="#FFFFFF", edgecolor="none", alpha=dim_alpha, zorder=202,
                )
            )
        elif j == active_idx and highlight_box:
            ov.add_patch(
                FancyBboxPatch(
                    (zx + 0.15, zy + 0.15), zw - 0.30, zh - 0.30,
                    boxstyle="round,pad=0,rounding_size=1.4",
                    facecolor="none", edgecolor=focus_color, linewidth=1.15,
                    alpha=0.92, zorder=210,
                )
            )


def dim_zone(ax: plt.Axes, x: float, y: float, w: float, h: float, alpha: float = 0.62, r: float = 1.5, zorder: int = 180) -> None:
    """Softly dim an already-explained panel while keeping it legible for context."""
    rbox(ax, x - 0.15, y - 0.15, w + 0.30, h + 0.30, fc="#FFFFFF", ec="none", lw=0.0, r=r, zorder=zorder, alpha=alpha)


def focus_zone(ax: plt.Axes, x: float, y: float, w: float, h: float, color: str = ORANGE, lw: float = 1.15, r: float = 1.5, zorder: int = 190) -> None:
    """Highlight the active focus panel with a crisp accent border."""
    rbox(ax, x + 0.10, y + 0.10, w - 0.20, h - 0.20, fc="none", ec=color, lw=lw, r=r, zorder=zorder, alpha=0.95)


def save_stepwise_fig(
    draw_step_fn: Callable[[int], plt.Figure],
    stem: str,
    k_steps: int,
    out_dir: Path = MAIN_FIG_DIR,
) -> list[Path]:
    """
    Render `step = 1 .. k_steps` where `draw_step_fn(step)` omits future panels (`j > step`)
    at draw time (preventing any tick/label bleed), dims `j < step`, and highlights `j == step`.
    """
    written: list[Path] = []
    for step in range(1, k_steps + 1):
        fig = draw_step_fn(step)
        suffix = f"_step{step}" if step < k_steps else ""
        out_pdf = out_dir / f"{stem}{suffix}.pdf"
        fig.savefig(out_pdf, format="pdf")
        plt.close(fig)
        verify_pdf_no_type3(out_pdf)
        written.append(out_pdf)
    return written


def save_single_fig(fig: plt.Figure, stem: str, out_dir: Path = MAIN_FIG_DIR) -> Path:
    out_pdf = out_dir / f"{stem}.pdf"
    fig.savefig(out_pdf, format="pdf")
    plt.close(fig)
    verify_pdf_no_type3(out_pdf)
    return out_pdf


def save_progressive_fig(
    draw_fn: Callable[[], plt.Figure],
    stem: str,
    zones: Sequence[ZoneSpec],
    focus_colors: Sequence[str] | str = ORANGE,
    dim_alpha: float = 0.66,
    highlight_last: bool = True,
    out_dir: Path = MAIN_FIG_DIR,
) -> list[Path]:
    """
    Render K progressive cloned PDFs (`{stem}_step1.pdf` .. `{stem}_step{K-1}.pdf`, `{stem}.pdf`)
    from `draw_fn()` using `Focus + Dim + Hide` over `zones`.
    """
    k_steps = len(zones)
    if isinstance(focus_colors, str):
        colors = [focus_colors] * k_steps
    else:
        colors = list(focus_colors)

    written: list[Path] = []
    for idx in range(k_steps):
        fig = draw_fn()
        hl = highlight_last if (idx == k_steps - 1) else True
        apply_focus_dim_hide_overlay(
            fig, zones, active_idx=idx,
            focus_color=colors[idx], dim_alpha=dim_alpha, highlight_box=hl,
        )
        suffix = f"_step{idx + 1}" if idx < k_steps - 1 else ""
        out_pdf = out_dir / f"{stem}{suffix}.pdf"
        fig.savefig(out_pdf, format="pdf")
        plt.close(fig)
        verify_pdf_no_type3(out_pdf)
        written.append(out_pdf)
    return written


def clone_pdf_focus_steps(
    src_pdf: Path,
    stem: str,
    zones: Sequence[ZoneSpec],
    focus_colors: Sequence[str] | str = "D95F0E",
    dim_opacity: float = 0.66,
    highlight_last: bool = True,
    out_dir: Path = MAIN_FIG_DIR,
) -> list[Path]:
    """
    Vector-preserving `pdflatex` + TikZ progressive cloner for an existing clean PDF:
      - Scales/centers `src_pdf` inside 158.8mm x 75.2mm with `keepaspectratio`
      - Masks future `zones` (`j > idx`) with solid white
      - Dims earlier `zones` (`j < idx`) with `fill opacity=dim_opacity`
      - Highlights active `zones[idx]` with a rounded vector border
    """
    if not src_pdf.is_file():
        raise FileNotFoundError(f"Missing source vector PDF: {src_pdf}")
    k_steps = len(zones)
    if isinstance(focus_colors, str):
        hex_cols = [focus_colors.lstrip("#")] * k_steps
    else:
        hex_cols = [c.lstrip("#") for c in focus_colors]

    written: list[Path] = []
    with tempfile.TemporaryDirectory(prefix=f"clone_{stem}_") as tmpdir:
        tmp = Path(tmpdir)
        for idx in range(k_steps):
            suffix = f"_step{idx + 1}" if idx < k_steps - 1 else ""
            out_name = f"{stem}{suffix}"
            overlay_cmds: list[str] = []
            for j, (zx, zy, zw, zh) in enumerate(zones):
                x1, y1, x2, y2 = zx, zy, zx + zw, zy + zh
                if j > idx:
                    overlay_cmds.append(
                        f"\\fill[white] ({x1 - 0.35:.2f},{y1 - 0.35:.2f}) rectangle ({x2 + 0.35:.2f},{y2 + 0.35:.2f});"
                    )
                elif j < idx:
                    overlay_cmds.append(
                        f"\\fill[white, fill opacity={dim_opacity:.2f}] ({x1 - 0.25:.2f},{y1 - 0.25:.2f}) rectangle ({x2 + 0.25:.2f},{y2 + 0.25:.2f});"
                    )
                elif j == idx and (highlight_last or idx < k_steps - 1):
                    overlay_cmds.append(
                        f"\\definecolor{{focCol}}{{HTML}}{{{hex_cols[idx]}}}"
                        f"\\draw[draw=focCol, line width=1.10pt, rounded corners=1.4mm] "
                        f"({x1 + 0.15:.2f},{y1 + 0.15:.2f}) rectangle ({x2 - 0.15:.2f},{y2 - 0.15:.2f});"
                    )

            tex_code = (
                "\\documentclass[tikz,border=0pt]{standalone}\n"
                "\\usepackage[T1]{fontenc}\n"
                "\\usepackage{graphicx,xcolor,tikz}\n"
                "\\pdfinfoomitdate=1\n"
                "\\begin{document}\n"
                "\\begin{tikzpicture}[x=1mm,y=1mm]\n"
                f"  \\useasboundingbox (0,0) rectangle ({W_MM:.2f},{H_MM:.2f});\n"
                f"  \\fill[white] (0,0) rectangle ({W_MM:.2f},{H_MM:.2f});\n"
                f"  \\node[inner sep=0pt, anchor=center] at ({W_MM / 2.0:.2f},{H_MM / 2.0:.2f}) "
                f"{{\\includegraphics[width={W_MM:.2f}mm,height={H_MM:.2f}mm,keepaspectratio]{{{src_pdf.as_posix()}}}}};\n"
                "  " + "\n  ".join(overlay_cmds) + "\n"
                "\\end{tikzpicture}\n"
                "\\end{document}\n"
            )
            tex_file = tmp / f"{out_name}.tex"
            tex_file.write_text(tex_code, encoding="utf-8")
            res = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{out_name}.tex"],
                cwd=str(tmp), capture_output=True, text=True,
            )
            if res.returncode != 0:
                raise RuntimeError(f"pdflatex failed cloning {out_name}:\n{res.stdout[-2000:]}")
            dst_pdf = out_dir / f"{out_name}.pdf"
            shutil.copy2(tmp / f"{out_name}.pdf", dst_pdf)
            verify_pdf_no_type3(dst_pdf)
            written.append(dst_pdf)
    return written
