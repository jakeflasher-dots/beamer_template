## PDF Page 170 (Appendix A-35 · Part III: VitaBeta) — Three-Tier Portability Matrix & Pre-Training Source Invariance

**Question:** When sweeping prefetchers, caches, or ROB/issue widths, when must VitaBeta's Stage 1 profiling (3.54h) or neural weights be recomputed, and does training on bfs-10 bias non-graph workloads?

VitaBeta organizes hardware exploration into three portability tiers, and neural weights never need per-workload retraining. In Tier 1, VitaBeta-β uses practical O(L) CPU-only 1D-TV smoothing at 2.78 percent 4x no-prefetch IPC error with zero GPU time. VitaBeta-α reuses frozen weights trained once for 30 minutes on the 10-billion-instruction bfs-10 trace. Across 116 SPEC and GAP traces in Thesis Table 4.6, swapping pre-training sources yields 0.23 points max IPC spread. Z-score normalization removes scale differences across graph and non-graph regimes. In Tier 2, unseen prefetchers reuse the keep-list directly, and projected cache scaling spans 16 KB to 2 MB. Tier 3 core width, ROB size, or branch changes need one Stage 1 pass, breaking even at 2 runs.

## PDF Page 171 (Appendix A-36 · Part III: VitaBeta) — 8-Backbone & CPD Ablation: Neural vs. Convex Stall Recovery

**Question:** Why use a Transformer at all—does VitaBeta work without Transformers/LLMs via CPU-only 1D-TV (VitaBeta-β, 2.78% IPC error), and what does frozen ImputeFormer (VitaBeta-α) add across all 8 backbones?

VitaBeta-β directly answers whether a neural network is required: with zero weights and zero GPUs, practical O(L) 1D-TV achieves 2.78 percent 4x no-prefetch IPC error and 1.38 percent miss error. That proves ordered transition-window pruning alone suffices for fast and accurate simulation. However, piecewise-constant 1D-TV creates small staircases on gradual warmup ramps and oscillatory workloads. On those traces, frozen VitaBeta-α cuts cache-latency error by 16 percent, from 1.92 down to 1.61 percent, and tightens IPC standard deviation from 2.20 to 1.80 percent. Across all eight backbones in Thesis Figure 4.10, O(W·C) router attention beats basis-expansion TEFN and CNN ModernTCN. In Thesis Table 4.7, expected O(L) AR-CPD pairs with TimeMixer at 2.18 percent 2x IPC error versus 2.87 percent for L2-CPD.

## PDF Page 172 (Appendix A-37 · Part III: VitaBeta) — Baseline Fairness: Re-SimPoint, SMARTS & ML Surrogates

**Question:** How does VitaBeta compare against intra-region Re-SimPoint (5.6 / 11.9 / 26.4% IPC error on 500M GAP traces) with or without warmup, and against SMARTS, Constable, and ML cycle surrogates?

Inside a 500-million-instruction SimPoint trace, Re-SimPoint hits a warmup trap whether warmup stays short or is lengthened. With 50,000-instruction warmup across 50 1M cuts at 10x on 20 GAP traces, cold LLC state drives Re-SimPoint error from 5.6 to 26.4 percent. Adding 30 million warmup instructions across 50 cuts totals 1.5 billion instructions—three times larger than the slice—collapsing speedup. VitaBeta avoids this trap by concatenating ordered windows into one stream with live warmup. That reaches 4.2 to 9.6 percent GAP error at up to 9.87x intra-region speedup. Meanwhile, SimPoint and LoopPoint select outer regions and stack multiplicatively with VitaBeta. SMARTS requires live checkpoints unavailable in fixed traces, Constable stalls below 1.08x, and SimNet needs 30-plus GPU hours per core.

## PDF Page 173 (Appendix A-38 · Part III: VitaBeta) — Single-Core 126-Trace Accuracy Matrix (504 Runs Across 4 Configs)

**Question:** How do VitaBeta's errors distribute across quartiles (Q1 / Median / Q3), all 4 prefetcher configurations (504 runs/budget), and all 4 benchmark suites including branch and TLB metrics?

