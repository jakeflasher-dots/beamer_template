## PDF Page 148 (Appendix A-13 · Part I: GPUsim) — 12-Mechanism Silicon & NVBit Reconciliation Ablation

**Question:** Which reverse-engineered Ampere / Blackwell hardware mechanisms and NVBit instrumentation fixes reduced naive 20%–100% modeling errors down to <10% silicon accuracy?

Naive textbook cache models miss real silicon counters by 20 to 100 percent by ignoring hardware rules. Decoding uniform-register TMA descriptors and bypassing L1 tags cuts missing TMA byte error from 100 percent to 0.32 percent. Splitting wide shared-memory accesses into 128-byte sub-wavefronts drops Blackwell bank-conflict error from 90.35 percent to 2.18 percent. At L2, full 32-byte sector write-validate with zero read-for-ownership cuts write-stream probe error from 84.21 percent to zero. Modeling 32-bit word-interleaved local spills cuts Ampere local load error from 75.85 percent to 1.80 percent. Streaming eviction-first and 4-bit sector MSHRs lower Blackwell L1 hit error from 44.50 percent to 1.50 percent. Combining all twelve mechanisms with grid-wave tail timing drops Blackwell elapsed IPC error from 20.40 to 9.94 percent mean.

## PDF Page 149 (Appendix A-14 · Part I: GPUsim) — Full Nsight Compute Hardware Counter Validation Catalog

**Question:** Beyond headline IPC and L1 hit rate, how accurately does GPUsim match every hardware Nsight Compute counter across Core, L1, Shared, TMA, and L2, and why are specific cells marked NR or scoped?

Across all twelve counter families, GPUsim stays under 10 percent scoped mean error on both GPUs. Correlations range from 0.94 to 1.00 across core, L1, shared memory, TMA, and L2 counters. Global loads, shared wavefronts, bank conflicts, 0.30 percent TMA read sectors, and L2 misses match Blackwell within 2.18 percent. Comparing scoped launch-for-launch joins against 100 percent unmasked launches confirms there is zero cherry-picking. Including every unmasked launch shifts Blackwell elapsed IPC error by only 0.70 points, to 10.64 percent. Ampere's unmasked shift reflects boost-clock drift on microsecond kernels when clocks are unlocked. Cells marked NR follow NVIDIA's PMU schema: Ampere predates TMA and raw bank counters, while Blackwell deprecates active warps.

## PDF Page 150 (Appendix A-15 · Part I: GPUsim) — Per-Suite Validation Across All 6 Suites (625 Workloads, 23,950 Launches)

**Question:** How does GPUsim's accuracy hold up suite-by-suite across all 6 real suites—SOL-ExecBench (L1, L2, Quant FP8/NVFP4), FlashInfer-Bench, CUTLASS 3.x, and held-out SimBench stress probes?

Evaluating all 625 workloads and 23,950 launches across six suites confirms consistent accuracy across AI operators and stress probes. On Blackwell, the 195 kernels in SOL-ExecBench L1 and L2 reach 9.71 percent mean elapsed IPC error with 6.94 percent median. Quantized FP8 and NVFP4 workloads reach 10.70 percent elapsed IPC error, 8.34 percent active IPC error, and 0.98 percent L1 hit error. The 68 held-out SimBench stress probes achieve 9.39 percent elapsed error on Blackwell and 13.57 percent on Ampere. Only FlashInfer at 14.06 percent and CUTLASS 3.x at 16.37 percent exceed 10 percent mean on Blackwell. Even on CUTLASS 3.x, median elapsed IPC error is 9.64 percent, active median is 9.07 percent, and L1 hit error is zero.

## PDF Page 151 (Appendix A-16 · Part I: GPUsim) — Multi-SM PDES Determinism, 12-Worker Batch & Counterfactual DSE

**Question:** How does GPUsim synchronize all 84–170 SMs intra-kernel over one shared min-heap Q (160–210c L2 lookahead, 0.00% drift), dispatch 23,950 launches across 12 host workers (101.9s), and stay valid on L2 / DRAM sweeps?

