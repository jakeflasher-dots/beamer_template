## PDF Page 136 (Appendix A-01 · Cross-Thesis) — End-to-End Preprocessing Cost, Replay Speedup & Break-Even

**Question:** Once trace capture, neural or convex preprocessing, and warmup are included, when does each framework (GPUsim, Tab-RD, VitaBeta) break even across an N-configuration architectural sweep?

Whether a fast simulator saves wall-clock time depends on how quickly replay pays back one-time preparation. On the top left, GPUsim breaks even on the very first run. Capturing NVBit traces across 23,950 launches takes 8.3 hours once, a shared cost across simulators. Twelve-worker replay finishes in 101.9 seconds, beating 17-hour Nsight Compute and 2.63-hour MICRO'25 immediately. On CPUs at the bottom left, VitaBeta-β uses zero GPU training and breaks even at 1 to 2 runs. Frozen VitaBeta-α adds one 30-minute pass and breaks even by the second run. Per-trace fine-tuning costs 36.9 GPU hours and delays break-even to 10 runs. For uncore studies, Tab-RD spends 2 hours and 43 minutes on one A100 GPU. Across an intellectual-property boundary, external vendors pay zero GPU cost and win at run 1, while open in-house sweeps break even around 60 to 100 runs.

## PDF Page 137 (Appendix A-02 · Cross-Thesis) — Engine Throughput (KIPS vs. Effective MIPS) & 770-Workload Error Audit

**Question:** Why does GPUsim run at 552.6 KIPS while VitaBeta reaches ~1.7 MIPS effective throughput, and where across all 770 evaluated workloads (625 GPU + 133 CPU + 12 SPEC17) does simulation error exceed 10%?

Raw instruction rates differ across our three frameworks because one simulated step updates different amounts of state. On the top left, each GPUsim warp instruction resolves 32 lanes, four 32-byte sectors, bank conflicts, and barriers. Thus 553 KIPS of warp execution equals 17.7 million thread operations per second across our three kernel families. VitaBeta prunes 0.18-MIPS ChampSim traces to reach 1.7 MIPS effective throughput, or 16.6 MIPS stacked with SimPoint. Tab-RD plus gem5 runs at 74K raw requests per second and hits 0.74M effective requests per second at 10x compression. Across all 770 workloads—625 GPU, 133 CPU, and 12 SPEC CPU2017—headline error stays under 10 percent. Outliers stem from unlocked boost clocks, async TMA or 96-MB L2 cliffs, Server TLBs, LU coherence, and deepsjeng.

## PDF Page 138 (Appendix A-03 · Cross-Thesis) — Worked Reuse Time vs. Stack Distance Walkthrough (Table 2.1) & Cross-Domain Limits

**Question:** How do forward reuse time and stack reuse distance differ step-by-step on the same trace, and why cannot Tab-RD, VitaBeta, and GPUsim simply swap domains?

Forward reuse time counts raw intervening ticks with O(1) hash lookups per access across an O(N) pass. Stack reuse distance counts distinct intervening blocks with O(log M) tree updates per access. On Thesis Table 2.1, block A at steps 4 and 7 sees two distinct accesses, so both metrics equal 2. At step 8, block C waits through four accesses—A, B, D, and A. Because A repeats, its exact stack distance drops from 4 to 3. Below left, uncoupled HRD and Warp-Tick miss CPU L1 by 12.3 points and GPU sectors by 17 to 18 points. The bottom-right table shows why our three methods cannot swap domains. Tab-RD's 1,024-token context misses 32-lane warps and 250-million-instruction ROB chains, VitaBeta exposes x86 IP and breaks GPU barriers, and HOTL lacks out-of-order ROB recovery.

## PDF Page 139 (Appendix A-04 · Cross-Thesis) — Practitioner Decision Guide (Table 6.2) & Orthogonal Composition

**Question:** Which framework should an architect select under concrete IP, trace-length, and hardware-sweep requirements, and how do these methods compose with orthogonal sampling tools?

Each pillar solves a distinct bottleneck, so architects can choose directly from the five scenarios in Thesis Table 6.2. When cross-vendor IP rules block raw binary or trace sharing, Tab-RD keeps L1 error at 0.020 MAE. When binaries stay internal, VitaBeta accelerates single-core CPU sweeps 3.9 to 9.2 times with zero retraining. GPUsim handles multi-SM GPUs at 21.3x three-family speedup, and O(1)-per-access sectored HOTL delivers analytical sectored MRCs across capacities in one O(N) pass within 0.44 points. As the left diagram shows, these speedups multiply with outer sampling tools rather than competing. On 4-core full-system gem5, VitaBeta inside LoopPoint multiplies LoopPoint's 4.31x reduction by 5.55x to reach 23.91x net speedup. Chapter 6 extensions compose wave pruning and GPU synthesis along these same orthogonal layers.

