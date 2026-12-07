# Unified PhD Thesis Defense Package (`final_defense`)

**Title**: *Locality-Driven Workload Synthesis and Trace Acceleration for Accurate and Fast Architectural Simulation*  
**Candidate**: Chengao SHI  
**Supervisors**: Prof. Wei ZHANG (ECE, HKUST) & Prof. Jiang XU (Microelectronics Thrust, HKUST(GZ))

---

## Primary Deliverables

| Deliverable | File | Details |
| :--- | :--- | :--- |
| **Whole Final Slide PDF (`100` Formal + `3` Appendix 0 + `159` Appendix)** | [`final_defense_slides.pdf`](./final_defense_slides.pdf) | `262` pages (`100` Formal Defense pages: `1` Cover + `99` continuously numbered zero-footnote, figure-first frames `1 / 99 .. 99 / 99`; followed immediately by `3` unindexed Limitations slides `101–103` (`Appendix 0`) and `159` footnote-free indexed Appendix pages `104–262`: Appendix Cover (`Page 104`) + 5-Page Interactive Master Index (`Pages 105–109`) + `4` Chapter Summaries `S-01 .. S-04` (`Pages 110–113`) + `49` Visual Q&A & Chair-Primer Slides `A-01 .. A-49` (`Pages 114–162`) + `100` Conserved Main-Deck & Full-Plate Archive Slides `M-01 .. M-100` (`Pages 163–262`)), `0` Type 3 fonts, `0` Overfull/Underfull warnings, `100%` bidirectional hyperlinks. |
| **Whole Final PowerPoint (`4K` + `PPT 演讲者模式` Notes)** | [`final_defense_slides.pptx`](./final_defense_slides.pptx) | Native `16:9` (`13.333" × 7.5"`) PowerPoint deck with `4K UHD` visuals and Speaker Notes *(rebuild deferred until requested)*. |
| **Visual Appendix Q&A & Archive Transcript (`.md`)** | [`final_defense_appendix_qa_transcript_en.md`](./final_defense_appendix_qa_transcript_en.md) | Separate natural-English stage Q&A & archive transcript mapped 1-to-1 to Backup `Pages 101–262` (`Appendix 0` Limitations `101–103` + `S-01 .. S-04`, `A-01 .. A-49` & `M-01 .. M-100`). |
| **Native Wayland `PPT 演讲者模式` PDF Presenter (`v2.0`)** | [`present_defense.sh`](./present_defense.sh) · [`beamer_presenter/`](./beamer_presenter/README.md) | Zero-dependency native **CachyOS + Hyprland (`GTK 4.24` + `Poppler 26.10` + `hyprctl eval` Lua IPC)** dual-screen PDF presenter with clickable `S-01..S-04`, `A-01..A-49` & `M-01..M-100` bidirectional links, `1.3x` (`~40m`) verbatim timer, and `.pdfpc` v2 sidecar ([`final_defense_slides.pdfpc`](./final_defense_slides.pdfpc)). |
| **Whole Final Video (No Subtitles)** | [`final_defense_video_en.mp4`](./final_defense_video_en.mp4) | `1920x1080` Full HD `16:9` H.264 + AAC muxed with `en-US-AriaNeural` (`Aria`) `1.3X` audio (`-sn`, zero subtitles). |
| **Primary Defense Audio (`1.3X` Speed, `en-US-AriaNeural`)** | [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3) | Synthesized with `en-US-AriaNeural` (`Aria`) and pitch-preserving `1.3x` WSOLA time-scale (`atempo=1.3`, calibrated inside `39–41 min`). |
| **Unified Conversational Verbatim Transcript** | [`final_defense_transcript_en.md`](./final_defense_transcript_en.md) | Mentor-style conversational spoken script (`<= 24` words/sentence, `en-US-AriaNeural` calibrated at `1.3X` inside `39–41 min`) synchronized 1-to-1 across all `100` formal PDF pages (`1..100`). |

---

## Redesigned Deck Structure (`262` PDF Pages: `100` Formal + `3` Appendix 0 + `159` Indexed Appendix)

