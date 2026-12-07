---
name: defense-overhaul
description: >-
  Use this skill when redesigning, expanding, refactoring, or auditing the PhD
  final defense slides, LaTeX/TikZ figures, presenter notes, or spoken
  transcript for cross-disciplinary clarity (Applied Chemistry Chairperson
  standard), visual unpacking, causal storytelling, ultra-lean evaluation
  compression, and 1.3x 40-minute pacing.
---

# PhD Final Defense Narrative & Visual Overhaul Runbook

Follow this structured procedure whenever overhauling the defense slide deck (`slides/*.tex`), figures, and transcript (`final_defense_transcript_en.md`).

## Step 1: Prerequisite Study & Slide-by-Slide Diagnostic Audit
1. Read existing slide sources, `final_defense_transcript_en.md`, and the foundational knowledge base in `qa_unified/03_BASIC_CONCEPTS_QA.md` plus `02a/02b/02c` defense Q&As.
2. Verify all hardware and mathematical claims against authoritative architecture behavior (NVIDIA post-Volta SIMT, `128B` tag / `4×32B` sector L1TEX & L2, per-sector MSHRs, `.EF` streaming hints, full-sector `Write-Validate` vs. sub-sector RFO, `Base + 128k + 4t` local-memory interleaving, `UTMALDG` + `mbarrier`, binary `64B` lines vs. decimal GPT-2 tokens, OoO CPU `ROB` commit blurring, and Mattson Reuse Distance / HOTL footprints).
3. Classify every existing main-deck slide into one of three buckets:
   - **Expand & Redesign (Primers & Core Methods):** Slides where concepts, visual diagrams, or causal bridges are currently too compressed or cryptic—unpack into spacious visuals with step-by-step intuition.
   - **Condense to Headline Essentials (Evaluations):** Compress each chapter's evaluation to **2–3 slides** ("能省则省", never padding to 4).
   - **Migrate Intact to `\appendix`:** Move all cut evaluation ablations, CDFs, per-suite tables, multi-model shootouts, and non-essential hardware edge cases to `\appendix` with bidirectional `\hyperlink` buttons.

## Step 2: Storyboard & `1.3x` @ `40-Min` Budget Allocation
Read [pedagogical_patterns.md](./references/pedagogical_patterns.md) before drafting slides or narration. Allocate the **`~40 min` @ `1.3x` (`~52 min` @ `1.0x`, `~6,800–7,300` words)** budget to prioritize **ideas, background primers, and crystal-clear mechanisms**:

1. **Opening & Unified Intuition (`~5 min` @ `1.3x`):**
   - Concrete chip-design hook accessible to a Chemistry Professor -> Why cycle-by-cycle simulators take weeks -> Visual primer on **Cache Lines & Reuse Distance** -> Why one locality principle takes three tailored forms across **Lockstep GPUs (`Part I`)**, **Confidential Memory Traces (`Part II`)**, and **Out-of-Order CPUs (`Part III`)**.
2. **Part I · `GPUsim` (`~16 min` @ `1.3x`):**
   - Step-by-step GPU SIMT/Warp & `128B Tag + 4×32B Sector` visual primer (with explicit `32 × 4B` arithmetic!) -> Next-Event idle-stall jumping & safe cross-SM L2 lookahead -> Visual CPU-vs.-GPU sectored cache pitfalls (unpacked cleanly, never 4 mechanisms crammed on 1 slide!) -> Coupled 5-integer Volume-Clock Sectored HOTL walkthrough -> **Ultra-Lean Evaluation (`2–3` slides)**.
3. **Part II · `Tab-RD` (`~8–9 min` @ `1.3x`):**
   - IP firewall & slow `gem5` sweeps -> Visual walkthrough of why GPT-2 decimal digits (`+100B = 1×64B + 36B`) and uniform cross-entropy shatter `64B` binary cache blocks -> Symbolic `64`-slot LRU stack depth solution -> **Ultra-Lean Evaluation (`2` slides)**.
4. **Part III · `VitaBeta` (`~9–10 min` @ `1.3x`):**
   - Why `>80%` of CPU slices repeat warm loops (and why CPUs can prune loops while GPU barriers forbade it!) -> Visual walkthrough of how OoO `ROB` in-order retirement blurs stalls & how Reuse Distance unblurs them -> Trend-aware `AR(1)-PELT` + ordered transition windows (keep Stage 2 focused on core intuition; move secondary Stage 2a/2b/8-model weeds to `\appendix`) -> **Ultra-Lean Evaluation (`2–3` slides)**.
5. **Synthesis & Closing (`~1.5–2 min` @ `1.3x`, `3` slides):** Unified trilogy takeaway, Publications/Thank You, Key References.

## Step 3: Visual & Transcript Execution Standards
- **Redraw / Unpack Figures:** Replace dense text-box walls with clear Before-vs.-After schematic diagrams, color-coded byte/sector rulers, concrete mini-examples, and explicit callouts.
- **Causal Transitions:** Start every section and slide by answering *"What problem blocks us right now?"* before showing the formula or architecture diagram.
- **100% Visual–Verbal Sync:** Walk the listener through every diagram panel and arithmetic step on screen in natural spoken English. Verify `0` LaTeX overfull/underfull warnings and `0` Type 3 fonts.

## Step 4: Blind "Applied Chemistry Chairperson" Subagent Audit & Build Verification
1. Render the redesigned main-deck slides to PNGs (`pdftoppm -png -r 150`) and invoke a fresh read-only subagent (`invoke_subagent`) role-playing as a **Professor in Applied Chemistry** who sees *only* the rendered slides and `final_defense_transcript_en.md`.
2. Require the subagent to flag **every** unexplained acronym, skipped arithmetic step, visual clutter issue, or broken transition across the main deck. Fix every flagged slide before finishing.
3. Verify:
   - Total spoken duration at `1.3x` (`atempo=1.3`) lands in **`39:00–41:00`** (`~50:30–53:20` at `1.0x`);
   - `100%` of cut slides/tables/ablations exist in `\appendix` with working `\hyperlink` buttons;
   - All downstream targets (`final_defense_slides.pdf`, `.pdfpc`, `final_defense_transcript_en.md`, `final_defense_slides.pptx`, and `1.3x` / media outputs) build cleanly.
