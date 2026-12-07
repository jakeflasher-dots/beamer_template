#!/usr/bin/env python3
"""Zero-formula visual upgrades (v2_upg_*) outside HOTL p44..p57.

Replaces the 6 worst remaining equation/text-wall slide sequences across
GPUsim (p28..29), Tab-RD (p78..79), and VitaBeta (p111..118):
  1. upg_gpu_ne_step{1,2}       (p28..29, replaces cl_ch5_08_step1..2)
  2. upg_tabrd_rc2_step{1,2}    (p78..79, replaces cl_open_08_step1..2)
  3. upg_vb_neural_step{1,2}    (p111..112, replaces cl_vb_15_step1..2)
  4. upg_vb_tautstring          (p113, standalone, replaces fig_vb_ch4_16)
  5. upg_vb_stage3_step{1,2}    (p114..115, replaces cl_vb_17_step1..2)
  6. upg_vb_stage4_step{1,2,3}  (p116..118, replaces cl_vb_18_step1..3)

Strict Universal Progressive Transition Law:
  - Future panels (j > s): 100% BLANK WHITE (omitted completely)
  - Past panels (j < s): faded via #FFFFFF veil at fill-opacity=0.68 (~0.32 contrast)
  - Active panels (j == s) & standalone slides: 100% full contrast, 0.0 px jitter
"""
from __future__ import annotations

