#!/usr/bin/env python3
"""
Assemble and validate the standalone V6 Appendix Transcript:
  Output: `presentation/final_defense/final_defense_appendix_qa_transcript_en.md`

Covers PDF Pages 101..N_TOTAL in 1-to-1 sync with `final_defense_slides.pdf`
(100 formal pages + 3 unindexed Appendix-0 Limitations + 159 indexed Appendix pages = 262 total pages):
  - Pages 101..103: Appendix 0 — Unindexed Part I, Part II & Part III Limitations
  - Page 104: Appendix Section Divider
  - Page 105: Interactive Master Index (1/5) — S-01..S-04, A-01..A-07 & A-08..A-23, A-48..A-49
  - Page 106: Interactive Master Index (2/5) — A-24..A-34 & A-35..A-47
  - Page 107: Interactive Master Index (3/5) — Extended Main-Deck Archive M-01..M-33
  - Page 108: Interactive Master Index (4/5) — Storyboard & Formula-Plate Archive M-34..M-63
  - Page 109: Interactive Master Index (5/5) — Restored Full-Plate & Cut-Slide Archive M-64..M-100
  - Pages 110..113: S-01..S-04 Chapter Summaries & Scope Transitions
  - Pages 114..162: A-01..A-49 Visual Q&A & Chair-Primer Matrices (shards in slides/appendix/)
  - Pages 163..262: M-01..M-100 Conserved Main-Deck Visual & Ablation Archive
    (titles and main-deck return slides parsed live from slides/appendix/part0_migrated_main.tex)
"""

from __future__ import annotations

import re
from pathlib import Path

FINAL_ROOT = Path(__file__).resolve().parents[1]
APPENDIX_DIR = FINAL_ROOT / "slides" / "appendix"
MIGRATED_TEX = APPENDIX_DIR / "part0_migrated_main.tex"
OUT_MD = FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md"

N_FORMAL = 100
N_APP0 = 3
LIM_FIRST = N_FORMAL + 1              # 101..103
APP_COVER = LIM_FIRST + N_APP0        # 104
APP_FIRST = LIM_FIRST                 # 101
N_INDEX = 5                           # 105..109
S_FIRST = APP_COVER + 1 + N_INDEX     # 110..113
A_FIRST = S_FIRST + 4                 # 114..162
N_A = 49
M_FIRST = A_FIRST + N_A               # 163..262
N_M = 100
N_TOTAL = M_FIRST + N_M - 1           # 262
N_APPENDIX = N_TOTAL - N_FORMAL       # 162
SHARD_A_FIRST = 136                   # A-01 page number used inside V5.1 shard files

SHARDS = [
    "transcript_a01_a09.md",
    "transcript_a10_a14.md",
    "transcript_a15_a20.md",
    "transcript_a21_a28.md",
]


def build_header_doc(n_m: int, n_total: int, n_app: int) -> str:
    return f"""# PhD Final Defense — Visual Appendix Q&A & Archive Stage Transcript (`S-01`–`S-04`, `A-01`–`A-{N_A:02d}` & `M-01`–`M-{n_m:02d}`)

- **Candidate:** Chengao SHI (`HKUST` ECE & `HKUST(GZ)` Microelectronics Thrust)
- **Deck Mapping:** Appended directly after Formal Page `{N_FORMAL}` (`Key References`, Slide `{N_FORMAL - 1} / {N_FORMAL - 1}`) in `final_defense_slides.pdf` (**PDF Pages `{APP_FIRST}`–`{n_total}` = `{n_app}` backup pages: `{N_APP0}` unindexed Limitations + `{n_app - N_APP0}` indexed Appendix pages**)
- **Presenter View & `.pdfpc`:** Every `Question` and spoken stage explanation below is embedded into `final_defense_slides.pdfpc` (`Pages {APP_FIRST}–{n_total}`). Use Pages `{APP_COVER + 1}`–`{APP_COVER + N_INDEX}` (Master Index 1/5–5/5) to jump directly to any summary, Q&A matrix, or conserved archive slide.
- **Structure:**
  - **Pages `{LIM_FIRST}`–`{LIM_FIRST + N_APP0 - 1}` (Appendix 0):** Unindexed Part I (`GPUsim`), Part II (`Tab-RD`), and Part III (`VitaBeta`) Limitations
  - **Pages `{APP_COVER}`–`{APP_COVER + N_INDEX}`:** Appendix Section Divider (`{APP_COVER}`) & Five-Page Interactive Master Navigation Index (`{APP_COVER + 1}`–`{APP_COVER + N_INDEX}`)
  - **Pages `{S_FIRST}`–`{S_FIRST + 3}` (`S-01`–`S-04`):** Part I/II/III Chapter Summaries & Scope Transitions
  - **Pages `{A_FIRST}`–`{A_FIRST + N_A - 1}` (`A-01`–`A-{N_A:02d}`):** Cross-Thesis, Chair Primers, `GPUsim` (Thesis Ch. 5), `Tab-RD` (Thesis Ch. 3) & `VitaBeta` (Thesis Ch. 4) Visual Q&A Evidence Matrices
  - **Pages `{M_FIRST}`–`{M_FIRST + 32}` (`M-01`–`M-33`):** Conserved Main-Deck Visual, Derivation & Ablation Archive
  - **Pages `{M_FIRST + 33}`–`{M_FIRST + 62}` (`M-34`–`M-63`):** Storyboard & Formula-Plate Archive
  - **Pages `{M_FIRST + 63}`–`{n_total}` (`M-64`–`M-{n_m:02d}`):** Restored Full-Plate & Cut-Slide Archive (zero blank or faded step panels)

---
"""


