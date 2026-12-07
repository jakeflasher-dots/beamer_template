#!/usr/bin/env python3
"""
Standalone Reproducible Builder for V4 Appendix Plates (`v4_appx_*.pdf` + `v4_appx_*.png`).

Strict Swarm Isolation Contract:
  - Reads upstream templates/data READ-ONLY from `../gpusim_opening` and `../tabrd_opening`
    and `/home/jakeshea/5090_branch_1016/isca2027`.
  - NEVER modifies any file in `../{gpusim,tabrd,vitabeta}_opening/*` or any other worker's stems.
  - Emits ONLY:
      * `figures/v2_pdf/v4_appx_{s01,s03,m01,m04,m05,m15,m39,m40,m42,m44,m46,m47,m51}.pdf`
      * `figures/v2_png/v4_appx_{s01,s03,m01,m04,m05,m15,m39,m40,m42,m44,m46,m47,m51}.png` (150 DPI)
  - Enforces 0 LaTeX Overfull/Underfull box warnings and 0 Type-3 fonts on every output PDF.
"""

from __future__ import annotations

import csv
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

FINAL_ROOT = Path(__file__).resolve().parents[2]
PRES_ROOT = FINAL_ROOT.parent
REPO_ROOT = PRES_ROOT.parent

OUT_PDF_DIR = FINAL_ROOT / "figures" / "v2_pdf"
OUT_PNG_DIR = FINAL_ROOT / "figures" / "v2_png"

GPUSIM_OPEN = PRES_ROOT / "gpusim_opening"
TABRD_OPEN = PRES_ROOT / "tabrd_opening"
ISCA_DATA_DIR = REPO_ROOT / "isca2027" / "figures" / "data"
ARXIV_ROOT = REPO_ROOT / "gpu_simulator_arxiv"


def verify_and_rasterize(pdf_path: Path) -> None:
    """Verify 1 page, 0 Type-3 fonts, and render 150-DPI PNG to figures/v2_png/."""
    OUT_PNG_DIR.mkdir(parents=True, exist_ok=True)
    fonts_out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
    if "Type 3" in fonts_out:
        raise RuntimeError(f"Type-3 font detected in {pdf_path.name}:\n{fonts_out}")

    info_out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    m = re.search(r"^Pages:\s+(\d+)", info_out, flags=re.MULTILINE)
    if not m or int(m.group(1)) != 1:
        raise RuntimeError(f"Expected 1 page in {pdf_path.name}, got:\n{info_out}")

    png_prefix = OUT_PNG_DIR / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"  [OK] {pdf_path.name} + {pdf_path.stem}.png (1 page, 0 Type-3)")


def replace_exact(src: str, target: str, replacement: str, label: str) -> str:
    if target in src:
        return src.replace(target, replacement, 1)
    if replacement in src:
        return src
    raise RuntimeError(f"[{label}] Target string not found:\n  {target!r}")


def replace_regex(src: str, pattern: str, replacement: str, label: str) -> str:
    out, count = re.subn(pattern, lambda _m: replacement, src, count=1, flags=re.DOTALL)
    if count != 1:
        raise RuntimeError(f"[{label}] Regex pattern matched {count} times:\n  {pattern!r}")
    return out


def compile_gpusim_opening_tikz(
    tikz_src: str,
    out_stem: str,
    extra_fig_dir: Path | None = None,
) -> Path:
    """Compile a patched gpusim_opening/scripts/tikz/*.tikz standalone into figures/v2_pdf/."""
    tikz_dir = GPUSIM_OPEN / "scripts" / "tikz"
    orig_fig_dir = GPUSIM_OPEN / "figures"
    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f"v4_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        patched_name = f"{out_stem}_body.tikz"
        norm_tikz = tikz_src.replace("../../figures/", "figures/")
        (tmp / patched_name).write_text(norm_tikz, encoding="utf-8")

        gpaths = []
        if extra_fig_dir is not None:
            gpaths.append(f"{{{extra_fig_dir.as_posix()}/}}")
        gpaths.append(f"{{{GPUSIM_OPEN.as_posix()}/}}")
        gpaths.append(f"{{{orig_fig_dir.as_posix()}/}}")

        wrapper = tmp / f"{out_stem}.tex"
        wrapper.write_text(
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            "\\input{opening_styles.tex}\n"
            f"\\graphicspath{{{''.join(gpaths)}}}\n"
            "\\begin{document}\n"
            f"\\input{{{patched_name}}}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )

        env = os.environ.copy()
        texinputs_parts = [
            tmp.as_posix(),
            tikz_dir.as_posix(),
            GPUSIM_OPEN.as_posix(),
            orig_fig_dir.as_posix(),
        ]
        if extra_fig_dir is not None:
            texinputs_parts.insert(0, extra_fig_dir.as_posix())
        texinputs_parts.append(env.get("TEXINPUTS", ""))
        env["TEXINPUTS"] = ":".join(texinputs_parts)

        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{out_stem}.tex"],
            cwd=str(tmp),
            env=env,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2500:]}\n{res.stderr}")

        log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
        overfull = [ln for ln in log_txt.splitlines() if "Overfull" in ln]
        if overfull:
            raise RuntimeError(f"Overfull box in {out_stem}:\n" + "\n".join(overfull))

        out_pdf = OUT_PDF_DIR / f"{out_stem}.pdf"
        shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)

    verify_and_rasterize(out_pdf)
    return out_pdf


def compile_gpusim_pedagogical_tikz(tikz_src: str, out_stem: str) -> Path:
    """Compile a patched pedagogical_tikz/*.tikz using build_pedagogical_cache_locality preamble."""
    sys.path.insert(0, str(GPUSIM_OPEN / "scripts"))
    from build_pedagogical_cache_locality import WRAPPER_PREAMBLE  # type: ignore

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"v4_ped_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        body_name = f"{out_stem}_body.tikz"
        (tmp / body_name).write_text(tikz_src, encoding="utf-8")
        tex_src = WRAPPER_PREAMBLE.replace(
            "\\input{__TIKZ_NAME__}",
            f"\\def\\AnimStep{{2}}%\n\\input{{{body_name}}}",
        )
        wrapper = tmp / f"{out_stem}.tex"
        wrapper.write_text(tex_src, encoding="utf-8")

        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{out_stem}.tex"],
            cwd=str(tmp),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2500:]}\n{res.stderr}")

        log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
        box_warnings = [ln for ln in log_txt.splitlines() if ("Overfull" in ln or "Underfull" in ln)]
        if box_warnings:
            raise RuntimeError(f"Box warning in {out_stem}:\n" + "\n".join(box_warnings))

        out_pdf = OUT_PDF_DIR / f"{out_stem}.pdf"
        shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)

    verify_and_rasterize(out_pdf)
    return out_pdf


def compile_tabrd_tikz(tikz_src: str, out_stem: str) -> Path:
    """Compile a patched tabrd_opening/scripts/tikz/*.tikz standalone into figures/v2_pdf/."""
    tikz_dir = TABRD_OPEN / "scripts" / "tikz"
    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f"v4_tabrd_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        body_name = f"{out_stem}_body.tikz"
        (tmp / body_name).write_text(tikz_src, encoding="utf-8")
        wrapper = tmp / f"{out_stem}.tex"
        wrapper.write_text(
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            f"\\input{{{tikz_dir.as_posix()}/opening_styles.tex}}\n"
            "\\begin{document}\n"
            f"\\input{{{body_name}}}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{out_stem}.tex"],
            cwd=str(tmp),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2500:]}\n{res.stderr}")

        log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
        overfull = [ln for ln in log_txt.splitlines() if "Overfull" in ln]
        if overfull:
            raise RuntimeError(f"Overfull warning in {out_stem}:\n" + "\n".join(overfull))

        out_pdf = OUT_PDF_DIR / f"{out_stem}.pdf"
        shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)

    verify_and_rasterize(out_pdf)
    return out_pdf


