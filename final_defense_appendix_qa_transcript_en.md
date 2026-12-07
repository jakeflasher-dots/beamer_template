# PhD Final Defense — Visual Appendix Q&A & Archive Stage Transcript (`S-01`–`S-04`, `A-01`–`A-49` & `M-01`–`M-100`)

- **Candidate:** Chengao SHI (`HKUST` ECE & `HKUST(GZ)` Microelectronics Thrust)
- **Deck Mapping:** Appended directly after Formal Page `100` (`Key References`, Slide `99 / 99`) in `final_defense_slides.pdf` (**PDF Pages `101`–`262` = `162` backup pages: `3` unindexed Limitations + `159` indexed Appendix pages**)
- **Presenter View & `.pdfpc`:** Every `Question` and spoken stage explanation below is embedded into `final_defense_slides.pdfpc` (`Pages 101–262`). Use Pages `105`–`109` (Master Index 1/5–5/5) to jump directly to any summary, Q&A matrix, or conserved archive slide.
- **Structure:**
  - **Pages `101`–`103` (Appendix 0):** Unindexed Part I (`GPUsim`), Part II (`Tab-RD`), and Part III (`VitaBeta`) Limitations
  - **Pages `104`–`109`:** Appendix Section Divider (`104`) & Five-Page Interactive Master Navigation Index (`105`–`109`)
  - **Pages `110`–`113` (`S-01`–`S-04`):** Part I/II/III Chapter Summaries & Scope Transitions
  - **Pages `114`–`162` (`A-01`–`A-49`):** Cross-Thesis, Chair Primers, `GPUsim` (Thesis Ch. 5), `Tab-RD` (Thesis Ch. 3) & `VitaBeta` (Thesis Ch. 4) Visual Q&A Evidence Matrices
  - **Pages `163`–`195` (`M-01`–`M-33`):** Conserved Main-Deck Visual, Derivation & Ablation Archive
  - **Pages `196`–`225` (`M-34`–`M-63`):** Storyboard & Formula-Plate Archive
  - **Pages `226`–`262` (`M-64`–`M-100`):** Restored Full-Plate & Cut-Slide Archive (zero blank or faded step panels)

---

## PDF Page 101 (Appendix 0 · Part I: GPUsim) — Part I Limitations

**Question:** What are the main scope boundaries and throughput/accuracy limits of Part I (GPUsim, Thesis Chapter 5)?

Part one has three clear scope limits. First, stall jumps pay off when warps wait together, so overlapped FlashInfer and CUTLASS run near three hundred KIPS, still ten times faster. Second, unmodeled port contention lifts overlapped error slightly, keeping overall IPC error under ten percent. Third, sweeping a hundred cache and DRAM designs on ten-million-request traces takes weeks, motivating Part two's ten-times-shorter synthesis.

## PDF Page 102 (Appendix 0 · Part II: Tab-RD) — Part II Limitations

**Question:** What are the training cost, large-L1 latency floor, and CPU-microarchitecture scope limits of Part II (Tab-RD, Thesis Chapter 3)?

In column one, under three GPU hours per trace pays off across many sweeps, whereas single-run suites favor fast statistical HRD. In column two, once larger L1 caches hold the working set, uniform arrival pacing removes compute gaps and lifts read latency. In column three, memory-only packets lack branches, register dependencies, and cold strides for out-of-order cores and prefetchers, motivating Part three.

## PDF Page 103 (Appendix 0 · Part III: VitaBeta) — Part III Limitations

**Question:** What are the workload uniformity, IPC-anchoring, and hardware-scope limits of Part III (VitaBeta, Thesis Chapter 4)?

Part three has four clear scope limits. In panel a, uniform tiled kernels lack phase shifts, and very small L1 caches require fresh profiling. Panel b shows IPC-only anchoring can miss rare server TLB walks or LU coherence traffic. Neural mode needs two runs in panel c, and GPU warp barriers in panel d require GPUsim.

## PDF Page 104 (Appendix Cover · Overview) — Chapter Summaries, Committee Q&A & Extended Archive

**Question:** Appendix Section Divider — Summaries (S-01 to S-04), Q&A Matrices (A-01 to A-49), and Extended Archive (M-01 to M-100).

Thank you to the committee for your attention during the main presentation. Our 162 backup slides begin with three chapter-limitation slides, a five-page interactive index, and four chapter summaries. Next come forty-nine visual Q&A and chair-primer matrices alongside 100 conserved derivation, ablation, and full-plate slides. Please let me jump directly to whichever topic you would like to examine first.

## PDF Page 105 (Appendix Index 1/5 · Navigation) — Summaries (S-01 to S-04), Primers (A-01 to A-07) & GPUsim Q&A (A-08 to A-23, A-48 to A-49)

**Question:** Quick-Jump Master Index (1/5) — Chapter Summaries (S-01–S-04), Cross-Thesis Primers (A-01–A-07), and GPUsim Q&A (A-08–A-23, A-48–A-49).

This first index page lists our four chapter summaries at the top left, seven cross-thesis primers in the middle, and two live GPUsim Q&A addenda below. On the right, items A-08 through A-23 organize sixteen Part I GPUsim calibration, locality, and adversarial Q&A slides from Thesis Chapter 5. Header pills jump directly across all five index pages.

## PDF Page 106 (Appendix Index 2/5 · Navigation) — Tab-RD Q&A (A-24 to A-34) & VitaBeta Q&A (A-35 to A-47)

**Question:** Quick-Jump Master Index (2/5) — Tab-RD Q&A (A-24–A-34) and VitaBeta Q&A (A-35–A-47).

This second index page covers twenty-four Part II and Part III visual Q&A matrices. Items A-24 through A-34 on the left cover Tab-RD synthesis, privacy, and set-associative queueing in Thesis Chapter 3. Items A-35 through A-47 on the right cover VitaBeta portability, concatenation safety, and four-core coherence in Thesis Chapter 4.

## PDF Page 107 (Appendix Index 3/5 · Navigation) — Extended Main-Deck Visual & Ablation Archive (M-01 to M-33)

**Question:** Quick-Jump Master Index (3/5) — Extended Main-Deck Visual & Ablation Archive (M-01–M-33).

This third index page preserves detailed ablations, per-suite breakdowns, CDFs, and full derivations condensed from the main talk. Items M-01 through M-15 on the left cover the overview and Part I GPUsim in Thesis Chapter 5. Items M-16 through M-33 on the right cover Part II Tab-RD in Chapter 3 and Part III VitaBeta in Chapter 4.

## PDF Page 108 (Appendix Index 4/5 · Navigation) — Storyboard & Formula-Plate Archive (M-34 to M-63)

**Question:** Quick-Jump Master Index (4/5) — Storyboard & Formula-Plate Archive (M-34–M-63).

This fourth index page lists thirty full-content architecture and mathematical plates migrated from the main deck. Items M-34 through M-58 cover GPUsim and sectored HOTL, while M-46 through M-63 cover Tab-RD and VitaBeta. Every plate preserves 100 percent unmasked content and returns to its main-deck slide in one click.

## PDF Page 109 (Appendix Index 5/5 · Navigation) — Restored Full-Plate & Cut-Slide Archive (M-64 to M-100)

**Question:** Quick-Jump Master Index (5/5) — Restored Full-Plate & Cut-Slide Archive (M-64–M-100).

This fifth index page restores thirty-seven unmasked full-canvas plates and cut main-deck slides across M-64 through M-100. Items M-64 through M-80 cover the cross-thesis overview and Part I GPUsim in Thesis Chapter 5. Items M-81 through M-100 cover Part II Tab-RD, Part III VitaBeta, and conserved setup and worked-trace plates.

## PDF Page 110 (Appendix S-01 · Part I: GPUsim) — Part I Summary & Transition to Memory & CPU Simulation

**Question:** Can you summarize Part I (Thesis Chapter 5, GPUsim) and how it transitions to Parts II and III?

Two bottlenecks slow GPU simulation: roughly 80 percent idle SM stalls and unmodeled 4-by-32-byte sector caches. Legacy cycle-stepped queues crawl at 12.5 to 54 KIPS, while naive cache models err by 44 to 84 percent. GPUsim uses static 1-to-15-cycle compiler stalls and 160-to-210-cycle L2 lookahead to jump idle stalls deterministically. Online O(1)-per-access sectored HOTL pairs a coalesced volume clock with five shadow integers to evaluate MRCs in O(B) bin steps. Across three parameterized kernel families at 84-SM parity, GPUsim reaches 552.6 KIPS, a 21.3x speedup. Across 625 Ampere and Blackwell workloads, elapsed IPC error is 9.2 to 9.9 percent, and sectored HOTL stays within 0.44 points.

## PDF Page 111 (Appendix S-02 · Part II: Tab-RD) — Tab-RD Scope Boundary, Synthesis Cost, and Motivation for Part III

**Question:** What are Tab-RD's scope boundaries and synthesis costs, and why does Part III move to real instruction pruning?

Tab-RD targets confidentiality-preserving memory sweeps across a strict client-vendor IP boundary. On-premise GPT-2 plus a 64-slot stack exports 1-million-request memory traces with zero binary or virtual-address exposure. Fitting and generating one 21-token trace takes 2 hours and 43 minutes on a client A100 GPU, costing external vendors zero GPU time. However, refitting across 100 internal traces exceeds 270 GPU hours, and uniform IC=t pacing leaves a 4.80-microsecond latency floor at 8 to 16 KB. Memory-only packets also omit branches, ROB dependencies, and spatial strides needed by hardware prefetchers. Therefore, Part III introduces VitaBeta to prune real out-of-order CPU execution with zero per-trace GPU retraining, reaching 9.23x single-core and 23.9x multi-core speedup.

## PDF Page 112 (Appendix S-03 · Part II: Tab-RD) — Part II Summary: Memory Workload Synthesis (Tab-RD)

**Question:** Can you summarize Part II (Thesis Chapter 3, Tab-RD) and its multi-level memory accuracy?

Tab-RD replaces private 10-million-request traces with synthetic 1-million-request traces for external uncore exploration. Naive 19-token Tab-Base corrupts decimal address digits, raising active L1 miss ratio by 149.3 percent. Naive 27-token Tab-IC spends 8 tokens per row on timestamps, diluting attention and draining queues by 22.8 percent. Tab-RD instead predicts two-digit LRU stack slots up to depth 64 in 21 tokens, cutting causal pairs by 39 percent. Depth 64 captures 94.7 percent of reuses on Path 1, while Path 0 keeps cold GPT-2 seeds. Across 12 SPEC CPU2017 workloads, Tab-RD cuts active small-L1 miss MAE to 0.020, 6.2x below HRD. Four-kilobyte local L2 error drops to 4.9 percent versus 96.7 percent for HRD, with 2.72-microsecond active read-latency MAE.

## PDF Page 113 (Appendix S-04 · Part III: VitaBeta) — Part III Summary: Out-of-Order CPU Trace Pruning (VitaBeta)

**Question:** Can you summarize Part III (Thesis Chapter 4, VitaBeta) and its out-of-order CPU trace pruning results?

SimPoint and LoopPoint still leave 400M to 500M instruction slices where over 80 percent repeats warm steady loops. Prior single-metric filters stall below 1.08x speedup, while 50 disconnected 1M cuts hit 26.4 percent cold-LLC error. VitaBeta solves this with a four-stage pipeline anchored by 512-entry ROB commit batch rates. Stage 1 extracts 12-D locality features and ROB rates, and Stage 2 scores shifts via O(W·C) neural routers or practical O(L) CPU 1D-TV. Stage 3 runs expected linear-time AR(1)-PELT at 96.8 percent boundary fidelity, and Stage 4 selects contrast-sized warm windows. Across 504 single-core runs, VitaBeta reaches 9.23x speedup at 5.47 percent IPC error and 2.97 percent latency error. It also preserves exact 1.00 prefetcher ranking and achieves 23.9x speedup on 4-core full-system gem5.

## PDF Page 114 (Appendix A-01 · Cross-Thesis) — End-to-End Preprocessing Cost, Replay Speedup & Break-Even

**Question:** Once trace capture, neural or convex preprocessing, and warmup are included, when does each framework (GPUsim, Tab-RD, VitaBeta) break even across an N-configuration architectural sweep?

Whether a fast simulator saves wall-clock time depends on how quickly replay pays back one-time preparation. On the top left, GPUsim breaks even on the very first run. Capturing NVBit traces across 23,950 launches takes 8.3 hours once, a shared cost across simulators. Twelve-worker replay finishes in 101.9 seconds, beating 17-hour Nsight Compute and 2.63-hour MICRO'25 immediately. On CPUs at the bottom left, VitaBeta-β uses zero GPU training and breaks even at 1 to 2 runs. Frozen VitaBeta-α adds one 30-minute pass and breaks even by the second run. Per-trace fine-tuning costs 36.9 GPU hours and delays break-even to 10 runs. For uncore studies, Tab-RD spends 2 hours and 43 minutes on one A100 GPU. Across an intellectual-property boundary, external vendors pay zero GPU cost and win at run 1, while open in-house sweeps break even around 60 to 100 runs.

## PDF Page 115 (Appendix A-02 · Cross-Thesis) — Engine Throughput (KIPS vs. Effective MIPS) & 770-Workload Error Audit

**Question:** Why does GPUsim run at 552.6 KIPS while VitaBeta reaches ~1.7 MIPS effective throughput, and where across all 770 evaluated workloads (625 GPU + 133 CPU + 12 SPEC17) does simulation error exceed 10%?

Raw instruction rates differ across our three frameworks because one simulated step updates different amounts of state. On the top left, each GPUsim warp instruction resolves 32 lanes, four 32-byte sectors, bank conflicts, and barriers. Thus 553 KIPS of warp execution equals 17.7 million thread operations per second across our three kernel families. VitaBeta prunes 0.18-MIPS ChampSim traces to reach 1.7 MIPS effective throughput, or 16.6 MIPS stacked with SimPoint. Tab-RD plus gem5 runs at 74K raw requests per second and hits 0.74M effective requests per second at 10x compression. Across all 770 workloads—625 GPU, 133 CPU, and 12 SPEC CPU2017—headline error stays under 10 percent. Outliers stem from unlocked boost clocks, async TMA or 96-MB L2 cliffs, Server TLBs, LU coherence, and deepsjeng.

## PDF Page 116 (Appendix A-03 · Cross-Thesis) — Worked Reuse Time vs. Stack Distance Walkthrough (Table 2.1) & Cross-Domain Limits

**Question:** How do forward reuse time and stack reuse distance differ step-by-step on the same trace, and why cannot Tab-RD, VitaBeta, and GPUsim simply swap domains?

Forward reuse time counts raw intervening ticks with O(1) hash lookups per access across an O(N) pass. Stack reuse distance counts distinct intervening blocks with O(log M) tree updates per access. On Thesis Table 2.1, block A at steps 4 and 7 sees two distinct accesses, so both metrics equal 2. At step 8, block C waits through four accesses—A, B, D, and A. Because A repeats, its exact stack distance drops from 4 to 3. Below left, uncoupled HRD and Warp-Tick miss CPU L1 by 12.3 points and GPU sectors by 17 to 18 points. The bottom-right table shows why our three methods cannot swap domains. Tab-RD's 1,024-token context misses 32-lane warps and 250-million-instruction ROB chains, VitaBeta exposes x86 IP and breaks GPU barriers, and HOTL lacks out-of-order ROB recovery.

## PDF Page 117 (Appendix A-04 · Cross-Thesis) — Practitioner Decision Guide (Table 6.2) & Orthogonal Composition

**Question:** Which framework should an architect select under concrete IP, trace-length, and hardware-sweep requirements, and how do these methods compose with orthogonal sampling tools?