GPUsim separates deterministic intra-kernel SM scheduling from parallel launch-level corpus replay. Inside each kernel, 84 to 170 SMs sync over one O(log P) min-heap bounded by 160 and 210 cycle L2 floors. Thread-block barriers resolve locally inside each SM at zero heap cost. Ordering global L2 events by a five-key tuple guarantees 0.00 percent cycle drift at just 1.37 percent sync overhead. Across 23,950 launches, 12 host batch workers cut total runtime to 44.1 and 57.8 seconds, or 101.9 seconds combined. Semantic barrier and mbarrier tracking keeps counterfactual spin-loop drift under 2 percent across L2 and DRAM sweeps. Captured SASS traces only become invalid if a sweep changes warp size or the instruction set itself.

## PDF Page 152 (Appendix A-17 · Part I: GPUsim) — SM Active IPC Dual-Issue Bend & FlashInfer / CUTLASS Audit

**Question:** Why does GPUsim SM Active IPC track 1:1 below 1.0 inst/cyc/SM yet bend downward above 1.0 (~1.36 vs. ~2.16 silicon), and what causes 14.06% and 16.37% errors on FlashInfer and CUTLASS 3.x?

Over 98.6 percent of evaluated workloads run below 1.0 SM active IPC, tracking silicon at 0.979 correlation. Above 1.0 on dense GEMMs, Ampere and Blackwell dual-issue Tensor Core instructions alongside integer address or shared-memory loads. Because exact dual-issue and reuse-cache eviction rules are undocumented, our single-issue ceiling bends toward 1.36 versus 2.16 silicon IPC. That accounts for the 6.70 to 9.36 percent active IPC residual across both architectures. The bottom-left diagram explains the 14.06 percent FlashInfer error and 16.37 percent CUTLASS 3.x error, whose elapsed median stays at 9.64 percent. In warp-specialized kernels, async TMA tile fills steal shared-memory bank cycles from LDSM loads and overlap drain slack.

## PDF Page 153 (Appendix A-18 · Part I: GPUsim) — Pre-RTL DSE Under Static ptxas 23-Bit Stall Hints & ISA Boundaries

**Question:** How can GPUsim explore new ALU, cache, SMEM, and DRAM latencies before RTL exists if the SASS binary's static 23-bit stall counts were compiled by ptxas for existing silicon?

Post-Volta SASS separates fixed arithmetic pipeline delays in the four-bit Stall field from variable memory delays tracked by six B0-to-B5 scoreboards. Consequently, sweeping L1, L2, shared-memory, MSHR, or DRAM latencies and bandwidths works directly on unmodified binaries via dynamic scoreboard wakeups. Shrinking math latency stays hazard-safe, while testing longer math pipes without recompiling adds a lightweight per-register RAW timestamp floor. Only brand-new unbuilt opcodes like Hopper WGMMA or Blackwell tcgen05 require pairing our backend with an early compiler or functional frontend.

## PDF Page 154 (Appendix A-19 · Part I: GPUsim) — Shared-Memory F₂ XOR Bank Swizzling & Async TMA / mbarrier Fidelity

**Question:** How does GPUsim cut Blackwell shared-memory bank-conflict error from 90.35% to 2.18% under CuTe F₂ XOR swizzling, and how are zero-address UTMALDG descriptors and SYNCS.PHASECHK modeled within 0.32%?

Physical GPU shared memory routes 32 four-byte banks at 128 bytes per cycle, splitting wide 256-byte and 512-byte matrix loads into two or four sub-warp phases. Modeling conflicts inside each eight-lane phase captures algebraic GF(2) XOR swizzling with zero padding and cuts Blackwell conflict error from 90.35 to 2.18 percent. For async copies, our NVBit hooks capture both LDGSTS operands and reconstruct 128-bit CUtensorMap descriptors from uniform registers across 16 data types. That reproduces Blackwell UTMALDG sectors within 0.32 percent and holds SYNCS.PHASECHK barriers until every 32-byte sector arrives.

## PDF Page 155 (Appendix A-20 · Part I: GPUsim) — Causal L2 Lookahead (+210c/+160c) Invariants & Trace Failure Boundaries