1. **PDF Pages `1–6` (Section 1: Opening & Unified Locality Primer — Cover + `1 / 99 .. 5 / 99`, `~2.7 min @ 1.3x`)**:
   - Title Cover + Pre-Silicon Speed Wall (`1 / 99`) + Three Simulation Bottlenecks (`2 / 99`) + Pre-RTL Chip Design Pipeline (`3 / 99`) + SRAM Cache vs. DRAM & `64B`/`128B` Cache-Line Primer (`4 / 99`) + Mattson Reuse Distance & Miss-Ratio Curves (`5 / 99`).
2. **PDF Pages `7–45` (`6 / 99 .. 44 / 99`, Part I · Thesis Chapter 5: `GPUsim` — `39` pages)**:
   - Expanded GPU Primers (`32`-thread SIMT warps, `SMSP` sub-cores & `6` scoreboards, shared line tag + `4×32B` sectors (`128B` line), why GPU warps cannot drop loops, Volta Tensor Cores & `23`-bit `SASS` control hints), Next-Event Engine & `210c`/`160c` L2 Lookahead, `514c` Tensor Core Tile, Warp Coalescing (`A[tid]`, `A[tid+8]`, `A[tid*32]`), Sectored L1/L2 Cache Fidelity (`4-bit MSHR`, `.EF` + store residency, `L2 Write-Validate`, `Base + 128k + 4t` spill interleaving, `TMA`), Coupled Two-Level `HRD–HOTL` (`HOTL` convertible triangle, `HRD` sibling refresh & max-gap law, line-volume clock, `5` integers/line, state-to-MRC readout with `M-100` 6-bundle worked trace, Ampere & Blackwell L1 knees), and **3 Ultra-Lean Evaluation Slides** (`42–44 / 99`).
3. **PDF Pages `46–72` (`45 / 99 .. 71 / 99`, Part II · Thesis Chapter 3: `Tab-RD` — `27` pages)**:
   - Progressive `The Simulated Memory System (1/2..2/2)` (`46–47 / 99`), Five Coupled Trace Fields & Prior Statistical Synthesis (`WEST`, `STM`, `HRD`, `Mocktails`), Tabular `GPT-2` Digit Generation (`Tab-IC` & `Tab-Base`), Binary `64B` vs. Base-10 Radix Mismatch (`+100B = 64B + 36B`) & Step-Function Miss Cost, `64`-Slot Symbolic Stack `RD` (`9`-request walkthrough, `64×64B = 4 KB` `94.7%` coverage), Two-Way Stack Selector & Packet Reconstruction, and **3 Lean Evaluation Slides** (`68–70 / 99`) + CPU Bridge (`71 / 99`).
4. **PDF Pages `73–97` (`72 / 99 .. 96 / 99`, Part III · Thesis Chapter 4: `VitaBeta` — `25` pages)**:
   - Two-Scale Macro (`SimPoint`, `BarrierPoint`, `LoopPoint`) vs. Micro (`VitaBeta`) CPU Sampling, `602.gcc` `>80%` Warm-Loop Redundancy, `<1.08×` Single-Instruction Wall & `26.4%` Cold `Re-SimPoint` Cuts, Ordered Transition Windows, Four-Stage Pipeline (`512`-entry `ROB` stall separation via frozen `ImputeFormer` or `0`-GPU `CPU 1D-TV`, expected `O(L)` `AR(1)-PELT`, `1,000K -> 250K` budget search), Single-Core `ChampSim` (`9.23×` on top of `SimPoint`, exact `1.0` prefetcher ranking), and 4-Core Full-System `gem5` (`23.9×` raw / `5.6×` on top of `LoopPoint`).
5. **PDF Pages `98–100` (`97 / 99 .. 99 / 99`, Dissertation Synthesis, Thank You & References — `3` pages)**:
   - Dissertation Synthesis (`97 / 99`), Thank You & Discussion (`98 / 99`), and 30-Entry Key Dissertation Bibliography (`99 / 99`).
6. **PDF Pages `101–103` (`Appendix 0`: Unindexed Chapter Limitations — `3` pages)**:
   - Unindexed `Part I Limitations` (`101`), `Part II Limitations` (`102`), and `Part III Limitations` (`103`) immediately after `References` (zero footlines, zero `X / 99` counter, zero `A-/S-/M-` code).