def build_front_matter(n_m: int, n_app: int) -> str:
    return f"""## PDF Page {LIM_FIRST} (Appendix 0 · Part I: GPUsim) — Part I Limitations

**Question:** What are the main scope boundaries and throughput/accuracy limits of Part I (GPUsim, Thesis Chapter 5)?

Part one has three clear scope limits. First, stall jumps pay off when warps wait together, so overlapped FlashInfer and CUTLASS run near three hundred KIPS, still ten times faster. Second, unmodeled port contention lifts overlapped error slightly, keeping overall IPC error under ten percent. Third, sweeping a hundred cache and DRAM designs on ten-million-request traces takes weeks, motivating Part two's ten-times-shorter synthesis.

## PDF Page {LIM_FIRST + 1} (Appendix 0 · Part II: Tab-RD) — Part II Limitations

**Question:** What are the training cost, large-L1 latency floor, and CPU-microarchitecture scope limits of Part II (Tab-RD, Thesis Chapter 3)?

In column one, under three GPU hours per trace pays off across many sweeps, whereas single-run suites favor fast statistical HRD. In column two, once larger L1 caches hold the working set, uniform arrival pacing removes compute gaps and lifts read latency. In column three, memory-only packets lack branches, register dependencies, and cold strides for out-of-order cores and prefetchers, motivating Part three.

## PDF Page {LIM_FIRST + 2} (Appendix 0 · Part III: VitaBeta) — Part III Limitations

**Question:** What are the workload uniformity, IPC-anchoring, and hardware-scope limits of Part III (VitaBeta, Thesis Chapter 4)?

Part three has four clear scope limits. In panel a, uniform tiled kernels lack phase shifts, and very small L1 caches require fresh profiling. Panel b shows IPC-only anchoring can miss rare server TLB walks or LU coherence traffic. Neural mode needs two runs in panel c, and GPU warp barriers in panel d require GPUsim.

## PDF Page {APP_COVER} (Appendix Cover · Overview) — Chapter Summaries, Committee Q&A & Extended Archive

**Question:** Appendix Section Divider — Summaries (S-01 to S-04), Q&A Matrices (A-01 to A-{N_A:02d}), and Extended Archive (M-01 to M-{n_m:02d}).

Thank you to the committee for your attention during the main presentation. Our {n_app} backup slides begin with three chapter-limitation slides, a five-page interactive index, and four chapter summaries. Next come forty-nine visual Q&A and chair-primer matrices alongside {n_m} conserved derivation, ablation, and full-plate slides. Please let me jump directly to whichever topic you would like to examine first.

## PDF Page {APP_COVER + 1} (Appendix Index 1/5 · Navigation) — Summaries (S-01 to S-04), Primers (A-01 to A-07) & GPUsim Q&A (A-08 to A-23, A-48 to A-49)

**Question:** Quick-Jump Master Index (1/5) — Chapter Summaries (S-01–S-04), Cross-Thesis Primers (A-01–A-07), and GPUsim Q&A (A-08–A-23, A-48–A-49).

This first index page lists our four chapter summaries at the top left, seven cross-thesis primers in the middle, and two live GPUsim Q&A addenda below. On the right, items A-08 through A-23 organize sixteen Part I GPUsim calibration, locality, and adversarial Q&A slides from Thesis Chapter 5. Header pills jump directly across all five index pages.

## PDF Page {APP_COVER + 2} (Appendix Index 2/5 · Navigation) — Tab-RD Q&A (A-24 to A-34) & VitaBeta Q&A (A-35 to A-47)

**Question:** Quick-Jump Master Index (2/5) — Tab-RD Q&A (A-24–A-34) and VitaBeta Q&A (A-35–A-47).

This second index page covers twenty-four Part II and Part III visual Q&A matrices. Items A-24 through A-34 on the left cover Tab-RD synthesis, privacy, and set-associative queueing in Thesis Chapter 3. Items A-35 through A-47 on the right cover VitaBeta portability, concatenation safety, and four-core coherence in Thesis Chapter 4.

## PDF Page {APP_COVER + 3} (Appendix Index 3/5 · Navigation) — Extended Main-Deck Visual & Ablation Archive (M-01 to M-33)

**Question:** Quick-Jump Master Index (3/5) — Extended Main-Deck Visual & Ablation Archive (M-01–M-33).

This third index page preserves detailed ablations, per-suite breakdowns, CDFs, and full derivations condensed from the main talk. Items M-01 through M-15 on the left cover the overview and Part I GPUsim in Thesis Chapter 5. Items M-16 through M-33 on the right cover Part II Tab-RD in Chapter 3 and Part III VitaBeta in Chapter 4.

## PDF Page {APP_COVER + 4} (Appendix Index 4/5 · Navigation) — Storyboard & Formula-Plate Archive (M-34 to M-63)

**Question:** Quick-Jump Master Index (4/5) — Storyboard & Formula-Plate Archive (M-34–M-63).

This fourth index page lists thirty full-content architecture and mathematical plates migrated from the main deck. Items M-34 through M-58 cover GPUsim and sectored HOTL, while M-46 through M-63 cover Tab-RD and VitaBeta. Every plate preserves 100 percent unmasked content and returns to its main-deck slide in one click.

## PDF Page {APP_COVER + 5} (Appendix Index 5/5 · Navigation) — Restored Full-Plate & Cut-Slide Archive (M-64 to M-{n_m:02d})

**Question:** Quick-Jump Master Index (5/5) — Restored Full-Plate & Cut-Slide Archive (M-64–M-{n_m:02d}).

This fifth index page restores thirty-seven unmasked full-canvas plates and cut main-deck slides across M-64 through M-{n_m:02d}. Items M-64 through M-80 cover the cross-thesis overview and Part I GPUsim in Thesis Chapter 5. Items M-81 through M-{n_m:02d} cover Part II Tab-RD, Part III VitaBeta, and conserved setup and worked-trace plates.

## PDF Page {S_FIRST} (Appendix S-01 · Part I: GPUsim) — Part I Summary & Transition to Memory & CPU Simulation

**Question:** Can you summarize Part I (Thesis Chapter 5, GPUsim) and how it transitions to Parts II and III?

Two bottlenecks slow GPU simulation: roughly 80 percent idle SM stalls and unmodeled 4-by-32-byte sector caches. Legacy cycle-stepped queues crawl at 12.5 to 54 KIPS, while naive cache models err by 44 to 84 percent. GPUsim uses static 1-to-15-cycle compiler stalls and 160-to-210-cycle L2 lookahead to jump idle stalls deterministically. Online O(1)-per-access sectored HOTL pairs a coalesced volume clock with five shadow integers to evaluate MRCs in O(B) bin steps. Across three parameterized kernel families at 84-SM parity, GPUsim reaches 552.6 KIPS, a 21.3x speedup. Across 625 Ampere and Blackwell workloads, elapsed IPC error is 9.2 to 9.9 percent, and sectored HOTL stays within 0.44 points.

## PDF Page {S_FIRST + 1} (Appendix S-02 · Part II: Tab-RD) — Tab-RD Scope Boundary, Synthesis Cost, and Motivation for Part III

**Question:** What are Tab-RD's scope boundaries and synthesis costs, and why does Part III move to real instruction pruning?

Tab-RD targets confidentiality-preserving memory sweeps across a strict client-vendor IP boundary. On-premise GPT-2 plus a 64-slot stack exports 1-million-request memory traces with zero binary or virtual-address exposure. Fitting and generating one 21-token trace takes 2 hours and 43 minutes on a client A100 GPU, costing external vendors zero GPU time. However, refitting across 100 internal traces exceeds 270 GPU hours, and uniform IC=t pacing leaves a 4.80-microsecond latency floor at 8 to 16 KB. Memory-only packets also omit branches, ROB dependencies, and spatial strides needed by hardware prefetchers. Therefore, Part III introduces VitaBeta to prune real out-of-order CPU execution with zero per-trace GPU retraining, reaching 9.23x single-core and 23.9x multi-core speedup.

## PDF Page {S_FIRST + 2} (Appendix S-03 · Part II: Tab-RD) — Part II Summary: Memory Workload Synthesis (Tab-RD)

**Question:** Can you summarize Part II (Thesis Chapter 3, Tab-RD) and its multi-level memory accuracy?

Tab-RD replaces private 10-million-request traces with synthetic 1-million-request traces for external uncore exploration. Naive 19-token Tab-Base corrupts decimal address digits, raising active L1 miss ratio by 149.3 percent. Naive 27-token Tab-IC spends 8 tokens per row on timestamps, diluting attention and draining queues by 22.8 percent. Tab-RD instead predicts two-digit LRU stack slots up to depth 64 in 21 tokens, cutting causal pairs by 39 percent. Depth 64 captures 94.7 percent of reuses on Path 1, while Path 0 keeps cold GPT-2 seeds. Across 12 SPEC CPU2017 workloads, Tab-RD cuts active small-L1 miss MAE to 0.020, 6.2x below HRD. Four-kilobyte local L2 error drops to 4.9 percent versus 96.7 percent for HRD, with 2.72-microsecond active read-latency MAE.

## PDF Page {S_FIRST + 3} (Appendix S-04 · Part III: VitaBeta) — Part III Summary: Out-of-Order CPU Trace Pruning (VitaBeta)

**Question:** Can you summarize Part III (Thesis Chapter 4, VitaBeta) and its out-of-order CPU trace pruning results?

SimPoint and LoopPoint still leave 400M to 500M instruction slices where over 80 percent repeats warm steady loops. Prior single-metric filters stall below 1.08x speedup, while 50 disconnected 1M cuts hit 26.4 percent cold-LLC error. VitaBeta solves this with a four-stage pipeline anchored by 512-entry ROB commit batch rates. Stage 1 extracts 12-D locality features and ROB rates, and Stage 2 scores shifts via O(W·C) neural routers or practical O(L) CPU 1D-TV. Stage 3 runs expected linear-time AR(1)-PELT at 96.8 percent boundary fidelity, and Stage 4 selects contrast-sized warm windows. Across 504 single-core runs, VitaBeta reaches 9.23x speedup at 5.47 percent IPC error and 2.97 percent latency error. It also preserves exact 1.00 prefetcher ranking and achieves 23.9x speedup on 4-core full-system gem5.
"""


