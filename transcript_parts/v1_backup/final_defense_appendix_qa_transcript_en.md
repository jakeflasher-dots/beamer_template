# PhD Final Defense — Visual Appendix Q&A & Archive Stage Transcript (`S-01`–`S-04`, `A-01`–`A-28` & `M-01`–`M-33`)

- **Candidate:** Chengao SHI (`HKUST` ECE & `HKUST(GZ)` Microelectronics Thrust)
- **Deck Mapping:** Appended directly after Formal Slide `113` (`References`, Slide `112 / 112`) in `final_defense_slides.pdf` (**PDF Pages `114`–`181` = `68` Appendix pages**)
- **Presenter View & `.pdfpc`:** Every `Committee Question` and spoken stage explanation below is embedded into `final_defense_slides.pdfpc` (`Pages 114–181`). Use Pages `115`–`116` (Master Index) to jump directly to any summary, Q&A matrix, or conserved ablation slide.
- **Structure:**
  - **Pages `114`–`116`:** Appendix Section Divider & Two-Page Interactive Master Navigation Index
  - **Pages `117`–`120` (`S-01`–`S-04`):** Part I/II/III Chapter Summaries & Scope Transitions
  - **Pages `121`–`148` (`A-01`–`A-28`):** Cross-Thesis, `GPUsim`, `Tab-RD` & `VitaBeta` Visual Q&A Evidence Matrices
  - **Pages `149`–`181` (`M-01`–`M-33`):** Complete Conserved Main-Deck Visual, Derivation & Ablation Archive

---

## PDF Page 114 (Appendix Cover · Overview) — Chapter Summaries, Committee Q&A & Extended Archive

**Committee Question:** Appendix Section Divider — Summaries (S-01 to S-04), Q&A Matrices (A-01 to A-28), and Extended Archive (M-01 to M-33).

Thank you to the committee for your attention during the main presentation. Our sixty-eight backup slides begin with a two-page interactive index and four chapter summaries. Next come twenty-eight visual Q&A matrices and thirty-three conserved derivation and ablation plates. Please let me jump directly to whichever topic you would like to examine first.

## PDF Page 115 (Appendix Index 1/2 · Navigation) — Summaries (S-01 to S-04) & Committee Q&A (A-01 to A-28)

**Committee Question:** Quick-Jump Master Index (1/2) — Chapter Summaries (S-01–S-04) and Committee Q&A (A-01–A-28).

This first index page organizes our four chapter summaries at the top and twenty-eight visual Q&A slides below. Cross-thesis amortization and GPUsim calibration appear in the left column. Tab-RD SPEC matrices and VitaBeta multi-core evaluations appear in the right column. Clicking the top-right header pill jumps directly to Index Page 2 covering M-01 through M-33.

## PDF Page 116 (Appendix Index 2/2 · Navigation) — Extended Main-Deck Visual & Ablation Archive (M-01 to M-33)

**Committee Question:** Quick-Jump Master Index (2/2) — Extended Main-Deck Visual & Ablation Archive (M-01–M-33).

This second index page preserves every detailed ablation, per-suite breakdown, CDF, and full mathematical derivation condensed from the main talk. Items M-01 through M-15 cover Overview and Chapter 3 GPUsim. Items M-16 through M-33 cover Chapter 4 Tab-RD and Chapter 5 VitaBeta. Every archive slide includes a one-click return button back to its main-deck counterpart.

## PDF Page 117 (Appendix S-01 · Part I: GPUsim) — Part I Summary & Transition to Memory & CPU Simulation

**Committee Question:** Can you summarize Chapter 3 (GPUsim) and how it transitions to Parts II and III?

Two bottlenecks slow GPU simulation: roughly 80 percent idle SM stalls and unmodeled 4-by-32-byte sector caches. Legacy cycle-stepped queues crawl at 26 to 54 KIPS, while naive cache models err by 44 to 84 percent. GPUsim uses static compiler stalls and 160-to-210-cycle L2 lookahead to jump idle stalls deterministically. Online sectored HOTL pairs a coalesced volume clock with five shadow integers to predict MRCs analytically. Across 625 workloads on RTX 3090 Ti and RTX 5090, GPUsim reaches 552.6 KIPS, a 21.3x speedup. Elapsed IPC matches Nsight Compute within 9.2 to 9.9 percent error, and sectored HOTL matches LRU within 0.44 points.

## PDF Page 118 (Appendix S-02 · Part II: Tab-RD) — Tab-RD Scope Boundary, Synthesis Cost, and Motivation for Part III

**Committee Question:** What are Tab-RD's scope boundaries and synthesis costs, and why does Part III move to real instruction pruning?

Tab-RD targets confidentiality-preserving memory sweeps when primary working sets fit within 4 kilobytes. It exports synthetic 1-million-request memory traces with zero binary, branch, ROB, or coherence state. When workloads exceed 4-kilobyte tiles or use strided prefetchers and multi-core coherence, real instruction streams are needed. Fitting and generating one GPT-2 model also takes 2 hours and 44 minutes on an A100 GPU. That per-trace GPU cost makes refitting across 100 or more internal benchmark traces impractical. Therefore, Part III introduces VitaBeta to prune real 64-byte out-of-order CPU instruction traces directly. VitaBeta needs zero per-trace GPU retraining and delivers 9.23x speedup across 126 CPU traces.

## PDF Page 119 (Appendix S-03 · Part II: Tab-RD) — Part II Summary: Memory Workload Synthesis (Tab-RD)

**Committee Question:** Can you summarize Part II (Chapter 4, Tab-RD) and its multi-level memory accuracy?

Tab-RD replaces private 10-million-request traces with synthetic 1-million-request traces for external uncore exploration. Naive Tab-Base corrupts decimal address digits, raising L1 miss error to 149.3 percent. Naive Tab-IC adds 8 instruction-count tokens per row, diluting attention and draining queues by 22.8 percent. Tab-RD instead predicts two-digit LRU stack reuse distances up to depth 64, cutting attention pairs by 38 percent. Depth 64 captures 94.7 percent of reuses on Path 1, while Path 0 keeps cold GPT-2 seeds. Across 12 SPEC CPU2017 workloads, Tab-RD cuts small-L1 miss error to 2.0 percentage points, 6.2x below HRD. Local 4-kilobyte L2 error drops to 4.9 percent versus 96.7 percent for HRD, at 1.37 microseconds latency error.

## PDF Page 120 (Appendix S-04 · Part III: VitaBeta) — Part III Summary: Out-of-Order CPU Trace Pruning (VitaBeta)

**Committee Question:** Can you summarize Part III (Chapter 5, VitaBeta) and its out-of-order CPU trace pruning results?

SimPoint and LoopPoint still leave 400M to 500M instruction slices where over 80 percent repeats warm steady loops. Prior single-metric filters stall below 1.08x speedup, while 1-million-instruction cuts hit 26.4 percent cold-LLC error. VitaBeta solves this with a four-stage pipeline anchored by 512-entry ROB retirement rates. Stage 1 extracts 12-D locality features and ROB rates, and Stage 2 scores shifts via neural or CPU smoothing. Stage 3 runs linear-time AR(1)-PELT at 96.8 percent boundary fidelity, and Stage 4 selects contrast-sized warm windows. Across 504 single-core runs, VitaBeta reaches 9.23x speedup at 5.5 percent IPC error and 2.97 percent latency error. It also ranks unseen prefetchers with zero flips and achieves 23.91x speedup on 4-core full-system gem5.

