# Category III — Basic Concepts Q&A: 70 Foundational Computer-Architecture, Locality, ML & Statistics Concepts in 16 Audit Modules

> **Scope of This File:** Compiles **all `70/70` foundational defense concepts (`Q1–Q70`)** from textbook computer architecture, binary instrumentation, simulation theory, cache/memory systems, modern GPU microarchitecture, quantitative locality theory, sequence machine learning, and statistical optimization into **`16` self-explanatory Committee Concept Modules (`C1–C16`, `2` modules per domain $\times$ `8` domains)**. Keep separated from Category I real human-asked questions ([`01_HUMAN_DETERMINED_QA.md`](./01_HUMAN_DETERMINED_QA.md)) and Category II slide-by-slide self-reviewed defense Q&As ([`02_OPENING_AND_SYNTHESIS_SELF_QA.md`](./02_OPENING_AND_SYNTHESIS_SELF_QA.md), [`02a_GPUSIM_DEFENSE_QA.md`](./02a_GPUSIM_DEFENSE_QA.md), [`02b_TABRD_DEFENSE_QA.md`](./02b_TABRD_DEFENSE_QA.md), [`02c_VITABETA_DEFENSE_QA.md`](./02c_VITABETA_DEFENSE_QA.md)).
> **Format (`2`-Slide Beamer Parity via [`slides/03-basic-concepts-qa.tex`](./slides/03-basic-concepts-qa.tex)):** Every module pairs **(1) Examiner Foundational Question**, **(2) Self-Explanatory Comparison Table (`4–5` closely paired concepts covering every `Q#`)**, and **(3) Full `60–120s` Stage-Ready Verbal Answer (`~170–210` spoken words across `3` natural paragraphs)**.

---

## Complete `70/70` Concept-to-Module Coverage Map (`Q1–Q70` $\to$ `C1–C16`)