MIGRATED_NOTES: dict[str, str] = {
    "M-01": "This archival diagram shows the complete mathematical mapping across all three thesis parts. GPUsim updates coupled shared line tags and 32-byte sectors across 128-byte lines in O(1) time per access across an O(N) pass. Tab-RD encodes 64-slot 64-byte stack depths, and VitaBeta recovers per-instruction stalls across ROB commit batches.",
    "M-02": "This four-panel comparison contrasts an in-order SIMT GPU sub-core against a speculative out-of-order CPU core. GPU sub-cores omit branch speculation, register renaming, and ROBs, relying on six scoreboards. Dropping coupled warps deadlocks BAR.SYNC barriers and corrupts shared L1 state.",
    "M-03": "Pre-Volta GPUs shared one program counter per warp and used operand-collector queues. Post-Volta Ampere and Blackwell SMs give each thread an independent PC and 23 compiler control bits. A two-bank register file plus register reuse cache feeds operands deterministically.",
    "M-04": "GPUsim combines conservative Chandy-Misra parallel discrete-event simulation with Higher-Order Theory of Locality. Minimum L2 hit latency provides an O(1) stall-jump lookahead floor across parallel SMs. Simultaneously, O(1)-per-access five-integer shadow records extend Denning-Ding footprint math to sectored GPU caches.",
    "M-05": "This four-panel taxonomy contrasts cycle-driven shift arrays, unit-tick event heaps, and scalar locality models against GPUsim. Combining compiler-guided O(1) stall jumps, L2 lookahead, and O(1)-per-access sectored HOTL delivers fast cycle timing and online MRCs together.",
    "M-06": "These three pseudocode loops contrast legacy cycle ticking against GPUsim's next-event loop. Cycle-driven engines iterate over every clock, every SM, every sub-core, and every warp queue. GPUsim jumps in O(1) per SM-wide stall directly to the minimum readiness or DRAM fill timestamp.",
    "M-07": "This reference table lists all five shared-L2 transaction classes and their causal lookahead bounds. Clean hits, full-sector write-validate hits, sector misses, atomic operations, and evictions all respect the physical L2 hit floor. Multi-SM O(log P) min-heap synchronization adds only 1.37 percent runtime overhead.",
    "M-08": "CuTe layout algebra maps logical tensor shapes and strides onto linear memory offsets before RTL design. Paired 32-lane bit slicing determines how warp addresses coalesce across 128-byte cache lines, shared line tags, and 32-byte sectors.",
    "M-09": "NVIDIA CUTLASS eliminates shared-memory bank conflicts using bitwise XOR address swizzling over F2. XORing row bits into column bank indices makes every row and column permutation bijective. GPUsim models exact XOR swizzled bank conflicts in a single bit-matrix step.",
    "M-10": "This two-panel L1 reference plate pairs 4-bit per-sector MSHRs on the left with streaming dot-EF insertion and written-sector residency on the right. In the main deck, we unpacked these mechanisms onto Slides 30 and 31 for clarity.",
    "M-11": "This closure audit traces the exact 64-bin logarithmic reuse-time histogram updates across our six-bundle, 12-sector GPU trace. Coupled path-max gaps assign Line A sectors to their exact eviction bins in O(1) per access. All 63 non-straddling bins evaluate analytically in O(B) steps with zero quantization drift.",
    "M-12": "This ablation isolates each component of GPUsim's sectored locality model on SM86 and SM120. Removing tag-sector coupling or the coalesced volume clock raises MRC error above 15 percentage points. Combining all components brings L1 sweep MAE down to 0.44 and 0.41 points.",
    "M-13": "This hardware ablation removes microarchitectural fidelity features one by one across 625 workloads. Disabling full-sector L2 Write-Validate, 4-bit sector MSHRs, or local spill interleaving doubles cache and IPC error. Full calibration keeps elapsed IPC error at 9.2 percent on Ampere and 9.9 percent on Blackwell.",
    "M-14": "These scatter plots and cumulative distribution curves cover all 625 workloads across RTX 3090 Ti and RTX 5090. Over 85 percent of kernels fall within 15 percent of silicon Nsight Compute elapsed cycles. Remaining outliers stem from dual-issue overlap and async TMA port contention.",
    "M-15": "This per-suite breakdown covers all six GPU suites totaling 625 workloads: SOL-ExecBench L1, L2, and Quant, FlashInfer, CUTLASS 3.x, and SimBench. Overall elapsed IPC error averages 9.2 percent on Ampere and 9.9 percent on Blackwell.",
    "M-16": "This plate illustrates Root Cause 2: why uniform per-digit cross-entropy clashes with 64-byte cache blocks. A +1-byte offset and a +200-byte block jump incur identical one-quarter token loss, despite opposite cache hit outcomes.",
    "M-17": "This worked reconstruction plate traces request t=4 through Tab-RD's 64-slot stack and two-way address mux. Predicting depth RD=3 bypasses noisy address 3,872, restores exact block 57 at address 3,672, and promotes block 57 to MRU.",
    "M-18": "This three-panel plate compares single-thread SimPoint 15-D random projection, inter-barrier BarrierPoint, and multi-threaded LoopPoint. Because each sampled slice still spans 400M to 500M instructions and takes roughly five hours, VitaBeta prunes redundant warm loops inside each slice.",
    "M-19": "This combined preliminary study pairs Constable's 1.06x-to-1.08x load-elimination Amdahl wall from Thesis Table 4.1 with Re-SimPoint sub-window warmup blowup. Cutting a 500M slice into 50 disconnected 1M snippets leaves only 50,000 warmup instructions per cut, pushing GAP cold-LLC error to 26.4 percent.",
    "M-20": "This unmasked Stage 3 plate pairs expected O(L) AR(1)-PELT trend segmentation with a real bfs-8 cache-warming ramp. Fitting local linear trends instead of flat means avoids false staircase cuts during gradual warmup while catching sharp phase boundaries at 96.8 percent accuracy.",
    "M-21": "This conceptual diagram links VitaBeta's core algorithms to masked stall recovery, practical O(L) 1D-TV smoothing, and trend changepoint detection. Self-supervised router attention separates ROB commit bursts using 64-byte reuse distances. Five-prefix-sum AR(1)-PELT isolates true working-set shifts in expected O(L) time.",
    "M-22": "This table lists all 12 architecture-agnostic Stage-1 features extracted during our single profiling pass. Features cover instruction mix, branch behavior, address strides, and 1-based 64-byte data and instruction LRU stack depths. Per-slice Z-score normalization aligns diverse workloads onto zero mean and unit variance.",
    "M-23": "This derivation shows how batch-average consistency constrains per-instruction stall recovery across ROB commit batches. Pairing observed commit batch rates with 15 percent feature masking makes per-instruction stalls identifiable. Low-rank O(W·C) router attention keeps complexity linear in context length.",
    "M-24": "This unmasked Stage 2a plate shows frozen ImputeFormer taking strictly 12-dimensional trace features as input while batch rates supervise only the consistency loss. One 30-minute zero-shot pass on bfs-10 weights achieves 3.70 percent no-prefetch IPC error and 4.32 percent across four prefetcher configs.",
    "M-25": "Stage 2b replaces neural inference with Condat's exact convex 1D total-variation solver running in practical O(L) time on CPU. Total variation flattens high-frequency ROB commit jitter while preserving sharp step jumps at phase boundaries. It requires zero GPUs and achieves 2.78 percent IPC error at 4x no-prefetch pruning.",
    "M-26": "This plate gives the complete five-tuple prefix-sum algebra and dynamic programming recursion for AR(1)-PELT. Maintaining five running sums evaluates any candidate segment fit in O(1) time per candidate. PELT pruning reduces expected segmentation time across regular phase shifts to O(L).",
    "M-27": "Cross-suite transfer experiments train ImputeFormer on disjoint benchmark families and test on unseen suites. Leaving out SPEC, GAP graph, or server suites shifts IPC error by less than 0.25 percentage points. One-time profiling breaks even by the second hardware configuration.",
    "M-28": "This eight-backbone and changepoint ablation compares ImputeFormer and practical O(L) 1D-TV against 1D-CNN, BiLSTM, SAITS, TimesNet, and TimeMixer. Attention backbones and CPU 1D-TV cut cache miss error 3x compared to local convolutions. Boundary-weighted accuracy reaches 96.8 percent at 2x and 95.4 percent at 4x.",
    "M-29": "These boxplots show per-trace error quartiles across all 126 single-core BERTI traces at 2x, 4x, and 10x pruning. Interquartile spreads remain tightly concentrated below 6 percent across all three compression ratios. Consolidated wall-clock replay speedup reaches 9.23x at 10x pruning.",
    "M-30": "This restored Thesis Figure 4.6 benchmark adds 2x suite-level IPC and speedup bars—GAP 4.04 percent, SPEC06 2.50 percent, SPEC17 2.25 percent, and Server 1.37 percent—alongside 4x and 10x. Consolidated 504-run IPC error averages 3.46, 4.32, and 5.47 percent, with 2.18 percent TimeMixer-AR at 2x and 2.78 percent CPU-only at 4x.",
    "M-31": "This prefetcher primer explains spatial L2C Bingo, local-delta L1D BERTI, and path-confidence L2C SPP alongside unbiased profiling. Profiling with prefetchers turned off avoids biasing retained windows toward any single predictor's hits. Worst-case 0.65-point pairwise drift stays 10.3x smaller than the 6.70-point true gap.",
    "M-32": "This sensitivity plate pairs direct 4x ChampSim replay at 48-kilobyte L1D and 512-kilobyte L2 with analytical capacity-scaling projections from 16 kilobytes to 2 megabytes. Projected IPC and miss errors stay below 8.6 percent at 16 kilobytes and fall to 2.4 percent at 2 megabytes.",
    "M-33": "Evaluating ten managed JVM, Node.js, and PHP-FPM server traces keeps IPC error at or below 3.96 percent. Including one-time profiling, a 504-run campaign drops from 78.7 cluster hours down to 19.3 hours.",
    "M-34": "This hierarchy plate follows a kernel from threads to warps, thread blocks, and SMs on the silicon die. An RTX 3090 Ti has 84 SMs and an RTX 5090 has 170. All SMs reach a shared sectored L2 through 32-byte links.",
    "M-35": "This datapath plate opens one post-Volta SM into four in-order sub-cores, each with a warp scheduler, register file, math pipes, and tensor core. Resident registers let a stalled warp be replaced in zero cycles.",
    "M-36": "This table compares GPUsim with GPGPU-Sim, Accel-Sim, MICRO 2025, event-tick MGPUSim, NVArchSim, and GPU reuse-distance models. Prior cycle-driven tools run at roughly 1 to 54 KIPS. GPUsim combines O(1) stall jumps, sector MSHRs, hardware TMA, and online sectored MRCs at 552.6 KIPS geomean across three kernel families.",
    "M-37": "This reference plate gives the complete 23-bit SASS control prefix and six-scope readiness equations unpacked onto Slides 24 and 25. Bit-sliced wait masks, 1-to-15-cycle stalls, and barrier indices feed O(1)-per-issue readiness updates across every warp.",
    "M-38": "This complete ring walkthrough compares all three warp coalescing strides across 128-byte cache lines and 32-byte sectors. Contiguous A of tid fills four sectors under one shared line tag, while shifting by eight floats straddles two line tags across four sectors with zero waste. Striding by thirty-two floats scatters lanes across thirty-two line tags and uses only four bytes of each 32-byte sector.",
    "M-39": "This datapath plate gathers the store and copy mechanisms of one SM. Full-sector write-validate avoids 96-byte DRAM reads on 32-byte sector overwrites, an 8-cycle store coalescer merges partial writes, and TMA byte counters wake warps exactly.",
    "M-40": "This reference plate preserves the analytical bridge comparing O(log M)-per-access Olken stack trees, scalar warp clocks, and O(1)-per-access sectored volume-clock HOTL. Five-integer shadow records evaluate sectored MRCs in one O(N) pass plus O(B) readout within 0.44 points at under 2.1 percent overhead.",
    "M-41": "This primer plate gives the exact mathematical definitions of LRU stack distance, Mattson inclusion, and balanced tree update cost. Maintaining O(log M) tree updates per access across 50.2 million sector touches slows simulation ten to twenty times.",
    "M-42": "This plate presents the Denning-Ding summation linking O(1)-per-access reuse-time histograms to window footprint and finite-difference miss ratios. Evaluating 63 non-straddling logarithmic bins analytically in O(B) time keeps footprint inversion fast and monotone.",
    "M-43": "This plate states the coupled tag-and-sector survival criterion and the intra-warp lane permutation envelope for GPU caches. Bounding 32-lane ordering spread avoids thirty-two separate per-lane stacks while holding curve spread below 0.40 points.",
    "M-44": "This plate gives the coalesced volume-clock recurrence, O(1)-per-access five-integer max-gap state updates, and binomial set-associative projection. Advancing time by distinct lines per warp eliminates scalar tick compression across variable-width bursts.",
    "M-45": "This table records every volume timestamp and max(old, ΔV) sector gap update across all six warp bundles and 12 sector accesses of our worked trace. Coupled sector state reproduces 11 of 12 exact sector misses.",
    "M-46": "This plate compares scalar row lengths across 19-token Tab-Base, 21-token Tab-RD, and 27-token Tab-IC alongside workload-cloning CPU baselines HRD and STM. Replacing 8-digit IC with two-digit RD cuts causal attention pairs by 39 percent from 378 to 231.",
    "M-47": "This workflow plate shows the full Tab-RD pipeline across a client-vendor IP boundary. On-premise GPT-2 trains on 21-token intra-row sequences from a 10-million-request trace and exports a 10x-shorter 1-million-request trace for unmodified gem5.",
    "M-48": "These curves compare L1 miss ratios of real and synthetic traces across scaled cache sizes from 128 bytes to 16 kilobytes. Tab-RD keeps active small-L1 mean absolute error at 0.020, 6.2x lower than HRD and 6.8x lower than STM.",
    "M-49": "This per-benchmark view breaks L1 miss-ratio error down across all twelve SPEC CPU2017 workloads. Tab-RD beats the HRD workload-cloning baseline on nine of twelve benchmarks at 0.142 MAE excluding deepsjeng.",
    "M-50": "Local L2 miss ratio divides L2 misses by L1 misses to test whether locality survives L1 filtering. At 4 kilobytes, Tab-RD keeps local L2 miss error at 4.9 percent versus 96.7 percent for HRD.",
    "M-51": "This plate reports DDR3 read-latency error across cache sizes and benchmarks. Tab-RD achieves 2.72-microsecond MAE across 128B to 2KB and 1.37 microseconds up to 1KB, while uniform ΔIC=1 pacing creates a 4.80-microsecond floor at 8 to 16KB.",
    "M-52": "This bridge plate pairs Tab-RD's three Thesis Section 6.3 scope limits with VitaBeta's two CPU evaluation targets. Single-core ChampSim models Hashed Perceptron and BERTI, Bingo, and SPP on 126 64B traces, while 4-core full-system gem5 runs SkyLake and Ruby MESI on OpenMP NPB.",
    "M-53": "SimPoint and LoopPoint already select 400M to 500M instruction slices, yet one slice still takes roughly five hours at 30 KIPS. VitaBeta therefore prunes warm loops inside each slice and feeds unmodified simulators.",
    "M-54": "This plate preserves the Stage 4 cliff-proportional half-width formula, 32-instruction guard median, 256-instruction ROB floor, and O(m log m · log(1/ε)) bisection over global scale lambda. Monotone merged coverage hits any target pruning ratio within 2 percent in roughly twenty steps.",
    "M-55": "This full three-column SM sub-core floorplan contrasts Accel-Sim's 40 pipe latch arrays and MICRO'25's per-cycle stall decrements against GPUsim. O(1)-per-PC control tables and O(1)-per-issue readiness timestamps eliminate empty-cycle polling.",
    "M-56": "This formal derivation states GPUsim's Fill-before-Request-before-Wake min-heap ordering and 210-cycle Ampere lookahead floor. Clamping SM 0 at 390 and SM 1 at 430 preserves exact MSHR merges and 646-cycle wakeup.",
    "M-57": "This detailed six-phase trace in Thesis Table 5.3 maps every hex PC across a 514-cycle Ampere BF16 Tensor Core tile. Twelve issues and eight jumps skip 502 stalled cycles with zero error, saving 38,152 shifts.",
    "M-58": "This plate gives the formal bit-sliced shared line tag and four-sector 128-byte line lookup alongside the DEPBAR.LE FIFO countdown equation. Each async operation counts missed 32-byte sectors to zero and wakes at F[K minus cnt].",
    "M-59": "This matrix reproduces Thesis Table 3.9 in full across all twelve SPEC CPU2017 benchmarks and eight reuse-distance cutoffs. Cumulative coverage rises from 28.9 percent at depth 0 to 94.7 percent at depth 64.",
    "M-60": "This complete benchmark table lists application domains, 64-slot coverage, and reference L1 miss ratios across all twelve SPEC CPU2017 workloads. Each workload skips 10B instructions, profiles 10M requests, and replays 1M across 96 gem5 runs.",
    "M-61": "This four-panel plate contrasts intra-slice working-set phases against isolated instruction dropping, disconnected snippets, and ordered transition windows. Skipping steady warm loops preserves warm tags, TLBs, and locked prefetcher strides into Window 2.",
    "M-62": "This specification plate records all four VitaBeta stage times, loss functions, and BIC penalties. Setup totals 4.92 hours with frozen ImputeFormer or 4.42 hours with practical O(L) CPU 1D-TV, amortizing across every downstream config.",
    "M-63": "This plate contrasts offline 64-byte window concatenation in ChampSim against live four-core full-system execution in gem5. Synchronized PC-and-delta-instruction markers advance all four Skylake cores to shared MESI warmup before timed replay.",
    # V5 Restored Full-Plate & Cut-Slide Archive (M-64 .. M-96)
    "M-64": "This conserved speed-wall chart compares silicon execution against open academic cycle simulators across both GPUs and out-of-order CPUs. A five-to-twenty-minute silicon workload stretches into weeks or years at 2-to-180 kiloinstructions per second, motivating all three locality pillars.",
    "M-65": "This full opening plate contrasts cycle-level GPU simulators at a few thousand instructions per second against memory and out-of-order CPU simulation throughput. Crossing that six-order-of-magnitude gap without losing cycle accuracy motivates tailoring reuse-distance locality to each simulator bottleneck.",
    "M-66": "This full primer plate aligns standard 64-byte CPU cache lines alongside 128-byte sectored GPU cache lines and Mattson stack reuse distance. Counting distinct intervening blocks predicts capacity hits across every cache size from one locality pass when hardware geometry matches the stack unit.",
    "M-67": "This three-column plate contrasts the primary simulation bottlenecks across GPUs, proprietary memory hierarchies, and speculative out-of-order CPUs. It pairs 80-percent idle GPU stalls, non-exportable 10-million-request memory traces, and over-80-percent redundant CPU loop plateaus on one canvas.",
    "M-68": "This full three-panel plate places all three simulation bottlenecks side by side: idle GPU stall ticks, proprietary memory trace sharing, and redundant CPU steady loops. Each bottleneck breaks naive flat reuse distance for a distinct hardware reason, defining the design boundary for GPUsim, Tab-RD, and VitaBeta.",
    "M-69": "This twelve-cell dissertation roadmap unifies target bottlenecks, simulator speedups, and locality foundations across Chapters 5, 3, and 4. It shows how sectored volume clocks, 64-byte reuse stacks, and ROB-coupled phase windows validate across 770 total workloads.",
    "M-70": "This full trilogy architecture map connects five-integer sectored GPU locality, privacy-preserving tabular reuse-distance synthesis, and reorder-buffer-anchored CPU trace pruning. Viewing all three pipelines together shows how one locality invariant adapts cleanly across live stepping, synthetic trace generation, and trace compression.",
    "M-71": "This reference plate restores Thesis Tables 2.2 and 2.3 to disambiguate overloaded symbols such as b_t, capital B, and zero-based versus one-based reuse distance. It also positions GPUsim, Tab-RD, and VitaBeta against statistical trace synthesis, region sampling, and machine-learning cycle predictors across chapters.",
    "M-72": "This plate contrasts independent private-cache CPU cores in Parts II and III against tightly coupled warps inside one GPU SM. Dropping warps or loop slices on a GPU deadlocks BAR.SYNC barriers, breaks shared four-sector L1 MSHR merges, and starves sub-core latency hiding.",
    "M-73": "This full three-panel scope plate pairs the pre-RTL GPU design pipeline with both core-timing and cache-curve bottlenecks on one unmasked page. Cycle-stepped simulators waste roughly 80 percent of ticks on idle stalls, while tree stacks slow sweeps 10 to 20 times and scalar ticks shift cache knees.",
    "M-74": "This unmasked plate unites GPUsim temporal and spatial hardware insights side by side. Compiler-encoded SASS hints let all four sub-cores jump SM-wide stalls together, while one shared line tag couples four 32-byte sectors across 1-to-32-line warp bursts.",
    "M-75": "This full plate pairs the 76-array per-cycle shift loop and 78.5-to-80.7 percent idle-stall breakdown with the simulator speed-versus-error Pareto frontier. GPUsim reaches 552.6 KIPS geomean across three kernel families and 6.7-to-9.9 percent IPC error across 625 workloads.",
    "M-76": "This extended limitations plate preserves four architectural boundaries condensed from Slide 44: software SMEM tiling bypassing L1 HOTL, cluster DSMEM, static SASS binaries, and FIFO DRAM queues. Heavy TMA and Tensor Core overlap keeps pipes busy, narrowing speedup from 59.7x on RMSNorm to 10.2x on dense GEMM.",
    "M-77": "This three-panel Thesis Chapter 5 plate plots both 32-byte sector and 128-byte line miss-ratio curves alongside the shaded Theorem 5.5.2 intra-warp permutation band. Panel c traces how adding sector MSHRs, streaming allocation, and 8-cycle store coalescing drives Blackwell L1 and L2 errors below 7 percent.",
    "M-78": "This Thesis Figure 5.15 plate pairs per-workload IPC error boxplots across every Ampere and Blackwell suite with the complete seven-subsystem error heatmap. Across 625 workloads, global load, L1 miss, and L2 miss cells stay near zero while medians cluster below 10 percent.",
    "M-79": "This four-panel Thesis Figure 5.4 walkthrough details how aliased scoreboard tickets, two-bank register reuse caches, circular release rings, and CTA barriers update in O(1) time per issue. Tracking both pending miss counts and max completion cycles prevents fast L1 hits from prematurely clearing shared barriers.",
    "M-80": "This Thesis Figure 5.6 plate proves all three Proposition 2 cross-SM ordering invariants across non-blocking stores, secondary L2 MSHR merges, and fenced writes. Global min-heap ordering guarantees Cycle 100 stores commit before Cycle 150 peer loads and merged fills respect the crossbar latency floor.",
    "M-81": "This chip-design pipeline locates early trace-driven gem5 exploration upstream of Verilog RTL simulation, FPGA prototyping, physical EDA, and silicon bring-up. Before any RTL exists, software traces sweep hundreds of cache, MSHR, and DRAM parameters at kiloinstruction-to-megainstruction speed.",
    "M-82": "This 19-token Tab-Base plate walks through a concrete 2-way set-associative conflict eviction inside Set 1 of a 512-byte L1 cache. One decimal address slip maps Request 3 onto Set 1 as Block 53, evicting Block 57 and causing a false miss.",
    "M-83": "This byte-lattice plate contrasts 42-bit binary cache-block indexing against 11-digit decimal tokenization on Address 3,672 inside Block 57. Five eight-byte strides cross cleanly into Block 58, whereas decimal hundred shifts shear byte offsets by plus 36 bytes.",
    "M-84": "This three-panel limitation plate illustrates how tiles beyond 4 kilobytes, unseen four-byte initialization strides, and sparse compute loops stress Tab-RD. Each regime exposes the exact boundary of our 64-slot stack horizon, post-hoc cold-address path, and unit request spacing.",
    "M-85": "This four-panel evaluation dashboard pairs eight-size L1 miss curves, twelve-benchmark L1 errors, 256-kilobyte local L2 filtering, and read-latency error. Tab-RD cuts active L1 MAE 6.2-fold versus HRD, holds 4-kilobyte L2 error to 4.9 percent, and achieves 1.37-microsecond small-L1 latency MAE.",
    "M-86": "This unmasked motivation plate pairs the client-to-vendor IP boundary with the complete two-way L1, eight-way L2, and DDR3-1600 hierarchy in gem5. Synthesizing a 10x-shorter 1-million-packet stream locally lets external architects sweep 96-plus memory configurations at zero vendor GPU cost.",
    "M-87": "This unmasked comparison plate contrasts five-field program coupling on Request 4 against WEST, STM, HRD, and post-L2 Mocktails. Decoupling operation, size, and PC into independent marginal histograms or coin-flip writes breaks shared cache-line and writeback behavior.",
    "M-88": "This unmasked three-zone plate contrasts continuous GAN and VAE boundary blur against zero-padded per-column digit tokens in REaLTabFormer. Each BOS-to-EOS row encodes scalar accesses in 19, 21, or 27 tokens under a six-layer causal GPT-2 decoder.",
    "M-89": "This unmasked two-zone plate links request arrival bursts to four-MSHR and 32-entry DDR3 queueing alongside 64-byte block residency. Accurate memory simulation requires preserving both queue contention spacing and exact 42-bit cache-block reuse across swept L1 sizes.",
    "M-90": "This unmasked 27-token Tab-IC plate shows why spending eight tokens per row on unbounded instruction counts degrades both timing and locality. Tenfold trace compression stretches inter-arrival gaps, draining MSHR and DDR3 queues for a minus 22.8 percent latency error and 0.490 L1 miss rate.",
    "M-91": "This unmasked three-column plate proves that shifting addresses by 2,048 blocks leaves every 64-byte block reuse distance mathematically unchanged. Under Mattson stack inclusion, one 64-slot recency stack determines hits across every fully associative cache size simultaneously.",
    "M-92": "This unmasked nine-request walkthrough traces Thesis Table 3.1 across a live 64-byte LRU stack to form the 21-token Tab-RD training row. Dropping instruction counts while conditioning reuse distance on operation, address, size, and PC recovers Block 57 at stack depth 3.",
    "M-93": "This full two-column plate contrasts warm steady-state loop iterations against abrupt phase shifts across virtual address translation and hardware prefetchers. Skipping steady iterations after warmup leaves page-table caches and prefetcher tables intact, whereas phase boundaries trigger costly four-level page walks and table retraining.",
    "M-94": "This full three-panel plate shows how a 512-entry reorder buffer hides overlapped cache misses and retires three instructions together in commit batch G19. Because batch G19 shares one negative 0.35 rate across fast hits and a DRAM stall, Stage 2 splits batch rates down to individual instructions.",
    "M-95": "This unmasked three-panel Stage 4 plate shows how ScaleAndMerge sizes cliff-proportional transition windows and bisects global scale lambda in O(m log m log(1/ε)) time. Enforcing a 32-instruction guard median and 256-instruction ROB floor hits any target compression budget cleanly.",
    "M-96": "This reference plate restores the complete ScaleAndMerge pseudocode from Algorithm 4.1 alongside the multi-anchor Huber formulation in Equation 4.2. When dense phase transitions push minimum 256-instruction floors above the target budget, ScaleAndMerge safely clamps at lambda zero rather than breaking reorder-buffer warmup.",
    "M-97": "This conserved main-deck plate summarizes shared line-tag plus four-sector 128-byte address slicing alongside per-group FIFO sector countdowns under DEPBAR.LE. Once older asynchronous tile copy groups reach zero pending sectors, the warp wakes immediately while newer copies stay in flight.",
    "M-98": "This conserved setup plate lists 64-slot reuse-distance coverage across all twelve SPEC CPU2017 workloads alongside A100 synthesis time and the unmodified gem5 cache and DDR3 configuration matrix. One two-hour-forty-three-minute synthesis run amortizes cleanly across ninety-six downstream design sweeps at tenfold replay speedup.",
    "M-99": "This conserved setup plate details the 64-byte ChampSim instruction record alongside an 8-wide out-of-order core with a 512-entry circular reorder buffer and DDR5 memory. On the right, it summarizes our 133-workload benchmark matrix spanning SPEC, GAP, server, and multi-core OpenMP suites.",
    "M-100": "In a two-line cache, Step 1 reads A [S0, S2] as a cold miss at Vol=1, allocating Line A's shared tag. Step 2 reads B [S0] and A [S1] at Vol=3, incurring a cold B miss plus an S1 sector miss. Step 3 reads C [S0–S2] and A [S0] at Vol=5, hitting A [S0] and refreshing Tag A at line gap 1 < 2. Step 4 bursts B [S0] and D [S0] to Vol=7, evicting Line A's shared tag and wiping all four sectors. Step 5 reads A [S2] at Vol=8 as a Type I miss, reallocating Tag A and refilling S2 only. Step 6 reads A [S0] at Vol=9, triggering a Type II tag-hit sector miss. Here Tag A hits at line gap 1, but S0 misses because its sector gap 2 >= 2 was not refilled in Step 5. Coupled HRD–HOTL captures all 11/12 true sector misses in O(1) per access, versus 6/12 for whole-128B and 8/12 for a scalar clock.",
}