## PDF Page 121 (Appendix A-01 · Cross-Thesis) — End-to-End Preprocessing Cost, Replay Speedup & Break-Even

**Committee Question:** Once trace capture, neural or convex preprocessing, and warmup are included, when does each framework (GPUsim, Tab-RD, VitaBeta) break even across an N-configuration architectural sweep?

Whether a fast simulator saves wall-clock time depends on how quickly replay pays back one-time preparation. On the top left, GPUsim breaks even on the very first run. Capturing NVBit traces across 23,950 launches takes 8.3 hours once, a shared cost across simulators. Twelve-worker replay finishes in 101.9 seconds, beating 17-hour Nsight Compute and 2.63-hour MICRO'25 immediately. On CPUs at the bottom left, VitaBeta-β uses zero GPU training and breaks even at 1 to 2 runs. Frozen VitaBeta-α adds one 30-minute pass and breaks even by the second run. Per-trace fine-tuning costs 36.9 GPU hours and delays break-even to 10 runs. For uncore studies, Tab-RD spends 2.73 hours on one A100 GPU. Across a privacy boundary, it unlocks simulation at run 1. Open gem5 sweeps break even around 60 to 100 runs.

## PDF Page 122 (Appendix A-02 · Cross-Thesis) — Engine Throughput (KIPS vs. Effective MIPS) & 770-Workload Error Audit

**Committee Question:** Why does GPUsim run at 552.6 KIPS while VitaBeta reaches ~1.7 MIPS effective throughput, and where across all 770 evaluated workloads (625 GPU + 133 CPU + 12 SPEC17) does simulation error exceed 10%?

Raw instruction rates differ across our three frameworks because one simulated step updates different amounts of state. On the top left, each GPUsim warp instruction resolves 32 lanes, four 32-byte sectors, bank conflicts, and barriers. Thus 553 KIPS of warp execution equals 17.7 million thread operations per second. VitaBeta prunes 0.18-MIPS ChampSim traces to reach 1.7 MIPS effective throughput, or 16.6 MIPS stacked with SimPoint. Tab-RD plus gem5 runs at 74K raw requests per second and hits 0.74M effective requests per second at 10x compression. Across all 770 workloads—625 GPU, 133 CPU, and 12 SPEC CPU2017—headline error stays under 10 percent. Outliers stem from unlocked boost clocks, async TMA or 96-MB L2 cliffs, Server TLBs, LU coherence, and deepsjeng.

## PDF Page 123 (Appendix A-03 · Cross-Thesis) — Worked Reuse Time vs. Stack Distance Walkthrough (Table 2.1) & Cross-Domain Limits

**Committee Question:** How do forward reuse time and stack reuse distance differ step-by-step on the same trace, and why cannot Tab-RD, VitaBeta, and GPUsim simply swap domains?

Forward reuse time counts raw intervening ticks with O(1) hash lookups. Stack reuse distance counts distinct intervening blocks with O(log M) tree updates. On Table 2.1, block A at steps 4 and 7 sees two distinct accesses, so both metrics equal 2. At step 8, block C waits through four accesses—A, B, D, and A. Because A repeats, its exact stack distance drops from 4 to 3. Below left, uncoupled HRD and Warp-Tick miss CPU L1 by 12.3 points and GPU sectors by 17 to 18 points. The bottom-right table shows why our three methods cannot swap domains. Tab-RD's 1,024-token window misses 32-lane warps and 250-million-instruction ROB chains. VitaBeta exposes x86 IP and breaks GPU barriers, while HOTL lacks out-of-order ROB and branch recovery.

## PDF Page 124 (Appendix A-04 · Cross-Thesis) — Practitioner Decision Guide (Table 6.2) & Orthogonal Composition

**Committee Question:** Which framework should an architect select under concrete IP, trace-length, and hardware-sweep requirements, and how do these methods compose with orthogonal sampling tools?

Each pillar solves a distinct bottleneck, so architects can choose directly from the five scenarios in Table 6.2. When cross-vendor privacy rules block raw binary or trace sharing, Tab-RD keeps L1 error at 0.020 MAE. When binaries stay internal, VitaBeta accelerates single-core CPU sweeps 3.9 to 9.2 times with zero retraining. GPUsim handles multi-SM GPUs at 21.3x speedup, and sectored HOTL delivers analytical sectored cache sizing across capacities within 0.44 points. As the left diagram shows, these speedups multiply with outer sampling tools rather than competing. On 4-core full-system gem5, VitaBeta inside LoopPoint multiplies LoopPoint's 4.31x reduction by 5.55x to reach 23.91x net speedup. Chapter 6 extensions compose wave pruning and GPU synthesis along these same orthogonal layers.

## PDF Page 125 (Appendix A-05 · Part I: GPUsim) — GPUsim Locality Baseline Fairness: Unsectored 32B/128B vs. Sectored HOTL

**Committee Question:** Why not model GPU caches as unsectored 32B, 64B, or 128B LRU lines under equal-byte or equal-tag capacity normalization instead of coupled sectored HOTL?

We audited unsectored 32-byte and 128-byte models under both equal-byte and equal-tag normalizations against an exact coupled stack tree. Physical Ampere and Blackwell L1 caches store one shared 128-byte tag coupled with four 32-byte sector valid bits. On a 256-byte cache with two lines, equal-byte 32-byte modeling grants eight tags, causing 25.0 points of error. Equal-tag 32-byte modeling keeps only two tags totaling 64 bytes, losing 75 percent of capacity and self-evicting warps. Flat 128-byte whole-line modeling ignores sector valid bits and errs by 41.7 percentage points. On pure 128-byte lines, Warp-Tick still errs by 15.65 to 19.56 points from tick collapse. Coupled sectored HOTL matches the exact Olken stack tree within 0.44 and 0.41 points at just 2 percent overhead.

## PDF Page 126 (Appendix A-06 · Part I: GPUsim) — Online Sectored HOTL: Finite-Trace Monotonicity & 64-Bin Exactness

**Committee Question:** Why does classic finite-trace footprint differencing produce non-monotone MRCs on short GPU kernels, and how much quantization error do 64 logarithmic histogram bins introduce?

On short GPU kernels, classic finite-trace footprint differencing divides boundary terms by trace length minus window size. As window size grows, that denominator shrinks toward zero and breaks monotonicity. On the top-left six-access trace, exact LRU stays flat at 50 percent. Yet classic differencing jumps from 10 to 100 percent. GPUsim instead inverts footprint into a monotone fill-time threshold over a fixed denominator, giving zero violations across 23,950 launches. On the right, 64 logarithmic bins use 8 sub-bins per octave and store exact counts and integer reuse-time sums. By Proposition 3, linearity in reuse time evaluates all 63 non-straddling bins with zero quantization error. Only one straddling bin interpolates, keeping drift under 0.05 percentage points inside a 2-kilobyte table.

## PDF Page 127 (Appendix A-07 · Part I: GPUsim) — Theorem 3.5.1 Coupled Path-Max & Theorem 3.5.2 Batch Envelope

**Committee Question:** Why does HRD's independent (128B, 32B) reuse-distance pair fail on sectored GPU L1 caches, and how much stack-order ambiguity can 32-lane warp coalescing create without per-lane stacks?