Each pillar solves a distinct bottleneck, so architects can choose directly from the five scenarios in Thesis Table 6.2. When cross-vendor IP rules block raw binary or trace sharing, Tab-RD keeps L1 error at 0.020 MAE. When binaries stay internal, VitaBeta accelerates single-core CPU sweeps 3.9 to 9.2 times with zero retraining. GPUsim handles multi-SM GPUs at 21.3x three-family speedup, and O(1)-per-access sectored HOTL delivers analytical sectored MRCs across capacities in one O(N) pass within 0.44 points. As the left diagram shows, these speedups multiply with outer sampling tools rather than competing. On 4-core full-system gem5, VitaBeta inside LoopPoint multiplies LoopPoint's 4.31x reduction by 5.55x to reach 23.91x net speedup. Chapter 6 extensions compose wave pruning and GPU synthesis along these same orthogonal layers.

## PDF Page 118 (Appendix A-05 · Cross-Thesis) — Unified Locality Thesis vs. Pairwise Replacement & Composition Boundaries

**Question:** Are GPUsim, Tab-RD, and VitaBeta one unified thesis or three separate papers—and can you swap Tab-RD into ChampSim, run VitaBeta on GPU warps, or embed HOTL inside Tab-RD?

These three systems are not unrelated papers; they solve one locality-fidelity law across live GPU execution, corporate IP boundaries, and speculative CPU pipelines. Direct replacement fails across boundaries: Tab-RD omits opcodes and register dependencies needed by CPU pipelines, while pruning GPU warps would deadlock barrier synchronization and four-bit MSHR merges. Likewise, Tab-RD cannot use aggregate reuse histograms alone because next-address generation requires exact step-by-step sixty-four-slot stack positions. Conversely, orthogonal composition multiplies speedups: LoopPoint times VitaBeta reaches 23.91x on gem5, and CTA-wave PELT pruning composes directly with HOTL cache warmup inside GPUsim.

## PDF Page 119 (Appendix A-06 · Chair Primer) — Chair Primer: Virtual Page Walks (TLB), VIPT 48 KB L1D & MESI vs. GPU

**Question:** For non-specialists: what physically happens during a virtual-to-physical TLB miss, why is Sunny Cove's L1D 48 KB (12-way), and why do multi-core CPUs need MESI coherence while GPUs do not?

Every program uses private virtual addresses that hardware translates into physical DRAM pages through a 64-entry L1 DTLB and 1,536-entry L2 STLB. When pointer-heavy garbage collection misses both translation caches, hardware must read four chained page-table levels in memory, stalling roughly 236 cycles. Sunny Cove pairs 4-kilobyte page offsets with 12 cache ways for a 48-kilobyte L1D so virtual index bits never change during translation. Across cores, CPU Ruby directories send MESI invalidation messages on shared writes, whereas GPUs avoid directory traffic via incoherent L1 caches and L2 sector write-validate.

## PDF Page 120 (Appendix A-07 · Chair Primer) — Chair Primer: Causal GPT-2 vs. Bidirectional ImputeFormer & Fair Metrics

**Question:** Why does Tab-RD use a causal GPT-2 decoder while VitaBeta uses a bidirectional router Transformer (or 0-GPU taut-string), and why switch between geometric mean, harmonic mean, pp MAE, and percent error?

Tab-RD and VitaBeta use opposite Transformer designs because trace generation runs forward in time whereas trace pruning sees the entire slice offline. Tab-RD uses a causal GPT-2 decoder with a symbolic 64-slot address stack so teacher-forced training never blurs integer 64-byte cache-line steps during open-loop sampling. Conversely, VitaBeta inspects 512-instruction windows bidirectionally through linear-cost routers, or uses zero-GPU taut-string denoising when Stage 1 rates are already clean. Across evaluations, geometric mean aggregates speedups fairly, harmonic mean aggregates equal-instruction IPC slices, and percentage-point miss error avoids near-zero denominator distortion.

## PDF Page 121 (Appendix A-08 · Part I: GPUsim) — GPUsim Locality Baseline Fairness: Unsectored 32B/128B vs. Sectored HOTL

**Question:** Why not model GPU caches as unsectored 32B, 64B, or 128B LRU lines under equal-byte or equal-tag normalization—or run individual cache simulations per size—instead of coupled sectored HOTL?

We audited unsectored 32-byte and 128-byte models under both equal-byte and equal-tag normalizations against an exact coupled stack tree. On a 256-byte cache with two shared line tags and eight 32-byte sectors, equal-byte 32-byte modeling grants eight tags and errs by 25.0 points. Equal-tag 32-byte modeling keeps only 64 bytes and self-evicts warps, while flat 128-byte lines ignore sector valid bits and err by 41.7 points. Running 21-to-63 individual cache replays per sweep takes 36 minutes to 2 hours, versus three parallel five-integer HOTL tables at 6 percent one-pass overhead. Coupled sectored HOTL matches the exact Olken tree within 0.44 and 0.41 points in O(1) time per access.

## PDF Page 122 (Appendix A-09 · Part I: GPUsim) — Online Sectored HOTL: Finite-Trace Monotonicity & 64-Bin Exactness

**Question:** Why does classic finite-trace footprint differencing produce non-monotone MRCs on short GPU kernels, and how much quantization error do 64 logarithmic histogram bins introduce?

On short GPU kernels, classic finite-trace footprint differencing divides boundary terms by trace length minus window size. As window size grows, that denominator shrinks toward zero and breaks monotonicity. On the top-left six-access trace, exact LRU stays flat at 50 percent, yet classic differencing jumps from 10 to 100 percent. GPUsim instead inverts footprint into a monotone fill-time threshold over a fixed denominator in O(B) bin steps, giving zero violations across 23,950 launches. On the right, O(1)-per-access clz indexing feeds 64 logarithmic bins storing exact counts and integer reuse-time sums. By Proposition 3, linearity in reuse time evaluates all 63 non-straddling bins with zero quantization error. Only one straddling bin interpolates, keeping drift under 0.05 percentage points inside a 2-kilobyte table.

## PDF Page 123 (Appendix A-10 · Part I: GPUsim) — Theorem 5.5.1 Coupled Path-Max & Theorem 5.5.2 Batch Envelope

**Question:** Why does HRD's independent (128B, 32B) reuse-distance pair fail on sectored GPU L1 caches, and how much stack-order ambiguity can 32-lane warp coalescing create without per-lane stacks?

Two-dimensional HRD records only endpoint line and sector distances, hiding intermediate tag evictions. Follow the five-step capacity-2 trace at top left. Step 1 loads sector A0, and steps 2 and 3 load B0 and C0, evicting tag A. Step 4 fetches sibling A2, placing tag A back at MRU while sector 0 remains invalid. At step 5, HRD sees line distance 0 and predicts a false hit. Thesis Theorem 5.5.1 instead takes the coupled path max and catches the miss, cutting global sector error from nearly 20 points down to 0.41 and 0.44 points. Below, Thesis Theorem 5.5.2 bounds intra-warp lane order permutations inside a coalesced burst. Across 23,950 launches, lane-order spread averages just 0.30 to 0.40 points, avoiding 32 times slower per-lane stacks.

## PDF Page 124 (Appendix A-11 · Part I: GPUsim) — Calibrated Hardware Parameters (SM86 vs. SM120) & Zero-Leakage Audit

**Question:** Which architectural parameters in GPUsim come from public specs versus clock64() microbenchmarks, and how do you guarantee zero test-set leakage across real workloads?

Every parameter in our RTX 3090 Ti and RTX 5090 profiles comes from two transparent sources, never curve fitting. Public specs and NVML locked clocks fix 84 versus 170 SMs, 48 warps per SM, and 6 versus 96 MB L2. Undocumented latencies and cache rules come from 42 standalone scalar clock64 microbenchmarks. These include L1 hit cycles, 256 sector MSHRs, shared-bank wavefronts, and 466 versus 550 cycle unloaded DRAM floors. Those 42 scalar probes have zero overlap with all 625 held-out corpus workloads. Once frozen into JSON, GPUsim evaluates SOL-ExecBench, FlashInfer, CUTLASS, and 154 SimBench probes with zero per-kernel knobs. Across real suites, elapsed IPC error averages 9.20 percent on Ampere and 9.94 percent on Blackwell.

## PDF Page 125 (Appendix A-12 · Part I: GPUsim) — 3-Family Throughput (KIPS), Host RSS & 21.3x Factorization

**Question:** How do simulation speed (KIPS) and memory footprint (RSS) break down across our three parameterized kernel families (BF16 GEMM, RMSNorm, SiLU) and full corpora, and how much of the 21.3x gain is algorithmic vs. Rust?

We isolated algorithmic speedup from language choice at 84-SM parity across three parameterized kernel families: BF16 GEMM, RMSNorm, and SiLU. In subplot (a), GPUsim reaches 256 to 929 KIPS per family and 552.6 KIPS three-family geomean, 21.3 times faster than MICRO'25. In subplot (b), forcing the exact same Rust binary to step every cycle drops throughput to 115.1 KIPS. That controlled split shows flat structs give 4.4x over C++ queues while O(1)-per-stall next-event skipping adds an orthogonal 4.8x. Flat arenas also hold peak host memory at 59.4 megabytes, 10.8 times smaller than MICRO'25 at 641 megabytes. Across all 625 workloads, 12 batch workers finish Ampere and Blackwell corpora in 44.1 and 57.8 seconds, with 1.37 percent heap sync overhead.

## PDF Page 126 (Appendix A-13 · Part I: GPUsim) — 12-Mechanism Silicon & NVBit Reconciliation Ablation

**Question:** Which reverse-engineered Ampere / Blackwell hardware mechanisms and NVBit instrumentation fixes reduced naive 20%–100% modeling errors down to <10% silicon accuracy?

Naive textbook cache models miss real silicon counters by 20 to 100 percent by ignoring hardware rules. Decoding uniform-register TMA descriptors and bypassing L1 tags cuts missing TMA byte error from 100 percent to 0.32 percent. Splitting wide shared-memory accesses into 128-byte sub-wavefronts drops Blackwell bank-conflict error from 90.35 percent to 2.18 percent. At L2, full 32-byte sector write-validate with zero read-for-ownership cuts write-stream probe error from 84.21 percent to zero. Modeling 32-bit word-interleaved local spills cuts Ampere local load error from 75.85 percent to 1.80 percent. Streaming eviction-first and 4-bit sector MSHRs lower Blackwell L1 hit error from 44.50 percent to 1.50 percent. Combining all twelve mechanisms with grid-wave tail timing drops Blackwell elapsed IPC error from 20.40 to 9.94 percent mean.

## PDF Page 127 (Appendix A-14 · Part I: GPUsim) — Full Nsight Compute Hardware Counter Validation Catalog

**Question:** Beyond headline IPC and L1 hit rate, how accurately does GPUsim match every hardware Nsight Compute counter across Core, L1, Shared, TMA, and L2, and why are specific cells marked NR or scoped?

Across all twelve counter families, GPUsim stays under 10 percent scoped mean error on both GPUs. Correlations range from 0.94 to 1.00 across core, L1, shared memory, TMA, and L2 counters. Global loads, shared wavefronts, bank conflicts, 0.30 percent TMA read sectors, and L2 misses match Blackwell within 2.18 percent. Comparing scoped launch-for-launch joins against 100 percent unmasked launches confirms there is zero cherry-picking. Including every unmasked launch shifts Blackwell elapsed IPC error by only 0.70 points, to 10.64 percent. Ampere's unmasked shift reflects boost-clock drift on microsecond kernels when clocks are unlocked. Cells marked NR follow NVIDIA's PMU schema: Ampere predates TMA and raw bank counters, while Blackwell deprecates active warps.

## PDF Page 128 (Appendix A-15 · Part I: GPUsim) — Per-Suite Validation Across All 6 Suites (625 Workloads, 23,950 Launches)

**Question:** How does GPUsim's accuracy hold up suite-by-suite across all 6 real suites—SOL-ExecBench (L1, L2, Quant FP8/NVFP4), FlashInfer-Bench, CUTLASS 3.x, and held-out SimBench stress probes?

Evaluating all 625 workloads and 23,950 launches across six suites confirms consistent accuracy across AI operators and stress probes. On Blackwell, the 195 kernels in SOL-ExecBench L1 and L2 reach 9.71 percent mean elapsed IPC error with 6.94 percent median. Quantized FP8 and NVFP4 workloads reach 10.70 percent elapsed IPC error, 8.34 percent active IPC error, and 0.98 percent L1 hit error. The 68 held-out SimBench stress probes achieve 9.39 percent elapsed error on Blackwell and 13.57 percent on Ampere. Only FlashInfer at 14.06 percent and CUTLASS 3.x at 16.37 percent exceed 10 percent mean on Blackwell. Even on CUTLASS 3.x, median elapsed IPC error is 9.64 percent, active median is 9.07 percent, and L1 hit error is zero.

## PDF Page 129 (Appendix A-16 · Part I: GPUsim) — Multi-SM PDES Determinism, 12-Worker Batch & Counterfactual DSE

**Question:** How does GPUsim synchronize all 84–170 SMs intra-kernel over one shared min-heap Q (160–210c L2 lookahead, 0.00% drift), dispatch 23,950 launches across 12 host workers (101.9s), and stay valid on L2 / DRAM sweeps?

GPUsim separates deterministic intra-kernel SM scheduling from parallel launch-level corpus replay. Inside each kernel, 84 to 170 SMs sync over one O(log P) min-heap bounded by 160 and 210 cycle L2 floors. Thread-block barriers resolve locally inside each SM at zero heap cost. Ordering global L2 events by a five-key tuple guarantees 0.00 percent cycle drift at just 1.37 percent sync overhead. Across 23,950 launches, 12 host batch workers cut total runtime to 44.1 and 57.8 seconds, or 101.9 seconds combined. Semantic barrier and mbarrier tracking keeps counterfactual spin-loop drift under 2 percent across L2 and DRAM sweeps. Captured SASS traces only become invalid if a sweep changes warp size or the instruction set itself.

## PDF Page 130 (Appendix A-17 · Part I: GPUsim) — SM Active IPC Dual-Issue Bend & FlashInfer / CUTLASS Audit

**Question:** Why does GPUsim SM Active IPC track 1:1 below 1.0 inst/cyc/SM yet bend downward above 1.0 (~1.36 vs. ~2.16 silicon), and what causes 14.06% and 16.37% errors on FlashInfer and CUTLASS 3.x?

Over 98.6 percent of evaluated workloads run below 1.0 SM active IPC, tracking silicon at 0.979 correlation. Above 1.0 on dense GEMMs, Ampere and Blackwell dual-issue Tensor Core instructions alongside integer address or shared-memory loads. Because exact dual-issue and reuse-cache eviction rules are undocumented, our single-issue ceiling bends toward 1.36 versus 2.16 silicon IPC. That accounts for the 6.70 to 9.36 percent active IPC residual across both architectures. The bottom-left diagram explains the 14.06 percent FlashInfer error and 16.37 percent CUTLASS 3.x error, whose elapsed median stays at 9.64 percent. In warp-specialized kernels, async TMA tile fills steal shared-memory bank cycles from LDSM loads and overlap drain slack.

## PDF Page 131 (Appendix A-18 · Part I: GPUsim) — Pre-RTL DSE Under Static ptxas 23-Bit Stall Hints & ISA Boundaries

**Question:** How can GPUsim explore new ALU, cache, SMEM, and DRAM latencies before RTL exists if the SASS binary's static 23-bit stall counts were compiled by ptxas for existing silicon?