def normalize_text(s: str) -> str:
    s = s.replace("---", "—").replace("--", "–")
    s = s.replace("VitaBeta-alpha", "VitaBeta-α").replace("VitaBeta-beta", "VitaBeta-β")
    s = s.replace("F_2", "F₂")
    return s


def _clean_tex(s: str) -> str:
    s = re.sub(r"^M-\d+\s*\$\\cdot\$\s*", "", s.strip())
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = (
        s.replace(r"\&", "&")
        .replace(r"\%", "%")
        .replace(r"\mathbb{F}_2", "F₂")
        .replace(r"\mathcal{O}", "O")
        .replace(r"\times", "x")
        .replace(r"\,", " ")
        .replace(r"vs.\ ", "vs. ")
        .replace(r"\ ", " ")
    )
    s = s.replace("{", "").replace("}", "").replace("$", "")
    return re.sub(r"\s+", " ", s).strip()


def load_migrated_slides() -> list[tuple[str, str, int, int]]:
    """Return (code, title, main_page, main_slide) for M-01..M-NN in deck order."""
    src = MIGRATED_TEX.read_text(encoding="utf-8")
    out = []
    pat = re.compile(
        r"^\\AppArchiveTag[^\n]*\{main:p(\d+)\}\{Slide\s+(\d+)\}\s*\n"
        r"\\begin\{frame\}(?:\[[^\]]*\])?\{(M-\d+)\s*\$\\cdot\$\s*(.+)\}\s*$",
        flags=re.MULTILINE,
    )
    for m in pat.finditer(src):
        main_page, main_slide, code, raw_title = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
        out.append((code, _clean_tex(raw_title), main_page, main_slide))
    codes = [c for c, *_ in out]
    expected = [f"M-{i:02d}" for i in range(1, N_M + 1)]
    if codes != expected:
        raise ValueError(f"Migrated archive order mismatch (expected 1..{N_M}): {codes}")
    return out


