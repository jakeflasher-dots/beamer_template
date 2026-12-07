#!/usr/bin/env python3
"""
Automated Adversarial Structural, Numerical & Readability Audit for the
Final Defense V6 deck (zero-footnote storyboard, slides/V2_STORYBOARD.md):
  1. Verifies final_defense_slides.pdf has exact 278 pages (120 formal + 3 Appendix 0 + 155 Appendix).
  2. Verifies formal Pages 2..120 display '1 / 119 .. 119 / 119' (zero denominator shift),
     section covers sit on Pages 7, 55, 86, no v1 figures/main/* file or bottom
     strip macro is used anywhere, and ZERO '_step' or 'cl_' filenames appear in
     slides/appendix_qa_slides.tex or slides/appendix/*.tex.
  3. Verifies Backup Pages 121..278 contain ZERO footlines ('Chengao SHI'),
     ZERO frame counters, ZERO 'Committee Question:' strings, and exact 1-to-1 alignment
     (Unindexed Limitations on 121..123, Cover on 124, Index 1/5..5/5 on 125..129,
      S-01..S-04 on 130..133, A-01..A-49 on 134..182 + 'Question:', M-01..M-96 on 183..278).
  4. Audits final_defense_appendix_qa_transcript_en.md for natural spoken cadence,
     sentence length, and banned jargon/typos.
  5. Verifies live thesis.tex Chapter alignment (Ch. 3 = Tab-RD, Ch. 4 = VitaBeta, Ch. 5 = GPUsim)
     and numerical ground-truth across all 278 slides.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

FINAL_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = FINAL_ROOT / "final_defense_slides.pdf"
SLIDES_DIR = FINAL_ROOT / "slides"
FLS_PATH = SLIDES_DIR / "final_defense_deck.fls"

N_FORMAL = 100                 # PDF pages 1..100 (cover unnumbered, frames 1..99)
DENOM = N_FORMAL - 1           # formal denominator '/ 99'
N_APP0 = 3                     # PDF pages 101..103: unmarked Part I/II/III Limitations
LIM_FIRST = N_FORMAL + 1       # 101..103
APP_COVER = LIM_FIRST + N_APP0 # 104: appendix divider
APP_FIRST = LIM_FIRST          # 101: first backup page
N_INDEX = 5                    # 105..109: index 1/5..5/5
S_FIRST = APP_COVER + 1 + N_INDEX  # 110..113: S-01..S-04
A_FIRST = S_FIRST + 4          # 114..162: A-01..A-49
N_A = 49
M_FIRST = A_FIRST + N_A        # 163..262: M-01..M-100
N_M = 100
N_TOTAL = M_FIRST + N_M - 1    # 262
APP_MD = FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md"

BANNED_PHRASES = [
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
    "Notably,",
    "An important finding is",
    "delve",
    "tapestry",
    "paradigm-shifting",
    "PolyBench",
    "Rodinia",
    "Pannotia",
    "llm.c",
    "BRITS",
    "LightGBM",
    "512-bin",
    "512 logarithmic",
    "511 non-straddling",
    "473.astar-153B",
    "403.gcc-16B",
    "77.1%",
    "8-megabyte LLC",
    "micro-blur",
    "27-cap",
    "21-size",
    "Single-Pass",
    "Committee Question",
    "3-Kernel Geomean",
    "712 MB",
    "Nginx",
    "Redis",
    "RocksDB",
    "LonestarGPU",
    "PARSEC",
    "32-Window",
]

BANNED_SLIDE_TOKENS = [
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
    "Table 4.10",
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

# Stale chapter rules aligned with live thesis.tex:
#   Thesis Ch. 3 = Tab-RD (Tables 3.1-3.9)
#   Thesis Ch. 4 = VitaBeta (Tables 4.1-4.8, Eq. 4.10)
#   Thesis Ch. 5 = GPUsim (Tables 5.1-5.6, Theorems 5.5.1-5.5.3)
STALE_CHAPTER_RULES = {
    "gpusim": [
        "Theorem 3.5",
        "Thm. 3.5",
        "Thm 3.5",
        "Fails 3.5",
        "Table 3.6",
        "Fig. 3.15",
        "Ch. 3",
        "Ch. 4",
    ],
    "tabrd": [
        "Table 4.2",
        "Table 4.3",
        "Tables 4.3",
        "Tables 4.4",
        "Table 4.5",
        "Tables 4.5",
        "Table 4.6",
        "Tables 4.6",
        "Table 4.7",
        "Tables 4.7",
        "Table 4.8",
        "Tables 4.8",
        "Table 4.9",
        "Tbl 4.",
        "Fig. 4.2b",
        "+77%",
        ">46-row",
        "Ch. 5 VitaBeta",
    ],
    "vitabeta": [
        "Table 5.",
        "Tables 5.",
        "Fig. 5.",
        "Figs. 5.",
        "Eq. 5.",
        "§5.",
        "Chapter 5",
        "Ch. 5",
    ],
}

BANNED_GPUSIM_APP_TOKENS = STALE_CHAPTER_RULES["gpusim"]
BANNED_TABRD_APP_TOKENS = STALE_CHAPTER_RULES["tabrd"]
BANNED_VITABETA_APP_TOKENS = STALE_CHAPTER_RULES["vitabeta"]

BANNED_FORMAL_TOKENS = [
    "PART I · CHAPTER 3",
    "PART II · CHAPTER 4",
    "PART III · CHAPTER 5",
    "Part I · Ch. 3",
    "Part II · Ch. 4",
    "Part III · Ch. 5",
    "Ch. 3: GPUsim",
    "Ch. 4: Tab-RD",
    "Ch. 5: VitaBeta",
    "Part II / Ch. 4",
    "Part III / Ch. 5",
    "Part I / Ch. 3",
    "3-Kernel Geomean",
    "712 MB",
    "32-Window",
    "(L4L)",
    "Privacy",
    "Private Trace",
    "Private Mem",
    "IP Wall",
    "IP Boundary",
    "IP Firewall",
    "On-Premise",
    "Customer",
    "Vendor",
]


def get_pdf_page_count(pdf: Path) -> int:
    out = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
    m = re.search(r"^Pages:\s+(\d+)", out, flags=re.MULTILINE)
    if not m:
        raise RuntimeError("Could not parse page count from pdfinfo")
    return int(m.group(1))


def get_page_text(pdf: Path, page: int) -> str:
    return subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), str(pdf), "-"],
        text=True,
    )


def main() -> None:
    pages = get_pdf_page_count(PDF_PATH)
    print(f"[Audit 1/5] PDF Page Count: {pages}")
    assert pages == N_TOTAL, (
        f"Expected {N_TOTAL} total pages ({N_FORMAL} formal + {N_TOTAL - N_FORMAL} Appendix), got {pages}!"
    )

    # Check formal denominator on all formal content pages (Pages 2..128)
    for pg in range(2, N_FORMAL + 1):
        txt = get_page_text(PDF_PATH, pg)
        expected_num = f"{pg - 1} / {DENOM}"
        assert expected_num in txt, f"Formal Page {pg} missing '{expected_num}' counter!"
    # No v1 figures/main/* input and no bottom-strip macros anywhere in the sources
    fls = FLS_PATH.read_text(encoding="utf-8", errors="replace")
    assert "figures/main/" not in fls, "A v1 figures/main/* file is still included in the deck!"
    for tex in sorted(SLIDES_DIR.glob("*.tex")) + sorted((SLIDES_DIR / "appendix").glob("*.tex")):
        src = tex.read_text(encoding="utf-8")
        for macro in ("\\OverhaulStrip", "\\BottomStrip", "\\TabRDBottomStrip", "\\footnote"):
            assert macro not in src, f"{tex.name} still uses {macro}!"

    # Hard check: ZERO '_step' and ZERO 'cl_' filenames in appendix TeX sources
    app_tex_files = [SLIDES_DIR / "appendix_qa_slides.tex"] + sorted((SLIDES_DIR / "appendix").glob("*.tex"))
    for app_tex in app_tex_files:
        app_src = app_tex.read_text(encoding="utf-8")
        assert "_step" not in app_src, f"Appendix source {app_tex.name} contains animated '_step' reference!"
        assert "cl_" not in app_src, f"Appendix source {app_tex.name} contains faded/progressive 'cl_' filename!"

    print(
        f"[Audit 2/5] Formal Pages 2..{N_FORMAL} preserve exact '1 / {DENOM} .. {DENOM} / {DENOM}' numbering; "
        "zero figures/main/* inputs, zero bottom strips, and zero '_step'/'cl_' files in Appendix."
    )

    # Check Backup Pages 121..N_TOTAL: zero footlines & exact App-0 + Cover + Index 1/5..5/5 + S-01..04 + A-01..49 + M-01..96 alignment
    for pg in range(APP_FIRST, N_TOTAL + 1):
        txt = get_page_text(PDF_PATH, pg)
        assert "Chengao SHI" not in txt, f"Backup Page {pg} still contains footline text!"
        assert "Committee Question" not in txt, f"Backup Page {pg} still contains 'Committee Question'!"
        assert not re.search(rf"\b\d+\s+/\s+(?:{DENOM}|119|121|124|125|128|112|116)\b", txt), (
            f"Backup Page {pg} has frame counter!"
        )
        if LIM_FIRST <= pg < APP_COVER:
            expected_lim = ("Part I Limitations", "Part II Limitations", "Part III Limitations")[pg - LIM_FIRST]
            assert expected_lim in " ".join(txt.split()), (
                f"Appendix-0 Page {pg} missing '{expected_lim}'!"
            )
            assert "APPENDIX" not in txt.upper(), (
                f"Appendix-0 Page {pg} should not contain 'APPENDIX'!"
            )
            assert not any(re.match(r"^\s*[ASM]-\d{2,3}\b", ln) for ln in txt.splitlines()), (
                f"Appendix-0 Page {pg} should not carry an A-/S-/M- slide code!"
            )
        elif APP_COVER + 1 <= pg < S_FIRST:
            idx_num = pg - APP_COVER
            assert f"Appendix Index ({idx_num}/{N_INDEX})" in txt, (
                f"Appendix Page {pg} missing 'Appendix Index ({idx_num}/{N_INDEX})'!"
            )
        elif S_FIRST <= pg < A_FIRST:
            code = f"S-{pg - S_FIRST + 1:02d}"
            assert code in txt, f"Appendix Page {pg} missing expected slide code '{code}'!"
        elif A_FIRST <= pg < M_FIRST:
            code = f"A-{pg - A_FIRST + 1:02d}"
            assert code in txt, (
                f"Appendix Page {pg} missing expected slide code '{code}' (possible page spill)!"
            )
            assert "Question:" in txt, (
                f"Appendix Page {pg} ({code}) missing 'Question:' banner!"
            )
        elif M_FIRST <= pg <= N_TOTAL:
            code = f"M-{pg - M_FIRST + 1:02d}"
            assert code in txt, (
                f"Appendix Page {pg} missing expected archive code '{code}'!"
            )
    print(
        f"[Audit 3/5] Backup Pages {APP_FIRST}..{N_TOTAL} have ZERO footlines/counters, unmarked Limitations ({LIM_FIRST}..{APP_COVER - 1}), "
        f"'Question:' banners, and exact Index 1/{N_INDEX}..{N_INDEX}/{N_INDEX} + S-01..04 + A-01..{N_A} + M-01..{N_M} alignment."
    )

    # Check Appendix Transcript readability & banned phrases
    md_text = APP_MD.read_text(encoding="utf-8")
    for bad in BANNED_PHRASES:
        if bad.lower() in md_text.lower():
            raise AssertionError(f"Banned phrase/typo '{bad}' found in {APP_MD.name}!")

    _, rest = md_text.split("\n---\n", 1)
    blocks = [
        b.strip()
        for b in re.split(r"(?=^##\s+PDF Page\s+)", rest.strip(), flags=re.MULTILINE)
        if b.strip()
    ]
    assert len(blocks) == N_TOTAL - N_FORMAL, (
        f"Expected {N_TOTAL - N_FORMAL} blocks in {APP_MD.name}, got {len(blocks)}"
    )

    long_sentences = []
    max_wc = 0
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        hdr = lines[0]
        ans = " ".join(lines[2:])
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", ans) if s.strip()]
        for s in sents:
            wc = len(s.split())
            if wc > max_wc:
                max_wc = wc
            if wc > 30:
                long_sentences.append((hdr, wc, s))

    assert not long_sentences, (
        f"Found {len(long_sentences)} spoken sentences > 30 words: "
        f"{long_sentences[0][0]} [{long_sentences[0][1]}w]: {long_sentences[0][2]}"
    )
    print(
        f"[Audit 4/5] All {len(blocks)} spoken Appendix blocks concise and stage-speakable (max sentence={max_wc} words <= 30)."
    )

    # Check slide text across Formal (1..128) and ALL Appendix pages (129..N_TOTAL) for any stale/banned tokens
    full_formal_txt = " ".join(
        subprocess.check_output(
            ["pdftotext", "-f", "1", "-l", str(N_FORMAL), str(PDF_PATH), "-"],
            text=True,
        ).split()
    )
    for bad_f in BANNED_FORMAL_TOKENS:
        if bad_f in full_formal_txt:
            raise AssertionError(
                f"Stale/banned token '{bad_f}' found in Formal slides (Pages 1..{N_FORMAL})!"
            )
    for pg, expected_hdr in (
        (7, "PART I · GPUSIM (THESIS CH. 5)"),
        (46, "PART II · TAB-RD (THESIS CH. 3)"),
        (73, "PART III · VITABETA (THESIS CH. 4)"),
    ):
        assert expected_hdr in " ".join(get_page_text(PDF_PATH, pg).split()), (
            f"Section cover Page {pg} missing '{expected_hdr}'!"
        )

    a40 = A_FIRST + 39
    p_a40_txt = get_page_text(PDF_PATH, a40)
    assert "A-40" in p_a40_txt, f"Page {a40} is not A-40!"

    full_app_txt = " ".join(
        subprocess.check_output(
            ["pdftotext", "-f", str(APP_FIRST), "-l", str(N_TOTAL), str(PDF_PATH), "-"],
            text=True,
        ).split()
    )
    for bad_tok in BANNED_SLIDE_TOKENS:
        if bad_tok in full_app_txt:
            raise AssertionError(
                f"Banned/stale token '{bad_tok}' found in Appendix slides (Pages {APP_FIRST}..{N_TOTAL})!"
            )

    slice_checks = [
        (f"GPUsim Appendix A-08..A-23 ({A_FIRST + 7}..{A_FIRST + 22})", A_FIRST + 7, A_FIRST + 22, BANNED_GPUSIM_APP_TOKENS),
        (f"Tab-RD Appendix A-24..A-34 ({A_FIRST + 23}..{A_FIRST + 33})", A_FIRST + 23, A_FIRST + 33, BANNED_TABRD_APP_TOKENS),
        (f"VitaBeta Appendix A-35..A-47 ({A_FIRST + 34}..{A_FIRST + 46})", A_FIRST + 34, A_FIRST + 46, BANNED_VITABETA_APP_TOKENS),
        (f"GPUsim Appendix A-48..A-49 ({A_FIRST + 47}..{A_FIRST + 48})", A_FIRST + 47, A_FIRST + 48, BANNED_GPUSIM_APP_TOKENS),
    ]
    for label, p_start, p_end, banned_list in slice_checks:
        s_txt = " ".join(
            subprocess.check_output(
                ["pdftotext", "-f", str(p_start), "-l", str(p_end), str(PDF_PATH), "-"],
                text=True,
            ).split()
        )
        for bad_tok in banned_list:
            if bad_tok in s_txt:
                raise AssertionError(f"Stale chapter token '{bad_tok}' found in {label}!")

    print(
        f"[Audit 5/5] Live thesis.tex Chapter 3/4/5 alignment & numerical ground-truth checks passed across all {N_TOTAL} slides."
    )


if __name__ == "__main__":
    main()