Post-Volta SASS separates fixed arithmetic pipeline delays in the four-bit Stall field from variable memory delays tracked by six B0-to-B5 scoreboards. Consequently, sweeping L1, L2, shared-memory, MSHR, or DRAM latencies and bandwidths works directly on unmodified binaries via dynamic scoreboard wakeups. Shrinking math latency stays hazard-safe, while testing longer math pipes without recompiling adds a lightweight per-register RAW timestamp floor. Only brand-new unbuilt opcodes like Hopper WGMMA or Blackwell tcgen05 require pairing our backend with an early compiler or functional frontend.

## PDF Page 132 (Appendix A-19 · Part I: GPUsim) — Shared-Memory F₂ XOR Bank Swizzling & Async TMA / mbarrier Fidelity

**Question:** How does GPUsim cut Blackwell shared-memory bank-conflict error from 90.35% to 2.18% under CuTe F₂ XOR swizzling, and how are zero-address UTMALDG descriptors and SYNCS.PHASECHK modeled within 0.32%?

Physical GPU shared memory routes 32 four-byte banks at 128 bytes per cycle, splitting wide 256-byte and 512-byte matrix loads into two or four sub-warp phases. Modeling conflicts inside each eight-lane phase captures algebraic GF(2) XOR swizzling with zero padding and cuts Blackwell conflict error from 90.35 to 2.18 percent. For async copies, our NVBit hooks capture both LDGSTS operands and reconstruct 128-bit CUtensorMap descriptors from uniform registers across 16 data types. That reproduces Blackwell UTMALDG sectors within 0.32 percent and holds SYNCS.PHASECHK barriers until every 32-byte sector arrives.

## PDF Page 133 (Appendix A-20 · Part I: GPUsim) — Causal L2 Lookahead (+210c/+160c) Invariants & Trace Failure Boundaries

**Question:** When do cross-SM atomics, L2 eviction races, MEMBAR, dynamic MoE / paged-KV routing, warp scheduling shifts, persistent work-stealing, or 30c cluster DSMEM break GPUsim?

Cross-SM atomics, non-blocking stores, and L2 eviction races inside the 160-to-210-cycle horizon never break causality because SMs never mutate L2 directly. Every shared request enters global min-heap Q at issue time, guaranteeing Cycle 100 stores and atomics execute before Cycle 150 peer loads with 0.00 percent drift. Runtime NVBit capture also records exact indirect addresses for paged KV-caches and dynamic MoE routing, while active bursts step cycle-by-cycle under CGGTY. True trace boundaries arise only on timing-dependent atomic work-stealing queues, unbounded spin locks, or 30-cycle cluster DSMEM requiring a two-tier 30-cycle sub-horizon.

## PDF Page 134 (Appendix A-21 · Part I: GPUsim) — Why HOTL Matches 16/32-Way Hashed Caches & Phase Shifts Within 0.41 pp

**Question:** Given Xiang's stationarity assumption and fully associative stacks, why does Sectored HOTL match 16-way GPU caches and multi-phase fused kernels within 0.41–0.44 pp, how does it relate to .EF, and when does it fail?

Resetting our two-kilobyte HOTL histograms on every launch eliminates cross-kernel phase mixing, while concave footprint averaging bounds intra-kernel multi-phase Jensen drift to 0.41 points. Round-robin 48-warp SPMD tile sweeps likewise prevent isolated single-line self-hit bursts from inflating coupled max-gap thresholds. For 16-way set-associative caches, NVIDIA bitwise XOR set hashing spreads power-of-two strides across sets, matching Smith parameter-free binomial conflict projection closely. At runtime, pure-LRU HOTL sizes intrinsic working sets independently of our policy-faithful dot-EF cache, breaking only on unhashed single-set thrashing.

## PDF Page 135 (Appendix A-22 · Part I: GPUsim) — Forensic Hygiene: Nonzero-Hit SM120 L1, 96 MiB L2 WMAPE & Scoped DRAM

**Question:** Since 73.9% of Blackwell load launches stream with zero L1 hits and an 88.6% flat MRC plateau, are GPUsim's L1 and MRC errors diluted by zeros—and why are dram__sectors_* counters scoped out?

Although 73.9 percent of Blackwell load launches stream via TMA or dot-EF with zero L1 hits, restricting strictly to nonzero-hit launches still yields 1.50 and 1.70 percent L1 error. Similarly, headline 0.44 and 0.41 point MRC errors use the strict 12-size L1 grid up to 256 kilobytes, avoiding flat-tail dilution above 16 kilobytes. At L2, 6.82 percent per-launch error rises to 17.01 percent volume-weighted WMAPE only on massive GEMMs straddling the 96-megabyte eviction cliff. Finally, hardware DRAM sector counters are scoped out because they include OS page-table walks, ECC metadata, and cross-launch dirty flushes invisible to user-space SASS.

## PDF Page 136 (Appendix A-23 · Part I: GPUsim) — Why Barrier Samplers (Photon/STEM) & Akita Event Heaps Still Stall

**Question:** Why not rely on GPU barrier samplers (TBPoint, Photon, STEM) or MGPUSim/Akita's discrete-event 'Smart Ticking,' and is MICRO'25's 20.4% IPC error a fair baseline?

Barrier samplers like Photon and STEM avoid BAR.SYNC deadlocks, but shared L1 MSHRs and L2 contention still require simulating all co-resident warps inside every sampled slice. Worse, modern LLM operators in SOL-ExecBench and FlashInfer execute only one to four outer tiles, leaving 78.5-to-80.7 percent stalls inside each tile that GPUsim skips underneath samplers. Meanwhile, Akita and MGPUSim subscribe over 870 components that re-enqueue single-cycle heap ticks whenever MSHRs hold in-flight misses, capping speed below 90 KIPS. On MICRO 2025, we separate its 13.5-to-17.4 percent published legacy-suite accuracy from its 20.4 percent uncalibrated Blackwell AI error prior to our sectored cache fixes.

## PDF Page 137 (Appendix A-24 · Part II: Tab-RD) — Complete SPEC CPU2017 L1 Miss-Ratio Matrices (Thesis Tables 3.5 & 3.6)

**Question:** What are the exact numerical L1 miss ratios across all 8 cache sizes and all 12 SPEC CPU2017 workloads—including Tab-Base and Tab-IC omitted from the main slide charts?

Thesis Table 3.5 on the left reports exact L1 miss ratios across all eight cache capacities for every evaluated synthesizer. Across the active 128-byte to 2-kilobyte knee, Tab-Base incurs 0.355 mean absolute error and Tab-IC incurs 0.237. Both fail because single-digit address errors continually evict warm cache lines. Adding our 64-slot reuse stack cuts active-knee error down to 0.020 MAE. That is 6.2 times lower than HRD at 0.123 and 6.8 times lower than STM at 0.136. At 4 kilobytes, Tab-RD converges cleanly to 0.000, whereas Tab-IC and HRD leak a 0.001 trickle into L2. In Thesis Table 3.6 on the right, Tab-RD beats HRD on nine of twelve SPEC CPU2017 benchmarks. Excluding deepsjeng, Tab-RD achieves the lowest eleven-workload error at 0.142 versus 0.177 for HRD and 0.194 for STM.

## PDF Page 138 (Appendix A-25 · Part II: Tab-RD) — DDR3 Read-Latency & 256 KB Local L2 Matrices (Thesis Tables 3.3, 3.4, 3.7, 3.8)

**Question:** Why does Tab-IC look close in 8-size latency geomean (12.38 vs. 11.93 μs), why does HRD get 4.2% workload latency error despite 0.123 vs. 0.020 L1 miss MAE, and what happens per benchmark?

Thesis Figure 3.2b shows that Tab-IC's 12.38-microsecond geomean versus 11.93 microseconds is an opposite-sign cancellation artifact. Up to 2 kilobytes, stretched instruction-count gaps drain MSHR and DDR3 queues, causing a minus 22.8 percent latency underprediction. Above 4 kilobytes, false misses cause a plus 69 percent overprediction that cancels out in the geomean. By contrast, Tab-RD achieves the lowest 128-byte to 2-kilobyte read-latency MAE at 2.72 microseconds, and 1.37 microseconds up to 1 KB. Tab-RD also holds 4-kilobyte local L2 filtering error to 4.9 percent versus 96.7 percent for HRD. HRD's extra L1 misses hit in 20-cycle L2 SRAM, hiding its 0.123 L1 MAE behind a 4.2 percent latency error. Meanwhile, Tab-RD beats STM on seven of twelve workloads and avoids STM's 7.20-microsecond collapse on deepsjeng.

## PDF Page 139 (Appendix A-26 · Part II: Tab-RD) — Why 631.deepsjeng_s Fails (0.879 vs. 0.063) & Scaling to 2 MB Caches

**Question:** Why did Tab-RD mispredict 631.deepsjeng_s where 100% of reuses occur at RD_0 = 0, and how do we scale beyond the RD <= 64 (4 KB) cap to 32 KB–2 MB multi-level caches?

In deepsjeng, a 10-billion-instruction skip lands inside a four-byte board-initialization write sweep where 15 of 16 accesses hit. Operation, one-digit size, and PC stay fixed, while eleven sweeping decimal address digits shift out of distribution. Conditioning RD after sweeping address digits corrupts reuse-distance prediction and triggers 88 percent false Path-0 cold writes, lifting L1 miss ratio to 0.879. Reordering columns to predict reuse distance before address eliminates this exposure bias and trims Path-1 rows by 47 percent. In Thesis Table 3.9, depth 64 captures 94.7 percent of finite reuses, up from 28.9 percent at zero intervening blocks. Scaling to 2-megabyte caches pairs exact near distances 1 to 64 with 15 log-far bins and an O(log M)-per-access Fenwick tree.

## PDF Page 140 (Appendix A-27 · Part II: Tab-RD) — Uncore Hardware Parameter Sweep Validity Matrix (Single 1M Trace)

**Question:** Once an external vendor receives one 1M-request Tab-RD trace across the privacy boundary, which microarchitectural knobs in gem5 can they validly sweep, which degrade, and which break?

Once an external vendor receives one 1-million-request Tab-RD trace, gem5 sweeps divide into three clear validity tiers. In the supported tier, architects validly sweep 64-byte L1 caches up to 4 kilobytes, 2-to-8-way associativity, and DDR3 queues. Active latency MAE stays at 1.37 to 2.72 microseconds, and LRU, PLRU, and FIFO replay at 4.9 percent L2 error. Accuracy degrades above 4 KB with 18.1 percent L2 error, on SRRIP scans past 64 blocks, and under uniform ΔIC=1 pacing on sparse loops. Extending the Fenwick stack horizon and adding log arrival gaps directly upgrades those three degraded cases. Sweeping 32-byte or 128-byte lines or spatial prefetchers like SPP, Bingo, and BERTI is unsupported. Those sweeps require Part I sectored locality or Part III VitaBeta traces.

## PDF Page 141 (Appendix A-28 · Part II: Tab-RD) — Formal Privacy Threat Model & Keyed 4 KB Page Permutation

**Question:** Since default GPT-2 lacks formal differential privacy and Path 0 (5.3%) emits sampled training addresses, why not just hash a raw 10M trace, and how do we guarantee zero address leakage?

Deterministically hashing blocks in a raw 10-million-request trace fails IP review because it forms a one-to-one block graph. That leaks exact loop trip counts and phase lengths while keeping replay 10 times slower. Default Tab-RD resamples execution into a 1-million-request trace audited by a 5 percent closest-record critic. However, its 5.3 percent Path-0 tail can still emit memorized virtual page prefixes. Applying a secret keyed 4-kilobyte page permutation after stack reconstruction and stripping the PC column gives zero address leakage. Because each 4-kilobyte page holds 64 aligned 64-byte blocks, permuting pages while keeping the 12-bit offset preserves block boundaries. Every reuse distance stays mathematically identical, giving 0.000 miss-ratio distortion while erasing virtual layout. When weight-level privacy is also needed, DP-SGD clipping layers cleanly onto training.

## PDF Page 142 (Appendix A-29 · Part II: Tab-RD) — Synthesis Runtime (Thesis Table 3.2), Neuro-Symbolic Role & A100 Economics

**Question:** Why spend 2h 43m 42s on an A100 GPU when HRD takes 54.6s on CPU, and if the Mattson stack overwrites 94.7% of addresses, what is GPT-2 learning that hex/Block_ID or HRD/STM cannot?

In Thesis Table 3.2, replacing instruction counts with two-digit reuse distances trims scalar rows from 27 to 21 tokens. That cuts causal attention pairs by 39 percent and finishes synthesis in 2 hours and 43 minutes on an A100. Although the stack overwrites 94.7 percent of addresses, it only resolves block identity after GPT-2 predicts the stack depth. Encoding one row per BOS-to-EOS sequence, our 82-million-parameter model learns joint intra-row RD conditioned on operation, address, size, and PC. That lowers active L1 error 6.2 to 6.8 times below HRD and STM, while hexadecimal or block IDs still fail on single-digit slips. Across an IP boundary, external vendors pay zero GPU time and get 10x faster gem5 sweeps at run 1. In-house, Tab-RD breaks even at 60 to 100 runs, whereas VitaBeta breaks even at 2 runs.

## PDF Page 143 (Appendix A-30 · Part II: Tab-RD) — Why Sweep 128B–16KB L1D, 10x Warmup Physics & 4 KB L2 Ratio

**Question:** Nobody builds a 128B or 1KB L1D! Did you shrink L1D just because a 10M trace fits in 4 KB (0.000 miss at 8–16 KB), does 10x compression distort L2 warmup, and isn't HRD's 96.7% 4 KB L2 error a small-denominator artifact?

Sweeping 128 bytes to 16 kilobytes scales cache capacity relative to a 10-million-request window whose active working set spans roughly 64 cache lines. At 8 to 16 kilobytes, every method including broken Tab-Base hits 0.000 miss ratio because the entire working set fits inside L1. Shrinking L1 across 2 to 32 lines exposes true capacity evictions with under 0.01 percent warmup overhead across one million requests. Meanwhile, HRD's 96.7 percent local L2 error at 4 kilobytes is candidly a small-denominator ratio effect noted in Thesis Section 3.4.3. HRD leaks a 0.001 recurring L1 miss trickle that hits in 20-cycle L2 SRAM at 2.41 microseconds, whereas Tab-RD holds L2 ratio to 0.949.

## PDF Page 144 (Appendix A-31 · Part II: Tab-RD) — Memorization Audit: On-Premise Weights, Q_δ DCR Critic, pagemap & (ε,δ)-DP

**Question:** Training a 6-layer GPT-2 (REaLTabFormer) for 2h 43m on one 10M trace has zero (ε,δ)-DP guarantee—cannot membership inference or prefix prompting extract raw PCs, pagemap physical frames, and Path-0 seed addresses?

Our threat model strictly separates on-premise training assets from the synthetic packet stream crossing the corporate IP boundary. Neither the binary, the 10-million-row Pin trace, nor the 6-layer GPT-2 weights ever leave the client site, blocking weight-extraction and prompt attacks. During training, REaLTabFormer applies 10 percent RMASK token regularization and a 5 percent Manhattan closest-record bootstrap critic that halts memorized epochs. Before export, stripping the PC column—which unprefetched gem5 PacketTraceGen never reads—and applying a keyed 4-kilobyte page permutation eliminates physical-frame leakage with 0.000 MRC distortion. Formal epsilon-delta differential privacy via DP-SGD is needed only when releasing model weights or bounding aggregate workload-curve side channels.

## PDF Page 145 (Appendix A-32 · Part II: Tab-RD) — Why Causal GPT-2 + Symbolic RD Over HRD, GAN/Diffusion & xVal/FoNE

**Question:** Why spend 2h 43m on GPT-2 over 55s HRD, STM, Mocktails, tabular GAN/diffusion, or continuous/Fourier number embeddings (xVal, NTL, FoNE)—and how does Tab-RD track reuse across i.i.d. [BOS..EOS] rows?