def renumber_shard(text: str) -> str:
    def _sub(m: re.Match[str]) -> str:
        return f"{m.group(1)}{int(m.group(2)) - SHARD_A_FIRST + A_FIRST}"

    return re.sub(r"^(##\s+PDF Page\s+)(\d+)", _sub, text, flags=re.MULTILINE)


def main() -> None:
    migrated = load_migrated_slides()
    n_m = len(migrated)
    n_total = M_FIRST + n_m - 1
    n_app = n_total - N_FORMAL

    parts = [normalize_text(build_front_matter(n_m, n_app).strip())]
    for shard_name in SHARDS:
        p = APPENDIX_DIR / shard_name
        if not p.exists():
            raise FileNotFoundError(f"Missing transcript shard: {p}")
        raw = p.read_text(encoding="utf-8").strip()
        lines = [ln for ln in raw.splitlines() if ln.strip() != "---"]
        while lines and not lines[0].startswith("## PDF Page"):
            lines.pop(0)
        cleaned = normalize_text(renumber_shard("\n".join(lines).strip())).replace(
            "Committee Question", "Question"
        )
        if "$" in cleaned:
            raise ValueError(f"Found raw LaTeX '$' in spoken transcript shard {shard_name}!")
        parts.append(cleaned)

    m_blocks: list[str] = []
    for idx, (code, title, main_page, main_slide) in enumerate(migrated, start=M_FIRST):
        if code not in MIGRATED_NOTES:
            raise KeyError(f"Missing MIGRATED_NOTES[{code!r}] for '{title}'!")
        note = MIGRATED_NOTES[code]
        m_blocks.append(
            f"## PDF Page {idx} (Appendix {code} · Archive) — {title}\n\n"
            f"**Question:** Extended Archive {code} (Linked from Slide {main_slide}, PDF Page {main_page}) — {title}.\n\n"
            f"{note}"
        )
    parts.append(normalize_text("\n\n".join(m_blocks)))

    full_body = "\n\n".join(parts) + "\n"
    full_doc = build_header_doc(n_m, n_total, n_app) + "\n" + full_body
    if "Committee Question" in full_doc:
        raise ValueError("Residual 'Committee Question' found in assembled appendix transcript!")
    OUT_MD.write_text(full_doc, encoding="utf-8")

    # Validate exact sequential page coverage 121..n_total
    _, rest = full_doc.split("\n---\n", 1)
    blocks = re.split(r"(?=^##\s+PDF Page\s+)", rest.strip(), flags=re.MULTILINE)
    blocks = [b.strip() for b in blocks if b.strip()]
    if len(blocks) != n_app:
        raise RuntimeError(
            f"Expected {n_app} Appendix transcript blocks (Pages {APP_FIRST}..{n_total}), got {len(blocks)}"
        )

    seen_pages = []
    total_words = 0
    for idx, blk in enumerate(blocks, start=APP_FIRST):
        b_lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        m = re.match(
            r"^##\s+PDF Page\s+(?P<page>\d+)\s+\((?P<tag>[^)]+)\)\s+[—–-]\s+(?P<title>.+)$",
            b_lines[0],
        )
        if not m:
            raise ValueError(f"Malformed header on block {idx}: {b_lines[0]}")
        pg = int(m.group("page"))
        if pg != idx:
            raise ValueError(f"Expected PDF Page {idx}, found PDF Page {pg}: {b_lines[0]}")
        if len(b_lines) < 3 or not b_lines[1].startswith("**Question:**"):
            raise ValueError(f"Page {pg} missing '**Question:**' line!")
        ans = " ".join(b_lines[2:])
        for s in re.split(r"(?<=[.!?])\s+", ans):
            if len(s.split()) > 30:
                raise ValueError(f"Page {pg} spoken sentence > 30 words ({len(s.split())}w): {s}")
        total_words += len(ans.split())
        seen_pages.append(pg)

    print(
        f"Assembled and verified {OUT_MD.name}: "
        f"Pages {seen_pages[0]}..{seen_pages[-1]} ({len(seen_pages)} slides, {total_words} spoken words)."
    )


if __name__ == "__main__":
    main()
