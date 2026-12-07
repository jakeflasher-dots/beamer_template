"""Shared Matplotlib publication styling for Final Defense Appendix figures (A-01 .. A-28)."""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

OUT_FIG_DIR = Path("/home/jakeshea/5090_branch_1016/presentation/final_defense/figures/appendix")

# Harmonized HKUST / MICS Academic Palette
NAVY = "#003366"
DEEP_NAVY = "#0B1F3A"
TEAL = "#0D8A72"
ORANGE = "#D95F0E"
BRIGHT_ORANGE = "#F58025"
BLUE = "#0284C7"
CRIMSON = "#DC2626"
PURPLE = "#6366F1"
SLATE = "#475569"
MUTED = "#64748B"
LIGHT_BG = "#F8FAFC"
SOFT_SLATE = "#F1F5F9"
SOFT_TEAL = "#F0FDFA"
SOFT_WARN = "#FFF7ED"
SOFT_RED = "#FEF2F2"
SOFT_BLUE = "#EFF6FF"
BORDER = "#CBD5E1"
INK = "#0F172A"


def apply_style() -> None:
    OUT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    mpl.rcParams.update(
        {
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "font.size": 9.2,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "axes.labelweight": "bold",
            "xtick.labelsize": 8.8,
            "ytick.labelsize": 8.8,
            "legend.fontsize": 8.2,
            "axes.edgecolor": "#94A3B8",
            "axes.linewidth": 0.75,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": SLATE,
            "ytick.color": SLATE,
            "grid.color": "#CBD5E1",
            "grid.linewidth": 0.55,
            "grid.alpha": 0.55,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
        }
    )


def clean_ax(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis in ("x", "y", "both"):
        ax.grid(True, axis=grid_axis, linestyle="--", alpha=0.45, zorder=0)
    ax.set_axisbelow(True)


def save_pdf(fig: plt.Figure, filename: str) -> Path:
    out_path = OUT_FIG_DIR / filename
    fig.savefig(out_path, format="pdf", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"Saved {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")
    return out_path