7. **PDF Pages `104–262` (`159`-Page Indexed Appendix — Zero Footnotes, Zero Denominator Shift)**:
   - **Pages `104–109`**: Appendix Divider (`104`) & 5-Page Interactive Master Index (`105–109`).
   - **Pages `110–113` (`S-01 .. S-04`)**: Chapter Summaries & Scope Transitions.
   - **Pages `114–162` (`A-01 .. A-49`)**: Cross-Thesis, Chair Primers, `GPUsim` (Thesis Ch. 5), `Tab-RD` (Thesis Ch. 3), and `VitaBeta` (Thesis Ch. 4) Visual Committee Q&A Matrices.
   - **Pages `163–262` (`M-01 .. M-100`)**: Complete Conserved Main-Deck, Storyboard & Restored Full-Plate Archive (`100%` Zero Blind Deletion with 1-click return links to main slides).

---

## Unified Two-Slide Oral Defense Q&A Package ([`qa_unified/`](./qa_unified/README.md))

| Deliverable | File | Details |
| :--- | :--- | :--- |
| **Unified Defense Q&A Slide PDF (`142` Pages)** | [`qa_unified/unified_defense_qa_slides.pdf`](./qa_unified/unified_defense_qa_slides.pdf) | `142` `16:9` HKUST / HKUST(GZ) / MICS Beamer pages (`1` Title Cover + `141` numbered frames across `67` two-slide Q&A modules: Slide 1 Self-Explanatory Visual Audit Table + Slide 2 `60–120s` Verbal Stage Answer, separated cleanly by Category I, II, and III title dividers). |
| **Category I — Human Determined Q&A** | [`qa_unified/01_HUMAN_DETERMINED_QA.md`](./qa_unified/01_HUMAN_DETERMINED_QA.md) | Strictly real committee questions asked by human reviewers (`DQ-1` / `Q1`: `GPUsim` locality baseline fairness across `Whole-Line 128B`, `Flat-32B`, `HRD`, `Warp-Tick`, and `Individual Cache Sims` vs. `Sectored HOTL`; complete 8-row audit table + `60–120s` verbal response). |
| **Category II — Self-Reviewed Q&A (Opening & Synthesis)** | [`qa_unified/02_OPENING_AND_SYNTHESIS_SELF_QA.md`](./qa_unified/02_OPENING_AND_SYNTHESIS_SELF_QA.md) | `OQ-1 .. OQ-5`: Unified dissertation scope, end-to-end preprocessing break-even ($n_{\mathrm{break}}$), engine `KIPS` vs. effective `MIPS`, `HRD` failure modes, confidentiality boundary, and two-axis accelerator law. |
| **Category II — Self-Reviewed Q&A (`GPUsim`, `Tab-RD`, `VitaBeta`)** | [`qa_unified/02a_GPUSIM_DEFENSE_QA.md`](./qa_unified/02a_GPUSIM_DEFENSE_QA.md) | Part I `GPUsim` (`18` modules), Part II [`02b_TABRD_DEFENSE_QA.md`](./qa_unified/02b_TABRD_DEFENSE_QA.md) (`12` modules), and Part III [`02c_VITABETA_DEFENSE_QA.md`](./qa_unified/02c_VITABETA_DEFENSE_QA.md) (`15` modules) — each with a self-explanatory comparison table + `60–120s` verbal response. |
| **Category III — Basic Concepts Q&A (`Q1–Q70`)** | [`qa_unified/03_BASIC_CONCEPTS_QA.md`](./qa_unified/03_BASIC_CONCEPTS_QA.md) | All `70` foundational architecture, instrumentation, simulation, OoO CPU, cache/DRAM, GPU, locality, ML, and optimization/statistics concepts compiled into `16` audit tables + `60–120s` verbal responses. |
| **Archival Historical Q&A Backup** | [`qa_backup_history/`](./qa_backup_history/README.md) | Untouched archival snapshot of all historical `qa_defense/*.md`, Python data slices, and synthesis scripts (while [`qa_defense/`](./qa_defense/README.md) remains 100% untouched below). |

---

## Separate Page-by-Page Oral Defense Q&A Package ([`qa_defense/`](./qa_defense/README.md))

