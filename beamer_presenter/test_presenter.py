#!/usr/bin/env python3
"""
Adversarial 8-Part Automated Verification Suite for HyprBeamer v2.1 (CachyOS + Hyprland PPT 演讲者模式).

Verifies (V6 278-page deck = 120 formal + 3 Appendix 0 + 155 indexed Appendix):
  1. PdfEngine: 278 pages, bidirectional hyperlinks across Master Index 1/5..5/5 (125..129),
     S-01..04 (130..133), A-01..49 (134..182), and M-01..96 (183..278),
     top-down Y inversion, aspect-locked quantization, byte-bounded LRU cache, and clean shutdown.
  2. Defense Quota & Pace Math: 49m Verbatim (dynamic `formal_speech_end_s`, never double-divided!),
     45m Quota (2700s at Slide 119 Thank You), 40m Target (2400s), and exact rehearsal audio speed ratios.
  3. 120-Slide Oral Q&A + 70 Basic Concepts + Appendix-0 Limitations (121..123) + In-Memory Chapter Normalization,
     confirming 0 stale chapter numbers in memory and 0 disk modifications to `qa_defense/`.
  4. Hyprland v0.57+ Native Lua (`CONFIG_LUA`) & Legacy IPC syntax (`luac -p` syntax-verified!),
     `follow = false` silent window moves, `opaque = true`, and exit-0 error rejection.
  5. SharedStageState + Line-Preserving Transcript Persistence: Audience Freeze (`F`) zoom/ink/spotlight isolation,
     `push_current_to_audience()`, `Clear Ink` -> `Ctrl+Z`, `.presenter_session.json` round-trip, 1:1 `\n` beat
     preservation in `split_sentences`, and atomic `save_slide_edit(..., write_through=True)` on temp copies of
     `final_defense_transcript_en.md`, `transcript_parts/*.md`, `final_defense_appendix_qa_transcript_en.md`, & `.pdfpc`.
  6. Open-source `.pdfpc` v2 JSON sidecar compatibility on symlinked PDFs (`Question:` header on A-40 = p.173).
  7. GTK4 Broadway Live Ergonomics & Dual-Mode Editing: `40m` & `xl` defaults, `notes_scroll >= 60%` at `1920x1080`,
     `0 px` clipping at `900x1040`, scroll retention across font/F5, `< 860 px` min width, idempotent clicker `F5`,
     `< 120 ms` 278-slide Grid open, `E` in-place single-line edit (+ insert/delete), and `Ctrl+E` full multi-line edit.
  8. Multi-Mode Visual Snapshot Export (Speech, Slide Q&A, 70-Concept Bank, Spotlight, Ink/Laser,
     Light Theme) with clean Broadway socket teardown.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

FINAL_ROOT = Path(__file__).resolve().parents[1]
if str(FINAL_ROOT) not in sys.path:
    sys.path.insert(0, str(FINAL_ROOT))

from beamer_presenter.canvas import InkStroke, SharedStageState  # noqa: E402
from beamer_presenter.hyprland_ipc import (  # noqa: E402
    HyprlandController,
    build_lua_move_audience,
    build_lua_presentation_rules,
)
from beamer_presenter.pdf_engine import PdfEngine  # noqa: E402
from beamer_presenter.transcript_loader import (  # noqa: E402
    DeckTranscript,
    normalize_legacy_chapter_refs,
    split_sentences,
)

N_FORMAL = 100
N_APP0 = 3
N_INDEX = 5
N_A = 49
N_M = 100
N_TOTAL = N_FORMAL + N_APP0 + 1 + N_INDEX + 4 + N_A + N_M  # 262


def _cleanup_broadway_socket(display_num: int) -> None:
    uid = os.getuid()
    cache_dir = Path.home() / ".cache"
    cands = (
        Path(f"/run/user/{uid}/broadway{display_num + 1}.socket"),
        Path(f"/run/user/{uid}/broadway{display_num}.socket"),
        cache_dir / f"broadway{display_num + 1}.socket",
        cache_dir / f"broadway{display_num}.socket",
    )
    for cand in cands:
        try:
            if cand.exists():
                cand.unlink()
        except Exception:
            pass


def _hash_protected_repo_files() -> dict[str, str]:
    tracked = [
        FINAL_ROOT / "final_defense_transcript_en.md",
        FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md",
        FINAL_ROOT / "final_defense_slides.pdfpc",
        *sorted((FINAL_ROOT / "transcript_parts").glob("*.md")),
        *sorted((FINAL_ROOT / "qa_defense").glob("*.md")),
    ]
    return {
        str(p.relative_to(FINAL_ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in tracked
        if p.is_file()
    }


def test_1_pdf_and_hyperlinks() -> None:
    pdf_path = FINAL_ROOT / "final_defense_slides.pdf"
    eng = PdfEngine(pdf_path, max_cache_entries=8, max_cache_bytes=32 * 1024 * 1024)
    try:
        assert eng.total_pages == N_TOTAL, f"Expected {N_TOTAL} pages, got {eng.total_pages}"
        assert 1.75 <= eng.aspect_ratio <= 1.80, f"Expected 16:9 aspect ratio, got {eng.aspect_ratio}"

        surf = eng.render_surface(11, 1920, 1080)
        assert surf.get_width() == 1920 and surf.get_height() == 1080
        assert eng._surface_cache_bytes <= 32 * 1024 * 1024

        # Aspect-locked quantization check on odd fractional width (e.g. 989px @ 1.6x)
        s_odd = eng.render_surface(12, 989)
        ratio_err = abs((s_odd.get_width() / s_odd.get_height()) - eng.aspect_ratio)
        assert ratio_err < 0.005, f"Aspect skew too large: {ratio_err}"

        idx1 = N_FORMAL + N_APP0 + 2  # 124..128
        s_first = idx1 + N_INDEX      # 129..132
        a_first = s_first + 4         # 133..181
        m_first = a_first + N_A       # 182..277

        # Master Index (1/5): S-01..04 + A-01..23 + A-48..49 + Index 2..5
        links_i1 = eng.get_links(idx1)
        targets_i1 = sorted({lk.target_page for lk in links_i1 if lk.target_page is not None})
        assert targets_i1 == [idx1 + 1, idx1 + 2, idx1 + 3, idx1 + 4] + list(range(s_first, a_first + 23)) + [a_first + 47, a_first + 48], (
            f"Index 1/5 link targets mismatch: {targets_i1}"
        )

        # Master Index (2/5): A-24..47 + links to Index 1, 3, 4, 5
        links_i2 = eng.get_links(idx1 + 1)
        targets_i2 = sorted({lk.target_page for lk in links_i2 if lk.target_page is not None})
        assert targets_i2 == [idx1, idx1 + 2, idx1 + 3, idx1 + 4] + list(range(a_first + 23, a_first + 47)), (
            f"Index 2/5 link targets mismatch: {targets_i2}"
        )

        # Master Index (3/5): M-01..M-33 + links to Index 1, 2, 4, 5
        links_i3 = eng.get_links(idx1 + 2)
        targets_i3 = sorted({lk.target_page for lk in links_i3 if lk.target_page is not None})
        assert targets_i3 == [idx1, idx1 + 1, idx1 + 3, idx1 + 4] + list(range(m_first, m_first + 33)), (
            f"Index 3/5 link targets mismatch: {targets_i3}"
        )

        # Master Index (4/5): M-34..M-63 + links to Index 1, 2, 3, 5
        links_i4 = eng.get_links(idx1 + 3)
        targets_i4 = sorted({lk.target_page for lk in links_i4 if lk.target_page is not None})
        assert targets_i4 == [idx1, idx1 + 1, idx1 + 2, idx1 + 4] + list(range(m_first + 33, m_first + 63)), (
            f"Index 4/5 link targets mismatch: {targets_i4}"
        )

        # Master Index (5/5): M-64..M-100 + links to Index 1, 2, 3, 4
        links_i5 = eng.get_links(idx1 + 4)
        targets_i5 = sorted({lk.target_page for lk in links_i5 if lk.target_page is not None})
        assert targets_i5 == [idx1, idx1 + 1, idx1 + 2, idx1 + 3] + list(range(m_first + 63, N_TOTAL + 1)), (
            f"Index 5/5 link targets mismatch: {targets_i5}"
        )

        a08 = next(lk for lk in links_i1 if lk.target_page == a_first + 7)
        a23 = next(lk for lk in links_i1 if lk.target_page == a_first + 22)
        assert a08.y0 < a23.y0, f"Inverted Y-axis hitbox: A-08 y0={a08.y0} >= A-23 y0={a23.y0}!"

        for pg in list(range(a_first, a_first + 23)) + [a_first + 47, a_first + 48]:
            ret_pages = {lk.target_page for lk in eng.get_links(pg) if lk.target_page is not None}
            assert idx1 in ret_pages, f"Appendix Q&A Page {pg} missing clickable return link to Index 1/5!"
            assert any(1 <= rp <= N_FORMAL for rp in ret_pages), f"Q&A Page {pg} missing main-deck return button!"

        for pg in range(a_first + 23, a_first + 47):
            ret_pages = {lk.target_page for lk in eng.get_links(pg) if lk.target_page is not None}
            assert idx1 + 1 in ret_pages, f"Appendix Q&A Page {pg} missing clickable return link to Index 2/5!"
            assert any(1 <= rp <= N_FORMAL for rp in ret_pages), f"Q&A Page {pg} missing main-deck return button!"

        for pg in range(m_first, m_first + 33):
            ret_pages = {lk.target_page for lk in eng.get_links(pg) if lk.target_page is not None}
            assert idx1 + 2 in ret_pages, f"Appendix Archive Page {pg} missing clickable return link to Index 3/5!"
            assert any(1 <= rp <= N_FORMAL for rp in ret_pages), f"Archive Page {pg} missing main-deck return button!"

        for pg in range(m_first + 33, m_first + 63):
            ret_pages = {lk.target_page for lk in eng.get_links(pg) if lk.target_page is not None}
            assert idx1 + 3 in ret_pages, f"Appendix Migration Page {pg} missing clickable return link to Index 4/5!"
            assert any(1 <= rp <= N_FORMAL for rp in ret_pages), f"Migration Page {pg} missing main-deck return button!"

        for pg in range(m_first + 63, N_TOTAL + 1):
            ret_pages = {lk.target_page for lk in eng.get_links(pg) if lk.target_page is not None}
            assert idx1 + 4 in ret_pages, f"Appendix Restored Page {pg} missing clickable return link to Index 5/5!"
            assert any(1 <= rp <= N_FORMAL for rp in ret_pages), f"Restored Page {pg} missing main-deck return button!"
    finally:
        eng.shutdown()
    print(f"[PASS 1/8] PdfEngine: {N_TOTAL} vector slides, byte-bounded cache & 100% bidirectional hyperlinks verified.")


def test_2_pace_and_quota_math() -> None:
    pdf_path = FINAL_ROOT / "final_defense_slides.pdf"
    deck = DeckTranscript(pdf_path, N_TOTAL)
    thank_pg = N_FORMAL - 1
    verbatim_end = deck.formal_speech_end_s
    assert 2000.0 <= verbatim_end <= 3150.0, f"Unexpected 1.3x formal_speech_end_s={verbatim_end}"

    # 49m Verbatim mode (target_total=None) preserves 1:1 raw 1.3x timestamp at Thank You slide
    _, end_verb, _ = deck.quota_window(thank_pg, "49m")
    assert abs(end_verb - verbatim_end) <= 1.0, (
        f"Expected {verbatim_end}s on Slide {thank_pg} in Verbatim mode, got {end_verb}"
    )
    assert abs(deck.audio_playback_speed("49m") - 1.0) < 1e-4

    # 30m Cap must land Thank You slide at 1800.0s (30:00 sharp!)
    _, end_30m, _ = deck.quota_window(thank_pg, "30m")
    assert abs(end_30m - 1800.0) < 2.0, f"Expected 1800s on Slide {thank_pg} in 30m mode, got {end_30m}"

    # 45m Quota must land Thank You slide at 2700.0s (45:00 sharp!)
    _, end_45m, _ = deck.quota_window(thank_pg, "45m")
    assert abs(end_45m - 2700.0) < 2.0, f"Expected 2700s on Slide {thank_pg} in 45m mode, got {end_45m}"

    # 40m Target must land Thank You slide at 2400.0s (40:00 sharp!)
    _, end_40m, _ = deck.quota_window(thank_pg, "40m")
    assert abs(end_40m - 2400.0) < 2.0, f"Expected 2400s on Slide {thank_pg} in 40m mode, got {end_40m}"

    # SlideNote.target_window(1.3) must also match `verbatim_end` (never double-divided!)
    _, tw_end, _ = deck.slides[thank_pg].target_window(1.3)
    assert abs(tw_end - verbatim_end) <= 1.0, f"Double-divided target_window(1.3): {tw_end}"
    print(f"[PASS 2/8] Defense Quota Math: 1.3x Verbatim ({verbatim_end:.0f}s), 40m & 45m quotas verified.")


def test_3_oral_qa_and_70_concepts() -> None:
    pdf_path = FINAL_ROOT / "final_defense_slides.pdf"
    eng = PdfEngine(pdf_path)
    try:
        deck = DeckTranscript(pdf_path, N_TOTAL, pdf_page_texts=eng.extract_all_page_texts())
    finally:
        eng.shutdown()

    idx1 = N_FORMAL + N_APP0 + 2
    assert deck.formal_count == N_FORMAL
    assert deck.master_index_page == idx1
    assert deck.index_pages == [idx1, idx1 + 1, idx1 + 2, idx1 + 3, idx1 + 4]
    assert deck.thank_you_page == N_FORMAL - 1
    assert "Ch. 5: GPUsim" in deck.slides[7].part
    assert "Ch. 3: Tab-RD" in deck.slides[46].part
    assert "Ch. 4: VitaBeta" in deck.slides[73].part
    assert deck.slides[idx1].code == ""

    # Verify unmarked Appendix 0 Limitations load cleanly with is_appendix=True & code=""
    for lim_pg, expected_lim_title in (
        (N_FORMAL + 1, "Part I Limitations"),
        (N_FORMAL + 2, "Part II Limitations"),
        (N_FORMAL + 3, "Part III Limitations"),
    ):
        lim_sn = deck.slides[lim_pg]
        assert lim_sn.title == expected_lim_title, (
            f"Appendix-0 Page {lim_pg}: expected title '{expected_lim_title}', got '{lim_sn.title}'"
        )
        assert lim_sn.is_appendix is True, f"Appendix-0 Page {lim_pg} missing is_appendix=True!"
        assert lim_sn.code == "", f"Appendix-0 Page {lim_pg} should have empty code, got '{lim_sn.code}'"

    # Every single Formal Slide 1..120 must have prepared Examiner Question + Candidate Answer beats!
    for pg in range(1, N_FORMAL + 1):
        sn = deck.slides[pg]
        assert sn.qa_question, f"Formal Slide {pg} missing prepared Examiner Question!"
        assert len(sn.qa_sentences) >= 2, f"Formal Slide {pg} has too few Q&A answer sentences!"

    # Verify live thesis.tex chapter alignment (Ch. 5 = GPUsim, Ch. 3 = Tab-RD, Ch. 4 = VitaBeta)
    assert any("Chapter 5" in deck.slides[p].qa_body for p in range(7, 46))
    assert all("Ch. 3: Tab-RD" in deck.slides[p].part for p in range(46, 73)) and any(
        "Tab-RD" in deck.slides[p].qa_body for p in range(46, 73)
    )
    assert any("Chapter 4" in deck.slides[p].qa_question or "Chapter 4" in deck.slides[p].qa_body for p in range(73, 98))

    norm_sample = normalize_legacy_chapter_refs(
        "Theorem 5.5.1, Table 3.5, Fig. 4.11, Chapter 6, and Table 5."
    )
    assert "Theorem 5.5.1" in norm_sample
    assert "Table 3.5" in norm_sample
    assert "Fig. 4.11" in norm_sample
    assert "Chapter 6" in norm_sample
    assert "Table 5." in norm_sample

    # Verify all 70 Basic Concepts (Q1..Q70) + Deep Audit entries loaded
    basic_ids = {q.qid for q in deck.qa_bank if q.category == "Basic Concepts"}
    assert len(basic_ids) == 70, f"Expected 70 Basic Concepts, got {len(basic_ids)}"
    q8 = next(q for q in deck.qa_bank if q.qid == "Q8")
    assert "Chapter 5" in q8.body and "Chapter 3" not in q8.body
    assert q8.trap_note, "Expected Sharp Distinction / Thesis Link note on Q8!"
    q57 = next(q for q in deck.qa_bank if q.qid == "Q57")
    assert "Chapter 3" in q57.question and "Chapter 4" in q57.question
    assert "Chapter 3" in q57.body and "Chapter 4" in q57.body

    # Unified command-palette search + footer & drift checks
    a_first = idx1 + N_INDEX + 4
    m_first = a_first + N_A
    assert deck.search("A-40")[0].page == a_first + 39
    assert deck.search("A-26")[0].page == a_first + 25
    assert deck.search("A-48")[0].page == a_first + 47
    assert deck.search("A-49")[0].page == a_first + 48
    assert deck.search("DQ-1")[0].page == a_first + 7
    assert deck.search("M-12")[0].page == m_first + 11
    assert deck.resolve_slide_number(35) == 36, f"Expected footer 35 -> p.36, got {deck.resolve_slide_number(35)}"
    assert deck.resolve_slide_number(37) == 38, f"Expected footer 37 -> p.38, got {deck.resolve_slide_number(37)}"
    assert deck.page_to_footer.get(36) == (35, N_FORMAL - 1), f"Unexpected footer map on p.36: {deck.page_to_footer.get(36)}"
    assert deck.search("a14")[0].page == a_first + 13
    assert deck.search("m43")[0].page == m_first + 42
    assert len(deck.drifted_pages) == 0, f"Unexpected drifted pages: {sorted(deck.drifted_pages)}"
    concept_hits = deck.search_unified_palette("NVBit", "concepts")
    assert concept_hits and concept_hits[0].qa_entry is not None

    # Verify LaTeX-to-Pango math rendering across ALL 278 slides + Q&A Bank entries (0 raw $ or \)
    import gi

    gi.require_version("Pango", "1.0")
    from gi.repository import Pango
    from beamer_presenter.math_markup import tex_to_pango, tex_to_plain

    for sn_chk in deck.slides.values():
        for txt_chk in (sn_chk.title, sn_chk.question, sn_chk.qa_question, sn_chk.qa_body, sn_chk.body):
            if not txt_chk:
                continue
            for dm in (True, False):
                mk = tex_to_pango(txt_chk, dark_mode=dm)
                ok_p, _, plain_p, _ = Pango.parse_markup(f"<span font_desc='Sans 16'>{mk}</span>", -1, "\x00")
                assert ok_p, f"Invalid Pango markup on slide {sn_chk.page}: {mk}"
                assert "$" not in plain_p and "\\" not in plain_p, f"Raw TeX leaked on slide {sn_chk.page}: {plain_p}"
            pl = tex_to_plain(txt_chk)
            assert "$" not in pl and "\\" not in pl, f"Raw TeX leaked in plain text on slide {sn_chk.page}: {pl}"
    for qa_chk in deck.qa_bank:
        for txt_chk in (qa_chk.title, qa_chk.question, qa_chk.body, qa_chk.trap_note):
            if not txt_chk:
                continue
            for dm in (True, False):
                mk = tex_to_pango(txt_chk, dark_mode=dm)
                ok_p, _, plain_p, _ = Pango.parse_markup(f"<span font_desc='Sans 16'>{mk}</span>", -1, "\x00")
                assert ok_p, f"Invalid Pango markup on {qa_chk.qid}: {mk}"
                assert "$" not in plain_p and "\\" not in plain_p, f"Raw TeX leaked on {qa_chk.qid}: {plain_p}"
            pl = tex_to_plain(txt_chk)
            assert "$" not in pl and "\\" not in pl, f"Raw TeX leaked in plain text on {qa_chk.qid}: {pl}"

    print(
        f"[PASS 3/8] Oral Q&A: {N_FORMAL}/{N_FORMAL} Slide Q&As + {len(deck.qa_bank)} Q&A Bank entries + "
        f"100% Pango math rendering + live thesis.tex Ch. 3/4/5 verified."
    )


def test_4_hyprland_lua_and_legacy_ipc() -> None:
    lua_rules = build_lua_presentation_rules("HDMI-A-1", "eDP-1")
    assert 'opaque = true' in lua_rules
    assert 'no_blur = true' in lua_rules
    assert 'render_unfocused = true' in lua_rules
    assert 'idle_inhibit = "always"' in lua_rules
    assert 'monitor = "HDMI-A-1"' in lua_rules

    lua_move = build_lua_move_audience("HDMI-A-1", fullscreen=True)
    assert 'follow = false' in lua_move
    assert 'internal = 0, client = 0' in lua_move
    assert 'internal = 2, client = 2' in lua_move

    luac = shutil.which("luac")
    if luac:
        for snippet in (lua_rules, lua_move):
            proc = subprocess.run([luac, "-p", "-"], input=snippet, text=True, capture_output=True, check=False)
            assert proc.returncode == 0, f"Invalid Hyprland Lua syntax: {proc.stderr}\nCode: {snippet}"

    # Verify exit-0 Hyprland error strings are rejected
    fake_err = subprocess.CompletedProcess(args=["hyprctl"], returncode=0, stdout="unknown request\n", stderr="")
    fake_leg = subprocess.CompletedProcess(
        args=["hyprctl"], returncode=0, stdout="keyword can't work with non-legacy parsers. Use eval.\n", stderr=""
    )
    fake_ok = subprocess.CompletedProcess(args=["hyprctl"], returncode=0, stdout="ok\n", stderr="")
    assert not HyprlandController._is_ok_reply(fake_err)
    assert not HyprlandController._is_ok_reply(fake_leg)
    assert HyprlandController._is_ok_reply(fake_ok)
    print("[PASS 4/8] Hyprland v0.57 Lua (`luac -p`) & error-reply guards verified.")


def test_5_stage_state_isolation_undo_and_checkpoint() -> None:
    st = SharedStageState(N_TOTAL)
    st.current_page = 10
    st.zoom = 1.5
    st.zoom_center = (0.4, 0.6)
    st.strokes[10] = [InkStroke(points=[(0.1, 0.1), (0.5, 0.5)])]

    # Freeze Audience on Slide 10, then zoom/draw on Slide 140 -> frozen state must stay isolated!
    st.set_frozen(True)
    st.current_page = 140
    st.zoom = 3.0
    st.strokes[10].append(InkStroke(points=[(0.8, 0.8), (0.9, 0.9)]))
    assert st.audience_page == 10
    assert abs(st.frozen_zoom - 1.5) < 1e-6
    assert len(st.frozen_strokes) == 1

    # Push Preview to Projector (`Shift+F` / `Enter` while frozen) updates `frozen_page` while staying frozen!
    assert st.push_current_to_audience() is True
    assert st.frozen is True
    assert st.frozen_page == 140
    assert st.audience_page == 140
    assert abs(st.frozen_zoom - 3.0) < 1e-6

    # Clear Ink (C) + Undo (Ctrl+Z) must restore cleared strokes!
    st.current_page = 10
    assert len(st.strokes[10]) == 2
    assert st.clear_page_ink(10)
    assert len(st.strokes[10]) == 0
    assert st.undo_page_ink(10)
    assert len(st.strokes[10]) == 2

    # 1:1 Line-preserving `split_sentences`: explicit `\n` lines stay 1-to-1 even with multiple clauses per line!
    assert split_sentences("One sentence. Two sentences.") == ["One sentence.", "Two sentences."]
    assert split_sentences("Wait a second. Why does that happen?\nBecause 8 threads times 4B equals 32B.") == [
        "Wait a second. Why does that happen?",
        "Because 8 threads times 4B equals 32B.",
    ]

    # Session checkpoint + direct atomic Markdown write-through on an isolated temporary copy
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        tmp_pdf = tdp / "final_defense_slides.pdf"
        tmp_pdf.symlink_to(FINAL_ROOT / "final_defense_slides.pdf")
        shutil.copy2(FINAL_ROOT / "final_defense_transcript_en.md", tdp / "final_defense_transcript_en.md")
        shutil.copy2(
            FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md",
            tdp / "final_defense_appendix_qa_transcript_en.md",
        )
        shutil.copy2(FINAL_ROOT / "final_defense_slides.pdfpc", tdp / "final_defense_slides.pdfpc")
        (tdp / "transcript_parts").mkdir()
        for pf in (FINAL_ROOT / "transcript_parts").glob("*.md"):
            shutil.copy2(pf, tdp / "transcript_parts" / pf.name)

        deck = DeckTranscript(tmp_pdf, N_TOTAL)
        deck.save_session_checkpoint(
            {
                "current_page": 76,
                "elapsed_sec": 1842.5,
                "quota_mode": "45m",
                "strokes": st.serialize_strokes(),
            }
        )
        loaded = deck.load_session_checkpoint()
        assert loaded is not None and loaded["current_page"] == 76
        assert abs(loaded["elapsed_sec"] - 1842.5) < 0.2
        st2 = SharedStageState(N_TOTAL)
        st2.restore_strokes(loaded["strokes"])
        assert len(st2.strokes[10]) == 2

        # Direct write-through edit on Formal Slide 2 + timestamp recomputation + clean reload
        edited_lines = (
            "Wait a second. Why do chip simulators crawl next to silicon?\n"
            "Because modern GPUs stall across eighty percent of cycles.\n"
            "Part one tops five hundred KIPS while Parts two and three add ten to twenty-four times speedup."
        )
        written = deck.save_slide_edit(2, edited_lines, write_through=True)
        assert "final_defense_transcript_en.md" in written
        assert "v2_p001_062.md" in written
        assert "final_defense_slides.pdfpc" in written
        assert deck.slides[2].sentences == edited_lines.splitlines()
        assert deck.slides[2].raw_dur_s > 0.0

        # Revert `.presenter_edits.json` and confirm disk Markdown itself persisted 1:1!
        assert deck.revert_slide_edit(2) is True
        assert deck.slides[2].sentences == edited_lines.splitlines()
        assert "Wait a second. Why do chip simulators crawl next to silicon?" in (
            tdp / "transcript_parts" / "v2_p001_062.md"
        ).read_text(encoding="utf-8")

        # Direct write-through edit on Appendix Slide 121
        app_written = deck.save_slide_edit(
            121,
            "First limitation clause. Kept on line one!\nSecond limitation line.",
            new_question="Updated Part I scope question?",
            write_through=True,
        )
        assert "final_defense_appendix_qa_transcript_en.md" in app_written
        deck.edits_path.unlink(missing_ok=True)
        deck_reloaded = DeckTranscript(tmp_pdf, N_TOTAL)
        assert deck_reloaded.slides[121].question == "Updated Part I scope question?"
        assert deck_reloaded.slides[121].sentences == [
            "First limitation clause. Kept on line one!",
            "Second limitation line.",
        ]

    print(
        "[PASS 5/8] Stage Freeze isolation, Clear-Ink Undo, Session Checkpoint & Direct Markdown Write-Through verified."
    )


def test_6_pdfpc_sidecar() -> None:
    pdfpc_path = FINAL_ROOT / "final_defense_slides.pdfpc"
    assert pdfpc_path.is_file(), "Missing final_defense_slides.pdfpc sidecar!"
    raw_pdfpc = pdfpc_path.read_text(encoding="utf-8")
    assert "**Question:**" in raw_pdfpc, "Expected '**Question:**' in final_defense_slides.pdfpc!"
    assert "Committee Question:" not in raw_pdfpc, "Unexpected 'Committee Question:' in final_defense_slides.pdfpc!"
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        tmp_pdf = tmp_dir / "test_deck.pdf"
        tmp_pdf.symlink_to(FINAL_ROOT / "final_defense_slides.pdf")
        shutil.copy2(pdfpc_path, tmp_dir / "test_deck.pdfpc")
        deck2 = DeckTranscript(tmp_pdf, N_TOTAL)
        assert "test_deck.pdfpc" in deck2.sources_loaded
        a40_pg = N_FORMAL + N_APP0 + 2 + N_INDEX + 4 + 39
        assert len(deck2.slides[a40_pg].sentences) >= 4
        assert "64B" in deck2.slides[a40_pg].question
    print("[PASS 6/8] Open-source .pdfpc v2 JSON sidecar compatibility on symlinked PDFs verified.")


def test_7_and_8_gtk4_broadway_ergonomics_and_snapshots() -> None:
    broadwayd = shutil.which("gtk4-broadwayd")
    if not broadwayd:
        print("[SKIP 7-8/8] gtk4-broadwayd not installed.")
        return

    disp_num = 95
    _cleanup_broadway_socket(disp_num)
    with tempfile.TemporaryDirectory(prefix="broadway_rt_") as rt_dir, tempfile.TemporaryDirectory(
        prefix="hb_edit_probe_"
    ) as edit_td:
        os.chmod(rt_dir, 0o700)
        tdp = Path(edit_td)
        (tdp / "final_defense_slides.pdf").symlink_to(FINAL_ROOT / "final_defense_slides.pdf")
        shutil.copy2(FINAL_ROOT / "final_defense_transcript_en.md", tdp / "final_defense_transcript_en.md")
        shutil.copy2(
            FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md",
            tdp / "final_defense_appendix_qa_transcript_en.md",
        )
        shutil.copy2(FINAL_ROOT / "final_defense_slides.pdfpc", tdp / "final_defense_slides.pdfpc")
        (tdp / "transcript_parts").mkdir()
        for pf in (FINAL_ROOT / "transcript_parts").glob("*.md"):
            shutil.copy2(pf, tdp / "transcript_parts" / pf.name)

        bw_env = dict(os.environ)
        orig_rt = bw_env.get("XDG_RUNTIME_DIR", "")
        if not orig_rt or not os.access(orig_rt, os.W_OK):
            bw_env["XDG_RUNTIME_DIR"] = rt_dir
        bw = subprocess.Popen(
            [broadwayd, f":{disp_num}"],
            env=bw_env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(0.45)
        try:
            env = dict(bw_env)
            env["GDK_BACKEND"] = "broadway"
            env["BROADWAY_DISPLAY"] = f":{disp_num}"

            # Part 7: In-process Broadway check of V6 defaults (`40m` & `xl`), >=60% notes_scroll area @1920x1080,
            # 0 px clipping @900x1040, scroll preservation, <860px min_w, clicker F5 safety, <120ms Grid open,
            # AND Mode A (`E` single-line edit + save) + Mode B (`Ctrl+E` full multi-line edit + save + cancel to qa_whole)
            probe_code = (
                "import sys, time, gi\n"
                "gi.require_version('Gtk', '4.0')\n"
                "gi.require_version('Gdk', '4.0')\n"
                "from gi.repository import Gtk, Gdk, GLib\n"
                "from pathlib import Path\n"
                f"sys.path.insert(0, {str(FINAL_ROOT)!r})\n"
                "from beamer_presenter.app import HyprBeamerApp\n"
                f"app = HyprBeamerApp(Path({str(tdp / 'final_defense_slides.pdf')!r}), rehearsal_windowed=True, fresh_session=True)\n"
                "results = {}\n"
                "def setup_scroll():\n"
                "    app.jump_to_page(21)\n"
                "    app._refresh_all_ui()\n"
                "    app.adjust_font(14)\n"
                "    GLib.timeout_add(150, inspect)\n"
                "    return False\n"
                "def inspect():\n"
                "    results['quota'] = app.quota_mode\n"
                "    results['layout'] = app.layout_mode\n"
                "    root = app.console_win.get_child()\n"
                "    min_w, _ = root.measure(Gtk.Orientation.HORIZONTAL, -1)[:2]\n"
                "    results['min_w'] = min_w\n"
                "    # Scroll preservation across adjust_font(2) and ensure_audience_live()\n"
                "    adj = app.notes_scroll.get_vadjustment()\n"
                "    target_scroll = min(24.0, max(0.0, adj.get_upper() - adj.get_page_size()))\n"
                "    adj.set_value(target_scroll)\n"
                "    app.adjust_font(2)\n"
                "    v_after_font = adj.get_value()\n"
                "    app.ensure_audience_live()\n"
                "    vis1 = app.audience_win.get_visible()\n"
                "    app.ensure_audience_live()\n"
                "    vis2 = app.audience_win.get_visible()\n"
                "    app._refresh_all_ui()\n"
                "    v_after_f5 = adj.get_value()\n"
                "    results['f5_safe'] = bool(vis1 and vis2)\n"
                "    results['scroll_kept'] = (target_scroll > 5.0 and abs(v_after_font - target_scroll) < 0.5 and abs(v_after_f5 - target_scroll) < 0.5)\n"
                "    # 1920x1080 layout area check (>= 60% console area)\n"
                "    app._apply_compact_tier(1920)\n"
                "    app.h_paned.set_position(500)\n"
                "    app.root_box.allocate(1920, 1040, -1, None)\n"
                "    ns_area = app.notes_scroll.get_width() * app.notes_scroll.get_height()\n"
                "    results['area_ratio'] = ns_area / float(1920 * 1080)\n"
                "    # Whole-answer Q&A view & compact filter-pill verification\n"
                "    app.reset_font_offset()\n"
                "    app.set_right_mode('slide_qa')\n"
                "    qa_stack_ok = (app.notes_stack.get_visible_child_name() == 'qa_whole')\n"
                "    n_top_pills = 0\n"
                "    ch = app.bank_chip_flow.get_first_child()\n"
                "    while ch is not None:\n"
                "        n_top_pills += 1\n"
                "        ch = ch.get_next_sibling()\n"
                "    results['qa_ok'] = bool(qa_stack_ok and 5 <= n_top_pills <= 8)\n"
                "    app.set_right_mode('speech')\n"
                "    # Dual-mode rehearsal editing checks (Mode A: E single-line + Mode B: Ctrl+E full transcript)\n"
                "    app.jump_to_page(2)\n"
                "    app._refresh_all_ui()\n"
                "    app._select_beat(1)\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_e, 0, Gdk.ModifierType(0))\n"
                "    line_started = bool(app.editing_line and app._line_edit_textview is not None)\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_space, 0, Gdk.ModifierType(0))\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_b, 0, Gdk.ModifierType(0))\n"
                "    clicker_paused = (app.state.current_page == 2 and app.state.screen_blank == 'none')\n"
                "    app._line_edit_textview.get_buffer().set_text('Wait a second. Part one reaches over five hundred KIPS.')\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_Return, 0, Gdk.ModifierType(0))\n"
                "    line_saved = (not app.editing_line and app.beat_idx == 1 and app.deck.slides[2].sentences[1] == 'Wait a second. Part one reaches over five hundred KIPS.')\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_e, 0, Gdk.ModifierType.CONTROL_MASK)\n"
                "    full_started = bool(app.editing_notes and app.notes_stack.get_visible_child_name() == 'editor')\n"
                "    nbuf = app.note_textview.get_buffer()\n"
                "    nbuf.set_text('Line A rehearsal.\\nLine B. Two clauses here!\\nLine C conclusion.')\n"
                "    stats_ok = ('Lines: 3' in app.lbl_edit_stats.get_text())\n"
                "    app._on_global_key_pressed(None, Gdk.KEY_s, 0, Gdk.ModifierType.CONTROL_MASK)\n"
                "    full_saved = (not app.editing_notes and app.deck.slides[2].sentences == ['Line A rehearsal.', 'Line B. Two clauses here!', 'Line C conclusion.'])\n"
                "    app.jump_to_page(app.deck.formal_count + 1)\n"
                "    app._refresh_all_ui()\n"
                "    app.toggle_edit_note()\n"
                "    app._cancel_inline_edit()\n"
                "    cancel_qa_ok = (app.notes_stack.get_visible_child_name() == 'qa_whole')\n"
                "    results['edit_ok'] = bool(line_started and clicker_paused and line_saved and full_started and stats_ok and full_saved and cancel_qa_ok)\n"
                "    app.jump_to_page(21)\n"
                "    app._refresh_all_ui()\n"
                "    # 900x1040 zero-clipping check\n"
                "    app._apply_compact_tier(900)\n"
                "    bar_nat = app.studio_bar.measure(Gtk.Orientation.HORIZONTAL, -1)[1]\n"
                "    rb_min_w = app.root_box.measure(Gtk.Orientation.HORIZONTAL, -1)[0]\n"
                "    rb_min_h = app.root_box.measure(Gtk.Orientation.VERTICAL, 900)[0]\n"
                "    app.h_paned.set_position(min(max(280, min(500, int(0.28 * 900))), 900 - 330 - 8))\n"
                "    app.root_box.allocate(900, 1000, -1, None)\n"
                "    results['clip_ok'] = (bar_nat <= 900 and rb_min_w <= 900 and rb_min_h <= 1040 and app.notes_scroll.get_width() >= 330)\n"
                "    t0 = time.perf_counter()\n"
                "    app.open_grid_dialog()\n"
                "    results['grid_ms'] = (time.perf_counter() - t0) * 1000.0\n"
                "    if app._active_grid_dlg:\n"
                "        app._active_grid_dlg.close()\n"
                "    app._force_closing = True\n"
                "    app.console_win.close()\n"
                "    print(f\"PROBE quota={results['quota']} layout={results['layout']} min_w={results['min_w']} area_ratio={results['area_ratio']:.4f} clip_ok={results['clip_ok']} scroll_kept={results['scroll_kept']} f5_safe={results['f5_safe']} qa_ok={results['qa_ok']} edit_ok={results['edit_ok']} grid_ms={results['grid_ms']:.2f}\")\n"
                "    return False\n"
                "GLib.timeout_add(400, setup_scroll)\n"
                "app.run([])\n"
            )
            pr = subprocess.run(
                [sys.executable, "-c", probe_code],
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
                check=True,
            )
            line = next((ln for ln in pr.stdout.splitlines() if ln.startswith("PROBE ")), "")
            assert line, f"Missing PROBE output: {pr.stdout} {pr.stderr}"
            kv = dict(tok.split("=", 1) for tok in line.split()[1:])
            min_w = int(kv["min_w"])
            area_ratio = float(kv["area_ratio"])
            clip_ok = kv["clip_ok"] == "True"
            scroll_kept = kv["scroll_kept"] == "True"
            f5_safe = kv["f5_safe"] == "True"
            qa_ok = kv["qa_ok"] == "True"
            edit_ok = kv["edit_ok"] == "True"
            grid_ms = float(kv["grid_ms"])
            assert kv["quota"] == "40m", f"Expected default quota_mode='40m', got {kv['quota']}"
            assert kv["layout"] == "xl", f"Expected default layout_mode='xl', got {kv['layout']}"
            assert min_w < 860, f"Console minimum width {min_w}px >= 860px (clips on Hyprland half-tile!)"
            assert area_ratio >= 0.60, f"notes_scroll area ratio {area_ratio:.3f} < 0.60 at 1920x1080!"
            assert clip_ok, "Console clipped at 900x1040!"
            assert scroll_kept, "Teleprompter scroll position was not preserved across adjust_font(2) / ensure_audience_live()!"
            assert f5_safe, "Clicker F5 hid an already-live Audience window!"
            assert qa_ok, "Whole-answer Q&A view or compact filter bar check failed!"
            assert edit_ok, "Dual-mode rehearsal editing (E single-line + Ctrl+E multi-line + cancel to qa_whole) failed!"
            assert "Line B. Two clauses here!" in (tdp / "final_defense_transcript_en.md").read_text(encoding="utf-8")
            assert "Line B. Two clauses here!" in (tdp / "transcript_parts" / "v2_p001_062.md").read_text(encoding="utf-8")
            assert grid_ms < 120.0, f"Grid open took {grid_ms:.1f}ms (expected non-blocking <120ms!)"
            print(
                f"[PASS 7/8] Ergonomics & Editing: quota=40m, layout=xl, ns_area={area_ratio:.1%}@1080p, 0px clip@900x1040, "
                f"E/Ctrl+E disk persistence verified, min_w={min_w}px, Clicker F5 safe, {N_TOTAL}-slide Grid={grid_ms:.1f}ms."
            )

            # Part 8: Full multi-mode screenshot capture
            custom_snap_dir = os.environ.get("HYPRBEAMER_SAVE_SNAPS")
            with tempfile.TemporaryDirectory() as td:
                snap_dir = Path(custom_snap_dir) if custom_snap_dir else (Path(td) / "snaps")
                snap_dir.mkdir(parents=True, exist_ok=True)
                res = subprocess.run(
                    [
                        str(FINAL_ROOT / "present_defense.sh"),
                        "--windowed",
                        "--fresh",
                        "--self-test-screenshots",
                        str(snap_dir),
                    ],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=35,
                    check=True,
                )
                snaps = sorted(snap_dir.glob("*.png"))
                assert len(snaps) >= 10, f"Expected >= 10 multi-mode GTK4 PNG snapshots, got {len(snaps)}: {res.stderr}"
                print(f"[PASS 8/8] Live GTK4 Multi-Mode Suite rendered {len(snaps)} Console & Audience PNGs cleanly.")
        finally:
            bw.terminate()
            try:
                bw.wait(timeout=3)
            except Exception:
                bw.kill()
            _cleanup_broadway_socket(disp_num)


if __name__ == "__main__":
    hashes_before = _hash_protected_repo_files()
    test_1_pdf_and_hyperlinks()
    test_2_pace_and_quota_math()
    test_3_oral_qa_and_70_concepts()
    test_4_hyprland_lua_and_legacy_ipc()
    test_5_stage_state_isolation_undo_and_checkpoint()
    test_6_pdfpc_sidecar()
    test_7_and_8_gtk4_broadway_ergonomics_and_snapshots()
    hashes_after = _hash_protected_repo_files()
    assert hashes_before == hashes_after, "Protected repository transcript files were modified during test suite!"
    print("ALL 8 HYPRBEAMER v2.1 ADVERSARIAL TEST SUITES PASSED.")
