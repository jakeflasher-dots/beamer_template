# Unified PhD Oral Defense Q&A Package (`qa_unified`)

**Title**: *Unified PhD Defense Q&A: Self-Explanatory Audit Tables & 60–120s Verbal Answers*  
**Candidate**: Chengao SHI  
**Supervisors**: Prof. Wei ZHANG (ECE, HKUST) & Prof. Jiang XU (Microelectronics Thrust, HKUST(GZ))

---

## Strict Three-Category Architecture

Every Q&A module in both the Markdown reference files and the `16:9` Beamer slide deck ([`unified_defense_qa_slides.pdf`](./unified_defense_qa_slides.pdf)) pairs:
1. **Slide 1 — Self-Explanatory Visual Audit Table:** Concise committee question banner, structured multi-column comparison table with exact physical mechanisms, mathematical invariants, and empirical benchmarks, plus a single-line takeaway strip.
2. **Slide 2 — Stage-Ready `60–120s` Verbal Defense Answer:** Natural, conversational spoken prose (`~155–225 words`, `3–4` paragraphs) directly ready for oral delivery on stage without bullet-list fragments.

| Category | Standalone Markdown Reference | LaTeX Slide Source | Scope & Coverage |
| :--- | :--- | :--- | :--- |
| **Master Beamer Slide Deck (PDF)** | — | [`slides/unified_defense_qa_deck.tex`](./slides/unified_defense_qa_deck.tex) | [`unified_defense_qa_slides.pdf`](./unified_defense_qa_slides.pdf) — `142` pages (`1` Title Cover + `141` numbered `16:9` frames across `67` two-slide Q&A modules and `7` category/part dividers), `0` LaTeX errors, `0` Type 3 fonts. |
| **Category I: Human Determined Q&A** | [`01_HUMAN_DETERMINED_QA.md`](./01_HUMAN_DETERMINED_QA.md) | [`slides/01a-human-determined-qa.tex`](./slides/01a-human-determined-qa.tex) | **Strictly real committee questions asked by human reviewers** (`DQ-1` / `Q1`: `GPUsim` locality baseline fairness across `Whole-Line 128B`, `Flat-32B`, `HRD`, `Warp-Tick`, and `Individual Cache Sims` vs. `Sectored HOTL`, complete 8-row fairness audit table + `60–120s` spoken response). |
| **Category II: Self-Reviewed Q&A — Opening & Synthesis** | [`02_OPENING_AND_SYNTHESIS_SELF_QA.md`](./02_OPENING_AND_SYNTHESIS_SELF_QA.md) | [`slides/02-opening-self-qa.tex`](./slides/02-opening-self-qa.tex) | `OQ-1 .. OQ-5` (`Pages 1–5 & 100–102`): Unified dissertation scope, end-to-end preprocessing break-even ($n_{\mathrm{break}}$), engine `KIPS` vs. effective `MIPS`, why `HRD` fails across both GPUs and CPUs, privacy threat model, two-axis accelerator design law, and shared cross-thesis boundaries. |
| **Category II: Self-Reviewed Q&A — Part I (`GPUsim`)** | [`02a_GPUSIM_DEFENSE_QA.md`](./02a_GPUSIM_DEFENSE_QA.md) | [`slides/02a-gpusim-qa.tex`](./slides/02a-gpusim-qa.tex) | `18` technical defense Q&A modules (`Pages 6–44`): Pre-RTL `SASS` scope, `128B`/`32B` sectoring, `SMSP`/`CGGTY`/`MIO` queues, conservative `PDES`, `CuTe` XOR swizzling, `.EF` & write-validate, Theorems 5.5.1–5.5.3, worked 6-bundle trace, silicon `NCU` audit, and `FlashInfer`/`CUTLASS` async overlap. |
| **Category II: Self-Reviewed Q&A — Part II (`Tab-RD`)** | [`02b_TABRD_DEFENSE_QA.md`](./02b_TABRD_DEFENSE_QA.md) | [`slides/02b-tabrd-qa.tex`](./slides/02b-tabrd-qa.tex) | `12` technical defense Q&A modules (`Pages 45–68`, `MEMSYS '23 Best Paper`): `GPT-2` conditioning vs. `64`-slot Mattson stack, uncore DSE validity matrix, keyed page hashing invariance, `STM`/`HRD` baselines, decimal tokenization error, dual-path reconstruction, `deepsjeng` outlier, and `DDR3` arrival-spacing bias. |
| **Category II: Self-Reviewed Q&A — Part III (`VitaBeta`)** | [`02c_VITABETA_DEFENSE_QA.md`](./02c_VITABETA_DEFENSE_QA.md) | [`slides/02c-vitabeta-qa.tex`](./slides/02c-vitabeta-qa.tex) | `15` technical defense Q&A modules (`Pages 69–99`, `ACM TACO` submission): Three-tier portability matrix, ML surrogates vs. trace pruning, `ImputeFormer` vs. CPU-only `1D-TV`, `6-wide` `ROB` retirement disaggregation, `AR(1)-PELT` + `ScaleAndMerge`, `126`-trace `ChampSim` prefetcher ranking ($\tau = 1.00$), and 4-core `gem5` `MESI` scope. |
| **Category III: Basic Concepts Q&A (`Q1–Q70`)** | [`03_BASIC_CONCEPTS_QA.md`](./03_BASIC_CONCEPTS_QA.md) | [`slides/03-basic-concepts-qa.tex`](./slides/03-basic-concepts-qa.tex) | All `70` foundational architecture, instrumentation (`Pin`, `NVBit`, `NCU`, `clock64`), simulation (`DES`, `PDES`, `SimPoint`, `LoopPoint`), OoO CPU, cache/DRAM, GPU (`SIMT`, `DEPBAR`, `TMA`, `WGMMA`), locality (`Mattson`, `HOTL`, `HRD`), ML, and optimization/statistics concepts compiled into `16` audit modules. |

---

## Historical Backup & Untouched Original Reference

- **Untouched Original Q&A Package:** [`../qa_defense/`](../qa_defense/README.md) (preserved 100% untouched, including two-voice `1X / 1.5X / 2.5X` MP3 drills and `4K` Q&A PowerPoint).
- **Historical Backup Snapshot:** [`../qa_backup_history/`](../qa_backup_history/README.md) (clean archival snapshot of all original Markdown Q&A files, Python data slices, and scripts).

---

## Fast Slide Compilation

```bash
cd slides
TEXINPUTS=.:/home/jakeshea/5090_branch_1016/presentation/final_defense/slides:/home/jakeshea/5090_branch_1016/presentation: \
  latexmk -pdf -interaction=nonstopmode -halt-on-error unified_defense_qa_deck.tex
cp unified_defense_qa_deck.pdf ../unified_defense_qa_slides.pdf
```