Two-dimensional HRD records only endpoint line and sector distances, hiding intermediate tag evictions. Follow the five-step capacity-2 trace at top left. Step 1 loads sector A0, and steps 2 and 3 load B0 and C0, evicting tag A. Step 4 fetches sibling A2, placing tag A back at MRU while sector 0 remains invalid. At step 5, HRD sees line distance 0 and predicts a false hit. Theorem 3.5.1 instead takes the path max and catches the miss. That coupled rule cuts global sector error from nearly 20 points down to 0.41 and 0.44 points. Below, Theorem 3.5.2 bounds intra-warp lane order permutations inside a coalesced burst. Across 23,950 launches, lane-order spread averages just 0.30 to 0.40 points, avoiding 32 times slower per-lane stacks.

## PDF Page 128 (Appendix A-08 · Part I: GPUsim) — Calibrated Hardware Parameters (SM86 vs. SM120) & Zero-Leakage Audit

**Committee Question:** Which architectural parameters in GPUsim come from public specs versus clock64() microbenchmarks, and how do you guarantee zero test-set leakage across real workloads?

Every parameter in our RTX 3090 Ti and RTX 5090 profiles comes from two transparent sources, never curve fitting. Public specs fix counts like 84 versus 170 SMs, 48 warps per SM, and 6 versus 96 MB L2. Undocumented latencies and cache rules come from 42 standalone scalar clock64 microbenchmarks. These include L1 hit cycles, 256 sector MSHRs, shared-bank wavefronts, and 466 versus 550 cycle DRAM floors. As the zero-leakage diagram shows, those 42 scalar probes have zero overlap with all 625 held-out corpus workloads. Once frozen into JSON, GPUsim evaluates SOL-ExecBench, FlashInfer, CUTLASS, and 154 SimBench probes with zero per-kernel knobs. On real suites, elapsed IPC error stays under 10 percent and L1 hit error stays under 6.1 percent.

## PDF Page 129 (Appendix A-09 · Part I: GPUsim) — Per-Benchmark Throughput (KIPS), Host RSS & 21.3x Factorization

**Committee Question:** How do simulation speed (KIPS) and memory footprint (RSS) break down per kernel (GEMM, RMSNorm, SiLU) and across full corpora, and how much of the 21.3x gain is algorithmic vs. Rust?

We isolated algorithmic speedup from language choice under 84-SM parity on BF16 GEMM, RMSNorm, and SiLU. In subplot (a), GPUsim reaches 256 to 929 KIPS per kernel and 552.6 KIPS combined, 21.3 times faster than MICRO'25. In subplot (b), forcing the exact same Rust binary to step every cycle drops throughput to 115.1 KIPS. That controlled split shows flat structs give 4.4x over C++ queues while next-event stall skipping adds an orthogonal 4.8x. Flat arenas also hold peak host memory at 59.4 megabytes, 10.8 times smaller than MICRO'25 at 641 megabytes. Across all 625 workloads, 12 batch workers finish Ampere and Blackwell corpora in 44.1 and 57.8 seconds. Multi-SM heap synchronization adds 1.37 percent overhead, and online sectored HOTL adds 1.6 to 2.1 percent.

## PDF Page 130 (Appendix A-10 · Part I: GPUsim) — 12-Mechanism Silicon & NVBit Reconciliation Ablation

**Committee Question:** Which reverse-engineered Ampere / Blackwell hardware mechanisms and NVBit instrumentation fixes reduced naive 20%–100% modeling errors down to <10% silicon accuracy?

Naive textbook cache models miss real silicon counters by 20 to 100 percent by ignoring hardware rules. Decoding uniform-register TMA descriptors and bypassing L1 tags cuts missing TMA sector error from 100 percent to 0.32 percent. Splitting wide shared-memory accesses into 128-byte sub-wavefronts drops Blackwell bank-conflict error from 90.35 percent to 2.18 percent. At L2, sector write-validate with zero read-for-ownership cuts write-stream probe error from 84.21 percent to zero. Modeling 32-bit word-interleaved local spills cuts Ampere local load error from 75.85 percent to 1.80 percent. Streaming eviction-first and 4-bit sector MSHRs lower Blackwell L1 hit error from 44.50 percent to 1.50 percent. Combining all twelve mechanisms with grid-wave tail timing drops Blackwell elapsed IPC error from 20.40 to 9.94 percent mean.

## PDF Page 131 (Appendix A-11 · Part I: GPUsim) — Full Nsight Compute Hardware Counter Validation Catalog

**Committee Question:** Beyond headline IPC and L1 hit rate, how accurately does GPUsim match every hardware Nsight Compute counter across Core, L1, Shared, TMA, and L2, and why are specific cells marked NR or scoped?

Across all twelve counter families, GPUsim stays under 10 percent scoped mean error on both GPUs. Correlations range from 0.94 to 1.00 across core, L1, shared memory, TMA, and L2 counters. Global loads, shared wavefronts, bank conflicts, TMA sectors, and L2 misses match Blackwell within 2.18 percent. Comparing scoped launch-for-launch joins against 100 percent unmasked launches confirms there is zero cherry-picking. Including every unmasked launch shifts Blackwell elapsed IPC error by only 0.70 points, to 10.64 percent. Ampere's unmasked shift reflects boost-clock drift on microsecond kernels when clocks are unlocked. Cells marked NR follow NVIDIA's PMU schema: Ampere predates TMA and raw bank counters, while Blackwell deprecates active warps.

## PDF Page 132 (Appendix A-12 · Part I: GPUsim) — Per-Suite Validation Across All 6 Suites (625 Workloads, 23,950 Launches)

**Committee Question:** How does GPUsim's accuracy hold up suite-by-suite across all 6 real suites—SOL-ExecBench (L1, L2, Quant FP8/NVFP4), FlashInfer-Bench, CUTLASS 3.x, and held-out SimBench stress probes?

Evaluating all 625 workloads and 23,950 launches across six suites demonstrates consistent accuracy across AI operators and stress probes. In Table 3.6, the 195 Blackwell kernels in SOL-ExecBench L1 and L2 reach 9.66 percent mean elapsed IPC error. Adapted FP8 and NVFP4 workloads in SOL-ExecBench Quant reach 8.34 percent elapsed IPC error and 0.98 percent L1 hit error. The 68 held-out SimBench stress probes achieve 9.96 percent error on Blackwell and 13.57 percent on Ampere. Only FlashInfer at 14.06 percent and CUTLASS 3.x at 16.37 percent exceed 10 percent on Blackwell. Even on CUTLASS 3.x, median active IPC error is 9.07 percent and L1 hit error is zero.

## PDF Page 133 (Appendix A-13 · Part I: GPUsim) — Multi-SM PDES Determinism, 12-Worker Batch & Counterfactual DSE

**Committee Question:** How does GPUsim synchronize all 84–170 SMs intra-kernel over one shared min-heap Q (160–210c L2 lookahead, 0.00% drift), dispatch 23,950 launches across 12 host workers (101.9s), and stay valid on L2 / DRAM sweeps?

GPUsim separates deterministic intra-kernel SM scheduling from parallel launch-level corpus replay. Inside each kernel, 84 to 170 SMs sync over one min-heap bounded by 160 and 210 cycle L2 floors. Thread-block barriers resolve locally inside each SM at zero heap cost. Ordering global L2 events by a five-key tuple guarantees 0.00 percent cycle drift at just 1.37 percent sync overhead. Across 23,950 launches, 12 host batch workers cut total runtime to 44.1 and 57.8 seconds, or 101.9 seconds combined. Semantic barrier and mbarrier tracking keeps counterfactual spin-loop drift under 2 percent across L2 and DRAM sweeps. Captured SASS traces only become invalid if a sweep changes warp size or the instruction set itself.

