# Part III Technical Defense Q&A (`VitaBeta` — Chapter 4, Pages 69–99 & Cross-Chapter Synthesis)

> **Scope & Design:** Complete, self-explanatory visual audit tables and natural `60–120s` (`~185–215` words, `3` spoken paragraphs) stage defense responses covering all `15` substantive committee examination topics on **Part III: Out-of-Order CPU & Prefetcher Trace Acceleration (`VitaBeta`, Submitted to ACM TACO)** across `Slides 68–99 / 101` (`PDF Pages 69–100`).

---

## VitaBeta Q1: Three-Tier Hardware Portability Matrix (`Page 69`)

**Committee Question:** Chapter 4 frames `VitaBeta` as hardware-independent locality pruning, yet Stage 1 logs ROB retirement-window IPC anchors $r_k$ on one fixed 4 GHz, 6-wide, 512-entry ROB core (`ChampSim` + `Ramulator 2.0`). Which components of `VitaBeta` genuinely transfer across hardware, and where does a core-pipeline change require re-anchoring?

| Portability Tier | What Stays Frozen / Reused | Empirical Transfer Scope & Error | Hard Boundary / Re-Profiling Cost |
| :--- | :--- | :--- | :--- |
| **1. Neural Weights (`ImputeFormer`)** | Single `bfs-10` checkpoint frozen; zero gradient updates (`0.50h` GPU inference) | Transfers across all `126` `SPEC06/17`, `GAP` & `Server` slices (`3.22%–3.46%` `2x` IPC spread across 3 pre-train traces, `Table 4.6`) | Relies on dimensionless `64B` stack `RD`, stride, hashed `PC` + within-trace $z$-scoring (`Eq. 4.1`) |
| **2a. Keep-List $\mathcal{M}^\star$ (Prefetchers)** | Single no-prefetch keep-list $T'$ replayed on unmodified `ChampSim` | Transfers zero-shot to unseen `BERTI`, `Bingo` & `SPP`; preserves exact `SPP > Bingo > BERTI` ($\tau = 1.00$, `1.06%` mean `10x` $\Delta\mathrm{IPC}$ err, `Table 4.4`) | Assumes speculative prefetches do not create hidden off-core `DDR5` bank cliffs invisible to demand `RD` |
| **2b. Keep-List $\mathcal{M}^\star$ (Cache Sizes)** | Same no-prefetch keep-list $T'$ without re-pruning | `48 KB` L1D / `512 KB` L2 directly measured (`3.46%–5.47%` IPC); `16 KB–2 MB` ensemble power-law projection bounded `< 8.6%` (`Fig. 4.11`) | Breaks across discrete software-tile cliffs (shrinking L1D below a `48 KB` loop tile to `16 KB` hits `8.55%` err) |
| **3. Core / ROB Width Sweeps** | Frozen `bfs-10` neural weights (or `0h` GPU `1D-TV` smoother) reused | **Not** keep-list-invariant to `ROB` depth (`128` vs. `512`), dispatch/retire width (`4`- vs. `8`-wide), `SMT`, or `ISA` (`§4.5.2`) | Requires `1` fast no-prefetch Stage 1 anchor pass (`3.54h`) per core width; amortizes across $N \ge 2$ uncore configs |
| **4. Multi-Core FS `gem5`** | Frozen `bfs-10` weights + `AR(1)-PELT`; `<PC, Δinst>` markers | Transfers to 4-core x86-64 `SkyLakeCPU` + `Ruby MESI` (`NPB-A`: `23.9x` speedup, `9.9%` unweighted / `9.6%` weighted IPC err) | Per-thread `IPC` anchor misses cross-core `MESI` `RFO` invalidations (`16.3%` weighted miss err; `LU` `37.5%`) |

**Key Visual Takeaway:** `VitaBeta` separates weight portability (universal across suites/ISAs) from keep-list portability (valid across unseen prefetchers and uncore sweeps, re-anchored across core/ROB widths).

**Verbal Defense Response (`60–120s`):**

Chapter 4 separates hardware portability into three distinct levels rather than claiming universal invariance across every processor structure. At the neural-model level, `ImputeFormer` weights pre-trained once on a single `GAP` `bfs-10` graph trace remain completely frozen across all 126 `SPEC06`, `SPEC17`, `GAP`, and cloud `Server` regions without gradient updates. Cross-benchmark transfer succeeds because eleven of our twelve input features capture dimensionless program locality—logarithmic 64-byte Mattson stack reuse distance, address stride, opcode class, and hashed program counters—while Stage 1 standardizes ROB retirement-window throughput $r_k$ via within-trace $z$-scoring. Swapping the pre-training trace among `astar`, `bfs-10`, and `gcc` shifts two-fold geomean IPC error by less than 0.24 percentage points.

At the pruned-trace level, a single keep-list $\mathcal{M}^\star$ generated with all prefetchers disabled transfers directly across unseen uncore memory hierarchies. Replaying that identical pruned trace across `BERTI`, `Bingo`, and `SPP` preserves the exact `SPP` over `Bingo` over `BERTI` suite ranking through ten-fold compression with 1.06 percent mean speedup error, and keeps ensemble cache-capacity projections within 8.6 percent down to 16 kilobytes.

At the core-pipeline level, Section 4.5.2 states a firm boundary: keep-lists are not invariant to ROB depth, commit width, or SMT changes, which require one 3.54-hour no-prefetch anchor pass per core width while reusing the frozen neural weights.

---

## VitaBeta Q2: ML Throughput Surrogates vs. Trace Pruning & Break-Even (`Page 70`)