## PDF Page 140 (Appendix A-05 · Cross-Thesis) — Unified Locality Thesis vs. Pairwise Replacement & Composition Boundaries

**Question:** Are GPUsim, Tab-RD, and VitaBeta one unified thesis or three separate papers—and can you swap Tab-RD into ChampSim, run VitaBeta on GPU warps, or embed HOTL inside Tab-RD?

These three systems are not unrelated papers; they solve one locality-fidelity law across live GPU execution, corporate IP boundaries, and speculative CPU pipelines. Direct replacement fails across boundaries: Tab-RD omits opcodes and register dependencies needed by CPU pipelines, while pruning GPU warps would deadlock barrier synchronization and four-bit MSHR merges. Likewise, Tab-RD cannot use aggregate reuse histograms alone because next-address generation requires exact step-by-step sixty-four-slot stack positions. Conversely, orthogonal composition multiplies speedups: LoopPoint times VitaBeta reaches 23.91x on gem5, and CTA-wave PELT pruning composes directly with HOTL cache warmup inside GPUsim.

## PDF Page 141 (Appendix A-06 · Chair Primer) — Chair Primer: Virtual Page Walks (TLB), VIPT 48 KB L1D & MESI vs. GPU

**Question:** For non-specialists: what physically happens during a virtual-to-physical TLB miss, why is Sunny Cove's L1D 48 KB (12-way), and why do multi-core CPUs need MESI coherence while GPUs do not?

Every program uses private virtual addresses that hardware translates into physical DRAM pages through a 64-entry L1 DTLB and 1,536-entry L2 STLB. When pointer-heavy garbage collection misses both translation caches, hardware must read four chained page-table levels in memory, stalling roughly 236 cycles. Sunny Cove pairs 4-kilobyte page offsets with 12 cache ways for a 48-kilobyte L1D so virtual index bits never change during translation. Across cores, CPU Ruby directories send MESI invalidation messages on shared writes, whereas GPUs avoid directory traffic via incoherent L1 caches and L2 sector write-validate.

## PDF Page 142 (Appendix A-07 · Chair Primer) — Chair Primer: Causal GPT-2 vs. Bidirectional ImputeFormer & Fair Metrics

**Question:** Why does Tab-RD use a causal GPT-2 decoder while VitaBeta uses a bidirectional router Transformer (or 0-GPU taut-string), and why switch between geometric mean, harmonic mean, pp MAE, and percent error?

Tab-RD and VitaBeta use opposite Transformer designs because trace generation runs forward in time whereas trace pruning sees the entire slice offline. Tab-RD uses a causal GPT-2 decoder with a symbolic 64-slot address stack so teacher-forced training never blurs integer 64-byte cache-line steps during open-loop sampling. Conversely, VitaBeta inspects 512-instruction windows bidirectionally through linear-cost routers, or uses zero-GPU taut-string denoising when Stage 1 rates are already clean. Across evaluations, geometric mean aggregates speedups fairly, harmonic mean aggregates equal-instruction IPC slices, and percentage-point miss error avoids near-zero denominator distortion.

## PDF Page 143 (Appendix A-08 · Part I: GPUsim) — GPUsim Locality Baseline Fairness: Unsectored 32B/128B vs. Sectored HOTL

**Question:** Why not model GPU caches as unsectored 32B, 64B, or 128B LRU lines under equal-byte or equal-tag normalization—or run individual cache simulations per size—instead of coupled sectored HOTL?

We audited unsectored 32-byte and 128-byte models under both equal-byte and equal-tag normalizations against an exact coupled stack tree. On a 256-byte cache with two shared line tags and eight 32-byte sectors, equal-byte 32-byte modeling grants eight tags and errs by 25.0 points. Equal-tag 32-byte modeling keeps only 64 bytes and self-evicts warps, while flat 128-byte lines ignore sector valid bits and err by 41.7 points. Running 21-to-63 individual cache replays per sweep takes 36 minutes to 2 hours, versus three parallel five-integer HOTL tables at 6 percent one-pass overhead. Coupled sectored HOTL matches the exact Olken tree within 0.44 and 0.41 points in O(1) time per access.