Across all 126 BERTI traces in subplot (a), per-trace IPC error stays tightly bounded without hiding outliers behind a mean. Median IPC error stays at 1.30, 2.14, and 2.51 percent across 2x, 4x, and 10x pruning. Third quartiles stay at 2.75, 4.27, and 5.13 percent. Across all 504 runs per budget in Thesis Table 4.5, replay speedup scales smoothly to 1.95x, 3.90x, and 9.23x. Consolidated 504-run mean IPC error stays at 3.46, 4.32, and 5.47 percent, with cache-miss error under 4.1 percent. Because kept windows stay contiguous, Hashed Perceptron branch error stays between 0.12 and 0.49 percent. SPEC and GAP DTLB error stays within 3.7 percent, while sparse Server TLB studies cap pruning at 4x.

## PDF Page 174 (Appendix A-39 · Part III: VitaBeta) — Unseen Hardware Prefetcher DSE (SPP, Bingo, BERTI) & Boundary Behavior

**Question:** Can one no-prefetch keep-list accurately rank unseen prefetchers (SPP, Bingo, BERTI) up to 10x pruning without re-profiling, and why does coverage error stay <=0.66% mean while accuracy drifts 5.80% at 10x?

Yes, one no-prefetch keep-list ranks all three unseen prefetchers with exact 1.00 rank correlation up to 10x with zero re-profiling. Ground-truth speedups rank L2C SPP at 34.5 percent ahead of L2C Bingo at 27.8 percent and L1D BERTI at 20.3 percent. Worst-case pairwise pruning shift is 0.65 percentage points, giving a 10.3x safety margin under the 6.70-point gap. Thesis Table 4.4 shows coverage error stays within 0.66 percent while accuracy error reaches 5.80 percent at 10x. Kept transition windows preserve miss-heavy working-set shifts, protecting useful prefetch coverage across budgets. Late-window prefetches issued right before a boundary cut lose their skipped demand load across the boundary, shifting issued accuracy without disturbing IPC ranking.

## PDF Page 175 (Appendix A-40 · Part III: VitaBeta) — Why Stage 1 Needs OoO ROB Anchors & 64B Window Concatenation

**Question:** Since Stage 1 already computes 64B stack reuse distance (RD), why spend 3.54h on an out-of-order ROB pass instead of segmenting functional RD directly—and why doesn't concatenating 64B windows corrupt x86 decode, branches, or LLC state?

Pure functional reuse distance tracks single-level LRU recency, missing four out-of-order effects in the top-left table. It treats 16 parallel misses the same as 16 serial pointer-chasing stalls in mcf or bfs. On 602.gcc, L1D miss swings up to 8.5 percent hit L2 and hide inside the ROB, causing zero false cuts. Functional RD is also blind to branch squashes, L1I misses, and DDR5 bank stalls. Stage 1 ROB commit batch anchors hold median boundary accuracy at 96.8 percent at 2x and 95.4 percent at 4x. For concatenation at top right, ChampSim seeks across pre-decoded 64-byte records, giving zero decode crashes and under 0.5 percent branch error. Only cyclic arrays larger than the 2-megabyte LLC rotate tags across skipped loops, keeping worst-case tail error below 17.5 percent.

## PDF Page 176 (Appendix A-41 · Part III: VitaBeta) — 4-Core Full-System gem5 (SkyLakeCPU + Ruby MESI) on NPB-A

**Question:** How does VitaBeta reach 23.91x speedup (5.55x over LoopPoint) in 4-core full-system gem5 without breaking OS threads or Ruby MESI coherence, and why is LU miss error 37.5% while IPC error is 9.0%?

In 4-core full-system gem5 booting Ubuntu via KVM, VitaBeta never deletes instructions from live OS threads. Synchronized PcCountTracker micro-checkpoints switch all four cores into SkyLakeCPU timing with shared 2-megabyte Ruby MESI warmup. Stacking intra-region pruning onto LoopPoint's 4.31x region selection reaches 23.91x whole-program geomean speedup. That is 5.55x faster than LoopPoint alone, and 11.0x excluding compute-bound EP and FT. Unweighted seven-app geomean error is 9.93 percent on IPC and 8.96 percent on cache misses, while 18-region multiplicity-weighted error is 9.57 percent on IPC and 16.3 percent on misses. LU reaches 37.5 percent miss error because per-thread IPC anchors miss cross-core wavefront invalidations, yet out-of-order ROB overlap holds LU IPC error to 9.0 percent.

## PDF Page 177 (Appendix A-42 · Part III: VitaBeta) — Cluster Wall-Clock Amortization (Thesis Eq. 4.10) & Operational Boundaries