## PDF Page 134 (Appendix A-14 · Part I: GPUsim) — SM Active IPC Dual-Issue Bend & FlashInfer / CUTLASS Audit

**Committee Question:** Why does GPUsim SM Active IPC track 1:1 below 1.0 inst/cyc/SM yet bend downward above 1.0 (~1.36 vs. ~2.16 silicon), and what causes 14.06% and 16.37% errors on FlashInfer and CUTLASS 3.x?

Over 98.6 percent of evaluated workloads run below 1.0 SM active IPC, tracking silicon at 0.979 correlation. Above 1.0 on dense GEMMs, Ampere and Blackwell dual-issue Tensor Core instructions alongside integer address or shared-memory loads. Because exact dual-issue and reuse-cache eviction rules are undocumented, our single-issue ceiling bends toward 1.36 versus 2.16 silicon IPC. That accounts for the 6.70 to 9.36 percent active IPC residual across both architectures. The bottom-left diagram explains the 14.06 percent FlashInfer error and 16.37 percent CUTLASS 3.x error. In warp-specialized kernels, async TMA tile fills steal shared-memory bank cycles from LDSM loads and overlap drain slack. Combining dual-issue with proprietary 11-GPC L2 slice hashing explains that bounded upper tail without per-kernel tuning.

## PDF Page 135 (Appendix A-15 · Part II: Tab-RD) — Complete SPEC CPU2017 L1 Miss-Ratio Matrices (Tables 4.5 & 4.6)

**Committee Question:** What are the exact numerical L1 miss ratios across all 8 cache sizes and all 12 SPEC CPU2017 workloads—including Tab-Base and Tab-IC omitted from the main slide charts?

Table 4.5 on the left reports exact L1 miss ratios across all eight cache capacities for every evaluated synthesizer. Across the active 128-byte to 2-kilobyte knee, Tab-Base incurs 0.355 mean absolute error and Tab-IC incurs 0.237. Both fail because single-digit address errors continually evict warm cache lines. Adding our 64-slot reuse stack cuts active-knee error down to 0.020 MAE. That is 6.2 times lower than HRD at 0.123 and 6.8 times lower than STM at 0.136. At 4 kilobytes, Tab-RD converges cleanly to 0.000, whereas Tab-IC and HRD leak a 0.001 trickle into L2. In Table 4.6 on the right, Tab-RD beats HRD on nine of twelve SPEC CPU2017 benchmarks. Excluding deepsjeng, Tab-RD achieves the lowest eleven-workload error at 0.142 versus 0.177 for HRD and 0.194 for STM.

## PDF Page 136 (Appendix A-16 · Part II: Tab-RD) — DDR3 Read-Latency & 256 KB Local L2 Matrices (Tables 4.3, 4.4, 4.7, 4.8)

**Committee Question:** Why does Tab-IC look close in 8-size latency geomean (12.38 vs. 11.93 μs), why does HRD get 4.2% workload latency error despite +77% L1 miss error, and what happens per benchmark?

Figure 4.2b shows that Tab-IC's 12.38-microsecond geomean versus 11.93 microseconds is an opposite-sign cancellation artifact. Up to 2 kilobytes, stretched instruction-count gaps drain MSHR and DDR3 queues, causing a minus 23 percent latency underprediction. Above 4 kilobytes, false misses cause a plus 69 percent overprediction that cancels out in the geomean. By contrast, Tab-RD tracks active read latency within 1.37 microseconds at 1 KB and 2.72 microseconds at 2 KB. Tab-RD also holds 4-kilobyte local L2 filtering error to 4.9 percent versus 96.7 percent for HRD. Tab-Base suffers plus 20 percent 8-size latency error, while HRD drops 67 percent in local L2 misses. HRD's extra L1 misses hit in 20-cycle L2 SRAM, hiding its L1 error behind a 4.2 percent latency error. Meanwhile, Tab-RD beats STM on seven of twelve workloads and avoids STM's 7.20-microsecond collapse on deepsjeng.

## PDF Page 137 (Appendix A-17 · Part II: Tab-RD) — Why 631.deepsjeng_s Fails (0.879 vs. 0.063) & Scaling to 2 MB Caches

**Committee Question:** Why did Tab-RD mispredict 631.deepsjeng_s where 100% of reuses occur at RD_0 = 0, and how do we scale beyond the RD <= 64 (4 KB) cap to 32 KB–2 MB multi-level caches?

In deepsjeng, a 10-billion-instruction skip lands inside a four-byte board-initialization write sweep where 15 of 16 accesses hit. Operation, four-byte size, and PC stay fixed, while eleven sweeping decimal address digits shift out of distribution. That causal context shift after sweeping address digits corrupts reuse-distance prediction. It triggers 88 percent false Path-0 cold writes, lifting L1 miss ratio to 0.879. That dirty writeback storm causes a plus 54 percent latency jump. Reordering columns to predict reuse distance before address eliminates this exposure bias and trims Path-1 rows by 47 percent. In Table 4.9, depth 64 captures 94.7 percent of finite reuses, up from 28.9 percent at distance zero. Scaling to 2-megabyte caches pairs exact near distances 1 to 64 with 15 log-far bins and a Fenwick tree.

## PDF Page 138 (Appendix A-18 · Part II: Tab-RD) — Uncore Hardware Parameter Sweep Validity Matrix (Single 1M Trace)

**Committee Question:** Once an external vendor receives one 1M-request Tab-RD trace across the privacy boundary, which microarchitectural knobs in gem5 can they validly sweep, which degrade, and which break?

Once an external vendor receives one 1-million-request Tab-RD trace, gem5 sweeps divide into three clear validity tiers. In the supported tier, architects validly sweep 64-byte L1 caches up to 4 kilobytes, 2-to-8-way associativity, and DDR3 queues. Active latency error stays within 1.37 to 2.72 microseconds, and LRU, PLRU, and FIFO replay at 4.9 percent L2 error. Accuracy degrades above 4 KB with 18.1 percent L2 error, on SRRIP scans past 64 blocks, and on sparse loops. Extending the Fenwick stack horizon and adding log arrival gaps directly upgrades those three degraded cases. Sweeping 32-byte or 128-byte lines or spatial prefetchers like SPP, Bingo, and BERTI is unsupported. Those sweeps require Chapter 3 sectored locality or Chapter 5 VitaBeta traces.

## PDF Page 139 (Appendix A-19 · Part II: Tab-RD) — Formal Privacy Threat Model & Keyed 4 KB Page Permutation

**Committee Question:** Since default GPT-2 lacks formal differential privacy and Path 0 (5.3%) emits sampled training addresses, why not just hash a raw 10M trace, and how do we guarantee zero address leakage?

Deterministically hashing blocks in a raw 10-million-request trace fails IP review because it forms a one-to-one block graph. That leaks exact loop trip counts and phase lengths while keeping replay 10 times slower. Default Tab-RD resamples execution into a 1-million-request trace audited by a 5 percent closest-record critic. However, its 5.3 percent Path-0 tail can still emit memorized virtual page prefixes. Applying a secret keyed 4-kilobyte page permutation after stack reconstruction and stripping the PC column gives zero address leakage. Because each 4-kilobyte page holds 64 aligned 64-byte blocks, permuting pages while keeping the 12-bit offset preserves block boundaries. Every reuse distance stays mathematically identical, giving 0.000 miss-ratio distortion while erasing virtual layout. When weight-level privacy is also needed, DP-SGD clipping layers cleanly onto training.