Analytical cloners decouple trace attributes: HRD splits reads from writes and hardcodes 4-byte packets for 0.123 L1 MAE, while STM collapses to 7.20 microseconds on deepsjeng. Pure neural generators also fail without symbolic reuse distance across both continuous and discrete number encodings. Tabular GANs, VAEs, and xVal continuous MSE heads blur 64-byte block boundaries, with xVal recovering only 6 percent exact 3-digit lookups. Distance-weighted NTL losses collapse multi-digit accuracy to 5.3 percent, and Fourier FoNE embeddings still memorize non-relocatable addresses. In Tab-RD, 21-token causal GPT-2 models joint intra-row context while the persistent 64-slot stack threads exact cross-row block identity at zero vendor GPU cost.

## PDF Page 146 (Appendix A-33 · Part II: Tab-RD) — 2-Way Set Conflicts, Dirty Write-Backs (ReadExReq) & DDR3-1600 FR-FCFS

**Question:** Mattson's stack is strictly fully-associative and read/write-agnostic—how does Tab-RD survive 2-way set-conflict misses, write-allocate dirty evictions (WriteQueue), and DDR3-1600 open-row hits, and why is read latency 32.46 μs?

Although Mattson's stack is fully associative, gem5 validates Tab-RD directly on a 2-way set-associative L1D and 8-way 256-kilobyte L2. Replaying exact 64-byte block sequences on 94.7 percent of reuses preserves set-index collision statistics across 1 to 128 sets at 0.020 MAE. Coupling Op, Size, and PC on one unified read-write stack also preserves dirty-line coalescing across 4 MSHRs and 8 writeback buffers, unlike STM's coin-flip writes. Open-loop PacketTraceGen reports 32.46 microseconds because misses queue across 32-entry read and 64-entry write buffers without ROB stall backpressure. When Path-0 scatters cold writes on deepsjeng or drops page locality above 4 kilobytes, ReadExReq fills and DDR3 row conflicts raise latency to 38.28 and 4.80 microseconds.

## PDF Page 147 (Appendix A-34 · Part II: Tab-RD) — Per-App Residual Audit: Path-0 Accidental Hits, gcc/Stencils & 1-vs-0-Based RD

**Question:** Why did Tab-RD under-predict L1 misses on perlbench_s (0.331 vs. 0.383) and imagick_s (0.116 vs. 0.198), why is suite MAE 0.020 vs. 0.142 per-app, and doesn't 1-based RD_1 <= 64 vs. RD_0 <= 64 skew 94.7%?

Tab-RD slightly under-predicts L1 misses on perlbench at 0.331 versus 0.383 and imagick at 0.116 versus 0.198 due to unrejected Path-0 stack collisions. When Path 0 emits a sampled block that happens to sit inside the 64-slot stack, it creates an accidental hit, which rejection-sampling outside S_t eliminates. On gcc, thousands of compiler PCs inflate cold transitions under 10x compression, while 3D stencils have only 2 to 5 percent immediate reuses yet Tab-RD wins 3 of 4. Sign cancellation across benchmarks also explains why suite-curve MAE is 0.020 while unsigned 11-workload MAE is 0.142. Finally, 1-based depth 64 equals 0-based RD_0 at most 63, shifting Table 3.9's 94.7 percent coverage by under 0.2 percentage points.

## PDF Page 148 (Appendix A-35 · Part III: VitaBeta) — Three-Tier Portability Matrix & Pre-Training Source Invariance

**Question:** When sweeping prefetchers, caches, or ROB/issue widths, when must VitaBeta's Stage 1 profiling (3.54h) or neural weights be recomputed, and does training on bfs-10 bias non-graph workloads?

VitaBeta organizes hardware exploration into three portability tiers, and neural weights never need per-workload retraining. In Tier 1, VitaBeta-β uses practical O(L) CPU-only 1D-TV smoothing at 2.78 percent 4x no-prefetch IPC error with zero GPU time. VitaBeta-α reuses frozen weights trained once for 30 minutes on the 10-billion-instruction bfs-10 trace. Across 116 SPEC and GAP traces in Thesis Table 4.6, swapping pre-training sources yields 0.23 points max IPC spread. Z-score normalization removes scale differences across graph and non-graph regimes. In Tier 2, unseen prefetchers reuse the keep-list directly, and projected cache scaling spans 16 KB to 2 MB. Tier 3 core width, ROB size, or branch changes need one Stage 1 pass, breaking even at 2 runs.

## PDF Page 149 (Appendix A-36 · Part III: VitaBeta) — 8-Backbone & CPD Ablation: Neural vs. Convex Stall Recovery

**Question:** Why use a Transformer at all—does VitaBeta work without Transformers/LLMs via CPU-only 1D-TV (VitaBeta-β, 2.78% IPC error), and what does frozen ImputeFormer (VitaBeta-α) add across all 8 backbones?

VitaBeta-β directly answers whether a neural network is required: with zero weights and zero GPUs, practical O(L) 1D-TV achieves 2.78 percent 4x no-prefetch IPC error and 1.38 percent miss error. That proves ordered transition-window pruning alone suffices for fast and accurate simulation. However, piecewise-constant 1D-TV creates small staircases on gradual warmup ramps and oscillatory workloads. On those traces, frozen VitaBeta-α cuts cache-latency error by 16 percent, from 1.92 down to 1.61 percent, and tightens IPC standard deviation from 2.20 to 1.80 percent. Across all eight backbones in Thesis Figure 4.10, O(W·C) router attention beats basis-expansion TEFN and CNN ModernTCN. In Thesis Table 4.7, expected O(L) AR-CPD pairs with TimeMixer at 2.18 percent 2x IPC error versus 2.87 percent for L2-CPD.

## PDF Page 150 (Appendix A-37 · Part III: VitaBeta) — Baseline Fairness: Re-SimPoint, SMARTS & ML Surrogates

**Question:** How does VitaBeta compare against intra-region Re-SimPoint (5.6 / 11.9 / 26.4% IPC error on 500M GAP traces) with or without warmup, and against SMARTS, Constable, and ML cycle surrogates?

Inside a 500-million-instruction SimPoint trace, Re-SimPoint hits a warmup trap whether warmup stays short or is lengthened. With 50,000-instruction warmup across 50 1M cuts at 10x on 20 GAP traces, cold LLC state drives Re-SimPoint error from 5.6 to 26.4 percent. Adding 30 million warmup instructions across 50 cuts totals 1.5 billion instructions—three times larger than the slice—collapsing speedup. VitaBeta avoids this trap by concatenating ordered windows into one stream with live warmup. That reaches 4.2 to 9.6 percent GAP error at up to 9.87x intra-region speedup. Meanwhile, SimPoint and LoopPoint select outer regions and stack multiplicatively with VitaBeta. SMARTS requires live checkpoints unavailable in fixed traces, Constable stalls below 1.08x, and SimNet needs 30-plus GPU hours per core.

## PDF Page 151 (Appendix A-38 · Part III: VitaBeta) — Single-Core 126-Trace Accuracy Matrix (504 Runs Across 4 Configs)

**Question:** How do VitaBeta's errors distribute across quartiles (Q1 / Median / Q3), all 4 prefetcher configurations (504 runs/budget), and all 4 benchmark suites including branch and TLB metrics?

Across all 126 BERTI traces in subplot (a), per-trace IPC error stays tightly bounded without hiding outliers behind a mean. Median IPC error stays at 1.30, 2.14, and 2.51 percent across 2x, 4x, and 10x pruning. Third quartiles stay at 2.75, 4.27, and 5.13 percent. Across all 504 runs per budget in Thesis Table 4.5, replay speedup scales smoothly to 1.95x, 3.90x, and 9.23x. Consolidated 504-run mean IPC error stays at 3.46, 4.32, and 5.47 percent, with cache-miss error under 4.1 percent. Because kept windows stay contiguous, Hashed Perceptron branch error stays between 0.12 and 0.49 percent. SPEC and GAP DTLB error stays within 3.7 percent, while sparse Server TLB studies cap pruning at 4x.

## PDF Page 152 (Appendix A-39 · Part III: VitaBeta) — Unseen Hardware Prefetcher DSE (SPP, Bingo, BERTI) & Boundary Behavior

**Question:** Can one no-prefetch keep-list accurately rank unseen prefetchers (SPP, Bingo, BERTI) up to 10x pruning without re-profiling, and why does coverage error stay <=0.66% mean while accuracy drifts 5.80% at 10x?

Yes, one no-prefetch keep-list ranks all three unseen prefetchers with exact 1.00 rank correlation up to 10x with zero re-profiling. Ground-truth speedups rank L2C SPP at 34.5 percent ahead of L2C Bingo at 27.8 percent and L1D BERTI at 20.3 percent. Worst-case pairwise pruning shift is 0.65 percentage points, giving a 10.3x safety margin under the 6.70-point gap. Thesis Table 4.4 shows coverage error stays within 0.66 percent while accuracy error reaches 5.80 percent at 10x. Kept transition windows preserve miss-heavy working-set shifts, protecting useful prefetch coverage across budgets. Late-window prefetches issued right before a boundary cut lose their skipped demand load across the boundary, shifting issued accuracy without disturbing IPC ranking.

## PDF Page 153 (Appendix A-40 · Part III: VitaBeta) — Why Stage 1 Needs OoO ROB Anchors & 64B Window Concatenation

**Question:** Since Stage 1 already computes 64B stack reuse distance (RD), why spend 3.54h on an out-of-order ROB pass instead of segmenting functional RD directly—and why doesn't concatenating 64B windows corrupt x86 decode, branches, or LLC state?

Pure functional reuse distance tracks single-level LRU recency, missing four out-of-order effects in the top-left table. It treats 16 parallel misses the same as 16 serial pointer-chasing stalls in mcf or bfs. On 602.gcc, L1D miss swings up to 8.5 percent hit L2 and hide inside the ROB, causing zero false cuts. Functional RD is also blind to branch squashes, L1I misses, and DDR5 bank stalls. Stage 1 ROB commit batch anchors hold median boundary accuracy at 96.8 percent at 2x and 95.4 percent at 4x. For concatenation at top right, ChampSim seeks across pre-decoded 64-byte records, giving zero decode crashes and under 0.5 percent branch error. Only cyclic arrays larger than the 2-megabyte LLC rotate tags across skipped loops, keeping worst-case tail error below 17.5 percent.

## PDF Page 154 (Appendix A-41 · Part III: VitaBeta) — 4-Core Full-System gem5 (SkyLakeCPU + Ruby MESI) on NPB-A

**Question:** How does VitaBeta reach 23.91x speedup (5.55x over LoopPoint) in 4-core full-system gem5 without breaking OS threads or Ruby MESI coherence, and why is LU miss error 37.5% while IPC error is 9.0%?

In 4-core full-system gem5 booting Ubuntu via KVM, VitaBeta never deletes instructions from live OS threads. Synchronized PcCountTracker micro-checkpoints switch all four cores into SkyLakeCPU timing with shared 2-megabyte Ruby MESI warmup. Stacking intra-region pruning onto LoopPoint's 4.31x region selection reaches 23.91x whole-program geomean speedup. That is 5.55x faster than LoopPoint alone, and 11.0x excluding compute-bound EP and FT. Unweighted seven-app geomean error is 9.93 percent on IPC and 8.96 percent on cache misses, while 18-region multiplicity-weighted error is 9.57 percent on IPC and 16.3 percent on misses. LU reaches 37.5 percent miss error because per-thread IPC anchors miss cross-core wavefront invalidations, yet out-of-order ROB overlap holds LU IPC error to 9.0 percent.

## PDF Page 155 (Appendix A-42 · Part III: VitaBeta) — Cluster Wall-Clock Amortization (Thesis Eq. 4.10) & Operational Boundaries

**Question:** Counting cluster preparation (~10.75h) and per-trace Stage 1–PELT cost (4.42h), how much wall-clock time does VitaBeta 10x save on a 64-worker 504-run campaign, and what are its scope boundaries?

Across 504 ChampSim runs on a 64-worker cluster in Thesis Eq. 4.10, unpruned 1x simulation takes 78.69 wall-clock hours, or 3.3 days. Under VitaBeta 10x, 10.75 hours of cluster preparation plus 8.53 hours of 504-run replay finishes in 19.28 hours. That delivers 4.08x net speedup and saves 59.4 cluster hours. Per trace, CPU-only VitaBeta-β totals 4.96 hours at design 1 and 5.50 hours at design 2, a 1.82x speedup reaching 6.56x by 20 runs. Four operational scope rules guide deployment in the bottom-right table. First, cap sparse Server TLB studies below 0.05 MPKI at 4x pruning. Second, for sub-tile L1D regimes projected at 8.55 percent error for 16 KB, re-profile Stage 1 below 48 KB, and third, add Ruby invalidation anchors for LU.

## PDF Page 156 (Appendix A-43 · Part III: VitaBeta) — ChampSim 64B fseek Concatenation Safety & >2 MB Streaming Tail

**Question:** Jumping 500,000 instructions via fseek teleports the PC, severs register chains, and leaves stale BTB, Perceptron, MSHR, and prefetcher state—why doesn't ChampSim deadlock, and when DOES concatenation fail?

ChampSim trace mode never executes instruction semantics or computes virtual addresses from register values; each 64-byte record already stores resolved addresses and register IDs. When fseek jumps across a dropped loop, physical register IDs simply drive scoreboarding and drain cleanly within one 512-entry reorder-buffer flush. Because merged kept windows span 71,000 to 24 million instructions and enforce a 256-instruction floor, boundary transients amortize below half a percent branch error. The real failure boundary is cyclic streaming arrays larger than the 2-megabyte L2 in bwaves, GemsFDTD, roms, and mcf, which reaches 17.5 percent tail error.

## PDF Page 157 (Appendix A-44 · Part III: VitaBeta) — Neural vs. 0-GPU Condat 1D-TV, Zero-Shot Physics & 10x JVM TLB Outlier

**Question:** Why use ImputeFormer (3.70%) if 20 lines of 0-GPU Condat 1D-TV gets 2.78% at 4x—and how can one bfs-10 graph trace transfer zero-shot while Server 10x TLB error hits 30–40%?

At 4x no-prefetch pruning, CPU-only Condat 1D-TV reaches 2.78 percent error because it denoises each trace's exact Stage 1 commit rates directly in-domain. Frozen ImputeFormer pays a 0.75-point zero-shot gap versus 2.95 percent in-domain training, yet cuts memory-latency error to 1.61 percent and standard deviation to 1.80 percent. In the eight-backbone shootout, local convolutions blur step cliffs past 4.55 percent miss error, while 12-feature normalization holds single-trace transfer within 0.23 points. Finally, 10x Server TLB error hits 30 to 40 percent under garbage-collection page walks, though 99 percent STLB hits cap IPC error at 4.0 percent.

## PDF Page 158 (Appendix A-45 · Part III: VitaBeta) — Empirical vs. Analytical Cache Scope & Core-Width Re-Anchoring Contract

**Question:** You anchored ROB rates on one 512-ROB, 48 KB L1D core and used analytical power-law formulas for 16–128 KB L1D—does one pruned trace actually transfer across ROB depth, issue width, or tile cliffs?

We separate empirically measured runs, analytical cache projections, and un-claimed core transfers with complete transparency. All 504 ChampSim runs measure the 48-kilobyte L1D and 512-kilobyte L2 across four prefetchers, while 16-to-128-kilobyte curves are anchored power-law projections. We also flag the discrete tile-eviction cliff when shrinking L1D from 48 to 16 kilobytes, where error jumps from 4.85 to 8.55 percent. Keep-lists do not transfer blind across reorder-buffer depth or issue width; changing core width requires one 3.54-hour Stage 1 pass with zero neural retraining.

