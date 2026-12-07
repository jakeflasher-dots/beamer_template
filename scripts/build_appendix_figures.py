#!/usr/bin/env python3
"""
Master builder for all 28 vector Matplotlib figures (A-01 .. A-28)
in presentation/final_defense/figures/appendix/.

Run via:
  uv run --with matplotlib --with numpy python3 scripts/build_appendix_figures.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent / "appendix"
FIG_DIR = Path(__file__).resolve().parents[1] / "figures" / "appendix"

GENERATORS = [
    "gen_figs_a01_a09.py",
    "gen_figs_a10_a14.py",
    "gen_figs_a15_a20.py",
    "gen_figs_a21_a28.py",
]


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for gen_name in GENERATORS:
        script_path = SCRIPTS_DIR / gen_name
        if not script_path.exists():
            raise FileNotFoundError(f"Missing figure generator: {script_path}")
        print(f"=== Running {gen_name} ===")
        subprocess.run([sys.executable, str(script_path)], check=True)

    pdfs = sorted(FIG_DIR.glob("fig_app_a*.pdf"))
    print(f"\nVerified {len(pdfs)} Appendix vector PDF figures in {FIG_DIR}.")
    if len(pdfs) < 28:
        raise RuntimeError(f"Expected at least 28 Appendix PDF figures, found {len(pdfs)}!")


if __name__ == "__main__":
    main()
