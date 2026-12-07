# PhD Final Defense Overhaul Rules (`AGENTS.md`)

These workspace rules govern all edits to the PhD defense slides (`slides/*.tex`), TikZ figures, speaker notes (`.pdfpc` / PPTX), and spoken transcript (`final_defense_transcript_en.md`).

## 1. Target Audience: The "Applied Chemistry Chairperson" Standard
- The school-assigned Defense Chairperson is a **Professor in Applied Chemistry**, and committee members span outside GPU/CPU microarchitecture.
- **First-Pass Comprehension Mandate:** A smart scientist with zero background in RTL, CUDA/SASS, MSHRs, ROBs, or cache coherence must understand the entire talk on the **first pass** without getting lost.
- **Explain Like a Great Mentor (Intuition -> Visual Arithmetic -> Term):**
  1. Never drop raw acronyms (`SIMT`, `Warp`, `SMSP`, `Tag`, `Sector`, `MSHR`, `RFO`, `Write-Validate`, `DEPBAR`, `LDG.EF`, `TMA`, `ROB`, `TLB`, `Reuse Distance`, `Footprint`, `MRC`) cold.
  2. Always give a concrete physical analogy or explicit byte/cycle arithmetic **before** naming the mechanism, and include a short plain-English gloss on the slide the first time a term appears.
  3. Only include hardware details in the main deck if they are **load-bearing** for our core insight; move secondary opcode/bitfield trivia to `\appendix`.

## 2. Pacing & Time Budget (`1.3x` Speed @ `~40 Minutes`)
- **Target Delivery Speed:** `1.3x` (`atempo=1.3`) spoken/TTS pace (matching natural brisk English presentation speed).
- **Target Main-Deck Duration:** **`39–41 minutes` at `1.3x`** (leaving a `4–5 minute` buffer inside the strict `45-minute` defense limit).
- **Equivalent `1.0x` Base Audio / Word Budget:** `40 min × 1.3 = ~52 minutes` (`~3,120s` including transitions) at `1.0x` Edge-TTS rate, corresponding to roughly **`6,800–7,300` conversational spoken words**.
- **Anti-Telegraphic Rule:** Ban robotic 8–12 word telegraphic bullet reading! Use the reclaimed time budget to write natural, connected, explanatory sentences ("Why does this happen? Because each of the 32 threads reads one 4-byte float...").

## 3. Radical Compression of Evaluations ("能省则省" — As Lean As Possible)
- **Ideas & Principles First, Results Second:** Detailed tables, per-suite breakdowns, CDFs, and ablations belong in the thesis and `\appendix`.
- **Ultra-Lean Evaluation Cap:** Do **NOT** pad evaluations up to 4 slides—keep each chapter's evaluation as lean as possible (**`2–3` slides per chapter ideal, `<= 4` absolute ceiling**):
  - `Part I (GPUsim)`: **2–3 slides** (e.g., 1 Workload/Setup on `RTX 3090 Ti` & `RTX 5090`, 1 Speedup `>500 KIPS / >20x` + 80% skipped idle stalls, 1 `NCU` hardware counter & `<0.5 pp` Sectored MRC accuracy).
  - `Part II (Tab-RD)`: **2 slides** (1 Setup & `10x` privacy-preserving compression, 1 L1/L2 miss-curve & DRAM latency accuracy).
  - `Part III (VitaBeta)`: **2–3 slides** (1 Setup + Single-Core `~10x` speedup & exact `1.0` prefetcher ranking preservation, 1 Multi-Core `gem5` `>20x` speedup & break-even cost).

## 4. Expand Primers, Unpack Figures & Lock Causal Chains
- Reinvest the `15+` slides saved from cutting evaluations directly into **expanding foundational primers, unpacking cramped multi-panel slides into clear step-by-step visual walkthroughs, and adding explicit logical bridges**:
  - **Unpack Cramped Slides:** Never cram 3–4 separate mechanisms onto one 25-second slide (e.g., split overcrowded L1/L2/Async slides into breathable Before-vs.-After visual comparisons or progressive `(1/2)`, `(2/2)` builds).
  - **Explicit Visual Arithmetic:** Always show and speak the intermediate math (e.g., `1 float = 4B` -> `8 threads × 4B = 32B (1 sector)` -> `32 threads × 4B = 128B (1 cache line)`; why `A[tid+8]` shifts `+32B`; why `+100B = 1 × 64B line + 36B`; why `Base + 128k + 4t` packs 32 thread spills into `1 × 128B` line).
  - **100% Visual–Verbal Parity:** Every panel, arrow, and formula drawn on a main-deck slide MUST be explained in the transcript; anything not explained verbally must be simplified out of the figure or moved to `\appendix`.
  - **Technical Precision:** State boundary conditions accurately (e.g., `L2 Write-Validate` avoids DRAM RFO when overwriting a **full 32B sector**; distinguish pedagogical abstractions like `128B line ID` or `.EF` victim-slot insertion from raw circuit claims).

## 5. Zero Blind Deletion (`\appendix` Conservation Law)
- **Never delete cut slides, plots, tables, or ablations.** Migrate every removed main-deck slide cleanly into a structured `\appendix` section (`Appendix A: GPUsim`, `Appendix B: Tab-RD`, `Appendix C: VitaBeta`, plus Q&A backups).
- Add bidirectional `\hyperlink{...}{\beamerbutton{...}}` navigation buttons between condensed main-deck slides and their preserved Appendix counterparts.