## PDF Page 159 (Appendix A-46 · Part III: VitaBeta) — Why Not Fewer LoopPoint Clusters (k=4)? 4-Core gem5 Bias & Coherence

**Question:** On 4-core gem5, VitaBeta raises LoopPoint IPC error from 4.2% to 9.9% and hits 16.3% weighted miss error (37.5% on LU)—why not just cut LoopPoint from 18 to 4 clusters, and why did unweighted miss error drop 13.3% to 9.0%?

Cutting LoopPoint from 18 active clusters down to 4 pushes k-means far below its Bayesian Information Criterion knee and deletes entire macroscopic program phases. Instead, VitaBeta keeps all 18 LoopPoint regions and exact cluster weights while compressing redundant steady loops inside each 400-million-instruction slice by 5.55 times. OpenMP spin loops in libgomp and pthread libraries are masked via process memory maps, while synchronized PC-count markers warm Ruby MESI caches before measurement. Four-core unweighted miss error drops from 13.3 to 9.0 percent by opposite-sign bias cancellation, whereas weighted miss error hits 16.3 percent from LU wavefront invalidations.

## PDF Page 160 (Appendix A-47 · Part III: VitaBeta) — Why Unweighted N_kept/C_kept Is Unbiased, Floor Clamping & <1 pp Margins

**Question:** If VitaBeta keeps phase transitions and drops 80–90% of steady loops without instruction weights, why doesn't N_kept/C_kept systematically underestimate IPC—and can 10x pruning resolve sub-1% prefetcher deltas?

VitaBeta avoids systematic low-IPC bias because Stage 4 places symmetric windows straddling both sides of every step cliff and expands them until filling budget B. At typical dial values near 280, kept windows capture tens of thousands of steady-state instructions alongside transitions in matching proportions. When hyper-phasic traces exceed budget even at lambda zero, Algorithm 4.1 clamps at the 256-instruction floor, giving 9.23x realized speedup instead of 10x. For sub-one-percent prefetcher threshold tuning, we recommend 2x or 4x pruning at 0.32 to 0.62 percent error rather than 10x screening.

## PDF Page 161 (Appendix A-48 · Part I: GPUsim) — L2 Floor (210c / 160c) vs. Dynamic Workload Latency

**Question:** Are L2 hit latencies (210c on RTX 3090 Ti and 160c on RTX 5090) fixed constants across all workloads, and why does abstracting per-flit NUCA crossbar jitter keep <10% IPC Mean APE?

No, effective L2 and DRAM arrival times vary dynamically across workloads inside our global event heap. The 210-cycle Ampere and 160-cycle Blackwell numbers are physical lower-bound floors under locked clocks, ensuring zero causal rollbacks. In Equation 5.3, each request completes at the maximum of that unloaded floor, in-flight MSHR merge readiness, and FIFO bandwidth readiness. Consequently, hit and miss arrivals stretch from 160 or 210 cycles past 800 cycles under MSHR merges, serialized atomics, and GDDR saturation. Abstracting per-flit crossbar hop jitter keeps mean IPC error below 10 percent because XOR slice hashing and multi-sector barriers average local and remote hops. That deliberate abstraction unlocks our 160-to-210-cycle lookahead window and delivers over 20x simulation speedup at 1.37 percent synchronization cost.

## PDF Page 162 (Appendix A-49 · Part I: GPUsim) — Silicon NCU Ground Truth vs. Exact Sectored Stack Tree

**Question:** On Slide 30 (44.5% to 1.5% L1 error), do we validate against real silicon Nsight Compute (NCU) hardware counters or only against an exact software LRU cache model?

The 44.5-to-1.5-percent Global L1 Lookup-Hit error on Slide 30 is validated directly against held-out RTX 5090 silicon Nsight Compute counters. Across 339 workloads and 11,558 launches, Global L1 Miss error drops to 0.19 percent and Unified L1 Hit-Rate error drops to 1.70 percent. Physical silicon has a fixed 128-kilobyte L1 macro, so Nsight Compute cannot sweep unbuilt cache capacities during pre-RTL exploration. Therefore, our second ground truth evaluates 12 cache sizes from 128 bytes to 256 kilobytes against the exact sectored Mattson stack tree. Coupled sectored HRD-HOTL achieves 0.41 percentage-point error on Blackwell, 44.3 times lower than 18.17 points under tick-gap HOTL. At the physical 128-kilobyte point, both ground truths agree cleanly, combining 0.41-point curve fidelity with 1.5-to-1.7-percent silicon NCU error.

## PDF Page 163 (Appendix M-01 · Archive) — Extended Formula & Locality Trilogy Architecture Map

**Question:** Extended Archive M-01 (Linked from Slide 2, PDF Page 3) — Extended Formula & Locality Trilogy Architecture Map.

This archival diagram shows the complete mathematical mapping across all three thesis parts. GPUsim updates coupled shared line tags and 32-byte sectors across 128-byte lines in O(1) time per access across an O(N) pass. Tab-RD encodes 64-slot 64-byte stack depths, and VitaBeta recovers per-instruction stalls across ROB commit batches.

## PDF Page 164 (Appendix M-02 · Archive) — Full SIMT GPU vs. Out-of-Order CPU Pipeline Comparison

**Question:** Extended Archive M-02 (Linked from Slide 11, PDF Page 12) — Full SIMT GPU vs. Out-of-Order CPU Pipeline Comparison.

This four-panel comparison contrasts an in-order SIMT GPU sub-core against a speculative out-of-order CPU core. GPU sub-cores omit branch speculation, register renaming, and ROBs, relying on six scoreboards. Dropping coupled warps deadlocks BAR.SYNC barriers and corrupts shared L1 state.

## PDF Page 165 (Appendix M-03 · Archive) — Pre-Volta Lockstep Masking vs. Post-Volta Per-Thread Register File

**Question:** Extended Archive M-03 (Linked from Slide 8, PDF Page 9) — Pre-Volta Lockstep Masking vs. Post-Volta Per-Thread Register File.

Pre-Volta GPUs shared one program counter per warp and used operand-collector queues. Post-Volta Ampere and Blackwell SMs give each thread an independent PC and 23 compiler control bits. A two-bank register file plus register reuse cache feeds operands deterministically.

## PDF Page 166 (Appendix M-04 · Archive) — Theoretical Origins: Chandy-Misra PDES & Mattson/HOTL Locality

**Question:** Extended Archive M-04 (Linked from Slide 13, PDF Page 14) — Theoretical Origins: Chandy-Misra PDES & Mattson/HOTL Locality.

GPUsim combines conservative Chandy-Misra parallel discrete-event simulation with Higher-Order Theory of Locality. Minimum L2 hit latency provides an O(1) stall-jump lookahead floor across parallel SMs. Simultaneously, O(1)-per-access five-integer shadow records extend Denning-Ding footprint math to sectored GPU caches.

## PDF Page 167 (Appendix M-05 · Archive) — State-of-the-Art GPU Simulator Taxonomy

**Question:** Extended Archive M-05 (Linked from Slide 20, PDF Page 21) — State-of-the-Art GPU Simulator Taxonomy.

This four-panel taxonomy contrasts cycle-driven shift arrays, unit-tick event heaps, and scalar locality models against GPUsim. Combining compiler-guided O(1) stall jumps, L2 lookahead, and O(1)-per-access sectored HOTL delivers fast cycle timing and online MRCs together.

## PDF Page 168 (Appendix M-06 · Archive) — Three-Panel Cycle-Stepped vs. Next-Event SM Simulator Loops

**Question:** Extended Archive M-06 (Linked from Slide 23, PDF Page 24) — Three-Panel Cycle-Stepped vs. Next-Event SM Simulator Loops.

These three pseudocode loops contrast legacy cycle ticking against GPUsim's next-event loop. Cycle-driven engines iterate over every clock, every SM, every sub-core, and every warp queue. GPUsim jumps in O(1) per SM-wide stall directly to the minimum readiness or DRAM fill timestamp.

## PDF Page 169 (Appendix M-07 · Archive) — Complete Five-Class Shared-L2 Latency & Lookahead Table (Thesis Table 5.4)

**Question:** Extended Archive M-07 (Linked from Slide 28, PDF Page 29) — Complete Five-Class Shared-L2 Latency & Lookahead Table (Thesis Table 5.4).

This reference table lists all five shared-L2 transaction classes and their causal lookahead bounds. Clean hits, full-sector write-validate hits, sector misses, atomic operations, and evictions all respect the physical L2 hit floor. Multi-SM O(log P) min-heap synchronization adds only 1.37 percent runtime overhead.

## PDF Page 170 (Appendix M-08 · Archive) — CuTe Tensor Layouts, 32-Lane Bit Slicing & Warp Coalescing

**Question:** Extended Archive M-08 (Linked from Slide 33, PDF Page 34) — CuTe Tensor Layouts, 32-Lane Bit Slicing & Warp Coalescing.

CuTe layout algebra maps logical tensor shapes and strides onto linear memory offsets before RTL design. Paired 32-lane bit slicing determines how warp addresses coalesce across 128-byte cache lines, shared line tags, and 32-byte sectors.

## PDF Page 171 (Appendix M-09 · Archive) — Algebraic F₂ XOR Shared-Memory Bank Swizzling

**Question:** Extended Archive M-09 (Linked from Slide 33, PDF Page 34) — Algebraic F₂ XOR Shared-Memory Bank Swizzling.

NVIDIA CUTLASS eliminates shared-memory bank conflicts using bitwise XOR address swizzling over F2. XORing row bits into column bank indices makes every row and column permutation bijective. GPUsim models exact XOR swizzled bank conflicts in a single bit-matrix step.

## PDF Page 172 (Appendix M-10 · Archive) — Sectored L1 4-Bit MSHR, Streaming (.EF) & Store Residency

**Question:** Extended Archive M-10 (Linked from Slide 31, PDF Page 32) — Sectored L1 4-Bit MSHR, Streaming (.EF) & Store Residency.

This two-panel L1 reference plate pairs 4-bit per-sector MSHRs on the left with streaming dot-EF insertion and written-sector residency on the right. In the main deck, we unpacked these mechanisms onto Slides 30 and 31 for clarity.

## PDF Page 173 (Appendix M-11 · Archive) — Worked Six-Bundle Sectored HOTL Histogram Closure Audit

**Question:** Extended Archive M-11 (Linked from Slide 40, PDF Page 41) — Worked Six-Bundle Sectored HOTL Histogram Closure Audit.

This closure audit traces the exact 64-bin logarithmic reuse-time histogram updates across our six-bundle, 12-sector GPU trace. Coupled path-max gaps assign Line A sectors to their exact eviction bins in O(1) per access. All 63 non-straddling bins evaluate analytically in O(B) steps with zero quantization drift.

## PDF Page 174 (Appendix M-12 · Archive) — Sectored Cache Locality Ablation Study (SM86 & SM120)

**Question:** Extended Archive M-12 (Linked from Slide 44, PDF Page 45) — Sectored Cache Locality Ablation Study (SM86 & SM120).

This ablation isolates each component of GPUsim's sectored locality model on SM86 and SM120. Removing tag-sector coupling or the coalesced volume clock raises MRC error above 15 percentage points. Combining all components brings L1 sweep MAE down to 0.44 and 0.41 points.

## PDF Page 175 (Appendix M-13 · Archive) — Hardware Calibration & NVBit Reconciliation Ablation

**Question:** Extended Archive M-13 (Linked from Slide 44, PDF Page 45) — Hardware Calibration & NVBit Reconciliation Ablation.

This hardware ablation removes microarchitectural fidelity features one by one across 625 workloads. Disabling full-sector L2 Write-Validate, 4-bit sector MSHRs, or local spill interleaving doubles cache and IPC error. Full calibration keeps elapsed IPC error at 9.2 percent on Ampere and 9.9 percent on Blackwell.

## PDF Page 176 (Appendix M-14 · Archive) — Full 625-Workload Scatter Parity & Error CDF Distributions

**Question:** Extended Archive M-14 (Linked from Slide 44, PDF Page 45) — Full 625-Workload Scatter Parity & Error CDF Distributions.

These scatter plots and cumulative distribution curves cover all 625 workloads across RTX 3090 Ti and RTX 5090. Over 85 percent of kernels fall within 15 percent of silicon Nsight Compute elapsed cycles. Remaining outliers stem from dual-issue overlap and async TMA port contention.

## PDF Page 177 (Appendix M-15 · Archive) — Per-Suite Accuracy Breakdown Across All Six GPU Benchmark Suites

**Question:** Extended Archive M-15 (Linked from Slide 44, PDF Page 45) — Per-Suite Accuracy Breakdown Across All Six GPU Benchmark Suites.

This per-suite breakdown covers all six GPU suites totaling 625 workloads: SOL-ExecBench L1, L2, and Quant, FlashInfer, CUTLASS 3.x, and SimBench. Overall elapsed IPC error averages 9.2 percent on Ampere and 9.9 percent on Blackwell.

## PDF Page 178 (Appendix M-16 · Archive) — Uniform Digit Cross-Entropy vs. Stepwise 64B Cache-Block Miss

**Question:** Extended Archive M-16 (Linked from Slide 61, PDF Page 62) — Uniform Digit Cross-Entropy vs. Stepwise 64B Cache-Block Miss.

This plate illustrates Root Cause 2: why uniform per-digit cross-entropy clashes with 64-byte cache blocks. A +1-byte offset and a +200-byte block jump incur identical one-quarter token loss, despite opposite cache hit outcomes.

## PDF Page 179 (Appendix M-17 · Archive) — Worked 64-Slot Stack Lookup, 2-Way Address Mux & MRU Update

**Question:** Extended Archive M-17 (Linked from Slide 69, PDF Page 70) — Worked 64-Slot Stack Lookup, 2-Way Address Mux & MRU Update.

This worked reconstruction plate traces request t=4 through Tab-RD's 64-slot stack and two-way address mux. Predicting depth RD=3 bypasses noisy address 3,872, restores exact block 57 at address 3,672, and promotes block 57 to MRU.

## PDF Page 180 (Appendix M-18 · Archive) — Three-Generation CPU Sampling: SimPoint, BarrierPoint & LoopPoint

**Question:** Extended Archive M-18 (Linked from Slide 75, PDF Page 76) — Three-Generation CPU Sampling: SimPoint, BarrierPoint & LoopPoint.

This three-panel plate compares single-thread SimPoint 15-D random projection, inter-barrier BarrierPoint, and multi-threaded LoopPoint. Because each sampled slice still spans 400M to 500M instructions and takes roughly five hours, VitaBeta prunes redundant warm loops inside each slice.

## PDF Page 181 (Appendix M-19 · Archive) — Thesis Table 4.1 Filter Ceiling & Re-SimPoint Sub-Window Warmup

**Question:** Extended Archive M-19 (Linked from Slide 79, PDF Page 80) — Thesis Table 4.1 Filter Ceiling & Re-SimPoint Sub-Window Warmup.

This combined preliminary study pairs Constable's 1.06x-to-1.08x load-elimination Amdahl wall from Thesis Table 4.1 with Re-SimPoint sub-window warmup blowup. Cutting a 500M slice into 50 disconnected 1M snippets leaves only 50,000 warmup instructions per cut, pushing GAP cold-LLC error to 26.4 percent.

## PDF Page 182 (Appendix M-20 · Archive) — Stage 3 Full Plate: Expected O(L) AR(1)-PELT & Warmup Ramp

**Question:** Extended Archive M-20 (Linked from Slide 90, PDF Page 91) — Stage 3 Full Plate: Expected O(L) AR(1)-PELT & Warmup Ramp.