## PDF Page 140 (Appendix A-20 · Part II: Tab-RD) — Synthesis Runtime (Table 4.2), Neuro-Symbolic Role & A100 Economics

**Committee Question:** Why spend 2h 43m 42s on an A100 GPU when HRD takes 54.6s on CPU, and if the Mattson stack overwrites 94.7% of addresses, what is GPT-2 learning that hex/Block_ID or HRD/STM cannot?

In Table 4.2, replacing instruction counts with two-digit reuse distances trims rows from 28 to 22 tokens. That cuts attention pairs by 38 percent and finishes synthesis in 2 hours and 44 minutes on an A100. Although the stack overwrites 94.7 percent of addresses, it only resolves block identity after GPT-2 predicts the stack depth. Our 82-million-parameter model learns joint reuse distance conditioned on operation, size, PC, and multi-row context. That lowers active L1 error 6.2 to 6.8 times below HRD and STM. Hexadecimal or block IDs still fail without a stack because one wrong digit causes a miss. Across a privacy boundary, external vendors pay zero GPU time and get 10x faster gem5 sweeps at run 1. In-house, Tab-RD breaks even at 60 to 100 runs, while VitaBeta breaks even at 2 runs.

## PDF Page 141 (Appendix A-21 · Part III: VitaBeta) — Three-Tier Portability Matrix & Pre-Training Source Invariance

**Committee Question:** When sweeping prefetchers, caches, or ROB/issue widths, when must VitaBeta's Stage 1 profiling (3.54h) or neural weights be recomputed, and does training on bfs-10 bias non-graph workloads?

VitaBeta organizes hardware exploration into three portability tiers, and neural weights never need per-workload retraining. In Tier 1, VitaBeta-β uses CPU-only 1D-TV smoothing at 2.78 percent 4x IPC error with zero GPU time. VitaBeta-α reuses frozen weights trained once for 30 minutes on bfs-10. Across 116 SPEC and GAP traces in Table 5.6, swapping pre-training sources yields 0.23 points max IPC spread. Z-score normalization removes scale differences across graph and non-graph regimes. In Tier 2, unseen prefetchers and 16-KB to 2-MB caches reuse the keep-list at zero cost. Tier 3 core width, ROB size, or branch changes need one Stage 1 pass, breaking even at 2 runs.

## PDF Page 142 (Appendix A-22 · Part III: VitaBeta) — 8-Backbone & CPD Ablation: Neural vs. Convex Stall Recovery

**Committee Question:** Why use a Transformer at all—does VitaBeta work without Transformers or LLMs via CPU-only 1D-TV (VitaBeta-β, 2.78% IPC error), and what does frozen ImputeFormer (VitaBeta-α) add across all 8 backbones?

VitaBeta-β directly answers whether a Transformer or LLM is required: with zero neural weights and zero GPUs, our trace-pruning framework achieves 2.78 percent IPC error and 1.38 percent miss error. That proves ordered transition-window pruning alone suffices for fast and accurate simulation. However, piecewise-constant 1D-TV creates small staircases on gradual warmup ramps and oscillatory workloads. On those traces, frozen VitaBeta-α cuts cache-latency error by 16 percent, from 1.92 down to 1.61 percent. It also tightens cross-trace IPC standard deviation by 18 percent, from 2.20 down to 1.80 percent. Across all eight backbones in Figure 5.10, attention beats basis-expansion TEFN and CNN ModernTCN, which smooth out sparse DRAM spikes. In Table 5.7, AR-CPD pairs with TimeMixer at 2.18 percent IPC error, while L2-CPD pairs with TimesNet at 3.03 percent.

## PDF Page 143 (Appendix A-23 · Part III: VitaBeta) — Baseline Fairness: Re-SimPoint, SMARTS & ML Surrogates

**Committee Question:** How does VitaBeta compare against intra-region Re-SimPoint (5.6/11.9/26.4% IPC error on 500M GAP traces) with or without warmup, and against SMARTS, Constable, and ML cycle surrogates?

Inside a 500-million-instruction SimPoint trace, Re-SimPoint hits a warmup trap whether warmup stays short or is lengthened. With 50,000-instruction warmup across 20 GAP traces, cold LLC state drives Re-SimPoint error from 5.6 to 26.4 percent at 10x. Adding 30 million warmup instructions across 32 sub-slices exceeds 960 million instructions—larger than the trace itself—collapsing speedup below 1.5x. VitaBeta avoids this trap by concatenating ordered windows into one stream with live warmup. That reaches 4.2 to 9.6 percent GAP error at up to 9.87x intra-region speedup. Meanwhile, SimPoint and LoopPoint select outer regions and stack multiplicatively with VitaBeta. SMARTS requires live checkpoints unavailable in fixed traces, Constable stalls below 1.08x, and SimNet needs 30-plus GPU hours per core.

## PDF Page 144 (Appendix A-24 · Part III: VitaBeta) — Single-Core 126-Trace Accuracy Matrix (504 Runs Across 4 Configs)

**Committee Question:** How do VitaBeta's errors distribute across quartiles (Q1 / Median / Q3), all 4 prefetcher configurations (504 runs/budget), and all 4 benchmark suites including branch and TLB metrics?

Across all 126 BERTI traces in subplot (a), per-trace IPC error stays tightly bounded without hiding outliers behind a mean. Median IPC error stays at 1.30, 2.14, and 2.51 percent across 2x, 4x, and 10x pruning. Third quartiles stay at 2.75, 4.27, and 5.13 percent. Across all 504 runs per budget in Table 5.5, replay speedup scales smoothly to 1.95x, 3.90x, and 9.23x. Consolidated 504-run mean IPC error stays at 3.46, 4.32, and 5.47 percent, with cache-miss error under 4.1 percent. Because kept windows stay contiguous, branch error stays between 0.12 and 0.49 percent. SPEC and GAP DTLB error stays within 3.7 percent, while sparse Server TLB studies cap pruning at 4x.

## PDF Page 145 (Appendix A-25 · Part III: VitaBeta) — Unseen Hardware Prefetcher DSE (SPP, Bingo, BERTI) & Boundary Behavior

**Committee Question:** Can one no-prefetch keep-list accurately rank unseen prefetchers (SPP, Bingo, BERTI) up to 10x pruning without re-profiling, and why does coverage error stay <=0.66% mean while accuracy drifts 5.80% at 10x?

Yes, one no-prefetch keep-list ranks all three unseen prefetchers with exact 1.00 rank correlation up to 10x with zero re-profiling. Ground-truth speedups rank SPP at 34.5 percent ahead of Bingo at 27.8 percent and BERTI at 20.3 percent. At 10x pruning, VitaBeta predicts 34.8, 28.2, and 20.5 percent, holding mean IPC-gain error to 1.06 percent. Table 5.4 boundary behavior shows coverage error stays within 0.66 percent while accuracy error reaches 5.80 percent at 10x. Kept transition windows preserve miss-heavy working-set shifts, protecting useful prefetch coverage across budgets. Late-window prefetches issued right before a boundary cut lose their skipped demand load across the boundary. That orphan prefetch shifts the issued-accuracy ratio without disturbing IPC ranking.

