## PDF Page 159 (Appendix A-24 · Part II: Tab-RD) — Complete SPEC CPU2017 L1 Miss-Ratio Matrices (Thesis Tables 3.5 & 3.6)

**Question:** What are the exact numerical L1 miss ratios across all 8 cache sizes and all 12 SPEC CPU2017 workloads—including Tab-Base and Tab-IC omitted from the main slide charts?

Thesis Table 3.5 on the left reports exact L1 miss ratios across all eight cache capacities for every evaluated synthesizer. Across the active 128-byte to 2-kilobyte knee, Tab-Base incurs 0.355 mean absolute error and Tab-IC incurs 0.237. Both fail because single-digit address errors continually evict warm cache lines. Adding our 64-slot reuse stack cuts active-knee error down to 0.020 MAE. That is 6.2 times lower than HRD at 0.123 and 6.8 times lower than STM at 0.136. At 4 kilobytes, Tab-RD converges cleanly to 0.000, whereas Tab-IC and HRD leak a 0.001 trickle into L2. In Thesis Table 3.6 on the right, Tab-RD beats HRD on nine of twelve SPEC CPU2017 benchmarks. Excluding deepsjeng, Tab-RD achieves the lowest eleven-workload error at 0.142 versus 0.177 for HRD and 0.194 for STM.

## PDF Page 160 (Appendix A-25 · Part II: Tab-RD) — DDR3 Read-Latency & 256 KB Local L2 Matrices (Thesis Tables 3.3, 3.4, 3.7, 3.8)

**Question:** Why does Tab-IC look close in 8-size latency geomean (12.38 vs. 11.93 μs), why does HRD get 4.2% workload latency error despite 0.123 vs. 0.020 L1 miss MAE, and what happens per benchmark?

Thesis Figure 3.2b shows that Tab-IC's 12.38-microsecond geomean versus 11.93 microseconds is an opposite-sign cancellation artifact. Up to 2 kilobytes, stretched instruction-count gaps drain MSHR and DDR3 queues, causing a minus 22.8 percent latency underprediction. Above 4 kilobytes, false misses cause a plus 69 percent overprediction that cancels out in the geomean. By contrast, Tab-RD achieves the lowest 128-byte to 2-kilobyte read-latency MAE at 2.72 microseconds, and 1.37 microseconds up to 1 KB. Tab-RD also holds 4-kilobyte local L2 filtering error to 4.9 percent versus 96.7 percent for HRD. HRD's extra L1 misses hit in 20-cycle L2 SRAM, hiding its 0.123 L1 MAE behind a 4.2 percent latency error. Meanwhile, Tab-RD beats STM on seven of twelve workloads and avoids STM's 7.20-microsecond collapse on deepsjeng.

## PDF Page 161 (Appendix A-26 · Part II: Tab-RD) — Why 631.deepsjeng_s Fails (0.879 vs. 0.063) & Scaling to 2 MB Caches

**Question:** Why did Tab-RD mispredict 631.deepsjeng_s where 100% of reuses occur at RD_0 = 0, and how do we scale beyond the RD <= 64 (4 KB) cap to 32 KB–2 MB multi-level caches?

In deepsjeng, a 10-billion-instruction skip lands inside a four-byte board-initialization write sweep where 15 of 16 accesses hit. Operation, one-digit size, and PC stay fixed, while eleven sweeping decimal address digits shift out of distribution. Conditioning RD after sweeping address digits corrupts reuse-distance prediction and triggers 88 percent false Path-0 cold writes, lifting L1 miss ratio to 0.879. Reordering columns to predict reuse distance before address eliminates this exposure bias and trims Path-1 rows by 47 percent. In Thesis Table 3.9, depth 64 captures 94.7 percent of finite reuses, up from 28.9 percent at zero intervening blocks. Scaling to 2-megabyte caches pairs exact near distances 1 to 64 with 15 log-far bins and an O(log M)-per-access Fenwick tree.

## PDF Page 162 (Appendix A-27 · Part II: Tab-RD) — Uncore Hardware Parameter Sweep Validity Matrix (Single 1M Trace)

**Question:** Once an external vendor receives one 1M-request Tab-RD trace across the privacy boundary, which microarchitectural knobs in gem5 can they validly sweep, which degrade, and which break?