This unmasked Stage 3 plate pairs expected O(L) AR(1)-PELT trend segmentation with a real bfs-8 cache-warming ramp. Fitting local linear trends instead of flat means avoids false staircase cuts during gradual warmup while catching sharp phase boundaries at 96.8 percent accuracy.

## PDF Page 183 (Appendix M-21 · Archive) — Methodological Origins: Masked Sequence Imputation & Trend Cuts

**Question:** Extended Archive M-21 (Linked from Slide 81, PDF Page 82) — Methodological Origins: Masked Sequence Imputation & Trend Cuts.

This conceptual diagram links VitaBeta's core algorithms to masked stall recovery, practical O(L) 1D-TV smoothing, and trend changepoint detection. Self-supervised router attention separates ROB commit bursts using 64-byte reuse distances. Five-prefix-sum AR(1)-PELT isolates true working-set shifts in expected O(L) time.

## PDF Page 184 (Appendix M-22 · Archive) — Complete 12-D Stage-1 Locality Feature Schema & Z-Score Alignment

**Question:** Extended Archive M-22 (Linked from Slide 84, PDF Page 85) — Complete 12-D Stage-1 Locality Feature Schema & Z-Score Alignment.

This table lists all 12 architecture-agnostic Stage-1 features extracted during our single profiling pass. Features cover instruction mix, branch behavior, address strides, and 1-based 64-byte data and instruction LRU stack depths. Per-slice Z-score normalization aligns diverse workloads onto zero mean and unit variance.

## PDF Page 185 (Appendix M-23 · Archive) — Cross-Batch Reuse Consistency & Low-Rank O(WC) Stall Recovery

**Question:** Extended Archive M-23 (Linked from Slide 84, PDF Page 85) — Cross-Batch Reuse Consistency & Low-Rank O(WC) Stall Recovery.

This derivation shows how batch-average consistency constrains per-instruction stall recovery across ROB commit batches. Pairing observed commit batch rates with 15 percent feature masking makes per-instruction stalls identifiable. Low-rank O(W·C) router attention keeps complexity linear in context length.

## PDF Page 186 (Appendix M-24 · Archive) — Stage 2a Full Plate: 12-D Masked ImputeFormer & Recovered Throughput

**Question:** Extended Archive M-24 (Linked from Slide 87, PDF Page 88) — Stage 2a Full Plate: 12-D Masked ImputeFormer & Recovered Throughput.

This unmasked Stage 2a plate shows frozen ImputeFormer taking strictly 12-dimensional trace features as input while batch rates supervise only the consistency loss. One 30-minute zero-shot pass on bfs-10 weights achieves 3.70 percent no-prefetch IPC error and 4.32 percent across four prefetcher configs.

## PDF Page 187 (Appendix M-25 · Archive) — Stage 2b Architecture: Exact Convex 1D-TV Solver (Practical O(L))

**Question:** Extended Archive M-25 (Linked from Slide 88, PDF Page 89) — Stage 2b Architecture: Exact Convex 1D-TV Solver (Practical O(L)).

Stage 2b replaces neural inference with Condat's exact convex 1D total-variation solver running in practical O(L) time on CPU. Total variation flattens high-frequency ROB commit jitter while preserving sharp step jumps at phase boundaries. It requires zero GPUs and achieves 2.78 percent IPC error at 4x no-prefetch pruning.

## PDF Page 188 (Appendix M-26 · Archive) — Stage 3 Prefix-Sum & Expected O(L) AR(1)-PELT Dynamic Programming

**Question:** Extended Archive M-26 (Linked from Slide 90, PDF Page 91) — Stage 3 Prefix-Sum & Expected O(L) AR(1)-PELT Dynamic Programming.

This plate gives the complete five-tuple prefix-sum algebra and dynamic programming recursion for AR(1)-PELT. Maintaining five running sums evaluates any candidate segment fit in O(1) time per candidate. PELT pruning reduces expected segmentation time across regular phase shifts to O(L).

## PDF Page 189 (Appendix M-27 · Archive) — Cross-Suite Zero-Retraining Transferability & Break-Even Curve

**Question:** Extended Archive M-27 (Linked from Slide 92, PDF Page 93) — Cross-Suite Zero-Retraining Transferability & Break-Even Curve.

Cross-suite transfer experiments train ImputeFormer on disjoint benchmark families and test on unseen suites. Leaving out SPEC, GAP graph, or server suites shifts IPC error by less than 0.25 percentage points. One-time profiling breaks even by the second hardware configuration.

## PDF Page 190 (Appendix M-28 · Archive) — Eight-Model Sequence Backbone & Changepoint Detector Matrix

**Question:** Extended Archive M-28 (Linked from Slide 92, PDF Page 93) — Eight-Model Sequence Backbone & Changepoint Detector Matrix.

This eight-backbone and changepoint ablation compares ImputeFormer and practical O(L) 1D-TV against 1D-CNN, BiLSTM, SAITS, TimesNet, and TimeMixer. Attention backbones and CPU 1D-TV cut cache miss error 3x compared to local convolutions. Boundary-weighted accuracy reaches 96.8 percent at 2x and 95.4 percent at 4x.

## PDF Page 191 (Appendix M-29 · Archive) — Single-Core Error Quartile Boxplots Across 126 Traces (2x–10x)

**Question:** Extended Archive M-29 (Linked from Slide 92, PDF Page 93) — Single-Core Error Quartile Boxplots Across 126 Traces (2x–10x).

These boxplots show per-trace error quartiles across all 126 single-core BERTI traces at 2x, 4x, and 10x pruning. Interquartile spreads remain tightly concentrated below 6 percent across all three compression ratios. Consolidated wall-clock replay speedup reaches 9.23x at 10x pruning.

## PDF Page 192 (Appendix M-30 · Archive) — Restored 2x Five-Metric Benchmark (Thesis Fig. 4.6) & 2x/4x/10x

**Question:** Extended Archive M-30 (Linked from Slide 92, PDF Page 93) — Restored 2x Five-Metric Benchmark (Thesis Fig. 4.6) & 2x/4x/10x.

This restored Thesis Figure 4.6 benchmark adds 2x suite-level IPC and speedup bars—GAP 4.04 percent, SPEC06 2.50 percent, SPEC17 2.25 percent, and Server 1.37 percent—alongside 4x and 10x. Consolidated 504-run IPC error averages 3.46, 4.32, and 5.47 percent, with 2.18 percent TimeMixer-AR at 2x and 2.78 percent CPU-only at 4x.

## PDF Page 193 (Appendix M-31 · Archive) — Hardware Prefetcher Mechanisms (BERTI, Bingo, SPP) & Profiling

**Question:** Extended Archive M-31 (Linked from Slide 93, PDF Page 94) — Hardware Prefetcher Mechanisms (BERTI, Bingo, SPP) & Profiling.

This prefetcher primer explains spatial L2C Bingo, local-delta L1D BERTI, and path-confidence L2C SPP alongside unbiased profiling. Profiling with prefetchers turned off avoids biasing retained windows toward any single predictor's hits. Worst-case 0.65-point pairwise drift stays 10.3x smaller than the 6.70-point true gap.

## PDF Page 194 (Appendix M-32 · Archive) — Multi-Level L1D & L2 Cache Capacity Sensitivity Curves

**Question:** Extended Archive M-32 (Linked from Slide 93, PDF Page 94) — Multi-Level L1D & L2 Cache Capacity Sensitivity Curves.

This sensitivity plate pairs direct 4x ChampSim replay at 48-kilobyte L1D and 512-kilobyte L2 with analytical capacity-scaling projections from 16 kilobytes to 2 megabytes. Projected IPC and miss errors stay below 8.6 percent at 16 kilobytes and fall to 2.4 percent at 2 megabytes.

## PDF Page 195 (Appendix M-33 · Archive) — Managed & Web Server Workloads (JVM, Node.js, PHP-FPM)

**Question:** Extended Archive M-33 (Linked from Slide 96, PDF Page 97) — Managed & Web Server Workloads (JVM, Node.js, PHP-FPM).

Evaluating ten managed JVM, Node.js, and PHP-FPM server traces keeps IPC error at or below 3.96 percent. Including one-time profiling, a 504-run campaign drops from 78.7 cluster hours down to 19.3 hours.

## PDF Page 196 (Appendix M-34 · Archive) — CUDA Thread Hierarchy to Silicon Die & Sectored L2

**Question:** Extended Archive M-34 (Linked from Slide 7, PDF Page 8) — CUDA Thread Hierarchy to Silicon Die & Sectored L2.

This hierarchy plate follows a kernel from threads to warps, thread blocks, and SMs on the silicon die. An RTX 3090 Ti has 84 SMs and an RTX 5090 has 170. All SMs reach a shared sectored L2 through 32-byte links.

## PDF Page 197 (Appendix M-35 · Archive) — Inside One Post-Volta SM & Sub-Core (SMSP) Datapath

**Question:** Extended Archive M-35 (Linked from Slide 8, PDF Page 9) — Inside One Post-Volta SM & Sub-Core (SMSP) Datapath.

This datapath plate opens one post-Volta SM into four in-order sub-cores, each with a warp scheduler, register file, math pipes, and tensor core. Resident registers let a stalled warp be replaced in zero cycles.

## PDF Page 198 (Appendix M-36 · Archive) — State-of-the-Art GPU Simulators & Cache Locality Models (Thesis Table 5.1)

**Question:** Extended Archive M-36 (Linked from Slide 20, PDF Page 21) — State-of-the-Art GPU Simulators & Cache Locality Models (Thesis Table 5.1).

This table compares GPUsim with GPGPU-Sim, Accel-Sim, MICRO 2025, event-tick MGPUSim, NVArchSim, and GPU reuse-distance models. Prior cycle-driven tools run at roughly 1 to 54 KIPS. GPUsim combines O(1) stall jumps, sector MSHRs, hardware TMA, and online sectored MRCs at 552.6 KIPS geomean across three kernel families.

## PDF Page 199 (Appendix M-37 · Archive) — 23-Bit SASS Control Prefix, Stall Bitmasks & Readiness Equations

**Question:** Extended Archive M-37 (Linked from Slide 25, PDF Page 26) — 23-Bit SASS Control Prefix, Stall Bitmasks & Readiness Equations.

This reference plate gives the complete 23-bit SASS control prefix and six-scope readiness equations unpacked onto Slides 24 and 25. Bit-sliced wait masks, 1-to-15-cycle stalls, and barrier indices feed O(1)-per-issue readiness updates across every warp.

## PDF Page 200 (Appendix M-38 · Archive) — Warp Coalescing Ring Walkthrough

**Question:** Extended Archive M-38 (Linked from Slide 16, PDF Page 17) — Warp Coalescing Ring Walkthrough.

This complete ring walkthrough compares all three warp coalescing strides across 128-byte cache lines and 32-byte sectors. Contiguous A of tid fills four sectors under one shared line tag, while shifting by eight floats straddles two line tags across four sectors with zero waste. Striding by thirty-two floats scatters lanes across thirty-two line tags and uses only four bytes of each 32-byte sector.

## PDF Page 201 (Appendix M-39 · Archive) — SM Memory Datapath: Write-Validate, Store Coalescer & TMA

**Question:** Extended Archive M-39 (Linked from Slide 16, PDF Page 17) — SM Memory Datapath: Write-Validate, Store Coalescer & TMA.

This datapath plate gathers the store and copy mechanisms of one SM. Full-sector write-validate avoids 96-byte DRAM reads on 32-byte sector overwrites, an 8-cycle store coalescer merges partial writes, and TMA byte counters wake warps exactly.

## PDF Page 202 (Appendix M-40 · Archive) — Sizing GPU Caches: Exact Tree vs. Scalar & Volume-Clock HOTL

**Question:** Extended Archive M-40 (Linked from Slide 34, PDF Page 35) — Sizing GPU Caches: Exact Tree vs. Scalar & Volume-Clock HOTL.

This reference plate preserves the analytical bridge comparing O(log M)-per-access Olken stack trees, scalar warp clocks, and O(1)-per-access sectored volume-clock HOTL. Five-integer shadow records evaluate sectored MRCs in one O(N) pass plus O(B) readout within 0.44 points at under 2.1 percent overhead.

## PDF Page 203 (Appendix M-41 · Archive) — Mattson Stack Inclusion, Reuse Distance & Search-Tree Complexity

**Question:** Extended Archive M-41 (Linked from Slide 17, PDF Page 18) — Mattson Stack Inclusion, Reuse Distance & Search-Tree Complexity.

This primer plate gives the exact mathematical definitions of LRU stack distance, Mattson inclusion, and balanced tree update cost. Maintaining O(log M) tree updates per access across 50.2 million sector touches slows simulation ten to twenty times.

## PDF Page 204 (Appendix M-42 · Archive) — Analytical HOTL Formulation: Reuse Time, Window Footprint & Slope

**Question:** Extended Archive M-42 (Linked from Slide 19, PDF Page 20) — Analytical HOTL Formulation: Reuse Time, Window Footprint & Slope.

This plate presents the Denning-Ding summation linking O(1)-per-access reuse-time histograms to window footprint and finite-difference miss ratios. Evaluating 63 non-straddling logarithmic bins analytically in O(B) time keeps footprint inversion fast and monotone.

## PDF Page 205 (Appendix M-43 · Archive) — Coupled Line Tag + 32B Sector Formulation & Intra-Warp Order Bound

**Question:** Extended Archive M-43 (Linked from Slide 37, PDF Page 38) — Coupled Line Tag + 32B Sector Formulation & Intra-Warp Order Bound.

This plate states the coupled tag-and-sector survival criterion and the intra-warp lane permutation envelope for GPU caches. Bounding 32-lane ordering spread avoids thirty-two separate per-lane stacks while holding curve spread below 0.40 points.

## PDF Page 206 (Appendix M-44 · Archive) — Coalesced Volume Clock, 5-Tuple State & Sectored HOTL Equations

**Question:** Extended Archive M-44 (Linked from Slide 40, PDF Page 41) — Coalesced Volume Clock, 5-Tuple State & Sectored HOTL Equations.

This plate gives the coalesced volume-clock recurrence, O(1)-per-access five-integer max-gap state updates, and binomial set-associative projection. Advancing time by distinct lines per warp eliminates scalar tick compression across variable-width bursts.

## PDF Page 207 (Appendix M-45 · Archive) — Complete Six-Bundle Sectored HOTL State-Update Table

**Question:** Extended Archive M-45 (Linked from Slide 40, PDF Page 41) — Complete Six-Bundle Sectored HOTL State-Update Table.

This table records every volume timestamp and max(old, ΔV) sector gap update across all six warp bundles and 12 sector accesses of our worked trace. Coupled sector state reproduces 11 of 12 exact sector misses.

## PDF Page 208 (Appendix M-46 · Archive) — Shorter Token Sequences Reduce Training & Generation Time

**Question:** Extended Archive M-46 (Linked from Slide 67, PDF Page 68) — Shorter Token Sequences Reduce Training & Generation Time.

This plate compares scalar row lengths across 19-token Tab-Base, 21-token Tab-RD, and 27-token Tab-IC alongside workload-cloning CPU baselines HRD and STM. Replacing 8-digit IC with two-digit RD cuts causal attention pairs by 39 percent from 378 to 231.

## PDF Page 209 (Appendix M-47 · Archive) — End-to-End Memory Trace Synthesis & Evaluation Workflow

**Question:** Extended Archive M-47 (Linked from Slide 67, PDF Page 68) — End-to-End Memory Trace Synthesis & Evaluation Workflow.

This workflow plate shows the full Tab-RD pipeline across a client-vendor IP boundary. On-premise GPT-2 trains on 21-token intra-row sequences from a 10-million-request trace and exports a 10x-shorter 1-million-request trace for unmodified gem5.

## PDF Page 210 (Appendix M-48 · Archive) — L1 Cache Miss-Ratio Curves & Error Across Cache Sizes