## PDF Page 146 (Appendix A-26 · Part III: VitaBeta) — Why Stage 1 Needs OoO ROB Anchors & 64B Window Concatenation

**Committee Question:** Since Stage 1 already computes 64B stack reuse distance (RD), why spend 3.54h on an out-of-order ROB pass instead of segmenting functional RD directly—and why doesn't concatenating 64B windows corrupt x86 decode, branches, or LLC state?

Pure functional reuse distance tracks single-level LRU recency, missing four out-of-order effects in the top-left table. It treats 16 parallel misses the same as 16 serial pointer-chasing stalls in mcf or bfs. On 602.gcc, L1D miss swings up to 8.5 percent hit L2 and hide inside the ROB, causing zero false cuts. Functional RD is also blind to branch squashes, L1I misses, and DDR5 bank stalls. Stage 1 ROB anchors hold median boundary accuracy at 96.8 percent at 2x and 95.4 percent at 4x. Even at 10x pruning, the fifth percentile stays at 85.2 percent. For concatenation at top right, ChampSim uses pre-decoded 64-byte records, giving zero decode crashes and under 0.5 percent branch error. Only cyclic arrays larger than the 2-megabyte LLC rotate tags across skipped loops, keeping worst-case tail error below 17.5 percent.

## PDF Page 147 (Appendix A-27 · Part III: VitaBeta) — 4-Core Full-System gem5 (SkyLakeCPU + Ruby MESI) on NPB-A

**Committee Question:** How does VitaBeta reach 23.91x speedup (5.55x over LoopPoint) in 4-core full-system gem5 without breaking OS threads or Ruby MESI coherence, and why is LU miss error 37.5% while IPC error is 9.0%?

In 4-core full-system gem5 booting Linux via KVM, VitaBeta never deletes instructions from live OS threads. Synchronized PcCountTracker checkpoints switch all four cores into SkyLakeCPU timing with shared 2-megabyte Ruby MESI warmup. Stacking intra-region pruning onto LoopPoint's 4.31x region selection reaches 23.91x whole-program geomean speedup. That is 5.55x faster than LoopPoint alone, and 11.0x excluding compute-bound EP and FT. Across all seven NPB-A benchmarks, geomean IPC error is 9.93 percent, or 9.57 percent instruction-weighted, with 8.96 percent miss error. LU reaches 37.5 percent miss error because per-thread IPC anchors miss cross-core wavefront invalidations. Even on LU, the out-of-order ROB overlaps L2 coherence latency with independent work, holding IPC error to 9.0 percent.

## PDF Page 148 (Appendix A-28 · Part III: VitaBeta) — Cluster Wall-Clock Amortization (Eq. 5.10) & Operational Boundaries

**Committee Question:** Counting cluster preparation (~10.75h) and per-trace Stage 1–PELT cost (4.42h), how much wall-clock time does VitaBeta 10x save on a 64-worker 504-run campaign, and what are its scope boundaries?

Across 504 ChampSim runs on a 64-worker cluster, unpruned 1x simulation takes 78.69 wall-clock hours, or 3.3 days. Under VitaBeta 10x, 10.75 hours of cluster preparation plus 8.53 hours of 504-run replay finishes in 19.28 hours. That delivers 4.08x net speedup and saves 59.4 cluster hours. Per trace, CPU-only VitaBeta-β breaks even at 1 to 2 configurations and reaches 6.56x net speedup by 20 runs. Four operational scope rules guide deployment in the bottom-right table. First, cap sparse Server TLB studies below 0.05 MPKI at 4x pruning. Second, for sub-tile L1D regimes where a 16-kilobyte cache is smaller than a 48-kilobyte tile, re-profile Stage 1. Third, add Ruby invalidation anchors for tight LU coherence, and fourth, pair CPI with MPKI for multi-resource stalls.

## PDF Page 149 (Appendix M-01 · Archive) — Extended Formula & Locality Trilogy Architecture Map

**Committee Question:** Extended Archive M-01 (Linked from Slide 11) — Extended Formula & Locality Trilogy Architecture Map.

This archival diagram shows the complete mathematical mapping across all three chapters. GPUsim uses coupled 128-byte tags and 32-byte sectors in O(1) time. Tab-RD encodes 64-slot 64-byte stack depths, and VitaBeta recovers per-instruction stalls across ROB windows.

## PDF Page 150 (Appendix M-02 · Archive) — Full SIMT GPU vs. Out-of-Order CPU Pipeline Comparison

**Committee Question:** Extended Archive M-02 (Linked from Slide 23) — Full SIMT GPU vs. Out-of-Order CPU Pipeline Comparison.

This four-panel comparison contrasts an in-order SIMT GPU sub-core against a speculative out-of-order CPU core. GPU sub-cores omit branch speculation, register renaming, and ROBs, relying on six scoreboards. Dropping coupled warps deadlocks BAR.SYNC barriers and corrupts shared L1 state.

## PDF Page 151 (Appendix M-03 · Archive) — Pre-Volta Lockstep Masking vs. Post-Volta Per-Thread Register File

**Committee Question:** Extended Archive M-03 (Linked from Slide 21) — Pre-Volta Lockstep Masking vs. Post-Volta Per-Thread Register File.

Pre-Volta GPUs shared one program counter per warp and used operand-collector queues. Post-Volta Ampere and Blackwell SMs give each thread an independent PC and compiler control bits. A two-bank register file plus register file cache feeds operands deterministically.

## PDF Page 152 (Appendix M-04 · Archive) — Theoretical Origins: Chandy-Misra PDES & Mattson/HOTL Locality

**Committee Question:** Extended Archive M-04 (Linked from Slide 24) — Theoretical Origins: Chandy-Misra PDES & Mattson/HOTL Locality.

GPUsim combines conservative Chandy-Misra parallel discrete-event simulation with Higher-Order Theory of Locality. Minimum L2 hit latency provides a physical lookahead floor across parallel SMs. Simultaneously, five shadow timestamps extend Denning-Ding footprint math to sectored GPU caches.

## PDF Page 153 (Appendix M-05 · Archive) — State-of-the-Art GPU Simulator Taxonomy & Feature Matrix

**Committee Question:** Extended Archive M-05 (Linked from Slide 25) — State-of-the-Art GPU Simulator Taxonomy & Feature Matrix.

This taxonomy compares GPUsim against GPGPU-Sim, Accel-Sim, MGPUSim, Photon, NVArchSim, and MICRO 2025. Cycle-stepped tools run at 26 to 54 KIPS and lack online sectored MRC prediction. GPUsim delivers 552.6 KIPS with online sectored MRCs across Ampere and Blackwell.

## PDF Page 154 (Appendix M-06 · Archive) — Three-Panel Cycle-Stepped vs. Next-Event SM Simulator Loops

**Committee Question:** Extended Archive M-06 (Linked from Slide 26) — Three-Panel Cycle-Stepped vs. Next-Event SM Simulator Loops.

These three pseudocode loops contrast legacy cycle ticking against GPUsim's next-event loop. Cycle-driven engines iterate over every clock, every SM, every sub-core, and every warp queue. GPUsim advances directly to the minimum warp readiness or DRAM fill timestamp.

## PDF Page 155 (Appendix M-07 · Archive) — Complete Five-Class Shared-L2 Latency & Lookahead Table

**Committee Question:** Extended Archive M-07 (Linked from Slide 30) — Complete Five-Class Shared-L2 Latency & Lookahead Table.