**Question:** Counting cluster preparation (~10.75h) and per-trace Stage 1–PELT cost (4.42h), how much wall-clock time does VitaBeta 10x save on a 64-worker 504-run campaign, and what are its scope boundaries?

Across 504 ChampSim runs on a 64-worker cluster in Thesis Eq. 4.10, unpruned 1x simulation takes 78.69 wall-clock hours, or 3.3 days. Under VitaBeta 10x, 10.75 hours of cluster preparation plus 8.53 hours of 504-run replay finishes in 19.28 hours. That delivers 4.08x net speedup and saves 59.4 cluster hours. Per trace, CPU-only VitaBeta-β totals 4.96 hours at design 1 and 5.50 hours at design 2, a 1.82x speedup reaching 6.56x by 20 runs. Four operational scope rules guide deployment in the bottom-right table. First, cap sparse Server TLB studies below 0.05 MPKI at 4x pruning. Second, for sub-tile L1D regimes projected at 8.55 percent error for 16 KB, re-profile Stage 1 below 48 KB, and third, add Ruby invalidation anchors for LU.

## PDF Page 178 (Appendix A-43 · Part III: VitaBeta) — ChampSim 64B fseek Concatenation Safety & >2 MB Streaming Tail

**Question:** Jumping 500,000 instructions via fseek teleports the PC, severs register chains, and leaves stale BTB, Perceptron, MSHR, and prefetcher state—why doesn't ChampSim deadlock, and when DOES concatenation fail?

ChampSim trace mode never executes instruction semantics or computes virtual addresses from register values; each 64-byte record already stores resolved addresses and register IDs. When fseek jumps across a dropped loop, physical register IDs simply drive scoreboarding and drain cleanly within one 512-entry reorder-buffer flush. Because merged kept windows span 71,000 to 24 million instructions and enforce a 256-instruction floor, boundary transients amortize below half a percent branch error. The real failure boundary is cyclic streaming arrays larger than the 2-megabyte L2 in bwaves, GemsFDTD, roms, and mcf, which reaches 17.5 percent tail error.

## PDF Page 179 (Appendix A-44 · Part III: VitaBeta) — Neural vs. 0-GPU Condat 1D-TV, Zero-Shot Physics & 10x JVM TLB Outlier

**Question:** Why use ImputeFormer (3.70%) if 20 lines of 0-GPU Condat 1D-TV gets 2.78% at 4x—and how can one bfs-10 graph trace transfer zero-shot while Server 10x TLB error hits 30–40%?

At 4x no-prefetch pruning, CPU-only Condat 1D-TV reaches 2.78 percent error because it denoises each trace's exact Stage 1 commit rates directly in-domain. Frozen ImputeFormer pays a 0.75-point zero-shot gap versus 2.95 percent in-domain training, yet cuts memory-latency error to 1.61 percent and standard deviation to 1.80 percent. In the eight-backbone shootout, local convolutions blur step cliffs past 4.55 percent miss error, while 12-feature normalization holds single-trace transfer within 0.23 points. Finally, 10x Server TLB error hits 30 to 40 percent under garbage-collection page walks, though 99 percent STLB hits cap IPC error at 4.0 percent.

## PDF Page 180 (Appendix A-45 · Part III: VitaBeta) — Empirical vs. Analytical Cache Scope & Core-Width Re-Anchoring Contract

**Question:** You anchored ROB rates on one 512-ROB, 48 KB L1D core and used analytical power-law formulas for 16–128 KB L1D—does one pruned trace actually transfer across ROB depth, issue width, or tile cliffs?

We separate empirically measured runs, analytical cache projections, and un-claimed core transfers with complete transparency. All 504 ChampSim runs measure the 48-kilobyte L1D and 512-kilobyte L2 across four prefetchers, while 16-to-128-kilobyte curves are anchored power-law projections. We also flag the discrete tile-eviction cliff when shrinking L1D from 48 to 16 kilobytes, where error jumps from 4.85 to 8.55 percent. Keep-lists do not transfer blind across reorder-buffer depth or issue width; changing core width requires one 3.54-hour Stage 1 pass with zero neural retraining.

## PDF Page 181 (Appendix A-46 · Part III: VitaBeta) — Why Not Fewer LoopPoint Clusters (k=4)? 4-Core gem5 Bias & Coherence