Once an external vendor receives one 1-million-request Tab-RD trace, gem5 sweeps divide into three clear validity tiers. In the supported tier, architects validly sweep 64-byte L1 caches up to 4 kilobytes, 2-to-8-way associativity, and DDR3 queues. Active latency MAE stays at 1.37 to 2.72 microseconds, and LRU, PLRU, and FIFO replay at 4.9 percent L2 error. Accuracy degrades above 4 KB with 18.1 percent L2 error, on SRRIP scans past 64 blocks, and under uniform ΔIC=1 pacing on sparse loops. Extending the Fenwick stack horizon and adding log arrival gaps directly upgrades those three degraded cases. Sweeping 32-byte or 128-byte lines or spatial prefetchers like SPP, Bingo, and BERTI is unsupported. Those sweeps require Part I sectored locality or Part III VitaBeta traces.

## PDF Page 163 (Appendix A-28 · Part II: Tab-RD) — Formal Privacy Threat Model & Keyed 4 KB Page Permutation

**Question:** Since default GPT-2 lacks formal differential privacy and Path 0 (5.3%) emits sampled training addresses, why not just hash a raw 10M trace, and how do we guarantee zero address leakage?

Deterministically hashing blocks in a raw 10-million-request trace fails IP review because it forms a one-to-one block graph. That leaks exact loop trip counts and phase lengths while keeping replay 10 times slower. Default Tab-RD resamples execution into a 1-million-request trace audited by a 5 percent closest-record critic. However, its 5.3 percent Path-0 tail can still emit memorized virtual page prefixes. Applying a secret keyed 4-kilobyte page permutation after stack reconstruction and stripping the PC column gives zero address leakage. Because each 4-kilobyte page holds 64 aligned 64-byte blocks, permuting pages while keeping the 12-bit offset preserves block boundaries. Every reuse distance stays mathematically identical, giving 0.000 miss-ratio distortion while erasing virtual layout. When weight-level privacy is also needed, DP-SGD clipping layers cleanly onto training.

## PDF Page 164 (Appendix A-29 · Part II: Tab-RD) — Synthesis Runtime (Thesis Table 3.2), Neuro-Symbolic Role & A100 Economics

**Question:** Why spend 2h 43m 42s on an A100 GPU when HRD takes 54.6s on CPU, and if the Mattson stack overwrites 94.7% of addresses, what is GPT-2 learning that hex/Block_ID or HRD/STM cannot?

In Thesis Table 3.2, replacing instruction counts with two-digit reuse distances trims scalar rows from 27 to 21 tokens. That cuts causal attention pairs by 39 percent and finishes synthesis in 2 hours and 43 minutes on an A100. Although the stack overwrites 94.7 percent of addresses, it only resolves block identity after GPT-2 predicts the stack depth. Encoding one row per BOS-to-EOS sequence, our 82-million-parameter model learns joint intra-row RD conditioned on operation, address, size, and PC. That lowers active L1 error 6.2 to 6.8 times below HRD and STM, while hexadecimal or block IDs still fail on single-digit slips. Across an IP boundary, external vendors pay zero GPU time and get 10x faster gem5 sweeps at run 1. In-house, Tab-RD breaks even at 60 to 100 runs, whereas VitaBeta breaks even at 2 runs.

## PDF Page 165 (Appendix A-30 · Part II: Tab-RD) — Why Sweep 128B–16KB L1D, 10x Warmup Physics & 4 KB L2 Ratio

**Question:** Nobody builds a 128B or 1KB L1D! Did you shrink L1D just because a 10M trace fits in 4 KB (0.000 miss at 8–16 KB), does 10x compression distort L2 warmup, and isn't HRD's 96.7% 4 KB L2 error a small-denominator artifact?

Sweeping 128 bytes to 16 kilobytes scales cache capacity relative to a 10-million-request window whose active working set spans roughly 64 cache lines. At 8 to 16 kilobytes, every method including broken Tab-Base hits 0.000 miss ratio because the entire working set fits inside L1. Shrinking L1 across 2 to 32 lines exposes true capacity evictions with under 0.01 percent warmup overhead across one million requests. Meanwhile, HRD's 96.7 percent local L2 error at 4 kilobytes is candidly a small-denominator ratio effect noted in Thesis Section 3.4.3. HRD leaks a 0.001 recurring L1 miss trickle that hits in 20-cycle L2 SRAM at 2.41 microseconds, whereas Tab-RD holds L2 ratio to 0.949.

## PDF Page 166 (Appendix A-31 · Part II: Tab-RD) — Memorization Audit: On-Premise Weights, Q_δ DCR Critic, pagemap & (ε,δ)-DP

**Question:** Training a 6-layer GPT-2 (REaLTabFormer) for 2h 43m on one 10M trace has zero (ε,δ)-DP guarantee—cannot membership inference or prefix prompting extract raw PCs, pagemap physical frames, and Path-0 seed addresses?