This reference table lists all five shared-L2 transaction classes and their causal lookahead bounds. Clean hits, write-validate hits, sector misses, atomic operations, and evictions all respect the physical L2 hit floor. Multi-SM min-heap synchronization adds only 1.4 percent runtime overhead.

## PDF Page 156 (Appendix M-08 · Archive) — Shared-Memory Bank Conflict Geometry & CuTe Tensor Layouts

**Committee Question:** Extended Archive M-08 (Linked from Slide 42) — Shared-Memory Bank Conflict Geometry & CuTe Tensor Layouts.

Shared memory splits into 32 four-byte banks accessed in parallel by a warp. Column-major tensor accesses map multiple threads onto the same bank, serializing throughput. CuTe layout algebra models stride-to-bank mappings explicitly before RTL design.

## PDF Page 157 (Appendix M-09 · Archive) — Algebraic F₂ XOR Shared-Memory Bank Swizzling

**Committee Question:** Extended Archive M-09 (Linked from Slide 42) — Algebraic F₂ XOR Shared-Memory Bank Swizzling.

NVIDIA CUTLASS eliminates shared-memory bank conflicts using bitwise XOR address swizzling over F2. XORing row bits into column bank indices makes every row and column permutation bijective. GPUsim models exact XOR swizzled bank conflicts in a single bit-matrix step.

## PDF Page 158 (Appendix M-10 · Archive) — Consolidated Four-Panel Sectored L1/L2 & Async TMA Reference

**Committee Question:** Extended Archive M-10 (Linked from Slide 42) — Consolidated Four-Panel Sectored L1/L2 & Async TMA Reference.

This consolidated four-panel plate groups four sectored cache and async copy mechanisms on one page. In the main deck, we unpacked these mechanisms across Slides 35 through 42 for clarity. All underlying hardware rules and latencies remain identical.

## PDF Page 159 (Appendix M-11 · Archive) — Worked Six-Bundle Sectored HOTL Histogram Closure Audit

**Committee Question:** Extended Archive M-11 (Linked from Slide 52) — Worked Six-Bundle Sectored HOTL Histogram Closure Audit.

This closure audit traces the exact 64-bin logarithmic reuse-time histogram updates across our six-bundle GPU trace. Coupled tag-and-sector max gaps assign Line 0 Sector 1 to its exact eviction bin. All 63 non-straddling bins evaluate analytically with zero quantization drift.

## PDF Page 160 (Appendix M-12 · Archive) — Sectored Cache Locality Ablation Study (SM86 & SM120)

**Committee Question:** Extended Archive M-12 (Linked from Slide 56) — Sectored Cache Locality Ablation Study (SM86 & SM120).

This ablation isolates each component of GPUsim's sectored locality model on SM86 and SM120. Removing tag-sector coupling or the coalesced volume clock raises MRC error above 15 percentage points. Combining all components brings mean absolute error down to 0.44 and 0.41 points.

## PDF Page 161 (Appendix M-13 · Archive) — Hardware Calibration & NVBit Reconciliation Ablation

**Committee Question:** Extended Archive M-13 (Linked from Slide 56) — Hardware Calibration & NVBit Reconciliation Ablation.

This hardware ablation removes microarchitectural fidelity features one by one across 625 workloads. Disabling L2 Write-Validate, 4-bit sector MSHRs, or local spill interleaving doubles cache and IPC error. Full calibration keeps elapsed IPC error at 9.9 percent on Ampere and 9.2 percent on Blackwell.

## PDF Page 162 (Appendix M-14 · Archive) — Full 625-Workload Scatter Parity & Error CDF Distributions

**Committee Question:** Extended Archive M-14 (Linked from Slide 56) — Full 625-Workload Scatter Parity & Error CDF Distributions.

These scatter plots and cumulative distribution curves cover all 625 workloads across RTX 3090 Ti and RTX 5090. Over 85 percent of kernels fall within 15 percent of silicon Nsight Compute elapsed cycles. Remaining outliers come from dynamic boost-clock drift on ultra-short micro-kernels.

## PDF Page 163 (Appendix M-15 · Archive) — Per-Suite Accuracy Breakdown Across All Six GPU Benchmark Suites

**Committee Question:** Extended Archive M-15 (Linked from Slide 56) — Per-Suite Accuracy Breakdown Across All Six GPU Benchmark Suites.

This per-suite breakdown reports speed and accuracy across all six benchmark suites totaling 625 workloads. Dense CUTLASS, FlashInfer attention, LonestarGPU graph, and scientific suites all stay within single-digit mean IPC error. Throughput exceeds 500 KIPS consistently across compute-bound and memory-bound suites.

## PDF Page 164 (Appendix M-16 · Archive) — Autoregressive Token-Count & Training Overhead of Tab-Base

**Committee Question:** Extended Archive M-16 (Linked from Slide 65) — Autoregressive Token-Count & Training Overhead of Tab-Base.

This plate quantifies why keeping the Instruction Count column hurts tabular GPT-2 training. Encoding multi-digit IC gaps consumes 8 of 21 tokens per row, increasing attention cost by 2.6x. Dropping IC in Tab-RD cuts token count and keeps memory queues realistically utilized.

## PDF Page 165 (Appendix M-17 · Archive) — End-to-End Tab-RD Synthesis, 2-Way Selector & Page Hashing

**Committee Question:** Extended Archive M-17 (Linked from Slide 79) — End-to-End Tab-RD Synthesis, 2-Way Selector & Page Hashing.

This unified workflow plate shows Tab-RD's complete training, two-way address selector, and keyed 4-kilobyte page permutation. In the main deck, we unpacked Path 1, Path 0, and privacy hashing onto Slides 78 and 79. Every architectural step and 94.7 percent coverage number is preserved.

## PDF Page 166 (Appendix M-18 · Archive) — Three-Generation CPU Sampling: SimPoint, LoopPoint & VitaBeta

**Committee Question:** Extended Archive M-18 (Linked from Slide 85) — Three-Generation CPU Sampling: SimPoint, LoopPoint & VitaBeta.

This three-row comparison traces CPU sampling from 100M SimPoint regions to multi-threaded LoopPoint and intra-region VitaBeta. SimPoint and LoopPoint choose which 500M slices to run across a program. VitaBeta operates orthogonally inside each slice to prune steady-state loops.

## PDF Page 167 (Appendix M-19 · Archive) — Preliminary Study 1: Why Instruction Filtering Stalls Below 1.08x

**Committee Question:** Extended Archive M-19 (Linked from Slide 89) — Preliminary Study 1: Why Instruction Filtering Stalls Below 1.08x.

This preliminary study tests dropping individual redundant memory instructions inside ChampSim. Because isolated redundant loads represent under 8 percent of dynamic instructions, over 92 percent of instructions remain. Amdahl's law caps speedup below 1.08x while breaking register chains.

## PDF Page 168 (Appendix M-20 · Archive) — Preliminary Study 2: Why 1M Snippets Suffer 26.4% Cold LLC Error

**Committee Question:** Extended Archive M-20 (Linked from Slide 90) — Preliminary Study 2: Why 1M Snippets Suffer 26.4% Cold LLC Error.

This preliminary study tests cutting 32 disconnected 1-million-instruction snippets via Re-SimPoint at 10x compression. A 2-megabyte LLC holds 32,768 lines, whereas 1 million instructions touch under 4,000 lines. Cold cache resets across 32 snippets push IPC error to 26.4 percent.