**Question:** Extended Archive M-48 (Linked from Slide 71, PDF Page 72) — L1 Cache Miss-Ratio Curves & Error Across Cache Sizes.

These curves compare L1 miss ratios of real and synthetic traces across scaled cache sizes from 128 bytes to 16 kilobytes. Tab-RD keeps active small-L1 mean absolute error at 0.020, 6.2x lower than HRD and 6.8x lower than STM.

## PDF Page 211 (Appendix M-49 · Archive) — L1 Miss-Ratio Error Across Individual SPEC CPU2017 Benchmarks

**Question:** Extended Archive M-49 (Linked from Slide 71, PDF Page 72) — L1 Miss-Ratio Error Across Individual SPEC CPU2017 Benchmarks.

This per-benchmark view breaks L1 miss-ratio error down across all twelve SPEC CPU2017 workloads. Tab-RD beats the HRD workload-cloning baseline on nine of twelve benchmarks at 0.142 MAE excluding deepsjeng.

## PDF Page 212 (Appendix M-50 · Archive) — L2 Cache Miss-Ratio Accuracy & L1 Cache Filtering

**Question:** Extended Archive M-50 (Linked from Slide 71, PDF Page 72) — L2 Cache Miss-Ratio Accuracy & L1 Cache Filtering.

Local L2 miss ratio divides L2 misses by L1 misses to test whether locality survives L1 filtering. At 4 kilobytes, Tab-RD keeps local L2 miss error at 4.9 percent versus 96.7 percent for HRD.

## PDF Page 213 (Appendix M-51 · Archive) — Memory Read-Latency Error Across Cache Sizes & Benchmarks

**Question:** Extended Archive M-51 (Linked from Slide 71, PDF Page 72) — Memory Read-Latency Error Across Cache Sizes & Benchmarks.

This plate reports DDR3 read-latency error across cache sizes and benchmarks. Tab-RD achieves 2.72-microsecond MAE across 128B to 2KB and 1.37 microseconds up to 1KB, while uniform ΔIC=1 pacing creates a 4.80-microsecond floor at 8 to 16KB.

## PDF Page 214 (Appendix M-52 · Archive) — Tab-RD Scope Limits & Out-of-Order CPU Bridge

**Question:** Extended Archive M-52 (Linked from Slide 71, PDF Page 72) — Tab-RD Scope Limits & Out-of-Order CPU Bridge.

This bridge plate pairs Tab-RD's three Thesis Section 6.3 scope limits with VitaBeta's two CPU evaluation targets. Single-core ChampSim models Hashed Perceptron and BERTI, Bingo, and SPP on 126 64B traces, while 4-core full-system gem5 runs SkyLake and Ruby MESI on OpenMP NPB.

## PDF Page 215 (Appendix M-53 · Archive) — Motivation: Pre-RTL CPU Exploration & Portable Trace Pruning

**Question:** Extended Archive M-53 (Linked from Slide 73, PDF Page 74) — Motivation: Pre-RTL CPU Exploration & Portable Trace Pruning.

SimPoint and LoopPoint already select 400M to 500M instruction slices, yet one slice still takes roughly five hours at 30 KIPS. VitaBeta therefore prunes warm loops inside each slice and feeds unmodified simulators.

## PDF Page 216 (Appendix M-54 · Archive) — Stage 4 Analytical Window-Sizing & Budget-Search Formulation

**Question:** Extended Archive M-54 (Linked from Slide 91, PDF Page 92) — Stage 4 Analytical Window-Sizing & Budget-Search Formulation.

This plate preserves the Stage 4 cliff-proportional half-width formula, 32-instruction guard median, 256-instruction ROB floor, and O(m log m · log(1/ε)) bisection over global scale lambda. Monotone merged coverage hits any target pruning ratio within 2 percent in roughly twenty steps.

## PDF Page 217 (Appendix M-55 · Archive) — Three-Column SM Sub-Core Floorplan: Latch Arrays vs. Timestamp Scoreboards

**Question:** Extended Archive M-55 (Linked from Slide 23, PDF Page 24) — Three-Column SM Sub-Core Floorplan: Latch Arrays vs. Timestamp Scoreboards.

This full three-column SM sub-core floorplan contrasts Accel-Sim's 40 pipe latch arrays and MICRO'25's per-cycle stall decrements against GPUsim. O(1)-per-PC control tables and O(1)-per-issue readiness timestamps eliminate empty-cycle polling.

## PDF Page 218 (Appendix M-56 · Archive) — Formal Cross-SM L2 Lookahead Horizon & MSHR Ordering Derivation

**Question:** Extended Archive M-56 (Linked from Slide 28, PDF Page 29) — Formal Cross-SM L2 Lookahead Horizon & MSHR Ordering Derivation.

This formal derivation states GPUsim's Fill-before-Request-before-Wake min-heap ordering and 210-cycle Ampere lookahead floor. Clamping SM 0 at 390 and SM 1 at 430 preserves exact MSHR merges and 646-cycle wakeup.

## PDF Page 219 (Appendix M-57 · Archive) — Detailed 514-Cycle Ampere BF16 Tensor Core Tile Trace (Thesis Table 5.3)

**Question:** Extended Archive M-57 (Linked from Slide 29, PDF Page 30) — Detailed 514-Cycle Ampere BF16 Tensor Core Tile Trace (Thesis Table 5.3).

This detailed six-phase trace in Thesis Table 5.3 maps every hex PC across a 514-cycle Ampere BF16 Tensor Core tile. Twelve issues and eight jumps skip 502 stalled cycles with zero error, saving 38,152 shifts.

## PDF Page 220 (Appendix M-58 · Archive) — Formal Sectored Line Lookup & DEPBAR.LE FIFO Countdown Formulation

**Question:** Extended Archive M-58 (Linked from Slide 16, PDF Page 17) — Formal Sectored Line Lookup & DEPBAR.LE FIFO Countdown Formulation.

This plate gives the formal bit-sliced shared line tag and four-sector 128-byte line lookup alongside the DEPBAR.LE FIFO countdown equation. Each async operation counts missed 32-byte sectors to zero and wakes at F[K minus cnt].

## PDF Page 221 (Appendix M-59 · Archive) — Complete 12-Benchmark Cumulative Reuse-Distance Matrix (Thesis Table 3.9)

**Question:** Extended Archive M-59 (Linked from Slide 66, PDF Page 67) — Complete 12-Benchmark Cumulative Reuse-Distance Matrix (Thesis Table 3.9).

This matrix reproduces Thesis Table 3.9 in full across all twelve SPEC CPU2017 benchmarks and eight reuse-distance cutoffs. Cumulative coverage rises from 28.9 percent at depth 0 to 94.7 percent at depth 64.

## PDF Page 222 (Appendix M-60 · Archive) — Complete 12-Benchmark SPEC CPU2017 Domains, Coverage & L1 Miss Table

**Question:** Extended Archive M-60 (Linked from Slide 70, PDF Page 71) — Complete 12-Benchmark SPEC CPU2017 Domains, Coverage & L1 Miss Table.

This complete benchmark table lists application domains, 64-slot coverage, and reference L1 miss ratios across all twelve SPEC CPU2017 workloads. Each workload skips 10B instructions, profiles 10M requests, and replays 1M across 96 gem5 runs.

## PDF Page 223 (Appendix M-61 · Archive) — Four-Panel Intra-Slice Working-Set Phases & Pruning Paradigm Comparison

**Question:** Extended Archive M-61 (Linked from Slide 81, PDF Page 82) — Four-Panel Intra-Slice Working-Set Phases & Pruning Paradigm Comparison.

This four-panel plate contrasts intra-slice working-set phases against isolated instruction dropping, disconnected snippets, and ordered transition windows. Skipping steady warm loops preserves warm tags, TLBs, and locked prefetcher strides into Window 2.

## PDF Page 224 (Appendix M-62 · Archive) — Detailed Four-Stage VitaBeta Parameter, Loss & Keep-Set Specification

**Question:** Extended Archive M-62 (Linked from Slide 85, PDF Page 86) — Detailed Four-Stage VitaBeta Parameter, Loss & Keep-Set Specification.

This specification plate records all four VitaBeta stage times, loss functions, and BIC penalties. Setup totals 4.92 hours with frozen ImputeFormer or 4.42 hours with practical O(L) CPU 1D-TV, amortizing across every downstream config.

## PDF Page 225 (Appendix M-63 · Archive) — Offline Window Concatenation vs. Synchronized 4-Core gem5 Timeline

**Question:** Extended Archive M-63 (Linked from Slide 95, PDF Page 96) — Offline Window Concatenation vs. Synchronized 4-Core gem5 Timeline.

This plate contrasts offline 64-byte window concatenation in ChampSim against live four-core full-system execution in gem5. Synchronized PC-and-delta-instruction markers advance all four Skylake cores to shared MESI warmup before timed replay.

## PDF Page 226 (Appendix M-64 · Archive) — Silicon vs. Academic Cycle-Simulator Speed Wall (GPU & CPU)

**Question:** Extended Archive M-64 (Linked from Slide 1, PDF Page 2) — Silicon vs. Academic Cycle-Simulator Speed Wall (GPU & CPU).

This conserved speed-wall chart compares silicon execution against open academic cycle simulators across both GPUs and out-of-order CPUs. A five-to-twenty-minute silicon workload stretches into weeks or years at 2-to-180 kiloinstructions per second, motivating all three locality pillars.

## PDF Page 227 (Appendix M-65 · Archive) — Architectural Simulation Speed Wall (Full Unmasked Plate)

**Question:** Extended Archive M-65 (Linked from Slide 1, PDF Page 2) — Architectural Simulation Speed Wall (Full Unmasked Plate).

This full opening plate contrasts cycle-level GPU simulators at a few thousand instructions per second against memory and out-of-order CPU simulation throughput. Crossing that six-order-of-magnitude gap without losing cycle accuracy motivates tailoring reuse-distance locality to each simulator bottleneck.

## PDF Page 228 (Appendix M-66 · Archive) — Memory Hierarchy, Sectored Cache Lines & Reuse-Distance Primer

**Question:** Extended Archive M-66 (Linked from Slide 5, PDF Page 6) — Memory Hierarchy, Sectored Cache Lines & Reuse-Distance Primer.

This full primer plate aligns standard 64-byte CPU cache lines alongside 128-byte sectored GPU cache lines and Mattson stack reuse distance. Counting distinct intervening blocks predicts capacity hits across every cache size from one locality pass when hardware geometry matches the stack unit.

## PDF Page 229 (Appendix M-67 · Archive) — Mainline 1: Three Simulation Bottlenecks Across GPU, Memory & CPU

**Question:** Extended Archive M-67 (Linked from Slide 2, PDF Page 3) — Mainline 1: Three Simulation Bottlenecks Across GPU, Memory & CPU.

This three-column plate contrasts the primary simulation bottlenecks across GPUs, proprietary memory hierarchies, and speculative out-of-order CPUs. It pairs 80-percent idle GPU stalls, non-exportable 10-million-request memory traces, and over-80-percent redundant CPU loop plateaus on one canvas.

## PDF Page 230 (Appendix M-68 · Archive) — Three Simulation Bottlenecks Across GPUs, Memory & OoO CPUs (Full Plate)

**Question:** Extended Archive M-68 (Linked from Slide 2, PDF Page 3) — Three Simulation Bottlenecks Across GPUs, Memory & OoO CPUs (Full Plate).

This full three-panel plate places all three simulation bottlenecks side by side: idle GPU stall ticks, proprietary memory trace sharing, and redundant CPU steady loops. Each bottleneck breaks naive flat reuse distance for a distinct hardware reason, defining the design boundary for GPUsim, Tab-RD, and VitaBeta.

## PDF Page 231 (Appendix M-69 · Archive) — Complete Cross-Stack Bottleneck, Method & Locality Roadmap

**Question:** Extended Archive M-69 (Linked from Slide 2, PDF Page 3) — Complete Cross-Stack Bottleneck, Method & Locality Roadmap.

This twelve-cell dissertation roadmap unifies target bottlenecks, simulator speedups, and locality foundations across Chapters 5, 3, and 4. It shows how sectored volume clocks, 64-byte reuse stacks, and ROB-coupled phase windows validate across 770 total workloads.

## PDF Page 232 (Appendix M-70 · Archive) — Visual Architecture Map of the Three-System Trilogy (Full Plate)

**Question:** Extended Archive M-70 (Linked from Slide 2, PDF Page 3) — Visual Architecture Map of the Three-System Trilogy (Full Plate).

This full trilogy architecture map connects five-integer sectored GPU locality, privacy-preserving tabular reuse-distance synthesis, and reorder-buffer-anchored CPU trace pruning. Viewing all three pipelines together shows how one locality invariant adapts cleanly across live stepping, synthetic trace generation, and trace compression.

## PDF Page 233 (Appendix M-71 · Archive) — Master Symbol Disambiguation & Positioning (Thesis Tables 2.2–2.3)

**Question:** Extended Archive M-71 (Linked from Slide 97, PDF Page 98) — Master Symbol Disambiguation & Positioning (Thesis Tables 2.2–2.3).

This reference plate restores Thesis Tables 2.2 and 2.3 to disambiguate overloaded symbols such as b_t, capital B, and zero-based versus one-based reuse distance. It also positions GPUsim, Tab-RD, and VitaBeta against statistical trace synthesis, region sampling, and machine-learning cycle predictors across chapters.

## PDF Page 234 (Appendix M-72 · Archive) — Why CPU Trace Synthesis & Loop Sampling Break on Coupled GPU SMs

**Question:** Extended Archive M-72 (Linked from Slide 11, PDF Page 12) — Why CPU Trace Synthesis & Loop Sampling Break on Coupled GPU SMs.

This plate contrasts independent private-cache CPU cores in Parts II and III against tightly coupled warps inside one GPU SM. Dropping warps or loop slices on a GPU deadlocks BAR.SYNC barriers, breaks shared four-sector L1 MSHR merges, and starves sub-core latency hiding.

## PDF Page 235 (Appendix M-73 · Archive) — Full Pre-RTL Design Pipeline & Dual GPU Simulation Bottlenecks

**Question:** Extended Archive M-73 (Linked from Slide 3, PDF Page 4) — Full Pre-RTL Design Pipeline & Dual GPU Simulation Bottlenecks.

This full three-panel scope plate pairs the pre-RTL GPU design pipeline with both core-timing and cache-curve bottlenecks on one unmasked page. Cycle-stepped simulators waste roughly 80 percent of ticks on idle stalls, while tree stacks slow sweeps 10 to 20 times and scalar ticks shift cache knees.

## PDF Page 236 (Appendix M-74 · Archive) — Two Hardware Insights (Full Plate): Synchronized Warp Stalls & Sectored Lines

**Question:** Extended Archive M-74 (Linked from Slide 13, PDF Page 14) — Two Hardware Insights (Full Plate): Synchronized Warp Stalls & Sectored Lines.

This unmasked plate unites GPUsim temporal and spatial hardware insights side by side. Compiler-encoded SASS hints let all four sub-cores jump SM-wide stalls together, while one shared line tag couples four 32-byte sectors across 1-to-32-line warp bursts.

## PDF Page 237 (Appendix M-75 · Archive) — Full Cycle-Driven Stall Breakdown & Simulator Speed-vs.-Error Pareto

**Question:** Extended Archive M-75 (Linked from Slide 20, PDF Page 21) — Full Cycle-Driven Stall Breakdown & Simulator Speed-vs.-Error Pareto.

This full plate pairs the 76-array per-cycle shift loop and 78.5-to-80.7 percent idle-stall breakdown with the simulator speed-versus-error Pareto frontier. GPUsim reaches 552.6 KIPS geomean across three kernel families and 6.7-to-9.9 percent IPC error across 625 workloads.