| Domain | Module | Core Scope | Exact `Q1–Q70` Concepts Covered (`Zero Omissions`) |
| :--- | :--- | :--- | :--- |
| **1. Binary Instrumentation & Telemetry** | **`C1`** | Dynamic Binary Instrumentation vs. Hardware `PMU`s | `Q1` (`Intel Pin`), `Q2` (`DBI`/Static/Compiler/`PMU`/Emulator), `Q3` (`NVBit` Trampolines), `Q4` (`NCU` `PMU` Replay), `Q5` (`nsys` vs. `NCU`) |
| **1. Binary Instrumentation & Telemetry** | **`C2`** | Native `SASS`, Probes, Clock Locking & `RTL` | `Q6` (`PTX` vs. `SASS` & `cuobjdump`), `Q7` (`VA` vs. `PA`), `Q8` (`clock64()` $L$ vs. `II`), `Q9` (`DVFS` & `-lgc`), `Q10` (`RTL` vs. Pre-`RTL`) |
| **2. Simulation Taxonomy** | **`C3`** | Simulation Engines, OS Modes & Parallel `PDES` | `Q11` (Trace/Exec & Cycle/`DES`), `Q12` (Functional/Timing & Warming), `Q13` (`SE` vs. `FS`), `Q18a` (Conservative vs. Optimistic `PDES`), `Q19` (`KIPS` vs. `IPC`) |
| **2. Simulation Taxonomy** | **`C4`** | Lookahead $\Delta$, Phase Sampling & Open/Closed Replay | `Q14` (Open vs. Closed Loop & `Ramulator 2`), `Q15` (`SimPoint` `BBV`), `Q16` (`BarrierPoint` & `LoopPoint`), `Q17` (`SMARTS`), `Q18b` (Lookahead $\Delta$), `Q20` ($N_{\mathrm{break}}$) |
| **3. Out-of-Order CPU** | **`C5`** | Iron Law, Renaming, `ROB` Commit & `LSQ` Forwarding | `Q21` (`OoO` Exec vs. In-Order Commit), `Q22` (`RAT`/`PRF` vs. `WAR`/`WAW`), `Q23` (`RS`/`ROB`/`LSQ`), `Q24` (`HoL` `ROB` Blurring), `Q30` (`IPC`/`CPI` Iron Law) |
| **3. Out-of-Order CPU** | **`C6`** | Branch Prediction, `MLP`, Radix `PTW` & Prefetchers | `Q21c` (Wrong-Path Cache Effects), `Q25` (`MLP` vs. Pointer Chasing), `Q26` (`BTB` & `TAGE-SC-L`/`GHR`), `Q27` (`SPP`/`Bingo`/`BERTI`), `Q28` (`TLB` & `4`-Level `PTW`) |
| **4. Cache & Memory** | **`C7`** | `3C`s, `VIPT`, Replacement, Sectored Lines & `MSHR`s | `Q31` (Set Indexing), `Q32` (`3C`s + Coherence), `Q33` (`VIPT` `4 KiB/way`), `Q34` (`MSHR` Merge/Stall), `Q35` (`128B`/`4x32B` Sectors), `Q38` (`LRU`/`PLRU`/`SRRIP`/`.EF`) |
| **4. Cache & Memory** | **`C8`** | Write Policies, Inclusion, Coherence & `DRAM` Physics | `Q29` (`MESI` Snoop vs. Directory), `Q36` (`RFO` vs. `Write-Validate`), `Q37` (Write-Back & Incoherent GPU `L1`), `Q39` (`Inclusive`/`NINE`/`Exclusive`), `Q40` (`SRAM`/`DRAM` & `DDR5`/`GDDR7`/`HBM3e`) |
| **5. GPU Architecture** | **`C9`** | `SIMT` Warps, `256 KiB` Occupancy, `SASS` Stalls & Spills | `Q41` (`SIMT` Mask & `WARPSYNC`), `Q42` (`Grid/CTA/Warp` $\leftrightarrow$ `GPC/SM/SMSP`), `Q43` (`0c` Warp Switch vs. `SMT`), `Q44a` (`4`-Bit Stalls & `B0..B5` `DEPBAR`), `Q45` (`Local Memory` Trap & `II` vs. $L$) |
| **5. GPU Architecture** | **`C10`** | Banking, $\mathbb{F}_2$ Swizzling, `L1TEX`, `TMA` & Tensor Cores | `Q44b` (`2`-Bank `RRF` & `.reuse` `RFC`), `Q46` (`32`-Bank `SMEM` & `XOR` Swizzle), `Q47` (`HMMA`/`WGMMA` & `BF16`/`FP8`/`NVFP4`), `Q48` (`LDGSTS` vs. `TMA`+`mbarrier`), `Q49` (`CUTLASS`/`FlashAttention`/`FlashInfer`), `Q50` (`BAR.SYNC` vs. `MEMBAR.GL`) |
| **6. Quantitative Locality** | **`C11`** | Stack Inclusion, `RD` vs. `RT` & Window Footprint Slope | `Q51` (Temporal vs. Spatial Locality), `Q52a` (Mattson Stack Inclusion), `Q53` (Belady's Anomaly), `Q54` ($\mathcal{O}(\log M)$ `RD` vs. $\mathcal{O}(1)$ `RT` & No-$K\times$ Strawman), `Q55a` ($fp(w)$ & Denning Slope $\Delta fp$) |
| **6. Quantitative Locality** | **`C12`** | `HOTL` Inversion, Coupled Sectored `RD` & Set Projection | `Q52b` (`HRD` vs. Coupled Theorem 5.5.1), `Q55b` (`HOTL` Fill-Time $vt(c)=fp^{-1}(c)$), `Q56` ($fp(w)$ Concavity, Boundaries & Jensen Gap), `Q32b` (Smith Binomial/Poisson Set Projection) |
| **7. ML & Sequence Models** | **`C13`** | Causal `GPT-2`, Tokenization & Masked Imputation | `Q57` (Causal `GPT-2` vs. Bidirectional `ImputeFormer`), `Q58` ($\mathcal{O}(W^2)$ vs. $\mathcal{O}(WK)$ Router Attention), `Q59` (Why `CTGAN`/`TVAE` Fail), `Q60` (Cross-Entropy, Teacher Forcing, Exposure Bias & Decimal Byte Sensitivity) |
| **7. ML & Sequence Models** | **`C14`** | `z`-Score Transfer, Neuro-Symbolic Stacks & Surrogates | `Q61` (`SSL` Masking & `bfs-10` Zero-Shot vs. Fine-Tuning), `Q62` (Huber vs. `MSE`/`MAE`), `Q65a` (`z`-Score Domain Adaptation), Hybrid `GPT-2` + `64`-Slot `LRU` Stack, `Ithemal`/`Concorde` Surrogates vs. Input Compression |
| **8. Optimization & Stats** | **`C15`** | `1D-TV`, `AR(1)-PELT` & `ScaleAndMerge` Bisection | `Q63` (Convex `1D-TV` & Condat $\mathcal{O}(L)$ Taut-String vs. Moving Average), `Q64` (`PELT` $\mathcal{O}(L)$ Pruning, `AR(1)` Whitening & `BIC` $C\log L$), `Q65b` ($\log_2(1+\mathrm{RD})$, Sentinel Cap & $+\varepsilon$ Guard), `ScaleAndMerge` Bisection |
| **8. Optimization & Stats** | **`C16`** | Means, `%` vs. `pp` Traps, Amortization & `Rust` Engine | `Q66` (`GM`/`HM`/`AM`, `WMAPE`, `P50`/`P90`), `Q67` (`pp` `MAE` vs. `%` `APE`, Zero-Denominator Trap & Pearson $r$ vs. Spearman $\rho$), `Q68` (Calibration/Ablation/Zero-Leakage & Fig. 5.9 `HOTL` Note), `Q69` (Benchmark Suites), `Q70` (`Rust` `SoA` + `PDES`), `Q20` ($n_{\mathrm{break}}$) |

---

## Domain 1 · Binary Instrumentation, Profiling & Hardware Telemetry (`Q1–Q10`)

### Foundations C1 (`Q1–Q5`): Binary Instrumentation vs. Hardware `PMU`s

#### 1. Examiner Foundational Question
> *"How do dynamic binary instrumentation frameworks (`Intel Pin`, `NVBit`) differ physically from compiler passes, static binary rewriters, full-system emulators, and hardware `PMU` profilers (`Nsight Compute`, `Nsight Systems`)?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q1`: `Intel Pin` (`CPU DBI`)** | Intercepts `x86-64` basic blocks in Ring 3 right before execution and `JIT`-compiles C++ Pintool callbacks into a software code cache (`2×–20×` slowdown). | Needs zero source code and leaves binaries untouched on disk, but records user-space virtual addresses and zero silicon clock cycles. | Captures `10M`-row memory traces (`Tab-RD`, Ch. 3) and `500M`-instruction `ChampSim` / `SimPoint` slices (`VitaBeta`, Ch. 4). |
| **`Q2`: Profiling Taxonomy** | Spans compiler passes (`LLVM`, `1.2×–5×`), static rewriters (`BOLT`, `1.1×–3×`), `DBI` (`Pin`/`NVBit`, `2×–30×`), `PMU`s (`perf`/`NCU`), and `ISA` emulators (`QEMU`, `10×–50×`). | Compiler passes need source; static rewriters miss `dlopen`/`JIT` code; `QEMU` sees Ring-0 `OS` state; only `PMU`s read physical silicon cycles. | Separates functional address/instruction capture (`DBI`) from physical cycle ground truth (`PMU`s). |
| **`Q3`: `NVBit` (`GPU SASS DBI`)** | Intercepts CUDA driver `cuModuleLoad` on the host, clones compiled `SASS`, and patches target instructions with trampoline jumps to injected device functions. | GPUs lack an on-`SM` `OS` to run a live `JIT` compiler; streams `32`-lane active masks and runtime `64`-bit pointers back over host-pinned memory. | `GPUsim` frontend (`~3.8 h` once per suite, Ch. 5) resolves dynamic paged `KV`-cache addresses that static tools cannot see. |
| **`Q4`: `Nsight Compute` (`NCU`)** | Reads physical on-chip `PMU` counter registers wired directly into `SM` pipes, `L1TEX`, `L2` slices, and `DRAM` controllers at native silicon speed. | **Trap:** Not a `DBI` trace generator! Scarce counter registers force multiplexing—saving memory and **replaying each kernel `15–40` times** (`17 h` / `625` workloads); unusable pre-silicon. | Supplies hardware cycle, stall, and sector-miss ground truth across `RTX 3090 Ti` (`SM86`) and `RTX 5090` (`SM120`) in Ch. 5. |
| **`Q5`: `Nsight Systems` (`nsys`)** | Low-overhead system-wide timeline profiler tracing CPU threads, CUDA runtime calls, `PCIe`/`NVLink` transfers, and multi-kernel stream overlap in real time. | Zero kernel serialization or replay, so end-to-end overlap stays intact, but it cannot inspect intra-`SM` scoreboard stalls or cache-sector misses. | Pinpoints *which* kernel bottlenecks `LLM` serving before `NCU` (or pre-`RTL` `GPUsim`) diagnoses *why* that kernel stalls. |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Dynamic binary instrumentation, or DBI, rewrites machine code in memory at runtime without requiring source code or altering executables on disk. On x86-64 CPUs, Intel Pin intercepts basic blocks right before execution and uses an internal just-in-time compiler to splice C++ Pintool callbacks into a software code cache at a two-to-twentyfold slowdown. That makes DBI strictly more general than compiler passes, which require recompiling source code, and static binary rewriters like BOLT, which miss dynamically loaded libraries and JIT-generated code, while staying faster than full-system ISA emulators like QEMU.

On NVIDIA GPUs, Streaming Multiprocessors have no on-chip operating system to run a dynamic JIT compiler. Instead, NVBit intercepts CUDA module loads on the host, clones the compiled SASS binary, and patches target instructions with trampoline jumps to device functions that stream 32-lane warp active masks and 64-bit effective addresses. By contrast, NVIDIA Nsight Compute is not a binary-instrumentation trace generator: it reads physical hardware Performance Monitoring Unit counters wired into silicon, taking seventeen hours across our 625 workloads only because limited counter registers force fifteen to forty kernel replays, whereas Nsight Systems traces multi-kernel CPU-GPU timelines in real time without replay.

Across this dissertation, Intel Pin captures single-core user-space traces in Chapters 3 and 4, NVBit captures exact post-Volta SASS traces—including runtime paged KV-cache pointers—once in under four hours in Chapter 5, and Nsight Compute supplies physical silicon validation ground truth.

---

### Foundations C2 (`Q6–Q10`): Native `SASS`, `clock64()` Probes, Clock Locking & `RTL`

#### 1. Examiner Foundational Question
> *"Why must pre-`RTL` architectural simulators target native `SASS`, physical page frames where needed, standalone `clock64()` probes, and locked GPU clocks—and where do they sit relative to `Verilog` `RTL`?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q6`: `PTX` vs. Native `SASS`** | `PTX` is an architecture-independent virtual `ISA` with infinite virtual registers; `ptxas` compiles it to physical `SASS` (`R0..R255` + `23`-bit control words, disassembled via `cuobjdump -sass`). | Simulating `PTX` (`GPGPU-Sim` PTX mode) misses real register pressure, `LDL`/`STL` local-memory spills, instruction reordering, and `.EF` cache eviction hints. | Native `SASS` execution in `GPUsim` avoids `40%–75%` `PTX`-level cache and `IPC` errors on `SM86`/`SM120` (Ch. 5). |
| **`Q7`: Virtual vs. Physical Addr** | Ring-3 `Pin` records virtual addresses sharing identical `4 KiB` page offsets (`bits [11:0]`) and `64B` line offsets (`bits [5:0]`) with physical frames. | `VA` preserves `VIPT` `L1` indexing and single-process `LRU` `RD`, but omits `OS` page coloring, multi-process `LLC` contention, radix page walks, and `DRAM` bank hashing. | Motivates pairing user-space `ChampSim` (`126` traces) with full-system Linux `gem5` page tables on `4`-core `NPB` (Ch. 4). |
| **`Q8`: `clock64()` Micro-Probes** | Reads the `SM`'s `64`-bit `%clock64` (`CS2R`) register: dependent chains (`x = fma(x,a,b)`) isolate pipeline **latency** $L$; unrolled independent ops isolate **initiation interval (`II`)**. | Conflating end-to-end latency $L$ (`4c`) with reciprocal throughput `II` (`1–2c`) mispredicts single-warp dependency stalls versus multi-warp pipe saturation. | `42` standalone `clock64()` probes calibrate `L1 = 32/33c`, `SMEM = 20/29c`, and `L2 = 160/210c` once with zero benchmark leakage (Ch. 5). |
| **`Q9`: `DVFS` & Clock Locking** | `GPU Boost` opportunistically scales `SM` core clock (`MHz`) with temperature and power draw while off-chip `DRAM` latency stays anchored in fixed nanoseconds (`~190 ns`). | **Trap:** If a cool run boosts `SM` frequency by `+20%`, fixed `190 ns` `DRAM` refills span **`+20%` more `SM` clock cycles**, distorting silicon `IPC` ground truth! | Locking clocks via `nvidia-smi -lgc` (`1350 MHz` `SM86`, `2925 MHz` `SM120`) cuts Ampere `IPC` discrepancy from `16.50%` to `9.20%` (Ch. 5). |
| **`Q10`: `RTL` vs. Pre-`RTL` Sim** | `RTL` (`Verilog`/`SystemVerilog` via `Verilator`/`VCS`) evaluates every flip-flop, wire, and multiplexer per clock edge at `10–1,000 cyc/s` ($10^5\text{–}10^6\times$ slower than silicon). | `RTL` requires months of engineering and cannot run billion-instruction suites; pre-`RTL` C++/Rust models queues, tags, and scoreboards at `30–555 KIPS`. | Positions `Tab-RD`, `VitaBeta`, and `GPUsim` to narrow $10^2\text{–}10^3$ microarchitectural candidates down to `2–3` before `RTL` freeze. |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Accurate pre-RTL simulation requires anchoring both instruction semantics and physical time to real hardware boundaries. On NVIDIA GPUs, PTX is a virtual intermediate representation with unlimited registers, whereas native SASS—inspected via cuobjdump—captures real register allocation, local-memory spill loads and stores, 23-bit scheduling headers, and cache eviction hints whose omission in PTX simulation swings accuracy by forty to seventy-five percent. Similarly, on CPUs, Ring-3 virtual addresses share the lowest twelve page-offset bits with physical addresses—preserving L1 indexing and single-process reuse distance—whereas OS page coloring, radix page walks, and multi-core LLC banking require physical frames.

Measuring physical hardware timing demands two strict microbenchmarking controls. First, wrapping the SM's 64-bit clock64 register around dependent instruction chains isolates single-instruction latency L, whereas unrolling independent instructions saturates issue pipes to measure initiation interval II. Second, dynamic voltage and frequency scaling under GPU Boost shifts SM core clocks with temperature while off-chip DRAM latency remains fixed in nanoseconds, stretching DRAM stalls in SM cycles unless core clocks are locked via nvidia-smi.

These disciplines position pre-RTL simulators cleanly above Verilog RTL, which runs five to six orders of magnitude slower than silicon. In Chapter 5, forty-two standalone clock64 probes calibrate GPUsim with zero benchmark leakage and clock locking cuts Ampere IPC error from 16.50 to 9.20 percent, while Chapter 4 complements virtual-address ChampSim with full-system gem5.

---

## Domain 2 · Architectural Simulation Taxonomy (`Q11–Q20`)

### Foundations C3 (`Q11–Q13, Q18a, Q19`): Simulation Engines, OS Modes & Parallel `PDES`

#### 1. Examiner Foundational Question
> *"How do functional versus timing simulators, trace-driven versus execution-driven frontends, `SE` versus `FS` OS modes, cycle-by-cycle versus next-event `DES`, and conservative versus optimistic `PDES` trade off host speed against microarchitectural fidelity?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q12`: Functional vs. Timing** | Functional emulators (`QEMU`, `Spike`, `10–100 MIPS`) compute architectural values only; timing simulators (`30–180 KIPS`) model pipeline, cache, and `DRAM` stall cycles. | **Functional warming** updates caches, `TLB`s, and branch predictors across skipped regions so short timing windows do not start with cold hardware tables. | Explains why naive cold `1M` sub-slicing (`Re-SimPoint`) incurs `26.4%` `IPC` error on `2 MiB` `LLC`s without warm state (Ch. 4). |
| **`Q11a`: Trace vs. Exec-Driven** | Trace-driven engines (`ChampSim`, `Accel-Sim`, `GPUsim`) replay pre-recorded streams; execution-driven engines (`gem5`, `Sniper`) execute live program binaries. | Trace replay skips functional decode/value math for high speed, but cannot alter spin-lock iteration counts or fetch speculative wrong-path instructions. | Motivates validating `VitaBeta` on both trace-driven `ChampSim` (`126` traces) and live execution-driven `gem5` (Ch. 4). |
| **`Q13`: `SE` vs. `FS` OS Mode** | `Syscall-Emulation (SE)` forwards user-space Linux syscalls (`mmap`, `read`) to the host OS; `Full-System (FS)` boots an unmodified Ring-0 Linux kernel on simulated cores. | `SE` omits kernel traps, scheduler interrupts, hardware radix page walks, and OS page allocation; `FS` models full `OS` + multi-core `Ruby` directory coherence. | Chapter 4 validates `LoopPoint + VitaBeta` in `4`-core `Skylake` `gem5 FS` mode (`Ubuntu 24.04` + `Ruby MESI`, `23.9×` speedup). |
| **`Q11b, Q19`: Cycle vs. `DES` & `KIPS`** | Cycle-stepped engines tick $\Delta t = 1$ every clock; next-event `DES` jumps directly to earliest wakeup $t_{\mathrm{next}}$. `KIPS`/`MIPS` = host speed; `IPC` = target chip throughput. | **Trap:** Never confuse host simulator `KIPS` with target silicon `IPC`! When `78.5%–80.7%` of GPU `SM` cycles stall on `DEPBAR`/`BAR.SYNC`, $\Delta t = 1$ wastes `~80%` of host CPU cycles. | `GPUsim` next-event jumping reaches `555 KIPS` (`21.3×` over cycle-stepped `Accel-Sim`'s `26–54 KIPS`) with `0.00%` local jump drift (Ch. 5). |
| **`Q18a`: Conservative vs. Optimistic `PDES`** | Parallel `DES` across host threads preserves event causality ($t_1 \le t_2$): **Conservative** (`Chandy-Misra-Bryant`) advances within safe bounds; **Optimistic** (`Time Warp`) speculates and rolls back. | Optimistic state checkpointing and anti-message rollbacks thrash host memory across `170` `SM`s; distributed `CMB` floods links with empty *null messages*. | `GPUsim` runs `12`-thread conservative `PDES` over a shared-memory central heap reading global $t_{\min}$ directly with **`0` null messages** (Ch. 5). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Architectural simulation separates where instructions come from, what privilege rings execute, and how simulated time advances. Functional emulators like QEMU compute architectural register and memory values at tens of millions of instructions per second with zero stall modeling, whereas cycle-level timing simulators run thousands of times slower—measured in host KIPS rather than simulated-silicon IPC—and often rely on functional warming to keep caches and predictors warm across skipped regions. Independently, execution-driven simulators like gem5 run live binaries in either user-space Syscall-Emulation mode or Ring-0 Full-System Linux mode, while trace-driven engines replay recorded streams deterministically.

Along the time-progression axis, cycle-stepped engines increment time by one tick on every clock, wasting massive host compute polling empty queues whenever cores stall on memory or synchronization barriers. Next-event discrete-event simulation instead jumps directly to the earliest state-changing timestamp. When parallelized across host CPU threads under Parallel Discrete-Event Simulation, optimistic Time Warp executes speculatively and rolls back state on causality violations, whereas conservative PDES advances strictly within a proven cross-component latency bound.

These design axes directly govern Chapters 4 and 5. Chapter 4 validates VitaBeta across both trace-driven ChampSim and Full-System multi-core gem5, while Chapter 5 exploits GPUs' 78.5-to-80.7 percent all-warp stall fraction via next-event jumping and 12-thread shared-memory conservative PDES—eliminating Chandy-Misra-Bryant null messages to reach 555 KIPS, 21.3 times faster than Accel-Sim.

---

### Foundations C4 (`Q14–Q18b, Q20`): Lookahead Window $\Delta$, Phase Sampling & Open/Closed-Loop Replay

#### 1. Examiner Foundational Question
> *"What physical bounds govern parallel `PDES` lookahead $\Delta$ and `DSE` amortization $N_{\mathrm{break}}$, how do `SimPoint`, `BarrierPoint`/`LoopPoint`, and `SMARTS` sample program phases, and why does open-loop trace injection produce microsecond `DRAM` latencies?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q18b, Q20`: Lookahead $\Delta$ & $N_{\mathrm{break}}$** | Conservative `PDES` simulates $[t_{\min},\, t_{\min} + \Delta]$ concurrently where $\Delta = L_{\min} > 0$ is the physical cross-core latency floor; $N_{\mathrm{break}} = \lfloor T_{\mathrm{prep}}/(T_{\mathrm{base}}-T_{\mathrm{fast}})\rfloor + 1$. | Choosing $\Delta > L_{\min}$ violates cross-`SM` `L2` causality; quoting single-run replay speedup without $T_{\mathrm{prep}}$ hides multi-run `DSE` break-even economics. | `GPUsim` uses exact `160c`/`210c` `XBAR`+`L2` minimum RTT ($\Delta$, $N_{\mathrm{break}} = 1$, Ch. 5); `VitaBeta` breaks even at $N \ge 2$ configs (Ch. 4). |
| **`Q15`: `SimPoint` `BBV` Clustering** | Profiles Basic-Block Vector (`BBV`) execution-count fingerprints per `100M–500M` slice, random-projects, runs $k$-means, and weights $\mathrm{CPI} = \sum_{k=1}^K w_k \mathrm{CPI}_k$. | Compresses multi-billion-instruction runs into standalone slices, yet each exported slice still spans `100M–500M` instructions (`~5.0 h` per `ChampSim` run). | Supplies the `126` standalone `500M`-instruction macro-slices compressed an additional **`9.23×`** inside each slice by `VitaBeta` (Ch. 4). |
| **`Q16`: `BarrierPoint` & `LoopPoint`** | Multi-threaded barrier spin-waits (`omp_barrier`) inflate dynamic instruction counts when timing shifts; `BarrierPoint` syncs at barriers and `LoopPoint` aligns on loop iterations while filtering spin `PC`s. | Single-thread `SimPoint` breaks on `OpenMP` by clustering useless spin loops; `LoopPoint` (`HPCA '22`) restores determinism but still simulates `400M`-instruction regions. | `VitaBeta` prunes *inside* `400M` `LoopPoint` regions on `4`-core `gem5` (`4.31× × 5.55× = 23.91×` total speedup, Ch. 4). |
| **`Q17`: `SMARTS` Micro-Sampling** | Systematically times tiny `1,000`-instruction micro-windows every `1M` instructions while running continuous functional cache/branch warming across all trillions of instructions. | Requires a tightly coupled dual-mode full-program emulator; cannot accelerate pre-distributed `ChampSim` traces or run slices embarrassingly in parallel. | `VitaBeta` operates offline on standalone traces with zero functional warmer by splicing contiguous transition windows in program order (Ch. 4). |
| **`Q14`: Open- vs. Closed-Loop** | **Closed-loop** (`ChampSim` + cycle-accurate `Ramulator 2` `DDR5` bank FSMs) stalls fetch when `ROB`/`MSHR`s fill (Little's Law); **open-loop** (`gem5 TrafficGen`) injects on fixed schedule. | **Trap:** Unloaded `DDR3` is `~50 ns`, yet open-loop `TrafficGen` hits **`~32.5 us`** under high small-`L1` miss rates because unthrottled requests queue hundreds deep near bandwidth saturation! | Explains Ch. 3's microsecond open-loop contention stress test (`Tab-RD`) versus Ch. 4's closed-loop `ROB` + `Ramulator 2` timing. |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Parallel lookahead and phase sampling both rely on strict physical invariants. In conservative PDES, worker threads can simulate safe windows of width Delta past the global earliest timestamp only up to the minimum physical latency between parallel cores—such as the 160-to-210-cycle crossbar and L2 hit floor separating SMs in GPUsim. Similarly, by Amdahl's law, any one-time trace capture or profiling setup T-prep pays off across a design-space sweep once candidate count N reaches break-even N-break, which sits at just one to two configurations in GPUsim and VitaBeta.

To compress trillion-instruction CPU workloads, SimPoint clusters Basic Block Vectors via k-means into weighted 100-to-500-million-instruction slices. On multi-threaded OpenMP workloads, cache-timing shifts change how many millions of spin instructions execute inside barriers, so BarrierPoint and LoopPoint align sampling on synchronization or deterministic loop boundaries while stripping spin PCs. Unlike SMARTS—which times 1,000-instruction micro-windows every million instructions using a continuous full-program functional warmer—VitaBeta prunes redundant steady-state loops offline inside standalone SimPoint and LoopPoint regions for an extra 9.23-to-5.55-fold speedup.

Finally, examiners often ask why Chapter 3's gem5 TrafficGen reports 32.5-microsecond DDR3 read latency when physical DRAM takes 50 nanoseconds: open-loop trace injection lacks ROB backpressure, queuing hundreds of bursts near bandwidth saturation, whereas Chapter 4's closed-loop ChampSim plus Ramulator 2 bounds in-flight misses via Little's law.

---

## Domain 3 · Out-of-Order CPU Microarchitecture (`Q21–Q30`)

### Foundations C5 (`Q21–Q24, Q30`): Speculative Out-of-Order Core Pipeline

#### 1. Examiner Foundational Question
> *"How do the `IPC`/`CPI` Iron Law, register renaming (`RAT`/`PRF`), out-of-order `RS` issue, `LSQ` store-to-load forwarding, and strict in-order `ROB` retirement work together—and why does `ROB` commit blur individual instruction stalls?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q30`: `IPC`/`CPI` Iron Law** | $T_{\mathrm{CPU}} = I \times \mathrm{CPI} \times T_{\mathrm{clk}}$ where $\mathrm{CPI} = C/I = 1/\mathrm{IPC}$. | **Trap:** Across equal-instruction slices ($I = 500\text{M}$), total cycles add linearly ($\sum C_k$), so true aggregate `IPC` is the **Harmonic Mean of `IPC`** (= reciprocal of Arithmetic Mean `CPI`), never unweighted Arithmetic Mean `IPC`! | Governs fixed-instruction `500M` `ChampSim` slice aggregation and `CPI` weighting across Ch. 4. |
| **`Q21a, Q23a`: `OoO` Pipeline** | `Fetch -> Decode -> Rename -> Dispatch -> RS Issue (OoO) -> Execute -> ROB Commit (In-Order)`: `RS` (`~60–160` entries) wakes ready instructions dynamically as operand tags broadcast. | Hides long cache/ALU stalls by executing younger independent ops out of order while isolating speculative execution from architectural state. | Baseline `6`-wide retire, `512`-entry `ROB` Sunny Cove-class core modeled in `ChampSim` and `Skylake` `gem5` (Ch. 4). |
| **`Q22`: Register Renaming (`RAT`/`PRF`)** | Maps `16` architectural register names (`rax..r15`) onto a large Physical Register File (`PRF`) via the Register Alias Table (`RAT`) on every destination write. | Eliminates false anti-dependencies (**`WAR`**) and output dependencies (**`WAW`**) completely; among register hazards, **only true `RAW` data chains** remain! | Explains why deleting individual stable loads (`Constable` trace filter) breaks `RAW` wakeup chains (`5.88%` `IPC` drift, `<1.08×` speedup, Ch. 4). |
| **`Q21b, Q24`: `ROB` & `HoL` Blurring** | Circular `ROB` (`256–512` entries) retires instructions **strictly in program order** to guarantee **precise exceptions** and clean **branch-misprediction squashes**. | **Head-of-Line (`HoL`) blocking:** a `200c` `DRAM` miss at the `ROB` head holds back completed younger `4c` `L1` hits, sweeping `{t_3..t_5}` out together in one burst rate $\tilde{r}_k$. | Defines the exact inverse group-supervision problem solved by `VitaBeta` Stage 2 (`ImputeFormer` / `1D-TV`, Ch. 4 Pages 80 & 82). |
| **`Q23b`: `LSQ` Store-to-Load Forwarding** | Load/Store Queue (`LQ` + `SQ`) tracks in-flight effective addresses in program order, disambiguating memory aliasing across unresolved older stores. | Forwards data directly from an older uncommitted `SQ` entry to a younger aliasing load (`~4–5c`); holds stores in `SQ` until `ROB` commit so squashes never corrupt `L1D`. | Modeled in `ChampSim` (`128-LQ`, `114-SQ`) and `gem5 O3CPU` across `126` single-core and `7` `NPB` workloads (Ch. 4). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Under the processor Iron Law, execution time equals instruction count times cycles per instruction times clock period. Whenever benchmarks execute equal instruction counts—as in 500-million-instruction ChampSim slices—cycle counts add linearly, meaning true aggregate throughput is the arithmetic mean of CPI, or equivalently the harmonic mean of IPC, never an unweighted arithmetic mean of IPC. To drive CPI down, speculative out-of-order cores fetch and rename instructions in order, wake and issue ready operations out of order from Reservation Stations, and retire results strictly in program order from the Reorder Buffer.

Register renaming maps architectural registers through the Register Alias Table onto fresh Physical Register File entries, completely eliminating false write-after-read and write-after-write name collisions so only true read-after-write data dependencies remain. Simultaneously, the Load/Store Queue tracks in-flight memory addresses in program order, forwarding data directly from older uncommitted stores to younger loads while holding stores inside the Store Queue until retirement so page faults and branch mispredictions squash cleanly with precise exceptions.

That strict in-order ROB commit creates the central observability challenge of Chapter 4. When an older load stalls two hundred cycles on DRAM at the ROB head, dozens of younger four-cycle L1 hits complete early and wait behind it, sweeping out together in one six-wide retirement burst—blurring individual stalls into coarse group rates that VitaBeta unblurs via masked locality imputation and total-variation smoothing.

---

### Foundations C6 (`Q21c, Q25–Q28`): Branch Prediction, `MLP`, Radix Page Walks & Hardware Prefetchers

#### 1. Examiner Foundational Question
> *"How do geometric-history branch predictors (`TAGE-SC-L`), speculative wrong-path cache effects, Memory-Level Parallelism (`MLP`), `4`-level `x86-64` radix page walks, and `SPP`/`Bingo`/`BERTI` prefetchers interact inside an out-of-order memory hierarchy?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q26`: `BTB` & `TAGE-SC-L` / `GHR`** | `BTB` predicts branch identity and target `PC` at fetch; `TAGE-SC-L` / `Hashed Perceptron` predicts Taken/Not-Taken using Global History Register (`GHR`) geometric lengths (`4, 8, ..., 256`). | Tagged geometric tables capture both short inner-loop exits and `200`-branch global correlations without destructive hash aliasing; loop/statistical correctors fix tiny biases. | `ChampSim` models `Hashed Perceptron + 4K BTB`, showing `<0.49%` branch-accuracy drift across `VitaBeta` window splices (Ch. 4). |
| **`Q21c`: Wrong-Path Cache Effects** | Between branch fetch and misprediction resolution, speculative wrong-path loads execute and fill `L1I`, `L1D`, `L2`, and `TLB` ways before `ROB` squash rolls back registers. | **Trap:** In-order `ROB` commit protects *architectural* state, NOT *microarchitectural* cache/`TLB` state—wrong-path fetches cause both helpful prefetching and cache pollution (plus Spectre leaks). | Committed-trace `ChampSim` omits wrong-path pollution, motivating live execution-driven `gem5` validation in Ch. 4 (§4.5). |
| **`Q25`: `MLP` vs. Pointer Chasing** | **Memory-Level Parallelism (`MLP`)** overlaps multiple concurrent cache/`DRAM` misses inside the `512-ROB` and `16` `MSHR`s (distinct from `ILP` overlapping ALU ops). | Two loops with **identical `MRC` miss rates** can differ $4\text{–}10\times$ in `IPC`: array streaming overlaps `10` misses (`20c/miss`), whereas pointer chasing (`p = p->next`) serializes `MLP = 1` (`200c/miss`)! | Explains why pure functional `RD` cannot replace Stage 1 `OoO` `ROB` profiling in `VitaBeta` (Ch. 4, Page 73). |
| **`Q28`: `TLB` & `4`-Level Radix `PTW`** | `L1 DTLB`/`ITLB` + `L2 STLB` cache `VA -> PA` translations; under `48`-bit `x86-64` `4 KiB` paging (`5` levels in `LA57`), an `STLB` miss walks `CR3 -> PML4 -> PDPT -> PD -> PT`. | Up to **`4` serialized dependent memory reads** *before* the demand load even starts! `JVM`/`Node.js` and `mcf` scatter objects across `4 KiB` pages, thrashing `STLB`s unless `2 MiB` huge pages hit. | Explains `Server` `10×` `TLB`-miss sensitivity (`30.5%–40.1%`, yet `<=4.00%` `IPC` error) and our $\rho \le 4\times$ MMU rule (Ch. 4, Page 95). |
| **`Q27`: `SPP` vs. `Bingo` vs. `BERTI`** | `IP-Stride` learns constant per-`PC` deltas; **`SPP`** (`L2`) chains `12`-bit intra-page multi-deltas; **`Bingo`** (`L2/LLC`) dual-indexes `2 KiB` spatial footprints (`PC+Addr` & `PC+Offset`); **`BERTI`** (`L1D`) stamps `MSHR` fill latency in cycles. | `Bingo` commits footprints to `PHT` only on region eviction (longer splice horizon); `BERTI` filters out late prefetches that cannot arrive before core demand. | `VitaBeta` preserves exact suite ranking **`SPP (34.5%) > Bingo (27.8%) > BERTI (20.3%)`** ($\tau = 1.00$, `1.06%` mean error at `10×`, Ch. 4). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Control speculation, memory-level parallelism, virtual-memory translation, and hardware prefetching jointly determine whether cache misses actually stall an out-of-order CPU. At instruction fetch, the Branch Target Buffer predicts jump targets while TAGE-SC-L or Hashed Perceptron predictors index tagged tables using geometrically increasing Global History Register lengths. Although ROB squashing rolls back architectural registers cleanly on a misprediction, wrong-path loads issued before resolution still warm or pollute L1 caches and TLBs—a physical detail absent from committed traces that we cross-check via execution-driven gem5.

Once loads enter the memory hierarchy, Memory-Level Parallelism explains why two loops with identical miss-ratio curves can differ fourfold to tenfold in IPC: streaming an array overlaps ten concurrent misses across MSHRs at twenty amortized cycles per miss, whereas pointer chasing serializes dependent misses at MLP equals one. Worse, under 48-bit x86-64 4-kilobyte paging, an STLB miss triggers a four-level radix page-table walk from CR3 through PML4, PDPT, PD, and PT—up to four dependent memory reads before the user load even begins.

Hardware prefetchers hide regular patterns across tiers: SPP chains 12-bit intra-page path signatures at L2, Bingo dual-indexes 2-kilobyte spatial bitmaps under long PC-plus-address and short PC-plus-offset keys, and BERTI timestamps MSHR fill cycles for timely L1D deltas. In Chapter 4, Stage 1 ROB anchoring captures MLP while VitaBeta preserves exact SPP-over-Bingo-over-BERTI ranking with 1.06 percent mean error at tenfold pruning.

---

## Domain 4 · Cache Hierarchy & Memory Systems (`Q31–Q40`)

### Foundations C7 (`Q31–Q35, Q38`): Cache Organization, `VIPT`, Replacement, Sectors & `MSHR`s

#### 1. Examiner Foundational Question
> *"How do the `4C`s of cache misses, `VIPT` set-associative indexing (`48 KiB, 12-way`), scan-resistant replacement (`SRRIP` / GPU `.EF`), `128B`/`4×32B` sectored lines, and non-blocking `MSHR` coalescing govern CPU and GPU caches?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q32`: `3C`s + Coherence Misses** | **Compulsory** (cold first touch), **Capacity** (working set $> C$ on fully associative cache), **Conflict** ($>A$ active blocks hash to one set), and **Coherence** (cross-core write invalidation / false sharing). | Fully associative `Mattson` / `HOTL` `MRC`s capture Compulsory + Capacity directly; set-index Conflict misses require Smith's projection; false sharing invalidates disjoint words on one `64B` line. | Separates `HOTL` capacity + Smith conflict modeling (Ch. 5) from `4`-core `Ruby` `MESI` invalidations (Ch. 4). |
| **`Q31, Q33`: Set Indexing & `VIPT`** | Splits `64b` address into `[Tag | s-bit Index | b-bit Offset]` ($S = C/(A\cdot B)$); **`VIPT`** indexes `L1` `SRAM` with untranslated `VA[11:6]` *in parallel* with `TLB` tag translation. | **Why Sunny Cove `L1D` is `48 KiB, 12-way`:** keeping `1 way = 64 sets × 64B = 4 KiB` (`<= 4 KiB` OS page) ensures `VA[11:6] == PA[11:6]` with zero virtual aliasing (`12 × 4 KiB = 48 KiB`)! | Explains Sunny Cove's `48 KiB, 12-way` `L1D` in Ch. 4 and `bits [6:5]` `32B` sector indexing in Ch. 5. |
| **`Q38`: `LRU`, `PLRU`, `SRRIP` & `.EF`** | Exact `LRU` tracks full recency stacks; `Tree-PLRU` uses $A-1$ bits; CPU `SRRIP`/`DRRIP` uses `2`-bit re-reference intervals; GPU `SASS` encodes `.CA`, `.EF` (*Evict-First*), and `.CS` hints. | Pure `LRU` flushes hot working sets during streaming scans (`working set > C`); GPU `.EF`/`.CS` inserts streaming tensor tiles at eviction priority so `.CA` reused data stays protected. | Modeling `.EF`/`.CS` streaming insertion cuts `GPUsim` `SM120` `L1` hit error from **`60.7%` down to `1.7%`** (Ch. 5). |
| **`Q35`: Sectored Cache (`128B`/`4×32B`)** | Attaches **four `32B` data sectors (`4` valid bits, `128B` data)** to **one shared line tag + `LRU` entry**, matching the `32B` on-chip `XBAR` flit and `GDDR` pin burst. | Unsectored `128B` lines over-fetch `75%` wasted bytes on sparse warps; flat `32B`-line tags quadruple tag `SRAM` area; couples sector survival to parent `128B`-line tag eviction. | Motivates Theorem 5.5.1 and `Sectored HOTL` (`0.34–0.44 pp` `32B` sector `MAE` across `625` GPU workloads, Ch. 5). |
| **`Q34`: `MSHR` Coalescing & Stalls** | Kroft (`ISCA '81`) **Miss Status Holding Registers** record pending missed block/sector addresses and waiting destination registers/warps for lockup-free `MLP`. | Secondary misses to an already-pending `64B` line or `32B` GPU sector **merge/coalesce** into that `MSHR` (`0` duplicate `L2` requests); exhausting all `MSHR`s triggers a structural stall. | `4`-bit sector `MSHR` merging cuts `GPUsim` `L1` miss error from **`44.5%` down to `1.5%`** (Ch. 5, Pages 26 & 39). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Cache misses divide into four physical classes: compulsory cold touches, capacity overflows beyond total cache size, set-index hash conflicts, and multi-core coherence invalidations including false sharing. Hardware splits each address into tag, set index, and byte offset. To avoid adding TLB lookup latency onto every L1 load, Virtually Indexed Physically Tagged caches size each way at or below the 4-kilobyte OS page size so untranslated page-offset bits 11 down to 6 index all SRAM ways in parallel with TLB translation—which is exactly why Intel Sunny Cove scales L1D from 32 to 48 kilobytes by widening associativity from 8 to 12 ways rather than doubling sets.

Replacement policies and sectored lines target scan thrashing and bandwidth over-fetch. Because strict LRU flushes hot data whenever a streaming scan exceeds capacity, CPU LLCs use 2-bit SRRIP re-reference prediction while NVIDIA SASS instructions carry compiler-emitted Evict-First and Cache-Streaming hints. Simultaneously, GPUs pair one shared line tag with four 32-byte sector valid bits across a 128-byte cache line, matching 32-byte crossbar and GDDR bursts without quadrupling tag SRAM area.

Finally, Miss Status Holding Registers enable non-blocking hit-under-miss execution: concurrent misses to an already-pending line or 32-byte sector coalesce into the active MSHR entry, stalling fetch only when all MSHRs fill. In Chapter 5, modeling 4-bit sector MSHR merging and Evict-First hints cuts L1 error from 44.5 and 60.7 percent down to under 1.7 percent.

---

### Foundations C8 (`Q29, Q36–Q37, Q39–Q40`): Write Policies, Inclusion, Coherence & `DRAM` Physics

#### 1. Examiner Foundational Question
> *"How do `Write-Allocate` (`RFO`) versus Jouppi's `Write-Validate`, cache inclusion (`Inclusive`/`NINE`/`Exclusive`), `MESI` directory coherence versus incoherent GPU `L1`s, and `DRAM` row-buffer physics (`DDR5` vs. `GDDR7` vs. `HBM3e`) shape memory traffic?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q36, Q37`: `RFO` vs. `Write-Validate`** | `Write-Allocate` (`RFO`) reads the old `64B`/`128B` line from `DRAM` on a store miss; `Write-Through` forwards every store; Jouppi **`Write-Validate`** (`ISCA '93`) allocates the `L2` tag with **`0` `DRAM` read**, validating only written `32B` sectors! | **Trap:** Applying CPU `RFO` to streaming write-only GPU output tiles (`C = A * B`) triggers massive phantom `DRAM` reads! Scattered cold writes in `Tab-RD` (`deepsjeng`) also amplify `RFO`/writebacks (`+54%` latency). | Modeling `Write-Validate` in `GPUsim` `L2` eliminates **`84.2% -> 0.0%`** store-miss `DRAM`-read error (Ch. 5, Pages 26 & 39). |
| **`Q39`: `Inclusive` / `NINE` / `Exclusive`** | **Strictly Inclusive** (`L1` $\subseteq$ `L2`), **Strictly Exclusive** (`L1` $\cap$ `L2` $= \emptyset$, victim swap on eviction), and **Non-Inclusive Non-Exclusive (`NINE`)**. | Strict inclusion simplifies coherence snoop filtering, but `L2` evictions must **back-invalidate** hot `L1` lines and waste `L2` space duplicating `L1`. | Both Sunny Cove `L2`/`L3` (Ch. 4) and NVIDIA `L1TEX`/`L2` (Ch. 5, `.EF`/`TMA` `L1` bypass) deploy `NINE`. |
| **`Q29, Q37`: `MESI` vs. GPU `L2` Scope** | CPU `MESI`/`MOESI` tracks `M/O/E/S/I` states via shared-bus snooping (`2–4` cores) or slice-distributed `LLC` **Directory** sharer bitvectors (`gem5 Ruby`). | `170` GPU `SM`s omit hardware `MESI` snooping across private `L1TEX`s to save crossbar power/latency; shared write-back `L2` is the coherence point (`MEMBAR.GL`, atomics, `.cg`). | Explains `4`-core `Ruby` `MESI` `RFO` invalidations (`LU` `37.5%` miss error, Ch. 4) vs. incoherent `L1TEX` in `GPUsim` (Ch. 5). |
| **`Q40a`: `SRAM` vs. `DRAM` Row Buffers** | On-chip `6T` `SRAM` (`0.5–5 ns`) needs no refresh; off-chip `1T1C` `DRAM` reads destructively into a per-bank `2–8 KiB` `SRAM` **Row Buffer** (sense amplifiers). | **Row-buffer hit** (`tCAS ~14 ns`) is $3\text{–}4\times$ faster than a **row-buffer conflict** (`tRP` precharge + `tRCD` activate + `tCAS ~45–60 ns`), plus periodic `tRFC` refresh stalls. | Modeled cycle-accurately via `Ramulator 2` (`FR-FCFS` bank FSMs) in Ch. 4 vs. latency + bandwidth ceiling in Ch. 5. |
| **`Q40b`: `DDR5` vs. `GDDR7` vs. `HBM3e`** | `DDR5` uses expandable `64b` (`2×32b`) DIMM channels (`~50–100 GB/s/ch`); `GDDR6X`/`GDDR7` uses high-speed `PAM4`/`PAM3` PCB links (`1.79 TB/s` `RTX 5090`); `HBM3`/`HBM3e` stacks `8–12` dies on `2.5D` silicon interposers (`3.2–8 TB/s`). | `GDDR` and `HBM` trade higher unloaded latency (`~150–200 ns`) and `32B` burst atoms for $10\text{–}40\times$ higher pin/interposer bandwidth than CPU `DDR5`. | Anchors `RTX 3090 Ti` (`GDDR6X`, `1.01 TB/s`, `6 MiB` `L2`) and `RTX 5090` (`GDDR7`, `1.79 TB/s`, `96 MiB` `L2`) in Ch. 5. |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Write allocation, hierarchy inclusion, coherence protocols, and DRAM bank physics dictate off-chip bandwidth efficiency. On a store miss, standard CPU write-allocate caches issue a Read-For-Ownership fetch from DRAM before modifying bytes—a disaster for write-only GPU output tensors. Instead, GPU write-back L2 caches use Jouppi's write-validate policy, allocating the line tag for the 128-byte block with zero DRAM read and marking only written 32-byte sectors valid and dirty. Across cache levels, modern Sunny Cove CPUs and NVIDIA GPUs adopt Non-Inclusive Non-Exclusive hierarchies so L2 capacity evictions never back-invalidate hot L1 ways.

For multi-core consistency, CPUs maintain private-L1 MESI or MOESI states, scaling beyond bus snooping via slice-distributed LLC directories like gem5 Ruby that send point-to-point invalidations to sharer bitvectors. Conversely, GPUs with up to 170 SMs omit private-L1 hardware coherence entirely; shared L2 acts as the device coherence point, coordinated explicitly through CUDA release-acquire atomics, L1-bypassing accesses, or MEMBAR fences.

Below LLC, 1T1C DRAM cells sense-amplify an entire 2-to-8-kilobyte page into a per-bank SRAM row buffer, where open-row CAS hits take roughly 14 nanoseconds while row-buffer conflicts pay tRP precharge plus tRCD activation near 50 nanoseconds. CPU DDR5 optimizes DIMM capacity, PAM3 GDDR7 reaches 1.79 terabytes per second on RTX 5090, and 2.5D-stacked HBM3e exceeds 3 terabytes per second—while modeling write-validate in Chapter 5 drops store-read DRAM error from 84.2 percent to zero.

---

## Domain 5 · Modern GPU Architecture & Programming Model (`Q41–Q50`)

### Foundations C9 (`Q41–Q45`): `SIMT` Warps, Zero-Cycle Occupancy, `SASS` Scoreboards & Memory Spaces

#### 1. Examiner Foundational Question
> *"How does the `CUDA` execution hierarchy map onto `GPC/SM/SMSP` silicon, how do `SIMT` active masks and `256 KiB` zero-overhead warp switching hide `500`-cycle `DRAM` latency without an `OoO` `ROB`, and why is GPU `Local Memory` a classic oral-exam trap?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q42`: `CUDA` $\leftrightarrow$ Silicon Map** | `Thread -> Warp (32) -> CTA -> Cluster -> Grid` maps onto `Lane -> SMSP (4/SM, p = w mod 4, CGGTY) -> SM (via 4:1 MIO) -> GPC -> XBAR/L2`. | `CTA`s dispatch all-or-nothing onto one `SM`; `4` `SMSP` sub-cores own private `RF`/pipes (`<=1 inst/clk`) while sharing `L1TEX`/`SMEM` through a `4:1 MIO` arbiter. | Exact `SMSP` + `4:1 MIO` + `XBAR` queuing topology of `GPUsim` (`GA102` `84 SMs`, `GB202` `170 SMs`, Ch. 5). |
| **`Q41`: `SIMT` Mask & `WARPSYNC`** | Hardware groups `32` scalar threads into a lockstep `Warp` executing under a `32`-bit active/predicate mask $\mathcal{A}_r \in \{0,1\}^{32}$ across `if/else` divergence. | Unlike CPU `SIMD` (`AVX-512` compiler-packed vectors), post-Volta (`SM70+`) *Independent Thread Scheduling* tracks per-lane `PC`s and reconciles paths via explicit `WARPSYNC`. | Drives exact `32`-lane active-mask address coalescing ($b_r \in \{1..32\}$) and Theorem 5.5.2 in `GPUsim` (Ch. 5). |
| **`Q43`: `0c` Warp Switch vs. `SMT`** | Each `SM` provisions a **`256 KiB` (`65,536 × 32b`) live `SRAM` register file** keeping up to `48` warps (`1,536` threads) resident (`0` `ROB`, `0` `RAT`, `0` branch speculation). | `CGGTY` switches to another ready warp in **`0` cycles** on any stall—until `SPMD` lockstep causes *all* resident warps to hit `DEPBAR`/`BAR.SYNC` together (`78.5%–80.7%` idle `SM` cycles)! | Explains both why GPUs omit `OoO` `ROB`s and why next-event stall jumping yields `4.8×` algorithmic speedup (Ch. 5). |
| **`Q44a`: `23`-Bit `SASS` & `DEPBAR`** | Upper `23`-bit `SASS` control word (`bits [127:105]`) encodes a **`4`-bit static `Stall` count (`0..15c`) + `Yield`** for fixed pipes, plus **`6` `6`-bit barriers (`B0..B5`)** (`WrBar` `RAW` / `RdBar` `WAR` + `WaitMask`). | Replaces `12,240`-bit pre-Volta dynamic register scoreboards; warps issue asynchronously past loads and stall *only* when a consumer's `WaitMask` or `DEPBAR.LE` checks `B0..B5`. | Enables exact algebraic readiness horizons $\tau_{\mathrm{ready}}$ (`0.00%` intra-`SM` jump drift, Proposition 1, Ch. 5). |
| **`Q45 (+ Q8)`: `II` vs. $L$ & `Local Memory`** | Pipeline latency $L$ (`4c` `FMA`) is end-to-end delay; initiation interval `II` (`1–2c`) is issue spacing. **`Local Memory`** (`STL`/`LDL` register spills) resides in **off-chip `DRAM`**! | **Classic Trap:** *"Local"* means private per-thread visibility scope, NOT fast on-chip `SRAM`! Spills interleave `thread_id × 4B` across `128B` `L1`/`L2`/`DRAM` lines, unlike on-chip `SMEM` (`20–29c`). | Proves why `SASS`-level `LDL`/`STL` spill capture (`NVBit`) is essential over infinite-register virtual `PTX` (Ch. 5). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

In CUDA's execution hierarchy, scalar threads group into 32-lane warps, Cooperative Thread Arrays, GPC thread-block clusters, and kernel grids. Physically, each CTA dispatches all-or-nothing onto one Streaming Multiprocessor split into four SMSP sub-cores that pin warps modulo four under greedy-then-youngest scheduling, while funneling shared and global memory requests through a four-to-one MIO crossbar into L1TEX and shared memory. Unlike CPU SIMD where software explicitly packs vector registers, GPU SIMT executes scalar C++ code under a 32-bit active mask with post-Volta per-lane program counters and explicit WARPSYNC reconvergence barriers.

Instead of spending silicon area on branch speculation, register renaming, or a 512-entry ROB, each SM keeps up to 48 warps live inside a 256-kilobyte SRAM register file, switching ready warps in zero clock cycles whenever a dependency stalls. Post-Volta 23-bit SASS control headers guard fixed-latency arithmetic pipes with 4-bit static stall counts—cleanly separating pipeline latency L from initiation interval II—while tracking variable-latency L1, shared-memory, and async-copy pipes via six per-warp DEPBAR scoreboard counters B0 through B5.

Examiners also love testing GPU Local Memory: "local" denotes private per-thread scope, not on-chip SRAM—when register pressure spills via LDL and STL, data lands in off-chip DRAM cached by L1 and L2, unlike fast 32-bank on-chip Shared Memory. In Chapter 5, exact 23-bit SASS scoreboard algebra plus 78.5-to-80.7 percent SPMD stall skipping gives GPUsim zero local jump drift.

---

### Foundations C10 (`Q44b, Q46–Q50`): GPU Register/`SMEM` Banking, Async `TMA` & Tensor Kernels

#### 1. Examiner Foundational Question
> *"How do `2`-bank register files with `.reuse` caching, `32`-bank $\mathbb{F}_2$ `XOR` `SMEM` swizzling, unified `L1TEX` carveouts and fences (`BAR.SYNC` vs. `MEMBAR.GL`), async `LDGSTS` versus hardware `TMA`, and Tensor Cores (`CUTLASS`/`FlashAttention`/`FlashInfer`) work together?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q44b`: `2`-Bank `RRF` & `.reuse` `RFC`** | Post-Volta replaces `16`-bank dynamic Operand Collector Units (`OCU`s) with an even/odd **`2`-bank Regular Register File (`RRF`)** + **`4`-slot compiler `.reuse` cache (`RFC`)** + `URF`. | Reading two source registers of identical parity (`R2, R4`) stalls `1c` on a `2`-bank conflict unless `ptxas` hits the `0`-cycle `.reuse` `RFC` buffer. | Modeled per-`SMSP` in `GPUsim` without legacy `GPGPU-Sim` `OCU` distortion (Ch. 5, Page 9). |
| **`Q46`: `32`-Bank `SMEM` & $\mathbb{F}_2$ Swizzle** | `SMEM` (`32 × 4B` banks, `(addr/4) % 32`) serializes distinct-word collisions (`bank conflict`) but serves identical-word reads in **`1` cycle via broadcast/multicast**; `CuTe` applies `col' = col ^ row_bits` over $\mathbb{F}_2$. | Classic `+1` column padding (`tile[32][33]`) wastes `SRAM` and **breaks `16B`/`128B` vector alignment** required by `LDSM.M88.4`, `LDG.128`, and `TMA`! `XOR` swizzling preserves alignment with `0` waste. | Exact `32`-lane `SMEM` bank-wavefront modeling cuts `GPUsim` conflict error from **`90.35% -> 2.18%`** (Ch. 5, Page 24). |
| **`Q38/Q45/Q50`: `L1TEX` & Fences** | `128 KiB` `SRAM` carves dynamically between `SMEM` and sectored `L1D` (`.CA`/`.EF`/`.CS` hints); **`BAR.SYNC`** (`__syncthreads()`) vs. **`MEMBAR.GL`** (`__threadfence()`). | **Trap:** `BAR.SYNC` halts all `CTA` warps + fences `CTA` memory; `MEMBAR.GL` is **strictly a non-blocking device-scope ordering fence**—no peer warp waits for the caller! | Governs `GPUsim` `BAR.SYNC` join horizons vs. `MEMBAR` ordering and shows why warp sampling deadlocks `BAR.SYNC` (Ch. 5). |
| **`Q48`: `LDGSTS` vs. Hardware `TMA`** | Classic `LDG -> Reg -> STS` burns staging registers; Ampere **`LDGSTS`** (`cp.async`) streams `L2 -> SMEM` via `DEPBAR.LE`; Hopper/Blackwell **`TMA`** (`UTMALDG`) is a dedicated tensor `DMA` engine. | `LDGSTS` still needs all `32` threads to compute `64b` addresses/predicates; **`TMA` issues from `1` elected thread** via `CUtensorMap` (`URk`) + hardware `XOR` swizzle + **`mbarrier` `tx_bytes`** (`SYNCS.PHASECHK`). | `GPUsim` natively models both Ampere `LDGSTS` and Blackwell `SM120` `UTMALDG` + `mbarrier` phase-checks (Ch. 5, Page 27). |
| **`Q47, Q49`: Tensor Cores & AI Kernels** | `HMMA` (warp) and datacenter `WGMMA` + `GPC` `DSMEM` (`30–60c`) execute matrix tiles (`8×–32×` TOPS/W) across `FP16` (`5e10m`), `BF16` (`8e7m` = `FP32` range!), `TF32` (`19b`), `FP8`, and `NVFP4` (`E2M1`). | `FP16` overflows above `65,504` unlike `BF16`; **`FlashAttention`** tiles $Q,K,V$ in `SMEM` via online softmax (`0` $\mathcal{O}(N^2)$ `HBM` matrix); **`FlashInfer`** uses `PagedAttention` non-contiguous `KV` pages. | Evaluates `CUTLASS 3.x`, `FP8`/`NVFP4` `GEMM`s, `FlashInfer`, and `SOL-ExecBench` across `625` GPU workloads (Ch. 5). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Modern GPU memory and tensor pipelines pair compact hardware datapaths with explicit compiler orchestration. Inside each SMSP, Volta-and-later GPUs replace power-hungry 16-bank operand collectors with an even-odd two-bank register file cushioned by a four-slot compiler-managed reuse cache. In 32-bank Shared Memory, multiple lanes reading the exact same four-byte address finish in one cycle via hardware broadcast, whereas distinct words in the same bank serialize. Rather than classic plus-one column padding—which breaks the 16-byte and 128-byte alignment required by matrix loads and TMA—CuTe applies invertible GF(2) XOR swizzling to eliminate bank conflicts with zero wasted bytes.

Shared Memory and sectored L1TEX carve dynamically out of one unified 128-kilobyte SRAM macro steered by cache-all, evict-first, and streaming hints. Examiners frequently test fence semantics and async DMA: BAR.SYNC halts every warp in a CTA, whereas MEMBAR.GL is strictly a non-blocking device-scope memory-ordering fence. Meanwhile, Ampere's LDGSTS bypasses staging registers via per-warp DEPBAR counters, and Hopper-to-Blackwell TMA offloads multi-dimensional swizzled tile copies to a single elected thread synchronized on shared mbarrier byte counters.

Finally, Tensor Cores execute warp or warpgroup matrix tiles across BF16—sharing FP32's full 8-bit exponent range—TF32, FP8, and Blackwell NVFP4, powering CUTLASS, FlashAttention's online-softmax SRAM tiling, and FlashInfer's paged KV-caches, where Chapter 5 cuts shared-memory conflict error from 90.35 to 2.18 percent.

---

## Domain 6 · Quantitative Cache Locality Theory (`Q51–Q56`)

### Foundations C11 (`Q51–Q55a`): Mattson Stack Inclusion, `RD` vs. `RT` & Denning's Footprint Slope

#### 1. Examiner Foundational Question
> *"Why does Mattson's Stack Inclusion guarantee monotone `MRC`s immune to Belady's Anomaly, how does $\mathcal{O}(\log M)$ Reuse Distance differ from $\mathcal{O}(1)$ Reuse Time (avoiding the $K\times$ strawman), and how does Denning's slope $\Delta fp(w)$ link window footprint to miss ratios?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q51`: Temporal vs. Spatial Locality** | **Temporal**: re-accessing the *exact same* address soon (`LRU` retention, `.reuse` `RFC`). **Spatial**: accessing *nearby* byte addresses soon (`64B`/`128B` lines, `32B` sectors, `Bingo`, `2–8 KiB` `DRAM` row buffers). | Conflating word-level temporal reuse with block-level spatial coalescing breaks cache models whenever block or sector sizes change. | Explains why Ch. 3 tracks `64B` block `RD`, Ch. 4 fuses `RD` + stride/offset, and Ch. 5 couples `128B`-line tags + `32B` sectors. | |
| **`Q52a, Q53`: Stack Inclusion & Belady** | Replacement policies satisfying **Stack Inclusion** ($S_t(C_1) \subseteq S_t(C_2)\;\forall C_1 < C_2$, e.g., fully associative `LRU`, `LFU`, `MIN`) evaluate *all* capacities $C$ in `1` pass: hit $\iff \mathrm{RD}_t < C$. | `FIFO` violates inclusion and suffers **Belady's Anomaly** (`3 frames -> 9 faults` vs. `4 frames -> 10 faults`!); FA `LRU` `MRC`s are strictly non-increasing (set-hash doubling can still wiggle slightly). | Mathematical bedrock of single-pass `MRC` profiling and `Tab-RD`'s `64`-slot `LRU` stack (`Chs. 3–5`). |
| **`Q54`: `RD` (Olken) vs. `RT` (Hash)** | On `A, B, B, B, A`: **Reuse Time (`RT`)** counts *all* intervening accesses (`RT = 3`, $\mathcal{O}(1)$ hash lookup); **Reuse Distance (`RD`)** counts *distinct* blocks (`RD = 1`, $\mathcal{O}(\log M)$ Olken AVL/Fenwick tree). | **Trap:** Never claim a $K\times$ (`21×`) speedup over $K$ separate `LRU` runs—Mattson's `1`-pass tree *already* gets all $K$ points! True gain is $\mathcal{O}(1)$ `HOTL` vs. $\mathcal{O}(\log M)$ tree (`10×–20×` slower). | `GPUsim` benchmarks $\mathcal{O}(1)$ `Sectored HOTL` (`+2%` overhead) strictly against `1`-pass Fenwick `LRU` and `Warp-Tick` (Ch. 5). |
| **`Q55a`: Footprint & Denning Slope** | Sliding-window footprint $fp(w)$ is the average number of *distinct* blocks in a window of length $w$; discrete forward slope $\Delta fp(w) = fp(w+1) - fp(w)$. | Extending a window by `1` step adds a new distinct block iff that block was not touched in the prior $w$ steps: **$\Delta fp(w) \approx P(\mathrm{RT} > w)$** (plus prefix/suffix boundary terms on finite traces). | Bridges $\mathcal{O}(1)$ reuse-time histograms directly to analytical `MRC`s without maintaining an $\mathcal{O}(\log M)$ search tree (Ch. 5). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Quantitative locality theory separates temporal locality—revisiting the exact same block—from spatial locality across neighboring bytes inside a cache line, sector, or DRAM row buffer. In 1970, Mattson proved that any replacement policy obeying stack inclusion, where the resident set at capacity C1 is guaranteed to be a subset of capacity C2, evaluates every cache capacity in a single pass: under fully associative LRU, an access hits if and only if its stack reuse distance is strictly less than C, making LRU mathematically immune to FIFO's Belady's anomaly.

Examiners closely probe the algorithmic gap between reuse distance and reuse time on a sequence like A, B, B, B, A. Reuse time counts all three intervening references in O(1) time via one hash-table lookup, whereas reuse distance deduplicates the repeated B's to return RD equals one, requiring an O(log M) Olken or Fenwick tree. Crucially, because a single Fenwick tree pass already yields an entire 21-capacity LRU miss-ratio curve, claiming a 21-fold speedup over 21 separate LRU runs is a strawman; true algorithmic gain compares O(1) histogram updates against O(log M) tree maintenance, which is ten to twenty times slower.

Denning's sliding-window footprint fp(w) provides that O(1) bridge: extending a window of length w by one reference adds a distinct block with probability P(RT > w), equating footprint slope directly to miss ratio—which Chapter 5 generalizes to coalesced GPU warp bursts.

---

### Foundations C12 (`Q52b, Q55b–Q56, Q32b`): `HOTL` Fill-Time Inversion, Coupled Sectored `RD` & Set Projection

#### 1. Examiner Foundational Question
> *"How does `HOTL` invert concave window footprint $fp(w) = c$, why does classical multi-granularity `HRD` fail on sectored GPU caches (`Theorem 5.5.1`), and how does Smith's projection map fully associative `MRC`s onto $A$-way set-associative hardware?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q55b`: `HOTL` Fill-Time Inversion** | Defines **fill time** $vt(c) = fp^{-1}(c)$ as the window length holding $c$ distinct blocks on average, estimating $\widehat{\mathrm{MR}}(c) = P(\mathrm{RT} > vt(c)) = \Delta fp(vt(c))$ in $\mathcal{O}(1)$ per access. | Requires unit logical clock slope $fp(1) = 1$; advancing by `1` per GPU warp (`Warp-Tick` $\Delta t = 1$ when $b_r = 1..32$ lines/warp) violates $fp(1) = 1$ and shifts `MRC` knees by **`15.7–19.6 pp`**! | `GPUsim` advances coalesced volume clock $V_t = V_{t-1} + b_t$ (`20B/line` shadow state, `<2 s` online across `12` threads, Ch. 5). |
| **`Q56`: Concavity & Jensen Bound** | Under boundary-completed `Xiang–HOTL` accounting ($N = m + \sum h$), $\Delta^2 fp(w) = -P(\mathrm{RT} = w) \le 0$, so $fp(w)$ is **concave** and $fp(w) = c$ admits a unique monotone root for $c < m$. | Finite traces require first-touch prefix and last-touch suffix terms (tiny 9-step unpadded traces can show endpoint kinks); **Jensen's Inequality** ($\mathbb{E}[fp(W)] \le fp(\mathbb{E}[W])$) bounds multi-phase pooling bias. | Explains why single-pass pooled `Sectored HOTL` stays within **`0.41–0.44 pp`** `MAE` across `23,950` multi-phase GPU launches (Ch. 5). |
| **`Q52b`: `HRD` vs. Theorem 5.5.1** | `HRD` (`HPCA '17`) tracks separate marginal distances `(RD_32B, RD_128B)` (or top-down `4 KiB -> 64B` histograms); **Theorem 5.5.1** proves $rd_{\mathrm{sec}}(\ell,s,\tau) = \max_{1\le k\le p} rd_{\mathrm{line}}(\ell,\tau_k)$. | **Counterexample** $\langle A_0, B_0, C_0, A_2, A_0\rangle$ at $c = 2$ line tags (`2 × 128B = 256B` data): `C_0` evicts tag `A`, `A_2` reloads *only* sector `2`; marginal `RD_128B = 0 < 2` and `RD_32B = 3 < 8` both say **HIT**, yet hardware **MISSES** on $A_0$! | Verified with **`0` violations** across `49.9M` GPU sector accesses in Ch. 5; `Tab-RD` also beats `HRD` by `6.2×` on CPU `L1` in Ch. 3. |
| **`Q32b`: Smith Set-Conflict Projection** | Projects fully associative stack-depth probabilities onto an $S$-set, $A$-way cache via binomial (`Smith '78`) or Poisson set-arrival weighting $P(\ge A \text{ intervening blocks map to same set})$. | Pure fully associative `MRC`s omit set-index conflict misses (`3rd C`), under-predicting miss rates on low-associativity caches (`2`-way `L1` or `4`-way slices) without set projection. | Bridges `GPUsim`'s single-pass `HOTL` curves to $A$-way set-associative `L1TEX`/`L2` design-space sweeps (Ch. 5, Pages 29 & 32). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Xiang's Higher-Order Theory of Locality computes miss-ratio curves in O(1) time per access by inverting Denning's window footprint. Because reuse-time probabilities are non-negative, the second difference Delta-squared fp(w) equals minus P(RT = w) once finite-trace prefix and suffix boundary terms are included, making fp(w) monotonically increasing and concave. Solving fp(w) = c therefore yields a unique fill time vt(c), and the estimated miss ratio is P(RT > vt(c)), with Jensen's inequality bounding the sub-half-percentage-point pooling gap across multi-phase GPU kernels—provided logical time advances by coalesced cache-line volume rather than naive warp ticks.

On sectored GPUs, however, classical multi-granularity Hierarchical Reuse Distance fails fundamentally. Take trace A0, B0, C0, A2, A0 with two 128-byte-line tags: C0 evicts tag A, and sibling reference A2 re-allocates tag A with only sector 2 valid, leaving sector 0 invalid. On the final A0 access, marginal 128-byte reuse distance is zero and 32-byte reuse distance is three—both predicting hits—yet hardware misses. Theorem 5.5.1 proves exact sector survival requires the maximum 128-byte-line parent-tag reuse distance across all intermediate sibling sub-intervals to remain below c.

Finally, projecting stack-depth distributions through Smith's binomial or Poisson set-arrival kernel incorporates set-associative conflict misses alongside capacity misses, achieving 0.34-to-0.84 percentage-point MRC MAE across all 625 GPU workloads in Chapter 5.

---

## Domain 7 · Machine Learning & Sequence Modeling (`Q57–Q62`)

### Foundations C13 (`Q57–Q60`): Causal `GPT-2` Synthesis, Tokenization & Bidirectional Masked Imputation

#### 1. Examiner Foundational Question
> *"Why does `Tab-RD` use a causal `GPT-2` decoder (over `CTGAN`/`TVAE`) while `VitaBeta` uses a bidirectional masked encoder (`ImputeFormer` with $\mathcal{O}(WK)$ Router Attention), and how do decimal tokenization and teacher-forced exposure bias impact memory traces?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q57a, Q59`: Causal `GPT-2` vs. `GAN`/`VAE`** | `GPT-2` applies a lower-triangular causal mask to factorize $p(x_{1:T}) = \prod_t p(x_t \mid x_{<t})$ for sequential synthesis; tabular `CTGAN`/`TVAE` sample rows **independently (`i.i.d.`)**. | `i.i.d.` `GAN`/`VAE` sampling destroys multi-step loop correlations (`A -> B -> C -> A`); Gumbel-Softmax mode collapse and Gaussian latents also blur discrete `64B` block boundaries. | Motivates multi-row autoregressive `REaLTabFormer` (`6`-layer `GPT-2`) for IP-safe trace synthesis in `Tab-RD` (Ch. 3). |
| **`Q60`: Cross-Entropy & Exposure Bias** | Minimizes $-\frac{1}{T}\sum_t \log p_\theta(y_t^* \mid y_{<t}^*)$ (`Perplexity` $= e^{\mathcal{L}}$) under **Teacher Forcing** (clean ground-truth prefixes $y_{<t}^*$ at train time vs. noisy sampled $\hat{y}_{<t}$ at inference). | **Exposure bias:** under `(Op, Address, Size, PC, RD)`, sampling out-of-distribution `Address` digits on `deepsjeng`'s novel `+4B` sweep corrupts `P(RD | ...)` (`0.879` miss rate)! | Diagnoses `631.deepsjeng_s` and motivates conditioning `RD` *before* `Address` (`Op, Size, PC, RD`, Ch. 3 Page 63). |
| **Tokenization & Byte Sensitivity** | Fixed-column decimal digit tokenization (`28 -> 22` tokens/row after dropping `8`-digit `IC`): uniform cross-entropy weights every digit (`10^9` vs. `10^0`) identically. | Base-`10` hundreds (`10^2 == 36 mod 64`) split `64B` lines, AND **any `1`-digit flip in upper `Block_ID` tokens** jumps to a wrong cache block (false miss), while `1024` tokens hold only `~46` rows! | Proves why even hex or `(Block_ID, Offset)` tokenization fails without an `LRU` stack; dropping `IC` cuts train time `15%` (Ch. 3). |
| **`Q57b, Q58`: `ImputeFormer` & Router Attn** | When all $W = 512$ instructions are *already observed*, bidirectional masked encoders attend to **both past and future** context; $K \ll W$ learnable routers cut $\mathcal{O}(W^2)$ attention to **$\mathcal{O}(W K)$**. | Unidirectional forecasting ignores post-stall `ROB` recovery context; fixed-kernel `1D-CNN`s (`ModernTCN`/`TEFN`) smear sharp cliffs (`4.55%–5.45%` miss error vs. `1.88%–2.10%`). | Powers `VitaBeta` Stage 2a (`0.50 h` RTX 4090 inference across `500M`-instruction regions, Ch. 4). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Chapters 3 and 4 deploy opposite Transformer architectures because their observability constraints are exact inverses. In Chapter 3's Tab-RD, proprietary traces cannot cross an IP boundary, so synthesis must generate brand-new rows sequentially from scratch using a causal lower-triangular GPT-2 decoder—whereas tabular GANs and VAEs like CTGAN and TVAE draw rows independently and destroy multi-step loop locality. Conversely, in Chapter 4's VitaBeta, the entire 512-instruction trace window is already observed in-house, making a bidirectional masked encoder strictly superior by conditioning on both past and future locality context while ImputeFormer's learnable router bank reduces quadratic O(W-squared) self-attention to linear O(W K) complexity.

Tokenizing raw memory addresses under uniform cross-entropy exposes three structural pitfalls. First, base-ten digits straddle 64-byte boundaries, and uniform token cross-entropy penalizes a harmless one-byte offset jitter identically to a high-order block-digit flip that fabricates a false cache miss—so even hexadecimal block-offset splitting fails without a stack. Second, a 1024-token GPT-2 context spans only about 46 rows, far shorter than real reuse intervals.

Third, teacher forcing induces train-test exposure bias whenever reuse distance sits after raw address tokens: on deepsjeng's monotonic sweep, noisy sampled addresses push GPT-2 out of distribution, explaining its 0.879 outlier and motivating RD-before-address column ordering alongside dropping cumulative IC tokens.

---

### Foundations C14 (`Q61–Q62, Q65a`): Zero-Shot `z`-Score Transfer, Neuro-Symbolic Stacks & Surrogates

#### 1. Examiner Foundational Question
> *"How do within-trace `z`-score normalization, `15%` `SSL` masking, and Huber loss enable single-trace (`bfs-10`) zero-shot transfer, how does `Tab-RD`'s hybrid `GPT-2` + `64`-slot `LRU` stack work, and how does input compression differ from `Ithemal`/`Concorde` surrogates?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q61, Q65a`: `SSL` & `bfs-10` Zero-Shot** | Combines `15%` masked-feature `SSL` pretext ($\mathcal{L}_{\mathrm{FR}} + \mathcal{L}_{\mathrm{MI}}$), within-trace `z`-scoring $\tilde{r}_k = (r_k - \mu_r)/(\sigma_r + \varepsilon)$, `4-D` hashed `PC`s, and $\log_2(1+\mathrm{RD})$. | Without `z`-scoring, pointer-chasing `mcf` (`0.35 IPC`) and compute `x264` (`3.55 IPC`) sit `10×` apart; **zero-shot** freezes $\theta^*$ (`0` grad steps, `0.50 h`) vs. per-trace **fine-tuning** (`2.4 h` in `Tab-RD`). | One `ImputeFormer` trained on `GAP bfs-10` transfers across all `126` `SPEC`/`GAP`/`Server` traces (`0.24 pp` pre-train seed spread, Ch. 4). |
| **`Q62`: Huber Loss Stall Supervision** | Aggregate `ROB` group loss $\mathcal{L}_{\mathrm{AC}}$ uses Huber $\ell_\delta(e)$: smooth quadratic $\frac{1}{2}e^2$ for $|e| \le \delta$ and linear $\delta(|e| - \frac{1}{2}\delta)$ for $|e| > \delta$. | Quadratic $L_2$ (`MSE`) lets rare `500c` `DRAM` row-conflict bursts hijack gradients; pure $L_1$ (`MAE`) suffers a non-smooth $\pm 1$ subgradient jump right at zero error. | Stabilizes `ROB` retire-group stall disaggregation alongside $\lambda_{\mathrm{TV}}\mathcal{L}_{\mathrm{TV}}$ smoothness in `VitaBeta` (Ch. 4). |
| **Hybrid `GPT-2` + `64`-Slot `LRU` Stack** | `GPT-2` predicts stack depth $\widehat{\mathrm{RD}}_t \in \{1..64, >64/\infty\}$ from multi-row `(Op, Size, PC)`; an external **`64`-slot `LRU` stack $\mathcal{S}_{t-1}$** overwrites `Address = Stack[RD]` on **`94.7%`** of finite reuses. | Pure `GPT-2` (`Tab-Base` `0.566` miss rate) scrambles block IDs and forgets past `~46` rows; marginal histograms (`HRD` `0.123` `MAE`) miss sequential `(Op, Size, PC)` conditioning. | Cuts `128B–2KB` `L1` miss-ratio `MAE` by **`6.2×` vs. `HRD`** (`0.020` vs. `0.123`) and **`6.8×` vs. `STM`** across `1M` rows (Ch. 3). |
| **Surrogates vs. Input Compression** | Black-box throughput surrogates (`Ithemal`, `SimNet`, `Concorde` `ASPLOS '25`) regress scalar `CPI`/throughput directly from basic blocks or fixed parameterized CDF features. | Scalar `CPI` surrogates cost thousands of core-hours to train and **cannot evaluate newly written C++/`RTL` prefetcher or cache state machines** (`SPP`/`Bingo`/`BERTI`) or emit `TLB`/`MSHR` stats! | `VitaBeta` compresses the *simulator input trace* so the **unmodified cycle simulator** tests arbitrary new hardware logic (`9.23×`–`23.9×`, Ch. 4). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Coupling neural sequence models with exact physical invariants solves both zero-shot cross-program transfer and long-horizon cache block identity. In Chapter 4, pre-training ImputeFormer on one irregular graph trace, bfs-10, generalizes zero-shot across all 126 SPEC, GAP, and cloud server benchmarks within a 0.24 percentage-point IPC spread across pre-training seeds. Transfer succeeds because within-trace z-scoring removes tenfold absolute IPC differences between pointer chasing and vector loops, 4-D PC hashing prevents virtual-address memorization, 15 percent self-supervised feature masking regularizes locality representations, and Huber loss caps extreme 500-cycle DRAM row-conflict gradients without L1's non-smooth kink at zero.

In Chapter 3's Tab-RD, neuro-symbolic generation divides labor cleanly between causal GPT-2 and Mattson's 1970 stack algorithm: GPT-2 conditions on multi-row `(Op, Size, PC)` trajectories to predict discrete stack depth, while a persistent 64-slot LRU stack deterministically emits the exact cached 64-byte block on 94.7 percent of finite reuses across arbitrarily long reuse intervals—cutting small-L1 miss-ratio MAE 6.2-fold over HRD and 6.8-fold over STM.

Finally, unlike ML throughput surrogates such as Ithemal, SimNet, and Concorde—which regress scalar CPI for fixed parameterized knobs and cannot test brand-new C++ prefetcher state machines like SPP, Bingo, or BERTI—VitaBeta compresses the trace itself so the unmodified cycle-level simulator executes nine to twenty-four times faster.

---

## Domain 8 · Optimization, Statistics & Evaluation Metrics (`Q63–Q70`)

### Foundations C15 (`Q63–Q65b`): Convex `1D-TV` Denoising, `AR(1)-PELT` & `ScaleAndMerge` Bisection

#### 1. Examiner Foundational Question
> *"Why does convex `1D` Total-Variation (`Condat`'s taut-string) preserve sharp phase cliffs where moving averages blur them, how does `AR(1)-PELT` find exact change points in expected $\mathcal{O}(L)$ time, and how does `ScaleAndMerge` bisect window widths to hit an exact pruning budget?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q63`: Convex `1D-TV` vs. Moving Avg** | Minimizes $\frac{1}{2}\|s - \tilde{r}\|_2^2 + \lambda_{\mathrm{TV}}\sum_t |s_t - s_{t-1}|$ (`1D` Fused Lasso), solved **exactly in non-iterative $\mathcal{O}(L)$ CPU time** via **Condat's (`2013`) taut-string solver**. | Quadratic $L_2$ roughness $\sum(s_t-s_{t-1})^2$ penalizes one `1.0` cliff **$10\times$ harder** than ten `0.1` ramps (`1.0` vs. `0.10`), smearing phase jumps; $L_1$ `TV` penalizes both equally (`1.0`), yielding sharp plateaus! | Powers `VitaBeta` (`CPU-Only` `VitaBeta-β`): **`2.78%`** `4×` no-prefetch `IPC` error with **`0.00 h` GPU** time (Ch. 4, Page 84). |
| **`Q64a`: `PELT` Exact `DP` Pruning** | Minimizes $\sum_j \mathcal{C}(\tau_j{:}\tau_{j+1}) + \beta m$ across $L = 5\times 10^8$ points; Killick's **`PELT`** (`JASA '12`) permanently prunes split $\tau$ whenever $F(\tau) + \mathcal{C}(\tau{:}t) + K \ge F(t)$. | Naive dynamic programming is $\mathcal{O}(L^2)$ (infeasible at $L = 5\times 10^8$); `PELT` guarantees the **exact global `DP` optimum** in **expected $\mathcal{O}(L)$ time** under positive changepoint density (worst-case $\mathcal{O}(L^2)$ on flat plateaus). | Detects global phase transitions across `500M`-instruction slices using `5` `O(1)` prefix sums (Ch. 4, Page 85). |
| **`Q64b`: `AR(1)` Whitening & `BIC`** | Models pipeline/cache drain autocorrelation $s_t = c_j + \phi_j s_{t-1} + \varepsilon_t$ paired with **Bayesian Information Criterion (`BIC`)** penalty $\beta_{\mathrm{cpd}} \propto \sigma_\varepsilon^2 \ln L$. | Flat-mean `L2-PELT` over-splits gradual cache-warmup ramps into staircase false alarms; unscaled penalties over-split noisy long traces as $L$ grows. | `AR(1)-PELT` cuts `2×` `BERTI` `IPC` error from `2.87%` (`L2-PELT`) down to **`2.18%`** on smooth trajectories (Ch. 4, Table 4.7). |
| **`ScaleAndMerge` Budget Bisection** | Centers contrast-weighted windows $[b - h_b(\lambda),\, b + h_b(\lambda)]$ ($h_b(\lambda) = \max(w_{\min}, \lfloor \lambda \Delta_b \rfloor)$, $2w_{\min}=256$) on cuts $b \in \mathcal{C}$ and **bisects $\lambda \ge 0$** until $|U(\lambda)| = \lfloor L/\rho \rfloor$. | Merged union length $|U(\lambda)|$ is **monotonically non-decreasing** in $\lambda$, converging in `~30` binary-search steps within $\pm 2\%$ of any feasible budget ($U(0) \le B$; $b_0=0$ prefix fallback when $\mathcal{C}=\emptyset$). | Retains chronological pre-transition warmup + post-transition refill (`96.8%`/`95.4%` `BWAcc` at `2×`/`4×`, Ch. 4 Alg. 4.1). |
| **`Q65b`: $\log_2(1+\mathrm{RD})$ & $+\varepsilon$ Guard** | Maps cold misses $\mathrm{RD}=\infty \to M_{\max}$, compresses `8`-decade Pareto tails (`0..10^8`) via $\log_2(1+\mathrm{RD}_t)$, and guards `z`-scores via $\sigma + \varepsilon$ ($\varepsilon = 10^{-6}$). | Raw power-law `RD` values explode linear weights; $\log_2$ aligns power-of-two cache tiers (`32 KiB`, `512 KiB`, `2 MiB`) to linear steps, while $+\varepsilon$ prevents division-by-zero on uniform loops ($\sigma \approx 0$). | Preserves numerical stability on phase-free compute kernels like `NPB EP` (`245.2×` `gem5` speedup, Ch. 4). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Recovering discrete phase transitions from bursty pipeline telemetry requires cliff-preserving optimization rather than quadratic smoothing. A moving-average or quadratic L2 roughness penalty charges ten times more for one sharp unit step than for ten gradual tenth-unit steps, smearing real working-set boundaries into ramps. Convex 1D Total Variation instead penalizes the L1 sum of adjacent differences—charging identical cost for one sharp cliff and ten small steps—and Condat's taut-string algorithm finds the exact global minimizer in non-iterative O(L) CPU time, enabling VitaBeta's GPU-free mode to achieve 2.78 percent 4x IPC error.

To segment 500-million-instruction traces without O(L-squared) dynamic programming blowup, Killick's Pruned Exact Linear Time algorithm permanently discards any prior split proven suboptimal by its pruning inequality, guaranteeing the exact global optimum in expected O(L) time under positive segment density. Modeling intra-segment pipeline drain via first-order AR(1) residuals prevents staircase over-splitting on gradual cache-warmup slopes, while scaling the BIC penalty with log L controls false splits on long traces.

Finally, ScaleAndMerge places contrast-weighted windows around detected change points and bisects the width multiplier lambda—exploiting the monotone growth of merged interval unions to match any feasible target budget within two percent—while log-one-plus-RD compression and an epsilon variance guard stabilize Pareto reuse tails and uniform loops.

---

### Foundations C16 (`Q66–Q70, Q20`): Means, `%` vs. `pp` Error Traps, Amortization & `Rust` Systems Rigor

#### 1. Examiner Foundational Question
> *"When must architects use Geometric, Harmonic, or Arithmetic means, how do `MAE` (`pp`), `MAPE` (`%`), `WMAPE`, `P50`/`P90`, and $n_{\mathrm{break}}$ avoid zero-denominator and baseline-conflation traps, and how is zero-leakage rigor enforced across `770` workloads?"*

#### 2. Self-Explanatory Comparison Table

| Concept (`Q#`) | Physical / Mathematical Mechanism | Key Contrast / Examiner Trap | Thesis Link (`Chs. 3–5`) |
| :--- | :--- | :--- | :--- |
| **`Q66a, Q30`: `GM` vs. `HM` vs. `AM`** | **Geometric Mean** $(\prod x_i)^{1/n}$ for normalized speedups; **Harmonic Mean** $n/\sum(1/R_i)$ for equal-work rates (`IPC`); **Arithmetic Mean** for additive cycles and `pp` `MRC` `MAE`. | Arithmetic mean of normalized speedups flips design rankings when changing the reference baseline; arithmetic mean of `IPC` over-weights fast short kernels over long `DRAM`-stalled slices! | Strictly enforced across all speedup geomeans (`9.23×`, `21.3×`, `23.9×`) and equal-instruction `CPI`/`IPC` summaries (`Chs. 3–5`). |
| **`Q67a, Q66b`: `pp` `MAE` vs. `%` `APE`** | **`MAE` (`pp`)** $= |\hat{m} - m|$ (software exact `LRU` stack `MRC`s); **`APE`/`MAPE` (`%`)** $= |\hat{x}-x|/x$ (silicon `NCU` counters); **`WMAPE`** $= \sum|\hat{x}_i-x_i|/\sum x_i$ weights by volume. | **Zero/tiny-denominator traps:** `0.2% vs. 0.1%` miss is `0.1 pp` `MAE` yet `100%` `APE` (e.g., Ch. 3 local `L2` `96.7%` illusion)! Conversely, `0 = 0` streaming GPU `L1` hits (`73.9%` of `SM120` launches) give `0%` median `APE`, requiring nonzero-hit audits (`1.50%–1.70%`) and separate `pp` vs. `%` axes! | Defense Slide 40 isolates software `pp` `MAE` and silicon `%` `APE` onto separate axes alongside `WMAPE` and `L4L` scopes (Ch. 5). |
| **`Q66c, Q67b`: `P50`/`P90` & $r$ vs. $\rho$** | **`P50` (median) + `P90` (90th-percentile tail)** summarize skewed launch errors; **Pearson $r$** measures linear proportionality; **Spearman $\rho$ / Kendall $\tau$** measure monotonic rank order. | Tiny-kernel outliers inflate unweighted `MAPE` without moving `P50`/`P90` or `WMAPE`; high Pearson $r$ from one huge launch does not alone prove pairwise `DSE` ranking ($\rho, \tau$). | Validates `GPUsim` (`r = 0.999` cycle correlation + `P50`/`P90` tails, Ch. 5) and `VitaBeta` ($\tau = 1.00$ prefetcher ranking, Ch. 4). |
| **`Q20, Q68`: $n_{\mathrm{break}}$ & Zero Leakage** | $n_{\mathrm{break}} = \lfloor T_{\mathrm{prep}}/(T_{\mathrm{base}}-T_{\mathrm{fast}})\rfloor + 1$; strictly separates **Calibration** (`42` standalone `clock64()` probes), **Ablation** (`M1..M8`), **Sensitivity**, and **Zero Tuning**. | **Thesis Fig. 5.9 trap:** `"HOTL-Guided / Calibrated"` means *offline regime diagnosis* (`<128 KB` `MSHR`/`STG` vs. `>>128 KB` `.EF` bypass)—at runtime, `HOTL` and the cache state machine never tune or alter each other! | `0` per-benchmark knobs across `625` GPU workloads ($n_{\mathrm{break}}=1$, Ch. 5) and `1` frozen `bfs-10` model across `126` CPU traces ($n_{\mathrm{break}}=2$, Ch. 4). |
| **`Q69, Q70`: `770` Workloads & `Rust`** | Covers `SPEC06/17`, `GAP` (graph), `NPB` (`OpenMP`), `Server` (`JVM`/`Node`), `Rodinia`, `PolyBench`, `SOL-ExecBench`, `FlashInfer`, and `CUTLASS`; `31.4K-LOC` **`Rust`** engine (`GPUsim`). | `Python` suffers interpreter/`GIL` bottlenecks; pointer-heavy `C++` risks data races across `12`-thread `PDES` and host `LLC` pointer-chasing; safe `Rust` `SoA` flat `Vec`s + `Send`/`Sync` keep state `L1`-hot and race-free. | Delivers `555 KIPS` (`4.4×` `Rust` `O(1)` systems factor $\times$ `4.8×` event skip $= 21.3\times$ vs. `Accel-Sim`; `600×` vs. `NCU`, Ch. 5). |

#### 3. Verbal Stage Answer (`60–120s` Spoken Window)

Rigorous architectural evaluation matches every summary statistic to its physical conservation law. Normalized speedup ratios require the geometric mean so rankings remain invariant to baseline choice, equal-instruction throughput rates require the harmonic mean of IPC to respect additive cycle counts, and miss-ratio curves use arithmetic percentage-point MAE. Because unweighted relative APE explodes whenever denominators approach zero and collapses to zero when streaming GPU launches record zero L1 hits, we pair nonzero-hit cohort MAPE with volume-weighted WMAPE, P50 medians, P90 tails, linear Pearson r, and rank-order correlation.

On stage, we also enforce strict baseline and calibration hygiene: multi-size analytical HOTL curves in percentage points are validated solely against exact software sectored LRU stacks, never mixed with fixed-capacity silicon Nsight Compute relative errors. Likewise, "HOTL-guided" in Thesis Figure 5.9 denotes offline architectural regime diagnosis—separating short-reuse MSHR coalescing from streaming Evict-First bypass—while at runtime the sectored cache simulator and online HOTL analyzer execute completely independently, with zero per-benchmark tuning across all 770 SPEC, GAP, NPB, Server, Rodinia, PolyBench, FlashInfer, CUTLASS, and SOL-ExecBench workloads, breaking even at one to two DSE runs.

Finally, implementing GPUsim in 31,400 lines of safe Rust packs per-SM scoreboards and five-integer HOTL shadow states into cache-hot structure-of-arrays vectors with compile-time Send and Sync race freedom across 12 PDES threads, reaching 555 KIPS and 600-fold speedup over Nsight Compute.