## PDF Page 169 (Appendix M-21 · Archive) — Methodological Origins: Masked Sequence Imputation & Trend Cuts

**Committee Question:** Extended Archive M-21 (Linked from Slide 92) — Methodological Origins: Masked Sequence Imputation & Trend Cuts.

This conceptual diagram links VitaBeta's two core algorithms to time-series imputation and trend changepoint detection. Self-supervised masked attention separates ROB retirement bursts using 64-byte reuse distances. Five-prefix-sum AR(1)-PELT isolates true working-set shifts without false warmup cuts.

## PDF Page 170 (Appendix M-22 · Archive) — Complete 12-D Stage-1 Locality Feature Schema & Z-Score Alignment

**Committee Question:** Extended Archive M-22 (Linked from Slide 96) — Complete 12-D Stage-1 Locality Feature Schema & Z-Score Alignment.

This table lists all 12 architecture-agnostic Stage-1 features extracted during our single profiling pass. Features cover instruction mix, branch behavior, address strides, and 64-byte data and instruction stack reuse distances. Per-slice Z-score normalization aligns diverse workloads onto zero mean and unit variance.

## PDF Page 171 (Appendix M-23 · Archive) — Cross-Window Reuse Consistency & Linear-Time Stall Recovery

**Committee Question:** Extended Archive M-23 (Linked from Slide 96) — Cross-Window Reuse Consistency & Linear-Time Stall Recovery.

This derivation shows how window-average consistency constrains per-instruction stall recovery across 64-instruction ROB windows. Pairing observed window retirement rates with 15 percent feature masking makes per-instruction stalls identifiable. Low-rank router attention keeps complexity linear in window length.

## PDF Page 172 (Appendix M-24 · Archive) — Stage 2a Architecture: Self-Supervised Pre-Trained ImputeFormer

**Committee Question:** Extended Archive M-24 (Linked from Slide 97) — Stage 2a Architecture: Self-Supervised Pre-Trained ImputeFormer.

Stage 2a runs a frozen pre-trained ImputeFormer model with zero target-program retraining. One 30-minute GPU inference pass recovers per-instruction stalls across a 500M-instruction slice. Four-times pruned IPC error stays at 3.70 percent without prefetchers and 4.32 percent across all prefetcher modes.

## PDF Page 173 (Appendix M-25 · Archive) — Stage 2b Architecture: Exact O(L) 1D Total-Variation Solver

**Committee Question:** Extended Archive M-25 (Linked from Slide 97) — Stage 2b Architecture: Exact O(L) 1D Total-Variation Solver.

Stage 2b replaces neural inference with Condat's exact O(L) one-dimensional total-variation solver on CPU. Total variation flattens high-frequency ROB commit jitter while preserving sharp step jumps at phase boundaries. It requires zero GPUs and achieves 2.78 percent IPC error at 4x pruning.

## PDF Page 174 (Appendix M-26 · Archive) — Stage 3 Five-Tuple Prefix-Sum & AR(1)-PELT Dynamic Programming

**Committee Question:** Extended Archive M-26 (Linked from Slide 99) — Stage 3 Five-Tuple Prefix-Sum & AR(1)-PELT Dynamic Programming.

This plate gives the complete five-tuple prefix-sum algebra and dynamic programming recursion for AR(1)-PELT. Maintaining running sums of t, y, t-squared, t-times-y, and lagged products evaluates any segment fit in O(1) time. PELT pruning reduces total segmentation time across 500M instructions to O(L).

## PDF Page 175 (Appendix M-27 · Archive) — Cross-Suite Zero-Retraining Transferability & Break-Even Curve

**Committee Question:** Extended Archive M-27 (Linked from Slide 102) — Cross-Suite Zero-Retraining Transferability & Break-Even Curve.

Cross-suite transfer experiments train ImputeFormer on disjoint benchmark families and test on unseen suites. Leaving out SPEC, GAP graph, or server suites shifts IPC error by less than 0.25 percentage points. One-time profiling breaks even by the second hardware configuration.

## PDF Page 176 (Appendix M-28 · Archive) — Eight-Model Sequence Backbone & Changepoint Detector Matrix

**Committee Question:** Extended Archive M-28 (Linked from Slide 102) — Eight-Model Sequence Backbone & Changepoint Detector Matrix.

This eight-backbone and changepoint ablation compares ImputeFormer and 1D-TV against 1D-CNN, BiLSTM, SAITS, TimesNet, and TimeMixer. Attention backbones and CPU 1D-TV cut cache miss error 3x compared to local convolutions. Boundary-weighted accuracy reaches 96.8 percent at 2x and 95.4 percent at 4x.

## PDF Page 177 (Appendix M-29 · Archive) — Single-Core Error Quartile Boxplots Across 126 Traces (2x–10x)

**Committee Question:** Extended Archive M-29 (Linked from Slide 103) — Single-Core Error Quartile Boxplots Across 126 Traces (2x–10x).

These boxplots show per-trace error quartiles across all 126 single-core traces at 2x, 4x, and 10x pruning. Interquartile spreads remain tightly concentrated below 6 percent across all three compression ratios. Wall-clock replay speedup reaches 9.23x at 10x pruning.

## PDF Page 178 (Appendix M-30 · Archive) — Per-Suite Single-Core IPC & Miss-Rate Breakdown Across Four Suites

**Committee Question:** Extended Archive M-30 (Linked from Slide 103) — Per-Suite Single-Core IPC & Miss-Rate Breakdown Across Four Suites.

This consolidated table reports IPC, L1D miss, L2 miss, and DDR5 latency error across SPEC17, GAP, PARSEC, and Server suites. All-configuration IPC error averages 3.46, 4.32, and 5.47 percent at 2x, 4x, and 10x pruning. Memory latency error stays below 3 percent across all suites.

## PDF Page 179 (Appendix M-31 · Archive) — Hardware Prefetcher Mechanisms (BERTI, Bingo, SPP) & Profiling

**Committee Question:** Extended Archive M-31 (Linked from Slide 104) — Hardware Prefetcher Mechanisms (BERTI, Bingo, SPP) & Profiling.

This prefetcher primer explains spatial Bingo, local-delta BERTI, and path-confidence SPP alongside unbiased profiling. Profiling with prefetchers turned off avoids biasing retained windows toward any single predictor's hits. Ten-times pruning drift stays 10x smaller than true inter-prefetcher performance gaps.

## PDF Page 180 (Appendix M-32 · Archive) — Multi-Level L1D & L2 Cache Capacity Sensitivity Curves

**Committee Question:** Extended Archive M-32 (Linked from Slide 104) — Multi-Level L1D & L2 Cache Capacity Sensitivity Curves.

These sensitivity curves replay the exact same 4x pruned trace across unseen L1D sizes from 16 to 128 kilobytes and L2 sizes up to 2 megabytes. Because Stage 1 avoids hardcoded cache-size tags, miss-per-kilo-instruction curves track full traces within 2.4 to 4.8 percent.

## PDF Page 181 (Appendix M-33 · Archive) — Cloud Server Workloads (Nginx, Redis, RocksDB) & Savings

**Committee Question:** Extended Archive M-33 (Linked from Slide 107) — Cloud Server Workloads (Nginx, Redis, RocksDB) & Savings.

Evaluating cloud server traces including Nginx, Redis, and RocksDB keeps IPC error at or below 4.0 percent. Including all one-time profiling overhead, a 504-run architecture campaign drops from 78.7 cluster hours down to 19.3 hours.