import ast
import html
import math
import random
import re
import struct
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG_DIR = ROOT / "figures" / "v2_svg"
PDF_DIR = ROOT / "figures" / "v2_pdf"
PNG_DIR = ROOT / "figures" / "v2_png"
for _d in (SVG_DIR, PDF_DIR, PNG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

NPZ_PATH = (
    ROOT.parent
    / "vitabeta_opening"
    / "papers"
    / "sota_sources_and_decks"
    / "miner2_vitabeta_real_data_bundle.npz"
)

W, H = 1588, 782
FONT = "Liberation Sans, Arial, sans-serif"
MIN_FONT = 22
WORD_FONT = 24
FADE_OP = 0.68

# Harmonized hkustgz-mics.sty palette (zero off-palette violet)
NAVY = "#003366"
BLUE = "#0284C7"
TEAL = "#0D8A72"
DTEAL = "#065F46"
ORANGE = "#D95F0E"
DORANGE = "#9A3412"
AMBER = "#D97706"
CRIMSON = "#DC2626"
DRED = "#991B1B"
SLATE = "#334155"
INK = "#0F172A"
MUTED = "#64748B"
BORDER = "#CBD5E1"
CARD = "#F8FAFC"
CARD_EDGE = "#E2E8F0"
SOFT_BLUE = "#EFF6FF"
PALE_BLUE = "#DBEAFE"
SOFT_TEAL = "#ECFDF5"
PALE_TEAL = "#D1FAE5"
SOFT_AMBER = "#FFF7ED"
PALE_AMBER = "#FEF3C7"
SOFT_RED = "#FEF2F2"
PALE_RED = "#FEE2E2"
GREY = "#E2E8F0"
GREY2 = "#F1F5F9"
WHITE = "#FFFFFF"

ARROW_COLORS = (NAVY, BLUE, TEAL, DTEAL, ORANGE, DORANGE, AMBER, CRIMSON, DRED, SLATE, MUTED)
WARNINGS: list[str] = []


# --------------------------------------------------------- TrueType width table
def _load_ttf_widths(ttf_path: str) -> tuple[int, dict[int, int], int]:
    data = Path(ttf_path).read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    tables: dict[str, tuple[int, int]] = {}
    for i in range(num_tables):
        off = 12 + i * 16
        tag = data[off : off + 4].decode("ascii", errors="ignore")
        t_off, t_len = struct.unpack(">II", data[off + 8 : off + 16])
        tables[tag] = (t_off, t_len)
    head_off, _ = tables["head"]
    upem = struct.unpack(">H", data[head_off + 18 : head_off + 20])[0]
    hhea_off, _ = tables["hhea"]
    num_hmetrics = struct.unpack(">H", data[hhea_off + 34 : head_off if False else hhea_off + 36])[0]
    maxp_off, _ = tables["maxp"]
    num_glyphs = struct.unpack(">H", data[maxp_off + 4 : maxp_off + 6])[0]
    hmtx_off, _ = tables["hmtx"]
    adv: list[int] = []
    for g in range(num_hmetrics):
        aw = struct.unpack(">H", data[hmtx_off + 4 * g : hmtx_off + 4 * g + 2])[0]
        adv.append(aw)
    last_aw = adv[-1] if adv else upem // 2
    while len(adv) < num_glyphs:
        adv.append(last_aw)
    cmap_off, _ = tables["cmap"]
    num_sub = struct.unpack(">H", data[cmap_off + 2 : cmap_off + 4])[0]
    sub_off = 0
    for i in range(num_sub):
        pid, eid, soff = struct.unpack(">HHI", data[cmap_off + 4 + 8 * i : cmap_off + 12 + 8 * i])
        if (pid, eid) in ((3, 1), (0, 3), (3, 10)):
            fmt = struct.unpack(">H", data[cmap_off + soff : cmap_off + soff + 2])[0]
            if fmt == 4:
                sub_off = cmap_off + soff
                break
    cmap: dict[int, int] = {}
    if sub_off:
        seg_cnt = struct.unpack(">H", data[sub_off + 6 : sub_off + 8])[0] // 2
        end_pos = sub_off + 14
        start_pos = end_pos + 2 + 2 * seg_cnt
        delta_pos = start_pos + 2 * seg_cnt
        range_pos = delta_pos + 2 * seg_cnt
        for s in range(seg_cnt):
            ec = struct.unpack(">H", data[end_pos + 2 * s : end_pos + 2 * s + 2])[0]
            sc = struct.unpack(">H", data[start_pos + 2 * s : start_pos + 2 * s + 2])[0]
            idelta = struct.unpack(">h", data[delta_pos + 2 * s : delta_pos + 2 * s + 2])[0]
            iro = struct.unpack(">H", data[range_pos + 2 * s : range_pos + 2 * s + 2])[0]
            if sc == 0xFFFF:
                break
            for cp in range(sc, ec + 1):
                if iro == 0:
                    gid = (cp + idelta) & 0xFFFF
                else:
                    idx_off = range_pos + 2 * s + iro + 2 * (cp - sc)
                    gid = struct.unpack(">H", data[idx_off : idx_off + 2])[0]
                    if gid != 0:
                        gid = (gid + idelta) & 0xFFFF
                if gid < len(adv):
                    cmap[cp] = adv[gid]
    return upem, cmap, int(upem * 0.56)


try:
    _TTF = {
        False: _load_ttf_widths("/usr/share/fonts/liberation/LiberationSans-Regular.ttf"),
        True: _load_ttf_widths("/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
    }
except Exception:
    _TTF = {}


def tw(s: str, size: float, bold: bool = False) -> float:
    if not s:
        return 0.0
    if not _TTF:
        return len(s) * size * (0.59 if bold else 0.54)
    upem, cmap, fallback = _TTF[bold]
    total = sum(cmap.get(ord(ch), fallback) for ch in s)
    return total * size / upem * 1.02


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# ------------------------------------------------------------------ SVG helpers
def svg_open() -> str:
    defs = []
    for c in ARROW_COLORS:
        cid = c[1:]
        defs.append(
            f'<marker id="ah{cid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="7.0" markerHeight="7.0" orient="auto-start-reverse">'
            f'<path d="M0,0.8 L9.5,5 L0,9.2 z" fill="{c}"/></marker>'
        )
    defs.append(
        f'<pattern id="maskHatch" width="12" height="12" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)">'
        f'<rect width="12" height="12" fill="{PALE_AMBER}"/>'
        f'<line x1="0" y1="0" x2="0" y2="12" stroke="{AMBER}" stroke-width="2.6" stroke-opacity="0.35"/>'
        f'</pattern>'
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="158.8mm" height="78.2mm" '
        f'viewBox="0 0 {W} {H}">'
        f'<defs>{"".join(defs)}</defs>'
        f'<rect width="{W}" height="{H}" fill="{WHITE}"/>'
    )


def rect(x, y, w, h, fill="none", stroke=SLATE, sw=2.0, rx=8, dash=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke and stroke != "none" and sw > 0 else ' stroke="none"'
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}"{fo}{st}{a}{o}/>'
    )


def veil(x, y, w, h, rx=12):
    """Strict past-panel fade veil (#FFFFFF @ fill-opacity=0.68)."""
    return rect(x - 3, y - 3, w + 6, h + 6, fill=WHITE, stroke="none", sw=0, rx=rx, fop=FADE_OP)


def text(x, y, s, size=24, fill=INK, bold=False, anchor="middle", italic=False, rot=None):
    if size < MIN_FONT or (size < WORD_FONT and re.search(r"[A-Za-z]{3,}", s)):
        WARNINGS.append(f"font {size}px too small: {s}")
    for bad in ("!", "\u2014", "->"):
        if bad in s:
            WARNINGS.append(f"banned glyph in: {s}")
    if "splice" in s.lower():
        WARNINGS.append(f"banned word 'splice' in: {s}")
    wt = ' font-weight="bold"' if bold else ""
    it = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (
        f'<text xml:space="preserve" x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" '
        f'font-size="{size}"{wt}{it} fill="{fill}" text-anchor="{anchor}"{tr}>{esc(s)}</text>'
    )


def ctext(cx, cy, s, size=24, fill=INK, bold=False, **kw):
    return text(cx, cy + 0.35 * size, s, size=size, fill=fill, bold=bold, **kw)


def line(x1, y1, x2, y2, color=SLATE, sw=2.6, dash=None, head=None, op=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{a}{m}{o}/>'
    )


def path(d, color=SLATE, sw=2.6, fill="none", dash=None, head=None, op=None, fop=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    m = ""
    if head in ("end", "both"):
        m += f' marker-end="url(#ah{color[1:]})"'
    if head in ("start", "both"):
        m += f' marker-start="url(#ah{color[1:]})"'
    st = f' stroke="{color}" stroke-width="{sw}"' if color != "none" and sw > 0 else ' stroke="none"'
    return f'<path d="{d}" fill="{fill}"{fo}{st} stroke-linejoin="round" stroke-linecap="round"{a}{m}{o}/>'


def poly(pts, fill, stroke=SLATE, sw=2.0, fop=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fo = f' fill-opacity="{fop}"' if fop is not None else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" and sw > 0 else ' stroke="none"'
    return f'<polygon points="{p}" fill="{fill}"{fo}{st} stroke-linejoin="round"/>'


def circle(cx, cy, r, fill=TEAL, stroke=WHITE, sw=2.0):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def badge(cx, cy, r, label, fill=NAVY, tc=WHITE, size=22):
    return circle(cx, cy, r, fill=fill, stroke="none", sw=0) + ctext(cx, cy, label, size=size, fill=tc, bold=True)


def box(
    x,
    y,
    w,
    h,
    label="",
    fill=WHITE,
    stroke=SLATE,
    size=24,
    tc=INK,
    bold=True,
    rx=8,
    sw=2.2,
    sub=None,
    subsize=24,
    subc=None,
    dash=None,
):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx, dash=dash)]
    lines = label.split("\n") if label else []
    lh = size * 1.16
    sub_h = subsize * 1.18 if sub else 0.0
    tot = len(lines) * lh + sub_h
    cy = y + h / 2 - tot / 2 + lh / 2
    for ln in lines:
        if tw(ln, size, bold) > w - 10:
            WARNINGS.append(f"overflow box w={w:.0f}: '{ln}' ({tw(ln, size, bold):.0f}px)")
        out.append(ctext(x + w / 2, cy, ln, size=size, fill=tc, bold=bold))
        cy += lh
    if sub:
        cy = cy - lh / 2 + sub_h / 2 + 2
        if tw(sub, subsize, False) > w - 10:
            WARNINGS.append(f"overflow sub w={w:.0f}: '{sub}' ({tw(sub, subsize, False):.0f}px)")
        out.append(ctext(x + w / 2, cy, sub, size=subsize, fill=subc or SLATE, bold=False))
    return "".join(out)


def hdr_band(x, y, w, title, fill=SOFT_BLUE, tc=NAVY, accent=NAVY, size=26):
    if tw(title, size, True) > w - 16:
        WARNINGS.append(f"overflow hdr w={w:.0f}: '{title}' ({tw(title, size, True):.0f}px)")
    return (
        rect(x, y, w, 48, fill=fill, stroke="none", sw=0, rx=10)
        + line(x + 4, y + 48, x + w - 4, y + 48, color=accent, sw=3.0)
        + ctext(x + w / 2, y + 24, title, size=size, fill=tc, bold=True)
    )


def emit(stem: str, body: str) -> None:
    svg_path = SVG_DIR / f"upg_{stem}.svg"
    pdf_path = PDF_DIR / f"v2_upg_{stem}.pdf"
    png_prefix = PNG_DIR / f"v2_upg_{stem}"
    svg_path.write_text(svg_open() + body + "</svg>\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    subprocess.run(
        ["pdftoppm", "-png", "-r", "150", "-singlefile", str(pdf_path), str(png_prefix)],
        check=True,
    )
    fonts = subprocess.run(["pdffonts", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    type3 = sum(1 for ln in fonts.splitlines()[2:] if "Type 3" in ln)
    if type3 != 0:
        raise RuntimeError(f"Type 3 font detected in {pdf_path.name}")
    print(f"Built {pdf_path.name} (Type3={type3})")


# --------------------------------------------------------- Empirical data loaders
def _read_npz_array(zf: zipfile.ZipFile, key: str) -> list[float]:
    raw = zf.read(key)
    assert raw[:6] == b"\x93NUMPY"
    ver = raw[6]
    if ver == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    hdr = ast.literal_eval(raw[off : off + hlen].decode("latin1").strip())
    payload = raw[off + hlen :]
    fmt = {"<f8": "d", "<f4": "f", "<i8": "q", "<i4": "i"}[hdr["descr"]]
    n = len(payload) // struct.calcsize(fmt)
    return [float(v) for v in struct.unpack(f"<{n}{fmt}", payload)]


def load_bfs8_empirical():
    with zipfile.ZipFile(NPZ_PATH) as zf:
        x_m = _read_npz_array(zf, "bfs8_grid290_inst_m.npy")
        y = _read_npz_array(zf, "bfs8_grid290_imp_pts.npy")
        l2_idx = [int(v) for v in _read_npz_array(zf, "bfs8_grid290_cps_l2_idx.npy")]
        ar_m = _read_npz_array(zf, "bfs8_sawtooth_paper_cps_m.npy")
    x0 = x_m[0]
    x_k = [(v - x0) * 1000.0 for v in x_m]
    ar_k = [(v - x0) * 1000.0 for v in ar_m]
    return x_k, y, l2_idx, ar_k


def fit_ar1_segment(ys: list[float]) -> tuple[list[float], float]:
    """Exact 2x2 OLS AR(1) fit y_t = c + phi * y_{t-1} on a segment."""
    n = len(ys) - 1
    if n <= 2:
        mu = sum(ys) / max(len(ys), 1)
        return [mu] * len(ys), sum((v - mu) ** 2 for v in ys)
    sx = sum(ys[:-1])
    sy = sum(ys[1:])
    sxx = sum(v * v for v in ys[:-1])
    sxy = sum(a * b for a, b in zip(ys[:-1], ys[1:]))
    det = n * sxx - sx * sx
    if abs(det) < 1e-12:
        c, phi = sy / n, 0.0
    else:
        c = (sy * sxx - sx * sxy) / det
        phi = (n * sxy - sx * sy) / det
    pred = [ys[0]] + [c + phi * v for v in ys[:-1]]
    rss = sum((a - b) ** 2 for a, b in zip(ys[1:], pred[1:]))
    return pred, rss


def exact_pelt_ar1_candidate_counts(ys: list[float], pen: float) -> list[int]:
    """Exact Killick et al. (2012) PELT active candidate count |R_t| with O(1) prefix sums."""
    m = len(ys)
    p1 = [0.0] * m
    py = [0.0] * m
    px = [0.0] * m
    pyy = [0.0] * m
    pxx = [0.0] * m
    pxy = [0.0] * m
    for t in range(1, m):
        yv, xv = ys[t], ys[t - 1]
        p1[t] = p1[t - 1] + 1.0
        py[t] = py[t - 1] + yv
        px[t] = px[t - 1] + xv
        pyy[t] = pyy[t - 1] + yv * yv
        pxx[t] = pxx[t - 1] + xv * xv
        pxy[t] = pxy[t - 1] + xv * yv

    def seg_cost(u: int, v: int) -> float:
        length = v - u
        if length <= 3:
            sub = ys[u:v]
            mu = sum(sub) / max(len(sub), 1)
            return sum((z - mu) ** 2 for z in sub)
        a, b = u, v - 1
        cnt = p1[b] - p1[a]
        sy = py[b] - py[a]
        sx = px[b] - px[a]
        syy = pyy[b] - pyy[a]
        sxx = pxx[b] - pxx[a]
        sxy = pxy[b] - pxy[a]
        det = cnt * sxx - sx * sx
        if det <= 1e-12:
            return max(0.0, syy - sy * sy / cnt)
        c = (sy * sxx - sx * sxy) / det
        phi = (cnt * sxy - sx * sy) / det
        rss = (
            syy
            - 2.0 * c * sy
            - 2.0 * phi * sxy
            + cnt * c * c
            + 2.0 * c * phi * sx
            + phi * phi * sxx
        )
        return max(0.0, rss)

    F = [0.0] * (m + 1)
    F[0] = -pen
    R = [0]
    counts = [1]
    min_seg = 4
    for v in range(1, m + 1):
        elig = [u for u in R if v - u >= min_seg]
        if not elig:
            F[v] = seg_cost(0, v)
            counts.append(len(R))
            R.append(v)
            continue
        best = min(F[u] + seg_cost(u, v) + pen for u in elig)
        F[v] = best
        counts.append(len(R))
        new_R = []
        for u in R:
            if v - u < min_seg or F[u] + seg_cost(u, v) <= F[v] + 1e-9:
                new_R.append(u)
        new_R.append(v)
        R = new_R
    return counts[1:]


def exact_tv1d_condat(y: list[float], lam: float) -> list[float]:
    """Practical O(n) Condat (2013) 1D Total-Variation solver (exact KKT optimum, O(n^2) worst-case)."""
    n = len(y)
    x = [0.0] * n
    k = k0 = km = kp = 0
    vmin = y[0] - lam
    vmax = y[0] + lam
    umin = lam
    umax = -lam
    while True:
        if k == n - 1:
            if umin < 0.0:
                for i in range(k0, km + 1):
                    x[i] = vmin
                k = k0 = km = kp = km + 1
                vmin = y[k] - lam
                vmax = y[k] + lam
                umin = lam
                umax = -lam
            elif umax > 0.0:
                for i in range(k0, kp + 1):
                    x[i] = vmax
                k = k0 = km = kp = kp + 1
                vmin = y[k] - lam
                vmax = y[k] + lam
                umin = lam
                umax = -lam
            else:
                val = vmin + umin / (k - k0 + 1)
                for i in range(k0, n):
                    x[i] = val
                break
        if k == n - 1:
            x[n - 1] = vmin + umin
            break
        k += 1
        yk = y[k]
        if yk + umin < vmin - lam:
            for i in range(k0, km + 1):
                x[i] = vmin
            k = k0 = km = kp = km + 1
            vmin = y[k]
            vmax = y[k] + 2.0 * lam
            umin = lam
            umax = -lam
        elif yk + umax > vmax + lam:
            for i in range(k0, kp + 1):
                x[i] = vmax
            k = k0 = km = kp = kp + 1
            vmin = y[k] - 2.0 * lam
            vmax = y[k]
            umin = lam
            umax = -lam
        else:
            umin += yk - vmin
            umax += yk - vmax
            if umin >= lam:
                vmin += (umin - lam) / (k - k0 + 1)
                umin = lam
                km = k
            if umax <= -lam:
                vmax += (umax + lam) / (k - k0 + 1)
                umax = -lam
                kp = k
    cum = sum(yi - xi for yi, xi in zip(y, x))
    assert abs(cum) < 1e-7
    return x


# ==============================================================================
# SEQUENCE 1: GPUsim Next-Event Engine (p28..p29) -> v2_upg_gpu_ne_step{1,2}.pdf
# ==============================================================================
def _gpu_ne_top() -> str:
    o: list[str] = []
    # --- Panel (a) Top-Left (x=18..904, y=14..382) ---
    o.append(rect(18, 14, 886, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 14, 886, "(a) 128-Bit GPU Instruction & 23-Bit Compiler Prefix", SOFT_BLUE, NAVY, NAVY))

    # Bit indices above bar (generous spacing, zero collision)
    o.append(text(38, 88, "[127]", 22, NAVY, True, "start"))
    o.append(text(286, 88, "23b Compiler Hints", 24, NAVY, True, "middle"))
    o.append(text(534, 88, "[105]", 22, NAVY, True, "end"))
    o.append(text(552, 88, "[104]", 22, DTEAL, True, "start"))
    o.append(text(726, 88, "105b Payload", 24, DTEAL, True, "middle"))
    o.append(text(884, 88, "[0]", 22, DTEAL, True, "end"))

    # Segmented 128-bit instruction bar (y=98..150)
    chips = [
        (38, 122, "Wait 6b", SOFT_RED, CRIMSON),
        (160, 114, "Stall 4b", SOFT_TEAL, TEAL),
        (274, 134, "Set B0..5", SOFT_AMBER, ORANGE),
        (408, 128, "Reuse 4b", PALE_AMBER, AMBER),
        (536, 348, "Opcode + Registers", SOFT_TEAL, DTEAL),
    ]
    for cx, cw, lbl, bg, st in chips:
        o.append(box(cx, 98, cw, 52, lbl, fill=bg, stroke=st, size=24, tc=INK, rx=5, sw=2.2))

    # 4 clean example rows (Huerta MICRO'25 style)
    o.append(text(112, 180, "Opcode", 24, SLATE, True))
    o.append(text(294, 180, "Wait Mask", 24, SLATE, True))
    o.append(text(452, 180, "Stall", 24, SLATE, True))
    o.append(text(606, 180, "Barrier / RFC", 24, SLATE, True))
    o.append(text(797, 180, "Role", 24, SLATE, True))

    rows = [
        ("LDGSTS", "None", "+2 cyc", "Set B0", "DRAM load", SOFT_AMBER, ORANGE),
        ("IADD3", "Wait B1", "+2 cyc", "None", "Addr math", SOFT_BLUE, BLUE),
        ("DEPBAR", "Wait B0 = 0", "+4 cyc", "Clear B0", "Wait L1 fill", SOFT_RED, CRIMSON),
        ("HMMA", "Wait B2 = 0", "+8 cyc", "Reuse RFC", "Tensor MMA", SOFT_TEAL, TEAL),
    ]
    for idx, (op, wt, st_c, bar, role, rbg, rst) in enumerate(rows):
        ry = 192 + idx * 45
        o.append(box(38, ry, 148, 39, op, fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=5, sw=2.0))
        wt_bg = SOFT_RED if "Wait" in wt else GREY2
        wt_st = CRIMSON if "Wait" in wt else BORDER
        o.append(box(194, ry, 200, 39, wt, fill=wt_bg, stroke=wt_st, size=24, tc=INK, rx=5, sw=1.8))
        o.append(box(402, ry, 100, 39, st_c, fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=5, sw=1.8))
        b_bg = rbg if bar != "None" else GREY2
        b_st = rst if bar != "None" else BORDER
        o.append(box(510, ry, 192, 39, bar, fill=b_bg, stroke=b_st, size=24, tc=INK, rx=5, sw=1.8))
        o.append(box(710, ry, 174, 39, role, fill=WHITE, stroke=BORDER, size=24, tc=SLATE, bold=False, rx=5, sw=1.6))

    # --- Panel (b) Top-Right (x=922..1570, y=14..382) ---
    o.append(rect(922, 14, 648, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(922, 14, 648, "(b) Hardware MAX Gate & Clock Jump", SOFT_TEAL, DTEAL, TEAL))

    timers = [
        ("Stall", SOFT_TEAL, TEAL),
        ("Pipe", SOFT_BLUE, BLUE),
        ("SMEM", PALE_TEAL, DTEAL),
        ("Queue", PALE_AMBER, AMBER),
        ("Sync", SOFT_BLUE, NAVY),
        ("B0..5", SOFT_RED, CRIMSON),
    ]
    for i, (tlbl, tbg, tst) in enumerate(timers):
        tx = 938 + i * 104
        o.append(box(tx, 78, 96, 52, tlbl, fill=tbg, stroke=tst, size=24, tc=INK, rx=6, sw=2.2))
        o.append(line(tx + 48, 130, tx + 48, 158, color=tst, sw=2.6, head="end"))

    o.append(
        box(
            938,
            160,
            616,
            52,
            "MAX Gate: Warp Ready Cycle (Latest of 6)",
            fill=SOFT_BLUE,
            stroke=NAVY,
            size=25,
            tc=NAVY,
            rx=8,
            sw=2.5,
        )
    )
    o.append(line(1246, 212, 1246, 236, color=NAVY, sw=2.8, head="end"))

    o.append(
        box(
            1036,
            238,
            420,
            46,
            "Any Warp Ready Now?",
            fill=PALE_AMBER,
            stroke=AMBER,
            size=25,
            tc=INK,
            rx=8,
            sw=2.4,
        )
    )
    o.append(path("M1110,284 L1086,308", color=TEAL, sw=2.8, head="end"))
    o.append(text(1056, 302, "Yes (20%)", 24, DTEAL, True, "end"))
    o.append(path("M1382,284 L1406,308", color=ORANGE, sw=2.8, head="end"))
    o.append(text(1436, 302, "No (80%)", 24, DORANGE, True, "start"))

    o.append(
        box(
            938,
            310,
            296,
            62,
            "Issue Ready Warp",
            sub="Clock + 1 cycle",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=24,
            tc=DTEAL,
            subc=INK,
            rx=8,
            sw=2.4,
        )
    )
    o.append(
        box(
            1258,
            310,
            296,
            62,
            "O(1) Stall Jump",
            sub="Earliest wakeup",
            fill=SOFT_BLUE,
            stroke=NAVY,
            size=24,
            subsize=24,
            tc=NAVY,
            subc=INK,
            rx=8,
            sw=2.4,
        )
    )
    return "".join(o)


def _gpu_ne_bottom() -> str:
    o: list[str] = []
    # --- Panel (c) Bottom-Left (x=18..904, y=400..768) ---
    o.append(rect(18, 400, 886, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 400, 886, "(c) Six Readiness Timers Inside One SM", SOFT_BLUE, NAVY, NAVY))

    o.append(rect(36, 460, 628, 218, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(rect(36, 460, 628, 36, fill=NAVY, stroke="none", rx=8))
    o.append(ctext(350, 478, "Sub-Core 0 (SMSP 0: 12 Warps)", size=24, fill=WHITE, bold=True))

    o.append(
        box(
            50,
            502,
            294,
            58,
            "1. Compiler Stall",
            sub="0..15 cycles",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=24,
            tc=DTEAL,
            rx=6,
        )
    )
    o.append(
        box(
            356,
            502,
            294,
            58,
            "2. Scoreboard B0..5",
            sub="Pending misses",
            fill=SOFT_RED,
            stroke=CRIMSON,
            size=24,
            subsize=24,
            tc=DRED,
            rx=6,
        )
    )
    o.append(
        box(
            50,
            568,
            294,
            58,
            "3. Math Pipe Gap",
            sub="ALU & Tensor",
            fill=SOFT_BLUE,
            stroke=BLUE,
            size=24,
            subsize=24,
            tc=NAVY,
            rx=6,
        )
    )
    o.append(
        box(
            356,
            568,
            294,
            58,
            "4. Mem Queue",
            sub="4-slot FIFO",
            fill=PALE_AMBER,
            stroke=AMBER,
            size=24,
            subsize=24,
            tc=DORANGE,
            rx=6,
        )
    )
    o.append(box(50, 634, 600, 36, "64 KiB Regs + 4-Slot Reuse Cache", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=INK, rx=5))

    o.append(rect(680, 460, 206, 218, fill=WHITE, stroke=NAVY, sw=2.2, rx=10))
    o.append(rect(680, 460, 206, 36, fill=NAVY, stroke="none", rx=8))
    o.append(ctext(783, 478, "SMSP 1..3", size=24, fill=WHITE, bold=True))
    o.append(ctext(783, 548, "Same Timers", size=24, fill=NAVY, bold=True))
    o.append(ctext(783, 584, "1 .. 4", size=24, fill=SLATE, bold=True))
    o.append(ctext(783, 624, "36 Warps", size=24, fill=MUTED, bold=False))

    o.append(line(350, 678, 350, 702, color=ORANGE, sw=2.8, head="end"))
    o.append(line(783, 678, 783, 702, color=ORANGE, sw=2.8, head="end"))
    o.append(text(566, 696, "4-to-1 Arbiter", 24, DORANGE, True))

    o.append(box(36, 704, 492, 52, "5. Shared L1 & 32-Bank SMEM", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=8, sw=2.4))
    o.append(box(542, 704, 344, 52, "6. CTA Barrier & TMA", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=8, sw=2.4))

    # --- Panel (d) Bottom-Right (x=922..1570, y=400..768) ---
    o.append(rect(922, 400, 648, 368, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(922, 400, 648, "(d) Fixed Stamp vs. 4-Sector Countdown", SOFT_TEAL, DTEAL, TEAL))

    o.append(rect(938, 462, 616, 114, fill=SOFT_TEAL, stroke=TEAL, sw=2.2, rx=10))
    o.append(text(956, 492, "Fixed-Latency ALU / Scratchpad:", 24, DTEAL, True, "start"))
    o.append(box(954, 508, 172, 54, "Issue @ t", fill=WHITE, stroke=TEAL, size=24, tc=INK, rx=6))
    o.append(line(1128, 535, 1158, 535, color=TEAL, sw=2.8, head="end"))
    o.append(box(1162, 508, 172, 54, "+4c / +16c", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6))
    o.append(line(1336, 535, 1366, 535, color=TEAL, sw=2.8, head="end"))
    o.append(box(1370, 508, 168, 54, "Stamp Done", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=6))

    o.append(rect(938, 588, 616, 168, fill=SOFT_AMBER, stroke=ORANGE, sw=2.2, rx=10))
    o.append(text(956, 618, "Variable L1 Miss (4 Missed 32B Sectors):", 24, DORANGE, True, "start"))

    tickets = [
        ("Miss", "B0 = 4", SOFT_RED, CRIMSON),
        ("S0 Fill", "B0 = 3", SOFT_RED, CRIMSON),
        ("S1 Fill", "B0 = 2", PALE_AMBER, AMBER),
        ("S2 Fill", "B0 = 1", PALE_AMBER, AMBER),
        ("S3 Fill", "0 Wake", PALE_TEAL, TEAL),
    ]
    for idx, (top_l, bot_l, sbg, sst) in enumerate(tickets):
        sx = 950 + idx * 121
        o.append(
            box(
                sx,
                634,
                108,
                106,
                top_l,
                sub=bot_l,
                fill=sbg,
                stroke=sst,
                size=24,
                subsize=24,
                tc=INK,
                subc=DTEAL if idx == 4 else DRED,
                rx=7,
                sw=2.3,
            )
        )
        if idx < 4:
            o.append(line(sx + 109, 687, sx + 120, 687, color=ORANGE, sw=2.6, head="end"))
    return "".join(o)


def build_seq1_gpu_ne() -> None:
    top = _gpu_ne_top()
    bot = _gpu_ne_bottom()
    emit("gpu_ne_step1", top)
    emit("gpu_ne_step2", top + veil(18, 14, 1552, 368) + bot)


# ==============================================================================
# SEQUENCE 2: Tab-RD Root Cause 2 (p78..p79) -> v2_upg_tabrd_rc2_step{1,2}.pdf
# ==============================================================================
def _tabrd_rc2_left() -> str:
    o: list[str] = []
    o.append(rect(18, 14, 752, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 14, 752, "(a) 4-Digit Prefix Tree & Equal Digit Loss", SOFT_BLUE, NAVY, NAVY))

    o.append(text(66, 96, "1000s", 24, SLATE, True))
    o.append(text(206, 96, "100s Fork", 24, CRIMSON, True))
    o.append(text(350, 96, "10s", 24, SLATE, True))
    o.append(text(418, 96, "1s", 24, SLATE, True))
    o.append(text(606, 96, "Hardware Cache", 24, NAVY, True))
    o.append(line(34, 108, 754, 108, color=BORDER, sw=2))

    # Root [3]
    o.append(box(38, 224, 58, 64, "3", fill=SOFT_BLUE, stroke=NAVY, size=26, tc=NAVY, rx=7, sw=2.4))
    o.append(circle(112, 256, 5, fill=NAVY, stroke="none", sw=0))
    o.append(line(96, 256, 112, 256, color=NAVY, sw=2.8))

    branches = [
        (156, "6", 0.62, ".62", TEAL, SOFT_TEAL, "3,672 (Block 57)", "Warm HIT"),
        (256, "7", 0.21, ".21", ORANGE, SOFT_AMBER, "3,772 (Block 58)", "+1 Line MISS"),
        (356, "8", 0.17, ".17", CRIMSON, SOFT_RED, "3,872 (Block 60)", "FALSE MISS"),
    ]
    for cy, dgt, prob, plbl, col, bg, r1, r2 in branches:
        o.append(path(f"M112,256 L112,{cy} L134,{cy}", color=col, sw=2.8, head="end"))
        o.append(box(136, cy - 30, 54, 60, dgt, fill=bg, stroke=col, size=26, tc=col, rx=7, sw=2.4))
        # Clean probability bar (x=198..264) + separate numeric label (x=270..312, zero overlap!)
        o.append(rect(198, cy - 16, 66, 32, fill=WHITE, stroke=BORDER, sw=1.8, rx=4))
        o.append(rect(198, cy - 16, 66 * prob, 32, fill=col, stroke="none", sw=0, rx=4))
        o.append(ctext(289, cy, plbl, size=22, fill=INK, bold=True))
        o.append(line(312, cy, 326, cy, color=col, sw=2.4, head="end"))
        o.append(box(328, cy - 28, 46, 56, "7", fill=bg, stroke=col, size=24, tc=INK, rx=6, sw=2.0))
        o.append(line(374, cy, 392, cy, color=col, sw=2.4, head="end"))
        o.append(box(394, cy - 28, 46, 56, "2", fill=bg, stroke=col, size=24, tc=INK, rx=6, sw=2.0))
        o.append(line(440, cy, 458, cy, color=col, sw=2.4, head="end"))
        o.append(
            box(
                460,
                cy - 36,
                292,
                72,
                r1,
                sub=r2,
                fill=bg,
                stroke=col,
                size=24,
                subsize=24,
                tc=col,
                subc=INK,
                rx=8,
                sw=2.3,
            )
        )

    o.append(line(34, 418, 754, 418, color=BORDER, sw=2))
    o.append(text(104, 450, "Candidate", 24, SLATE, True))
    o.append(text(314, 450, "GPT-2 Digit Penalty", 24, NAVY, True))
    o.append(text(602, 450, "Cache Outcome", 24, CRIMSON, True))
    o.append(line(34, 464, 754, 464, color=BORDER, sw=2))

    comp = [
        ("3,700", "(+28B)", 3, "3/4 Digits", AMBER, "Block 57 HIT", SOFT_TEAL, TEAL, DTEAL),
        ("3,772", "(+100B)", 1, "1/4 Digit", BLUE, "Block 58 MISS", SOFT_AMBER, ORANGE, DORANGE),
        ("3,872", "(+200B)", 1, "1/4 Digit", BLUE, "Block 60 FALSE MISS", PALE_RED, CRIMSON, DRED),
    ]
    for i, (addr, shift, nwrong, dlbl, dcol, out_lbl, obg, ost, otc) in enumerate(comp):
        ry = 484 + i * 90
        o.append(text(40, ry + 26, addr, 24, otc, True, "start"))
        o.append(text(40, ry + 56, shift, 22, SLATE, False, "start"))
        o.append(rect(176, ry + 8, 266, 56, fill=WHITE, stroke=BORDER, sw=2.0, rx=6))
        for slot in range(4):
            sc = dcol if slot < nwrong else GREY2
            o.append(rect(184 + slot * 27, ry + 18, 21, 36, fill=sc, stroke=SLATE if slot < nwrong else BORDER, sw=1.4, rx=3))
        o.append(ctext(368, ry + 36, dlbl, size=24, fill=NAVY, bold=True))
        o.append(box(456, ry + 8, 296, 56, out_lbl, fill=obg, stroke=ost, size=24, tc=otc, rx=7, sw=2.3))
    return "".join(o)


def _tabrd_rc2_right() -> str:
    o: list[str] = []
    o.append(rect(790, 14, 780, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(790, 14, 780, "(b) Hardware Step Wall vs. Flat Digit Loss", SOFT_RED, DRED, CRIMSON))

    px0, px1 = 904.0, 1544.0
    py0, py1 = 660.0, 164.0  # y=0 at 660, y=1 at 164

    def ax_x(a: float) -> float:
        return px0 + (a - 3648.0) / 256.0 * (px1 - px0)

    def ax_y(v: float) -> float:
        return py0 - v * (py0 - py1)

    bands = [
        (3648, "Block 57", "Warm", SOFT_TEAL, DTEAL),
        (3712, "Block 58", "Cold", GREY2, SLATE),
        (3776, "Block 59", "Cold", SOFT_RED, CRIMSON),
        (3840, "Block 60", "Cold", PALE_RED, DRED),
    ]
    for b_start, b_name, b_sub, b_fill, b_tc in bands:
        bx = ax_x(b_start)
        o.append(rect(bx, 94, 160, 566, fill=b_fill, stroke="none", sw=0, rx=0, fop=0.72))
        o.append(text(bx + 80, 122, b_name, 24, b_tc, True))
        o.append(text(bx + 80, 150, b_sub, 24, SLATE, False))
        if b_start > 3648:
            o.append(line(bx, 94, bx, py0, color=BORDER, sw=2.0, dash="7,6"))

    o.append(line(px0, 94, px0, py0, color=SLATE, sw=2.8))
    o.append(line(px0, py0, px1, py0, color=SLATE, sw=2.8))

    for yv, ylbl in ((0.0, "0"), (0.25, "1/4"), (0.75, "3/4"), (1.0, "1")):
        yy = ax_y(yv)
        o.append(line(px0 - 10, yy, px0, yy, color=SLATE, sw=2.4))
        o.append(ctext(px0 - 28, yy, ylbl, size=23, fill=INK, bold=True))
    o.append(text(830, 392, "Cache Miss / Digit Penalty", 25, NAVY, True, rot=-90))

    for xv in (3648, 3712, 3776, 3840, 3904):
        xx = ax_x(xv)
        o.append(line(xx, py0, xx, py0 + 10, color=SLATE, sw=2.4))
        o.append(text(xx, py0 + 36, str(xv), 22, INK, True))
    o.append(text((px0 + px1) / 2, 740, "Predicted Byte Address (64B Cache Blocks)", 25, NAVY, True))

    # Hardware step curve
    xw = ax_x(3712)
    y_top = ax_y(1.0)
    y_bot = ax_y(0.0)
    o.append(path(f"M{px0:.1f},{y_bot:.1f} L{xw:.1f},{y_bot:.1f} L{xw:.1f},{y_top:.1f} L{px1:.1f},{y_top:.1f}", color=NAVY, sw=6.0))
    o.append(box(1096, 186, 430, 48, "Hardware Cache Miss Step (0 to 1)", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=7, sw=2.4))

    # Flat 1/4 digit penalty line
    y_q = ax_y(0.25)
    o.append(line(px0, y_q, px1, y_q, color=BLUE, sw=4.0, dash="12,8"))
    o.append(box(1110, 444, 356, 46, "1-Digit Loss = 1/4 (Flat)", fill=WHITE, stroke=BLUE, size=24, tc=BLUE, rx=7, sw=2.2))
    o.append(line(1310, 490, 1310, y_q - 6, color=BLUE, sw=2.4, head="end"))

    # 1) Carry-cliff 3700 (3/4 loss, still Hit) -> y=262..310
    x_cc = ax_x(3700)
    y_cc = ax_y(0.75)
    o.append(poly([(x_cc, y_cc - 11), (x_cc - 10, y_cc + 9), (x_cc + 10, y_cc + 9)], fill=TEAL, stroke=WHITE, sw=2.0))
    o.append(box(1096, 262, 412, 48, "3,700 (+28B: 3/4 Loss, Hit)", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=7, sw=2.2))
    o.append(line(1096, 286, x_cc + 13, y_cc, color=TEAL, sw=2.6, head="end"))

    # 2) 3682 (+10B: 1/4, Hit) -> y=346..394
    x_h1 = ax_x(3682)
    o.append(rect(x_h1 - 8, y_q - 8, 16, 16, fill=TEAL, stroke=WHITE, sw=2.0, rx=2))
    o.append(box(1096, 346, 356, 48, "3,682 (+10B: 1/4, Hit)", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=7, sw=2.0))
    o.append(line(1096, 370, x_h1 + 10, y_q - 10, color=TEAL, sw=2.4, head="end"))

    # 3) 3772 (+100B Miss) & 3872 (+200B Miss) staggered cleanly below y_q
    x_m1 = ax_x(3772)
    x_m2 = ax_x(3872)
    for xm in (x_m1, x_m2):
        o.append(poly([(xm, y_q - 11), (xm + 11, y_q), (xm, y_q + 11), (xm - 11, y_q)], fill=CRIMSON, stroke=WHITE, sw=2.0))

    o.append(box(1078, 558, 224, 44, "3,772 (Miss)", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=DRED, rx=7, sw=2.0))
    o.append(line(1204, 558, x_m1, y_q + 12, color=CRIMSON, sw=2.4, head="end"))

    o.append(box(1314, 558, 224, 44, "3,872 (Miss)", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=DRED, rx=7, sw=2.0))
    o.append(line(1450, 558, x_m2, y_q + 12, color=CRIMSON, sw=2.4, head="end"))

    # 4) Target 3672 (Hit) -> y=608..652
    x_tgt = ax_x(3672)
    o.append(circle(x_tgt, y_bot, 9, fill=TEAL, stroke=WHITE, sw=2.5))
    o.append(box(1078, 608, 294, 44, "Target 3,672 (Hit)", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=7, sw=2.0))
    o.append(line(1078, 634, x_tgt + 12, y_bot - 2, color=TEAL, sw=2.5, head="end"))
    return "".join(o)


def build_seq2_tabrd_rc2() -> None:
    left = _tabrd_rc2_left()
    right = _tabrd_rc2_right()
    emit("tabrd_rc2_step1", left)
    emit("tabrd_rc2_step2", left + veil(18, 14, 752, 754) + right)


# ==============================================================================
# SEQUENCE 3: VitaBeta Stage 2 Neural (p111..112) -> v2_upg_vb_neural_step{1,2}
# ==============================================================================
def _vb_neural_left() -> str:
    o: list[str] = []
    o.append(rect(18, 14, 804, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 14, 804, "(a) Masked Locality Grid & Frozen Router", SOFT_BLUE, NAVY, NAVY))

    o.append(rect(38, 78, 28, 28, fill=SOFT_BLUE, stroke=BLUE, sw=2.2, rx=4))
    o.append(text(76, 100, "Observed Feature", 24, INK, True, "start"))
    o.append(rect(322, 78, 28, 28, fill="url(#maskHatch)", stroke=AMBER, sw=2.2, rx=4))
    o.append(text(360, 100, "15% Masked [?] Slot", 24, DORANGE, True, "start"))

    # 5x5 CuTe Locality Feature Grid (matches Table 4.2: Blk = [16, 32, 8, 64, 1])
    gx, gy = 34, 150
    col_w = [56, 74, 62, 68, 74]
    hdrs = ["Op#", "PC", "Type", "Blk", "RD"]
    cx = gx
    for w_c, h_lbl in zip(col_w, hdrs):
        o.append(ctext(cx + w_c / 2, gy - 18, h_lbl, size=24, fill=NAVY, bold=True))
        cx += w_c

    grid_rows = [
        ("t1", [("?", True), ("Ld", False), ("?", True), ("\u221e", "red")]),
        ("t2", [("0x40", False), ("?", True), ("32", False), ("2", "teal")]),
        ("t3", [("?", True), ("Ld", False), ("8", False), ("3", "teal")]),
        ("t4", [("0x4C", False), ("St", False), ("?", True), ("4", "teal")]),
        ("t5", [("?", True), ("Ld", False), ("1", False), ("\u221e", "red")]),
    ]
    rh = 46
    for r_i, (rname, cells) in enumerate(grid_rows):
        ry = gy + r_i * rh
        o.append(box(gx, ry, col_w[0], rh, rname, fill=GREY2, stroke=SLATE, size=23, tc=NAVY, rx=0, sw=1.8))
        cx = gx + col_w[0]
        for c_i, (val, kind) in enumerate(cells):
            cw = col_w[c_i + 1]
            if kind is True:
                o.append(rect(cx, ry, cw, rh, fill="url(#maskHatch)", stroke=AMBER, sw=2.0, rx=0))
                o.append(ctext(cx + cw / 2, ry + rh / 2, "?", size=25, fill=DORANGE, bold=True))
            elif kind == "red":
                o.append(box(cx, ry, cw, rh, val, fill=SOFT_RED, stroke=CRIMSON, size=24, tc=CRIMSON, rx=0, sw=1.8))
            elif kind == "teal":
                o.append(box(cx, ry, cw, rh, val, fill=SOFT_TEAL, stroke=TEAL, size=23, tc=DTEAL, rx=0, sw=1.8))
            else:
                o.append(box(cx, ry, cw, rh, val, fill=SOFT_BLUE, stroke=BLUE, size=22, tc=INK, rx=0, sw=1.8))
            cx += cw

    # Clean horizontal divider separating input features from unmasked ROB commit batches
    o.append(line(34, 396, 398, 396, color=NAVY, sw=2.8, dash="8,5"))
    o.append(text(216, 426, "Batch G17..G19 Rate (Unmasked)", 24, DORANGE, True))
    o.append(box(34, 440, 108, 68, "G17", sub="-2.48", fill=SOFT_RED, stroke=CRIMSON, size=24, subsize=23, tc=DRED, subc=INK, rx=6, sw=2.0))
    o.append(box(148, 440, 108, 68, "G18", sub="+0.45", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=23, tc=DTEAL, subc=INK, rx=6, sw=2.0))
    o.append(box(262, 440, 136, 68, "G19 (\u00d73)", sub="-0.35", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=23, tc=DORANGE, subc=INK, rx=6, sw=2.2))

    # Arrow from grid into Hourglass Router
    o.append(line(372, 288, 412, 288, color=NAVY, sw=3.0, head="end"))

    # Right inside Panel (a): Hourglass Router Funnel
    o.append(rect(416, 126, 388, 382, fill=WHITE, stroke=BORDER, sw=2.2, rx=12))
    o.append(ctext(610, 156, "3-Layer ImputeFormer", size=25, fill=NAVY, bold=True))

    o.append(box(434, 180, 352, 52, "512-Inst Context Slice", fill=SOFT_BLUE, stroke=BLUE, size=24, tc=NAVY, rx=7, sw=2.2))
    for fx in (470, 540, 610, 680, 750):
        tx = 490 + (fx - 470) * (240 / 280)
        o.append(line(fx, 232, tx, 264, color=BLUE, sw=2.0))
    o.append(box(434, 264, 352, 50, "Linear-Cost Routers", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=7, sw=2.4))
    for fx in (470, 540, 610, 680, 750):
        sx = 490 + (fx - 470) * (240 / 280)
        o.append(line(sx, 314, fx, 344, color=TEAL, sw=2.0))
    o.append(
        box(
            434,
            344,
            352,
            66,
            "Cross-Feature Link",
            sub="Links RD = \u221e to Stall",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=24,
            tc=DTEAL,
            rx=7,
            sw=2.2,
        )
    )
    o.append(line(610, 410, 610, 434, color=TEAL, sw=2.6, head="end"))
    o.append(box(434, 436, 352, 54, "512 Speed Scores + Fill [?]", fill=PALE_TEAL, stroke=DTEAL, size=24, tc=INK, rx=7, sw=2.2))

    # Bottom One-Time Pre-Training -> Zero-Shot Strip
    o.append(rect(36, 532, 768, 218, fill=SOFT_TEAL, stroke=TEAL, sw=2.0, rx=12))
    o.append(ctext(420, 562, "Zero Per-Workload Retraining", size=25, fill=DTEAL, bold=True))
    o.append(
        box(
            52,
            586,
            344,
            144,
            "1. Pre-Train Once",
            sub="10B bfs-10 trace (frozen)",
            fill=WHITE,
            stroke=NAVY,
            size=25,
            subsize=24,
            tc=NAVY,
            rx=10,
            sw=2.4,
        )
    )
    o.append(line(400, 658, 444, 658, color=TEAL, sw=3.4, head="end"))
    o.append(
        box(
            448,
            586,
            340,
            144,
            "2. Direct Inference",
            sub="0.50 h GPU (0% mask)",
            fill=WHITE,
            stroke=TEAL,
            size=25,
            subsize=24,
            tc=DTEAL,
            rx=10,
            sw=2.4,
        )
    )
    return "".join(o)


def _vb_neural_right() -> str:
    o: list[str] = []
    o.append(rect(840, 14, 730, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(840, 14, 730, "(b) Splitting ROB Commit Batch G19", SOFT_TEAL, DTEAL, TEAL))

    # Top Chart with clean bottom clearance for -2.48 label
    px0, px1 = 948.0, 1542.0
    y_zero = 186.0
    scale_y = 68.0  # -2.48 -> y=354.6, text at 382, axis at 426 (zero collision)

    def sy(v: float) -> float:
        return y_zero - v * scale_y

    for gv, glbl in ((1.0, "+1"), (0.0, "0"), (-1.0, "-1"), (-2.0, "-2")):
        gy = sy(gv)
        o.append(line(px0, gy, px1, gy, color=SLATE if gv == 0 else BORDER, sw=2.4 if gv == 0 else 1.6, dash=None if gv == 0 else "6,6"))
        o.append(line(px0 - 8, gy, px0, gy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 26, gy, glbl, size=23, fill=INK, bold=True))

    o.append(line(px0, 96, px0, 426, color=SLATE, sw=2.6))
    o.append(line(px0, 426, px1, 426, color=SLATE, sw=2.6))
    o.append(text(880, 262, "Throughput Score", 25, NAVY, True, rot=-90))

    # Coarse amber ROB Batch G19 block across t3..t5 (-0.35)
    x_w19_0 = px0 + 2.08 * 114
    x_w19_1 = px0 + 5.08 * 114
    y_m19 = sy(-0.35)
    o.append(rect(x_w19_0, y_zero, x_w19_1 - x_w19_0, y_m19 - y_zero, fill=PALE_AMBER, stroke="none", rx=0, fop=0.65))
    o.append(line(x_w19_0, y_m19, x_w19_1, y_m19, color=ORANGE, sw=3.8, dash="10,6"))

    bars = [
        (0, -2.48, "-2.48", CRIMSON, "t1", "(G17)"),
        (1, +0.45, "+0.45", TEAL, "t2", "(G18)"),
        (2, +0.42, "+0.42", TEAL, "t3", "(G19)"),
        (3, +0.40, "+0.40", TEAL, "t4", "(G19)"),
        (4, -1.87, "-1.87", CRIMSON, "t5", "(G19)"),
    ]
    for idx, val, vlbl, bcol, tlbl, wlbl in bars:
        cx = px0 + 66 + idx * 114
        y_val = sy(val)
        by = min(y_zero, y_val)
        bh = abs(y_val - y_zero)
        if idx < 2:
            o.append(rect(cx - 32, by, 64, bh, fill=GREY, stroke=SLATE, sw=1.8, rx=3, dash="6,4"))
        o.append(rect(cx - 20, by, 40, bh, fill=bcol, stroke=INK, sw=2.0, rx=3))
        ly = y_val - 20 if val >= 0 else y_val + 24
        o.append(ctext(cx, ly, vlbl, size=22, fill=INK, bold=True))
        o.append(text(cx, 454, tlbl, 24, INK, True))
        o.append(text(cx, 480, wlbl, 22, SLATE, False))

    # Callout cleanly to the left of t5 bar (cx of t5 = 1470; bar left edge = 1450)
    o.append(box(1124, 256, 316, 48, "Batch G19 Mean = -0.35", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=7, sw=2.2))
    o.append(line(1282, 256, 1282, y_m19 + 4, color=ORANGE, sw=2.6, head="end"))

    # Bottom: 3 Visual Supervision Badges
    o.append(line(862, 504, 1548, 504, color=BORDER, sw=2.0))
    rules = [
        ("1", "Equal Batch Mean", "(+0.42 + 0.40 - 1.87) / 3 = -0.35", SOFT_TEAL, TEAL, DTEAL),
        ("2", "Fill [?] Masks", "Links RD = \u221e to DRAM stall", SOFT_BLUE, BLUE, NAVY),
        ("3", "Step Smoothness", "Keeps loops flat & cliffs sharp", SOFT_AMBER, ORANGE, DORANGE),
    ]
    for i, (num, rtitle, rsub, rbg, rst, rtc) in enumerate(rules):
        ry = 520 + i * 78
        o.append(rect(862, ry, 686, 66, fill=rbg, stroke=rst, sw=2.2, rx=9))
        o.append(badge(898, ry + 33, 20, num, fill=rst))
        o.append(text(932, ry + 29, rtitle, 24, rtc, True, "start"))
        o.append(text(932, ry + 55, rsub, 24, INK, False, "start"))
    return "".join(o)


def build_seq3_vb_neural() -> None:
    left = _vb_neural_left()
    right = _vb_neural_right()
    emit("vb_neural_step1", left)
    emit("vb_neural_step2", left + veil(18, 14, 804, 754) + right)


# ==============================================================================
# SEQUENCE 4: VitaBeta Stage 2 CPU-Only (p113) -> v2_upg_vb_tautstring.pdf
# ==============================================================================
def build_seq4_vb_tautstring() -> None:
    rng = random.Random(7)
    n = 150
    clean = [0.65] * 50 + [-1.45] * 50 + [0.45] * 50
    noisy = [c + rng.gauss(0.0, 0.32) for c in clean]
    tv_sol = exact_tv1d_condat(noisy, lam=2.4)
    padded = [noisy[0]] * 9 + noisy + [noisy[-1]] * 9
    l2_smooth = [sum(padded[i : i + 19]) / 19.0 for i in range(n)]

    mean_n = sum(noisy) / n
    cum_r = [0.0]
    cum_s = [0.0]
    for yn, xs in zip(noisy, tv_sol):
        cum_r.append(cum_r[-1] + (yn - mean_n))
        cum_s.append(cum_s[-1] + (xs - mean_n))
    tube_lam = 4.2

    o: list[str] = []
    # --- Left Panel (x=18..826, y=14..768) ---
    o.append(rect(18, 14, 808, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 14, 808, "(a) Convex Taut-String vs. Moving-Avg Blur", SOFT_BLUE, NAVY, NAVY))

    # Top mini-plot: Physical Barbero & Sra Taut-String Corridor (y=78..336)
    o.append(rect(36, 78, 772, 252, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(text(54, 108, "Physical Taut-String Tube (Cumulative ROB Walk):", 24, NAVY, True, "start"))

    tx0, tx1 = 80.0, 536.0
    ty0, ty1 = 308.0, 124.0
    cmin = min(v - tube_lam for v in cum_r)
    cmax = max(v + tube_lam for v in cum_r)

    def tx(i: int) -> float:
        return tx0 + i / n * (tx1 - tx0)

    def ty(v: float) -> float:
        return ty0 - (v - cmin) / (cmax - cmin) * (ty0 - ty1)

    upper_pts = [(tx(i), ty(cum_r[i] + (0 if i in (0, n) else tube_lam))) for i in range(n + 1)]
    lower_pts = [(tx(i), ty(cum_r[i] - (0 if i in (0, n) else tube_lam))) for i in range(n, -1, -1)]
    o.append(poly(upper_pts + lower_pts, fill=PALE_RED, stroke=CRIMSON, sw=1.4, fop=0.55))

    for bp in (50, 100):
        o.append(line(tx(bp), 122, tx(bp), 312, color=ORANGE, sw=2.2, dash="5,5"))

    s_d = "M" + " L".join(f"{tx(i):.1f},{ty(cum_s[i]):.1f}" for i in range(n + 1))
    o.append(path(s_d, color=TEAL, sw=4.6))
    o.append(circle(tx(50), ty(cum_s[50]), 7, fill=ORANGE, stroke=WHITE, sw=2.0))
    o.append(circle(tx(100), ty(cum_s[100]), 7, fill=ORANGE, stroke=WHITE, sw=2.0))

    o.append(box(546, 122, 248, 60, "Straight String", sub="= Flat Loop", fill=SOFT_TEAL, stroke=TEAL, size=24, subsize=24, tc=DTEAL, rx=7))
    o.append(box(546, 190, 248, 60, "Touches Wall", sub="= Exact Cliff", fill=SOFT_AMBER, stroke=ORANGE, size=24, subsize=24, tc=DORANGE, rx=7))
    o.append(box(546, 258, 248, 56, "Practical O(L) CPU", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=7))

    # Bottom plot: Z-score step waveform (y=346..752)
    o.append(rect(36, 346, 772, 406, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(line(52, 376, 88, 376, color=MUTED, sw=2.6))
    o.append(text(96, 384, "Noisy ROB", 24, SLATE, True, "start"))
    o.append(line(264, 376, 304, 376, color=CRIMSON, sw=3.6, dash="9,6"))
    o.append(text(312, 384, "Squared Smooth (Blurs)", 24, CRIMSON, True, "start"))
    o.append(line(608, 376, 646, 376, color=TEAL, sw=4.4))
    o.append(text(654, 384, "Taut-String", 24, DTEAL, True, "start"))

    px0, px1 = 114.0, 782.0
    py0, py1 = 682.0, 410.0

    def sx(i: float) -> float:
        return px0 + i / (n - 1) * (px1 - px0)

    def sy(v: float) -> float:
        return py0 - (v - (-2.4)) / 4.0 * (py0 - py1)

    for yv, ylbl in ((-2, "-2"), (-1, "-1"), (0, "0"), (1, "+1")):
        yy = sy(yv)
        o.append(line(px0, yy, px1, yy, color=BORDER, sw=1.5, dash="5,5"))
        o.append(line(px0 - 8, yy, px0, yy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 24, yy, ylbl, size=22, fill=INK, bold=True))

    o.append(line(px0, 404, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1, py0, color=SLATE, sw=2.6))
    o.append(text(62, 546, "Z-Score Rate", 24, NAVY, True, rot=-90))

    for bp in (50, 100):
        o.append(line(sx(bp), 404, sx(bp), py0, color=ORANGE, sw=2.6, dash="6,5"))

    n_pts = []
    for i, v in enumerate(noisy):
        n_pts.append(f"{sx(max(0, i-0.5)):.1f},{sy(v):.1f}")
        n_pts.append(f"{sx(min(n-1, i+0.5)):.1f},{sy(v):.1f}")
    o.append(path("M" + " L".join(n_pts), color="#94A3B8", sw=1.8))

    l2_d = "M" + " L".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(l2_smooth))
    o.append(path(l2_d, color=CRIMSON, sw=3.6, dash="10,7"))

    tv_pts = []
    for i, v in enumerate(tv_sol):
        tv_pts.append(f"{sx(max(0, i-0.5)):.1f},{sy(v):.1f}")
        tv_pts.append(f"{sx(min(n-1, i+0.5)):.1f},{sy(v):.1f}")
    o.append(path("M" + " L".join(tv_pts), color=TEAL, sw=4.6))

    for xv, xlbl in ((0, "0"), (50, "b1 = 50"), (100, "b2 = 100"), (149, "150")):
        xx = sx(xv)
        o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.2))
        o.append(text(xx, py0 + 32, xlbl, 22, INK, True))
    o.append(text((px0 + px1) / 2, 742, "ROB Commit Batches Along Slice", 24, NAVY, True))

    # --- Right Panel (x=844..1570, y=14..768) ---
    o.append(rect(844, 14, 726, 754, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(844, 14, 726, "(b) VitaBeta (Neural) vs. VitaBeta (CPU-Only)", SOFT_TEAL, DTEAL, TEAL))

    # Card 1: VitaBeta (Neural)
    o.append(rect(862, 74, 690, 180, fill=SOFT_TEAL, stroke=TEAL, sw=2.4, rx=10))
    o.append(text(880, 104, "VitaBeta (Neural): Splits Inside ROB", 25, DTEAL, True, "start"))
    o.append(box(880, 118, 196, 52, "12-D + ROB", fill=WHITE, stroke=TEAL, size=24, tc=INK, rx=7))
    o.append(line(1078, 144, 1106, 144, color=TEAL, sw=2.8, head="end"))
    o.append(box(1110, 118, 232, 52, "0.50h Router", fill=PALE_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=7))
    o.append(line(1344, 144, 1372, 144, color=TEAL, sw=2.8, head="end"))
    o.append(box(1376, 118, 158, 52, "N \u2265 2", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=7))
    o.append(box(880, 180, 654, 60, "3.70% \u00b1 1.8% SD (1.61% Lat, 4\u00d7 No-Pref)", fill=WHITE, stroke=TEAL, size=24, tc=DTEAL, rx=7, sw=2.0))

    # Card 2: VitaBeta (CPU-Only)
    o.append(rect(862, 266, 690, 180, fill=SOFT_BLUE, stroke=BLUE, sw=2.4, rx=10))
    o.append(text(880, 296, "VitaBeta (CPU-Only): 0 GPU, 0 Neural Net", 25, NAVY, True, "start"))
    o.append(box(880, 310, 206, 52, "ROB Rate Only", fill=WHITE, stroke=BLUE, size=24, tc=INK, rx=7))
    o.append(line(1088, 336, 1114, 336, color=BLUE, sw=2.8, head="end"))
    o.append(box(1118, 310, 214, 52, "0h GPU / 0 Net", fill=PALE_BLUE, stroke=BLUE, size=24, tc=NAVY, rx=7))
    o.append(line(1334, 336, 1360, 336, color=BLUE, sw=2.8, head="end"))
    o.append(box(1364, 310, 170, 52, "1D-TV", fill=WHITE, stroke=NAVY, size=24, tc=NAVY, rx=7))
    o.append(box(880, 372, 654, 60, "2.78% (4\u00d7 No-Pref) \u00b7 Physical ROB Locality", fill=WHITE, stroke=BLUE, size=24, tc=NAVY, rx=7, sw=2.0))

    # Bottom Stacked Wall-Clock Bars: Prep vs Total Time at N=1 & N=2 (@ 10x)
    o.append(rect(862, 456, 690, 298, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(text(880, 486, "Total DSE Time @ 10\u00d7 (Prep + 0.54h / Design):", 24, NAVY, True, "start"))

    # Legend swatches
    o.append(rect(878, 500, 20, 20, fill=PALE_BLUE, stroke=BLUE, sw=1.8, rx=3))
    o.append(text(904, 519, "Prof 3.54h", 24, INK, False, "start"))
    o.append(rect(1038, 500, 20, 20, fill=PALE_AMBER, stroke=AMBER, sw=1.8, rx=3))
    o.append(text(1064, 519, "GPU 0.50h", 24, INK, False, "start"))
    o.append(rect(1204, 500, 20, 20, fill=SOFT_AMBER, stroke=ORANGE, sw=1.8, rx=3))
    o.append(text(1230, 519, "CPU 0.88h", 24, INK, False, "start"))
    o.append(rect(1368, 500, 20, 20, fill=PALE_TEAL, stroke=TEAL, sw=1.8, rx=3))
    o.append(text(1394, 519, "Sim 0.54h", 24, DTEAL, True, "start"))

    bx0 = 1004.0
    kh = 20.5  # 10.00h = 205px -> ends at 1209
    # Row 1: Unpruned (N=1: 5.00h, N=2: 10.00h)
    o.append(text(876, 566, "Unpruned", 24, SLATE, True, "start"))
    o.append(box(bx0, 536, 5.00 * kh, 42, "5.0h", fill=GREY, stroke=SLATE, size=22, tc=INK, rx=4))
    o.append(box(bx0 + 5.00 * kh, 536, 5.00 * kh, 42, "+5.0h", fill=GREY2, stroke=SLATE, size=22, tc=SLATE, rx=4, dash="5,4"))
    o.append(text(bx0 + 10.00 * kh + 10, 566, "N=1: 5.00h \u00b7 N=2: 10.00h", 24, SLATE, True, "start"))

    # Row 2: CPU-Only = 4.42h Prep (3.54 + 0.88) + 2 x 0.54h = 4.96h (N=1) / 5.50h (N=2, 1.82x)
    o.append(text(876, 620, "CPU-Only", 24, NAVY, True, "start"))
    w_prof = 3.54 * kh
    w_cpu = 0.88 * kh
    w_sim = 0.54 * kh
    o.append(box(bx0, 590, w_prof, 42, "3.54h", fill=PALE_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=3))
    o.append(rect(bx0 + w_prof, 590, w_cpu, 42, fill=SOFT_AMBER, stroke=ORANGE, sw=2.0, rx=3))
    o.append(rect(bx0 + w_prof + w_cpu, 590, w_sim, 42, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    o.append(rect(bx0 + w_prof + w_cpu + w_sim, 590, w_sim, 42, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    o.append(text(bx0 + 5.50 * kh + 10, 620, "N=1: 4.96h \u00b7 N=2: 5.50h (1.82\u00d7)", 24, NAVY, True, "start"))

    # Row 3: Neural = 4.92h Prep (3.54 + 0.50 + 0.88) + 2 x 0.54h = 5.46h (N=1) / 6.00h (N=2, 1.67x)
    o.append(text(876, 674, "Neural", 24, DTEAL, True, "start"))
    w_gpu = 0.50 * kh
    o.append(box(bx0, 644, w_prof, 42, "3.54h", fill=PALE_BLUE, stroke=BLUE, size=22, tc=NAVY, rx=3))
    o.append(rect(bx0 + w_prof, 644, w_gpu, 42, fill=PALE_AMBER, stroke=AMBER, sw=2.0, rx=3))
    o.append(rect(bx0 + w_prof + w_gpu, 644, w_cpu, 42, fill=SOFT_AMBER, stroke=ORANGE, sw=2.0, rx=3))
    o.append(rect(bx0 + w_prof + w_gpu + w_cpu, 644, w_sim, 42, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    o.append(rect(bx0 + w_prof + w_gpu + w_cpu + w_sim, 644, w_sim, 42, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=3))
    o.append(text(bx0 + 6.00 * kh + 10, 674, "N=1: 5.46h \u00b7 N=2: 6.00h (1.67\u00d7)", 24, DTEAL, True, "start"))

    o.append(box(876, 700, 660, 42, "Prep: 4.42h (CPU-Only) \u00b7 4.92h (Neural)", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=6, sw=1.8))
    emit("vb_tautstring", "".join(o))


# ==============================================================================
# SEQUENCE 5: VitaBeta Stage 3 PELT (p112..113) -> v2_upg_vb_stage3_step{1,2}
# ==============================================================================
def _vb_stage3_goal_strip() -> str:
    return box(
        18,
        6,
        1552,
        44,
        "Stage 3 Goal: Find True Working-Set Cliffs in Expected O(L) Time Without Cutting Smooth Warmup Ramps",
        fill=SOFT_BLUE,
        stroke=NAVY,
        size=24,
        tc=NAVY,
        bold=True,
        rx=9,
        sw=2.2,
    )


def _vb_stage3_left(x_k: list[float], y_bfs: list[float]) -> str:
    o: list[str] = []
    o.append(rect(18, 58, 712, 716, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 58, 712, "(a) Expected O(L) Trend Cuts (AR(1)-PELT)", SOFT_BLUE, NAVY, NAVY))

    # Top Zone (y=116..362): 5 Running Prefix Sums + Visual Subtraction
    o.append(rect(36, 116, 676, 246, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(text(50, 144, "1. O(1) AR(1) Fit via 5 Running Prefix Sums:", 24, DTEAL, True, "start"))

    # 5 explicit running prefix-sum accumulators drawn visually
    psums = [
        (50, 88, "\u22111"),
        (146, 104, "\u2211s(t)"),
        (258, 118, "\u2211s(t)\u00b2"),
        (384, 138, "\u2211s(t-1)\u00b2"),
        (530, 166, "\u2211s(t)s(t-1)"),
    ]
    for px, pw, plbl in psums:
        o.append(box(px, 156, pw, 42, plbl, fill=SOFT_TEAL, stroke=TEAL, size=22, tc=NAVY, rx=6, sw=2.0))

    o.append(text(50, 232, "P[b]", 22, DTEAL, True, "start"))
    o.append(rect(122, 208, 574, 32, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=5))
    o.append(ctext(409, 224, "5 Prefix Totals [0 .. b]", size=24, fill=DTEAL, bold=True))

    o.append(text(50, 272, "- P[a]", 22, CRIMSON, True, "start"))
    o.append(rect(122, 248, 218, 32, fill=PALE_RED, stroke=CRIMSON, sw=2.0, rx=5))
    o.append(ctext(231, 264, "Prefix [0 .. a]", size=24, fill=DRED, bold=True))
    o.append(rect(340, 248, 356, 32, fill=SOFT_TEAL, stroke=TEAL, sw=2.0, rx=5, dash="7,5"))
    o.append(ctext(518, 264, "Span [a..b] = P[b]-P[a]", size=24, fill=DTEAL, bold=True))

    o.append(
        box(
            50,
            292,
            646,
            56,
            "Fast Prefix-Sum Trend Fit (O(1), 0 Rescan)",
            fill=SOFT_BLUE,
            stroke=NAVY,
            size=24,
            tc=NAVY,
            rx=7,
            sw=2.0,
        )
    )

    # Bottom Zone (y=372..762): Maidstone 2017 PELT Bounded Sawtooth Plot
    o.append(rect(36, 372, 676, 390, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(text(50, 402, "2. Exact PELT Candidate Pruning:", 24, NAVY, True, "start"))

    counts = exact_pelt_ar1_candidate_counts(y_bfs, pen=0.006)
    px0, px1 = 122.0, 686.0
    py0, py1 = 692.0, 434.0
    m = len(counts)

    def sx(i: int) -> float:
        return px0 + i / (m - 1) * (px1 - px0)

    def sy_c(c: float) -> float:
        return py0 - min(c, 290.0) / 290.0 * (py0 - py1)

    for gv, glbl in ((0, "0"), (145, "L/2"), (290, "L")):
        gy = sy_c(gv)
        o.append(line(px0, gy, px1, gy, color=BORDER, sw=1.5, dash="5,5"))
        o.append(line(px0 - 8, gy, px0, gy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 28, gy, glbl, size=22, fill=INK, bold=True))

    o.append(line(px0, 426, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1, py0, color=SLATE, sw=2.6))
    o.append(text(64, 563, "Active Cut Candidates", 24, NAVY, True, rot=-90))

    # Naive All-Pairs DP diagonal |R_t| = t
    o.append(line(px0, py0, px1, py1, color=CRIMSON, sw=3.8, dash="11,7"))
    o.append(box(134, 438, 488, 46, "All-Pairs DP: O(L\u00b2) (1.25\u00d710\u00b9\u2077 pairs)", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=DRED, rx=7, sw=2.0))

    # Exact PELT bounded sawtooth wave (cliff-drops at 14K, 26K, 33K)
    pelt_pts = [(px0, py0)] + [(sx(i), sy_c(c)) for i, c in enumerate(counts)] + [(px1, py0)]
    o.append(poly(pelt_pts, fill=PALE_TEAL, stroke="none", sw=0, fop=0.68))
    pelt_d = "M" + " L".join(f"{sx(i):.1f},{sy_c(c):.1f}" for i, c in enumerate(counts))
    o.append(path(pelt_d, color=TEAL, sw=4.0))

    # Highlight the 3 sawtooth cliff-drops matching Panel (b)
    for ck in (14.4, 26.7, 33.1):
        ci = min(range(len(x_k)), key=lambda idx: abs(x_k[idx] - ck))
        o.append(line(sx(ci), py1 + 60, sx(ci), py0, color=TEAL, sw=1.8, dash="5,5", op=0.65))

    o.append(box(176, 506, 514, 48, "O(1) Fit \u00b7 Expected O(L) PELT (0.88h)", fill=SOFT_TEAL, stroke=TEAL, size=24, tc=DTEAL, rx=7, sw=2.2))

    for xv, xlbl in ((0, "0"), (100, "20K"), (200, "40K"), (289, "58K")):
        xx = sx(xv)
        o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.2))
        o.append(text(xx, py0 + 30, xlbl, 22, INK, True))
    o.append(text(374.0, 750, "Instruction Offset on bfs-8 (+1,000s from 58.03M)", 24, NAVY, True))
    return "".join(o)


def _vb_stage3_right(x_k: list[float], y_bfs: list[float], l2_idx: list[int], ar_k: list[float]) -> str:
    o: list[str] = []
    o.append(rect(746, 58, 824, 716, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(746, 58, 824, "(b) Warmup Slopes vs. True Phase Shifts (bfs-8)", SOFT_TEAL, DTEAL, TEAL))

    def draw_bfs_panel(px0: float, px1: float, title1: str, title2: str, is_ar: bool) -> None:
        py0, py1 = 504.0, 180.0

        def sx(xk: float) -> float:
            return px0 + xk / 58.0 * (px1 - px0)

        def sy(yv: float) -> float:
            return py0 - (yv - 0.18) / (1.34 - 0.18) * (py0 - py1)

        o.append(text((px0 + px1) / 2, 132, title1, 24, INK, True))
        o.append(text((px0 + px1) / 2, 158, title2, 24, DTEAL if is_ar else DRED, True))

        if is_ar:
            bnds = [0.0] + ar_k + [58.0]
            for bi in range(len(bnds) - 1):
                bfill = SOFT_TEAL if bi % 2 == 0 else SOFT_BLUE
                o.append(rect(sx(bnds[bi]), py1, sx(bnds[bi + 1]) - sx(bnds[bi]), py0 - py1, fill=bfill, stroke="none", rx=0, fop=0.55))

        for gv, glbl in ((0.3, "0.3"), (0.6, "0.6"), (0.9, "0.9")):
            gy = sy(gv)
            o.append(line(px0, gy, px1, gy, color=BORDER, sw=1.5, dash="5,5"))
            o.append(line(px0 - 7, gy, px0, gy, color=SLATE, sw=2.0))
            if not is_ar:
                o.append(ctext(px0 - 26, gy, glbl, size=22, fill=INK, bold=True))

        o.append(line(px0, py1, px0, py0, color=SLATE, sw=2.5))
        o.append(line(px0, py0, px1, py0, color=SLATE, sw=2.5))

        raw_d = "M" + " L".join(f"{sx(xk):.1f},{sy(yv):.1f}" for xk, yv in zip(x_k, y_bfs))
        o.append(path(raw_d, color="#64748B", sw=2.0, op=0.82))

        if not is_ar:
            b_idx = [0] + l2_idx + [len(x_k) - 1]
            for u, v in zip(b_idx[:-1], b_idx[1:]):
                seg = y_bfs[u : v + 1]
                mu = sum(seg) / len(seg)
                o.append(line(sx(x_k[u]), sy(mu), sx(x_k[v]), sy(mu), color=CRIMSON, sw=3.8))
            for cut_i in l2_idx:
                cx = sx(x_k[cut_i])
                o.append(line(cx, py1 + 66, cx, py0, color=CRIMSON, sw=2.6, dash="8,5"))
            o.append(
                box(
                    px0 + 4,
                    py1 + 4,
                    px1 - px0 - 8,
                    62,
                    "3 False Cuts Waste Budget",
                    sub="(2.87% IPC Err @ 2\u00d7)",
                    fill=SOFT_RED,
                    stroke=CRIMSON,
                    size=24,
                    subsize=24,
                    tc=DRED,
                    subc=INK,
                    rx=6,
                    sw=2.0,
                )
            )
        else:
            bnds = [0.0] + ar_k + [58.0]
            for s_k, e_k in zip(bnds[:-1], bnds[1:]):
                idxs = [i for i, xv in enumerate(x_k) if s_k <= xv <= e_k]
                if len(idxs) > 3:
                    pred, _ = fit_ar1_segment([y_bfs[i] for i in idxs])
                    fit_d = "M" + " L".join(f"{sx(x_k[i]):.1f},{sy(pv):.1f}" for i, pv in zip(idxs, pred))
                    o.append(path(fit_d, color=TEAL, sw=3.8))
            for ck in ar_k:
                cx = sx(ck)
                o.append(line(cx, py1 + 68, cx, py0, color=TEAL, sw=2.8, dash="8,5"))
            o.append(
                box(
                    px0 + 4,
                    py1 + 4,
                    px1 - px0 - 8,
                    62,
                    "0 False Cuts",
                    sub="(2.18% IPC Err @ 2\u00d7)",
                    fill=SOFT_TEAL,
                    stroke=TEAL,
                    size=24,
                    subsize=24,
                    tc=DTEAL,
                    subc=INK,
                    rx=6,
                    sw=2.0,
                )
            )

        for xv, xlbl in ((0, "0"), (20, "20"), (40, "40"), (58, "58")):
            xx = sx(xv)
            o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.0))
            o.append(text(xx, py0 + 30, xlbl, 22, INK, True))

    o.append(text(778, 342, "Throughput Score", 24, NAVY, True, rot=-90))
    draw_bfs_panel(834.0, 1172.0, "Flat-Mean PELT:", "False Cuts on Warmup", is_ar=False)
    draw_bfs_panel(1210.0, 1548.0, "Trend-Aware PELT:", "Fits Warmup Slope", is_ar=True)
    o.append(text(1191.0, 564, "Instruction Offset on bfs-8 (+1,000s from 58.03M)", 24, NAVY, True))

    # Bottom 2 visual mechanism cards (zero Greek symbols)
    o.append(rect(766, 584, 392, 176, fill=SOFT_TEAL, stroke=TEAL, sw=2.4, rx=10))
    o.append(rect(766, 584, 392, 46, fill=PALE_TEAL, stroke="none", rx=9))
    o.append(ctext(962, 607, "Smooth Cache Warmup", size=25, fill=DTEAL, bold=True))
    o.append(ctext(962, 664, "LLC Fill & Prefetcher Training", size=24, fill=NAVY, bold=True))
    o.append(ctext(962, 716, "Fit as 1 trend (0 false cuts)", size=24, fill=INK, bold=False))

    o.append(rect(1174, 584, 378, 176, fill=SOFT_AMBER, stroke=ORANGE, sw=2.4, rx=10))
    o.append(rect(1174, 584, 378, 46, fill=PALE_AMBER, stroke="none", rx=9))
    o.append(ctext(1363, 607, "True Phase Shift", size=25, fill=DORANGE, bold=True))
    o.append(ctext(1363, 664, "Abrupt Working-Set Cliff", size=24, fill=DORANGE, bold=True))
    o.append(ctext(1363, 716, "New loop or graph pass", size=24, fill=INK, bold=False))
    return "".join(o)


def build_seq5_vb_stage3() -> None:
    x_k, y_bfs, l2_idx, ar_k = load_bfs8_empirical()
    goal = _vb_stage3_goal_strip()
    left = _vb_stage3_left(x_k, y_bfs)
    right = _vb_stage3_right(x_k, y_bfs, l2_idx, ar_k)
    emit("vb_stage3_step1", goal + left)
    emit("vb_stage3_step2", goal + left + veil(18, 58, 712, 716) + right)


# ==============================================================================
# SEQUENCE 6: VitaBeta Stage 4 (p114..116) -> v2_upg_vb_stage4_step{1,2,3}.pdf
# ==============================================================================
def _vb_stage4_goal_strip() -> str:
    return box(
        18,
        6,
        1552,
        44,
        "Stage 4 Goal: Spend 10%\u201325% Budget Proportional to Cliff Size in Strict Time Order (Warm Caches & Prefetchers)",
        fill=SOFT_BLUE,
        stroke=NAVY,
        size=24,
        tc=NAVY,
        bold=True,
        rx=9,
        sw=2.2,
    )


def _vb_stage4_tl() -> str:
    o: list[str] = []
    o.append(rect(18, 58, 770, 418, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 58, 770, "(a) Cliff-Proportional Window Sizing", SOFT_AMBER, DORANGE, ORANGE))

    o.append(rect(36, 116, 362, 234, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(ctext(217, 142, "Big Cliff (Jump = 1.0)", size=24, fill=DORANGE, bold=True))
    o.append(rect(112, 164, 210, 118, fill=PALE_AMBER, stroke=ORANGE, sw=2.0, rx=4, dash="6,4"))
    o.append(path("M66,264 L217,264 L217,180 L368,180", color=NAVY, sw=4.4))
    o.append(line(217, 160, 217, 286, color=CRIMSON, sw=2.4, dash="6,5"))
    o.append(line(114, 308, 320, 308, color=DORANGE, sw=3.0, head="both"))
    o.append(ctext(217, 332, "Wide Keep Window", size=24, fill=DORANGE, bold=True))

    o.append(rect(410, 116, 360, 234, fill=WHITE, stroke=BORDER, sw=2.0, rx=10))
    o.append(ctext(590, 142, "Small Step (Jump = 0.5)", size=24, fill=DTEAL, bold=True))
    o.append(rect(534, 164, 112, 118, fill=PALE_TEAL, stroke=TEAL, sw=2.0, rx=4, dash="6,4"))
    o.append(path("M442,244 L590,244 L590,202 L738,202", color=NAVY, sw=4.4))
    o.append(line(590, 160, 590, 286, color=TEAL, sw=2.4, dash="6,5"))
    o.append(line(536, 308, 644, 308, color=DTEAL, sw=3.0, head="both"))
    o.append(ctext(590, 332, "Narrow Keep Window", size=24, fill=DTEAL, bold=True))

    o.append(
        box(
            36,
            362,
            362,
            100,
            "\u2265 256-Inst Floor",
            sub="Refills 512-slot ROB",
            fill=SOFT_BLUE,
            stroke=NAVY,
            size=24,
            subsize=24,
            tc=NAVY,
            rx=9,
            sw=2.3,
        )
    )
    o.append(
        box(
            410,
            362,
            360,
            100,
            "32-Inst Guard Median",
            sub="Filters 1-op spikes",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=24,
            tc=DTEAL,
            rx=9,
            sw=2.3,
        )
    )
    return "".join(o)


def _vb_stage4_tr() -> str:
    o: list[str] = []
    o.append(rect(806, 58, 764, 418, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(806, 58, 764, "(b) Monotone Budget Dial (1M Example)", SOFT_BLUE, NAVY, NAVY))

    L = 1_000_000.0
    centers = [300_000.0, 380_000.0, 999_950.0]
    w_base = [192.0, 160.0, 256.0]
    lams = [float(i) for i in range(341)]
    unions_k: list[float] = []
    for lam in lams:
        hb = [max(128.0, math.floor(lam * wb)) for wb in w_base]
        raw = sorted((max(0.0, b - h), min(L, b + h)) for b, h in zip(centers, hb))
        merged: list[list[float]] = []
        for s, e in raw:
            if not merged or s > merged[-1][1]:
                merged.append([s, e])
            else:
                merged[-1][1] = max(merged[-1][1], e)
        unions_k.append(sum(e - s for s, e in merged) / 1000.0)

    px0, px1 = 934.0, 1546.0
    py0, py1 = 400.0, 124.0

    def sx(lv: float) -> float:
        return px0 + lv / 340.0 * (px1 - px0)

    def sy(kv: float) -> float:
        return py0 - kv / 300.0 * (py0 - py1)

    for gv, glbl in ((0, "0"), (125, "125K"), (250, "250K")):
        gy = sy(gv)
        o.append(line(px0, gy, px1, gy, color=TEAL if gv == 250 else BORDER, sw=2.8 if gv == 250 else 1.5, dash="9,6" if gv == 250 else "5,5"))
        o.append(line(px0 - 8, gy, px0, gy, color=SLATE, sw=2.2))
        o.append(ctext(px0 - 36, gy, glbl, size=22, fill=DTEAL if gv == 250 else INK, bold=True))

    for xv in (0, 100, 200, 300):
        xx = sx(xv)
        o.append(line(xx, py1, xx, py0, color=BORDER, sw=1.4, dash="5,5"))
        o.append(line(xx, py0, xx, py0 + 8, color=SLATE, sw=2.2))
        o.append(text(xx, py0 + 30, str(xv), 22, INK, True))

    o.append(line(px0, py1, px0, py0, color=SLATE, sw=2.6))
    o.append(line(px0, py0, px1, py0, color=SLATE, sw=2.6))
    o.append(text(850, 262, "Kept Trace (K)", 24, NAVY, True, rot=-90))
    o.append(text((px0 + px1) / 2, 460, "Global Window Width Dial", 24, NAVY, True))

    # Visible 256-Inst Minimum Floor shelf indicator + curve with step kink at Dial = 227
    y_f0 = py0 - 10.0
    o.append(line(px0, y_f0, sx(14), y_f0, color=CRIMSON, sw=3.6))
    u_pts = [(sx(0), y_f0), (sx(14), y_f0)] + [(sx(lv), sy(kv)) for lv, kv in zip(lams[15:], unions_k[15:])]
    u_d = "M" + " L".join(f"{px_v:.1f},{py_v:.1f}" for px_v, py_v in u_pts)
    o.append(path(u_d, color=NAVY, sw=4.6))

    # Complexity badge at top-left of (b) (above 250K line at y=170.0)
    o.append(box(944, 114, 456, 46, "O(m log m \u00b7 log(1/\u03b5)) (~20 steps)", fill=SOFT_BLUE, stroke=NAVY, size=24, tc=NAVY, rx=7, sw=2.0))

    # Floor marker at Dial = 0 (box placed cleanly below diagonal line & below Target box)
    o.append(circle(sx(0), y_f0, 8.5, fill=CRIMSON, stroke=WHITE, sw=2.2))
    o.append(box(1092, 350, 296, 42, "256-Inst Minimum Floor", fill=SOFT_RED, stroke=CRIMSON, size=24, tc=DRED, rx=7, sw=2.0))
    o.append(line(1092, 382, sx(0) + 12, y_f0, color=CRIMSON, sw=2.4, head="end"))

    # Step kink at Dial = 227 (W1 + W2 merge) & Exact 250K target at Dial = 280
    xm, ym = sx(227), sy(unions_k[227])
    xh, yh = sx(280), sy(unions_k[280])
    o.append(circle(xm, ym, 9, fill=ORANGE, stroke=WHITE, sw=2.2))
    o.append(circle(xh, yh, 10, fill=TEAL, stroke=WHITE, sw=2.4))

    o.append(box(944, 182, 272, 48, "Kink @ 227 (Merge)", fill=SOFT_AMBER, stroke=ORANGE, size=24, tc=DORANGE, rx=7, sw=2.2))
    o.append(line(1216, 206, xm - 12, ym - 1, color=ORANGE, sw=2.6, head="end"))

    o.append(
        box(
            1256,
            258,
            298,
            80,
            "Exact 250K Target (4\u00d7)",
            sub="Dial = 280 (\u00b12%)",
            fill=SOFT_TEAL,
            stroke=TEAL,
            size=24,
            subsize=24,
            tc=DTEAL,
            rx=7,
            sw=2.2,
        )
    )
    o.append(line(1438, 258, xh + 1, yh + 13, color=TEAL, sw=2.6, head="end"))
    return "".join(o)


def _vb_stage4_bot() -> str:
    o: list[str] = []
    o.append(rect(18, 490, 1552, 284, fill=CARD, stroke=CARD_EDGE, sw=2, rx=12))
    o.append(hdr_band(18, 490, 1552, "(c) Worked Trace: 1,000K Slice to 250K Kept (4\u00d7 Pruning, \u00b12%)", SOFT_TEAL, DTEAL, TEAL))

    tx0, tx1 = 228.0, 1542.0

    def tx(k_val: float) -> float:
        return tx0 + k_val / 1000.0 * (tx1 - tx0)

    o.append(text(42, 602, "Dial = 280:", 25, NAVY, True, "start"))
    o.append(rect(tx0, 558, tx1 - tx0, 72, fill=WHITE, stroke=BORDER, sw=2.0, rx=6))

    o.append(rect(tx(246), 564, tx(354) - tx(246), 30, fill=PALE_AMBER, stroke=ORANGE, sw=2.2, rx=4))
    o.append(rect(tx(335), 592, tx(425) - tx(335), 30, fill=PALE_AMBER, stroke=ORANGE, sw=2.2, rx=4))
    o.append(rect(tx(929), 568, tx(1000) - tx(929), 54, fill=PALE_AMBER, stroke=ORANGE, sw=2.2, rx=4))

    o.append(line(tx(300), 552, tx(300), 636, color=CRIMSON, sw=2.4, dash="6,4"))
    o.append(line(tx(380), 552, tx(380), 636, color=CRIMSON, sw=2.4, dash="6,4"))
    o.append(line(tx(1000), 550, tx(1000), 638, color=CRIMSON, sw=4.0))

    o.append(text(tx(240), 602, "Shift 1 (300K)", 24, DORANGE, True, "end"))
    o.append(text(tx(434), 602, "Shift 2 (380K, Overlaps)", 24, DORANGE, True, "start"))
    o.append(text(tx(918), 602, "Shift 3 (Clamped)", 24, DRED, True, "end"))

    mid12 = tx(335.5)
    mid3 = tx(964.5)
    o.append(line(mid12, 632, mid12, 664, color=TEAL, sw=3.0, head="end"))
    o.append(line(mid3, 632, mid3, 664, color=TEAL, sw=3.0, head="end"))

    o.append(text(42, 718, "Kept 250K:", 25, DTEAL, True, "start"))
    o.append(box(tx(0), 668, tx(246) - tx(0), 84, "Skip 246K", fill=WHITE, stroke=BORDER, size=24, tc=MUTED, bold=False, rx=5))
    o.append(
        box(
            tx(246),
            668,
            tx(425) - tx(246),
            84,
            "W1+2 (179K)",
            sub="[246K .. 425K]",
            fill=PALE_TEAL,
            stroke=TEAL,
            size=24,
            subsize=22,
            tc=NAVY,
            subc=DTEAL,
            rx=5,
            sw=2.6,
        )
    )
    o.append(
        box(
            tx(425),
            668,
            tx(929) - tx(425),
            84,
            "Skip 504K Steady Loop (Warm Cache Carried)",
            fill=WHITE,
            stroke=BORDER,
            size=24,
            tc=SLATE,
            bold=False,
            rx=5,
        )
    )
    o.append(
        box(
            tx(929),
            668,
            tx(1000) - tx(929),
            84,
            "71K",
            fill=PALE_TEAL,
            stroke=TEAL,
            size=24,
            tc=NAVY,
            rx=5,
            sw=2.6,
        )
    )
    return "".join(o)


def build_seq6_vb_stage4() -> None:
    goal = _vb_stage4_goal_strip()
    tl = _vb_stage4_tl()
    tr = _vb_stage4_tr()
    bot = _vb_stage4_bot()
    emit("vb_stage4_step1", goal + tl)
    emit("vb_stage4_step2", goal + tl + veil(18, 58, 770, 418) + tr)
    emit("vb_stage4_step3", goal + tl + veil(18, 58, 770, 418) + tr + veil(806, 58, 764, 418) + bot)


def build_vb_full_plates() -> None:
    """Emit un-faded full-contrast VitaBeta plates for Appendix Archive (zero veil)."""
    emit("vb_neural_full", _vb_neural_left() + _vb_neural_right())
    x_k, y_bfs, l2_idx, ar_k = load_bfs8_empirical()
    emit("vb_stage3_full", _vb_stage3_goal_strip() + _vb_stage3_left(x_k, y_bfs) + _vb_stage3_right(x_k, y_bfs, l2_idx, ar_k))
    emit("vb_stage4_full", _vb_stage4_goal_strip() + _vb_stage4_tl() + _vb_stage4_tr() + _vb_stage4_bot())


def main() -> None:
    import sys as _sys

    vb_full_only = "--vb-full-only" in _sys.argv
    vb_only = "--vb-only" in _sys.argv
    if vb_full_only:
        build_vb_full_plates()
    else:
        if not vb_only:
            build_seq1_gpu_ne()
            build_seq2_tabrd_rc2()
        build_seq3_vb_neural()
        build_seq4_vb_tautstring()
        build_seq5_vb_stage3()
        build_seq6_vb_stage4()
        build_vb_full_plates()
    if WARNINGS:
        print("\n=== LAYOUT WARNINGS ===")
        for w in WARNINGS:
            print("  WARN:", w)
        raise SystemExit(f"{len(WARNINGS)} layout warnings detected")
    print("\nALL REQUESTED v2_upg_* SVG->PDF->PNG PLATES BUILT WITH 0 WARNINGS AND 0 TYPE-3 FONTS.")


if __name__ == "__main__":
    main()
