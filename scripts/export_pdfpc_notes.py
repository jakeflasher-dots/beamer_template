#!/usr/bin/env python3
"""
Export paired Final Defense + Visual Q&A Appendix transcripts into a standard
open-source pdfpc v2 JSON sidecar (`final_defense_slides.pdfpc`), ensuring
100% plug-and-play compatibility with `pdfpc` (v4.7+) and `BeamerPresenter`
in addition to our native GTK4 + Wayland `HyprBeamer` presenter.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

FINAL_ROOT = Path(__file__).resolve().parents[1]
if str(FINAL_ROOT) not in sys.path:
    sys.path.insert(0, str(FINAL_ROOT))

from beamer_presenter.transcript_loader import DeckTranscript  # noqa: E402
from beamer_presenter.pdf_engine import PdfEngine  # noqa: E402

N_FORMAL = 100
N_APP0 = 3
N_INDEX = 5
N_A = 49
N_M = 100
N_TOTAL = N_FORMAL + N_APP0 + 1 + N_INDEX + 4 + N_A + N_M  # 262


def main() -> None:
    pdf_path = FINAL_ROOT / "final_defense_slides.pdf"
    out_pdfpc = FINAL_ROOT / "final_defense_slides.pdfpc"

    engine = PdfEngine(pdf_path)
    assert engine.total_pages == N_TOTAL, (
        f"Expected N_TOTAL={N_TOTAL} pages in {pdf_path.name}, got {engine.total_pages}!"
    )
    deck = DeckTranscript(pdf_path, engine.total_pages)
    assert deck.formal_count == N_FORMAL, (
        f"Expected N_FORMAL={N_FORMAL}, got {deck.formal_count}!"
    )

    pages_payload = []
    for pg in range(1, engine.total_pages + 1):
        sn = deck.slides[pg]
        note_lines = [f"### [{pg}/{engine.total_pages} · {sn.part}] {sn.title}", ""]
        if sn.question:
            note_lines.append(f"**Question:** {sn.question}")
            note_lines.append("")
        for idx, sent in enumerate(sn.sentences, start=1):
            note_lines.append(f"{idx}. {sent}")
        pages_payload.append(
            {
                "idx": pg - 1,
                "label": str(pg),
                "overlay": 0,
                "forcedOverlay": False,
                "hidden": pg > deck.formal_count,
                "note": "\n".join(note_lines).strip(),
            }
        )

    pdfpc_doc = {
        "pdfpcFormat": 2,
        "duration": 40,  # ~40:26 analytical at 1.3x defense pace (within 45-min defense limit)
        "endSlide": deck.formal_count - 1,  # 0-based index of PDF Page 120 (Key References, 119 / 119) -> 119
        "disableMarkdown": False,
        "noteFontSize": 18,
        "pages": pages_payload,
    }
    out_pdfpc.write_text(json.dumps(pdfpc_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Exported {out_pdfpc.name}: {len(pages_payload)} slides "
        f"({deck.formal_count} formal + {len(pages_payload) - deck.formal_count} Appendix Q&A)."
    )


if __name__ == "__main__":
    main()