## PDF Page 238 (Appendix M-76 · Archive) — Extended Part I Scope: Async Overlap, SMEM Bypass & Cluster DSMEM

**Question:** Extended Archive M-76 (Linked from Slide 44, PDF Page 45) — Extended Part I Scope: Async Overlap, SMEM Bypass & Cluster DSMEM.

This extended limitations plate preserves four architectural boundaries condensed from Slide 44: software SMEM tiling bypassing L1 HOTL, cluster DSMEM, static SASS binaries, and FIFO DRAM queues. Heavy TMA and Tensor Core overlap keeps pipes busy, narrowing speedup from 59.7x on RMSNorm to 10.2x on dense GEMM.

## PDF Page 239 (Appendix M-77 · Archive) — 128B Line & 32B Sector MRCs, Batch Envelope & 5-Stage Cache Trajectory

**Question:** Extended Archive M-77 (Linked from Slide 41, PDF Page 42) — 128B Line & 32B Sector MRCs, Batch Envelope & 5-Stage Cache Trajectory.

This three-panel Thesis Chapter 5 plate plots both 32-byte sector and 128-byte line miss-ratio curves alongside the shaded Theorem 5.5.2 intra-warp permutation band. Panel c traces how adding sector MSHRs, streaming allocation, and 8-cycle store coalescing drives Blackwell L1 and L2 errors below 7 percent.

## PDF Page 240 (Appendix M-78 · Archive) — Per-Workload IPC Boxplots & 7-Subsystem Mean APE Heatmap (Thesis Fig. 5.15)

**Question:** Extended Archive M-78 (Linked from Slide 44, PDF Page 45) — Per-Workload IPC Boxplots & 7-Subsystem Mean APE Heatmap (Thesis Fig. 5.15).

This Thesis Figure 5.15 plate pairs per-workload IPC error boxplots across every Ampere and Blackwell suite with the complete seven-subsystem error heatmap. Across 625 workloads, global load, L1 miss, and L2 miss cells stay near zero while medians cluster below 10 percent.

## PDF Page 241 (Appendix M-79 · Archive) — Intra-SM Aliased B0, .reuse RFC, Release Ring & BAR.SYNC Walkthrough

**Question:** Extended Archive M-79 (Linked from Slide 25, PDF Page 26) — Intra-SM Aliased B0, .reuse RFC, Release Ring & BAR.SYNC Walkthrough.

This four-panel Thesis Figure 5.4 walkthrough details how aliased scoreboard tickets, two-bank register reuse caches, circular release rings, and CTA barriers update in O(1) time per issue. Tracking both pending miss counts and max completion cycles prevents fast L1 hits from prematurely clearing shared barriers.

## PDF Page 242 (Appendix M-80 · Archive) — Proposition 2 Cross-SM Store/Atomic, MSHR Merge & MEMBAR Invariants

**Question:** Extended Archive M-80 (Linked from Slide 28, PDF Page 29) — Proposition 2 Cross-SM Store/Atomic, MSHR Merge & MEMBAR Invariants.

This Thesis Figure 5.6 plate proves all three Proposition 2 cross-SM ordering invariants across non-blocking stores, secondary L2 MSHR merges, and fenced writes. Global min-heap ordering guarantees Cycle 100 stores commit before Cycle 150 peer loads and merged fills respect the crossbar latency floor.

## PDF Page 243 (Appendix M-81 · Archive) — Pre-RTL Memory Exploration in the Chip Design & EDA Flow

**Question:** Extended Archive M-81 (Linked from Slide 47, PDF Page 48) — Pre-RTL Memory Exploration in the Chip Design & EDA Flow.

This chip-design pipeline locates early trace-driven gem5 exploration upstream of Verilog RTL simulation, FPGA prototyping, physical EDA, and silicon bring-up. Before any RTL exists, software traces sweep hundreds of cache, MSHR, and DRAM parameters at kiloinstruction-to-megainstruction speed.

## PDF Page 244 (Appendix M-82 · Archive) — Tab-Base (19 Tokens) & Worked 2-Way Set-Conflict Eviction

**Question:** Extended Archive M-82 (Linked from Slide 57, PDF Page 58) — Tab-Base (19 Tokens) & Worked 2-Way Set-Conflict Eviction.

This 19-token Tab-Base plate walks through a concrete 2-way set-associative conflict eviction inside Set 1 of a 512-byte L1 cache. One decimal address slip maps Request 3 onto Set 1 as Block 53, evicting Block 57 and causing a false miss.

## PDF Page 245 (Appendix M-83 · Archive) — 64-Byte SRAM Byte Lattice, +8B Stride Wrap & Base-10 Perturbations

**Question:** Extended Archive M-83 (Linked from Slide 59, PDF Page 60) — 64-Byte SRAM Byte Lattice, +8B Stride Wrap & Base-10 Perturbations.

This byte-lattice plate contrasts 42-bit binary cache-block indexing against 11-digit decimal tokenization on Address 3,672 inside Block 57. Five eight-byte strides cross cleanly into Block 58, whereas decimal hundred shifts shear byte offsets by plus 36 bytes.

## PDF Page 246 (Appendix M-84 · Archive) — Workload Failure Modes: >4 KB Tiles, +4B Sweeps & Compute Loops

**Question:** Extended Archive M-84 (Linked from Slide 71, PDF Page 72) — Workload Failure Modes: >4 KB Tiles, +4B Sweeps & Compute Loops.

This three-panel limitation plate illustrates how tiles beyond 4 kilobytes, unseen four-byte initialization strides, and sparse compute loops stress Tab-RD. Each regime exposes the exact boundary of our 64-slot stack horizon, post-hoc cold-address path, and unit request spacing.

## PDF Page 247 (Appendix M-85 · Archive) — Unified Four-Panel SPEC CPU2017 L1, L2 & Read-Latency Dashboard

**Question:** Extended Archive M-85 (Linked from Slide 71, PDF Page 72) — Unified Four-Panel SPEC CPU2017 L1, L2 & Read-Latency Dashboard.

This four-panel evaluation dashboard pairs eight-size L1 miss curves, twelve-benchmark L1 errors, 256-kilobyte local L2 filtering, and read-latency error. Tab-RD cuts active L1 MAE 6.2-fold versus HRD, holds 4-kilobyte L2 error to 4.9 percent, and achieves 1.37-microsecond small-L1 latency MAE.

## PDF Page 248 (Appendix M-86 · Archive) — Full Client-to-Vendor IP Boundary & Simulated gem5 Memory Hierarchy

**Question:** Extended Archive M-86 (Linked from Slide 47, PDF Page 48) — Full Client-to-Vendor IP Boundary & Simulated gem5 Memory Hierarchy.

This unmasked motivation plate pairs the client-to-vendor IP boundary with the complete two-way L1, eight-way L2, and DDR3-1600 hierarchy in gem5. Synthesizing a 10x-shorter 1-million-packet stream locally lets external architects sweep 96-plus memory configurations at zero vendor GPU cost.

## PDF Page 249 (Appendix M-87 · Archive) — Five Coupled Trace Fields vs. WEST, STM, HRD & Mocktails

**Question:** Extended Archive M-87 (Linked from Slide 49, PDF Page 50) — Five Coupled Trace Fields vs. WEST, STM, HRD & Mocktails.

This unmasked comparison plate contrasts five-field program coupling on Request 4 against WEST, STM, HRD, and post-L2 Mocktails. Decoupling operation, size, and PC into independent marginal histograms or coin-flip writes breaks shared cache-line and writeback behavior.

## PDF Page 250 (Appendix M-88 · Archive) — Discrete Digit Tokenization (REaLTabFormer) vs. Continuous GAN/VAE Blur

**Question:** Extended Archive M-88 (Linked from Slide 51, PDF Page 52) — Discrete Digit Tokenization (REaLTabFormer) vs. Continuous GAN/VAE Blur.

This unmasked three-zone plate contrasts continuous GAN and VAE boundary blur against zero-padded per-column digit tokens in REaLTabFormer. Each BOS-to-EOS row encodes scalar accesses in 19, 21, or 27 tokens under a six-layer causal GPT-2 decoder.

## PDF Page 251 (Appendix M-89 · Archive) — Arrival Burst Queueing (MSHR + DDR3) & 64B Block Residency

**Question:** Extended Archive M-89 (Linked from Slide 53, PDF Page 54) — Arrival Burst Queueing (MSHR + DDR3) & 64B Block Residency.

This unmasked two-zone plate links request arrival bursts to four-MSHR and 32-entry DDR3 queueing alongside 64-byte block residency. Accurate memory simulation requires preserving both queue contention spacing and exact 42-bit cache-block reuse across swept L1 sizes.

## PDF Page 252 (Appendix M-90 · Archive) — Why 27-Token Tab-IC Stretches Arrival Gaps & Drains DDR3 Queues

**Question:** Extended Archive M-90 (Linked from Slide 55, PDF Page 56) — Why 27-Token Tab-IC Stretches Arrival Gaps & Drains DDR3 Queues.

This unmasked 27-token Tab-IC plate shows why spending eight tokens per row on unbounded instruction counts degrades both timing and locality. Tenfold trace compression stretches inter-arrival gaps, draining MSHR and DDR3 queues for a minus 22.8 percent latency error and 0.490 L1 miss rate.

## PDF Page 253 (Appendix M-91 · Archive) — Base-Address Relocation Invariance & Mattson Stack Inclusion

**Question:** Extended Archive M-91 (Linked from Slide 63, PDF Page 64) — Base-Address Relocation Invariance & Mattson Stack Inclusion.

This unmasked three-column plate proves that shifting addresses by 2,048 blocks leaves every 64-byte block reuse distance mathematically unchanged. Under Mattson stack inclusion, one 64-slot recency stack determines hits across every fully associative cache size simultaneously.

## PDF Page 254 (Appendix M-92 · Archive) — Complete Nine-Request LRU Stack Walkthrough (Thesis Table 3.1) & 21-Token Row

**Question:** Extended Archive M-92 (Linked from Slide 65, PDF Page 66) — Complete Nine-Request LRU Stack Walkthrough (Thesis Table 3.1) & 21-Token Row.

This unmasked nine-request walkthrough traces Thesis Table 3.1 across a live 64-byte LRU stack to form the 21-token Tab-RD training row. Dropping instruction counts while conditioning reuse distance on operation, address, size, and PC recovers Block 57 at stack depth 3.

## PDF Page 255 (Appendix M-93 · Archive) — Warm Steady-State Loops vs. Phase Transitions (Full Plate)

**Question:** Extended Archive M-93 (Linked from Slide 78, PDF Page 79) — Warm Steady-State Loops vs. Phase Transitions (Full Plate).

This full two-column plate contrasts warm steady-state loop iterations against abrupt phase shifts across virtual address translation and hardware prefetchers. Skipping steady iterations after warmup leaves page-table caches and prefetcher tables intact, whereas phase boundaries trigger costly four-level page walks and table retraining.

## PDF Page 256 (Appendix M-94 · Archive) — Out-of-Order Commit Batches & Stall Hiding (Thesis Table 4.2)

**Question:** Extended Archive M-94 (Linked from Slide 84, PDF Page 85) — Out-of-Order Commit Batches & Stall Hiding (Thesis Table 4.2).

This full three-panel plate shows how a 512-entry reorder buffer hides overlapped cache misses and retires three instructions together in commit batch G19. Because batch G19 shares one negative 0.35 rate across fast hits and a DRAM stall, Stage 2 splits batch rates down to individual instructions.

## PDF Page 257 (Appendix M-95 · Archive) — Stage 4 Full Plate: Window Sizing, Budget Search & 250K Worked Example

**Question:** Extended Archive M-95 (Linked from Slide 91, PDF Page 92) — Stage 4 Full Plate: Window Sizing, Budget Search & 250K Worked Example.

This unmasked three-panel Stage 4 plate shows how ScaleAndMerge sizes cliff-proportional transition windows and bisects global scale lambda in O(m log m log(1/ε)) time. Enforcing a 32-instruction guard median and 256-instruction ROB floor hits any target compression budget cleanly.

## PDF Page 258 (Appendix M-96 · Archive) — Complete ScaleAndMerge Algorithm 4.1 & Multi-Anchor Eq. 4.2

**Question:** Extended Archive M-96 (Linked from Slide 91, PDF Page 92) — Complete ScaleAndMerge Algorithm 4.1 & Multi-Anchor Eq. 4.2.

This reference plate restores the complete ScaleAndMerge pseudocode from Algorithm 4.1 alongside the multi-anchor Huber formulation in Equation 4.2. When dense phase transitions push minimum 256-instruction floors above the target budget, ScaleAndMerge safely clamps at lambda zero rather than breaking reorder-buffer warmup.

## PDF Page 259 (Appendix M-97 · Archive) — Sectored Line Anatomy & Async Copy Wakeup (DEPBAR.LE)

**Question:** Extended Archive M-97 (Linked from Slide 16, PDF Page 17) — Sectored Line Anatomy & Async Copy Wakeup (DEPBAR.LE).

This conserved main-deck plate summarizes shared line-tag plus four-sector 128-byte address slicing alongside per-group FIFO sector countdowns under DEPBAR.LE. Once older asynchronous tile copy groups reach zero pending sectors, the warp wakes immediately while newer copies stay in flight.

## PDF Page 260 (Appendix M-98 · Archive) — SPEC CPU2017 Synthesis Cost & Scaled gem5 Sweep Setup

**Question:** Extended Archive M-98 (Linked from Slide 70, PDF Page 71) — SPEC CPU2017 Synthesis Cost & Scaled gem5 Sweep Setup.

This conserved setup plate lists 64-slot reuse-distance coverage across all twelve SPEC CPU2017 workloads alongside A100 synthesis time and the unmodified gem5 cache and DDR3 configuration matrix. One two-hour-forty-three-minute synthesis run amortizes cleanly across ninety-six downstream design sweeps at tenfold replay speedup.

## PDF Page 261 (Appendix M-99 · Archive) — Trace-Driven Core Setup & 133-Workload Benchmark Matrix

**Question:** Extended Archive M-99 (Linked from Slide 92, PDF Page 93) — Trace-Driven Core Setup & 133-Workload Benchmark Matrix.

This conserved setup plate details the 64-byte ChampSim instruction record alongside an 8-wide out-of-order core with a 512-entry circular reorder buffer and DDR5 memory. On the right, it summarizes our 133-workload benchmark matrix spanning SPEC, GAP, server, and multi-core OpenMP suites.

## PDF Page 262 (Appendix M-100 · Archive) — Worked Trace: Line-Volume Clock & Type I / II Sector Misses

**Question:** Extended Archive M-100 (Linked from Slide 40, PDF Page 41) — Worked Trace: Line-Volume Clock & Type I / II Sector Misses.

In a two-line cache, Step 1 reads A [S0, S2] as a cold miss at Vol=1, allocating Line A's shared tag. Step 2 reads B [S0] and A [S1] at Vol=3, incurring a cold B miss plus an S1 sector miss. Step 3 reads C [S0–S2] and A [S0] at Vol=5, hitting A [S0] and refreshing Tag A at line gap 1 < 2. Step 4 bursts B [S0] and D [S0] to Vol=7, evicting Line A's shared tag and wiping all four sectors. Step 5 reads A [S2] at Vol=8 as a Type I miss, reallocating Tag A and refilling S2 only. Step 6 reads A [S0] at Vol=9, triggering a Type II tag-hit sector miss. Here Tag A hits at line gap 1, but S0 misses because its sector gap 2 >= 2 was not refilled in Step 5. Coupled HRD–HOTL captures all 11/12 true sector misses in O(1) per access, versus 6/12 for whole-128B and 8/12 for a scalar clock.