**Committee Question:** Recent ML surrogates like `Concorde` (ASPLOS '25) already accept ROB and cache parameters to predict CPI across unseen cache sizes, while `VitaBeta` still pays a 3.54-hour Stage 1 simulation pass per unseen region. How is `VitaBeta` positioned fairly against parameterized ML surrogates, and what does "Zero Training" actually cost?

| Paradigm / Tool | Unseen Hardware C++ State Machines? | Telemetry & Fidelity Scope | Upfront Cost & Amortization Break-Even |
| :--- | :--- | :--- | :--- |
| **Block Models (`Ithemal`, `GRANITE`)** | No — assumes ideal `L1` cache hits | Basic-block throughput only; blind to cache misses, `MSHR`s, `TLB` walks & `DDR5` | Offline training once; fails on memory-stalled workloads (`LLC MPKI > 1.0`) |
| **Fixed-uArch ML (`SimNet`)** | No — weights locked to one microarchitecture | Instruction latency prediction on trained config; zero uncore transfer | Multi-thousand-CPU-hour ground-truth sim + GPU re-training per uArch change |
| **Parameterized CPI ML (`Concorde`, `Tao`)** | Scalar knobs (`ROB`, cache size) only; **cannot** test new C++ prefetcher logic | Outputs scalar `CPI` only; emits zero `MSHR`, `TLB`, or prefetcher coverage/accuracy counters | Multi-thousand-core-hour multi-config training campaign; fast scalar `CPI` inference thereafter |
| **`VitaBeta` (Neural `ImputeFormer`)** | **Yes** — replays compact `64B` trace on **unmodified** C++ simulator | Full cycle-level `IPC`, cache miss/latency, `TLB` & prefetcher coverage (`3.46%–5.47%` IPC err) | **Zero weight updates**; `3.54h` Stage 1 + `1.38h` Stage 2–4 = `4.92h` (**$n_{\mathrm{break}} = 2$**, `Eq. 4.10`) |
| **`VitaBeta` (`CPU-Only` `1D-TV`)** | **Yes** — identical `64B` binary trace output for unmodified simulator | Full simulator telemetry (`2.78%` `4x` no-prefetch IPC err, `0.00h` GPU) | `3.54h` Stage 1 + `0.88h` CPU = `4.42h` (`4.96h` vs. `5.00h` at `10x` $N=1$; net speedup at $N \ge 2$) |

**Key Visual Takeaway:** Parameterized surrogates (`Concorde`) predict scalar CPI across pre-encoded knobs; `VitaBeta` compresses input traces so unmodified C++ simulators execute brand-new prefetcher RTL/C++ logic ($n_{\mathrm{break}} = 2$).

**Verbal Defense Response (`60–120s`):**

`Concorde` and `VitaBeta` address complementary stages of pre-RTL exploration rather than competing on the same modeling task. Static block models like `Ithemal` assume ideal L1 cache hits, and `SimNet` locks weights to one fixed pipeline. Recent parameterized surrogates such as `Tao` and `Concorde` do accept scalar architectural knobs—including ROB size and cache capacity—as analytical CDF inputs after multi-thousand-core-hour training campaigns. Even so, a scalar CPI regressor cannot test a newly written C++ hardware state machine, such as arbitrating `SPP` path-confidence tables against `Bingo` 2-kilobyte spatial bitmaps under `Ramulator 2.0` DDR5 bank contention, because no feature representation exists for an unbuilt prefetcher algorithm prior to ground-truth simulation.

`VitaBeta` instead compresses the input stream into native 64-byte `ChampSim` records so the unmodified cycle-level C++ simulator executes the new hardware logic directly, emitting full telemetry for IPC, MSHR fill latency, TLB page walks, and prefetcher coverage and accuracy.

Candidly, "Zero Training" on Slide 69 denotes zero neural weight updates—eliminating 36.88 GPU hours of per-trace training—not zero profiling cost. Every unseen 500-million-instruction slice requires one 3.54-hour no-prefetch Stage 1 pass plus 1.38 hours of inference and segmentation (`4.92h` total), losing time at $N=1$ (`5.46h` vs. `5.00h`) and breaking even strictly at $n_{\mathrm{break}} = 2$ configurations.

---

## VitaBeta Q3: Macro Sampling vs. SMARTS Warming & Unweighted Cluster Bias (`Page 71`)

**Committee Question:** Why omit `SMARTS` periodic micro-sampling with continuous functional warming on your sampling background slide, and why doesn't dropping 80%–90% of high-IPC steady loops inside a `SimPoint` or `LoopPoint` region without re-weighting retained instructions systematically bias cumulative IPC downward?

| Sampling Paradigm | Simulator Coupling & State Warming | Standalone Trace / Parallel Checkpoint Support? | Intra-Region Weighting & Residual Bias |
| :--- | :--- | :--- | :--- |
| **`SimPoint` / `LoopPoint` Macro-Slices** | Checkpoint per `100M–500M` slice; full timing inside slice | **Yes** — standalone `500M` `ChampSim` traces & parallel `gem5` `RID`s | Inter-region cluster weights $w_r$; uniform `1.0` weight inside each `500M` slice (`0%` intra-slice bias) |
| **`SMARTS` Periodic Micro-Sampling** | Tight dual-mode engine: continuous functional warming on **every** skipped inst | **No** — requires sequential full-binary functional execution; incompatible with standalone `500M` traces | Unbiased systematic periodic sampling (`1K` detail per `1M` period) when functional warming is exact |
| **`Re-SimPoint` (`1M` `BBV` Sub-Slices)** | Pure trace cuts + `50K` warmup (`<4,000 / 32,768` `LLC` lines touched) | Runs on unmodified `ChampSim`, but `>88%` `2 MB` `LLC` ways start cold | `k`-means favors steady plateaus yet cold `LLC`/prefetcher resets inflate `GAP` `10x` IPC error to `26.4%` |
| **`VitaBeta` (`2x–4x` Symmetric Windows)** | Zero simulator edits; chronological keep-list carries warm `L2`/`LLC` across seams | **Yes** — native `ChampSim` binary traces & parallel `LoopPoint` `gem5` `RID`s | Symmetric $[b - h_b(\lambda^\star), b + h_b(\lambda^\star)]$ keeps pre/post steady plateaus (`3.46%` `2x`, `4.32%` `4x` IPC err) |
| **`VitaBeta` (`10x` Aggressive Pruning)** | Same unmodified replay (`50M` budget across merged transition neighborhoods) | **Yes** — `9.23x` `ChampSim` replay speedup; `23.9x` `LP+VB` 4-core `gem5` | Unweighted replay ($N_{\mathrm{kept}}/C_{\mathrm{kept}}$) shifts `10x` mean IPC error to `5.47%` (`<17.5%` streaming tail) |

**Key Visual Takeaway:** `SMARTS` requires sequential full-program functional warming unavailable in standalone `ChampSim` traces; `VitaBeta` bounds unweighted bias via symmetric plateau-straddling windows expanded to budget $B$.

**Verbal Defense Response (`60–120s`):**

`SMARTS`, surveyed in Chapter 2 Section 2.2, represents the online functional-warming paradigm rather than offline trace or checkpoint reduction. `SMARTS` requires tight dual-mode simulator coupling that continuously updates functional cache tags, TLBs, and branch predictors across every skipped instruction of a multi-billion-instruction binary sequentially. By contrast, championships like DPC-3 distribute standalone 500-million-instruction `ChampSim` traces with no full-program emulator attached, and `SimPoint` or `LoopPoint` workflows execute checkpoints embarrassingly in parallel. `VitaBeta` prunes those standalone slices offline without modifying `ChampSim`'s execution engine.

On cumulative weighting, keeping 100 percent stall spikes and zero steady-state iterations while computing region IPC as unweighted retired instructions over cycles would indeed underestimate region IPC. Stages 3 and 4 prevent spike-only selection through two coupled mechanisms: every change point $b$ receives a symmetric window $[b - h_b(\lambda^\star), b + h_b(\lambda^\star)]$ straddling both the exit plateau of the preceding loop and the post-warmup plateau of the new regime, and bisection expands $\lambda^\star$ until retained instructions fill the full 50-to-250-million-instruction budget.

Across all 126 single-core traces, consolidated IPC error grows modestly from 3.46 percent at two-fold to 5.47 percent at ten-fold pruning, though unweighted replay leaves a bounded `<17.5%` tail on bandwidth-saturated streaming codes like `bwaves` and `mcf`.

---

## VitaBeta Q4: Splicing 64B ChampSim Records & Streaming LLC Tag Rotation (`Page 72`)

**Committee Question:** When `VitaBeta` concatenates discontinuous 64-byte `ChampSim` binary windows across millions of deleted instructions, why doesn't the pipeline deadlock or corrupt branch/LSQ state at splice seams—and what happens when a "steady" loop streams over an 8 MB array that continuously rotates tags in a 2 MB LLC?

| Microarchitectural Aspect | Behavior at Window Splice $W_k \to W_{k+1}$ | Empirical Impact Across 126 Traces | Hard Failure / Boundary Condition |
| :--- | :--- | :--- | :--- |
| **Functional Safety (`64B` `input_instr`)** | Pre-encodes resolved virtual addrs (`4` load, `2` store), reg IDs & branch outcomes | **Zero** functional crashes or wrong-path divergence (`ChampSim` never computes addrs from regs) | Cannot splice live binaries directly in `gem5` FS — must use `PcCountTracker` checkpoints (`Page 96`) |
| **`ROB` / `LSQ` Seam Transient** | False reg/address dependencies across seam drain within `1` `512`-entry `ROB` window | Window floor $2w_{\min} \ge 256$ (typical `71K–24M` merged width) amortizes seam to `<0.1%` of insts | Fragmented `<10`-inst cuts would thrash `ROB`/`LQ` wakeup chains (prevented by `Alg. 4.1` floor) |
| **Branch Predictor (`Hashed Perceptron` + `BTB`)** | `GHR` sees `1` synthetic PC jump per splice across $|\mathcal{M}^\star| \approx 10\text{--}100$ windows | `2x` branch-misprediction error: **`0.126%`** (`SPEC06`), **`0.117%`** (`SPEC17`), **`0.489%`** (`GAP`) (`§4.4.3`) | Negligible across macro-windows; `4K BTB` and perceptron tables stay warm across splices |
| **Cache-Resident Steady Loop (`WS <= 2 MB`)** | `L2`/`LLC` tags & prefetcher confidence remain stationary across skipped iterations | Median `BERTI` IPC error stays `1.30% / 2.14% / 2.51%` at `2x / 4x / 10x` (`P75 <= 5.13%`, `Page 90`) | Minor `48 KB` `L1D` tag-phase offset absorbed inside pre-boundary guard $[b_2 - h_2, b_2)$ |
| **Streaming / Thrashing Loop (`8 MB > 2 MB LLC`)** | Rate metric (`IPC`/miss rate) is stationary, **but `LLC` tags rotate every iteration** | Disjoint next phase misses regardless; **reused array tail** sees wrong `2 MB` slice in `LLC`! | Explains worst `10x` outliers: `bwaves`, `GemsFDTD`, `roms` & `mcf` (`10.8%–17.5%` IPC tail, `§4.4.2`) |

**Key Visual Takeaway:** Pre-resolved `64B` `ChampSim` records make splicing crash-free (`0.12%` branch error), while cyclic `LLC` tag rotation on `>2 MB` streaming arrays explains the `<17.5%` `10x` outlier tail.

**Verbal Defense Response (`60–120s`):**

Concatenating discontinuous windows on unmodified `ChampSim` is functionally crash-free because each 64-byte `input_instr` record pre-encodes resolved virtual load and store addresses, architectural register IDs, and branch outcomes. `ChampSim` never computes target addresses or data values from register state, so omitting interior loop iterations cannot cause wrong-path divergence or address corruption—unlike live full-system `gem5` on Slide 95, where binaries cannot be spliced and CPU switching uses `PcCountTracker` markers.

At each splice seam in `ChampSim`, a brief timing transient does occur: false register or load-store-queue dependencies drain within one 512-entry ROB window, and the Global History Register sees one synthetic PC jump. Because Stage 4 enforces a 256-instruction floor and merges clustered boundaries into windows tens of thousands to millions of instructions wide, seam transients occur only a few dozen times per 500-million-instruction slice, keeping two-fold branch-prediction error at 0.12 percent on `SPEC17` and `SPEC06`.

Your cyclic 8-megabyte streaming example identifies our exact ten-fold outlier mechanism. Although miss rate is stationary inside an array loop exceeding the 2-megabyte LLC, tags rotate every iteration; if the next phase reuses that array's tail, splicing leaves the wrong 2-megabyte slice resident, explaining why `bwaves`, `GemsFDTD`, `roms`, and `mcf` reach up to 17.5 percent error.

---

## VitaBeta Q5: Why Stage 1 Runs a 3.54h OoO Core Pass Instead of Pure Functional RD (`Page 73`)

**Committee Question:** Stage 1 already computes hardware-independent 64B Mattson stack reuse distance (`RD`) per instruction, and classical locality work (Shen et al., ASPLOS '04) segments phases directly from `RD`. Why pay 3.54 hours per region to run an out-of-order core simulator in Stage 1 instead of running `PELT` directly on functional `RD` and basic-block vectors?

| Microarchitectural Phenomenon | Pure Functional `RD` + `BBV` Segmentation | Stage 1 OoO `ROB`-Anchored `PTS` ($r_k + u_t$) | Concrete Chapter 4 Workload Impact |
| :--- | :--- | :--- | :--- |
| **`MLP` vs. Pointer Chasing (`MSHR` Overlap)** | Identical $\mathrm{RD} = \infty$ cold misses appear equally costly | `512`-entry `ROB` + `16` `L1D` / `32` `L2` `MSHR`s separate overlapped fills (`173c` hidden) from serial stalls | Distinguishes overlapped streaming bursts from pointer-chasing stalls (`mcf`, `bfs` at `0.35 IPC`) |
| **`ROB`-Hidden `L2` Hits (`9`-Cycle Latency)** | Flags `L1D` capacity shifts (`RD > 768` lines) as phase boundaries | `512`-entry `ROB` absorbs moderate `~5.5%` `L1D` misses hitting `512 KB` `L2` $\to$ stationary $s_t$, zero cuts | Prevents false `PELT` cuts on `602.gcc` `[4.98B, 5.10B]` square-wave `L1D` swings (`Page 74`) |
| **Control-Flow & `L1I` Code-Footprint Shifts** | Data `RD` is blind to data-dependent branch mispredict bursts & `L1I` misses | Pipeline squashes and `L1I` fetch bubbles directly depress `ROB` retirement rate $r_k$ | Captures both `1.6%` `L1I` (`1.03B–1.30B`) & `18.8%` `L1D` (`4.85B–5.17B`) shifts in `602.gcc` |
| **`DDR5` Bank / Row-Buffer & `SQ` Contention** | Single-stack `LRU` `RD` ignores `Ramulator 2.0` bank conflicts & `114`-entry `SQ` stalls | Off-core `DDR5-3200` row conflicts elongate `ROB` head blocking $\Delta C_k$, lowering $r_k$ | Weights working-set shifts by true pipeline critical-path commit stall impact |
| **Upfront Profiling Wall-Clock Cost** | Fast functional pass (`~minutes`, zero OoO timing visibility) | `3.54h` no-prefetch `ChampSim` pass (`-29.3%` vs. `5.00h` prefetcher baseline) | Amortizes at $n_{\mathrm{break}} = 2$; zero-sim functional-`RD` `PELT` ablation noted as fair future work (`§4.6`) |

**Key Visual Takeaway:** Functional `RD` measures cache-line recency but misses `MLP`/`MSHR` overlap, `ROB` latency hiding, branch squashes, and `DDR5` bank contention; Stage 1 weights locality shifts by true commit stalls.

**Verbal Defense Response (`60–120s`):**

Purely functional Mattson reuse distance tracks single-level LRU data-block recency, which misses three microarchitectural effects that govern out-of-order CPU phase transitions. Functional reuse distance cannot separate Memory-Level Parallelism from pointer chasing: sixteen independent cold misses with infinite reuse distance overlapped across L1D and L2 MSHRs incur a fraction of the stall cycles caused by sixteen serialized pointer-chasing misses in `mcf` or `bfs` carrying the exact same reuse distance.

Out-of-order latency hiding also filters out cache shifts that never stall retirement. On `602.gcc` Slide 73 between 4.98 and 5.10 billion instructions, L1D miss rates jump repeatedly up to 8.5 percent, yet those misses hit inside the 9-cycle 512-kilobyte L2 cache and are hidden by the 512-entry ROB. Segmenting raw functional reuse distance would spend budget on those non-stalling L1D swings, while remaining blind to data-dependent branch-misprediction bursts, L1I code-footprint shifts, store-queue contention, and `Ramulator 2.0` DDR5 bank conflicts.

Running one 3.54-hour prefetcher-off Stage 1 pass weights every locality transition by whether it actually depresses ROB commit throughput $r_k$, amortizing at $n_{\mathrm{break}} = 2$ runs—though evaluating a zero-simulation functional-RD `PELT` baseline remains valuable future work.

---

## VitaBeta Q6: Neural Mode (`ImputeFormer`) vs. CPU-Only Mode (`1D-TV`) Marginal Contribution (`Pages 73, 83–84, 89, 92`)

**Committee Question:** In Figure 4.10 (`4x` no-prefetcher pruning), CPU-only `VitaBeta-β` (`20` lines of Condat's `1D-TV` solver on blurred $\tilde{r}_k$, `0` GPU hours) achieves `2.78%` mean IPC error and `1.38%` cache-miss error—beating pre-trained neural `VitaBeta-α` (`ImputeFormer`, `3.70%` IPC and `2.10%` miss error)! Why shouldn't architects discard `ImputeFormer` and always run `VitaBeta-β`?

| Stage 2 Backbone / Mode | `4x` No-Prefetch IPC Error (Mean ± SD) | `4x` Cache-Miss & Latency Error | Compute Cost & Architectural Scope |
| :--- | :--- | :--- | :--- |
| **`VitaBeta-β` (`CPU-Only` `1D-TV`, `Eq. 4.8`)** | **`2.78%` ± `2.20%` SD** (zero domain-transfer gap) | **`1.38%` Miss** · `1.92%` Demand Latency | **`0.00h` GPU** (`4.42h` CPU setup); piecewise-constant on whole `ROB` retirement groups $\mathcal{G}_k$ |
| **`VitaBeta-α` (Pre-Trained `ImputeFormer`)** | `3.70%` ± **`1.80%` SD** (`bfs-10` zero-shot transfer) | `2.10%` Miss · **`1.61%` Demand Latency** | `0.50h` RTX 4090 (`4.92h` setup); tighter cross-trace variance & `1.06%` `10x` prefetcher $\Delta\mathrm{IPC}$ err |
| **`VitaBeta-α` (App-Specific `ImputeFormer`)** | `2.95%` ± **`1.50%` SD** (oracle in-domain fit) | `1.52%` Miss · **`1.35%` Demand Latency** | `36.88h` GPU per-trace training (unamortized; upper-bound reference only) |
| **`SAITS` (App-Specific Masked Self-Attn)** | `2.82%` ± **`1.50%` SD** | `1.30%` Miss · `1.42%` Demand Latency | Heavy per-trace GPU training; confirms sharp step preservation of masked attention |
| **`ModernTCN` / `TEFN` (`1D-CNN` / Mixing)** | `3.85%–4.12%` ± `2.45%` SD | `4.55%–5.45%` Miss (`3x` worse — blurs cliffs!) | Fixed convolutional kernels low-pass-filter sharp `ROB` stall jumps into gradual ramps |
| **Pragmatic Mode Rule (`Ch. 4 §4.4.3`)** | **Default $\le 4\times$: `VitaBeta-β`** (`CPU-Only`) | **Aggressive `8x–10x` / Multi-Anchor: `VitaBeta-α`** | Both modes share Stage 1 anchoring + Stage 3 `AR(1)-PELT` + Stage 4 `ScaleAndMerge`! |

**Key Visual Takeaway:** `VitaBeta-β` (`CPU-Only` `1D-TV`) directly answers *"Why Transformer?"*—proving our ordered transition-window pruning framework suffices (`2.78%` `4x` IPC error) **without any Transformer or LLM**, while pre-trained `ImputeFormer` (`VitaBeta-α`) tightens cross-trace variance (`±1.80%` vs. `±2.20%`) and latency error (`1.61%`).

**Verbal Defense Response (`60–120s`):**

`VitaBeta-β` was designed specifically to answer *"Why use a Transformer at all?"*—demonstrating that our ordered transition-window trace-pruning framework is effective and sufficient for simulation acceleration **without relying on any Transformer, LLM, or GPU**. Most macro-pruning accuracy comes from our shared four-stage architecture—Stage 1 ROB throughput anchoring, piecewise-sharp denoising, Stage 3 `AR(1)-PELT`, and Stage 4 `ScaleAndMerge`—which is why both `ImputeFormer` and convex `1D-TV` outperform convolutional backbones like `ModernTCN` and `TEFN`, whose low-pass kernels blur sharp stall cliffs and triple cache-miss error to 5.45 percent.

CPU-only `VitaBeta-β` beats pre-trained `VitaBeta-α` on four-fold no-prefetch mean IPC error (`2.78%` vs. `3.70%`) because Figure 4.10 tests the exact no-prefetcher hardware state where Stage 1 recorded $\tilde{r}_k$: Condat's convex fused-lasso solver optimizes directly on the target trace with zero domain-transfer gap, whereas pre-trained `ImputeFormer` transfers weights frozen on a single graph trace `bfs-10` (in-domain `ImputeFormer` reaches `2.95%`). By convex optimality on Equation 4.8, `VitaBeta-β` is strictly constant inside each ROB retirement group $\mathcal{G}_k$, proving cross-window cliff preservation outweighs sub-6-instruction splitting.

Pre-trained `VitaBeta-α` earns its 0.50 GPU hours through tighter cross-trace error standard deviation (`±1.80%` vs. `±2.20%`) and lower demand-latency error (`1.61%` vs. `1.92%`). Practically, `VitaBeta-β` is our recommended default up to four-fold pruning, while `VitaBeta-α` targets aggressive eight-to-ten-fold sweeps.

---

## VitaBeta Q7: 602.gcc Phase Anatomy, ROB-Hidden L2 Hits & Bingo Eviction Training (`Pages 74–75`)

**Committee Question:** On `602.gcc` (`Pages 74–75`), why do Panels (a) and (b) span disjoint instruction coordinates (`4.85B–5.17B` vs. `1.03B–1.30B`), why are the `0.2% <-> 8.5%` L1D miss jumps in `4.98B–5.10B` ignored as a "steady loop," and how does `Bingo`'s eviction-triggered `PHT` still train if iterations `11–1000` are skipped?

| Diagnostic Question (`Pages 74–75`) | Underlying Hardware / Trace Reality | How `VitaBeta` Handles It | Empirical Verification |
| :--- | :--- | :--- | :--- |
| **Disjoint `602.gcc` Axes (`4.85B` vs. `1.03B`)** | Two illustrative sub-traces from `Thesis Fig. 4.3`: `324M` D-cache-active (`18.8%` peak) & `270M` I-cache-active (`1.6%` peak) | Both `L1I` fetch bubbles and `L1D` misses depress unified `ROB` rate $r_k$; `PELT` cuts on union of both | `<20%` denotes transition-window budget fraction; disjoint `L1I`/`L1D` shifts in one slice both trigger cuts |
| **`4.86B–4.90B` Burst (`6` Red `PELT` Cuts)** | `18.8%` `L1D` miss bursts cascade through `512 KB` `L2` / `2 MB` `LLC` to `DDR5`, collapsing `ROB` IPC $r_k$ | `s_t` drops sharply across `6` regime boundaries; `ScaleAndMerge` merges cluster into `24.3M` window | Local `BWAcc` around true boundaries stays `96.8%` (`2x`) and `95.4%` (`4x`) (`Eq. 4.9`, `Page 89`) |
| **`4.98B–5.10B` Swings (`0` Red `PELT` Cuts)** | `0.2% <-> 8.5%` (`~5.5%` avg) `L1D` misses hit in `9`-cycle `512 KB` `L2`; `512`-entry `ROB` hides latency | `PELT` segments **IPC-anchored `PTS` $s_t$** (stationary within $\beta_{\mathrm{cpd}} = C\log L$), *not* raw `L1D` miss rate! | Avoids wasting simulation budget on `L1D`-thrashing / `L2`-resident loops whose commit `IPC` never shifts |
| **Page 75 Schematic vs. Measured Config** | `94.5%` warm = $100\% - 5.5\%$; `4x8` grid & `CR3` walk illustrate unified `ChampSim` + `gem5` FS concepts | Evaluated single-core `ChampSim` uses `12-way` `48 KB` `L1D`, `8-way` `512 KB` `L2`, `16-way` `2 MB` `LLC` (`Table 4.3`) | Full hardware `4`-level `CR3` radix page walks execute in physical memory in `gem5` x86-64 FS (`Table 4.8`) |
| **`Bingo` Eviction-Triggered `PHT` Commit** | `Bingo` commits `Accumulation Table` bitmaps (`2 KB`) to `PHT` only upon `L2`/`LLC` region eviction | Kept transition windows (`18.8%` miss bursts) drive evictions that flush `AT -> PHT`; skipped warm loops rarely evict | `10x` `Bingo` coverage error is `<= 1.23%`, while longer `2 KB` lifecycle gives `1.43%` speedup err vs. `0.73%` `SPP` |

**Key Visual Takeaway:** `PELT` segments `IPC`-anchored $s_t$ rather than raw `L1D` miss rate (ignoring `ROB`-hidden `L2` hits), while kept eviction bursts naturally populate `Bingo`'s `PHT` (`<=1.23%` coverage error).

**Verbal Defense Response (`60–120s`):**

On Slide 73, Panels (a) and (b) plot the two diagnostic sub-traces from Thesis Figure 4.3 rather than one shared interval: a 324-million-instruction D-cache-active span (`4.85B–5.17B`, `18.8%` peak L1D miss) and a 270-million-instruction I-cache-active span (`1.03B–1.30B`, `1.6%` peak L1I miss). Whenever L1I code shifts and L1D working-set shifts occur at separate timestamps inside the same region, both depress ROB commit rate $r_k$, so `PELT` detects change points on the unified throughput curve $s_t$ and keeps windows around the union of both boundaries.

Between 4.98 and 5.10 billion instructions in Panel (a), zero red `PELT` boundaries appear despite `0.2%`-to-`8.5%` L1D miss swings because `PELT` segments IPC-anchored $s_t$ rather than raw L1D miss rate. Unlike the `4.86B` burst that cascades to DRAM, those `~5.5%` L1D misses hit in the 9-cycle 512-kilobyte L2 cache and are hidden by the 512-entry ROB, keeping $s_t$ stationary within the $C\log L$ BIC penalty.

Similarly on Slide 74—a pedagogical schematic pairing `94.5%` warm hits with `ChampSim`'s 12-way `48 KB` L1D and `gem5`'s 4-level `CR3` walks—kept eviction bursts naturally flush `Bingo`'s Accumulation Table into its `PHT`, holding ten-fold `Bingo` coverage error within 1.23 percent (`1.43%` speedup error).

---

## VitaBeta Q8: Why Fine-Grained Instruction Filtering Hits the `< 1.08x` Speedup Wall (`Pages 76–77`)

**Committee Question:** In `Table 4.1`, `Constable` (`ISCA '24`) is a silicon energy optimization rather than a trace pruner, and in `Fig. 4.1`, `Re-SimPoint` is given only a `50K`-instruction warmup without functional cache warming. Are these two motivation baselines strawmen, and why can't tuning `RD` thresholds or lengthening `Re-SimPoint` warmup match `VitaBeta`?

| Granularity Baseline | Mechanism Tested on Unmodified `ChampSim` | Fundamental Speedup / Accuracy Bottleneck | Measured Result (`Table 4.1` / `Fig. 4.1`) |
| :--- | :--- | :--- | :--- |
| **Fine-Grained `GSL` (Adapted `Constable`)** | Deletes value-stable loads from `64B` trace (`8.9%` of dynamic insts) | Breaks register/wakeup chains in `205`-entry scheduler; removes `4c` `L1` hits off `DRAM` critical path | **`1.08x` wall-clock speedup** (`<1.10x` inst ratio), `5.88%` IPC drift, `7.46%` cache-miss error |
| **Fine-Grained Short-`RD` / `Footprint`** | Deletes short-stack-distance or zero-footprint loads (`<8.5%` insts) | `~73%` of trace is non-memory (`ALU`, branches, address math) $\to$ dropping **100% of loads** caps at `<=1.37x`! | **`1.06x–1.07x` speedup**, `2.94%–4.12%` IPC error; raising `RD` cutoff destroys `MSHR` contention |
| **`Re-SimPoint` (`1M` Cuts + `50K` Warmup)** | `50` `k`-means `1M` `BBV` medoids (`10x` budget) on unmodified `ChampSim` | `50K` warmup touches `<4,000` of `32,768` `2 MB` `LLC` lines (`>88%` cold ways) + cold `Bingo`/`SPP` tables | `6.60x` net speedup (`50 x 50K` warmup tax), **`26.4%` IPC error** & `31.8%` `LLC` miss error (`20 GAP`) |
| **`Re-SimPoint` + Long `1M` Warmup** | `50 x (1M warmup + 1M detail) = 100M` insts on unmodified `ChampSim` | Warming `32,768` `LLC` lines per disconnected cut doubles simulated instructions (`50M -> 100M`) | Caps `10x` speedup **below `<5.0x`**, while `k`-means centroids still miss brief transition spikes |
| **`VitaBeta` Contiguous Windows (`Ours`)** | Chronological `[b - h_b, b + h_b]` windows (`0` separate warmup slices) | Keeps full dependency chains intact inside windows and carries warm `L2`/`LLC`/prefetchers across seams | **`9.87x` speedup on `20 GAP`** (`9.6%` single-config / `8.55%` 4-config IPC err; `9.23x` across `126` traces) |

**Key Visual Takeaway:** Instruction filtering hits an Amdahl wall (`<1.08x`) because `~73%` of instructions are non-memory, while disconnected `1M` cuts face an inescapable cold-`LLC` vs. warmup-budget dilemma on unmodified `ChampSim`.

**Verbal Defense Response (`60–120s`):**

Both baselines' original domains are distinct—`Constable` eliminates stable loads inside silicon hardware using an `xPRF` table, while classical sampling frameworks like `SMARTS` attach continuous functional warming. Section 4.2 specifically tests whether instruction-level load filtering or million-instruction `BBV` sub-sampling can accelerate an unmodified `ChampSim` binary directly without building custom functional warmers or storing multi-gigabyte cache checkpoints.

Fine-grained load filtering hits an inescapable Amdahl ceiling no matter how aggressively reuse-distance or footprint cutoffs are tuned. Deleting 8.9 percent stable or short-RD loads removes 4-cycle L1 hits sitting off the DRAM critical path while breaking register wakeup chains in the 205-entry scheduler—yielding just 1.06-to-1.08-fold wall-clock speedup at up to 5.88 percent IPC drift. Even dropping 100 percent of loads and stores (`~27%` of instructions) leaves 73 percent ALU and branch instructions executing, capping reduction below 1.37-fold while ruining memory timing.

Disconnected `1M` sub-sampling (`Re-SimPoint`) faces an analogous cold-state versus warmup-tax trap: a `50K` warmup leaves `>88%` of `32,768` `2 MB` LLC lines cold (`26.4%` `GAP` IPC error), whereas a `1M` warmup per slice doubles simulated instructions and cuts ten-fold speedup below five-fold—while chronological `VitaBeta` windows hit `9.87x` `GAP` speedup with zero extra warmup slices.

---

## VitaBeta Q9: Stage 1–2 ROB Retirement Window Disaggregation, z-Score Transfer & Page 80 Detail (`Pages 78–83`)

**Committee Question:** Walk through the exact physical `retire_rob` cycle timeline of group $\mathcal{G}_{19} = \{t_3, t_4, t_5\}$ on Page 80 (`8.7c` burst vs. `182c` DRAM load $t_5$), clarify whether $\tilde{r}_k$ enters `ImputeFormer` as an input channel or strictly through $\mathcal{L}_{\mathrm{AC}}$ (`Eq. 4.3`), and explain why $z$-scoring doesn't break flat compute-bound traces!

| Stage 1–2 Audit Point | Mathematical / Simulator Specification | Physical Resolution & Edge-Case Handling | Verified Thesis Ground Truth |
| :--- | :--- | :--- | :--- |
| **Page 80 `retire_rob` Burst ($\mathcal{G}_{19}=\{t_3,t_4,t_5\}$)** | Strictly in-order `512`-entry `O3_CPU::retire_rob` (`6`-wide max) | Older $t_3$ (`8.7c`) blocks completed `4c` hit $t_4$; younger `182c` `DRAM` load $t_5$ (`173.3c` hidden under $t_1,t_2$ + `8.7c` tail) finishes in same cycle! | Sweeps $\{t_3, t_4, t_5\}$ in one `8.7c` ROB commit burst ($r_{19}=3/8.7=0.345$, $\tilde{r}_{19}=-0.35$), refining Table 4.2 prose |
| **Ill-Posed Split & Width $|\mathcal{G}_{g(t)}|$ (`Dim 12`)** | $u_t \in \mathbb{R}^{12}$: Dims `1–11` functional + Dim `12` commit width $|\mathcal{G}_{g(t)}| \in \{1..6\}$ | Co-retiring pairs regularized smooth by $\mathcal{L}_{\mathrm{TV}}$; Dim `12` de-confounds solo flush bubbles (`1.0 IPC` max) from `6`-wide bursts (`6.0 IPC`) | Cold misses ($\mathrm{RD}=\infty$) map to sentinel log-bin cap; non-memory ops zero-pad addr/RD via mask $M_t^{(d)}$ (`Eq. 4.4`) |
| **`Eq. 4.3` Input vs. Slide 82–83 Diagram** | Thesis `Eq. 4.3`: $s_t, \tilde{u}_t = f_\theta(\{u_\tau\}_{\tau \in \mathcal{W}(t)}, \mathrm{PE}(t))$ (`12-D` input) | Standardized $\tilde{r}_k$ enters **strictly via supervision loss $\mathcal{L}_{\mathrm{AC}}$ (`Eq. 4.5`)**, never as an unmasked shortcut input channel | `15%` random masking ($\mathcal{L}_{\mathrm{FR}} + \mathcal{L}_{\mathrm{MI}}$) regularizes `bfs-10` encoder latents (`13-D` box on Slide 82 is schematic shorthand) |
| **Stationary Trace $z$-Score ($\sigma_r \to 0$, `Eq. 4.1`)** | $\tilde{r}_k = (r_k - \mu_r)/(\sigma_r + 10^{-6})$ removes `0.35` vs. `3.55` absolute `IPC` gap | On flat compute-bound `EP` ($\sigma_r \approx 0.005$), every sub-interval has identical `IPC` anyway $\to$ **any** $1/\rho$ subset gives `~0%` error! | `EP` hits `245.2x` speedup in `gem5` (`B16`); `ChampSim` suite pre-filters `LLC MPKI > 1.0` (`§4.4.1`) |
| **`512`-Window Stitching (`50%` Overlap)** | $W = 512$ tokens, `256`-inst stride + global Mattson $\mathrm{RD}_t$ horizon | Bidirectional `256`-interior blending + $\mathcal{L}_{\mathrm{TV}}$ ($\lambda_{\mathrm{TV}}=0.1$) eliminates `256`-stride seam steps | While $W=512$ is local, input $\mathrm{RD}_t$ has **infinite** `500M` lookback and Stage 3 `PELT` runs globally over $L$ |

**Key Visual Takeaway:** In-order `retire_rob` bursts overlap `173.3c` of older stall history with younger `DRAM` tails; Thesis `Eq. 4.3` feeds only `12-D` $u_t$ into `ImputeFormer` while supervising against $z$-scored $\tilde{r}_k$ via $\mathcal{L}_{\mathrm{AC}}$.

**Verbal Defense Response (`60–120s`):**

On Slide 79, `ChampSim`'s `retire_rob` commits from the 512-entry circular ROB strictly in program order—older instructions never wait on younger ones. After older stalls $t_1$ and $t_2$ retire, instruction $t_3$ reaches the ROB head needing 8.7 cycles, holding completed 4-cycle L1 hit $t_4$ queued behind it. Meanwhile, younger cold DRAM load $t_5$ entered the ROB over 173 cycles earlier and issued out-of-order while $t_1$ blocked retirement; its remaining 8.7-cycle DRAM tail finishes inside the exact cycle $t_3$ completes, sweeping $\{t_3, t_4, t_5\}$ out in one 8.7-cycle ROB commit burst ($r_{19}=3/8.7=0.345$), refining printed Table 4.2.

To clarify Slide 81's diagram against Thesis Equation 4.3: `ImputeFormer` takes only the twelve-dimensional instruction vector $u_t$ as input—eleven functional locality channels plus ROB retirement-window width $|\mathcal{G}_{g(t)}|$ to de-confound narrow flush bubbles—while standardized anchors $\tilde{r}_k$ enter strictly via the supervision loss $\mathcal{L}_{\mathrm{AC}}$, never as an unmasked shortcut channel. Fifteen-percent random masking regularizes the `bfs-10` encoder, and `50%`-overlapping `512`-token windows blend smoothly under $\mathcal{L}_{\mathrm{TV}}$ while $\mathrm{RD}_t$ carries global `500M` lookback.

Within-trace $z$-scoring (`Eq. 4.1`) bridges `0.35` to `3.55` IPC suites; on flat compute-bound kernels like `EP` where $\sigma_r$ is tiny, every sub-interval has identical IPC anyway, yielding near-zero error and `245.2x` `gem5` speedup.

---

## VitaBeta Q10: Stage 3–4 AR(1)-PELT BIC Scaling & Symmetric ScaleAndMerge Bisection (`Pages 84–87`)

**Committee Question:** In Stage 3 (`AR(1)-PELT`), how does the BIC penalty $\beta_{\mathrm{cpd}} = C\log L$ interact with residual variance $\hat{\sigma}_\varepsilon^2$ and backbone smoothness (`Table 4.7`), and in Stage 4 (`ScaleAndMerge`), what happens when the `256`-instruction floor violates budget $B$ ($U(0) > B$) or symmetric windows clamp against region boundaries?

| Stage 3–4 Design Element | Mathematical Formulation & Edge Condition | Statistical / Microarchitectural Behavior | Empirical Impact & Candid Refinement |
| :--- | :--- | :--- | :--- |
| **`AR(1)` vs. `L2` Segment Cost (`Table 4.7`)** | $s_t = c_j + \phi_j s_{t-1} + \varepsilon_t$ via `5` $\mathcal{O}(1)$ prefix sums | Absorbs gradual cache/prefetcher warmup ramps without false staircase splits | `TimeMixer`: `AR-CPD` **`2.18%`** beats `L2-CPD` `2.87%` (`2x` `BERTI`); `TimesNet` FFT blocks favor `L2-CPD` (`3.03%` vs. `3.51%`) |
| **`BIC` Penalty $\beta_{\mathrm{cpd}} = C\log L$** | $C=1$ ($\log(5\times 10^8) \approx 20.03$) + ridge $\epsilon I$ on flat `2x2` OLS | Unnormalized `RSS` requires residual-variance calibration ($\hat{\sigma}_\varepsilon^2 \log L$) or Gaussian log-likelihood $n_j \log(\mathrm{RSS}_j/n_j)$ | Yields sparse macro-boundaries ($|\mathcal{C}| \approx 10\text{--}100$ per `500M` slice); `0.88h` Xeon runtime includes Python + `32 GB` trace I/O |
| **Floor $2w_{\min} = 256$ vs. Typical $\lambda^\star$** | $h_b(\lambda) = \max(w_{\min}, \lceil \lambda \Delta_b \rceil)$, $w_{\min}=128$ | Sparse $|\mathcal{C}| \ll L$ drives bisection $\lambda^\star \gg 1$ ($\lambda^\star \approx 280 \to$ `71K–179K` on `Page 86`; `1M–24M` on `602.gcc`) | Actual windows are $10^4\text{--}10^7$ insts wide (warming `512`-`ROB` & `L2`); `256` is purely a dense-cluster fragment guard |
| **Infeasible Floor Clamp (`Alg. 4.1` Line 17)** | `if U(0) >= B then return M*` (when $256|\mathcal{C}| > B$) | Exact $\pm 2\%$ match holds for **feasible** budgets $U(0) \le (1+\epsilon)B$ (`Backup B13`) | Floor clamp + `10M` warmup explain why `10x` target yields **`9.23x` measured speedup** (`3.90x` at `4x`, `1.95x` at `2x`) |
| **Symmetric $[b - h_b, b + h_b]$ & Edge Clamp** | `50%` pre-boundary steady plateau + `50%` post-boundary refill | Pre-boundary $[b-h_b, b)$ aligns `L1D`/`BTB` phase & balances cumulative `IPC` against spike bias | Right-clamping at $b_3 = 999.95\text{K}$ (`Page 86`) leaves `70.95K` pre vs. `50` post insts; `25%/75%` asymmetric split is clean future tuning |

**Key Visual Takeaway:** `AR(1)-PELT` prevents false cache-warmup cuts on smooth backbones (`2.18%` vs. `2.87%`), while sparse boundaries scale $\lambda^\star \gg 1$ into multi-hundred-thousand-instruction windows (`9.23x` net `10x` replay).

**Verbal Defense Response (`60–120s`):**

In Stage 3, `AR(1)-PELT` fits local linear drift $s_t = c_j + \phi_j s_{t-1} + \varepsilon_t$ via five $\mathcal{O}(1)$ prefix sums so gradual cache and prefetcher warmup ramps stay intact as a single phase instead of triggering false staircase splits. Table 4.7 confirms backbone-detector coupling: `AR(1)-PELT` cuts two-fold IPC error from 2.87 to 2.18 percent on smooth `TimeMixer` trajectories, whereas discontinuous 2D-FFT blocks in `TimesNet` favor flat-mean `L2-PELT` (`3.03%` vs. `3.51%`). On heavily smoothed plateaus where residual innovation variance $\hat{\sigma}_\varepsilon^2 \ll 1$, ridge regularization on the `2x2` OLS matrix and variance-matched BIC scaling prevent singular splits, while the `0.88h` Xeon time reflects Python plus `32 GB` trace I/O.

In Stage 4, the 256-instruction floor never warms caches alone: because `PELT` detects only 10 to 100 macro-shifts per `500M` slice, bisection scales $\lambda^\star$ into the hundreds, creating `71K`-to-`24M` merged windows. Whenever dense shifts push $U(0) > B$ at Algorithm 4.1 Line 17, returning the floor union explains why ten-fold pruning averages `9.23x` measured speedup rather than `10.00x`.

Symmetric windows $[b - h_b, b + h_b]$ preserve pre-boundary L1D/BTB alignment and balance plateau-versus-refill IPC, though a `25%/75%` asymmetric split would improve right-clamped edge shifts like $b_3$ on Slide 85.

---

## VitaBeta Q11: Single-Core 126-Trace Evaluation & Suite Error Reconciliation (`Pages 87–91`)

**Committee Question:** Across the `126` single-core traces (`SPEC06`, `SPEC17`, `GAP`, `Server`), why do `Page 90` (`BERTI` boxplots: `2.28% / 3.18% / 3.70%` IPC; `4.11%–5.26%` Miss) and `Page 91` (`Table 4.5` consolidated: `3.46% / 4.32% / 5.47%` IPC; `2.37%–4.01%` Miss) move in opposite directions, and why does `GAP` hit `8.55%` `10x` IPC error while `Server` stays at `3.96%`?

| Evaluation Slice / Suite | Replay Speedup (`2x / 4x / 10x`) | IPC Error (`2x / 4x / 10x`) | Cache-Miss & Latency Error + Physical Mechanism |
| :--- | :--- | :--- | :--- |
| **`126` Traces (`BERTI` Only, `Fig. 4.9`, `P90`)** | `1.95x / 3.90x / 9.23x` | Mean `2.28% / 3.18% / 3.70%` (Median `1.30% / 2.14% / 2.51%`) | Miss `4.11% / 4.71% / 5.26%`, Lat `2.34%–3.74%`: timely `BERTI` shrinks residual `MPKI` denominator! |
| **`126` Traces (`4`-Config Consolidated, `Table 4.5`)** | `1.95x / 3.90x / 9.23x` (`504` runs) | **`3.46% / 4.32% / 5.47%`** (`No-Pref`, `BERTI`, `Bingo`, `SPP`) | Miss **`2.37% / 3.08% / 4.01%`**, Lat **`1.93% / 2.41% / 2.97%`**: larger unprefetched miss count lowers `%` miss APE |
| **`Server` (`10` Cloud Traces, `4`-Config)** | `1.96x / 3.92x / 9.35x` | **`1.37% / 2.50% / 3.96%`** (lowest suite `IPC` error!) | Lat `<= 4.43%`; stationary event-driven `JIT`/`RPC` loops, while sparse `10x` `TLB` walks reach `30.5%–40.1%` (`Fig. 4.8`) |
| **`SPEC17` (`49`) & `SPEC06` (`47`) (`4`-Config)** | `1.95x / 3.90x / 9.21x` | `SPEC17`: `3.31%–5.02%` · `SPEC06`: `3.64%–5.72%` | Lat `2.65%–3.05%` at `10x`; upper whisker (`10.84%`) + `<17.5%` tail from streaming `bwaves`, `GemsFDTD`, `roms`, `mcf` |
| **`GAP` (`20` Graph Traces, `4`-Config)** | `1.94x / 3.88x / 9.23x` (`9.87x` No-Pref) | **`5.18% / 6.42% / 8.55%`** (highest suite `IPC` err) | Lat **`3.31%`** (`<4.5%`!); irregular vertex-degree pointer-chasing bursts lack repetitive steady-loop padding |
| **Trace-Driven Setup Scope (`Table 4.3`)** | `64B` committed records (`10M` warmup + `500M` detail) | Pre-filtered for **`LLC MPKI > 1.0`** to stress memory stalls | Models fetch mispredict stalls & `114`-`SQ` drain; wrong-path cache pollution validated in FS `gem5` (`§4.5`) |

**Key Visual Takeaway:** `BERTI` stabilizes `IPC` (`3.70%` at `10x`) while shrinking residual `MPKI` denominators; consolidated `504`-run errors stay `3.46%–5.47%` `IPC` and `<4.5%` cache-latency across every suite.

**Verbal Defense Response (`60–120s`):**

The opposite error trends between Slides 89 and 90 stem directly from L1D prefetching denominators. All 126 `SimPoint` slices—47 `SPEC06`, 49 `SPEC17`, 20 `GAP`, and 10 cloud `Server` workloads—were pre-filtered for baseline `LLC MPKI > 1.0` and evaluated separately across four memory configurations (`No-Prefetch`, `BERTI`, `Bingo`, and `SPP`, `504` runs total). Slide 89 isolates `BERTI`-enabled runs: timely local-delta prefetching stabilizes ROB retirement—holding `2x / 4x / 10x` median IPC error at `1.30% / 2.14% / 2.51%` and mean at `2.28% / 3.18% / 3.70%`—while removing predictable stride misses so small seam perturbations divide by a smaller residual `MPKI` denominator (`4.11%–5.26%` miss error, yet `<=3.74%` latency error).

Slide 90 Panel (b) (`Table 4.5`) consolidates all 504 runs: unprefetched demand stalls raise four-config mean IPC error to `3.46% / 4.32% / 5.47%` across `1.95x / 3.90x / 9.23x` speedups, whereas larger unprefetched miss counts lower relative cache-miss error to `2.37% / 3.08% / 4.01%` (`1.93%–2.97%` latency error).

Across suites, irregular `GAP` pointer chasing hits `8.55%` ten-fold IPC error (`3.31%` latency error) from non-repetitive frontier bursts, whereas event-driven `Server` loops hit just `3.96%` IPC error (`TLB` walks reported separately in `Fig. 4.8`).

---

## VitaBeta Q12: Unseen Hardware Prefetcher Exploration & Anchored Cache-Capacity Scope (`Pages 91–95`)

**Committee Question:** Does Stage 1's no-prefetcher keep-list preserve prefetcher rankings during fine-margin (`<1–2 pp`) threshold tuning as well as coarse family comparisons (`SPP > Bingo > BERTI`), why is prefetch *accuracy* error (`5.80%`) `9x` higher than *coverage* error (`0.66%`), and how much of the cache-capacity sweep (`Fig. 4.11`) is directly measured versus analytically projected?

| Uncore DSE Dimension | Directly Measured Ground Truth | `10x` Error Bounds & Mechanism | Hard Scope Boundary & Practical Rule |
| :--- | :--- | :--- | :--- |
| **Suite Family Ranking (`126` Traces, `Table 4.4`)** | `SPP` (`+34.5%`) `>` `Bingo` (`+27.8%`) `>` `BERTI` (`+20.3%`) | **Kendall's $\tau = 1.00$** at `2x, 4x, 8x, 10x`; **`1.06%` mean** $\Delta\mathrm{IPC}$ err (`0.73%` `SPP`, `1.01%` `BERTI`, `1.43%` `Bingo`) | Observed max gap shift is `0.40 pp` (`16.8x` safety margin; `0.65 pp` worst-case triangle bound) |
| **Fine-Margin Tuning (`<1–2 pp`) & Suite Max** | Per-suite max `10x` $\Delta\mathrm{IPC}$ error hits `9.22%` (`GAP`), `7.70%` (`SPEC06`) | At `10x`, bursty `GAP` frontiers (`+63.3%` baseline gain) can perturb `<2 pp` single-trace threshold sweeps | **Use `2x` (`0.32%` mean / `0.39%` max) or `4x` (`0.62%` / `0.78%`)** for `<1–2 pp` threshold micro-tuning! |
| **Prefetch Coverage vs. Accuracy (`10x`)** | Coverage err **`0.66%` mean** (`1.23%` max) vs. Accuracy **`5.80%` mean** (`6.16%` max) | At seam $W_k \to W_{k+1}$, warm tables issue orphan prefetches from end of $W_k$ never demanded in $W_{k+1}$ | Orphan prefetches inflate `issued` denominator (`useful/issued`) without hurting true `Coverage` in $W_{k+1}$ |
| **Cache Capacity (`Fig. 4.11`, `Page 94`)** | **`48 KB` `L1D` & `512 KB` `L2` directly measured** (`504` runs) | `16–128 KB` `L1D` & `256 KB–2 MB` `L2` use ensemble power-law $\mathrm{err}(C)=\mathrm{err}(C_0)(C/C_0)^{-k}$ (`<8.6%`) | Slight `10x` uptick at `128 KB` `L1D` (`3.36%`) / `2 MB` `L2` (`3.32%`) reflects longer cache fill horizon $vt(C)$ |
| **Discrete Software-Tile Cliff (`Page 98a`)** | Hand-tiled loop fitting `48 KB` `L1D` (`4.85%` err at `>=64 KB`) | Shrinking `L1D` to `16 KB` converts pruned steady-loop hits into uncaptured capacity misses (`8.55%` err) | Power-law holds for `126`-trace ensemble mean, **not** across an individual kernel's discrete tile cliff |
| **Cluster Wall-Clock Savings (`Page 95`)** | `64`-worker cluster, `126 traces x 4 configs = 504` runs | Cuts **`78.69h -> 19.28h` (`4.08x` net speedup at $N=4$)** including `4.92h/slice` Stage 1–4 prep | Replay alone is `9.23x` (`0.54h` vs. `5.00h`); net speedup approaches `9.23x` asymptotically as $N \ge 20$ |

**Key Visual Takeaway:** Coarse prefetcher ranking stays exact ($\tau=1.00$, `1.06%` mean $\Delta\mathrm{IPC}$ error, `4.08x` net cluster speedup at $N=4$), while `<2 pp` micro-tuning uses `2x–4x` and `Fig. 4.11` non-default capacities are ensemble projections.

**Verbal Defense Response (`60–120s`):**

We separate coarse prefetcher-family selection from sub-2-percentage-point threshold micro-tuning. Across all 126 traces, replaying one no-prefetcher keep-list preserves Kendall's $\tau = 1.00$ ranking of `SPP` (`+34.5%`) over `Bingo` (`+27.8%`) over `BERTI` (`+20.3%`) up to ten-fold compression, achieving `1.06%` mean speedup error and an observed suite-margin shift of `0.40 pp` (`0.65 pp` analytical triangle bound). Because single-suite maximum speedup error at ten-fold compression reaches `9.22%` on bursty `GAP` frontiers, ten-fold pruning is too coarse for `<1–2 pp` confidence-threshold sweeps; architects tuning fine parameters should use `2x` (`0.32%` mean / `0.39%` max error) or `4x` (`0.62%` / `0.78%`).

Ten-fold prefetch accuracy error (`5.80%`) exceeds coverage error (`0.66%`) because warm prefetcher tables across each splice $W_k \to W_{k+1}$ issue orphan prefetches extrapolated from $W_k$'s exit that are never demanded in $W_{k+1}$, inflating the `issued` denominator without hurting demand-miss coverage.

In Figure 4.11, only the default `48 KB` L1D and `512 KB` L2 capacities were directly measured (`504` runs), with `16 KB–2 MB` curves projected via ensemble power-law scaling (`<8.6%`), while end-to-end cluster runtime across 504 runs drops `4.08x` (`78.69h -> 19.28h` at $N=4$).

---

## VitaBeta Q13: Multi-Core gem5 Full-System Validation & PcCountTracker Seams (`Pages 96–97`)

**Committee Question:** In 4-core x86-64 full-system `gem5` (`Ubuntu 24.04`, `SkyLakeCPU` + `Ruby MESI_Two_Level` on `NPB-A`), how do you jump across pruned loops without corrupting OS/OpenMP barriers or `MESI` directory state, how can a `4x` pruning target yield `5.55x` intra-region speedup (`~24x` / `23.9x` total), and why does `LU` hit `37.5%` cache-miss error while unweighted `LP+VB` (`9.0%`) beats `LoopPoint` (`13.3%`)?

| Multi-Core FS `gem5` Aspect | Mechanism / Protocol (`NPB-A`, 4-Core `MESI`) | Quantitative Result (`Table 4.9`) | Physical Root Cause & Candid Concession |
| :--- | :--- | :--- | :--- |
| **Live FS Execution Seam (`PcCountTracker`)** | Cannot delete bytes from live Linux + `OpenMP` binary; strips `libgomp`/`pthread` spin PCs via `/proc/$PID/maps` | Coordinated 4-vCPU switch into `SkyLakeCPU` + `Ruby MESI` at `<PC, Δinst>` micro-checkpoints | Preserves guest `CR3` page tables, stack pointers & `futex` barriers without deadlock (`§4.5.1`) |
| **Inter-Window `MESI` Directory State** | Explicit Stage 4 architectural warmup prefix before each `[start, end]` timing window | Unweighted IPC err **`9.9%`** (`9.57%` weighted); weighted cache-latency err **`8.3%`** | Jumping checkpoints loses long-range `2 MB` `L2` & `MESI` sharer/owner history beyond local warmup span! |
| **Why `4x` Target Gives `5.55x` (`23.9x` Total)** | `LoopPoint` fixes `400M`-inst `RID`s (`4.31x`); uniform `EP`/`FT` have $m \approx 0\text{--}1$ `PELT` cuts $\to$ `1` prefix kept | **`23.91x` 7-app geomean** (`4.31x * 5.55x`, `~24x`; Thesis p.111 prose typo `20.9x`); **`11.0x` 5-app** (excl. `EP`/`FT`) | Bimodal spread: `EP` (`16.8x` intra / `245.2x` total) & `FT` (`10.5x` / `115.4x`) vs. barrier-heavy `LU`/`BT` (`1.7x` intra) |
| **`LU` Outlier (`37.5%` Miss Error)** | Pipelined Gauss-Seidel wavefront with tight 4-core producer-consumer write-sharing | Drives **multiplicity-weighted cache-miss error to `16.3%`** (vs. `8.96%` unweighted) | Per-thread `IPC` anchor cannot distinguish local capacity misses from cross-core `MESI` `RFO` invalidations |
| **Why Unweighted `LP+VB` (`9.0%`) `<` `LP` (`13.3%`)** | `LoopPoint` alone has `13.3%` miss err & `4.2%` IPC err across `18` top `RID`s | Unweighted `LP+VB` drops to `8.96%` miss err, **but weighted rises to `16.3%`** (`9.9%` IPC err) | **Opposite-sign error cancellation** between `LoopPoint` cluster bias and `VitaBeta` window bias (`§4.5.2`, p.63)! |
| **Wall-Clock Reporting Convention** | Compares detailed `SkyLakeCPU + Ruby MESI` timing cycles vs. full-program timing | Excludes one-time `KVM`/trace setup (amortized across $N \ge 2$ multi-core DSE sweeps) | Matches `LoopPoint` (`HPCA '22`) evaluation protocol directly |

**Key Visual Takeaway:** `PcCountTracker` micro-checkpoints compose orthogonally with `LoopPoint` (`23.9x` 7-app / `11.0x` 5-app speedup, `9.9%` IPC error), while cross-core `MESI` invalidations raise weighted miss error to `16.3%` (`LU` `37.5%`).

**Verbal Defense Response (`60–120s`):**

In four-core x86-64 full-system `gem5` booting Ubuntu 24.04 with OpenMP `NPB-A`, deleting bytes from a live binary would corrupt registers, guest `CR3` page tables, and `futex` barriers. Instead, after stripping non-deterministic `libgomp` and `pthread` spin-wait PCs via `/proc/PID/maps`, `VitaBeta` converts each `400M`-instruction `LoopPoint` region into `<PC, delta-inst>` micro-checkpoints. `gem5`'s `PcCountTracker` triggers a synchronized four-core switch into `SkyLakeCPU` and `Ruby MESI_Two_Level` timing following an explicit Stage 4 architectural warmup span before each timing window.

A `4x` pruning target delivers a `5.55x` intra-region geomean speedup—combining with `LoopPoint`'s `4.31x` for `23.91x` total speedup in Table 4.9 (`~24x`, correcting a `20.9x` prose typo on page 111)—because `LoopPoint` fixes `400M`-instruction regions: uniform `EP` and `FT` exhibit zero or one interior `PELT` shift and compress by `10.5x–16.8x`, whereas barrier-coupled `LU` and `BT` compress by `1.7x` (`11.0x` conservative 5-app geomean excluding `EP`/`FT`).

Candidly, checkpoint jumps lose long-range `2 MB` L2 and `MESI` directory state beyond local warmup, and per-thread IPC anchors miss cross-core `RFO` invalidations in wavefront `LU` (`37.5%` miss error). Unweighted `LP+VB` (`9.0%` vs. `13.3%` `LP`) reflects opposite-sign bias cancellation, whereas multiplicity-weighted miss error (`16.3%`, `9.9%` unweighted / `9.6%` weighted IPC error) captures true pruning cost.

---

## VitaBeta Q14: Limitations & Scope Boundaries of VitaBeta (`Pages 95, 98–99`)

**Committee Question:** Summarize the exact architectural regimes where single-anchor (`IPC`-only) `10x` `VitaBeta` breaks down—specifically core/ROB width changes, sub-tile cache sweeps (`16 KB`), `Server` `10x` `TLB` page-walk bursts (`30.5%–40.1%`), bandwidth-bound streaming tails, spin-lock multithreading, and whether multi-anchor supervision (`Eq. 4.2`) was empirically evaluated!

| Scope Boundary / Failure Mode | Root Physical Mechanism | Measured Error Impact | Verified Mitigation vs. Future Extension |
| :--- | :--- | :--- | :--- |
| **Core / `ROB` Width & `ISA` Sweeps** | Changing `512`-`ROB` or `6`-wide commit alters `MLP` hiding & Dim-12 $|\mathcal{G}_k|$ | Keep-list $\mathcal{M}^\star$ is **not** invariant across core pipelines (`§4.5.2`) | **Verified:** Re-run `1` fast `3.54h` no-prefetch Stage 1 pass per core width; reuse frozen `bfs-10` weights |
| **Sub-Tile Cache Cliff (`16 KB < 48 KB` Tile)** | Degenerate $m=0$ kernel keeps `1` contiguous prefix ($b_0=0$, `0` cuts); pruned hits become misses below tile | `>=64 KB` `L1D`: **`4.85%` IPC err** $\to$ `16 KB` `L1D`: rises to **`8.55%` IPC err** (`Page 94, 98a`) | **Verified:** Re-anchor when sweeping caches smaller than a discrete software-blocked inner-loop tile |
| **Cloud `Server` `10x` `TLB` Walks (`Fig. 4.8`)** | Sparse `GC`/`JIT` `4 KB` radix walks hardly dent `ROB` `IPC`; `BERTI` virtual vs. `Bingo`/`SPP` physical prefetches shift `STLB` | `10x` `TLB`-miss err **`30.5%–40.1%`** (`BERTI` `40.1%`, `Bingo` `30.5%`), yet **`IPC` err `<= 4.00%`** (`>99%` `STLB` hit rate!) | **Verified:** Restrict $\rho \le 4\times$ (`2.50%` Server `IPC`, `4.70%` cache-miss err) for `MMU`/`TLB` studies |
| **4-Core `MESI` Write-Sharing & Spin-Locks** | Per-thread `IPC` anchor misses cross-core `RFO` invalidations; `futex`/spin loops depend on timing | `NPB` weighted miss err **`16.3%`** (`LU` **`37.5%`**), `IPC` err **`9.9%`** (`Page 97, 98b`) | **Verified:** Strip `libgomp`/`pthread` spin PCs + keep $\rho \le 4\times$; spin-lock contention requires full timing |
| **Bandwidth-Bound Streaming Tails (`10x`)** | Unweighted replay ($N_{\mathrm{kept}}/C_{\mathrm{kept}}$) + cyclic `2 MB` `LLC` tag rotation across skipped sweeps | `126`-trace `BERTI` median is `2.51%`, while `bwaves`, `GemsFDTD`, `roms`, `mcf` reach **`10.8%–17.5%`** | **Verified:** Use $\rho \le 4\times$ (`3.18%` mean, `8.77%` whisker); importance-weighted window replay is future work |
| **Multi-Anchor Huber Loss (`Eq. 4.2`)** | $\sum_j \alpha_j \ell_\delta(\hat{y}^{(j)}, \tilde{r}^{(j)})$ over `IPC + TLB + Coherence` channels | **Formulated in `§4.3.1` only** — *all* Ch. 4 experiments used single-anchor `IPC` (`Eq. 4.1`)! | **Future empirical work** (candidly distinguished from verified $\rho \le 4\times$ mitigation!) |

**Key Visual Takeaway:** All Chapter 4 experiments use single-anchor `IPC` supervision (`Eq. 4.1`): keeping $\rho \le 4\times$ is the empirically verified fix for `Server` `TLB` walks and `MESI` sharing, while multi-anchor `Eq. 4.2` is formulated future work.

**Verbal Defense Response (`60–120s`):**

Let us separate empirically verified mitigations from formulated extensions across `VitaBeta`'s four scope boundaries. Every experiment in Chapter 4—all 126 `ChampSim` traces and all seven 4-core `gem5` `NPB` workloads—used single-anchor IPC supervision (`Eq. 4.1`). Multi-anchor Huber supervision in Equation 4.2 combining IPC, TLB, and coherence channels is formulated in Section 4.3.1 as a drop-in architectural extension, not an empirically evaluated ablation in this dissertation; our empirically verified mitigation for non-IPC subsystems is restricting compression to $\rho \le 4\times$.

On cloud `Server` workloads at ten-fold pruning (`Fig. 4.8`), sparse garbage-collection and JIT `4 KB` radix page walks barely dent ROB retirement rate and get pruned, raising relative TLB-miss error to `30.5%–40.1%`—differing across `BERTI` virtual versus `Bingo`/`SPP` physical-page prefetching—yet end-to-end `Server` IPC error stays `<= 4.00%` because `>99%` of translations hit in the `DTLB`/`STLB` (`2.50%` IPC and `4.70%` cache-miss error at `4x`).

On globally phase-free kernels ($\mathcal{C}=\emptyset$), Algorithm 4.1 retains one prefix from $b_0 = 0$, staying accurate (`4.85%` at `>=64 KB` L1D) unless L1D shrinks below a software tile (`8.55%` at `16 KB`), alongside our core-width, streaming-tail (`<17.5%`), and spin-lock/`MESI` boundaries.

---

## VitaBeta Q15: Cross-Chapter Comparison of VitaBeta vs. GPUsim & Tab-RD (`Pages 99–100`)

**Committee Question:** Stepping back across all `770` workloads (`625` `GPUsim` + `12` `Tab-RD` + `133` `VitaBeta`), what general architectural law dictates when to use deterministic next-event algebra (`GPUsim`), neuro-symbolic generative synthesis (`Tab-RD`), or ROB-anchored phase-window pruning (`VitaBeta`)—and how do their ML roles, amortization break-even points $n_{\mathrm{break}}$, and shared blind spots compare?

| Comparison Axis | Part I: `GPUsim` (`Ch. 5`, ISCA Sub.) | Part II: `Tab-RD` (`Ch. 3`, MEMSYS '23 Best Paper) | Part III: `VitaBeta` (`Ch. 4`, TACO Sub.) |
| :--- | :--- | :--- | :--- |
| **Observability & Hardware Coupling** | In-house `SASS` trace; **non-speculative** `23-bit` scoreboards + `BAR.SYNC` warp coupling | **IP-censored firewall** (raw binary/trace cannot leave proprietary cluster) | In-house trace/checkpoint; **deeply speculative `512`-`ROB`** + `>80%` redundant steady loops |
| **Granularity-Matched Mattson Locality** | Coupled `(128B-line tag, 4x32B sector)` bottleneck `RD` + coalesced burst clock $V_t = V_{t-1} + b_t$ | Explicit `64`-slot `64B` `LRU` stack (`Path 1`, `94.7%` finite reuses) + byte fallback (`Path 0`) | `12-D` instruction `64B` stack `RD`/stride + `ROB` retirement-window conservation (`Eq. 4.5`) |
| **Exact Role of Machine Learning** | **Zero ML** — exact algebraic readiness horizon $\tau_{\mathrm{ready}}$ (`0.00%` intra-SM jump drift) | **Generative sequence prior (`6`-layer `GPT-2`)** over `(Op, Size, PC, Addr, RD)` | **Inverse `ROB` stall disaggregation** (`ImputeFormer` `0.50h` GPU — or **`0`-ML `1D-TV`**!) |
| **Upfront Setup & Break-Even $n_{\mathrm{break}}$** | `1` `NVBit` pass (`10.2 min`); **$n_{\mathrm{break}} = 1$** (faster than `1` `Accel-Sim` run + `21`-pt `MRC` free!) | `2h 44m` `A100` `GPT-2` training/trace; **$n_{\mathrm{break}} \ge 60\text{--}100$** uncore `gem5` configs | `4.92h` neural / `4.42h` CPU setup per `500M` slice; **$n_{\mathrm{break}} = 2$** (`4.08x` net at $N=4$) |
| **Validated Speedup & Core Fidelity** | **`21.3x`** (`552.6 KIPS`, `625` workloads); `7.9%–8.6%` cycle MAPE, `0.34–0.84 pp` `MRC` MAE | **`10x`** (`10M -> 1M`, `12` `SPEC17`); `0.020` small-`L1` MAE (`6.2x` `<` `HRD`), `12.0%` `DDR3` lat err | **`9.23x`** (`126` 1-core, `3.46%–5.47%` IPC, $\tau=1.00$ pref) · **`23.9x`** (`7` 4-core `gem5`, `9.9%` IPC) |
| **Multiplicative Composition & Blind Spot** | Composes with `VitaBeta` **`CTA`-wave `AR(1)-PELT` pruning** (`100x+` LLM prefill target, `Ch. 6`) | Blind to `>4 KB` stack depth ($\mathrm{RD} > 64$) & uniform $\Delta\mathrm{IC}=1$ burst spacing (`+12.0%` lat bias) | Shared dissertation boundary: **unanchored system state** (`Async TMA` / $\Delta\mathrm{IC}$ / `TLB` & `MESI` `RFO`) |

**Key Visual Takeaway:** Observability and speculation dictate the tool: algebraic next-event jumping for non-speculative GPUs ($n_{\mathrm{break}}=1$), neuro-symbolic `GPT-2`+stack for firewalled uncore ($n_{\mathrm{break}} \ge 60$), and `ROB`-anchored pruning for speculative CPUs ($n_{\mathrm{break}}=2$).

**Verbal Defense Response (`60–120s`):**

Across all 770 evaluated workloads, two physical axes govern which simulation paradigm an architect should deploy: trace observability and execution speculation. When traces are observable in-house and hardware is non-speculative—such as SIMT GPUs with `23-bit` SASS scoreboards, or systolic TPUs and NPUs—local readiness horizons are exact algebraic functions of issue timestamps. Machine learning is unnecessary: `GPUsim` jumps across stall cycles with `0.00%` local drift and pairs online `HOTL` with a coalesced burst clock $V_t = V_{t-1} + b_t$, breaking even on the very first run ($n_{\mathrm{break}} = 1$) at `21.3x` speedup.

When proprietary workloads sit behind a corporate IP firewall, deterministic replay is impossible: `Tab-RD` pairs a causal `GPT-2` sequence prior with a live `64`-slot Mattson LRU stack, spending `2h 44m` on an A100 to break even across `60+` external uncore sweeps (`6.2x` lower small-L1 error than `HRD`). When traces are observable on a speculative `512`-entry ROB CPU where `>80%` of instructions repeat warm loops, `VitaBeta` recovers stall shifts via `ImputeFormer` or `0`-GPU `1D-TV` plus `AR(1)-PELT`, breaking even at $n_{\mathrm{break}} = 2$ (`9.23x` 1-core, `23.9x` 4-core `gem5`).

Furthermore, `VitaBeta`'s `PELT` pruning composes multiplicatively across GPU `CTA` waves atop `GPUsim` (`Ch. 6`), while all three pillars share one candid boundary whenever unanchored system state (`Async TMA`, $\Delta\mathrm{IC}$ bursts, or `MESI`/`TLB` traffic) dominates timing.
