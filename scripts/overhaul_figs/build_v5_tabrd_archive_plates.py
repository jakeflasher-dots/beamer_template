#!/usr/bin/env python3
"""
Standalone Reproducible Builder for V5 Tab-RD & Front-Overview Archive Plates.

Strict Swarm Isolation Contract:
  - Reads upstream sources READ-ONLY from `../tabrd_opening` and `figures/v2_svg/v4_tabrd_mot_full.svg`.
  - NEVER modifies `../tabrd_opening/*` or `figures/v2_svg/*` or `figures/v2_pdf/v4_*`.
  - Emits ONLY:
      1. `figures/v2_pdf/v5_appx_mainline1.pdf`         (M-TRD-02: Ch. 5/3/4 + IP BOUNDARY)
      2. `figures/v2_pdf/v5_appx_roadmap.pdf`           (M-TRD-03: Ch. 5/3/4 + O(1)/acc + 21 tok)
      3. `figures/v2_pdf/v5_appx_tabrd_setconflict.pdf` (M-TRD-05: 19 Tokens + worked Set 1 eviction)
      4. `figures/v2_pdf/v5_appx_tabrd_mot_full.pdf`    (M-TRD-09: unmasked mot_full w/ IP Boundary)
  - Renders 150-DPI verification PNGs to `/tmp/v5_tabrd_qa_png/` and enforces:
      * 1 page per PDF
      * 0 Type-3 fonts (`pdffonts`)
      * 0 LaTeX Overfull box warnings
      * 0 banned / stale chapter / ASCII arrow tokens (`pdftotext`)
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

FINAL_ROOT = Path(__file__).resolve().parents[2]
TABRD_OPEN = FINAL_ROOT.parent / "tabrd_opening"
SVG_DIR = FINAL_ROOT / "figures" / "v2_svg"
OUT_PDF_DIR = FINAL_ROOT / "figures" / "v2_pdf"
PNG_OUT_DIR = Path("/tmp/v5_tabrd_qa_png")

BANNED_ARCHIVE_TOKENS = [
    "712 MB",
    "71 MB",
    "77.1%",
    "+77%",
    "0.319",
    "firewall",
    "privacy-safe",
    "PART I · CH. 3",
    "PART II · CH. 4",
    "PART III · CH. 5",
    "CH. 3: GPUsim",
    "CH. 4: Tab-RD",
    "CH. 5: VitaBeta",
    "Stack Walk (Ch. 4)",
    "Pruning (Ch. 5)",
    "Next: Part I (Ch. 3)",
    "20 Tokens",
    "28 tok",
    "22 tok",
    ">46-row",
    "3-Kernel",
    "Nginx",
    "Redis",
    "RocksDB",
    "LonestarGPU",
    "PARSEC",
    "32-Window",
    "Committee Question",
    "->",
    "<-",
    "<=>",
    "=>",
]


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


def verify_pdf_and_render_png(pdf_path: Path) -> Path:
    PNG_OUT_DIR.mkdir(parents=True, exist_ok=True)

    info_out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    m = re.search(r"^Pages:\s+(\d+)", info_out, flags=re.MULTILINE)
    if not m or int(m.group(1)) != 1:
        raise RuntimeError(f"Expected exactly 1 page in {pdf_path.name}, got:\n{info_out}")

    fonts_out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
    type3_lines = [ln for ln in fonts_out.splitlines()[2:] if "Type 3" in ln]
    if type3_lines:
        raise RuntimeError(f"Type-3 font detected in {pdf_path.name}:\n{fonts_out}")

    txt_norm = " ".join(subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True).split())
    hits = [tok for tok in BANNED_ARCHIVE_TOKENS if tok.lower() in txt_norm.lower()]
    if hits:
        raise RuntimeError(f"Banned/stale token(s) {hits} detected in {pdf_path.name}!")

    png_prefix = PNG_OUT_DIR / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    png_path = PNG_OUT_DIR / f"{pdf_path.stem}.png"
    print(f"  [OK] {pdf_path.name} ({pdf_path.stat().st_size / 1024:.1f} KB) -> {png_path} (Type3=0, 0 banned tokens)")
    return png_path


def compile_tabrd_tikz(tikz_src: str, out_stem: str) -> Path:
    tikz_dir = TABRD_OPEN / "scripts" / "tikz"
    orig_fig_dir = TABRD_OPEN / "figures"
    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f"v5_{out_stem}_") as tmpdir:
        tmp = Path(tmpdir)
        body_file = f"{out_stem}_body.tikz"
        (tmp / body_file).write_text(tikz_src, encoding="utf-8")
        (tmp / f"{out_stem}.tex").write_text(
            "\\documentclass[tikz,border=0pt]{standalone}\n"
            f"\\input{{{tikz_dir.as_posix()}/opening_styles.tex}}\n"
            "\\begin{document}\n"
            f"\\input{{{body_file}}}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )

        env = os.environ.copy()
        env["TEXINPUTS"] = ":".join(
            [
                tmp.as_posix(),
                tikz_dir.as_posix(),
                TABRD_OPEN.as_posix(),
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
            raise RuntimeError(f"pdflatex failed on {out_stem}:\n{res.stdout[-2500:]}")

        log_txt = (tmp / f"{out_stem}.log").read_text(encoding="utf-8", errors="ignore")
        overfull = [ln for ln in log_txt.splitlines() if "Overfull" in ln]
        if overfull:
            raise RuntimeError(f"Overfull box in {out_stem}:\n" + "\n".join(overfull))

        out_pdf = OUT_PDF_DIR / f"{out_stem}.pdf"
        shutil.copy2(tmp / f"{out_stem}.pdf", out_pdf)

    verify_pdf_and_render_png(out_pdf)
    return out_pdf


def find_mpl_python() -> str:
    candidates = [
        sys.executable,
        "/home/jakeshea/quant_strats/.venv/bin/python",
        "/home/jakeshea/5090_branch_1016/.venv/bin/python",
        "/home/jakeshea/GPU_simulator_rebase/.venv/bin/python",
    ]
    for cand in candidates:
        if Path(cand).is_file():
            res = subprocess.run(
                [cand, "-c", "import numpy, matplotlib"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if res.returncode == 0:
                return cand
    return sys.executable


def build_mainline1() -> Path:
    """M-TRD-02: Rebuild fig_front_mainline1.pdf -> v5_appx_mainline1.pdf."""
    src = (TABRD_OPEN / "scripts" / "build_front_figures.py").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="v5_mainline1_") as tmpdir:
        tmp = Path(tmpdir)
        src = replace_exact(
            src,
            'OUT_DIR = "/home/jakeshea/5090_branch_1016/presentation/tabrd_opening/figures"',
            f'OUT_DIR = "{tmp.as_posix()}"',
            "mainline1:OUT_DIR",
        )
        src = replace_exact(src, '"PART I · CH. 3"', '"PART I · CH. 5"', "mainline1:ch5")
        src = replace_exact(src, '"PART II · CH. 4"', '"PART II · CH. 3"', "mainline1:ch3")
        src = replace_exact(src, '"PART III · CH. 5"', '"PART III · CH. 4"', "mainline1:ch4")
        src = replace_exact(
            src,
            'draw_rbox(ax, fw_x - 5.9, 63.0, 11.8, 3.4, fc=CRIMSON, ec="none", r=0.7, zorder=5)\n'
            '    ax.text(fw_x, 64.7, "IP FIREWALL"',
            'draw_rbox(ax, fw_x - 6.4, 63.0, 12.8, 3.4, fc=CRIMSON, ec="none", r=0.7, zorder=5)\n'
            '    ax.text(fw_x, 64.7, "IP BOUNDARY"',
            "mainline1:ip_boundary",
        )
        src = replace_regex(
            src,
            r"ax\.plot\(\[1\.8, 50\.6\], \[23\.8, 23\.8\], color=BORDER, lw=0\.55\).*?(?=\n    # -+\n    # COLUMN 2)",
            'ax.plot([1.8, 50.6], [23.8, 23.8], color=BORDER, lw=0.55)\n'
            '    ax.text(26.2, 20.6, "1 Shared Tag + 4\\u00d732B Sectors (128B)",\n'
            '            ha="center", va="center", fontsize=5.00, fontweight="bold", color=NAVY)\n\n'
            '    tag_x, tag_y, sec_h = 2.0, 9.6, 8.2\n'
            '    draw_rbox(ax, tag_x, tag_y, 7.6, sec_h, fc=NAVY, ec=INK, lw=0.6, r=0.6, zorder=3)\n'
            '    ax.text(tag_x + 3.8, tag_y + 5.4, "Shared", ha="center", va="center",\n'
            '            fontsize=4.55, fontweight="bold", color="#FFFFFF", zorder=4)\n'
            '    ax.text(tag_x + 3.8, tag_y + 2.5, "Tag", ha="center", va="center",\n'
            '            fontsize=4.65, fontweight="bold", color="#FDE68A", zorder=4)\n\n'
            '    sectors = [\n'
            '        ("S0: 32B", "Valid [1]", PALE_TEAL, TEAL, DARK_TEAL),\n'
            '        ("S1: 32B", "Empty [0]", SOFT_SLATE, MUTED, MUTED),\n'
            '        ("S2: 32B", "Valid [1]", PALE_TEAL, TEAL, DARK_TEAL),\n'
            '        ("S3: 32B", "Empty [0]", SOFT_SLATE, MUTED, MUTED),\n'
            '    ]\n'
            '    for si, (sname, sstate, sfc, sec, stxt) in enumerate(sectors):\n'
            '        sx = tag_x + 8.60 + si * 10.10\n'
            '        draw_rbox(ax, sx, tag_y, 9.70, sec_h, fc=sfc, ec=sec, lw=0.6, r=0.5, zorder=3)\n'
            '        ax.text(sx + 4.85, tag_y + 5.4, sname, ha="center", va="center",\n'
            '                fontsize=4.55, fontweight="bold", color=INK, zorder=4)\n'
            '        ax.text(sx + 4.85, tag_y + 2.5, sstate, ha="center", va="center",\n'
            '                fontsize=4.25, fontweight="bold", color=stxt, zorder=4)\n',
            "mainline1:sectored_tag",
        )
        src = replace_exact(
            src,
            'if __name__ == "__main__":\n    build_academic_simulator_trends()\n    build_mainline1()\n    build_mainline2()',
            'if __name__ == "__main__":\n    build_mainline1_step(3)',
            "mainline1:entrypoint",
        )
        tmp_py = tmp / "gen_mainline1.py"
        tmp_py.write_text(src, encoding="utf-8")
        subprocess.run([find_mpl_python(), str(tmp_py)], check=True, stdout=subprocess.DEVNULL)

        OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
        out_pdf = OUT_PDF_DIR / "v5_appx_mainline1.pdf"
        shutil.copy2(tmp / "fig_front_mainline1.pdf", out_pdf)

    verify_pdf_and_render_png(out_pdf)
    return out_pdf


def build_roadmap() -> Path:
    """M-TRD-03: Rebuild fig_open_roadmap.pdf -> v5_appx_roadmap.pdf."""
    src = (TABRD_OPEN / "scripts" / "tikz" / "fig_open_roadmap.tikz").read_text(encoding="utf-8")
    replacements = [
        (r"{PART I $\cdot$ CH.\ 3: \texttt{GPUsim}};", r"{PART I $\cdot$ CH.\ 5: \texttt{GPUsim}};"),
        (r"{PART II $\cdot$ CH.\ 4: \texttt{Tab-RD}};", r"{PART II $\cdot$ CH.\ 3: \texttt{Tab-RD}};"),
        (r"{PART III $\cdot$ CH.\ 5: \texttt{VitaBeta}};", r"{PART III $\cdot$ CH.\ 4: \texttt{VitaBeta}};"),
        (r"{\texttt{Tab-RD} + Stack Walk (Ch.\ 4)};", r"{\texttt{Tab-RD} + Stack Walk (Ch.\ 3)};"),
        (r"{\texttt{VitaBeta} Pruning (Ch.\ 5)};", r"{\texttt{VitaBeta} Pruning (Ch.\ 4)};"),
        (r"{5-int state $\mathcal{O}(1)$};", r"{5-int $\mathcal{O}(1)$/\text{acc}};"),
        (r"{$\mathcal{O}(1)$ Sectored MRC};", r"{$\mathcal{O}(1)$/\text{acc} MRC};"),
        (r"{Drops \texttt{IC} ($\sim 20\%$ faster); $\mathrm{RD} \le 64$};", r"{21 tok ($-28\text{m}$); $\mathrm{RD} \le 64$};"),
        (r"{$\blacktriangleright$ Next: Part I (Ch.\ 3)};", r"{$\blacktriangleright$ Next: Part I (Ch.\ 5)};"),
    ]
    for idx, (old, new) in enumerate(replacements, 1):
        src = replace_exact(src, old, new, f"roadmap:{idx}")
    return compile_tabrd_tikz(src, "v5_appx_roadmap")


def build_tabrd_setconflict() -> Path:
    """M-TRD-05: Rebuild fig_open_06.pdf -> v5_appx_tabrd_setconflict.pdf (19 Tokens + Set 1 eviction)."""
    src = (TABRD_OPEN / "scripts" / "tikz" / "fig_open_06.tikz").read_text(encoding="utf-8")
    src = replace_exact(
        src,
        r"\texttt{Tab-Base} (20 Tokens) \& 2-Way Set Conflict",
        r"\texttt{Tab-Base} (19 Tokens) \& 2-Way Set Conflict",
        "setconflict:title",
    )
    src = replace_exact(
        src,
        "% 20-Token 4-Field Row: [Op(1) | Addr(11) | Size(2) | PC(4)] (x = 14.4 .. 61.2)\n"
        "\\fill[micssoftblue, draw=hkustnavy, line width=0.72pt, rounded corners=1.0pt]\n"
        "  (14.4, 61.6) rectangle (61.2, 67.6);\n"
        "\\foreach \\sx in {21.8, 40.6, 49.8} {\n"
        "  \\draw[hkustnavy!60, line width=0.48pt] (\\sx, 61.6) -- (\\sx, 67.6);\n"
        "}\n"
        "\\node[font=\\fNoteB, text=hkustnavy]   at (18.1, 64.6) {\\texttt{Op}};\n"
        "\\node[font=\\fNoteB, text=micscrimson] at (31.2, 64.6) {\\texttt{Address}\\,(11)};\n"
        "\\node[font=\\fNoteB, text=hkustnavy]   at (45.2, 64.6) {\\texttt{Size}\\,(2)};\n"
        "\\node[font=\\fNoteB, text=hkustnavy]   at (55.5, 64.6) {\\texttt{PC}\\,(4)};",
        "% 19-Token Row: [BOS | Op(1) | Addr(11) | Sz(1) | PC(4) | EOS] (x = 14.0 .. 61.6)\n"
        "\\fill[micssoftblue, draw=hkustnavy, line width=0.72pt, rounded corners=1.0pt]\n"
        "  (14.0, 61.6) rectangle (61.6, 67.6);\n"
        "\\foreach \\sx in {20.2, 27.0, 42.4, 49.0, 55.4} {\n"
        "  \\draw[hkustnavy!60, line width=0.45pt] (\\sx, 61.6) -- (\\sx, 67.6);\n"
        "}\n"
        "\\node[font=\\fTinyB, text=micsgray]    at (17.1, 64.6) {\\texttt{BOS}};\n"
        "\\node[font=\\fTinyB, text=hkustnavy]   at (23.6, 64.6) {\\texttt{Op(1)}};\n"
        "\\node[font=\\fTinyB, text=micscrimson] at (34.7, 64.6) {\\texttt{Addr(11)}};\n"
        "\\node[font=\\fTinyB, text=hkustnavy]   at (45.7, 64.6) {\\texttt{Sz(1)}};\n"
        "\\node[font=\\fTinyB, text=hkustnavy]   at (52.2, 64.6) {\\texttt{PC(4)}};\n"
        "\\node[font=\\fTinyB, text=micsgray]    at (58.5, 64.6) {\\texttt{EOS}};",
        "setconflict:19tok_row",
    )
    src = replace_exact(
        src,
        "\\draw[buswarm] (61.2, 64.6) -- (utick.west);",
        "\\draw[buswarm] (61.6, 64.6) -- (utick.west);",
        "setconflict:arrow",
    )
    return compile_tabrd_tikz(src, "v5_appx_tabrd_setconflict")


def build_tabrd_mot_full() -> Path:
    """M-TRD-09: Rebuild v4_tabrd_mot_full.svg -> v5_appx_tabrd_mot_full.pdf ('IP Firewall' -> 'IP Boundary')."""
    svg_src = (SVG_DIR / "v4_tabrd_mot_full.svg").read_text(encoding="utf-8")
    svg_src = replace_exact(
        svg_src,
        "Proprietary Client-to-Architect IP Firewall: Why Memory Synthesis Is Needed",
        "Proprietary Client-to-Architect IP Boundary: Why Memory Synthesis Is Needed",
        "mot_full:ip_boundary",
    )
    if "firewall" in svg_src.lower():
        raise RuntimeError("Residual 'firewall' string found in patched mot_full SVG!")

    OUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
    out_pdf = OUT_PDF_DIR / "v5_appx_tabrd_mot_full.pdf"
    with tempfile.TemporaryDirectory(prefix="v5_mot_full_") as tmpdir:
        tmp_svg = Path(tmpdir) / "v5_appx_tabrd_mot_full.svg"
        tmp_svg.write_text(svg_src, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(out_pdf), str(tmp_svg)], check=True)

    verify_pdf_and_render_png(out_pdf)
    return out_pdf


def verify_clean_existing_archive_plates() -> None:
    """Read-only hygiene verification on the 11 clean-as-is archive plates in #137 Part A."""
    clean_existing = [
        TABRD_OPEN / "figures" / "fig_academic_simulator_trends.pdf",
        TABRD_OPEN / "figures" / "fig_open_00.pdf",
        TABRD_OPEN / "figures" / "fig_open_07.pdf",
        TABRD_OPEN / "figures" / "fig_open_20.pdf",
        TABRD_OPEN / "figures" / "fig_open_results_2x2.pdf",
        OUT_PDF_DIR / "v4_tabrd_stat_full.pdf",
        OUT_PDF_DIR / "v4_tabrd_table_full.pdf",
        OUT_PDF_DIR / "v4_tabrd_timing_full.pdf",
        OUT_PDF_DIR / "v4_tabrd_rawic_full.pdf",
        OUT_PDF_DIR / "v4_tabrd_reloc_full.pdf",
        OUT_PDF_DIR / "v4_tabrd_wstack_full.pdf",
    ]
    for pdf in clean_existing:
        if not pdf.exists():
            raise FileNotFoundError(f"Missing clean-as-is archive plate: {pdf}")
        fonts_out = subprocess.check_output(["pdffonts", str(pdf)], text=True)
        if any("Type 3" in ln for ln in fonts_out.splitlines()[2:]):
            raise RuntimeError(f"Type-3 font found in {pdf}")
        txt = " ".join(subprocess.check_output(["pdftotext", str(pdf), "-"], text=True).split())
        hits = [tok for tok in BANNED_ARCHIVE_TOKENS if tok.lower() in txt.lower()]
        if hits:
            raise RuntimeError(f"Banned token(s) {hits} in existing plate {pdf}")
    print(f"  [OK] Verified all {len(clean_existing)} clean-as-is archive plates (Type3=0, 0 banned tokens).")


def main() -> None:
    print("Building V5 Tab-RD & Front-Overview Archive Plates...")
    build_mainline1()
    build_roadmap()
    build_tabrd_setconflict()
    build_tabrd_mot_full()
    verify_clean_existing_archive_plates()
    print("All V5 Tab-RD & Front-Overview archive plates built and verified.")


if __name__ == "__main__":
    main()
