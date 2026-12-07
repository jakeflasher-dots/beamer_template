#!/usr/bin/env python3
"""
Standalone Reproducible Builder for Part I GPUsim V5 Archive Plates (`#133` & `#134`).

Strict Swarm Isolation Contract:
  - Reads upstream templates/data READ-ONLY from `../gpusim_opening`, `../../gpu_simulator_arxiv`,
    `../../isca2027`, and `../../thesis/manuscript/figures/gpu`.
  - NEVER modifies any file in `../gpusim_opening/*`, `../../thesis/*`, `../../isca2027/*`, or `slides/*.tex`.
  - Emits standalone clean 1-page vector PDFs (`Type3=0`, `0` banned tokens, `0` unqualified `O(1)`) into:
      * `figures/v2_pdf/v5_appx_{m06,m37,m57}.pdf`
      * `figures/v2_pdf/v5_appx_gpu_{trilogy_seam,limitations,hotl_line_sec_traj,suite_boxplots_heatmap,sm_mechanisms_walk,cross_sm_invariants}.pdf`
      * Exact `#133` aliases `figures/v2_pdf/v5_appx_{hotl_line_sec_traj,suite_boxplots_heatmap,sm_mechanisms_walk,cross_sm_invariants}.pdf`
  - Renders 150-DPI verification PNGs to `/tmp/v5_gpu_qa_png/`.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import numpy as np

FINAL_ROOT = Path(__file__).resolve().parents[2]
PRES_ROOT = FINAL_ROOT.parent
REPO_ROOT = PRES_ROOT.parent

OUT_PDF_DIR = FINAL_ROOT / "figures" / "v2_pdf"
PNG_OUT_DIR = Path("/tmp/v5_gpu_qa_png")

GPUSIM_OPEN = PRES_ROOT / "gpusim_opening"
ARXIV_DATA_DIR = REPO_ROOT / "gpu_simulator_arxiv" / "data"
ARXIV_FIG_DIR = REPO_ROOT / "gpu_simulator_arxiv" / "figures"
ISCA_DATA_DIR = REPO_ROOT / "isca2027" / "figures" / "data"
THESIS_GPU_FIG_DIR = REPO_ROOT / "thesis" / "manuscript" / "figures" / "gpu"

BANNED_TOKENS = [
    "0.319",
    "PolyBench",
    "Rodinia",
    "Pannotia",
    "llm.c",
    "BRITS",
    "LightGBM",
    "512-Bin",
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
    "3-Kernel",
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
    "Theorem 3.5",
    "Thm. 3.5",
    "Thm 3.5",
    "Fails 3.5",
    "Table 3.6",
    "Fig. 3.15",
    "Ch. 3",
    "Ch. 4",
    "??",
]


def configure_mpl() -> None:
    for ttf in (
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/liberation/LiberationSans-BoldItalic.ttf",
    ):
        if Path(ttf).exists():
            fm.fontManager.addfont(ttf)

    mpl.rcParams.update(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Arial"],
            "axes.edgecolor": "#64748B",
            "axes.linewidth": 0.65,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def replace_exact(src: str, target: str, replacement: str, label: str) -> str:
    if target in src:
        return src.replace(target, replacement, 1)
    if replacement in src:
        return src
    raise RuntimeError(f"[{label}] Target string not found:\n  {target!r}")


def verify_and_render_png(pdf_path: Path) -> None:
    PNG_OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts_out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
    if "Type 3" in fonts_out:
        raise RuntimeError(f"Type-3 font detected in {pdf_path.name}:\n{fonts_out}")

    info_out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    m = re.search(r"^Pages:\s+(\d+)", info_out, flags=re.MULTILINE)
    if not m or int(m.group(1)) != 1:
        raise RuntimeError(f"Expected 1 page in {pdf_path.name}, got:\n{info_out}")

    txt = subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
    norm_txt = " ".join(txt.split())
    for bad in BANNED_TOKENS:
        if bad in norm_txt:
            raise RuntimeError(f"Banned token {bad!r} found in {pdf_path.name}:\n{norm_txt}")

    for m_o1 in re.finditer(r"O\s*\(\s*1\s*\)", norm_txt):
        after = norm_txt[m_o1.end() : m_o1.end() + 20].lstrip()
        if not (after.startswith("/") or after.startswith("per ")):
            raise RuntimeError(
                f"Unqualified O(1) in {pdf_path.name}: ...{norm_txt[max(0, m_o1.start()-12):m_o1.end()+20]}..."
            )

    png_prefix = PNG_OUT_DIR / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"  [OK] {pdf_path.name} -> {png_prefix}.png (1 page, Type3=0, 0 banned/unqualified O(1))")


def compile_gpusim_opening_tikz(tikz_src: str, out_stem: str) -> Path:
    tikz_dir = GPUSIM_OPEN / "scripts" / "tikz"
    orig_fig_dir = GPUSIM_OPEN / "figures"
    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f"v5_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        patched_name = f"{out_stem}_body.tikz"
        norm_tikz = tikz_src.replace("../../figures/", "figures/")
        (tmp / patched_name).write_text(norm_tikz, encoding="utf-8")

        gpaths = f"{{{GPUSIM_OPEN.as_posix()}/}}{{{orig_fig_dir.as_posix()}/}}"
        wrapper = tmp / f"{out_stem}.tex"
        wrapper.write_text(
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            "\\input{opening_styles.tex}\n"
            f"\\graphicspath{{{gpaths}}}\n"
            "\\begin{document}\n"
            f"\\input{{{patched_name}}}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )

        env = os.environ.copy()
        env["TEXINPUTS"] = ":".join(
            [
                tmp.as_posix(),
                tikz_dir.as_posix(),
                GPUSIM_OPEN.as_posix(),
                orig_fig_dir.as_posix(),
                env.get("TEXINPUTS", ""),
            ]
        )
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

    verify_and_render_png(out_pdf)
    return out_pdf


def compile_gpusim_pedagogical_tikz(tikz_src: str, out_stem: str, anim_step: int = 3) -> Path:
    if str(GPUSIM_OPEN / "scripts") not in sys.path:
        sys.path.insert(0, str(GPUSIM_OPEN / "scripts"))
    from build_pedagogical_cache_locality import WRAPPER_PREAMBLE  # type: ignore

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"v5_ped_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        body_name = f"{out_stem}_body.tikz"
        (tmp / body_name).write_text(tikz_src, encoding="utf-8")
        tex_src = WRAPPER_PREAMBLE.replace(
            "\\input{__TIKZ_NAME__}",
            f"\\def\\AnimStep{{{anim_step}}}%\n\\input{{{body_name}}}",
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

    verify_and_render_png(out_pdf)
    return out_pdf


def compile_thesis_walkthrough_tikz(tikz_src: str, out_stem: str, alias_stem: str | None = None) -> Path:
    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"v5_th_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        body_name = f"{out_stem}_body.tikz"
        (tmp / body_name).write_text(tikz_src, encoding="utf-8")

        wrapper_src = (
            "\\documentclass[tikz,border=1.5pt]{standalone}\n"
            "\\usepackage[T1]{fontenc}\n"
            "\\usepackage[utf8]{inputenc}\n"
            "\\usepackage{lmodern}\n"
            "\\usepackage[scale=0.92]{tgheros}\n"
            "\\usepackage{amsmath,amssymb,mathtools}\n"
            "\\usepackage{pgfplots}\n"
            "\\usetikzlibrary{arrows.meta,positioning,calc,shapes.geometric,decorations.pathreplacing}\n"
            f"\\input{{{ARXIV_FIG_DIR.as_posix()}/figure_styles.tex}}\n"
            "\\renewcommand{\\figFont}{\\sffamily\\linespread{1.02}\\selectfont}\n"
            "\\tikzset{every picture/.append style={execute at begin picture={\\sffamily\\linespread{1.02}\\selectfont}}}\n"
            "\\begin{document}\n"
            f"\\input{{{body_name}}}\n"
            "\\end{document}\n"
        )
        (tmp / f"{out_stem}.tex").write_text(wrapper_src, encoding="utf-8")

        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{out_stem}.tex"],
            cwd=str(tmp),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2500:]}\n{res.stderr}")

        log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
        bad_lines = [
            ln
            for ln in log_txt.splitlines()
            if ("Overfull" in ln or "Undefined" in ln or "Reference `" in ln)
        ]
        if bad_lines:
            raise RuntimeError(f"LaTeX warning in {out_stem}:\n" + "\n".join(bad_lines))

        out_pdf = OUT_PDF_DIR / f"{out_stem}.pdf"
        shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)

    verify_and_render_png(out_pdf)
    if alias_stem:
        alias_pdf = OUT_PDF_DIR / f"{alias_stem}.pdf"
        shutil.copy2(out_pdf, alias_pdf)
        verify_and_render_png(alias_pdf)
    return out_pdf


# -----------------------------------------------------------------------------
# 1. Hygiene Rebuilds: M-06, M-37, M-57 + M-GPU-1 & M-GPU-5
# -----------------------------------------------------------------------------
def build_tikz_hygiene_and_limits() -> None:
    # M-06: fig_ch5_09_simulator_loops.tikz -> v5_appx_m06.pdf
    m06 = (GPUSIM_OPEN / "scripts" / "pedagogical_tikz" / "fig_ch5_09_simulator_loops.tikz").read_text(encoding="utf-8")
    m06 = replace_exact(
        m06,
        "  \\fill[fill=figPaper, rounded corners=1.6pt] (6.16, 5.18) rectangle (8.46, 5.52);\n"
        "  \\node[font=\\figFont\\bfseries\\fontsize{7.1}{8.1}\\selectfont, text=tsgreen] at (7.31, 5.35) {$\\mathcal{O}(1)$ Jump + $\\mathcal{Q}$};",
        "  \\fill[fill=figPaper, rounded corners=1.6pt] (5.56, 5.18) rectangle (8.48, 5.52);\n"
        "  \\node[font=\\figFont\\bfseries\\fontsize{6.8}{7.8}\\selectfont, text=tsgreen] at (7.02, 5.35) {$\\mathcal{O}(1)$/Stall Jump + $\\mathcal{Q}$};",
        "m06[hdr]",
    )
    # Fix right-edge clipping on lines 03 & 08 of Panel (c)
    m06 = replace_exact(
        m06,
        r"\pline{3.59}{03}{\quad \textbf{\color{kwblue}for} $w{\in}\mathcal{W}_i$: $\tau_{\mathrm{ready}}(w)=\max(\tau_{\mathrm{stall}},\tau_{\mathrm{pipe}},\tau_{\mathrm{shared}},\tau_{\mathrm{cap}},\tau_{\mathrm{sync}},\tau_{\mathrm{wait}})$}",
        "\\node[font=\\figFont\\bfseries\\fontsize{7.1}{8.1}\\selectfont, text=lineno, anchor=east] at (0.43, 3.59) {03};\n"
        "  \\node[font=\\figFont\\fontsize{6.45}{7.45}\\selectfont, text=figInk, anchor=west] at (0.52, 3.59) {\\quad \\textbf{\\color{kwblue}for} $w{\\in}\\mathcal{W}_i$: $\\tau_{\\mathrm{ready}}(w)=\\max(\\tau_{\\mathrm{stall}},\\tau_{\\mathrm{pipe}},\\tau_{\\mathrm{shared}},\\tau_{\\mathrm{cap}},\\tau_{\\mathrm{sync}},\\tau_{\\mathrm{wait}})$};",
        "m06[line03]",
    )
    m06 = replace_exact(
        m06,
        r"\pline{2.53}{05}{\quad\quad \textsc{IssueCGGTY}: stamp $\tau_{\mathrm{stall}},\tau_{\mathrm{pipe}},\tau_{\mathrm{bar}}$ in $\mathcal{O}(1)$}",
        r"\pline{2.53}{05}{\quad\quad \textsc{IssueCGGTY}: stamp $\tau_{\mathrm{stall}},\tau_{\mathrm{pipe}},\tau_{\mathrm{bar}}$ in $\mathcal{O}(1)$/issue}",
        "m06[line05]",
    )
    m06 = replace_exact(
        m06,
        r"\pline{0.92}{08}{\quad\quad $t_{\mathrm{next}} \leftarrow \min_{w \in \mathcal{W}_i} \tau_{\mathrm{ready}}(w)$;\quad $t_{\mathrm{target}} \leftarrow \min(t_{\mathrm{next}}, \tau_{\mathrm{horizon}})$}",
        "\\node[font=\\figFont\\bfseries\\fontsize{7.1}{8.1}\\selectfont, text=lineno, anchor=east] at (0.43, 0.92) {08};\n"
        "  \\node[font=\\figFont\\fontsize{6.65}{7.65}\\selectfont, text=figInk, anchor=west] at (0.52, 0.92) {\\quad\\; $t_{\\mathrm{next}} \\leftarrow \\min_{w \\in \\mathcal{W}_i} \\tau_{\\mathrm{ready}}(w)$;\\; $t_{\\mathrm{target}} \\leftarrow \\min(t_{\\mathrm{next}}, \\tau_{\\mathrm{horizon}})$};",
        "m06[line08]",
    )
    m06 = replace_exact(
        m06,
        r"\pbadline{0.40}{09}{\quad\quad $\mathbf{t_i \leftarrow t_{\mathrm{target}}}$}{[$\mathcal{O}(1)$ jump]}{tsbg}{tsgreen}{9}",
        r"\pbadline{0.40}{09}{\quad\quad $\mathbf{t_i \leftarrow t_{\mathrm{target}}}$}{[$\mathcal{O}(1)$/stall jump]}{tsbg}{tsgreen}{9}",
        "m06[line09]",
    )
    m06 = replace_exact(
        m06,
        r"{(f) Next-Event Control Flow: \textbf{\color{tsgreen}$\mathcal{O}(1)$ Stall Jump}};",
        r"{(f) Next-Event Control Flow: \textbf{\color{tsgreen}$\mathcal{O}(1)$/Stall Jump}};",
        "m06[f_hdr]",
    )
    m06 = replace_exact(
        m06,
        "  \\node[text width=3.82cm, align=center, font=\\figFont\\fontsize{7.1}{8.1}\\selectfont, text=figInk] at (6.32, 2.60)\n"
        "    {$t_{\\mathrm{target}}=\\min(\\min_w\\tau_{\\mathrm{ready}},\\tau_{\\mathrm{horizon}})$};\n"
        "  \\fill[fill=figPaper, rounded corners=1.5pt] (4.52, 2.10) rectangle (8.12, 2.42);\n"
        "  \\node[font=\\figFont\\bfseries\\fontsize{7.2}{8.2}\\selectfont, text=tsgreen] at (6.32, 2.26)\n"
        "    {\\textbf{O(1) jump:} $\\mathbf{t_i\\gets t_{\\mathrm{target}}}$};",
        "  \\node[font=\\figFont\\fontsize{6.20}{7.20}\\selectfont, text=figInk] at (6.32, 2.60)\n"
        "    {$t_{\\mathrm{target}}=\\min(\\min_w\\tau_{\\mathrm{ready}},\\tau_{\\mathrm{horizon}})$};\n"
        "  \\fill[fill=figPaper, rounded corners=1.5pt] (4.42, 2.10) rectangle (8.22, 2.42);\n"
        "  \\node[font=\\figFont\\bfseries\\fontsize{6.45}{7.45}\\selectfont, text=tsgreen] at (6.32, 2.26)\n"
        "    {\\textbf{$\\mathcal{O}(1)$/stall jump:} $\\mathbf{t_i\\gets t_{\\mathrm{target}}}$};",
        "m06[f_box]",
    )
    m06 = replace_exact(
        m06,
        r"{$\mathcal{O}(1)$ Jump ($+200\text{c}$)} (3.97, 0.86);",
        r"{$\mathcal{O}(1)$/Stall ($+200\text{c}$)} (3.97, 0.86);",
        "m06[arc1]",
    )
    m06 = replace_exact(
        m06,
        r"{$\mathcal{O}(1)$ Jump ($+57\text{c}$)} (7.35, 0.86);",
        r"{$\mathcal{O}(1)$/Stall ($+57\text{c}$)} (7.35, 0.86);",
        "m06[arc2]",
    )
    compile_gpusim_pedagogical_tikz(m06, "v5_appx_m06", anim_step=3)

    # M-37: fig_ch5_08_control_bits.tikz -> v5_appx_m37.pdf
    m37 = (GPUSIM_OPEN / "scripts" / "pedagogical_tikz" / "fig_ch5_08_control_bits.tikz").read_text(encoding="utf-8")
    m37 = replace_exact(
        m37,
        r"{\textbf{\color{figBlue!95!figInk}$\mathcal{O}(1)$ Jump:}\\${t_i\gets\min(\tau_{\mathrm{horizon}},\min_w\tau_{\mathrm{ready}})}$};",
        r"{\textbf{\color{figBlue!95!figInk}$\mathcal{O}(1)$/Stall Jump:}\\${t_i\gets\min(\tau_{\mathrm{horizon}},\min_w\tau_{\mathrm{ready}})}$};",
        "m37[jump]",
    )
    compile_gpusim_pedagogical_tikz(m37, "v5_appx_m37", anim_step=3)

    # M-57: fig_ch5_11_gemm_514c.tikz -> v5_appx_m57.pdf (AnimStep=3 => 100% unmasked!)
    m57 = (GPUSIM_OPEN / "scripts" / "pedagogical_tikz" / "fig_ch5_11_gemm_514c.tikz").read_text(encoding="utf-8")
    m57 = replace_exact(
        m57,
        r"\useasboundingbox (0.20, -6.42) rectangle (23.92, 5.26);",
        r"\useasboundingbox (-0.18, -6.42) rectangle (24.16, 5.26);",
        "m57[bbox]",
    )
    m57 = replace_exact(
        m57,
        r"\node[font=\figFont\bfseries\fontsize{8.8}{9.8}\selectfont, text=white, anchor=west] at (13.10, -0.91) {$\mathcal{O}(1)$ Timestamp \& Jump Update};",
        r"\node[font=\figFont\bfseries\fontsize{8.5}{9.5}\selectfont, text=white, anchor=west] at (13.02, -0.91) {$\mathcal{O}(1)$/Step Timestamp \& Jump Update};",
        "m57[col4]",
    )
    compile_gpusim_pedagogical_tikz(m57, "v5_appx_m57", anim_step=3)

    # M-GPU-1 standalone clean copy: fig_ch5_02_trilogy_seam.tikz -> v5_appx_gpu_trilogy_seam.pdf
    mgpu1 = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_02_trilogy_seam.tikz").read_text(encoding="utf-8")
    compile_gpusim_opening_tikz(mgpu1, "v5_appx_gpu_trilogy_seam")

    # M-GPU-5: fig_ch5_26b_limitations.tikz -> v5_appx_gpu_limitations.pdf
    mgpu5 = (GPUSIM_OPEN / "scripts" / "tikz" / "fig_ch5_26b_limitations.tikz").read_text(encoding="utf-8")
    mgpu5 = replace_exact(
        mgpu5,
        r"\node[font=\fTxtLB, text=micsteal!90!black, anchor=west] at (116.0, 54.0) {9.7\% (P50 7.3\%)};",
        r"\node[font=\fTxtLB, text=micsteal!90!black, anchor=west] at (116.0, 54.0) {9.7\% (P50 6.9\%)};",
        "mgpu5[sol]",
    )
    mgpu5 = replace_exact(
        mgpu5,
        "\\fill[micsteal] (104.2, 49.9) rectangle (113.8, 51.9);\n"
        "\\node[font=\\fTxtLB, text=micsteal!90!black, anchor=west] at (114.4, 50.9) {8.3\\% (P50 7.8\\%)};",
        "\\fill[hkustnavy!85!micsteal] (104.2, 49.9) rectangle (116.5, 51.9);\n"
        "\\node[font=\\fTxtLB, text=hkustnavy, anchor=west] at (117.1, 50.9) {10.7\\% (P50 7.8\\%)};",
        "mgpu5[quant]",
    )
    mgpu5 = replace_exact(
        mgpu5,
        r"\node[font=\fTxtLB, text=micscrimson, anchor=west] at (122.6, 44.7) {16.4\% (P50 9.1\%)};",
        r"\node[font=\fTxtLB, text=micscrimson, anchor=west] at (122.6, 44.7) {16.4\% (P50 9.6\%)};",
        "mgpu5[cutlass]",
    )
    compile_gpusim_opening_tikz(mgpu5, "v5_appx_gpu_limitations")


# -----------------------------------------------------------------------------
# 2. M-GPU-6: 128B Line & 32B Sector MRCs + Thm. 5.5.2 Envelope + 5-Stage Traj
# -----------------------------------------------------------------------------
def build_mgpu6_hotl_line_sec_traj() -> None:
    NAVY = "#003366"
    TEAL = "#0D8A72"
    BLUE = "#0284C7"
    ORANGE = "#D95F0E"
    CRIMSON = "#DC2626"
    PURPLE = "#7C3AED"
    SLATE = "#475569"
    INK = "#0F172A"
    GRID = "#E2E8F0"
    BORDER = "#CBD5E1"

    sm86_wt = json.loads((ARXIV_DATA_DIR / "sm86_warptick_mrc_report.json").read_text(encoding="utf-8"))
    sm86_coal = json.loads((ARXIV_DATA_DIR / "sm86_coalesced_mrc_report.json").read_text(encoding="utf-8"))
    sm120_wt = json.loads((ARXIV_DATA_DIR / "sm120_warptick_mrc_report.json").read_text(encoding="utf-8"))
    sm120_coal = json.loads((ARXIV_DATA_DIR / "sm120_coalesced_mrc_report.json").read_text(encoding="utf-8"))

    ab_rows = {
        r["stage_key"]: (float(r["baseline"]), float(r["calibrated"]))
        for r in csv.DictReader((ISCA_DATA_DIR / "ablation_sm120.csv").read_text(encoding="utf-8").splitlines())
    }

    fig = plt.figure(figsize=(157.8 / 25.4, 77.4 / 25.4), facecolor="white")
    gs = fig.add_gridspec(
        1,
        3,
        width_ratios=[1.05, 1.05, 1.00],
        left=0.058,
        right=0.992,
        bottom=0.168,
        top=0.895,
        wspace=0.235,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    def style_ax(ax: plt.Axes) -> None:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(SLATE)
        ax.spines["bottom"].set_color(SLATE)
        ax.spines["left"].set_linewidth(0.65)
        ax.spines["bottom"].set_linewidth(0.65)
        ax.tick_params(colors=INK, labelsize=6.35, length=2.4, width=0.6, pad=1.8)
        ax.grid(True, color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)

    def plot_mrc(
        ax: plt.Axes,
        rep_wt: dict,
        rep_coal: dict,
        title: str,
        sec_l1_mae: float,
        line_l1_mae: float,
        tick_mae: float,
        env_pp: float,
        l2_kib: float,
        l2_lbl: str,
        l2_side: str,
        lbl_y: float,
        ylim: tuple[float, float],
    ) -> None:
        style_ax(ax)
        cap_lines = np.array(rep_coal["capacity_lines"][1:], dtype=float)
        cap_kb = cap_lines * 0.125

        g_orig = rep_coal["origins"]["global"]
        hotl_c = rep_coal["reuse_interval_hotl"]
        sec_refs = float(hotl_c["sector_references"])
        line_refs = float(hotl_c["line_references"])

        sec_ex_lo = np.array(hotl_c["exact_sector_miss_references"][1:], dtype=float) / sec_refs * 100.0
        sec_env = np.array(g_orig["sector_envelope_width_percentage_points"][1:], dtype=float)
        sec_ex_hi = sec_ex_lo + sec_env

        line_ex_lo = np.array(hotl_c["exact_line_miss_references"][1:], dtype=float) / line_refs * 100.0
        line_env = (
            np.array(g_orig["line_miss_ratio_upper"][1:], dtype=float)
            - np.array(g_orig["line_miss_ratio"][1:], dtype=float)
        ) * 100.0
        line_ex_hi = line_ex_lo + line_env

        sec_hotl = np.array(hotl_c["sector_miss_references"][1:], dtype=float) / sec_refs * 100.0
        line_hotl = np.array(hotl_c["line_miss_references"][1:], dtype=float) / line_refs * 100.0

        hotl_wt = rep_wt["reuse_interval_hotl"]
        sec_tick = np.minimum(
            100.0,
            np.array(hotl_wt["sector_miss_references"][1:], dtype=float) / float(hotl_wt["sector_references"]) * 100.0,
        )

        ax.fill_between(
            cap_kb,
            sec_ex_lo,
            sec_ex_hi,
            color=BLUE,
            alpha=0.25,
            label=f"Thm. 5.5.2 Band ({env_pp:.2f} pp)",
            zorder=2,
        )
        ax.fill_between(cap_kb, line_ex_lo, line_ex_hi, color=TEAL, alpha=0.18, zorder=2)

        ax.plot(
            cap_kb,
            sec_tick,
            color=CRIMSON,
            ls="--",
            lw=1.15,
            marker="s",
            ms=2.6,
            markevery=3,
            label=f"Warp-Tick \u0394t=1 ({tick_mae:.1f} pp)",
            zorder=3,
        )
        ax.plot(cap_kb, sec_ex_lo, color=NAVY, ls="-", lw=1.45, label="Exact 32B Sector", zorder=4)
        ax.plot(cap_kb, line_ex_lo, color=TEAL, ls="-", lw=1.35, label="Exact 128B Line", zorder=4)

        ax.plot(
            cap_kb,
            sec_hotl,
            color=PURPLE,
            ls="none",
            marker="o",
            ms=3.4,
            mfc="white",
            mew=1.05,
            markevery=2,
            label=f"HOTL 32B ({sec_l1_mae:.2f} pp L1)",
            zorder=5,
        )
        ax.plot(
            cap_kb,
            line_hotl,
            color=ORANGE,
            ls="none",
            marker="D",
            ms=3.2,
            mfc="white",
            mew=1.05,
            markevery=2,
            label=f"HOTL 128B ({line_l1_mae:.2f} pp L1)",
            zorder=5,
        )

        ax.axvline(128.0, color=SLATE, ls=":", lw=0.8, zorder=2)
        if l2_side == "right":
            ax.text(
                128.0 * 0.78,
                lbl_y,
                "128 KiB\nL1",
                fontsize=5.8,
                fontweight="bold",
                color=SLATE,
                ha="right",
                va="center",
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88),
            )
            ax.axvline(l2_kib, color=BLUE, ls="-.", lw=0.8, zorder=2)
            ax.text(
                l2_kib * 1.22,
                lbl_y,
                l2_lbl,
                fontsize=5.8,
                fontweight="bold",
                color=BLUE,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88),
            )
        else:
            ax.text(
                128.0 * 1.20,
                lbl_y,
                "128 KiB\nL1",
                fontsize=5.8,
                fontweight="bold",
                color=SLATE,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88),
            )
            ax.axvline(l2_kib, color=BLUE, ls="-.", lw=0.8, zorder=2)
            ax.text(
                l2_kib * 0.78,
                lbl_y,
                l2_lbl,
                fontsize=5.8,
                fontweight="bold",
                color=BLUE,
                ha="right",
                va="center",
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88),
            )

        ax.set_xscale("log", base=2)
        ax.minorticks_off()
        ax.set_xlim(0.10, 150000.0)
        ax.set_xticks([0.125, 4.0, 128.0, 4096.0, 131072.0])
        ax.set_xticklabels(["128B", "4KiB", "128KiB", "4MiB", "128MiB"])
        ax.set_ylim(*ylim)
        ax.set_xlabel("Cache Capacity (128B\u2013128MiB)", fontsize=6.6, fontweight="bold", color=NAVY)
        ax.set_ylabel("Miss Ratio (%)", fontsize=6.6, fontweight="bold", color=NAVY, labelpad=1.5)
        ax.set_title(title, fontsize=6.80, fontweight="bold", color=NAVY, pad=5.0)
        ax.legend(
            loc="lower left",
            fontsize=5.35,
            frameon=True,
            facecolor="white",
            edgecolor=BORDER,
            framealpha=0.95,
            borderpad=0.18,
            labelspacing=0.13,
            handlelength=1.25,
        )

    plot_mrc(
        ax_a,
        sm86_wt,
        sm86_coal,
        "(a) Ampere SM86 (12.4K Launches)",
        sec_l1_mae=0.44,
        line_l1_mae=0.84,
        tick_mae=16.7,
        env_pp=0.30,
        l2_kib=6144.0,
        l2_lbl="6 MiB\nL2",
        l2_side="right",
        lbl_y=79.0,
        ylim=(11.0, 103.5),
    )
    plot_mrc(
        ax_b,
        sm120_wt,
        sm120_coal,
        "(b) Blackwell SM120 (11.6K Launches)",
        sec_l1_mae=0.41,
        line_l1_mae=0.79,
        tick_mae=18.2,
        env_pp=0.40,
        l2_kib=98304.0,
        l2_lbl="96 MiB\nL2",
        l2_side="left",
        lbl_y=95.2,
        ylim=(74.5, 101.8),
    )

    # Panel (c): 5-Stage Cache Mechanism Error Trajectory
    style_ax(ax_c)
    stages = ["Line\nLRU", "4\u00d732B\nSectors", "4b Sec.\nMSHR", ".EF +\nSTG Hit", "8c L2\nCoal."]
    xs = np.arange(len(stages))

    b_u, c_u = ab_rows["L1UnifiedHit"]
    b_gh, c_gh = ab_rows["L1GlobalHit"]
    b_gm, c_gm = ab_rows["SiblingSectorMiss"]
    b_l2s, c_l2s = ab_rows["L2StoreCoalescer"]
    b_l2r, c_l2r = ab_rows["L2ReadTag"]
    b_l2m, c_l2m = 2.30, 0.98

    u_l1 = [b_u, b_gh, max(c_u, c_gh), c_u, c_u]
    l2_tot = [b_l2s, b_l2s, b_l2s, b_l2s, c_l2s]
    g_hit = [b_gh, b_gm, c_gh, c_gh, c_gh]
    l2_rd = [b_l2r, b_l2r, b_l2r, c_l2r, c_l2r]
    g_miss = [b_gm, c_gm, c_gm, c_gm, c_gm]
    l2_miss = [b_l2m, b_l2m, c_l2m, c_l2m, c_l2m]

    ax_c.axhspan(0, 8.5, color="#ECFDF5", alpha=0.85, zorder=0)
    ax_c.plot(xs, u_l1, marker="o", ms=3.5, lw=1.4, color=NAVY, label=f"Unified L1 ({b_u:.1f}\u2192{c_u:.2f}%)")
    ax_c.plot(xs, l2_tot, marker="s", ms=3.3, lw=1.35, color=PURPLE, label=f"L2 Hit ({b_l2s:.1f}\u2192{c_l2s:.2f}%)")
    ax_c.plot(xs, g_hit, marker="^", ms=3.6, lw=1.35, color=TEAL, label=f"L1 LD Hit ({b_gh:.1f}\u2192{c_gh:.2f}%)")
    ax_c.plot(xs, l2_rd, marker="v", ms=3.4, lw=1.25, ls="--", color=ORANGE, label=f"L2 Rd Hit ({b_l2r:.1f}\u2192{c_l2r:.2f}%)")
    ax_c.plot(xs, g_miss, marker="D", ms=3.1, lw=1.2, color=CRIMSON, label=f"L1 Sib Miss ({b_gm:.1f}\u2192{c_gm:.2f}%)")
    ax_c.plot(xs, l2_miss, marker="P", ms=3.4, lw=1.2, ls=":", color=BLUE, label=f"L2 Miss ({b_l2m:.1f}\u2192{c_l2m:.2f}%)")

    ax_c.set_xticks(xs)
    ax_c.set_xticklabels(stages, fontsize=5.95, fontweight="bold")
    ax_c.set_ylim(-2.0, 68.0)
    ax_c.set_ylabel("SM120 Mean APE (%)", fontsize=6.6, fontweight="bold", color=NAVY, labelpad=1.5)
    ax_c.set_xlabel("Added Sectored Mechanism", fontsize=6.6, fontweight="bold", color=NAVY)
    ax_c.set_title("(c) 5-Stage Cache Trajectory", fontsize=6.80, fontweight="bold", color=NAVY, pad=5.0)
    ax_c.legend(
        loc="upper right",
        fontsize=5.3,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        framealpha=0.95,
        borderpad=0.18,
        labelspacing=0.13,
        handlelength=1.25,
    )

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    out_primary = OUT_PDF_DIR / "v5_appx_gpu_hotl_line_sec_traj.pdf"
    out_alias = OUT_PDF_DIR / "v5_appx_hotl_line_sec_traj.pdf"
    fig.savefig(out_primary, format="pdf")
    plt.close(fig)
    verify_and_render_png(out_primary)
    shutil.copy2(out_primary, out_alias)
    verify_and_render_png(out_alias)


# -----------------------------------------------------------------------------
# 3. M-GPU-7: Per-Workload IPC Boxplots + 7-Subsystem Mean APE Heatmap (Fig. 5.15)
# -----------------------------------------------------------------------------
def build_mgpu7_suite_boxplots_heatmap() -> None:
    NAVY = "#003366"
    DEEP_NAVY = "#0B1F3A"
    TEAL = "#0D8A72"
    BLUE = "#0284C7"
    ORANGE = "#D95F0E"
    SLATE = "#475569"
    INK = "#0F172A"
    GRID = "#E2E8F0"
    BORDER = "#CBD5E1"

    wkl_rows = list(csv.DictReader((ARXIV_DATA_DIR / "per_workload_metrics.csv").read_text(encoding="utf-8").splitlines()))
    s120_map = {
        r["suite_sym"]: r
        for r in csv.DictReader((ISCA_DATA_DIR / "suite_sm120.csv").read_text(encoding="utf-8").splitlines())
    }

    fig = plt.figure(figsize=(157.8 / 25.4, 77.4 / 25.4), facecolor="white")
    gs = fig.add_gridspec(
        1,
        2,
        width_ratios=[0.80, 1.25],
        left=0.202,
        right=0.932,
        bottom=0.145,
        top=0.895,
        wspace=0.53,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color(SLATE)
    ax1.spines["bottom"].set_color(SLATE)
    ax1.tick_params(colors=INK, labelsize=6.05, length=2.2, width=0.6)

    suite_defs = [
        ("sm_86", "llm_vision_ops", "SM86 DL & Vision (16W)", BLUE, 7.56),
        ("sm_86", "baseline_controls", "SM86 Controls (3W)", BLUE, 10.20),
        ("sm_86", "ampere_arch_kernel", "SM86 SOL-Exec (200W)", BLUE, 13.47),
        ("sm_86", "controlled_microbench", "SM86 Microbench (67W)", BLUE, 13.57),
        ("sm_120", "prod_ml_moe_mamba", "SM120 SOL L1/L2 (195W)", TEAL, float(s120_map["ProdML"]["ipc_elap_mean"])),
        ("sm_120", "fp8_nvfp4_quant", "SM120 FP8/NVFP4 (35W)", TEAL, float(s120_map["QuantLLM"]["ipc_elap_mean"])),
        ("sm_120", "flashinfer_attn", "SM120 FlashInfer (26W)", TEAL, float(s120_map["FlashInfer"]["ipc_elap_mean"])),
        ("sm_120", "blackwell_microbench", "SM120 Microbench (68W)", TEAL, float(s120_map["BlackwellUbench"]["ipc_elap_mean"])),
        ("sm_120", "cutlass_tma_sass", "SM120 CUTLASS (15W)", TEAL, float(s120_map["CUTLASS"]["ipc_elap_mean"])),
    ]

    rng = np.random.default_rng(42)
    y_pos = np.arange(len(suite_defs))
    ax1.axhspan(-0.5, 3.5, color="#EFF6FF", alpha=0.65, zorder=0)
    ax1.axhspan(3.5, 8.5, color="#ECFDF5", alpha=0.65, zorder=0)
    ax1.axhline(3.5, color=SLATE, ls="--", lw=0.75, zorder=2)

    xlim_hi = 36.0
    for idx, (gpu, slug, _lbl, col, unified_mean) in enumerate(suite_defs):
        vals = np.array(
            [
                float(r["mean_ape_pct_ipc_elapsed"])
                for r in wkl_rows
                if r["gpu"] == gpu and r["suite_slug"] == slug and r["mean_ape_pct_ipc_elapsed"] != ""
            ],
            dtype=float,
        )
        ax1.boxplot(
            vals,
            positions=[idx],
            orientation="horizontal",
            widths=0.48,
            showfliers=False,
            patch_artist=True,
            boxprops=dict(facecolor=col, alpha=0.30, edgecolor=col, linewidth=0.8),
            medianprops=dict(color=NAVY, linewidth=1.35),
            whiskerprops=dict(color=col, linewidth=0.8),
            capprops=dict(color=col, linewidth=0.8),
        )
        jit = rng.uniform(-0.15, 0.15, size=len(vals))
        vis = vals <= xlim_hi - 1.0
        ax1.scatter(vals[vis], np.full(np.sum(vis), idx) + jit[vis], color=col, s=7, alpha=0.45, edgecolors="none", zorder=3)
        ax1.plot(
            unified_mean,
            idx,
            ls="none",
            marker="D",
            markersize=4.1,
            color=ORANGE,
            markeredgecolor="white",
            markeredgewidth=0.55,
            zorder=5,
            label="Suite Mean" if idx == 0 else None,
        )

    ax1.axvline(10.0, color=TEAL, ls="--", lw=0.9, zorder=2)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([s[2] for s in suite_defs], fontsize=5.75, fontweight="bold", color=INK)
    ax1.invert_yaxis()
    ax1.set_xlim(-0.8, xlim_hi)
    ax1.set_xticks([0, 10, 20, 30])
    ax1.grid(True, axis="x", color=GRID, lw=0.5, zorder=0)
    ax1.set_xlabel("Workload Elapsed IPC APE (%): Box = IQR/P50", fontsize=6.15, fontweight="bold", color=NAVY)
    ax1.set_title("(a) Per-Workload IPC Error Distribution", fontsize=7.05, fontweight="bold", color=NAVY, pad=5.0)
    ax1.legend(loc="upper right", fontsize=5.55, frameon=True, facecolor="white", edgecolor=BORDER, borderpad=0.16, handletextpad=0.2)

    # Panel (b): 11-Row x 7-Subsystem Mean APE (%) Heatmap
    hm_rows = [
        "SM86 DL & Vision",
        "SM86 Controls",
        "SM86 SOL-Exec",
        "SM86 Microbench",
        "Locked SM86 (181W)",
        "SM120 SOL L1/L2",
        "SM120 FP8/NVFP4",
        "SM120 FlashInfer",
        "SM120 Microbench",
        "SM120 CUTLASS",
        "All SM120 (339W)",
    ]
    hm_data = np.array(
        [
            [0.00, 0.00, 5.29, 0.00, 0.00, 1.22, 7.56],
            [0.00, 0.00, 0.00, 0.00, 0.00, 1.68, 10.20],
            [0.02, 12.37, 1.36, 13.05, 7.45, 2.98, 13.47],
            [0.00, 0.00, 3.38, 7.92, 6.16, 2.93, 13.57],
            [0.10, 6.09, 6.07, 9.20, 6.65, 2.89, 9.20],
            [0.01, 0.01, 1.17, 7.47, 1.14, 9.66, 9.71],
            [0.00, 0.01, 0.98, 6.46, 0.49, 8.34, 10.70],
            [0.00, 0.00, 2.86, 5.91, 0.00, 11.60, 14.06],
            [0.00, 2.81, 3.33, 2.88, 7.94, 15.69, 9.39],
            [1.10, 11.15, 0.00, 4.70, 9.67, 15.65, 16.37],
            [0.01, 0.19, 1.70, 7.25, 0.98, 9.45, 9.94],
        ],
        dtype=float,
    )
    hm_cols = [
        "Global\nLD",
        "L1 LD\nMiss",
        "Unif.\nL1 Hit",
        "SMEM\nLD Wf",
        "L2 Sec\n/ Miss",
        "Active\nW/IPC",
        "Elap.\nIPC",
    ]

    cmap = LinearSegmentedColormap.from_list(
        "hkust_teal_warm",
        ["#ECFDF5", "#A7F3D0", "#99F6E4", "#FEF08A", "#FDBA74", "#FCA5A5"],
    )
    im = ax2.imshow(hm_data, cmap=cmap, aspect="auto", vmin=0.0, vmax=17.5)

    for r_i in range(hm_data.shape[0]):
        for c_i in range(hm_data.shape[1]):
            val = hm_data[r_i, c_i]
            is_tot = r_i in (4, 10)
            ax2.text(
                c_i,
                r_i,
                f"{val:.2f}",
                ha="center",
                va="center",
                fontsize=5.75,
                fontweight="bold" if (is_tot or val <= 1.0 or c_i == 6) else "normal",
                color=DEEP_NAVY if is_tot else INK,
            )

    ax2.axhline(4.5, color=NAVY, lw=1.15)
    ax2.set_xticks(np.arange(len(hm_cols)))
    ax2.set_xticklabels(hm_cols, fontsize=5.65, fontweight="bold", color=INK)
    ax2.set_yticks(np.arange(len(hm_rows)))
    ax2.set_yticklabels(hm_rows, fontsize=5.7, fontweight="bold", color=INK)
    ax2.tick_params(length=1.8, width=0.5, pad=1.5)
    ax2.set_title("(b) Suite \u00d7 7-Subsystem Mean APE (%) Matrix", fontsize=7.05, fontweight="bold", color=NAVY, pad=5.0)

    cbar = fig.colorbar(im, ax=ax2, fraction=0.036, pad=0.018)
    cbar.ax.tick_params(labelsize=5.7)
    cbar.set_label("Mean APE (%)", fontsize=6.1, fontweight="bold", color=NAVY, labelpad=2.0)

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    out_primary = OUT_PDF_DIR / "v5_appx_gpu_suite_boxplots_heatmap.pdf"
    out_alias = OUT_PDF_DIR / "v5_appx_suite_boxplots_heatmap.pdf"
    fig.savefig(out_primary, format="pdf")
    plt.close(fig)
    verify_and_render_png(out_primary)
    shutil.copy2(out_primary, out_alias)
    verify_and_render_png(out_alias)


# -----------------------------------------------------------------------------
# 4. M-GPU-8 & M-GPU-9: Thesis Fig. 5.4 & Fig. 5.6 Slide-Readable Rebuilds
# -----------------------------------------------------------------------------
def build_mgpu8_and_mgpu9_thesis_walkthroughs() -> None:
    # M-GPU-8: fig_v2_8_scoreboard_and_rfc_walkthrough.tikz
    src8 = (THESIS_GPU_FIG_DIR / "fig_v2_8_scoreboard_and_rfc_walkthrough.tikz").read_text(encoding="utf-8")
    src8 = replace_exact(
        src8,
        r"\begin{tikzpicture}[x=1cm, y=1cm, font=\figFont\footnotesize]",
        "\\newcommand{\\sCardFont}{\\figFont\\fontsize{5.40pt}{6.45pt}\\selectfont}\n"
        "\\newcommand{\\sHdrFont}{\\figFont\\fontsize{7.8pt}{8.9pt}\\bfseries\\selectfont}\n"
        "\\begin{tikzpicture}[x=1cm, y=1.34cm, font=\\sCardFont]",
        "mgpu8[init]",
    )
    src8 = src8.replace(r"\figFont\footnotesize\bfseries", r"\sHdrFont")
    src8 = src8.replace(r"\figFont\tiny\bfseries", r"\sCardFont\bfseries")
    src8 = src8.replace(r"\figFont\tiny", r"\sCardFont")
    src8 = replace_exact(src8, r"64\text{ KB}", r"64\text{ KiB}", "mgpu8[kib]")
    src8 = replace_exact(src8, r"\eg ", "e.g., ", "mgpu8[eg]")
    src8 = replace_exact(
        src8,
        r"$\mathcal{O}(1)$ update on issue/fill vs.\ $\mathcal{O}(L_{\mathrm{mem}})$ per-cycle polling",
        r"$\mathcal{O}(1)$/event update on issue/fill vs.\ $\mathcal{O}(L_{\mathrm{mem}})$/stall polling",
        "mgpu8[o1_a]",
    )
    src8 = replace_exact(
        src8,
        r"with $\mathcal{O}(1)$ 4-slot RFC tag lookup and port timestamps",
        r"with $\mathcal{O}(1)$/issue 4-slot RFC lookup and port timestamps",
        "mgpu8[o1_b]",
    )
    src8 = replace_exact(
        src8,
        r"in $\mathcal{O}(1)$ head/tail index arithmetic ($\mathcal{O}(L) \to \mathcal{O}(1)$, $0$ stage shifts/cycle);",
        r"in $\mathcal{O}(1)$/issue index arithmetic ($\mathcal{O}(L)$/tick $\to \mathcal{O}(1)$/issue, $0$ shifts/cycle);",
        "mgpu8[o1_c]",
    )
    src8 = replace_exact(
        src8,
        r"Enables $\mathcal{O}(1)$ next-event jumps across synchronized CTA barrier waits",
        r"Enables $\mathcal{O}(1)$/stall next-event jumps across CTA barrier waits",
        "mgpu8[o1_d]",
    )
    compile_thesis_walkthrough_tikz(
        src8,
        "v5_appx_gpu_sm_mechanisms_walk",
        alias_stem="v5_appx_sm_mechanisms_walk",
    )

    # M-GPU-9: fig_v2_9_cross_sm_lookahead_and_fences.tikz
    src9 = (THESIS_GPU_FIG_DIR / "fig_v2_9_cross_sm_lookahead_and_fences.tikz").read_text(encoding="utf-8")
    src9 = replace_exact(
        src9,
        r"\begin{tikzpicture}[x=1cm, y=1cm, font=\figFont\footnotesize]",
        "\\newcommand{\\sCardFont}{\\figFont\\fontsize{5.40pt}{6.45pt}\\selectfont}\n"
        "\\newcommand{\\sHdrFont}{\\figFont\\fontsize{7.7pt}{8.8pt}\\bfseries\\selectfont}\n"
        "\\begin{tikzpicture}[x=1cm, y=1.34cm, font=\\sCardFont]",
        "mgpu9[init]",
    )
    src9 = src9.replace(r"\figFont\footnotesize\bfseries", r"\sHdrFont")
    src9 = src9.replace(r"\figFont\tiny\bfseries", r"\sCardFont\bfseries")
    src9 = src9.replace(r"\figFont\tiny", r"\sCardFont")
    src9 = src9.replace(r"Eq.~\ref{eq:dram-gd1}", r"Eq.\ 5.3")
    src9 = replace_exact(
        src9,
        r"Transfer step $\Delta_{\mathrm{ser}} = \lceil S_{\mathrm{bytes}} f_{\mathrm{Hz}} / R_{\mathrm{dram}} \rceil$ ($1{,}008\text{ GB/s}$ GDDR6 on SM86; $1{,}792\text{ GB/s}$ GDDR7 on SM120)",
        r"$\Delta_{\mathrm{ser}} = \lceil S_{\mathrm{bytes}} f_{\mathrm{Hz}} / R_{\mathrm{dram}} \rceil$ ($1{,}008\text{ GB/s}$ GDDR6 SM86; $1{,}792\text{ GB/s}$ GDDR7 SM120)",
        "mgpu9[dram_step]",
    )
    compile_thesis_walkthrough_tikz(
        src9,
        "v5_appx_gpu_cross_sm_invariants",
        alias_stem="v5_appx_cross_sm_invariants",
    )


def main() -> None:
    configure_mpl()
    print("=== [1/4] Building TikZ Hygiene & Extended Limitations Plates ===")
    build_tikz_hygiene_and_limits()
    print("=== [2/4] Building M-GPU-6 (128B/32B MRCs + Envelope + 5-Stage Trajectory) ===")
    build_mgpu6_hotl_line_sec_traj()
    print("=== [3/4] Building M-GPU-7 (Per-Workload Boxplots + 7-Subsystem Heatmap) ===")
    build_mgpu7_suite_boxplots_heatmap()
    print("=== [4/4] Building M-GPU-8 & M-GPU-9 (Thesis Fig. 5.4 & Fig. 5.6 Walkthroughs) ===")
    build_mgpu8_and_mgpu9_thesis_walkthroughs()
    print("\nAll Part I GPUsim V5 archive plates built cleanly with Type3=0 and 0 warnings!")


if __name__ == "__main__":
    main()