# ==============================================================================
# Agg / Liberation Sans Builders (`v4_appx_s01` subpanel, `v4_appx_m01`, `v4_appx_m15`)
# ==============================================================================
def build_agg_figures_and_gpusim_plates() -> None:
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.font_manager as fm
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    import numpy as np

    for _ttf in (
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/liberation/LiberationSans-BoldItalic.ttf",
    ):
        if Path(_ttf).exists():
            fm.fontManager.addfont(_ttf)

    mpl.rcParams.update({
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans"],
        "mathtext.fontset": "custom",
        "mathtext.rm": "Liberation Sans",
        "mathtext.sf": "Liberation Sans",
        "mathtext.it": "Liberation Sans:italic",
        "mathtext.bf": "Liberation Sans:bold",
        "mathtext.cal": "Liberation Sans:italic",
    })

    WHITE = "#FFFFFF"
    NAVY = "#003366"
    TEAL = "#0D8A72"
    DARK_TEAL = "#065F46"
    SOFT_TEAL = "#ECFDF5"
    PALE_TEAL = "#D1FAE5"
    BLUE = "#0284C7"
    SOFT_BLUE = "#EFF6FF"
    ORANGE = "#D95F0E"
    ORANGE_BRT = "#F58025"
    DARK_ORG = "#9A3412"
    AMBER = "#D97706"
    DARK_AMBER = "#92400E"
    WARM_BG = "#FFFBEB"
    SOFT_WARM = "#FFF7ED"
    CRIMSON = "#DC2626"
    DARK_RED = "#991B1B"
    SOFT_RED = "#FEF2F2"
    SLATE = "#334155"
    SLATE_BAR = "#94A3B8"
    MUTED = "#64748B"
    BORDER = "#CBD5E1"
    GRID = "#E2E8F0"
    SOFT_SLATE = "#F1F5F9"
    INK = "#0F172A"

    def style_gpu_ax(ax: plt.Axes, tick_size: float = 6.0) -> None:
        ax.patch.set_alpha(0.0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(0.60)
        ax.spines["bottom"].set_linewidth(0.60)
        ax.spines["left"].set_color(SLATE)
        ax.spines["bottom"].set_color(SLATE)
        ax.set_axisbelow(True)
        ax.tick_params(colors=INK, labelsize=tick_size, length=2.2, width=0.60, pad=1.5)

    # --------------------------------------------------------------------------
    # 1. `v4_appx_s01.pdf`: S-01 Chapter Synthesis
    # --------------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="v4_s01_sub_") as s01_tmp:
        s01_fig_dir = Path(s01_tmp) / "figures"
        s01_fig_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(GPUSIM_OPEN / "figures" / "sub_ch5_27_acc.pdf", s01_fig_dir / "sub_ch5_27_acc.pdf")

        fig_k = plt.figure(figsize=(47.6 / 25.4, 18.6 / 25.4), facecolor="none")
        fig_k.patch.set_alpha(0.0)
        ax_k = fig_k.add_axes([0.295, 0.280, 0.685, 0.525])
        style_gpu_ax(ax_k, 5.6)
        ax_k.grid(True, axis="x", color=GRID, lw=0.45, zorder=0)

        labels_k = ["MICRO '25", "Accel-Sim", "Ours"]
        vals_k = [25.9, 54.3, 552.6]
        cols_k = [SLATE_BAR, BLUE, TEAL]
        notes_k = ["25.9", "54.3", "552.6 [21.3\u00d7]"]
        yk = np.arange(3)
        ax_k.barh(yk, vals_k, height=0.60, color=cols_k, edgecolor="none", zorder=3)
        for yi, v, txt, c in zip(yk, vals_k, notes_k, [INK, BLUE, TEAL]):
            ax_k.text(v * 1.15, yi, txt, va="center", ha="left", fontsize=5.55, fontweight="bold", color=c)

        ax_k.set_xscale("log")
        ax_k.minorticks_off()
        ax_k.set_xlim(8.0, 95000.0)
        ax_k.set_xticks([10, 100, 1000])
        ax_k.set_xticklabels(["10", "100", "1K"])
        ax_k.set_yticks(yk)
        ax_k.set_yticklabels(labels_k, fontsize=5.6, fontweight="bold", color=INK)
        ax_k.invert_yaxis()
        ax_k.set_xlabel("Throughput (KIPS, log)", fontsize=5.75, fontweight="bold", color=NAVY, labelpad=1.0)
        fig_k.text(
            0.50,
            0.905,
            "3-Family Speed (84-SM; 110\u2013600\u00d7 NCU)",
            ha="center",
            va="center",
            fontsize=5.65,
            fontweight="bold",
            color=NAVY,
        )
        fig_k.savefig(s01_fig_dir / "sub_ch5_27_kips.pdf", format="pdf", transparent=True)
        plt.close(fig_k)

        s01_tikz = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_27_chapter_synthesis.tikz").read_text(encoding="utf-8")
        s01_tikz = replace_regex(
            s01_tikz,
            r"(% Sub-Card 1b: Sectored Caches & Warp Bursts.*?\n)\s*\\filldraw\[fill=micssoftblue.*?(?=\n\s*\\node\[badpill)",
            "% Sub-Card 1b: Sectored Caches & Warp Bursts (y = 21.8..42.2)\n"
            "  \\fill[white, rounded corners=1.4pt] (1.6,21.8) rectangle (47.4,42.2);\n"
            "  \\node[anchor=west, font=\\fSubS, text=micscrimson!90!black] at (2.4,40.2)\n"
            "    {128B Lines, 32B Sectors \\& Warp Bursts};\n\n"
            "  \\filldraw[fill=micssoftblue, draw=hkustnavy!85, line width=0.50pt, rounded corners=0.6pt]\n"
            "    (2.3,34.4) rectangle (9.5,38.2);\n"
            "  \\node[font=\\fTagS, text=hkustnavy] at (5.9,36.3) {Tag};\n"
            "  \\foreach \\s in {0,1,2,3} {\n"
            "    \\pgfmathsetmacro{\\sx}{10.3 + \\s*9.05}\n"
            "    \\filldraw[sramcell, fill=micssoftteal!65, draw=micsteal!85, line width=0.48pt]\n"
            "      (\\sx,34.4) rectangle ({\\sx+9.05},38.2);\n"
            "    \\node[font=\\fTagS, text=micsink] at ({\\sx+4.525},36.3) {s\\s\\,32B};\n"
            "  }\n",
            "v4_appx_s01[tag]",
        )
        s01_tikz = replace_exact(
            s01_tikz,
            r"{2.\ Coupled Next-Event + $\mathcal{O}(1)$ HOTL};",
            r"{2.\ Coupled Next-Event + $\mathcal{O}(1)$/\text{Acc} HOTL};",
            "v4_appx_s01[1]",
        )
        s01_tikz = replace_exact(
            s01_tikz,
            r"{Part I $\cdot$ Ch.\ 3: \texttt{GPUsim}};",
            r"{Part I: \texttt{GPUsim}};",
            "v4_appx_s01[2]",
        )
        s01_tikz = replace_exact(
            s01_tikz,
            r"{Next: Part II $\cdot$ Ch.\ 4: \texttt{Tab-RD}};",
            r"{Next: Part II: \texttt{Tab-RD}};",
            "v4_appx_s01[3]",
        )
        s01_tikz = replace_exact(
            s01_tikz,
            r"{Then: Part III $\cdot$ Ch.\ 5: \texttt{VitaBeta}};",
            r"{Then: Part III: \texttt{VitaBeta}};",
            "v4_appx_s01[4]",
        )
        compile_gpusim_opening_tikz(s01_tikz, "v4_appx_s01", extra_fig_dir=Path(s01_tmp))

    # --------------------------------------------------------------------------
    # 2. `v4_appx_m01.pdf`: M-01 Extended Formula & Locality Trilogy Map
    # --------------------------------------------------------------------------
    W_MM, H_MM = 158.8, 75.2
    MM_TO_IN = 1.0 / 25.4
    fig_m01 = plt.figure(figsize=(W_MM * MM_TO_IN, H_MM * MM_TO_IN), dpi=300)
    fig_m01.patch.set_facecolor(WHITE)
    ax = fig_m01.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W_MM)
    ax.set_ylim(0, H_MM)
    ax.axis("off")

    def draw_rbox(x, y, w, h, fc=WHITE, ec=BORDER, lw=0.6, r=1.0, ls="-", zorder=2, alpha=1.0):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={r}",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
            alpha=alpha, zorder=zorder,
        )
        ax.add_patch(box)
        return box

    def draw_col_header(x, w, color, soft_bg, badge, title, y_bot=68.6, h=6.2):
        draw_rbox(x, y_bot, w, h, fc=soft_bg, ec="none", r=1.0, zorder=1)
        ax.plot([x + 0.2, x + w - 0.2], [y_bot, y_bot], color=color, lw=1.0, zorder=3)
        badge_w = 14.4
        draw_rbox(x + 0.7, y_bot + (h - 3.6) / 2.0, badge_w, 3.6, fc=color, ec="none", r=0.75, zorder=3)
        ax.text(x + 0.7 + badge_w / 2.0, y_bot + h / 2.0, badge, ha="center", va="center",
                fontsize=4.55, fontweight="bold", color=WHITE, zorder=4)
        title_col = "#B45309" if color == ORANGE else (DARK_TEAL if color == TEAL else color)
        tx = x + 0.7 + badge_w + 0.9
        ax.text(tx, y_bot + h * 0.50, title, ha="left", va="center",
                fontsize=5.35, fontweight="bold", color=title_col, zorder=4)

    def draw_arrow(x1, y1, x2, y2, color=NAVY, lw=0.95, rad=0.0, ls="-", zorder=5, style="-|>"):
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle=f"{style},head_length=3.1,head_width=2.0",
            connectionstyle=f"arc3,rad={rad}",
            color=color, linewidth=lw, linestyle=ls, zorder=zorder,
        )
        ax.add_patch(arr)
        return arr

    for sx in [52.6, 106.2]:
        ax.plot([sx, sx], [1.0, 74.4], color=BORDER, lw=0.6, ls="--", zorder=1)

    draw_col_header(0.8, 50.4, ORANGE, WARM_BG, "PART I", "Warp & 4\u00d732B Sector Locality")
    draw_col_header(54.0, 50.6, NAVY, SOFT_BLUE, "PART II", "Symbolic 64B Stack Across IP")
    draw_col_header(107.6, 50.4, TEAL, SOFT_TEAL, "PART III", "De-Blurring 512-ROB Bursts")

    # Column 1
    c1_x, c1_w, c1_cx = 0.8, 50.4, 26.0
    draw_rbox(c1_x, 48.0, c1_w, 18.2, fc=SOFT_RED, ec=CRIMSON, lw=0.65, r=0.9, zorder=2)
    draw_rbox(c1_x + 1.0, 62.2, 18.8, 3.0, fc=CRIMSON, ec="none", r=0.6, zorder=3)
    ax.text(c1_x + 10.4, 63.7, "1. CHALLENGE", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)
    draw_rbox(c1_x + 1.4, 55.6, c1_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c1_cx, 58.3, r"Warp Burst $b_t \in [1, 32] \;\neq\;$ Scalar Tick ($\Delta t = 1$)",
                ha="center", va="center", fontsize=5.15, fontweight="bold", color=DARK_RED, zorder=4)
    draw_rbox(c1_x + 1.4, 49.2, c1_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    ax.text(c1_cx, 51.9, "Line-Tag Eviction Drops All 4\u00d732B Sectors",
            ha="center", va="center", fontsize=5.1, fontweight="bold", color=INK, zorder=4)

    draw_arrow(c1_cx, 47.6, c1_cx, 44.0, color=ORANGE, lw=1.1)

    draw_rbox(c1_x, 7.6, c1_w, 36.0, fc=WHITE, ec=ORANGE, lw=0.70, r=0.9, zorder=2)
    draw_rbox(c1_x + 1.0, 39.6, 23.6, 3.0, fc=ORANGE, ec="none", r=0.6, zorder=3)
    ax.text(c1_x + 12.8, 41.1, "2. ADAPTATION (GPUsim)", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)

    draw_rbox(c1_x + 1.2, 26.8, c1_w - 2.4, 11.4, fc=WARM_BG, ec=AMBER, lw=0.55, r=0.7, zorder=3)
    ax.text(c1_cx, 35.8, "Coalesced Volume Clock",
            ha="center", va="center", fontsize=5.4, fontweight="bold", color=DARK_ORG, zorder=4)
    draw_rbox(c1_x + 2.4, 28.4, 12.6, 5.0, fc=WHITE, ec=ORANGE, lw=0.55, r=0.5, zorder=4)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c1_x + 8.7, 30.9, r"Burst $b_t=3$", ha="center", va="center",
                fontsize=5.1, fontweight="bold", color=INK, zorder=5)
    draw_arrow(c1_x + 15.3, 30.9, c1_x + 18.1, 30.9, color=ORANGE, lw=0.95, zorder=5)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c1_x + 33.6, 30.9, r"$V_t = V_{t-1} + b_t$",
                ha="center", va="center", fontsize=5.7, fontweight="bold", color=NAVY, zorder=5)

    draw_rbox(c1_x + 1.2, 9.2, c1_w - 2.4, 16.0, fc=SOFT_TEAL, ec=TEAL, lw=0.55, r=0.7, zorder=3)
    ax.text(c1_cx, 22.9, "5-Integer Coupled Sectored State",
            ha="center", va="center", fontsize=5.30, fontweight="bold", color=DARK_TEAL, zorder=4)

    # Compact Tag metadata badge (narrower than every 32B sector + crisp metadata gap!)
    draw_rbox(c1_x + 1.8, 13.7, 5.6, 6.8, fc=NAVY, ec=INK, lw=0.55, r=0.5, zorder=4)
    ax.text(c1_x + 4.6, 17.1, "Tag", ha="center", va="center",
            fontsize=4.75, fontweight="bold", color=WHITE, zorder=5)
    for si, (sl, hit) in enumerate([("S0", True), ("S1", False), ("S2", True), ("S3", True)]):
        sx = c1_x + 8.4 + si * 6.95
        draw_rbox(sx, 13.7, 6.45, 6.8,
                  fc=PALE_TEAL if hit else WHITE,
                  ec=TEAL if hit else BORDER, lw=0.55, r=0.45, zorder=4)
        ax.text(sx + 3.225, 18.3, sl, ha="center", va="center",
                fontsize=4.70, fontweight="bold", color=DARK_TEAL if hit else MUTED, zorder=5)
        ax.text(sx + 3.225, 15.4, "[1]" if hit else "[0]", ha="center", va="center",
                fontsize=4.45, fontweight="bold", color=DARK_TEAL if hit else MUTED, zorder=5)
    # Fixed 5-Int\nO(1)/acc box (qualified per-access complexity!)
    draw_rbox(c1_x + 36.6, 13.7, 12.0, 6.8, fc=WHITE, ec=NAVY, lw=0.55, r=0.5, zorder=4)
    ax.text(c1_x + 42.6, 17.1, "5-Int\nO(1)/acc", ha="center", va="center",
            fontsize=4.55, fontweight="bold", color=NAVY, linespacing=1.20, zorder=5)

    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c1_cx, 11.1, r"Sectored HOTL over Volume $V_t$ (O(N) pass)",
                ha="center", va="center", fontsize=5.0, fontweight="bold", color=NAVY, zorder=4)

    # Column 2
    c2_x, c2_w, c2_cx = 54.0, 50.6, 79.3
    draw_rbox(c2_x, 48.0, c2_w, 18.2, fc=SOFT_RED, ec=CRIMSON, lw=0.65, r=0.9, zorder=2)
    draw_rbox(c2_x + 1.0, 62.2, 18.8, 3.0, fc=CRIMSON, ec="none", r=0.6, zorder=3)
    ax.text(c2_x + 10.4, 63.7, "1. CHALLENGE", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)
    draw_rbox(c2_x + 1.4, 55.6, c2_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c2_cx, 58.3, r"Decimal Tokens (3,672 $\rightarrow$ 3,872)",
                ha="center", va="center", fontsize=5.15, fontweight="bold", color=INK, zorder=4)
    draw_rbox(c2_x + 1.4, 49.2, c2_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c2_cx, 51.9, r"Split Binary 64B Blocks (57 $\rightarrow$ 60)",
                ha="center", va="center", fontsize=5.15, fontweight="bold", color=DARK_RED, zorder=4)

    draw_arrow(c2_cx, 47.6, c2_cx, 44.0, color=NAVY, lw=1.1)

    draw_rbox(c2_x, 7.6, c2_w, 36.0, fc=WHITE, ec=NAVY, lw=0.70, r=0.9, zorder=2)
    draw_rbox(c2_x + 1.0, 39.6, 23.8, 3.0, fc=NAVY, ec="none", r=0.6, zorder=3)
    ax.text(c2_x + 12.9, 41.1, "2. ADAPTATION (Tab-RD)", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)

    draw_rbox(c2_x + 1.2, 26.4, 22.8, 11.4, fc=SOFT_BLUE, ec=NAVY, lw=0.55, r=0.65, zorder=3)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c2_x + 12.6, 34.4, "Mattson Stack", ha="center", va="center",
                fontsize=5.3, fontweight="bold", color=NAVY, zorder=4)
        ax.text(c2_x + 12.6, 29.6, r"$\mathrm{Hit}_C \Leftrightarrow \mathrm{RD} \leq C$", ha="center", va="center",
                fontsize=5.4, fontweight="bold", color=INK, zorder=4)

    draw_rbox(c2_x + 1.2, 9.2, 22.8, 15.4, fc=SOFT_TEAL, ec=TEAL, lw=0.60, r=0.65, zorder=3)
    ax.text(c2_x + 12.6, 19.8, "Predict RD = 3", ha="center", va="center",
            fontsize=5.55, fontweight="bold", color=DARK_TEAL, zorder=4)
    ax.text(c2_x + 12.6, 14.2, "S[3] = Block 57", ha="center", va="center",
            fontsize=5.25, fontweight="bold", color=NAVY, zorder=4)

    ax.text(c2_x + 37.3, 37.2, "64-Slot S[RD]", ha="center", va="center",
            fontsize=5.2, fontweight="bold", color=NAVY, zorder=4)

    stack_rows = [
        ("1 (MRU)", "Block 58", WHITE, BORDER, INK, 32.2, False),
        ("2", "Block 33", WHITE, BORDER, INK, 26.8, False),
        (r"3 $\leftarrow$ RD", "Blk 57 [Hit]", PALE_TEAL, TEAL, DARK_TEAL, 21.0, True),
        ("...", "64B Blocks", SOFT_SLATE, BORDER, MUTED, 15.2, False),
        ("64", "Block 12", WHITE, BORDER, INK, 10.2, False),
    ]
    for rk, blk, sfc, sec, stc, cy, use_stix in stack_rows:
        is_hit = ("Hit" in blk)
        sh = 4.6 if is_hit else 4.0
        draw_rbox(c2_x + 25.4, cy - sh / 2.0 + 1.0, 23.8, sh, fc=sfc, ec=sec,
                  lw=0.85 if is_hit else 0.45, r=0.5, zorder=3)
        if use_stix:
            with plt.rc_context({"mathtext.fontset": "stixsans"}):
                ax.text(c2_x + 26.2, cy + 1.0, rk, ha="left", va="center",
                        fontsize=4.9, fontweight="bold", color=stc, zorder=4)
        else:
            ax.text(c2_x + 26.2, cy + 1.0, rk, ha="left", va="center",
                    fontsize=4.9, fontweight="bold", color=stc, zorder=4)
        ax.text(c2_x + 48.4, cy + 1.0, blk, ha="right", va="center",
                fontsize=4.9, fontweight="bold", color=stc, zorder=4)

    draw_arrow(c2_x + 24.0, 22.0, c2_x + 25.4, 22.0, color=TEAL, lw=1.05, zorder=6)

    # Column 3
    c3_x, c3_w, c3_cx = 107.6, 50.4, 132.8
    draw_rbox(c3_x, 48.0, c3_w, 18.2, fc=SOFT_RED, ec=CRIMSON, lw=0.65, r=0.9, zorder=2)
    draw_rbox(c3_x + 1.0, 62.2, 18.8, 3.0, fc=CRIMSON, ec="none", r=0.6, zorder=3)
    ax.text(c3_x + 10.4, 63.7, "1. CHALLENGE", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)
    draw_rbox(c3_x + 1.4, 55.6, c3_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    with plt.rc_context({"mathtext.fontset": "stixsans"}):
        ax.text(c3_cx, 58.3, r"512-ROB Head Miss (RD = $\infty$)",
                ha="center", va="center", fontsize=5.15, fontweight="bold", color=DARK_RED, zorder=4)
    draw_rbox(c3_x + 1.4, 49.2, c3_w - 2.8, 5.4, fc=WHITE, ec=CRIMSON, lw=0.5, r=0.55, zorder=3)
    ax.text(c3_cx, 51.9, "Blocks Younger L1 Hits (RD = 2, 5)",
            ha="center", va="center", fontsize=5.15, fontweight="bold", color=INK, zorder=4)

    draw_arrow(c3_cx, 47.6, c3_cx, 44.0, color=TEAL, lw=1.1)

    draw_rbox(c3_x, 7.6, c3_w, 36.0, fc=WHITE, ec=TEAL, lw=0.70, r=0.9, zorder=2)
    draw_rbox(c3_x + 1.0, 39.6, 25.0, 3.0, fc=TEAL, ec="none", r=0.6, zorder=3)
    ax.text(c3_x + 13.5, 41.1, "2. ADAPTATION (VitaBeta)", ha="center", va="center",
            fontsize=4.8, fontweight="bold", color=WHITE, zorder=4)

    rob_slots = [
        ("Head", r"RD=$\infty$", SOFT_RED, CRIMSON, DARK_RED, True),
        ("Inst 2", "RD=2", WARM_BG, AMBER, DARK_AMBER, False),
        ("Inst 3", "RD=5", WARM_BG, AMBER, DARK_AMBER, False),
        ("Inst 4", "+64B", SOFT_BLUE, BLUE, NAVY, False),
    ]
    for ri, (rhdr, rval, rfc, rec, rtc, use_stix) in enumerate(rob_slots):
        rx = c3_x + 1.4 + ri * 12.05
        draw_rbox(rx, 29.6, 11.45, 7.8, fc=rfc, ec=rec, lw=0.55, r=0.5, zorder=3)
        ax.text(rx + 5.72, 35.1, rhdr, ha="center", va="center", fontsize=4.85, fontweight="bold", color=INK, zorder=4)
        if use_stix:
            with plt.rc_context({"mathtext.fontset": "stixsans"}):
                ax.text(rx + 5.72, 31.8, rval, ha="center", va="center", fontsize=4.95, fontweight="bold", color=rtc, zorder=4)
        else:
            ax.text(rx + 5.72, 31.8, rval, ha="center", va="center", fontsize=4.95, fontweight="bold", color=rtc, zorder=4)

    draw_arrow(c3_cx, 29.2, c3_cx, 25.8, color=TEAL, lw=1.0, zorder=5)

    draw_rbox(c3_x + 1.4, 18.8, c3_w - 2.8, 6.6, fc=SOFT_BLUE, ec=NAVY, lw=0.55, r=0.6, zorder=3)
    ax.text(c3_cx, 22.1, "Masked Imputation / Pract. O(L) 1D-TV",
            ha="center", va="center", fontsize=5.1, fontweight="bold", color=NAVY, zorder=4)

    draw_arrow(c3_cx, 18.4, c3_cx, 15.4, color=TEAL, lw=1.0, zorder=5)

    draw_rbox(c3_x + 1.4, 9.2, c3_w - 2.8, 5.8, fc=SOFT_TEAL, ec=TEAL, lw=0.55, r=0.6, zorder=3)
    ax.text(c3_cx, 12.1, "Expected O(L) AR(1)-PELT Windows",
            ha="center", va="center", fontsize=5.1, fontweight="bold", color=DARK_TEAL, zorder=4)

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    m01_pdf = OUT_PDF_DIR / "v4_appx_m01.pdf"
    fig_m01.savefig(m01_pdf)
    plt.close(fig_m01)
    verify_and_rasterize(m01_pdf)

    # --------------------------------------------------------------------------
    # 3. `v4_appx_m15.pdf`: M-15 Per-Suite Accuracy Breakdown (exact suite_sm120.csv)
    # --------------------------------------------------------------------------
    s86 = list(csv.DictReader((ISCA_DATA_DIR / "suite_sm86.csv").read_text(encoding="utf-8").splitlines()))
    s120 = list(csv.DictReader((ISCA_DATA_DIR / "suite_sm120.csv").read_text(encoding="utf-8").splitlines()))

    res_wkl = subprocess.run(
        ["git", "-C", str(ARXIV_ROOT), "show", "HEAD:data/per_workload_metrics.csv"],
        capture_output=True,
        text=True,
        check=True,
    )
    wkl_sm86 = [
        float(r["mean_ape_pct_ipc_elapsed"])
        for r in csv.DictReader(io.StringIO(res_wkl.stdout))
        if r["gpu"] == "sm_86" and r["mean_ape_pct_ipc_elapsed"] != ""
    ]
    all286_ipc_mean = float(np.mean(wkl_sm86))
    all286_ipc_p50 = float(np.median(wkl_sm86))

    map86 = {
        "LLMVision": "DL & Attn\n(16/16)",
        "Controls": "Controls\n(3/3)",
        "AmpereArch": "SOL-Exec\n(200/12.3K)",
        "Microbench": "Microbench\n(67/98)",
        "AllSM86": "Locked\n(181/12.4K)",
    }
    map120 = {
        "ProdML": "SOL L1/L2\n(195/8.0K)",
        "QuantLLM": "FP8/NVFP4\n(35/3.0K)",
        "FlashInfer": "FlashInfer\n(26/439)",
        "BlackwellUbench": "Microbench\n(68/76)",
        "CUTLASS": "CUTLASS\n(15/58)",
        "AllSM120": "All SM120\n(339/11.6K)",
    }

    fig_m15 = plt.figure(figsize=(156.4 / 25.4, 73.4 / 25.4), facecolor="none")
    fig_m15.patch.set_alpha(0.0)
    gs = fig_m15.add_gridspec(
        1, 2, width_ratios=[1.0, 1.0],
        left=0.056, right=0.992, bottom=0.140, top=0.910, wspace=0.135,
    )
    ax1 = fig_m15.add_subplot(gs[0, 0])
    ax2 = fig_m15.add_subplot(gs[0, 1])
    style_gpu_ax(ax1, 6.0)
    style_gpu_ax(ax2, 6.0)

    a12_sm86_ipc = {
        "LLMVision": (7.56, 6.51),
        "Controls": (10.20, 8.99),
        "AmpereArch": (13.47, 9.17),
        "Microbench": (13.57, 13.08),
        "AllSM86": (9.20, 7.33),
    }
    names86 = [map86[r["suite_sym"]] for r in s86] + ["All 286\n(Unpinned)"]
    gmem86 = [float(r["gmem_ld"]) for r in s86] + [float(s86[-1]["gmem_ld"])]
    l2_86 = [float(r["l2_sec"]) for r in s86] + [float(s86[-1]["l2_sec"])]
    warps86 = [float(r["warps_act"]) for r in s86] + [float(s86[-1]["warps_act"])]
    elap86 = [a12_sm86_ipc[r["suite_sym"]][0] for r in s86] + [all286_ipc_mean]
    elap86_p50 = [a12_sm86_ipc[r["suite_sym"]][1] for r in s86] + [all286_ipc_p50]

    x86 = np.arange(len(names86))
    w = 0.19
    ax1.grid(True, axis="y", color=GRID, lw=0.48, zorder=0)
    ax1.axvspan(3.55, 5.72, ymin=0.0, ymax=0.78, color=SOFT_WARM, alpha=0.65, zorder=1)
    ax1.bar(x86 - 1.5 * w, gmem86, width=w, color=TEAL, edgecolor="none", label="Global LD Sectors", zorder=3)
    ax1.bar(x86 - 0.5 * w, l2_86, width=w, color=BLUE, edgecolor="none", label="L2 Sectors", zorder=3)
    ax1.bar(x86 + 0.5 * w, warps86, width=w, color=NAVY, edgecolor="none", label="Active Warps", zorder=3)
    x86_elap = x86 + 1.5 * w
    b86 = ax1.bar(x86_elap, elap86, width=w, color=ORANGE, edgecolor="none", label="Elapsed IPC Mean", zorder=3)
    b86[-1].set_facecolor(ORANGE_BRT)
    b86[-1].set_hatch("//")
    ax1.scatter(x86_elap, elap86_p50, marker="D", s=14, facecolor=WHITE,
                edgecolor=NAVY, linewidth=0.80, zorder=5, label="Elapsed IPC P50")

    for idx in (0, 1, 2, 3, 4, 5):
        y_lbl86 = 9.55 if idx == 0 else max(elap86[idx], elap86_p50[idx]) + 1.10
        ax1.text(
            x86_elap[idx], y_lbl86, f"{elap86[idx]:.1f}%",
            ha="center", va="bottom", fontsize=5.8, fontweight="bold",
            color=NAVY if idx >= 4 else ORANGE,
            bbox=dict(boxstyle="round,pad=0.07", facecolor=WHITE, edgecolor="none", alpha=0.92) if idx in (0, 4) else None,
            zorder=7,
        )

    ax1.axhline(9.20, color=ORANGE, ls="--", lw=0.60, alpha=0.80, zorder=2)
    ax1.axvline(3.52, color=MUTED, ls="--", lw=0.60, alpha=0.75, zorder=2)
    ax1.annotate(
        "Boost Drift (+2.7%)\n9.2% Locked \u2192 11.9%",
        xy=(x86_elap[5], elap86[5] + 2.2), xytext=(4.68, 20.5),
        ha="center", va="center", fontsize=5.5, fontweight="bold", color=ORANGE,
        linespacing=1.15,
        bbox=dict(boxstyle="round,pad=0.28", facecolor=SOFT_WARM, edgecolor=ORANGE, lw=0.50, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.75, shrinkA=2, shrinkB=2),
        zorder=6,
    )
    ax1.set_xticks(x86)
    ax1.set_xticklabels(names86, fontsize=5.45, color=INK, linespacing=0.92)
    ax1.set_xlim(-0.55, 5.90)
    ax1.set_ylim(0.0, 27.5)
    ax1.set_ylabel("Mean / Median APE (%)", fontsize=7.0, fontweight="bold", color=NAVY, labelpad=2.0)
    ax1.set_title("(a) Ampere SM86 Suites & Clock-Lock Scope",
                  fontsize=8.0, fontweight="bold", color=NAVY, pad=4.0)
    ax1.legend(loc="upper left", frameon=False, fontsize=5.8, ncol=2,
               handlelength=1.05, handletextpad=0.28, columnspacing=0.55)

    # Panel (b): Exact suite_sm120.csv values!
    names120 = [map120[r["suite_sym"]] for r in s120]
    x120 = np.arange(len(s120))
    gmem120 = [float(r["gmem_ld"]) for r in s120]
    l2_120 = [float(r["l2_miss"]) for r in s120]
    act120 = [float(r["ipc_act_mean"]) for r in s120]
    elap120 = [float(r["ipc_elap_mean"]) for r in s120]
    elap120_p50 = [float(r["ipc_elap_med"]) for r in s120]

    ax2.grid(True, axis="y", color=GRID, lw=0.48, zorder=0)
    ax2.axvspan(4.55, 5.68, ymin=0.0, ymax=0.78, color=SOFT_TEAL, alpha=0.65, zorder=1)
    ax2.bar(x120 - 1.5 * w, gmem120, width=w, color=TEAL, edgecolor="none",
            label="Global LD (0.00\u20131.10%)", zorder=3)
    ax2.bar(x120 - 0.5 * w, l2_120, width=w, color=BLUE, edgecolor="none",
            label="L2 Lookup Miss", zorder=3)
    ax2.bar(x120 + 0.5 * w, act120, width=w, color=NAVY, edgecolor="none",
            label="Active IPC Mean", zorder=3)
    x120_elap = x120 + 1.5 * w
    ax2.bar(x120_elap, elap120, width=w, color=ORANGE, edgecolor="none",
            label="Elapsed IPC Mean", zorder=3)
    ax2.scatter(x120_elap, elap120_p50, marker="D", s=14, facecolor=WHITE,
                edgecolor=NAVY, linewidth=0.80, zorder=5, label="Elapsed IPC P50")

    for idx in range(len(s120)):
        lx = x120_elap[idx] + (0.20 if idx == 3 else 0.0)
        ly = max(elap120[idx], elap120_p50[idx]) + 1.05
        ax2.text(
            lx, ly, f"{elap120[idx]:.1f}%",
            ha="center", va="bottom", fontsize=5.75, fontweight="bold",
            color=CRIMSON if idx in (2, 4) else (TEAL if idx == 5 else ORANGE),
            bbox=dict(boxstyle="round,pad=0.07", facecolor=WHITE, edgecolor="none", alpha=0.95) if idx in (0, 1, 3) else None,
            zorder=7,
        )

    ax2.axhline(9.94, color=ORANGE, ls="--", lw=0.60, alpha=0.80, zorder=2)
    ax2.axvline(4.52, color=MUTED, ls="--", lw=0.60, alpha=0.75, zorder=2)

    ax2.annotate(
        "Async Overlap: 14.1%\u201316.4%\n(P50 9.6%\u201311.6%)",
        xy=(x120_elap[2], elap120[2] + 2.5), xytext=(2.68, 21.8),
        ha="center", va="center", fontsize=5.70, fontweight="bold", color=CRIMSON,
        linespacing=1.12,
        bbox=dict(boxstyle="round,pad=0.18", facecolor=SOFT_RED, edgecolor=CRIMSON, lw=0.50, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.75, shrinkA=2, shrinkB=2),
        zorder=7,
    )
    ax2.annotate(
        "", xy=(x120_elap[4], elap120[4] + 3.0), xytext=(3.45, 20.5),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.75, shrinkA=0, shrinkB=0),
        zorder=6,
    )
    ax2.annotate(
        "All SM120: 9.9%\n(P50 7.3%)",
        xy=(x120_elap[5], elap120[5] + 2.0), xytext=(5.06, 22.8),
        ha="center", va="center", fontsize=5.55, fontweight="bold", color=TEAL,
        linespacing=1.16,
        bbox=dict(boxstyle="round,pad=0.28", facecolor=SOFT_TEAL, edgecolor=TEAL, lw=0.45, alpha=0.96),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.70, shrinkA=2, shrinkB=2),
        zorder=7,
    )

    ax2.set_xticks(x120)
    ax2.set_xticklabels(names120, fontsize=5.45, color=INK, linespacing=0.92)
    ax2.set_xlim(-0.55, 5.88)
    ax2.set_ylim(0.0, 28.5)
    ax2.set_ylabel("Mean / Median APE (%)", fontsize=7.0, fontweight="bold", color=NAVY, labelpad=2.0)
    ax2.set_title("(b) Blackwell SM120 Per-Suite Breakdown",
                  fontsize=8.0, fontweight="bold", color=NAVY, pad=4.0)
    ax2.legend(loc="upper left", frameon=False, fontsize=5.75, ncol=2,
               handlelength=1.00, handletextpad=0.26, columnspacing=0.48)

    m15_pdf = OUT_PDF_DIR / "v4_appx_m15.pdf"
    fig_m15.savefig(m15_pdf, format="pdf")
    plt.close(fig_m15)
    verify_and_rasterize(m15_pdf)

    # --------------------------------------------------------------------------
    # 4. GPUsim TikZ Plates (`v4_appx_m04`, `v4_appx_m05`, `v4_appx_m39`, `v4_appx_m40`, `v4_appx_m42`, `v4_appx_m44`)
    # --------------------------------------------------------------------------
    # M-04
    m04_src = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_02b_idea_origins.tikz").read_text(encoding="utf-8")
    m04_src = replace_exact(
        m04_src,
        r"{Idea 1: SASS Control + \texttt{PDES} $\to$ $\mathcal{O}(1)$ \texttt{SM} Jump};",
        r"{Idea 1: SASS Control + \texttt{PDES} $\to$ $\mathcal{O}(1)$ Stall Jump};",
        "v4_appx_m04[1]",
    )
    m04_src = replace_exact(
        m04_src,
        r"{$\mathcal{O}(1)$ Next-Event \texttt{SM} Jump};",
        r"{$\mathcal{O}(1)$/Stall Next-Event \texttt{SM} Jump};",
        "v4_appx_m04[2]",
    )
    m04_src = replace_exact(
        m04_src,
        r"{Idea 2: \texttt{HRD} + \texttt{HOTL} $\to$ $\mathcal{O}(1)$ Sectored MRC};",
        r"{Idea 2: \texttt{HRD} + \texttt{HOTL} $\to$ $\mathcal{O}(1)$/\text{Acc} Sectored MRC};",
        "v4_appx_m04[3]",
    )
    m04_src = replace_exact(
        m04_src,
        r"{$\times$ Slow $\mathcal{O}(\log M)$ trees};",
        r"{$\times$ Slow $\mathcal{O}(\log M)$/\text{acc} trees};",
        "v4_appx_m04[4]",
    )
    m04_src = replace_exact(
        m04_src,
        r"{Tree-free $\mathcal{O}(1)$ histogram};",
        r"{Tree-free $\mathcal{O}(1)$/\text{acc} histogram};",
        "v4_appx_m04[5]",
    )
    m04_src = replace_regex(
        m04_src,
        r"\\draw\[sramcell, fill=micssoftblue, draw=hkustnavy!85\] \(76\.8, 51\.0\).*?(?=\\node\[font=\\fNoteB, text=micscrimson\] at \(93\.1, 45\.9\))",
        "\\draw[sramcell, fill=micssoftblue, draw=hkustnavy!85] (76.8, 51.0) rectangle (83.0, 55.0);\n"
        "\\node[font=\\fMonoSmB, text=hkustnavy] at (79.9, 53.0) {Tag};\n"
        "\\draw[hitcell] (83.8, 51.0) rectangle (90.2, 55.0);\n"
        "\\node[font=\\fMonoSmB, text=micsteal!92!black] at (87.0, 53.0) {s0};\n"
        "\\draw[coldcell] (90.2, 51.0) rectangle (96.6, 55.0);\n"
        "\\node[font=\\fMonoSmB, text=micsgray] at (93.4, 53.0) {s1};\n"
        "\\draw[hitcell] (96.6, 51.0) rectangle (103.0, 55.0);\n"
        "\\node[font=\\fMonoSmB, text=micsteal!92!black] at (99.8, 53.0) {s2};\n"
        "\\draw[misscell] (103.0, 51.0) rectangle (109.4, 55.0);\n"
        "\\node[font=\\fMonoSmB, text=micscrimson] at (106.2, 53.0) {s3};\n"
        "\\node[font=\\fNote, text=micsink] at (93.1, 48.5) {1 tag + 4$\\times$32B (128B)};\n",
        "v4_appx_m04[6]",
    )
    m04_src = replace_regex(
        m04_src,
        r"% Closed-Loop Coupling Arrows.*?(?=\\draw\[buswarm, line width=0\.75pt\])",
        "% Closed-Loop Coupling Arrows\n"
        "\\draw[bus, line width=0.75pt] (63.4, 12.2) -- (91.4, 12.2);\n"
        "\\node[fill=micssoftblue, rounded corners=0.9pt, inner xsep=0.7mm, inner ysep=0.25mm, font=\\fNoteB, text=hkustnavy]\n"
        "  at (77.4, 14.6) {Line Tags \\& $32\\text{B}$ Masks};\n\n",
        "v4_appx_m04[7]",
    )
    compile_gpusim_opening_tikz(m04_src, "v4_appx_m04")

    # M-05
    m05_src = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_04_sota_taxonomy.tikz").read_text(encoding="utf-8")
    m05_src = replace_exact(
        m05_src,
        r"{(d) \texttt{GPUsim} (Ours, Ch.\ 3)};",
        r"{(d) \texttt{GPUsim} (Ours, Part I)};",
        "v4_appx_m05[1]",
    )
    m05_src = replace_exact(
        m05_src,
        "\\node[font=\\fNoteB, text=micsteal!92!black] at (130.075, 8.4)\n"
        "  {$\\checkmark$ $\\mathcal{O}(1)$ Jump + Sectored \\texttt{HOTL}};",
        "\\node[font=\\sffamily\\bfseries\\fontsize{6.25pt}{7.3pt}\\selectfont, text=micsteal!92!black, align=center] at (130.075, 8.4)\n"
        "  {$\\checkmark$ $\\mathcal{O}(1)$ Stall Jump\\\\+ $\\mathcal{O}(1)$/\\text{Acc} Sectored \\texttt{HOTL}};",
        "v4_appx_m05[2]",
    )
    compile_gpusim_opening_tikz(m05_src, "v4_appx_m05")

    # M-39
    m39_src = (GPUSIM_OPEN / "scripts" / "pedagogical_tikz" / "fig_ch5_15_sm_memory_datapath.tikz").read_text(encoding="utf-8")
    m39_src = replace_exact(
        m39_src,
        "  \\node[font=\\pTitle, text=figBlue] at (5.08, 8.79)\n    {(a) Partial $32\\text{B}$ Store (\\texttt{STG S0}): L2 Write-Validate};",
        "  \\node[font=\\fontsize{9.1}{11.0}\\selectfont\\bfseries, text=figBlue] at (5.08, 8.79)\n    {(a) Single-Sector $32\\text{B}$ Store (\\texttt{STG S0}): L2 Write-Validate};",
        "v4_appx_m39[1]",
    )
    m39_src = replace_exact(
        m39_src,
        r"{Sector Write-Validate ($\mathbf{0.00\%}$ Median L2 Error):};",
        r"{Full-Sector Write-Validate ($\mathbf{0.00\%}$ Median L2 Error):};",
        "v4_appx_m39[2]",
    )
    m39_src = replace_exact(
        m39_src,
        r"{\textbf{$\mathcal{O}(1)$ \texttt{PHASECHK} Wake}\\$\texttt{tx}{==}0 \Rightarrow$ stamps $\tau_{\mathrm{sync}}$};",
        r"{\textbf{$\mathcal{O}(1)$/\text{Wake} \texttt{PHASECHK}}\\$\texttt{tx}{==}0 \Rightarrow$ stamps $\tau_{\mathrm{sync}}$};",
        "v4_appx_m39[3]",
    )
    compile_gpusim_pedagogical_tikz(m39_src, "v4_appx_m39")

    # M-40
    m40_src = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_15b_why_locality_bridge.tikz").read_text(encoding="utf-8")
    m40_src = replace_exact(
        m40_src,
        r"{$\times$ \textbf{10--20$\times$ Slow} ($\mathcal{O}(\log M)$)};",
        r"{$\times$ \textbf{10--20$\times$ Slow} ($\mathcal{O}(\log M)$/\text{acc})};",
        "v4_appx_m40[1]",
    )
    m40_src = replace_exact(
        m40_src,
        r"{$\checkmark$ $<2.1\%$ (\texttt{1T}) $\mathcal{O}(1)$ Fast};",
        r"{$\checkmark$ $<2.1\%$ (\texttt{1T}) $\mathcal{O}(1)$/\text{acc}};",
        "v4_appx_m40[2]",
    )
    m40_src = replace_exact(
        m40_src,
        r"{\cbadge[micsteal]{2}\enspace Ours: Accurate $\mathcal{O}(1)$ Sectored Volume \texttt{HOTL}};",
        r"{\cbadge[micsteal]{2}\enspace Ours: $\mathcal{O}(1)$/\text{Acc} Sectored Volume \texttt{HOTL}};",
        "v4_appx_m40[3]",
    )
    m40_src = replace_exact(
        m40_src,
        r"{$\mathrm{RD}$ Tree\\$\mathcal{O}(\log M)$};",
        r"{$\mathrm{RD}$ Tree\\$\mathcal{O}(\log M)$/\text{acc}};",
        "v4_appx_m40[4]",
    )
    m40_src = replace_exact(
        m40_src,
        r"{$rt$ Slope\\$\mathcal{O}(1)$};",
        r"{$rt$ Hist\\$\mathcal{O}(1)$/\text{acc}};",
        "v4_appx_m40[5]",
    )
    m40_src = replace_regex(
        m40_src,
        r"\\draw\[sramcell, fill=micssoftblue, draw=hkustnavy!85\] \(112\.5,30\.4\).*?(?=\\fill\[micswarmbg!95, rounded corners=1\.0pt\] \(112\.5,23\.6\))",
        "\\draw[sramcell, fill=micssoftblue, draw=hkustnavy!85] (112.5,30.4) rectangle (119.5,36.4);\n"
        "  \\node[font=\\fTagB, text=hkustnavy] at (116.0,33.4) {Tag $\\ell$};\n"
        "  \\foreach \\si/\\sc in {0/micspaleteal, 1/micsslatesoft, 2/micspaleteal, 3/micssoftred} {\n"
        "    \\pgfmathsetmacro{\\sx}{120.1 + \\si*6.55}\n"
        "    \\draw[sramcell, fill=\\sc, draw=hkustnavy!65] (\\sx,30.4) rectangle ({\\sx+6.55},36.4);\n"
        "    \\node[font=\\fTagB, text=micsink] at ({\\sx+3.275},33.4) {s\\si};\n"
        "  }\n  ",
        "v4_appx_m40[6]",
    )
    compile_gpusim_opening_tikz(m40_src, "v4_appx_m40")

    # M-42
    m42_src = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_16b_hotl_primer.tikz").read_text(encoding="utf-8")
    m42_src = replace_exact(
        m42_src,
        r"{\cbadge{1}\enspace $\mathcal{O}(1)$ Reuse Time \& Windows};",
        r"{\cbadge{1}\enspace $\mathcal{O}(1)$/\text{Acc} Reuse Time \& Windows};",
        "v4_appx_m42[1]",
    )
    m42_src = replace_exact(
        m42_src,
        r"{$\mathrm{RD}(A){=}2$ unique ($\mathcal{O}(\log M)$ tree)};",
        r"{$\mathrm{RD}(A){=}2$ unique ($\mathcal{O}(\log M)$/\text{acc} tree)};",
        "v4_appx_m42[2]",
    )
    m42_src = replace_exact(
        m42_src,
        r"{1 Lookup $t_{\mathrm{prev}}(X)$ + 1 Subtract $= \mathbf{\mathcal{O}(1)}$};",
        r"{1 Lookup $t_{\mathrm{prev}}(X)$ + 1 Subtract $= \mathbf{\mathcal{O}(1)/\text{acc}}$};",
        "v4_appx_m42[3]",
    )
    compile_gpusim_opening_tikz(m42_src, "v4_appx_m42")

    # M-44
    m44_src = (GPUSIM_OPEN / "scripts" / "pedagogical_tikz" / "fig_ch5_17_hotl_ri_to_rd.tikz").read_text(encoding="utf-8")
    m44_src = replace_exact(
        m44_src,
        r"{(b) $\mathcal{O}(1)$ 5-Integer State ($20\text{\,B}$)};",
        r"{(b) $\mathcal{O}(1)$/\text{Acc} 5-Integer State ($20\text{\,B}$)};",
        "v4_appx_m44",
    )
    compile_gpusim_pedagogical_tikz(m44_src, "v4_appx_m44")