| Deliverable | File | Details |
| :--- | :--- | :--- |
| **Determined Human Committee Q&A (`<= 120s` Short)** | [`qa_defense/DETERMINED_HUMAN_QA_SHORT.md`](./qa_defense/DETERMINED_HUMAN_QA_SHORT.md) | Standalone stage-ready short spoken answers (`<= 120s` verified `1X` podium pace, zero whiteboard appendices or tables). |
| **Determined Human Committee Q&A (Living)** | [`qa_defense/DETERMINED_HUMAN_QA.md`](./qa_defense/DETERMINED_HUMAN_QA.md) | Living deep-dive reference for probing human committee questions (`60s` podium answer + first-principles proofs, trace counterexamples, code-verified benchmarks, and scope boundaries). |
| **Adversarial Page-by-Page Review (`Pages 1–102`)** | [`qa_defense/ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md`](./qa_defense/ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md) | Deep technical review across all `102` individual pages with exact theorems, counterexamples, thesis citations, and scope boundaries. |
| **Companion `4K` Q&A PowerPoint Deck** | [`qa_defense/final_defense_qa_slides.pptx`](./qa_defense/final_defense_qa_slides.pptx) | `102` `4K UHD` slides with Examiner Question + numbered Candidate Answer + `1X / 1.5X / 2.5X` timestamps in **Speaker Notes**. |
| **Verbatim Spoken Q&A Transcript** | [`qa_defense/final_defense_qa_transcript_en.md`](./qa_defense/final_defense_qa_transcript_en.md) | Timestamped spoken Examiner Question + Candidate Answer across all `102` pages. |
| **Two-Voice Q&A Audio (`1X` Speed)** | [`qa_defense/final_defense_qa_audio_1x_en.mp3`](./qa_defense/final_defense_qa_audio_1x_en.mp3) | `1:38:59` (`5,938.8s`), two-voice Q&A (`en-GB-RyanNeural` Examiner + `en-US-AndrewMultilingualNeural` Candidate). |
| **Two-Voice Q&A Audio (`1.5X` Speed)** | [`qa_defense/final_defense_qa_audio_1.5x_en.mp3`](./qa_defense/final_defense_qa_audio_1.5x_en.mp3) | `1:05:59` (`3,959.2s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |
| **Two-Voice Q&A Audio (`2.5X` Speed)** | [`qa_defense/final_defense_qa_audio_2.5x_en.mp3`](./qa_defense/final_defense_qa_audio_2.5x_en.mp3) | `39:35` (`2,375.5s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |
| **70 Basic Concepts Quick-Fire Guide** | [`qa_defense/BASIC_CONCEPTS_QUICK_QA.md`](./qa_defense/BASIC_CONCEPTS_QUICK_QA.md) | `70` foundational architecture, binary-instrumentation (`Pin`, `NVBit`, `NCU`), CPU/GPU, cache, locality, ML, and statistics quick-checks. |
| **Basic Concepts Spoken Transcript** | [`qa_defense/final_defense_basic_qa_transcript_en.md`](./qa_defense/final_defense_basic_qa_transcript_en.md) | Timestamped spoken script for all `70` foundational gems (`1X: 41:24` \| `1.5X: 27:36` \| `2.5X: 16:34`). |
| **Basic Concepts Audio (`1X` / `1.5X` / `2.5X`)** | [`qa_defense/final_defense_basic_qa_audio_1x_en.mp3`](./qa_defense/final_defense_basic_qa_audio_1x_en.mp3) | `41:24` (`2,484.0s`, `1X`), [`27:36` (`1,656.0s`, `1.5X`)](./qa_defense/final_defense_basic_qa_audio_1.5x_en.mp3), and [`16:34` (`993.6s`, `2.5X`)](./qa_defense/final_defense_basic_qa_audio_2.5x_en.mp3) rapid-fire two-voice drills. |

---

## One-Command Rebuild

```bash
make          # Builds 262-page PDF + Aria 1.3X Audio + 1080p Video + 4K PPTX with Speaker Notes
make appendix # Rebuilds Appendix figures + Q&A transcript + 262-page PDF + 4K PPTX + .pdfpc + Audit (NO audio/video touched)
make present  # Launches native CachyOS + Hyprland GTK4 Beamer PDF Presenter (PPT 演讲者模式)
make pptx     # Rebuilds only final_defense_slides.pptx from PDF + transcripts
make qa       # Builds separate 102-page Q&A transcript + 3-speed audios + 4K Q&A PPTX
make basic-qa # Builds separate 70-gem Basic Concepts transcript + 3-speed audios
```