**Question:** When do cross-SM atomics, L2 eviction races, MEMBAR, dynamic MoE / paged-KV routing, warp scheduling shifts, persistent work-stealing, or 30c cluster DSMEM break GPUsim?

Cross-SM atomics, non-blocking stores, and L2 eviction races inside the 160-to-210-cycle horizon never break causality because SMs never mutate L2 directly. Every shared request enters global min-heap Q at issue time, guaranteeing Cycle 100 stores and atomics execute before Cycle 150 peer loads with 0.00 percent drift. Runtime NVBit capture also records exact indirect addresses for paged KV-caches and dynamic MoE routing, while active bursts step cycle-by-cycle under CGGTY. True trace boundaries arise only on timing-dependent atomic work-stealing queues, unbounded spin locks, or 30-cycle cluster DSMEM requiring a two-tier 30-cycle sub-horizon.

## PDF Page 156 (Appendix A-21 · Part I: GPUsim) — Why HOTL Matches 16/32-Way Hashed Caches & Phase Shifts Within 0.41 pp

**Question:** Given Xiang's stationarity assumption and fully associative stacks, why does Sectored HOTL match 16-way GPU caches and multi-phase fused kernels within 0.41–0.44 pp, how does it relate to .EF, and when does it fail?

Resetting our two-kilobyte HOTL histograms on every launch eliminates cross-kernel phase mixing, while concave footprint averaging bounds intra-kernel multi-phase Jensen drift to 0.41 points. Round-robin 48-warp SPMD tile sweeps likewise prevent isolated single-line self-hit bursts from inflating coupled max-gap thresholds. For 16-way set-associative caches, NVIDIA bitwise XOR set hashing spreads power-of-two strides across sets, matching Smith parameter-free binomial conflict projection closely. At runtime, pure-LRU HOTL sizes intrinsic working sets independently of our policy-faithful dot-EF cache, breaking only on unhashed single-set thrashing.

## PDF Page 157 (Appendix A-22 · Part I: GPUsim) — Forensic Hygiene: Nonzero-Hit SM120 L1, 96 MiB L2 WMAPE & Scoped DRAM

**Question:** Since 73.9% of Blackwell load launches stream with zero L1 hits and an 88.6% flat MRC plateau, are GPUsim's L1 and MRC errors diluted by zeros—and why are dram__sectors_* counters scoped out?

Although 73.9 percent of Blackwell load launches stream via TMA or dot-EF with zero L1 hits, restricting strictly to nonzero-hit launches still yields 1.50 and 1.70 percent L1 error. Similarly, headline 0.44 and 0.41 point MRC errors use the strict 12-size L1 grid up to 256 kilobytes, avoiding flat-tail dilution above 16 kilobytes. At L2, 6.82 percent per-launch error rises to 17.01 percent volume-weighted WMAPE only on massive GEMMs straddling the 96-megabyte eviction cliff. Finally, hardware DRAM sector counters are scoped out because they include OS page-table walks, ECC metadata, and cross-launch dirty flushes invisible to user-space SASS.

## PDF Page 158 (Appendix A-23 · Part I: GPUsim) — Why Barrier Samplers (Photon/STEM) & Akita Event Heaps Still Stall

**Question:** Why not rely on GPU barrier samplers (TBPoint, Photon, STEM) or MGPUSim/Akita's discrete-event 'Smart Ticking,' and is MICRO'25's 20.4% IPC error a fair baseline?

Barrier samplers like Photon and STEM avoid BAR.SYNC deadlocks, but shared L1 MSHRs and L2 contention still require simulating all co-resident warps inside every sampled slice. Worse, modern LLM operators in SOL-ExecBench and FlashInfer execute only one to four outer tiles, leaving 78.5-to-80.7 percent stalls inside each tile that GPUsim skips underneath samplers. Meanwhile, Akita and MGPUSim subscribe over 870 components that re-enqueue single-cycle heap ticks whenever MSHRs hold in-flight misses, capping speed below 90 KIPS. On MICRO 2025, we separate its 13.5-to-17.4 percent published legacy-suite accuracy from its 20.4 percent uncalibrated Blackwell AI error prior to our sectored cache fixes.