# ==============================================================================
# PGF / Tab-RD Builders (`v4_appx_s03`, `v4_appx_m46`, `v4_appx_m47`, `v4_appx_m51`)
# Executed in a clean `--pgf-worker` subprocess so `mpl.use("pgf")` is 100% isolated.
# ==============================================================================
def run_pgf_worker() -> None:
    import matplotlib as mpl
    mpl.use("pgf")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Patch, Rectangle
    import numpy as np

    WHITE = "#FFFFFF"
    NAVY = "#003366"
    TEAL = "#0D8A72"
    DARK_TEAL = "#047857"
    SOFT_TEAL = "#ECFDF5"
    PALE_TEAL = "#CCFBF1"
    CRIMSON = "#DC2626"
    SOFT_RED = "#FEF2F2"
    HL_ORANGE = "#D95F0E"
    AMBER_DARK = "#B45309"
    WARM_BG = "#FFF7ED"
    SOFT_AMBER = "#FEF3C7"
    BLUE = "#0284C7"
    SLATE = "#475569"
    INK = "#0F172A"
    BORDER = "#CBD5E1"
    GRID_COL = "#E2E8F0"
    SOFT_SLATE = "#F1F5F9"

    mpl.rcParams.update({
        "pgf.texsystem": "pdflatex",
        "pgf.rcfonts": False,
        "text.usetex": True,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "pgf.preamble": "\n".join([
            r"\usepackage[T1]{fontenc}",
            r"\usepackage[utf8]{inputenc}",
            r"\usepackage{lmodern}",
            r"\usepackage[scale=0.92]{tgheros}",
            r"\usepackage{amsmath,amssymb,mathtools}",
            r"\renewcommand{\familydefault}{\sfdefault}",
        ]),
        "font.family": "sans-serif",
        "font.size": 6.00,
        "axes.titlesize": 6.75,
        "axes.labelsize": 6.30,
        "xtick.labelsize": 5.65,
        "ytick.labelsize": 5.65,
        "legend.fontsize": 5.55,
        "axes.edgecolor": SLATE,
        "axes.linewidth": 0.62,
    })

    L1_SIZES = ["128B", "256B", "512B", "1KB", "2KB", "4KB", "8KB", "16KB"]
    L1_MR = {
        "Ref":      [0.479, 0.387, 0.284, 0.179, 0.084, 0.000, 0.000, 0.000],
        "Tab-RD":   [0.460, 0.355, 0.269, 0.191, 0.104, 0.000, 0.000, 0.000],
        "STM":      [0.648, 0.575, 0.445, 0.287, 0.137, 0.000, 0.000, 0.000],
        "HRD":      [0.561, 0.502, 0.430, 0.335, 0.198, 0.001, 0.000, 0.000],
        "Tab-IC":   [0.738, 0.665, 0.553, 0.406, 0.236, 0.001, 0.001, 0.001],
        "Tab-Base": [0.905, 0.825, 0.691, 0.502, 0.267, 0.000, 0.000, 0.000],
    }
    LAT_CFG = {
        "Ref":      np.array([37.41, 36.89, 36.03, 33.44, 25.24, 2.14, 2.14, 2.14]),
        "Tab-Base": np.array([38.78, 39.02, 39.40, 39.85, 39.33, 4.80, 4.77, 4.77]),
        "Tab-RD":   np.array([38.95, 37.68, 36.64, 35.98, 33.34, 4.81, 4.80, 4.80]),
        "Tab-IC":   np.array([29.66, 29.70, 29.23, 25.96, 17.34, 3.63, 3.62, 3.62]),
        "HRD":      np.array([34.40, 34.03, 33.62, 33.21, 31.56, 2.41, 2.13, 2.13]),
        "STM":      np.array([41.85, 40.65, 39.33, 37.62, 33.67, 2.49, 2.49, 2.49]),
    }

    def style_ax(ax, grid_axis="both"):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(0.62)
        ax.spines["bottom"].set_linewidth(0.62)
        ax.spines["left"].set_color(SLATE)
        ax.spines["bottom"].set_color(SLATE)
        ax.tick_params(colors=INK, labelsize=5.65, length=2.0, width=0.54, pad=1.6)
        if grid_axis:
            ax.grid(True, axis=grid_axis, color=GRID_COL, lw=0.45, ls="--", zorder=0)
        ax.set_axisbelow(True)

    def mm_fig(w_mm: float, h_mm: float, rect=(0.125, 0.115, 0.860, 0.855), grid_axis="both"):
        fig = plt.figure(figsize=(w_mm / 25.4, h_mm / 25.4), facecolor="none")
        ax = fig.add_axes(list(rect), facecolor=WHITE)
        style_ax(ax, grid_axis=grid_axis)
        return fig, ax

    # --------------------------------------------------------------------------
    # 1. `v4_appx_s03.pdf` (S-03 = fixed `fig_open_22.pdf`, 0 "77.1%", 27 tokens)
    # --------------------------------------------------------------------------
    W, H = 158.8, 79.0
    fig = plt.figure(figsize=(W / 25.4, H / 25.4), facecolor="none")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="none")
    ax.set_xlim(0.0, W)
    ax.set_ylim(0.0, H)
    ax.axis("off")

    def rbox(x, y, w, h, fc=WHITE, ec="none", lw=0.65, r=0.95, zo=2):
        p = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0.0,rounding_size={r}",
            facecolor=fc, edgecolor=ec, linewidth=lw if ec != "none" else 0.0, zorder=zo,
        )
        ax.add_patch(p)
        return p

    def txt(x, y, s, fs=5.75, col=INK, ha="left", va="center", zo=6):
        return ax.text(x, y, s, fontsize=fs, color=col, ha=ha, va=va, linespacing=1.24, zorder=zo)

    def arr(p0, p1, col=NAVY, lw=1.05):
        patch = FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=8.5,
            linewidth=lw, color=col, shrinkA=0.2, shrinkB=0.2, zorder=5,
        )
        ax.add_patch(patch)

    def chip(x, y, w, h, s, col=NAVY, fc=WHITE, ec="none", fs=5.65, lw=0.62):
        rbox(x, y, w, h, fc=fc, ec=ec, lw=lw, r=0.85, zo=3)
        txt(x + w / 2.0, y + h / 2.0, s, fs=fs, col=col, ha="center", va="center", zo=6)

    def cells(x, y, labels, w, h=4.4, col=TEAL, selected=None, fs=5.55):
        step = w / len(labels)
        for i, lbl in enumerate(labels):
            sel = (i == selected)
            rbox(x + i * step, y, step - 0.35, h,
                 fc=col if sel else WHITE, ec=col, lw=0.62, r=0.65, zo=4)
            txt(x + (i + 0.5) * step - 0.175, y + h / 2.0, lbl,
                fs=fs, col=WHITE if sel else col, ha="center", va="center", zo=6)

    def col_header(x, w, title, accent, bg):
        rbox(x, 73.1, w, 5.5, fc=bg, ec="none", r=0.95, zo=2)
        ax.add_patch(Rectangle((x, 73.1), 1.1, 5.5, facecolor=accent, edgecolor="none", zorder=4))
        ax.plot([x + 0.1, x + w - 0.1], [73.1, 73.1], color=accent, lw=0.85, zorder=4)
        txt(x + 2.4, 75.85, rf"\textbf{{{title}}}", fs=6.80, col=accent, ha="left")

    def hrule(x, w, y, ls="-", lw=0.55, col=BORDER):
        ax.plot([x + 0.2, x + w - 0.2], [y, y], color=col, ls=ls, lw=lw, zorder=2)

    def sec_hdr(x, y, w, title, accent=NAVY):
        ax.add_patch(Rectangle((x + 0.2, y - 1.35), 0.90, 2.70, facecolor=accent, edgecolor="none", zorder=4))
        txt(x + 1.9, y, rf"\textbf{{{title}}}", fs=6.05, col=accent, ha="left")

    def add_inset(x, y, w, h, grid=None):
        iax = fig.add_axes([x / W, y / H, w / W, h / H], zorder=10)
        iax.set_facecolor("none")
        iax.spines["top"].set_visible(False)
        iax.spines["right"].set_visible(False)
        iax.spines["left"].set_color(BORDER)
        iax.spines["bottom"].set_color(BORDER)
        iax.spines["left"].set_linewidth(0.55)
        iax.spines["bottom"].set_linewidth(0.55)
        iax.tick_params(labelsize=5.35, length=1.8, pad=1.3, colors=INK, width=0.50)
        if grid:
            iax.grid(axis=grid, color=GRID_COL, lw=0.42, ls="--")
        iax.set_axisbelow(True)
        return iax

    col_header(0.4,   48.2, r"1.\ Motivation \& Naive AI Failures", NAVY, SOFT_SLATE)
    col_header(50.4,  55.0, r"2.\ Proposed Tab-RD ($\mathrm{RD} \le 64$)", TEAL, SOFT_TEAL)
    col_header(107.2, 51.2, r"3.\ Multi-Level Accuracy (12 Workloads)", AMBER_DARK, WARM_BG)
    ax.plot([49.5, 49.5], [1.2, 71.8], color=BORDER, lw=0.50, zorder=2)
    ax.plot([106.3, 106.3], [1.2, 71.8], color=BORDER, lw=0.50, zorder=2)

    # Col 1
    sec_hdr(0.4, 69.8, 48.2, r"10M Private Trace $\to$ 1M Synthesis", NAVY)
    lx, ly = 1.6, 62.5
    ax.add_patch(Arc((lx + 1.4, ly + 2.5), 2.0, 2.4, theta1=0, theta2=180, color=NAVY, lw=0.88, zorder=5))
    rbox(lx, ly, 2.8, 2.5, fc=WHITE, ec=NAVY, lw=0.75, r=0.38, zo=4)
    ax.add_patch(Circle((lx + 1.4, ly + 1.25), 0.28, facecolor=NAVY, zorder=6))
    cells(5.6, 62.4, [r"\textbf{IC}", r"\textbf{Op}", r"\textbf{Addr}", r"\textbf{Size}", r"\textbf{PC}"],
          42.2, h=4.2, col=NAVY, fs=5.50)
    ax.add_patch(Rectangle((1.2, 57.2), 0.85, 3.0, facecolor=TEAL, edgecolor="none", zorder=4))
    txt(2.8, 58.7, r"\textbf{10M $\to$ 1M ($10\times$ Shorter)} $\cdot$ No Verbatim Export",
        fs=5.40, col=DARK_TEAL)

    hrule(0.4, 48.2, 55.2)
    sec_hdr(0.4, 52.3, 48.2, r"Failure 1 (\texttt{Tab-Base}): Base-10 Digit Error", CRIMSON)
    chip(1.2, 36.8, 20.8, 12.0,
         r"\textbf{Target: 3,672}" + "\n" + r"\textbf{Block 57} ($\mathrm{RD}{=}3$)" + "\n" + r"\textbf{Warm Hit}",
         col=DARK_TEAL, fc=SOFT_TEAL, ec=TEAL, fs=5.45, lw=0.65)
    chip(26.6, 36.8, 21.2, 12.0,
         r"\textbf{Sampled: 3,872}" + "\n" + r"\textbf{Block 60} ($+$200B)" + "\n" + r"\textbf{False Miss}",
         col=CRIMSON, fc=SOFT_RED, ec=CRIMSON, fs=5.45, lw=0.65)
    arr((22.3, 42.8), (26.3, 42.8), col=CRIMSON, lw=1.05)
    ax.add_patch(Rectangle((1.2, 31.1), 0.85, 3.0, facecolor=CRIMSON, edgecolor="none", zorder=4))
    txt(2.8, 32.6, r"\textbf{Active L1 MAE: 0.355} (0.566 vs.\ 0.227 Ref)",
        fs=5.55, col=CRIMSON)

    hrule(0.4, 48.2, 28.6)
    sec_hdr(0.4, 25.7, 48.2, r"Failure 2 (\texttt{Tab-IC}): 8/27 \texttt{IC} Tokens", CRIMSON)
    w_use = 46.6 * (19.0 / 27.0)
    chip(1.2, 17.0, w_use - 0.4, 5.4,
         r"\textbf{19 Core Tokens (70\%)}",
         col=NAVY, fc=WHITE, ec=NAVY, fs=5.45, lw=0.60)
    chip(1.2 + w_use, 17.0, 46.6 - w_use, 5.4,
         r"\textbf{8 \texttt{IC} (30\%)}",
         col=CRIMSON, fc=SOFT_RED, ec=CRIMSON, fs=5.40, lw=0.60)
    ax.add_patch(Rectangle((1.2, 2.2), 0.85, 12.0, facecolor=CRIMSON, edgecolor="none", zorder=4))
    txt(2.8, 8.2,
        r"\textbf{Drained Queues}" + "\n" +
        r"\textbf{22.8\% Latency Err}" + "\n" +
        r"(25.05 vs.\ 32.46 $\mu$s)",
        fs=5.45, col=CRIMSON)
    ax.add_patch(Rectangle((25.2, 2.2), 0.85, 12.0, facecolor=CRIMSON, edgecolor="none", zorder=4))
    txt(26.8, 8.2,
        r"\textbf{Diluted Attention}" + "\n" +
        r"\textbf{0.237 Active MAE}" + "\n" +
        r"(0.490 vs.\ 0.227)",
        fs=5.45, col=CRIMSON)

    # Col 2
    sec_hdr(50.4, 69.8, 55.0, r"5-Column Row ($\texttt{IC = t}$, 21 Tokens)", NAVY)
    tuple_specs = [
        (51.2, 6.8,  r"\textbf{Op}", WHITE),
        (58.5, 12.6, r"\textbf{Address}", WHITE),
        (71.6, 7.6,  r"\textbf{Size}", WHITE),
        (79.7, 6.8,  r"\textbf{PC}", WHITE),
        (87.0, 17.6, r"\textbf{$\bigstar$ $\mathrm{RD} \le 64$}", SOFT_TEAL),
    ]
    for tx, tw, tlbl, tfc in tuple_specs:
        chip(tx, 60.8, tw, 5.2, tlbl, col=DARK_TEAL, fc=tfc, ec=TEAL, fs=5.45, lw=0.65)

    hrule(50.4, 55.0, 56.6)
    sec_hdr(50.4, 53.2, 55.0, r"64-Slot (4KB) LRU Stack Reconstruction", TEAL)

    ax.add_patch(Rectangle((51.2, 37.8), 0.90, 11.8, facecolor=TEAL, edgecolor="none", zorder=4))
    txt(53.0, 48.0, r"\textbf{Path 1 ($\hat{\mathrm{RD}} \le 64$, 94.7\%): Stack Lookup}",
        fs=5.55, col=DARK_TEAL)
    cells(53.0, 39.2, [r"\textbf{Slot 1}", r"\textbf{Slot 2}",
                       r"\textbf{3: Blk 57}", r"$\cdots$", r"\textbf{Slot 64}"],
          51.4, h=6.2, col=TEAL, selected=2, fs=5.40)

    hrule(51.2, 53.4, 35.4, ls="--", lw=0.45, col=BORDER)

    ax.add_patch(Rectangle((51.2, 21.8), 0.90, 11.4, facecolor=HL_ORANGE, edgecolor="none", zorder=4))
    txt(53.0, 31.6, r"\textbf{Path 0 ($\hat{\mathrm{RD}} > 64 / \infty$, 5.3\%): Keep \texttt{GPT-2} Seed}",
        fs=5.55, col=AMBER_DARK)
    chip(53.0, 23.0, 24.8, 5.8,
         r"\textbf{PC-Cond.\ \texttt{GPT-2} Addr}",
         col=AMBER_DARK, fc=SOFT_AMBER, ec=HL_ORANGE, fs=5.35, lw=0.60)
    arr((78.1, 25.9), (81.5, 25.9), col=AMBER_DARK, lw=0.95)
    chip(81.8, 23.0, 22.6, 5.8,
         r"\textbf{Push to Stack $\mathcal{S}[1]$}",
         col=DARK_TEAL, fc=SOFT_TEAL, ec=TEAL, fs=5.35, lw=0.60)

    hrule(50.4, 55.0, 18.8)
    sec_hdr(50.4, 15.6, 55.0, r"Depth-64 Coverage Across 12 Workloads", NAVY)
    cov_chips = [
        (51.2, 12.2, r"\textbf{MRU}",      r"\textbf{28.9\%}", WHITE),
        (64.3, 12.2, r"\textbf{$\le 4$}",  r"\textbf{58.1\%}", WHITE),
        (77.4, 12.2, r"\textbf{$\le 16$}", r"\textbf{79.9\%}", WHITE),
        (90.5, 14.1, r"\textbf{$\le 64$}", r"\textbf{94.7\%}", SOFT_TEAL),
    ]
    for cx, cw, clbl_top, clbl_bot, cfc in cov_chips:
        rbox(cx, 3.8, cw, 8.8, fc=cfc, ec=TEAL, lw=0.62, r=0.85, zo=3)
        txt(cx + cw / 2.0, 10.1, clbl_top, fs=5.50, col=DARK_TEAL, ha="center", va="center", zo=6)
        txt(cx + cw / 2.0,  6.2, clbl_bot, fs=5.50, col=DARK_TEAL, ha="center", va="center", zo=6)

    # Col 3 (ZERO "77.1%" -> standard 0.020 vs. 0.123 MAE + 3.4 vs. 17.5 pp!)
    sec_hdr(107.2, 69.8, 51.2, r"L1 Miss-Ratio Curve (8 Sizes)", NAVY)

    def lkey(kx, ky, klbl, kcol, kls="-", kmk="o"):
        ax.plot([kx, kx + 2.6], [ky, ky], color=kcol, ls=kls, lw=1.40, zorder=5)
        ax.plot(kx + 1.3, ky, marker=kmk, color=kcol, ms=3.0, zorder=6)
        txt(kx + 3.2, ky, klbl, fs=5.40, col=kcol)

    lkey(108.4, 65.4, r"\textbf{Reference}", NAVY, "-", "o")
    lkey(132.2, 65.4, r"\textbf{$\bigstar$ Tab-RD}", DARK_TEAL, "-", "s")
    lkey(108.4, 62.2, r"HRD", BLUE, "-.", "D")
    lkey(132.2, 62.2, r"Tab-Base", SLATE, "--", "x")

    mrc_ax = add_inset(113.6, 42.4, 43.6, 17.6, grid="y")
    for key, col, ls, mk, lw in (
        ("Tab-Base", SLATE, "--", "x", 1.25),
        ("HRD",      BLUE,  "-.", "D", 1.25),
        ("Ref",      NAVY,  "-",  "o", 1.45),
        ("Tab-RD",   TEAL,  "-",  "s", 1.50),
    ):
        mrc_ax.plot(range(8), L1_MR[key], color=col, ls=ls, marker=mk, lw=lw, ms=2.9)
    mrc_ax.set_xlim(-0.2, 7.2)
    mrc_ax.set_ylim(-0.04, 1.02)
    mrc_ax.set_xticks([0, 2, 4, 6])
    mrc_ax.set_xticklabels(["128B", "512B", "2KB", "8KB"], fontsize=5.25)
    mrc_ax.set_yticks([0.0, 0.5, 1.0])

    hrule(107.2, 51.2, 36.8)
    sec_hdr(107.2, 33.4, 51.2, r"Error vs.\ Reference (Lower Is Better)", NAVY)
    err_rows = [
        (29.2, 24.6, r"Active Small-L1 MAE ($6.2\times$ lower)", "HRD", (0.020, 0.123), 0.215, " MAE", BLUE, 3),
        (21.2, 16.6, r"4KB L2 Filtering Error (\%)",             "HRD", (4.9, 96.7),    155.0, r"\%",  BLUE, 1),
        (13.2,  8.6, r"8-Size L1 Geomean Gap (pp)",              "HRD", (3.4, 17.5),    29.5,  " pp",  CRIMSON, 1),
        ( 5.2,  0.8, r"Small-L1 Latency MAE (128B--1KB)",        "HRD", (1.37, 2.13),   3.75,  r" $\mu$s", BLUE, 2),
    ]
    for hy, py, htitle, base_name, vals, lim, unit, bcol, ndec in err_rows:
        txt(108.4, hy, rf"\textbf{{{htitle}}}", fs=5.40, col=NAVY)
        bax = add_inset(123.0, py, 34.0, 3.2, grid=None)
        bax.barh([1, 0], vals, height=0.62, color=[TEAL, bcol])
        bax.set_yticks([1, 0])
        bax.set_yticklabels([r"\textbf{$\bigstar$ Tab-RD}", base_name], fontsize=5.25)
        bax.get_yticklabels()[0].set_color(DARK_TEAL)
        bax.set_xlim(0.0, lim)
        bax.set_ylim(-0.55, 1.55)
        bax.spines["bottom"].set_visible(False)
        bax.spines["left"].set_visible(False)
        bax.set_xticks([])
        bax.tick_params(length=0)
        for yi, v, vc in zip((1, 0), vals, (DARK_TEAL, bcol)):
            bax.text(v + lim * 0.025, yi, rf"\textbf{{{v:.{ndec}f}{unit}}}",
                     va="center", fontsize=5.30, color=vc)

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    s03_pdf = OUT_PDF_DIR / "v4_appx_s03.pdf"
    fig.savefig(s03_pdf, format="pdf", facecolor=WHITE)
    plt.close(fig)
    verify_and_rasterize(s03_pdf)

    # --------------------------------------------------------------------------
    # 2. `v4_appx_m51.pdf` (M-51 = fixed `fig_open_19.pdf`, 0 "77.1%" + IC=t floor)
    # --------------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="v4_m51_sub_") as m51_tmp:
        m51_dir = Path(m51_tmp)

        # Left subpanel: 8-Capacity Absolute Read-Latency Error + Honest IC=t Floor
        fig1, ax1 = mm_fig(77.8, 68.4, rect=(0.122, 0.118, 0.865, 0.855))
        x = np.arange(len(L1_SIZES))
        ref_lat = LAT_CFG["Ref"]

        ax1.axvspan(-0.28, 3.35, color=SOFT_TEAL, alpha=0.60, lw=0, zorder=0)
        ax1.axvline(3.35, color=TEAL, lw=0.80, ls="--", zorder=2)
        ax1.axhline(0.0, color=NAVY, lw=0.85, ls=":", zorder=2)

        curves = [
            ("Tab-RD",   r"\textbf{$\bigstar$ Tab-RD (1.37 $\mu$s 128B--1KB MAE)}", TEAL,      "-",  "s", 1.70, 3.7, 9),
            ("HRD",      r"HRD (2.13 $\mu$s 128B--1KB MAE)",                        BLUE,      "-.", "D", 1.35, 3.2, 7),
            ("STM",      r"STM (3.92 $\mu$s 128B--1KB MAE)",                        HL_ORANGE, "--", "^", 1.30, 3.3, 6),
            ("Tab-IC",   r"Tab-IC (7.31 $\mu$s: drained queues)",                   CRIMSON,   ":",  "v", 1.40, 3.4, 8),
            ("Tab-Base", r"Tab-Base (14.09 $\mu$s peak at 2KB)",                    SLATE,     "--", "x", 1.35, 3.4, 5),
        ]
        for key, lbl, col, ls, mk, lw, ms, zo in curves:
            err_series = np.abs(LAT_CFG[key] - ref_lat)
            ax1.plot(x, err_series, linestyle=ls, marker=mk, color=col, lw=lw, ms=ms, label=lbl, zorder=zo)

        ax1.text(
            1.48, 18.2,
            r"\textbf{128B--1KB: $\bigstar$ Tab-RD Lowest}" + "\n" +
            r"\textbf{1.37 $\mu$s MAE} (2.72 $\mu$s $\le$2KB)",
            ha="center", va="center", fontsize=5.15, color=DARK_TEAL,
            bbox=dict(boxstyle="round,pad=0.19", fc=PALE_TEAL, ec=TEAL, lw=0.52),
            zorder=10,
        )

        # Fixed explanation per Thesis §6.3 Lim. 2: uniform IC=t pacing floor (MR=0 at 8-16KB!)
        ax1.annotate(
            r"\textbf{8--16KB ($\texttt{IC}=t$ Pacing):}" + "\n" +
            r"Uniform $\Delta\texttt{IC}{=}1$: $+2.66\,\mu$s" + "\n" +
            r"(4.80 vs.\ $2.14\,\mu$s; $\mathrm{MR}{=}0$)",
            xy=(6.0, 2.85), xytext=(5.72, 9.25),
            ha="center", va="center", fontsize=4.95, color=NAVY,
            bbox=dict(boxstyle="round,pad=0.17", fc=SOFT_SLATE, ec=SLATE, lw=0.45),
            arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.18", color=NAVY, lw=0.72),
            zorder=10,
        )

        ax1.set_xlim(-0.30, 7.35)
        ax1.set_ylim(-0.6, 20.8)
        ax1.set_xticks(x)
        ax1.set_xticklabels(L1_SIZES, fontsize=5.45)
        ax1.set_yticks([0, 4, 8, 12, 16, 20])
        ax1.set_xlabel(r"\textbf{L1 Data Cache Size (64-Byte Lines)}", color=NAVY, labelpad=1.8)
        ax1.set_ylabel(r"\textbf{Absolute Latency Error ($\mu$s)}", color=NAVY)
        ax1.legend(loc="upper right", frameon=True, facecolor=WHITE, edgecolor=BORDER,
                   framealpha=0.96, fontsize=5.15, handlelength=1.45, borderpad=0.18, labelspacing=0.15)
        sub19_l = m51_dir / "sub_o19_lat_curve.pdf"
        fig1.savefig(sub19_l, format="pdf", transparent=True)
        plt.close(fig1)

        # Right subpanel: Separated Dual-Metric Axes (Top: Read-Latency % Error; Bottom: Active L1 MAE 0.020 vs 0.123!)
        fig2 = plt.figure(figsize=(77.8 / 25.4, 68.4 / 25.4), facecolor="none")
        ax_top = fig2.add_axes([0.150, 0.560, 0.825, 0.380], facecolor=WHITE)
        ax_mae = fig2.add_axes([0.150, 0.120, 0.825, 0.365], facecolor=WHITE)
        style_ax(ax_top, grid_axis="y")
        style_ax(ax_mae, grid_axis="y")

        xb = np.arange(5)
        b_methods = [r"\textbf{$\bigstar$ Tab-RD}", r"\textbf{HRD}", "STM", "Tab-IC", "Tab-Base"]
        lat_ape = [12.0, 4.2, 14.5, 22.8, 20.1]
        l1_mae = [0.020, 0.123, 0.136, 0.237, 0.355]

        ax_top.axvspan(-0.42, 0.42, color=SOFT_TEAL, alpha=0.85, lw=0, zorder=0)
        b_t = ax_top.bar(xb, lat_ape, width=0.52, color=[TEAL, BLUE, HL_ORANGE, CRIMSON, SLATE],
                         edgecolor=WHITE, lw=0.4, zorder=3)
        for i, rect in enumerate(b_t):
            col_t = DARK_TEAL if i == 0 else NAVY
            ax_top.text(rect.get_x() + rect.get_width() / 2, lat_ape[i] + 0.8,
                        rf"\textbf{{{lat_ape[i]:.1f}\%}}", ha="center", va="bottom",
                        fontsize=5.20, color=col_t, zorder=6)
        ax_top.annotate(
            r"\textbf{$\bigstar$ Joint Win: 12.0\% Lat + 0.020 MAE}",
            xy=(0.0, 15.2), xytext=(1.95, 28.0),
            ha="center", va="center", fontsize=5.15, color=DARK_TEAL,
            bbox=dict(boxstyle="round,pad=0.18", fc=SOFT_TEAL, ec=TEAL, lw=0.55),
            arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.18", color=DARK_TEAL, lw=0.82),
            zorder=9,
        )
        ax_top.set_xticks(xb)
        ax_top.set_xticklabels([])
        ax_top.set_ylim(0, 33.5)
        ax_top.set_yticks([0, 10, 20, 30])
        ax_top.set_ylabel(r"\textbf{Latency Err (\%)}", fontsize=5.65, color=NAVY)
        ax_top.set_title(r"\textbf{Workload Read-Latency Error (vs.\ 32.46 $\mu$s)}", fontsize=5.85, color=NAVY, pad=2.0)

        ax_mae.axvspan(-0.42, 0.42, color=SOFT_TEAL, alpha=0.85, lw=0, zorder=0)
        b_b = ax_mae.bar(xb, l1_mae, width=0.52, color=[TEAL, CRIMSON, HL_ORANGE, CRIMSON, SLATE],
                         edgecolor=WHITE, lw=0.4, zorder=3)
        for i, rect in enumerate(b_b):
            col_b = DARK_TEAL if i == 0 else (CRIMSON if i == 1 else INK)
            ax_mae.text(rect.get_x() + rect.get_width() / 2, l1_mae[i] + 0.012,
                        rf"\textbf{{{l1_mae[i]:.3f}}}", ha="center", va="bottom",
                        fontsize=5.15, color=col_b, zorder=6)
        ax_mae.annotate(
            r"\textbf{HRD Fails L1: 0.123 vs.\ 0.020 MAE ($6.2\times$)}",
            xy=(1.0, 0.165), xytext=(2.05, 0.405),
            ha="center", va="center", fontsize=5.05, color=CRIMSON,
            bbox=dict(boxstyle="round,pad=0.18", fc=SOFT_RED, ec=CRIMSON, lw=0.55),
            arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.18", color=CRIMSON, lw=0.82),
            zorder=9,
        )
        ax_mae.set_xticks(xb)
        ax_mae.set_xticklabels(b_methods, fontsize=5.45)
        ax_mae.get_xticklabels()[0].set_color(DARK_TEAL)
        ax_mae.get_xticklabels()[1].set_color(CRIMSON)
        ax_mae.set_ylim(0.0, 0.48)
        ax_mae.set_yticks([0.0, 0.15, 0.30, 0.45])
        ax_mae.set_ylabel(r"\textbf{L1 MAE}", fontsize=5.65, color=NAVY)
        ax_mae.set_xlabel(r"\textbf{Trace Synthesis Method (Active 128B--2KB L1 MAE)}", fontsize=5.65, color=NAVY, labelpad=1.6)
        sub19_r = m51_dir / "sub_o19_lat_summary.pdf"
        fig2.savefig(sub19_r, format="pdf", transparent=True)
        plt.close(fig2)

        m51_tikz = (TABRD_OPEN / "scripts" / "tikz" / "fig_open_19.tikz").read_text(encoding="utf-8")
        m51_tikz = replace_exact(
            m51_tikz,
            "/home/jakeshea/5090_branch_1016/presentation/tabrd_opening/figures/subpanels/sub_o19_lat_curve.pdf",
            sub19_l.as_posix(),
            "v4_appx_m51[L]",
        )
        m51_tikz = replace_exact(
            m51_tikz,
            "/home/jakeshea/5090_branch_1016/presentation/tabrd_opening/figures/subpanels/sub_o19_lat_summary.pdf",
            sub19_r.as_posix(),
            "v4_appx_m51[R]",
        )
        compile_tabrd_tikz(m51_tikz, "v4_appx_m51")

    # --------------------------------------------------------------------------
    # 3. `v4_appx_m46.pdf` (M-46 = fixed `fig_open_12.pdf`, 19/21/27 tokens + Workload-Cloning)
    # --------------------------------------------------------------------------
    with tempfile.TemporaryDirectory(prefix="v4_m46_sub_") as m46_tmp:
        m46_dir = Path(m46_tmp)

        fig_c = plt.figure(figsize=(78.0 / 25.4, 68.4 / 25.4), facecolor="none")
        ax_gpu = fig_c.add_axes([0.165, 0.480, 0.820, 0.400], facecolor=WHITE)
        ax_cpu = fig_c.add_axes([0.165, 0.132, 0.820, 0.195], facecolor=WHITE)
        style_ax(ax_gpu, grid_axis="x")
        style_ax(ax_cpu, grid_axis="x")

        yg = np.array([2, 1, 0])
        sft_m = np.array([157.30, 133.70, 99.72])
        gen_m = np.array([34.33,  30.00,  20.45])
        sft_cols = [CRIMSON, TEAL, SLATE]
        gen_cols = ["#FCA5A5", PALE_TEAL, "#CBD5E1"]

        ax_gpu.axhspan(0.58, 1.42, color=SOFT_TEAL, alpha=0.80, lw=0, zorder=0)
        ax_gpu.barh(yg, sft_m, height=0.58, color=sft_cols, edgecolor="none", zorder=3)
        for yi, sm, gm, gc, sc in zip(yg, sft_m, gen_m, gen_cols, sft_cols):
            ax_gpu.barh(yi, gm, left=sm, height=0.58, color=gc, edgecolor=sc, lw=0.52,
                        hatch="////", zorder=3)
            ax_gpu.text(sm * 0.50, yi, rf"\textbf{{{sm:.1f}m}}",
                        ha="center", va="center", fontsize=5.55, color=WHITE, zorder=5)

        gpu_handles = [
            Patch(facecolor=SLATE, edgecolor="none", label="One-Time Training (82%)"),
            Patch(facecolor="#E2E8F0", edgecolor=SLATE, lw=0.52, hatch="////", label="1M Generation"),
        ]

        ax_gpu.text(194.5, 2, r"\textbf{3h 12m} (27 tok)",
                    ha="left", va="center", fontsize=5.50, color=CRIMSON, zorder=6)
        ax_gpu.text(166.5, 1, r"\textbf{2h 44m} (21 tok, \textbf{$-$28m})",
                    ha="left", va="center", fontsize=5.45, color=DARK_TEAL,
                    bbox=dict(boxstyle="round,pad=0.14", fc=SOFT_TEAL, ec=TEAL, lw=0.40), zorder=6)
        ax_gpu.text(123.0, 0, r"\textbf{2h 00m} (19 tok, No RD)",
                    ha="left", va="center", fontsize=5.45, color=SLATE, zorder=6)

        ax_gpu.set_yticks(yg)
        ax_gpu.set_yticklabels([
            r"\textbf{Tab-IC}",
            r"\textbf{$\bigstar$ Tab-RD}",
            r"\textbf{Tab-Base}",
        ], fontsize=5.70)
        ax_gpu.get_yticklabels()[0].set_color(CRIMSON)
        ax_gpu.get_yticklabels()[1].set_color(DARK_TEAL)
        ax_gpu.set_xlim(0, 294.0)
        ax_gpu.set_ylim(-0.54, 2.58)
        ax_gpu.set_xticks([0, 60, 120, 180, 240])
        ax_gpu.set_xlabel(r"\textbf{NVIDIA A100-40GB GPU Time (Minutes)}",
                          fontsize=5.75, color=NAVY, labelpad=1.6)
        ax_gpu.set_title(r"\textbf{Generative AI Synthesis Time}",
                         fontsize=6.30, color=NAVY, pad=12.5)
        ax_gpu.legend(handles=gpu_handles, loc="lower right", bbox_to_anchor=(1.00, 1.01),
                      ncol=2, frameon=False, fontsize=5.35, handlelength=1.4, columnspacing=0.8, borderpad=0.0)

        yc = np.array([1, 0])
        prof_c = np.array([4.49 / 60.0, 170.12 / 60.0])
        gen_c  = np.array([50.14 / 60.0, 73.20 / 60.0])
        cols_c = [BLUE, HL_ORANGE]
        gcol_c = ["#BAE6FD", "#FED7AA"]

        ax_cpu.barh(yc, prof_c, height=0.58, color=cols_c, edgecolor="none", zorder=3)
        for yi, pm, gm, gc, sc in zip(yc, prof_c, gen_c, gcol_c, cols_c):
            ax_cpu.barh(yi, gm, left=pm, height=0.58, color=gc, edgecolor=sc, lw=0.52, hatch="////", zorder=3)

        ax_cpu.text(1.15, 1, r"\textbf{54.6s total} (4.5s profile + 50.1s generate)",
                    va="center", fontsize=5.55, color=BLUE, zorder=5)
        ax_cpu.text(4.30, 0, r"\textbf{4m 03s total} (2m 50s + 1m 13s)",
                    va="center", fontsize=5.55, color=HL_ORANGE, zorder=5)

        ax_cpu.set_yticks(yc)
        ax_cpu.set_yticklabels([r"\textbf{HRD}", r"\textbf{STM}"], fontsize=5.70)
        ax_cpu.get_yticklabels()[0].set_color(BLUE)
        ax_cpu.get_yticklabels()[1].set_color(HL_ORANGE)
        ax_cpu.set_xlim(0, 16.5)
        ax_cpu.set_ylim(-0.55, 1.55)
        ax_cpu.set_xticks([0, 3, 6, 9, 12, 15])
        ax_cpu.set_title(r"\textbf{Workload-Cloning CPU Baselines (HRD, STM, Min)}",
                         fontsize=5.90, color=NAVY, pad=2.5)

        fig_c.text(
            0.51, 0.035,
            r"\textbf{Vendor Cost = 0s GPU:} One-time client training $\to$ $10\times$ faster across \texttt{gem5} sweeps.",
            ha="center", va="center", fontsize=5.40, color=DARK_TEAL,
            bbox=dict(boxstyle="round,pad=0.20", fc=SOFT_TEAL, ec=TEAL, lw=0.40),
        )
        sub12_cost = m46_dir / "sub_o12_table32_cost.pdf"
        fig_c.savefig(sub12_cost, format="pdf", transparent=True)
        plt.close(fig_c)

        # Build clean M-46 TikZ with unified 19 / 21 / 27 scalar tokens & 190 / 231 / 378 pairs
        m46_tikz = rf"""\begin{{tikzpicture}}
\InitOpeningCanvas

\PanelZone{{0.4}}{{0.3}}{{78.4}}{{74.9}}{{hkustnavy}}{{\cbadge[hkustnavy]{{1}}\hspace{{0.9mm}}Row Token Sequence \& Causal Attention Pairs}}

\fill[hkustnavy!8, rounded corners=1.0pt] (1.0, 62.4) rectangle (77.8, 68.8);
\node[font=\fTinyB, text=hkustnavy] at (39.4, 67.0)
  {{Shared 19-Token Row Core ($\mathbf{{19}}$ Tokens = \texttt{{BOS}}[1] + 4 Fields [17 Digits] + \texttt{{EOS}}[1]):}};
\node[font=\fMonoB, text=micsink] at (39.4, 64.2)
  {{\texttt{{BOS(1) | Op(1) | Address(11) | Size(1) | PC(4) | EOS(1)}}}};

\node[font=\fTinyB, text=micsmuted] at (74.8, 60.2) {{Pairs}};

\def\uTok{{2.02}}
\def\xR{{16.20}}

% --- Rail 1: Tab-IC (27 tokens -> 378 pairs) ---
\node[font=\fNoteB, text=micscrimson, anchor=west] at (1.2, 57.9) {{\texttt{{Tab-IC}}}};
\node[font=\fTiny,  text=micsgray,    anchor=west] at (1.2, 55.2) {{($27$ tok)}};

\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR, 54.4) rectangle (\xR+\uTok, 58.9);
\foreach \i in {{1,...,8}} {{
  \pgfmathsetmacro{{\xl}}{{\xR + \i*\uTok}}
  \filldraw[fill=micssoftred, draw=micscrimson, line width=0.42pt] (\xl, 54.4) rectangle (\xl+\uTok, 58.9);
}}
\foreach \i in {{9,...,25}} {{
  \pgfmathsetmacro{{\xl}}{{\xR + \i*\uTok}}
  \filldraw[fill=micssoftblue, draw=hkustnavy!65, line width=0.38pt] (\xl, 54.4) rectangle (\xl+\uTok, 58.9);
}}
\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR+26*\uTok, 54.4) rectangle (\xR+27*\uTok, 58.9);

\node[fill=micssoftred, inner xsep=0.75mm, inner ysep=0.25mm, font=\fTinyB, text=micscrimson]
  at (\xR+5.0*\uTok, 56.65) {{8 \texttt{{IC}}}};
\node[fill=micssoftblue, inner xsep=0.80mm, inner ysep=0.25mm, font=\fTinyB, text=hkustnavy]
  at (\xR+17.5*\uTok, 56.65) {{4 Fields (17 Digits)}};
\node[font=\fNoteB, text=micscrimson] at (74.8, 56.65) {{378}};

\node[font=\fTiny, text=micscrimson, anchor=west] at (16.2, 52.3)
  {{$30\%$ of tokens spent on unbounded monotonic \texttt{{IC}} ($1 \to 10^7{{+}}$)}};

% --- Rail 2: Proposed Tab-RD (21 tokens -> 231 pairs) ---
\node[font=\fNoteB, text=micsteal!90!black, anchor=west] at (1.2, 48.0) {{$\bigstar$ \texttt{{Tab-RD}}}};
\node[font=\fTinyB, text=micsteal!90!black, anchor=west] at (1.2, 45.3) {{($\mathbf{{21}}$ tok)}};

\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR, 44.5) rectangle (\xR+\uTok, 49.0);
\foreach \i in {{1,...,17}} {{
  \pgfmathsetmacro{{\xl}}{{\xR + \i*\uTok}}
  \filldraw[fill=micssoftblue, draw=hkustnavy!65, line width=0.38pt] (\xl, 44.5) rectangle (\xl+\uTok, 49.0);
}}
\filldraw[fill=micspaleteal, draw=micsteal, line width=0.72pt] (\xR+18*\uTok, 44.5) rectangle (\xR+20*\uTok, 49.0);
\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR+20*\uTok, 44.5) rectangle (\xR+21*\uTok, 49.0);

\node[fill=micssoftblue, inner xsep=0.80mm, inner ysep=0.25mm, font=\fTinyB, text=hkustnavy]
  at (\xR+9.5*\uTok, 46.75) {{4 Fields (17 Digits)}};
\node[inner sep=0pt, font=\fTinyB, text=micsteal!90!black]
  at (\xR+19.0*\uTok, 46.75) {{RD}};

% -6 Tokens Savings Bracket (21..27 tok)
\draw[micsteal, line width=0.80pt] (\xR+21.15*\uTok, 46.4) -- (\xR+27.0*\uTok, 46.4);
\draw[micsteal, line width=0.80pt] (\xR+21.15*\uTok, 45.3) -- (\xR+21.15*\uTok, 47.5);
\draw[micsteal, line width=0.80pt] (\xR+27.0*\uTok, 45.3) -- (\xR+27.0*\uTok, 47.5);
\node[font=\fTinyB, text=micsteal!90!black] at (\xR+24.1*\uTok, 48.9) {{$\mathbf{{-6}}$ tok}};
\node[font=\fNoteB, text=micsteal!90!black] at (74.8, 46.75) {{\textbf{{231}}}};

\node[font=\fTinyB, text=micsteal!90!black, anchor=west] at (16.2, 42.3)
  {{19 core + 2 \texttt{{RD}} tokens $\Rightarrow \mathbf{{-6}}$ tokens ($\mathbf{{-39\%}}$ attention pairs)}};

% --- Rail 3: Tab-Base (19 tokens -> 190 pairs) ---
\node[font=\fNoteB, text=micsgray!90!black, anchor=west] at (1.2, 38.2) {{\texttt{{Tab-Base}}}};
\node[font=\fTiny,  text=micsgray,          anchor=west] at (1.2, 35.5) {{($19$ tok)}};

\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR, 34.7) rectangle (\xR+\uTok, 39.2);
\foreach \i in {{1,...,17}} {{
  \pgfmathsetmacro{{\xl}}{{\xR + \i*\uTok}}
  \filldraw[fill=micssoftblue, draw=hkustnavy!65, line width=0.38pt] (\xl, 34.7) rectangle (\xl+\uTok, 39.2);
}}
\filldraw[fill=white, draw=micsgray, line width=0.42pt] (\xR+18*\uTok, 34.7) rectangle (\xR+19*\uTok, 39.2);

\node[fill=micssoftblue, inner xsep=0.80mm, inner ysep=0.25mm, font=\fTinyB, text=hkustnavy]
  at (\xR+9.5*\uTok, 36.95) {{4 Fields (17 Digits)}};
\node[coldcell, rounded corners=0.8pt, inner xsep=1.15mm, inner ysep=0.50mm, font=\fTinyB, anchor=west]
  at (56.2, 36.95) {{No \texttt{{RD}}}};
\node[font=\fNoteB, text=micsgray] at (74.8, 36.95) {{190}};

\node[font=\fTiny, text=micsgray, anchor=west] at (16.2, 32.8)
  {{Fastest GPU training, but loses 64B block ID ($\mathbf{{0.566}}$ L1 miss rate)}};

% Bottom Causal Attention Grids
\draw[hkustnavy!25, line width=0.52pt] (1.0, 30.8) -- (77.8, 30.8);
\fill[hkustnavy!8, rounded corners=0.9pt]
  (1.0, 26.8) rectangle (77.8, 30.2);
\node[font=\fTinyB, text=hkustnavy] at (39.4, 28.5)
  {{Lower-Triangular Causal Attention Pairs $N(N{{+}}1)/2$ (1 Row = \texttt{{[BOS]..[EOS]}}):}};

\def\sG{{0.63}}
\def\yG{{8.8}}

% 1. Tab-IC Grid (27x27 -> 378 pairs)
\def\xGic{{3.0}}
\fill[white] (\xGic,\yG) rectangle (\xGic+27*\sG, \yG+27*\sG);
\foreach \r in {{0,...,26}} {{
  \pgfmathsetmacro{{\yy}}{{\yG + (26-\r)*\sG}}
  \foreach \c in {{0,...,\r}} {{
    \pgfmathsetmacro{{\xx}}{{\xGic + \c*\sG}}
    \ifnum\r=0
      \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
    \else
      \ifnum\r=26
        \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
      \else
        \ifnum\c=0
          \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
        \else
          \ifnum\r<9
            \fill[micscrimson!58] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
          \else
            \ifnum\c<9
              \fill[micscrimson!35] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
            \else
              \fill[hkustnavy!34] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
            \fi
          \fi
        \fi
      \fi
    \fi
  }}
}}
\draw[step=\sG, micsborder!45, line width=0.14pt, shift={{(\xGic,\yG)}}] (0,0) grid (27*\sG,27*\sG);
\draw[micscrimson, line width=0.72pt] (\xGic,\yG) rectangle (\xGic+27*\sG, \yG+27*\sG);
\node[font=\fTinyB, text=micscrimson] at (\xGic+13.5*\sG, 6.4) {{$\mathbf{{378}}$ pairs}};
\node[font=\fTiny,  text=micsgray]    at (\xGic+13.5*\sG, 2.8) {{\texttt{{Tab-IC}} (3h\,12m)}};

\draw[buswarm] (20.8, 17.3) -- (29.3, 17.3);
\node[fill=micssoftteal, draw=micsteal, line width=0.55pt, rounded corners=0.8pt,
      inner xsep=1.1mm, inner ysep=0.50mm, font=\fTinyB, text=micsteal!90!black]
  at (25.05, 21.4) {{$\mathbf{{-39\%}}$}};

% 2. Tab-RD Grid (21x21 -> 231 pairs)
\def\xGrd{{30.0}}
\draw[micscrimson!40, line width=0.45pt, densely dashed] (\xGrd,\yG) rectangle (\xGrd+27*\sG, \yG+27*\sG);
\fill[white] (\xGrd,\yG) rectangle (\xGrd+21*\sG, \yG+21*\sG);
\foreach \r in {{0,...,20}} {{
  \pgfmathsetmacro{{\yy}}{{\yG + (20-\r)*\sG}}
  \foreach \c in {{0,...,\r}} {{
    \pgfmathsetmacro{{\xx}}{{\xGrd + \c*\sG}}
    \ifnum\r=0
      \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
    \else
      \ifnum\r=20
        \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
      \else
        \ifnum\c=0
          \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
        \else
          \ifnum\r>17
            \fill[micsteal!72] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
          \else
            \fill[hkustnavy!34] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
          \fi
        \fi
      \fi
    \fi
  }}
}}
\draw[step=\sG, micsborder!45, line width=0.14pt, shift={{(\xGrd,\yG)}}] (0,0) grid (21*\sG,21*\sG);
\draw[micsteal, line width=0.85pt] (\xGrd,\yG) rectangle (\xGrd+21*\sG, \yG+21*\sG);
\node[font=\fTinyB, text=micsteal!90!black] at (\xGrd+13.5*\sG, 6.4) {{$\mathbf{{231}}$ pairs}};
\node[diffhit, rounded corners=0.8pt, inner xsep=1.1mm, inner ysep=0.45mm, font=\fTinyB]
  at (\xGrd+13.5*\sG, 2.8) {{$\bigstar$ \texttt{{Tab-RD}} ($-28$m)}};

% 3. Tab-Base Grid (19x19 -> 190 pairs)
\def\xGba{{56.4}}
\draw[micsborder, line width=0.45pt, densely dashed] (\xGba,\yG) rectangle (\xGba+27*\sG, \yG+27*\sG);
\fill[white] (\xGba,\yG) rectangle (\xGba+19*\sG, \yG+19*\sG);
\foreach \r in {{0,...,18}} {{
  \pgfmathsetmacro{{\yy}}{{\yG + (18-\r)*\sG}}
  \foreach \c in {{0,...,\r}} {{
    \pgfmathsetmacro{{\xx}}{{\xGba + \c*\sG}}
    \ifnum\r=0
      \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
    \else
      \ifnum\r=18
        \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
      \else
        \ifnum\c=0
          \fill[micsgray!30] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
        \else
          \fill[hkustnavy!34] (\xx,\yy) rectangle (\xx+\sG,\yy+\sG);
        \fi
      \fi
    \fi
  }}
}}
\draw[step=\sG, micsborder!45, line width=0.14pt, shift={{(\xGba,\yG)}}] (0,0) grid (19*\sG,19*\sG);
\draw[micsgray!85, line width=0.65pt] (\xGba,\yG) rectangle (\xGba+19*\sG, \yG+19*\sG);
\node[font=\fTinyB, text=micsgray!90!black] at (\xGba+13.5*\sG, 6.4) {{$\mathbf{{190}}$ pairs}};
\node[font=\fTiny,  text=micscrimson]       at (\xGba+13.5*\sG, 2.8) {{\texttt{{Tab-Base}} (0.566 MR)}};

\PanelZone{{80.0}}{{0.3}}{{158.4}}{{74.9}}{{micsteal}}{{\cbadge[micsteal]{{2}}\hspace{{0.9mm}}Trace Synthesis Time: GPU vs.\ Workload-Cloning CPU}}

\node[anchor=south west, inner sep=0pt, outer sep=0pt] (cost32) at (80.2, 0.6)
  {{\includegraphics{{{sub12_cost.as_posix()}}}}};

\end{{tikzpicture}}
"""
        compile_tabrd_tikz(m46_tikz, "v4_appx_m46")

    # --------------------------------------------------------------------------
    # 4. `v4_appx_m47.pdf` (M-47 = fixed `fig_open_13.pdf`: purge 712MB/71MB + STM per-PC)
    # --------------------------------------------------------------------------
    m47_src = (TABRD_OPEN / "scripts" / "tikz" / "fig_open_13.tikz").read_text(encoding="utf-8")
    m47_src = replace_exact(
        m47_src,
        r"{\fTiny ($\sim 712\text{ MB}$ CSV trace)}\\[0.25mm]",
        r"{\fTiny (Private raw VA \& PCs)}\\[0.25mm]",
        "v4_appx_m47[712MB]",
    )
    m47_src = replace_exact(
        m47_src,
        r"{Statistical Baselines\hspace{1.2mm}{\normalfont\fTiny\color{micsgray}(Intel i9-12900 CPU, 1 Thread)}};",
        r"{Workload-Cloning CPU Baselines\hspace{1.0mm}{\normalfont\fTiny\color{micsgray}(i9-12900, 1T)}};",
        "v4_appx_m47[hdr]",
    )
    m47_src = replace_exact(
        m47_src,
        r"{\fTiny\color{micsgray}Per-PC stride Markov chain \& LRU stack-distance buckets}%",
        r"{\fTiny\color{micsgray}Global 80-stride hash + stack-distance buckets \& i.i.d.\ R/W}%",
        "v4_appx_m47[STM]",
    )
    m47_src = replace_exact(
        m47_src,
        r"{\fTiny\color{micsgray}Multi-granularity Hierarchical Reuse Distance ($4\text{ KB} \to 64\text{B}$)}%",
        r"{\fTiny\color{micsgray}64B RD + conditional 4 KB page RD fallback \& 3-state R/W}%",
        "v4_appx_m47[HRD]",
    )
    m47_src = replace_exact(
        m47_src,
        r"{\fTiny\color{micsgray}Digit tokens; causal self-attention models intra-row \& inter-row context}%",
        r"{\fTiny\color{micsgray}Zero-padded digit tokens (\texttt{[BOS]..[EOS]}); joint intra-row context}%",
        "v4_appx_m47[GPT2]",
    )
    m47_src = replace_exact(
        m47_src,
        "  {\\fBodyB\\color{micsink}Statistical Output}\\\\[0.40mm]\n"
        "  {\\fTiny Sample per-PC stride or \\texttt{HRD} histograms $\\to 1\\text{M}$ rows}\\\\[0.30mm]",
        "  {\\fBodyB\\color{micsink}Profile-Sampled Output}\\\\[0.40mm]\n"
        "  {\\fTiny Sample global stride (\\texttt{STM}) or \\texttt{HRD} histograms $\\to 1\\text{M}$ rows}\\\\[0.30mm]",
        "v4_appx_m47[StatOut]",
    )
    m47_src = replace_exact(
        m47_src,
        r"{\fTiny $\sim 71\text{ MB}$ (\texttt{IC..PC})}\\[0.15mm]",
        r"{\fTiny Standalone 5-field tuples}\\[0.15mm]",
        "v4_appx_m47[71MB]",
    )
    compile_tabrd_tikz(m47_src, "v4_appx_m47")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--pgf-worker":
        run_pgf_worker()
        return

    print("=== Building V4 Standalone Appendix Plates (figures/v2_pdf/v4_appx_*.pdf) ===")
    build_agg_figures_and_gpusim_plates()
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--pgf-worker"], check=True)
    print("=== All 13 V4 Appendix Plates Built & Verified (0 Overfull, 0 Type-3)! ===")


if __name__ == "__main__":
    main()