**Question:** On 4-core gem5, VitaBeta raises LoopPoint IPC error from 4.2% to 9.9% and hits 16.3% weighted miss error (37.5% on LU)—why not just cut LoopPoint from 18 to 4 clusters, and why did unweighted miss error drop 13.3% to 9.0%?

Cutting LoopPoint from 18 active clusters down to 4 pushes k-means far below its Bayesian Information Criterion knee and deletes entire macroscopic program phases. Instead, VitaBeta keeps all 18 LoopPoint regions and exact cluster weights while compressing redundant steady loops inside each 400-million-instruction slice by 5.55 times. OpenMP spin loops in libgomp and pthread libraries are masked via process memory maps, while synchronized PC-count markers warm Ruby MESI caches before measurement. Four-core unweighted miss error drops from 13.3 to 9.0 percent by opposite-sign bias cancellation, whereas weighted miss error hits 16.3 percent from LU wavefront invalidations.

## PDF Page 182 (Appendix A-47 · Part III: VitaBeta) — Why Unweighted N_kept/C_kept Is Unbiased, Floor Clamping & <1 pp Margins

**Question:** If VitaBeta keeps phase transitions and drops 80–90% of steady loops without instruction weights, why doesn't N_kept/C_kept systematically underestimate IPC—and can 10x pruning resolve sub-1% prefetcher deltas?

VitaBeta avoids systematic low-IPC bias because Stage 4 places symmetric windows straddling both sides of every step cliff and expands them until filling budget B. At typical dial values near 280, kept windows capture tens of thousands of steady-state instructions alongside transitions in matching proportions. When hyper-phasic traces exceed budget even at lambda zero, Algorithm 4.1 clamps at the 256-instruction floor, giving 9.23x realized speedup instead of 10x. For sub-one-percent prefetcher threshold tuning, we recommend 2x or 4x pruning at 0.32 to 0.62 percent error rather than 10x screening.

## PDF Page 183 (Appendix A-48 · Part I: GPUsim) — L2 Floor (210c / 160c) vs. Dynamic Workload Latency

**Question:** Are L2 hit latencies (210c on RTX 3090 Ti and 160c on RTX 5090) fixed constants across all workloads, and why does abstracting per-flit NUCA crossbar jitter keep <10% IPC Mean APE?

No, effective L2 and DRAM arrival times vary dynamically across workloads inside our global event heap. The 210-cycle Ampere and 160-cycle Blackwell numbers are physical lower-bound floors under locked clocks, ensuring zero causal rollbacks. In Equation 5.3, each request completes at the maximum of that unloaded floor, in-flight MSHR merge readiness, and FIFO bandwidth readiness. Consequently, hit and miss arrivals stretch from 160 or 210 cycles past 800 cycles under MSHR merges, serialized atomics, and GDDR saturation. Abstracting per-flit crossbar hop jitter keeps mean IPC error below 10 percent because XOR slice hashing and multi-sector barriers average local and remote hops. That deliberate abstraction unlocks our 160-to-210-cycle lookahead window and delivers over 20x simulation speedup at 1.37 percent synchronization cost.

## PDF Page 184 (Appendix A-49 · Part I: GPUsim) — Silicon NCU Ground Truth vs. Exact Sectored Stack Tree

**Question:** On Slide 30 (44.5% to 1.5% L1 error), do we validate against real silicon Nsight Compute (NCU) hardware counters or only against an exact software LRU cache model?

The 44.5-to-1.5-percent Global L1 Lookup-Hit error on Slide 30 is validated directly against held-out RTX 5090 silicon Nsight Compute counters. Across 339 workloads and 11,558 launches, Global L1 Miss error drops to 0.19 percent and Unified L1 Hit-Rate error drops to 1.70 percent. Physical silicon has a fixed 128-kilobyte L1 macro, so Nsight Compute cannot sweep unbuilt cache capacities during pre-RTL exploration. Therefore, our second ground truth evaluates 12 cache sizes from 128 bytes to 256 kilobytes against the exact sectored Mattson stack tree. Coupled sectored HRD-HOTL achieves 0.41 percentage-point error on Blackwell, 44.3 times lower than 18.17 points under tick-gap HOTL. At the physical 128-kilobyte point, both ground truths agree cleanly, combining 0.41-point curve fidelity with 1.5-to-1.7-percent silicon NCU error.