Our threat model strictly separates on-premise training assets from the synthetic packet stream crossing the corporate IP boundary. Neither the binary, the 10-million-row Pin trace, nor the 6-layer GPT-2 weights ever leave the client site, blocking weight-extraction and prompt attacks. During training, REaLTabFormer applies 10 percent RMASK token regularization and a 5 percent Manhattan closest-record bootstrap critic that halts memorized epochs. Before export, stripping the PC column—which unprefetched gem5 PacketTraceGen never reads—and applying a keyed 4-kilobyte page permutation eliminates physical-frame leakage with 0.000 MRC distortion. Formal epsilon-delta differential privacy via DP-SGD is needed only when releasing model weights or bounding aggregate workload-curve side channels.

## PDF Page 167 (Appendix A-32 · Part II: Tab-RD) — Why Causal GPT-2 + Symbolic RD Over HRD, GAN/Diffusion & xVal/FoNE

**Question:** Why spend 2h 43m on GPT-2 over 55s HRD, STM, Mocktails, tabular GAN/diffusion, or continuous/Fourier number embeddings (xVal, NTL, FoNE)—and how does Tab-RD track reuse across i.i.d. [BOS..EOS] rows?

Analytical cloners decouple trace attributes: HRD splits reads from writes and hardcodes 4-byte packets for 0.123 L1 MAE, while STM collapses to 7.20 microseconds on deepsjeng. Pure neural generators also fail without symbolic reuse distance across both continuous and discrete number encodings. Tabular GANs, VAEs, and xVal continuous MSE heads blur 64-byte block boundaries, with xVal recovering only 6 percent exact 3-digit lookups. Distance-weighted NTL losses collapse multi-digit accuracy to 5.3 percent, and Fourier FoNE embeddings still memorize non-relocatable addresses. In Tab-RD, 21-token causal GPT-2 models joint intra-row context while the persistent 64-slot stack threads exact cross-row block identity at zero vendor GPU cost.

## PDF Page 168 (Appendix A-33 · Part II: Tab-RD) — 2-Way Set Conflicts, Dirty Write-Backs (ReadExReq) & DDR3-1600 FR-FCFS

**Question:** Mattson's stack is strictly fully-associative and read/write-agnostic—how does Tab-RD survive 2-way set-conflict misses, write-allocate dirty evictions (WriteQueue), and DDR3-1600 open-row hits, and why is read latency 32.46 μs?

Although Mattson's stack is fully associative, gem5 validates Tab-RD directly on a 2-way set-associative L1D and 8-way 256-kilobyte L2. Replaying exact 64-byte block sequences on 94.7 percent of reuses preserves set-index collision statistics across 1 to 128 sets at 0.020 MAE. Coupling Op, Size, and PC on one unified read-write stack also preserves dirty-line coalescing across 4 MSHRs and 8 writeback buffers, unlike STM's coin-flip writes. Open-loop PacketTraceGen reports 32.46 microseconds because misses queue across 32-entry read and 64-entry write buffers without ROB stall backpressure. When Path-0 scatters cold writes on deepsjeng or drops page locality above 4 kilobytes, ReadExReq fills and DDR3 row conflicts raise latency to 38.28 and 4.80 microseconds.

## PDF Page 169 (Appendix A-34 · Part II: Tab-RD) — Per-App Residual Audit: Path-0 Accidental Hits, gcc/Stencils & 1-vs-0-Based RD

**Question:** Why did Tab-RD under-predict L1 misses on perlbench_s (0.331 vs. 0.383) and imagick_s (0.116 vs. 0.198), why is suite MAE 0.020 vs. 0.142 per-app, and doesn't 1-based RD_1 <= 64 vs. RD_0 <= 64 skew 94.7%?

Tab-RD slightly under-predicts L1 misses on perlbench at 0.331 versus 0.383 and imagick at 0.116 versus 0.198 due to unrejected Path-0 stack collisions. When Path 0 emits a sampled block that happens to sit inside the 64-slot stack, it creates an accidental hit, which rejection-sampling outside S_t eliminates. On gcc, thousands of compiler PCs inflate cold transitions under 10x compression, while 3D stencils have only 2 to 5 percent immediate reuses yet Tab-RD wins 3 of 4. Sign cancellation across benchmarks also explains why suite-curve MAE is 0.020 while unsigned 11-workload MAE is 0.142. Finally, 1-based depth 64 equals 0-based RD_0 at most 63, shifting Table 3.9's 94.7 percent coverage by under 0.2 percentage points.