## PDF Page 144 (Appendix A-09 · Part I: GPUsim) — Online Sectored HOTL: Finite-Trace Monotonicity & 64-Bin Exactness

**Question:** Why does classic finite-trace footprint differencing produce non-monotone MRCs on short GPU kernels, and how much quantization error do 64 logarithmic histogram bins introduce?

On short GPU kernels, classic finite-trace footprint differencing divides boundary terms by trace length minus window size. As window size grows, that denominator shrinks toward zero and breaks monotonicity. On the top-left six-access trace, exact LRU stays flat at 50 percent, yet classic differencing jumps from 10 to 100 percent. GPUsim instead inverts footprint into a monotone fill-time threshold over a fixed denominator in O(B) bin steps, giving zero violations across 23,950 launches. On the right, O(1)-per-access clz indexing feeds 64 logarithmic bins storing exact counts and integer reuse-time sums. By Proposition 3, linearity in reuse time evaluates all 63 non-straddling bins with zero quantization error. Only one straddling bin interpolates, keeping drift under 0.05 percentage points inside a 2-kilobyte table.

## PDF Page 145 (Appendix A-10 · Part I: GPUsim) — Theorem 5.5.1 Coupled Path-Max & Theorem 5.5.2 Batch Envelope

**Question:** Why does HRD's independent (128B, 32B) reuse-distance pair fail on sectored GPU L1 caches, and how much stack-order ambiguity can 32-lane warp coalescing create without per-lane stacks?

Two-dimensional HRD records only endpoint line and sector distances, hiding intermediate tag evictions. Follow the five-step capacity-2 trace at top left. Step 1 loads sector A0, and steps 2 and 3 load B0 and C0, evicting tag A. Step 4 fetches sibling A2, placing tag A back at MRU while sector 0 remains invalid. At step 5, HRD sees line distance 0 and predicts a false hit. Thesis Theorem 5.5.1 instead takes the coupled path max and catches the miss, cutting global sector error from nearly 20 points down to 0.41 and 0.44 points. Below, Thesis Theorem 5.5.2 bounds intra-warp lane order permutations inside a coalesced burst. Across 23,950 launches, lane-order spread averages just 0.30 to 0.40 points, avoiding 32 times slower per-lane stacks.

## PDF Page 146 (Appendix A-11 · Part I: GPUsim) — Calibrated Hardware Parameters (SM86 vs. SM120) & Zero-Leakage Audit

**Question:** Which architectural parameters in GPUsim come from public specs versus clock64() microbenchmarks, and how do you guarantee zero test-set leakage across real workloads?

Every parameter in our RTX 3090 Ti and RTX 5090 profiles comes from two transparent sources, never curve fitting. Public specs and NVML locked clocks fix 84 versus 170 SMs, 48 warps per SM, and 6 versus 96 MB L2. Undocumented latencies and cache rules come from 42 standalone scalar clock64 microbenchmarks. These include L1 hit cycles, 256 sector MSHRs, shared-bank wavefronts, and 466 versus 550 cycle unloaded DRAM floors. Those 42 scalar probes have zero overlap with all 625 held-out corpus workloads. Once frozen into JSON, GPUsim evaluates SOL-ExecBench, FlashInfer, CUTLASS, and 154 SimBench probes with zero per-kernel knobs. Across real suites, elapsed IPC error averages 9.20 percent on Ampere and 9.94 percent on Blackwell.

## PDF Page 147 (Appendix A-12 · Part I: GPUsim) — 3-Family Throughput (KIPS), Host RSS & 21.3x Factorization

**Question:** How do simulation speed (KIPS) and memory footprint (RSS) break down across our three parameterized kernel families (BF16 GEMM, RMSNorm, SiLU) and full corpora, and how much of the 21.3x gain is algorithmic vs. Rust?

We isolated algorithmic speedup from language choice at 84-SM parity across three parameterized kernel families: BF16 GEMM, RMSNorm, and SiLU. In subplot (a), GPUsim reaches 256 to 929 KIPS per family and 552.6 KIPS three-family geomean, 21.3 times faster than MICRO'25. In subplot (b), forcing the exact same Rust binary to step every cycle drops throughput to 115.1 KIPS. That controlled split shows flat structs give 4.4x over C++ queues while O(1)-per-stall next-event skipping adds an orthogonal 4.8x. Flat arenas also hold peak host memory at 59.4 megabytes, 10.8 times smaller than MICRO'25 at 641 megabytes. Across all 625 workloads, 12 batch workers finish Ampere and Blackwell corpora in 44.1 and 57.8 seconds, with 1.37 percent heap sync overhead.
