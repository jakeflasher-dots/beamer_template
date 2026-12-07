# Part I Technical Defense Q&A — `GPUsim` (`Pages 6–44` · Chapter 5)

> **Scope:** Complete technical committee defense audit covering all 18 substantive `GPUsim` questions across `Pages 6–44` (`Slides 5–43 / 101`): pre-RTL binary-trace boundaries, post-Volta `SMSP` and sectored `128B`/`4×32B` hardware physics, conservative multi-SM `PDES` causality, `CuTe` coalescing and $\mathbb{F}_2$ shared-memory swizzling, coupled sectored locality theory (Theorems 5.5.1 & 5.5.2 and `Volume-Clock Sectored HOTL`), calibration hygiene, end-to-end `NVBit` amortization, forensic `Nsight Compute` (`NCU`) counter validation, dual-issue and async-overlap boundaries, and methodological unification with Parts II–III.

---

## GPUsim Q1: Pre-RTL SASS Trace Scope vs. Unbuilt ISA (`Pages 6–7`)

**Committee Question:** Chapter 5 promises fast pre-RTL exploration for unbuilt GPUs, yet `GPUsim` replays compiled 128-bit native SASS traces captured via `NVBit` and `cuobjdump` on existing `SM86` and `SM120` silicon. How can a binary-trace engine evaluate an unbuilt GPU before silicon exists, and why don't you claim a $21\times$ speedup from plotting 21 cache sizes?

| Exploration Dimension | SASS Binary-Trace Role | Supported Sweep / Mechanism | Boundary & Cost Audit |
| :--- | :--- | :--- | :--- |
| **Core Datapath & Queues** | Pre-RTL organization sweep under backward-compatible ISA | `SMSP` pipe latencies, `II`, `4`-slot `MIO` depth $C$, `2`-bank RF + `.reuse` `RFC` | Valid on unmodified binaries whenever variable pipes use `B0..B5` |
| **Cache & Sector Hierarchy** | Closed-loop timing + online $\mathcal{O}(1)$ working-set profiling | `L1TEX`/`L2` sizes (`128 B`–`128 MiB`), `4×32B` sectors, `MSHR`s, `.EF`, write-validate | `MRC` locates 1–2 knees (`<2.1%` cost); targeted runs give closed-loop `IPC` |
| **NoC & DRAM Bandwidth** | Parameterized interconnect & channel saturation sweeps | `L2` slice latency (`160`–`260c`), `XBAR` flits, `GDDR6X`/`GDDR7`/`HBM` rate $R_{\mathrm{dram}}$ | Sweeps bandwidth and round-trip latency directly on frozen sector traces |
| **One-Time `NVBit` Capture** | Amortized trace extraction (`NVBit 1.8.1` + offline coalescing) | Compresses `588 MB` per-lane trace `9.9×` to `59 MB` (`~8.3 h` across both GPUs) | Paid once ($n_{\mathrm{break}} = 1$ vs. `Accel-Sim` / `MICRO'25`); `NCU` locked to 1 chip |
| **Single-Pass `MRC` Claim** | $\mathcal{O}(1)$ Sectored `HOTL` vs. $\mathcal{O}(\log M)$ trees & CPU `HOTL` | Avoids `10×`–`20×` `Olken` slowdown and `15.7`–`19.6 pp` CPU `HOTL` sector error | Zero strawman "$21\times$ re-run" claim (`Mattson '70` already single-pass) |
| **Brand-New Unbuilt ISA** | Hard scope boundary requiring compiler or functional frontend | E.g., `SM90` `WGMMA` or `SM100` `tcgen05`/`TMEM` absent in `SM86` SASS (`50%`–`99%` gap) | Requires early internal `ptxas` or ISA emulator to emit instruction trace |

**Key Visual Takeaway:** SASS traces enable fast pre-RTL microarchitectural organization and cache sizing under an existing ISA (`9.9×` compressed once), while brand-new unbuilt opcodes require an early compiler or emulator frontend.

**Verbal Stage Answer (`60–120s`):**
Just as CPU architects use `ChampSim` `x86` traces and GPU teams use `Accel-Sim` or `NVArchSim` `SASS` traces, pre-RTL microarchitecture exploration primarily sweeps organization and sizing parameters under a backward-compatible ISA before writing Verilog. From a single `NVBit 1.8.1` capture compressed `9.9` times down to `59` megabytes, `GPUsim` sweeps sub-core initiation intervals, `MIO` queue depths, register-file `.reuse` caches, sectored `L1` and `L2` capacities, `MSHR` counts, and `GDDR` or `HBM` bandwidths—parameters that physical `Nsight Compute` profiling can never alter.

At the same time, we draw a strict ISA boundary. Pure binary tracing cannot invent brand-new instructions or compiler schedules that do not yet exist in `ptxas`—for instance, predicting Hopper `WGMMA` or Blackwell `tcgen05` and `TMEM` performance from an Ampere `SM86` binary fails by `50` to `99` percent if specialized instructions go unmodeled. Evaluating brand-new ISA extensions requires pairing our timing backend with an early internal compiler or functional ISA frontend.

Regarding cache profiling, we never claim a `21`-times speedup from plotting `21` cache capacities in one pass, because Mattson established single-pass stack profiling in `1970`. The real trade-off on GPUs is that exact sectored stack trees slow our `552.6 KIPS` engine down `10` to `20` times, while $\mathcal{O}(1)$ CPU `HOTL` mispredicts sectored GPU warp bursts by `15.7` to `19.6` percentage points. Our $\mathcal{O}(1)$ sectored `HOTL` finds the one or two working-set knees at `2` percent overhead so architects run closed-loop `IPC` timing only at candidate knees.

---

## GPUsim Q2: Shared Line Tag / 4×32B Sectors & 6 MiB vs. 96 MiB L2 (`Page 8`)

**Committee Question:** Why do post-Volta GPUs pair one shared `128B`-line tag with four `32B` valid sectors instead of pure `32B` lines or monolithic `128B` CPU lines, when does sectoring backfire, and how does scaling `L2` by $16\times$ from `SM86` (`6 MiB`) to `SM120` (`96 MiB`) shift caching behavior?

| Cache / Die Design | Tag & Data Organization | Hardware Efficiency Benefit | Pathological Regime / Simulation Impact |
| :--- | :--- | :--- | :--- |
| **Monolithic `128B` Lines** | `1` tag per `128B` line; fetches full `128B` on any miss | Matches `32 × 4B` coalesced `FP32` warp loads (`1` tag) | Wastes `75%` (`96B/128B`) `XBAR` and `GDDR` pin bandwidth on sparse `32B` gathers (`44.5%` L1 miss error) |
| **Pure Uncoupled `32B` Lines** | `1` independent tag per `32B` hardware atom | Zero over-fetch on `32B` `GDDR6X`/`GDDR7` bursts | Quadruples (`4×`) tag SRAM area (`786K -> 3.15M` L2 tags on `SM120`), CAM power, and `MSHR` ports |
| **Shared Line Tag + `4×32B` Sectors** | `1` shared `128B`-line tag + `4`-bit valid/dirty mask | `1` tag for `128B` coalesced warps + exact `32B` pin bursts | **Tag-starvation backfire:** `1`-sector sparse gathers leave `75%` SRAM invalid, evicting at $C/4$ bytes |
| **`GA102` `SM86` (`6 MiB` L2)** | `84` SMs, `48` slices, `210c` min L2, `466c` `GDDR6X` | Medium AI weight/KV tiles overflow `6 MiB` L2 | `L1TEX` defaults to `.CA` (cache-all) to shield SMs from `466c` off-chip DRAM penalties |
| **`GB202` `SM120` (`96 MiB` L2)** | `170` SMs, `16×` L2, `160c` min / `260.4c` avg, `550c` `GDDR7` | Absorbs LLM working sets on-die (`160c` vs. `550c`) | Shifts `L1TEX` default to `.EF` streaming (`60.7% -> 1.7%` error); creates `96 MiB` cliff (`6.82%` APE / `17.01%` WMAPE) |

**Key Visual Takeaway:** Shared `128B`-line tags with `4×32B` sectors align `32B` DRAM/crossbar atoms with `128B` coalesced warps at one-fourth the tag SRAM cost, while `SM120`'s `96 MiB` L2 shifts `L1TEX` default insertion from `.CA` to `.EF` streaming.

**Verbal Stage Answer (`60–120s`):**
Pairing one shared line tag with four `32`-byte sectors across a `128`-byte cache line resolves a fundamental tension between DRAM pin physics and warp coalescing. Across `GDDR6X` and `GDDR7`, one `32`-bit channel burst of eight transfers equals `32` bytes, matching one on-chip crossbar flit. If GPUs fetched monolithic `128`-byte lines like CPUs, sparse embedding gathers or paged KV-cache reads needing `32` bytes would waste `75` percent of crossbar and DRAM pin bandwidth on three unrequested sibling sectors. Conversely, tagging every `32`-byte sector as an independent line would quadruple associative tag SRAM area and comparator power across a `96`-megabyte L2 from `786` thousand to `3.15` million tags, even though coalesced `32`-lane `FP32` warps naturally span `128` contiguous bytes.

Coupled `128`-byte-line tags do backfire under one specific access pattern: strided or random gathers that touch only one `32`-byte sector per `128`-byte region. Each sector consumes a full `128`-byte-line tag slot while `75` percent of data SRAM remains invalid, causing tag-starvation evictions at one quarter of nominal byte capacity—the exact coupling formalized in Theorem `5.5.1`.

Scaling L2 sixteen-fold from `6` megabytes on Ampere `GA102` to `96` megabytes on Blackwell `GB202` reshapes `L1TEX` policy. Because `96` megabytes absorbs working sets on-die at `160` local cycles versus `550` `GDDR7` cycles, Blackwell inserts streaming global loads with `.EF` evict-first priority (`60.7%` to `1.7%` L1 error when modeled), while creating cross-GPC NUMA spread (`160` floor vs. `260.4` mean cycles) near the `96`-megabyte capacity cliff.

---

## GPUsim Q3: 4 SMSP Sub-Cores, 2-Bank RF & 4-to-1 MIO (`Page 9, 17`)

**Committee Question:** Why did post-Volta GPUs replace SM-wide 48-warp schedulers and 16-bank operand collectors with four static `w mod 4` `SMSP` sub-cores and `2`-bank register files, what happens on low-warp CTAs, and how does `GPUsim` model `4`-to-`1` `MIO` crossbar throttling?

| Microarchitectural Block | Physical / Model Design | Area, Wire & Throughput Rationale | Edge-Case Behavior & Scope Boundary |
| :--- | :--- | :--- | :--- |
| **Pre-Volta Collector SM** | SM-wide `48`-warp arbiter + `16`-bank RF + `16×16` crossbar | Any warp reaches any pipe via dynamic collector banks | Prohibitive wire capacitance and multi-cycle routing delay above `2 GHz` (`2.925 GHz` on `SM120`) |
| **Static `4 SMSP` Split** | Pins warp $w \mapsto w \bmod 4$ (`12` warps, `64 KiB` RF/SMSP) | Cuts crossbar fan-in `4×`; `4` private math issues/clk/SM | A `1`-warp CTA (`w=0`) populates only `SMSP 0`, leaving `SMSP 1..3` idle (`25%` SM peak reproduced) |
| **`2-Bank` RF + `.reuse`** | $R_{2k}$ / $R_{2k+1}$ (`1R1W`/bank) + `4`-slot `.reuse` `RFC` + `URF` | Compiler parity coloring + greedy `CGGTY` `RFC` hits absorb `>85%` conflicts | Uncached 3-source parity collision (`FFMA`/`IADD3`/`HMMA`) adds `+3c` stall; warp switch overwrites slot |
| **`SM86` vs. `SM120` Pipes** | `SM86`: dual `16 FP32 + 16 FP32/INT32` (`4c`); `SM120`: unified `32` (`2c`) | Architecture-parameterized pipe latencies and initiation intervals | Async `1W` writeback port collisions abstracted, contributing to `11.6%`–`15.7%` compute-dense Active IPC error |
| **`4`-to-`1` `MIO` Funnel** | `4` `SMSP`s share SM `LSU`/`SMEM`/`TMA` (`<= 1 req / 2c`) | Per-SMSP `4`-slot release ring $\rho_{k-4}$ + shared $\tau_{\mathrm{shared}}(\mathrm{SM}_i)$ | Reproduces `II=2c` MIO throttling + `32`-bank wavefront serialization ($W_{\mathrm{wf}}\Delta_{\mathrm{wf}}$) in $\mathcal{O}(1)$ |

**Key Visual Takeaway:** Slicing each SM into four `w mod 4` `SMSP`s with `2`-bank `.reuse` RFs closes timing at `2.925 GHz`, while timestamp rings $\rho_{k-4}$ and $\tau_{\mathrm{shared}}$ capture `4`-to-`1` `MIO` backpressure without cycle arrays.

**Verbal Stage Answer (`60–120s`):**
Routing `48` warps dynamically across a `256`-kilobyte, `16`-bank register file through `16`-by-`16` operand-collector crossbars cannot close timing cleanly at `2` to `2.925` gigahertz. NVIDIA solved this wire-scaling wall by slicing each SM into four physically local `SMSP` quadrants via static `w mod 4` assignment, giving each sub-core `12` warps and a compact `64`-kilobyte, `2`-bank `1R1W` SRAM. Compiler even-odd register coloring, scalar uniform registers, and the `4`-slot `.reuse` operand cache—kept live while `CGGTY` stays greedy on the active warp—absorb over `85` percent of read-bank conflicts, while uncached `3`-source parity collisions inject a deterministic `+3`-cycle stall and warp switches overwrite `(slot, bank)` tags.

Static `w mod 4` partitioning also explains low-occupancy utilization cliffs. Because consecutive CTA warps (`w = 0, 1, 2, 3`) stripe round-robin across `SMSP 0` through `3`, any CTA with four or more warps balances all quadrants. A single-warp micro-kernel (`w = 0`), however, populates only `SMSP 0` and leaves `SMSP 1` through `3` completely idle at `25` percent peak SM issue throughput—an exact hardware ceiling our sub-core model reproduces automatically.

While `FP32` and `INT32` pipes execute privately inside each `SMSP` (`4c` dual-path on `SM86`, `2c` unified on `SM120`), memory and `SMEM` instructions funnel through a `4`-to-`1` `MIO` arbiter (`<= 1` request per `2` clocks), which `GPUsim` models in $\mathcal{O}(1)$ via per-`SMSP` `4`-slot release rings $\rho_{k-4}$ and SM-shared $\tau_{\mathrm{shared}}(\mathrm{SM}_i)$ timestamps.

---

## GPUsim Q4: 78.5%–80.7% All-SM Stalls & SIMT vs. OoO CPU (`Pages 10–11, 15`)

**Committee Question:** Why do `48`-warp zero-overhead SMs still suffer `78.5%–80.7%` zero-issue cycles (and how is that derived from `NCU` `Active IPC`), why do cycle-stepped in-order GPU simulators (`26–54 KIPS`) run slower than out-of-order CPU `ChampSim` (`180 KIPS`), and why does loop pruning work on CPUs yet fail on GPUs?

| Audit Dimension | Physical / Silicon Ground Truth | Mathematical Bound or Simulator Cost | Consequence for Chapters 4 & 5 |
| :--- | :--- | :--- | :--- |
| **Zero-Issue Cycle Bound** | `NCU` `Active IPC`: `0.228` (`SM86`), `0.196` (`SM120`) across `644.3M` cyc | For $k \in \{0..4\}$ issues/cyc, $P(k=0) \in [1-\mathrm{IPC}, 1-\mathrm{IPC}/4]$ | Silicon floor $\ge 77.2\%$ (`SM86`) / $\ge 80.4\%$ (`SM120`); exact sim count `78.5%` / `80.7%` |
| **Why `48` Warps Stall** | Register-heavy AI kernels (`128`–`255` regs/thread) + `WARPSYNC` active masks | Caps residency at `8`–`16` warps/SM (`2`–`4` warps/SMSP) in SPMD lockstep | All warps issue tile `LDG`/`TMA` (`160`–`550c`) and hit `DEPBAR`/`BAR.SYNC` together |
| **Warp vs. Thread `KIPS`** | `1` warp inst $\le 32$ scalar threads (`244.9M` warp = `7.84B` thread) | Cycle GPU ticks `84`–`170` SMs $\times 76$ stage arrays (`6,384`–`12,920`/clk) | `MICRO'25` `25.9` warp `KIPS` (`533`–`641 MiB`) vs. `GPUsim` `552.6` warp `KIPS` (`~17.7M` thread `IPS`, `59.4 MiB`) |
| **In-Order `SIMT` (`GPUsim`)** | `0` branch speculation, `0` `RAT` rename, `0` `512`-entry `ROB` | $\tau_{\mathrm{ready}}(w)$ is algebraically exact (`0.00%` jump error); `BAR.SYNC` + `MSHR`s couple warps | Enables exact idle-cycle jumping (`Part I`), but forbids interior warp/loop deletion |
| **Speculative `OoO` (`VitaBeta`)** | `TAGE` speculation + `512`-entry `ROB` + `SPP`/`Bingo`/`BERTI` | Tight intra-window coupling forbids long clock jumps; `>80%` steady CPU loops | Enables `PELT` loop pruning (`9.23×`–`23.9×` trace compression in `Part III`) |

**Key Visual Takeaway:** Low warp residency (`8–16` warps/SM) and SPMD phase lock force `78.5%–80.7%` all-SM stalls; non-speculative SIMT enables exact event jumping (`552.6` warp `KIPS`), whereas private-cache OoO CPUs favor `PELT` loop pruning.

**Verbal Stage Answer (`60–120s`):**
We can bound all-SM zero-issue cycles directly from silicon `Nsight Compute` counters. Because an SM contains four `SMSP` sub-cores issuing $k \in \{0,1,2,3,4\}$ warp instructions per clock, $\mathrm{Active\ IPC} = \mathbb{E}[k] \ge P(k \ge 1)$, which forces the zero-issue fraction $P(k=0)$ to lie strictly between $1 - \mathrm{Active\ IPC}$ and $1 - \mathrm{Active\ IPC}/4$. Given `NCU` `Active IPC` of `0.228` on `SM86` and `0.196` on `SM120` across `644.3` million active cycles, at least `77.2` and `80.4` percent of SM clocks issue zero instructions even without co-issue, and multi-SMSP co-issue puts exact counts at `78.5` and `80.7` percent. Physically, modern Tensor-Core and LLM kernels allocate `128` to `255` registers per thread, capping occupancy at `8` to `16` warps per SM (`2` to `4` per `SMSP`), and SPMD warps reach `160`-to-`550`-cycle `DEPBAR` and `BAR.SYNC` barriers in phase.

Although one warp instruction represents up to `32` scalar threads (`552.6` warp `KIPS` equals `17.7` million scalar thread `IPS`), cycle-driven C++ GPU simulators crawl at `25.9` to `54.3` warp `KIPS` because they tick `6,384` to `12,920` pipeline stage arrays across `84` to `170` SMs on every idle clock while dynamically coalescing `32` lane addresses inside `600`-megabyte heaps.

That architectural contrast directly shapes Parts I and III: non-speculative SIMT makes $\tau_{\mathrm{ready}}(w)$ deterministic for exact idle-clock jumping while `BAR.SYNC` and `MSHR`s forbid loop deletion, whereas `512`-entry CPU `ROB`s forbid clock jumping while private-cache loops enable `VitaBeta`'s `9.2`-to-`23.9`-times loop pruning.

---

## GPUsim Q5: CTA/Barrier Sampling & Akita vs. Next-Event Engine (`Pages 12, 16`)

**Committee Question:** State-of-the-art GPU samplers (`TBPoint`, `Photon`, `STEM`) sample whole CTAs or synchronized barrier intervals rather than dropping single warps, and `MGPUSim`/`Akita` already uses discrete-event "Smart Ticking." Why do both still stall at `26–90 KIPS` on modern AI workloads, and is `MICRO'25`'s `20.4%` IPC error a fair baseline?

| Baseline / Framework | True Mechanism (No Strawman) | Structural Bottleneck on Modern AI Kernels | Throughput & Accuracy Audit |
| :--- | :--- | :--- | :--- |
| **Whole-CTA / Barrier Sampling** | `TBPoint`, `Photon` (`MICRO'23`), `STEM` (`MICRO'25`) preserve `BAR.SYNC` | Must still simulate all co-resident warps across `84`–`170` SMs inside every sampled slice | Cross-CTA `128 KiB` `L1TEX`/`MSHR` & cross-SM `L2` contention forbids dropping co-resident CTAs |
| **Short-Tile AI Kernels** | `SOL-ExecBench`, `FlashInfer`, persistent `CUTLASS` single-wave tiles | Execute only `1`–`4` outer tile iterations (`TMA` prologue + pipelined body + epilogue) | Almost zero stationary interior loops to prune; `78.5%`–`80.7%` stalls persist *inside* each tile |
| **`Akita` / `MGPUSim` `DES`** | `>870` clocked `TickingComponent`s; unsubscribes only when *all* buffers empty | During `457c` `DEPBAR` stall, resident warps and pending `MSHR`s remain non-empty (`s.cycleLeft--`) | Degrades to $\Delta t = 1$ `Tick(c, t+1)` heap churn (`27`–`89.5 KIPS`), slower than flat arrays |
| **`MICRO'25` Fairness Check** | Published `13.5%`–`17.4%` cycle MAPE on Rodinia/PolyBench (`RTX A6000`/`5070 Ti`) | Inherited legacy `Accel-Sim` cache assumptions (no `.EF`, `4b` `MSHR`, `LDGSTS`, write-validate) | Uncalibrated `SM120` AI corpus: `20.40%` IPC APE & `39%`–`60.7%` L1/L2 MAE (`25.9 KIPS`) |
| **`GPUsim` Next-Event Engine** | Closed-form intra-SM timestamps + L2-only global heap $\mathcal{Q}$ | Skips `78.5%`–`80.7%` idle SM cycles with zero heap churn during `DEPBAR` waits | `552.6 KIPS` (`21.3×` vs. `MICRO'25`), `9.20%`/`9.94%` IPC APE; runs *underneath* `Photon`/`STEM` |

**Key Visual Takeaway:** Barrier samplers still face `78.5%–80.7%` intra-tile stalls on short `1–4`-tile AI kernels, and `Akita`'s `>870` components re-tick at $\Delta t=1$ whenever MSHRs are non-empty; `GPUsim` jumps directly to wakeup timestamps at `552.6 KIPS`.

**Verbal Stage Answer (`60–120s`):**
State-of-the-art GPU samplers like `TBPoint`, `Photon`, and `STEM` sample whole CTAs or synchronized barrier-to-barrier intervals across all warps simultaneously, so they never deadlock `BAR.SYNC`. Their limitation on modern AI workloads is twofold. Because up to `48` warps from multiple CTAs share `L1TEX` sector `MSHR`s per SM while `170` SMs contend for shared `L2`, barrier samplers must still simulate every co-resident warp across all active SMs during each sampled interval. Worse, `SOL-ExecBench` and `FlashInfer` kernels—such as `RMSNorm`, fused `RoPE`, paged-KV decode, and single-wave `CUTLASS` tiles—often execute only one to four outer tile iterations per CTA where `TMA` prologue, body, and epilogue overlap, leaving almost no stationary interior loops to prune while still suffering `78.5` to `80.7` percent zero-issue stall cycles inside every tile. `GPUsim` skips those intra-tile stalls inside the engine itself and can run directly underneath `Photon` or `STEM` on multi-thousand-kernel workloads.

`Akita` and `MGPUSim` stall at `27` to `89.5 KIPS` for a different reason: `Akita` decomposes a GPU into over `870` `TickingComponent`s and unsubscribes a component only when every internal buffer and `MSHR` is completely empty. During a `457`-cycle DRAM wait, resident warps and pending `MSHR`s keep components subscribed, flooding the event heap with $\Delta t = 1$ ticks every cycle.

On `MICRO'25`, we distinguish its published `13.5` to `17.4` percent Rodinia/PolyBench error from its `20.40` percent IPC and `39` to `60.7` percent cache error on our `SM120` AI corpus before adding `.EF`, sector `MSHR`, and write-validate rules.

---

## GPUsim Q6: Multi-SM PDES Lookahead, Causality & Datacenter DSMEM (`Pages 14, 20–21, 43`)

**Committee Question:** How does `0.00%` cycle error in Proposition 1 differ from `9.2%–9.9%` silicon error, why don't `MEMBAR` ($\underline{t}=t_{\mathrm{req}}$) or non-blocking `STG` ($\underline{t}=+\infty$) cause Chandy-Misra-Bryant null messages, deadlocks, or L2 causality violations, and doesn't `30–60c` `H100`/`B200` `DSMEM` break your `160–210c` lookahead?

| Theorem / Corner Case | Exact PDES Mechanism | Causality / Equivalence Proof | Overhead & Scope Audit |
| :--- | :--- | :--- | :--- |
| **Proposition 1 (`0.00%` Parity)** | Next-event loop (`Alg. 5.1`, $\Delta t \ge 1$) vs. $\Delta t = 1$ stepping | `T_event == T_cycle` to the exact integer cycle across all `625` workloads | Requires non-speculative warps + time-invariant `CGGTY`; distinct from `9.2%`/`9.9%` silicon NCU APE |
| **Central Heap $\mathcal{Q}$ vs. CMB** | Shared-memory global min-heap $\mathcal{Q}$ across `84`–`170` SMs | SMs run locally to $\min(\tau_{\mathrm{ready}}, \tau_{\mathrm{hor}})$ and push 1 wakeup node | Zero $P \times P$ peer null-message flooding; `+1.37%` measured multi-SM sync overhead |
| **Fenced `STG + MEMBAR`** | Zero lookahead $\underline{t}(u) = t_{\mathrm{req}}$ yields SM to $\mathcal{Q}$ at $t_{\mathrm{req}}$ | Strict tie-breaking `Fill < Req < Wake` processes `L2 Req @ t_req` before `Wake` | Schedules `Write-Ack` at $t_{\mathrm{ack}} \ge t_{\mathrm{req}} + L_{\mathrm{L2,hit}} > t_{\mathrm{req}}$; zero wait-graph cycle |
| **Non-Blocking `STG` ($+\infty$)** | Pushes `L2 Req @ 108` into $\mathcal{Q}$ while `SM 0` leaps `100 -> 500` | Global min-heap $\mathcal{Q}$ pops `Req @ 108` strictly before `SM 1 Wake @ 150` | Exact L2 LRU/dirty state at `t=150`; `SM 0` had $\mathcal{U}_0 = \emptyset$ so peer L2 ops cannot alter `100..500` |
| **`SM120` `160c` NUMA Floor** | `GB202` `96 MiB` L2: `160c` GPC-local floor vs. `260.4c` cross-die avg | Proposition 2 requires true lower bound $\underline{t} \le L_{\min}$, mandating `160c` | Guarantees PDES safety; scalar hit latency vs. 11-GPC NoC hops documented in §5.8.1 |
| **`SM90`/`SM100` `DSMEM` (`30c`)** | Datacenter `DSMEM` links CTAs inside one GPC cluster (`~30`–`60c`) | Two-tier window: $\Delta_{\mathrm{cluster}} \approx 30\text{c}$ intra-GPC, $\Delta_{\mathrm{L2}} = 160$–`210c` cross-GPC | `WGMMA`/`TMEM` map to warpgroup completion timestamps (`warpgroup.wait`); `256 KIPS` as $f_{\mathrm{stall}}\to 0$ |

**Key Visual Takeaway:** Proposition 1 proves `0.00%` engine drift vs. $\Delta t=1$ stepping, shared-heap tie-breaking (`Fill < Req < Wake`) prevents `MEMBAR`/`STG` causality bugs at `+1.37%` sync cost, and two-tier cluster horizons extend cleanly to `30c` `DSMEM`.

**Verbal Stage Answer (`60–120s`):**
Proposition `1`'s `0.00` percent cycle error and our `9.20` to `9.94` percent silicon `APE` compare against two distinct references: `0.00` percent proves exact integer-cycle equivalence between next-event jumping ($\Delta t \ge 1$) and cycle-by-cycle stepping ($\Delta t = 1$) of our non-speculative `CGGTY` state machine across all `625` workloads, whereas `9.20` and `9.94` percent compare that model against physical `Nsight Compute` silicon under locked clocks. Because all SMs share one in-memory timestamp min-heap $\mathcal{Q}$ rather than distributed Chandy-Misra-Bryant peer channels, SMs exchange zero null messages at just `1.37` percent synchronization overhead.

Neither `MEMBAR` nor non-blocking `STG` can deadlock or violate L2 causality. Setting $\underline{t} = t_{\mathrm{req}}$ on `MEMBAR` yields the fencing SM at $t_{\mathrm{req}}$; strict event ordering (`Fill` before `Req` before `Wake`) processes `L2 Req @ t_req` first and schedules `Write-Ack` at $\ge t_{\mathrm{req}} + 160\text{c} > t_{\mathrm{req}}$ with no cycle. For non-blocking `STG` ($\underline{t} = +\infty$), even if `SM 0` inserts `Req @ 108` and jumps locally from `100` to `500`, $\mathcal{Q}$ still pops global minimum `Req @ 108` strictly before sleeping `SM 1` wakes at `150`, while `SM 0` had $\mathcal{U}_0 = \emptyset$ during `100..500` so nothing `SM 1` does in L2 can alter `SM 0`'s local register slice. Using `SM120`'s `160`-cycle GPC-local floor rather than the `260.4`-cycle cross-die mean preserves strict lower-bound safety.

On Hopper and Blackwell datacenter `SM90`/`SM100`, `30`-to-`60`-cycle `DSMEM` is hardware-confined to CTAs inside one GPC cluster, so PDES generalizes cleanly to a two-tier window ($\Delta_{\mathrm{cluster}} \approx 30\text{c}$ intra-GPC, `160–210c` cross-GPC) while `WGMMA` and `TMEM` map onto warpgroup `DEPBAR`-style timestamps.

---

## GPUsim Q7: 23-Bit SASS Control, DEPBAR FIFOs & 514c Tile Audit (`Pages 13, 18–19, 22, 25, 43`)

**Committee Question:** Why do the six SASS fields on Page 19 sum to `21` bits (`[127:105]` vs. thesis `[63:41]`), how do `RdBar` (`WAR`), `DEPBAR.LE SBb, cnt` (`cnt > 0`) out-of-order fills, and dynamic intra-SM hazards work without cycle stepping, and how do `20` steps and `t_fill = 467` arise in the `514`-cycle GEMM trace?

| Core Timing Mechanism | Exact Bit / Timestamp Formulation | Why Cycle Fidelity Holds ($\Delta t \ge 1$) | Worked Trace / DSE Audit |
| :--- | :--- | :--- | :--- |
| **`23-Bit` SASS Bit Map** | `21b` active (`Wait 6 + Y 1 + Stall 4 + Wr 3 + Rd 3 + Reuse 4`) + `2b` `[127:126]` | `128b` SASS = `QWORD0 [63:0]` + `QWORD1 [127:64]`; `[127:105]` $\equiv$ upper `[63:41]` | `RdBar` protects async `MIO`/`LSU` operand reads (`WAR` without `RAT`); `WrBar` guards `RAW` |
| **Dynamic Intra-SM Hazards** | `+3c` RF conflict, `RFC` switch, $W_{\mathrm{wf}}\Delta_{\mathrm{wf}}$ SMEM, `39c` L0I, MSHR retry | Evaluated at $\Delta t = 1$ on active issue clocks and stamped into $t_{\mathrm{next}}$ | Once all 4 `SMSP`s block, zero ops issue so no RF/RFC/SMEM state changes before wakeup |
| **`DEPBAR.LE SBb, cnt` FIFO** | Per-warp, per-barrier FIFO $F[w, \mathrm{B}_b]$ for multi-stage `cp.async` (`cnt > 0`) | `wait_group cnt` requires oldest $K - \mathrm{cnt}$ issued bundles in FIFO order to retire | Wakes at prefix max $\tau_{\mathrm{bar}} = \max_{1 \le j \le K-\mathrm{cnt}} t_{\mathrm{done}}(p_j)$ under out-of-order DRAM/L2 fills |
| **`514c` GEMM Arithmetic** | `12` active issue clocks + `8` jumps = `20` engine steps (`38,152` shifts saved) | Clamp `10 -> 210` resolves *both* `w0` (`t_req=0`) & `w4` (`t_req=1`) since $0,1 \le 210$; wakes on `Fill @ 467` | `t_fill = 467, 468` = `466c` base `GDDR6X` + `1c` L1 MSHR & `512B` channel serialization (`Eq. 5.3`) |
| **1-Stage vs. Pipelined GEMM** | Worked `514c` trace is 1-stage (`DEPBAR 0`, `97.7%` stalled) for single-slide clarity | Production multi-stage `CUTLASS` BF16 GEMM overlaps `LDGSTS` + `HMMA` (`27.7%` active, `72.3%` stalled) | Runs at `256.3 KIPS` (`10.2×` vs. `MICRO'25`) with `0.00%` cycle parity under async pipelining |
| **Static `Stall` DSE Limit** | Sweeping fixed-pipe ALU latency *above* compiled `4b` `Stall` (`4c -> 6c`) without `ptxas` | Static `4b` field would under-stall RAW consumers unless `t_reg[w,r]` scoreboard is enabled | All variable-latency sweeps (`L1`/`L2`/`DRAM`, `MSHR`s, `BW`, `II`) use `B0..B5` on unmodified SASS |

**Key Visual Takeaway:** Bits `[127:105]` equal upper-word `[63:41]` (`21` scheduling + `2` reserved bits), prefix-max `DEPBAR` FIFOs preserve multi-stage async overlap under out-of-order DRAM fills, and `B0..B5` scoreboards support full memory/cache DSE on unmodified binaries.

**Verbal Stage Answer (`60–120s`):**
In NVIDIA's post-Volta `128`-bit SASS encoding, bits `[127:105]` of the full instruction bundle are literally bits `[63:41]` of the upper `64`-bit control word (`127 - 64 = 63`), consisting of the `21` active dependency bits drawn on Page `19` plus `2` upper issue-control bits (`[127:126]`). Because in-order SIMT warps lack register renaming, `RdBar` protects source registers read asynchronously from decoupled `MIO` queues (`WAR`), while `WrBar` guards destination writebacks (`RAW`). For multi-stage `LDGSTS` pipelines using `DEPBAR.LE SBb, cnt` (`cnt > 0`), each barrier maintains an issue-order FIFO and wakes at the prefix maximum $\max_{1 \le j \le K-\mathrm{cnt}} t_{\mathrm{done}}(p_j)$, enforcing exact `cp.async.wait_group` retirement even when younger L2 hits return ahead of an older DRAM miss.

Runtime intra-SM hazards—`+3`-cycle `2`-bank RF conflicts, `.reuse` cache overwrites, `32`-bank `SMEM` wavefronts, `39`-cycle `L0` I-cache misses, and `MSHR`-full reservation retries—are evaluated at $\Delta t = 1$ during active issue cycles and stamped into $t_{\mathrm{next}}$. In the `514`-cycle GEMM trace, clamping `10` to `210` resolves both `w0` (`t_req=0`) and `w4` (`t_req=1`) in one stop because $0, 1 \le 210$, putting `SM 0` to sleep until `Fill @ 467` (`466c` `GDDR6X` plus `1c` MSHR/channel serialization) for `20` total steps (`12` issues + `8` jumps), while full multi-stage `CUTLASS` BF16 GEMM (`72.3%` stalled) runs `10.2` times faster at `256.3 KIPS`.

For pre-RTL DSE, `B0..B5` scoreboards handle all variable-latency `L1`/`L2`/`DRAM` sweeps on unmodified SASS, whereas lengthening fixed-pipe `FMA` latency without recompiling requires lightweight `t_reg[w,r]` RAW timestamps.

---

## GPUsim Q8: 32-Lane Coalescing, TMA & $\mathbb{F}_2$ SMEM Swizzle (`Pages 18, 23–24`)

**Committee Question:** Does `GPUsim` restrict kernels to static affine `CuTe` layouts, how do offline coalescing, predicated lanes, and uniform-register `UTMALDG` descriptors work losslessly, and how does sub-warp phase modeling cut `SM120` shared bank-conflict error from `90.35%` to `2.18%`?

| Memory / SMEM Mechanism | Exact Trace & Timing Implementation | Hardware Fidelity Preserved | Validation & Candid Scope Boundary |
| :--- | :--- | :--- | :--- |
| **Dynamic Indirect Gather** | `NVBit 1.8.1` intercepts runtime `64b` effective byte addresses + `32b` active mask $\mathcal{A}_r$ | `CuTe` is pedagogical; paged KV (`FlashInfer`) & MoE routing (`SOL`) trace losslessly | Offline `[63:7]` tag + `[6:5]` `4b` mask coalescing shrinks RAM `9.9×` (`588 -> 59 MB`) with `0` cycle drift |
| **Predication & `SM120` `TMA`** | `@!P0` lanes masked before bit-slicing; `UTMALDG` holds `0` per-lane addresses | Reads `128b` `CUtensorMap` from `URk..UR(k+3)` (`16` dtypes, box dims, strides) | Expands exact `128B` lines & `32B` sectors (`0.32%` TMA read sector APE across `83` launches) |
| **LSU Coalescer Replay Scope** | Issue-side stamps fixed $\mathrm{II}(I)$ on `lsu` pipe rather than $b_r$-cycle replay stall | Uncoalesced bursts ($b_r = 32$) serialize downstream on finite `MSHR`s + `32×` sector BW | Keeps `L1 Global LD Miss` APE at `0.19%` (`SM120`) and `6.09%` (`SM86` L4L) |
| **Sub-Warp `SMEM` Phases** | Splits lanes into `128B/cyc` phases: $P_{\mathrm{base}}=1$ (`.32`), $2$ (`.64`), $4$ (`.128`/`LDSM.M88.4`) | Same `32b` word broadcasts free; $W_{\mathrm{wf}} = \sum_{q=0}^{P_{\mathrm{base}}-1} \max_b N_{q,b}$, $\Delta_{\mathrm{wf}} = 2\text{c}/1\text{c}$ | Captures narrow `64B`/`32B` sub-tile conflicts & $\mathbb{F}_2$ XOR swizzles (`90.35% -> 2.18%` APE, `P50=P90=0.00%`) |
| **Residual `2.18%` & `SM86` Scope** | `SM120`: `2.18%` (`2.38%` all-launch); `SM86` raw conflict PMU `n/a` in NCU pass | `SM120` residual from async `TMA`/`LDGSTS` background SMEM fill vs. foreground `LDSM` | `SM86` validated via delivered wavefronts (`Shared LD 9.20%` mean / `0.00%` P50; `ST 2.31%` / `0.00%` P50) |

**Key Visual Takeaway:** Runtime `NVBit` address and `CUtensorMap` capture handles irregular gathers and `UTMALDG` (`0.32%` APE) at `9.9×` lower RAM, while hardware sub-warp phase splitting cuts `SM120` shared bank-conflict error `41.4×` (`90.35% -> 2.18%`).

**Verbal Stage Answer (`60–120s`):**
`CuTe` coordinate algebra on Page `23` explains why modern GPU tile strides generate diverse `4`-bit sector masks, not an input restriction on our simulator. Because SIMT warps never execute speculative wrong paths, `NVBit 1.8.1` captures the exact runtime `64`-bit byte addresses and active thread masks of data-dependent paged-KV gathers in `FlashInfer` (`439` launches) and dynamic MoE routing in `SOL-ExecBench`, pre-coalescing them offline to cut RAM `9.9`-fold with zero timing loss. Predicated-off lanes are masked out prior to bit-slicing, and for Blackwell `UTMALDG` instructions that carry zero thread addresses, our tracer decodes the `128`-bit `CUtensorMap` descriptor from uniform registers `URk..UR(k+3)` across all `16` data types (`0.32%` `TMA` read sector error across `83` launches). Uncoalesced $b_r = 32$ gathers pay their throughput penalty via finite `MSHR` saturation and `32`-times sector bandwidth serialization (`0.19%` `SM120` L1 miss APE).

Similarly, `GPUsim` never assumes shared-memory tiles are conflict-free. Every `LDS`, `STS`, or `LDSM` partitions active lanes into `128`-byte-per-cycle hardware phases ($P_{\mathrm{base}} = 1, 2, 4$ for `.32`, `.64`, and `.128` or `LDSM.M88.4`), coalescing identical `32`-bit broadcasts and summing per-phase max bank depth $W_{\mathrm{wf}}$ ($\Delta_{\mathrm{wf}} = 2\text{c}$ on `SM86`, `1c` on `SM120`, separating `29c` `LDS` from `20c` `LDSM`), which captures narrow `64B`/`32B` sub-tile conflicts and $\mathbb{F}_2$ XOR swizzles (`90.35%` down to `2.18%` APE, `P50 = P90 = 0.00%`).

The `2.18` percent residual on `SM120` reflects asynchronous `TMA`/`LDGSTS` background bank fills colliding with foreground `LDSM`, while `SM86` validates `SMEM` splitting via delivered wavefronts (`0.00%` median error).

---

## GPUsim Q9: Sector MSHRs, .EF, Write-Validate & HOTL Separation (`Pages 25–27, 39`)

**Committee Question:** Why do textbook CPU cache policies diverge by `44.5%–84.2%` against silicon `NCU`, why did Thesis Fig. 5.9 say `"HOTL-Guided"` if `HOTL` assumes pure LRU while hardware uses `.EF` and write-validate, and how do dynamic `L1`/`SMEM` carveout and `SYNCS.PHASECHK` DSE behave?

| Cache / Sync Mechanism | Hardware-Faithful Rule (`crates/sim-mem/`) | Error Reduction vs. Silicon `NCU` | Scope & Runtime Independence Audit |
| :--- | :--- | :--- | :--- |
| **`4-Bit` Sector `MSHR` Merge** | Per-sector pending bits + sibling hit-under-miss accounting | `L1 Global Hits`: `44.50% -> 1.50%` (`SM120`) / `6.85%` (`SM86` L4L); sibling miss `6.10% -> 0.19%` | Eliminates `128B` whole-line sibling over-fetch (`14.89% -> 6.82%/8.46%` L1->L2 tag filter) |
| **`.EF` Streaming + Same-SM `STG`** | `.EF`/`.CS` evict-first demotion + same-SM `STG -> LDG` residency | `Unified L1 Hit`: `60.72% -> 1.70%` (`SM120`) and `60.72% -> 6.07%` (`SM86` `512`-line write dir) | Prevents streaming tensor scans from flushing reused `.CA` tiles out of `128 KiB` L1 |
| **Jouppi L2 Write-Validate** | Allocates `128B`-line L2 tag + sets written `32B` valid/dirty (`0` RFO) + `8c` store coalescer | Write-stream probe `84.21% -> 0.00%` (`SM86`); L2 writes `57.87% -> 8.08%` (`SM120`) | Avoids phantom DRAM reads; `SM86` all-row L2 write stays `11.96%` from `<4`-sector CUDA runtime flushes |
| **Strict `HOTL` Separation** | `sim-mem` (policy-faithful NCU cache) $\perp$ `sim-locality` (pure-LRU `HOTL` MRC) | `0` parameter cross-talk; `0` per-workload tuning across all `625` workloads | `"HOTL-Guided"` in Thesis Fig. 5.9 meant offline human regime diagnosis (`<128 KB` vs. `>>128 KB`) |
| **Unified `128 KiB` Carveout** | Configured at `128 KiB` (`64 × 16`) ceiling rather than per-launch way shrinking | `SM120` `L1 Hit = 1.70%`, `L1 Miss = 0.19%` APE across `10,796` launches | SMEM-heavy kernels use `TMA`/`.EF` and knee at `4`–`16 KiB` (`<28 KiB` min carveout; §6.4.3 Future Work) |
| **`SYNCS.PHASECHK` & `MEMBAR`** | `mbarrier` stamps $\max(t_{\mathrm{arrive}}, \max t_{\mathrm{fill}})$; `MEMBAR.GL` flushes private L1s | Consumer warps wait until all `32B` `TMA` sectors arrive even under `800c` DSE DRAM | Prevents premature `TMA` wakeup; static trace spin count & async `TMA` SMEM bank-stealing noted candidly |

**Key Visual Takeaway:** Sector `MSHR`s, `.EF` insertion, and Jouppi write-validate cut silicon `NCU` cache errors from `44.5%–84.2%` to `0.00%–8.08%` with zero per-kernel tuning and complete runtime independence from `HOTL`.

**Verbal Stage Answer (`60–120s`):**
Textbook CPU cache assumptions fail dramatically against GPU silicon `Nsight Compute` counters for three concrete hardware reasons. Standard fetch-on-write (`RFO`) issues phantom DRAM sector reads on streaming GPU stores, whereas Jouppi write-validate allocates the L2 line tag for the `128`-byte block and marks only written `32`-byte sectors valid and dirty—cutting write-stream error from `84.21` to `0.00` percent and `SM120` L2 write error from `57.87` to `8.08` percent (`11.96%` on `SM86` from tiny CUDA runtime descriptor flushes). Likewise, `4`-bit sector `MSHR` merging eliminates sibling over-fetch (`44.50` to `1.50` percent on `SM120`), and `.EF` streaming demotion plus same-SM `STG` residency keeps streaming tensor scans from evicting hot `.CA` tiles (`60.72` to `1.70` percent).

In Thesis Figure `5.9`, `"HOTL-Guided"` referred strictly to our offline human architectural diagnosis when inspecting footprint curves (`<128 KiB` reuse vs. `>>128 KiB` streaming) during simulator design. At runtime, `sim-mem` (our policy-faithful set-associative timing cache validated against `NCU`) and `sim-locality` (our pure-LRU `HOTL` profiler measuring intrinsic demand working sets prior to `.EF` policy hints) execute completely independently with zero parameter cross-talk and zero per-workload tuning.

Fixing `L1TEX` at its `128 KiB` ceiling causes negligible drift (`1.70%` hit APE) because `SMEM`-heavy kernels bypass L1 via `TMA` or `.EF` and knee at `4` to `16 KiB` (`<28 KiB` minimum carveout), while `mbarrier` `tx_bytes` holds `SYNCS.PHASECHK` until every `32B` `TMA` sector arrives under slower DSE DRAM.

---

## GPUsim Q10: Theorem 5.5.1 Path-Maximum vs. HRD & Scale-Trees (`Pages 28–29, 31, 38`)

**Committee Question:** Why can't Maeda and Xu's 2D Hierarchical Reuse Distance tuple $(\mathrm{RD}_{32\mathrm{B}}, \mathrm{RD}_{128\mathrm{B}})$ reconstruct sectored GPU cache hits and misses—give an explicit counterexample—and why not attach an exact `Olken` tree or Ding-Zhong $\mathcal{O}(\log\log M)$ scale-tree online?

| Locality Model | State & Complexity | Behavior on Coupled `<A_0, B_0, C_0, A_2, A_0>` ($c=2$) | Full-Corpus Accuracy & Speed (`625` Workloads) |
| :--- | :--- | :--- | :--- |
| **Flat `32B` / `128B` RD** | Uncoupled `32B` (`4c` tags) or monolithic `128B` fetch-all | Ignores `128B` line-tag starvation (`-25.0 pp`) or `32B` sector validity (`-41.7 pp`) | `15.65`–`19.56 pp` MAE vs. software Exact Sectored LRU |
| **`HRD` 2D Tuple (`HPCA'17`)** | Final-touch marginals $(\mathrm{RD}_{32\mathrm{B}}(A_0), \mathrm{RD}_{128\mathrm{B}}(A))$ | $C_0$ evicts $A$; $A_2$ re-allocates $A(\texttt{0100}_2)$; final $A_0$ sees $\mathrm{RD}_{128\mathrm{B}}=0<2$ & $\mathrm{RD}_{32\mathrm{B}}=3<8 \implies$ **false HIT**! | Fails whenever a sibling sector re-allocates an evicted parent tag (`18.6×`–`24.8×` higher error) |
| **Theorem 5.5.1 (Exact)** | Coupled path-maximum $rd_{\mathrm{sec}}(\ell,s) = \max_{1 \le k \le p} rd_{\mathrm{line}}(\ell, \tau_k)$ | Retains intermediate tag eviction $\max(2, 0) = 2 \ge c \implies$ **exact MISS**! | Exact iff condition for sectored LRU stack inclusion (`0.00 pp` oracle reference) |
| **Exact `Olken` + Seg-Tree** | $\mathcal{O}(\log M)$ AVL/Fenwick tree + range-max over $\tau_1..\tau_p$ | Exact path-maximum, but `1`–`32` pointer updates/warp thrash host CPU L1D | Slows `552.6 KIPS` engine by **`10×`–`20×`** (`+1.5`–`3.1 h` across `23,950` launches) |
| **Ding-Zhong vs. Sectored `HOTL`** | Scale-tree $\mathcal{O}(\log\log M)$ still lacks path-max; ours uses `20 B/line` (`5` ints) | Flat hash lookup + `5` integer comparisons tracks $rt_{\max,0..3}$ in $\mathcal{O}(1)$ | **`+1.6%`–`2.1%` overhead** (`~11 s` 1T / `<2 s` 12T) at **`0.41`–`0.44 pp`** L1 sector MAE! |

**Key Visual Takeaway:** Sibling sector touches reset instantaneous $\mathrm{RD}_{128\mathrm{B}} \to 0$ after a parent tag eviction, breaking 2D `HRD`; Theorem 5.5.1's path-maximum $\max_k rd_{\mathrm{line}}$ captures intermediate evictions and maps to $\mathcal{O}(1)$ `20 B/line` `HOTL` at `<2.1%` overhead.

**Verbal Stage Answer (`60–120s`):**
A concrete five-access counterexample shows why Maeda and Xu's 2D `HRD` tuple $(\mathrm{RD}_{32\mathrm{B}}, \mathrm{RD}_{128\mathrm{B}})$ cannot reconstruct sectored GPU hits even with an arbitrary lookup table. Take a `2`-line (`256`-byte, `8`-sector) cache on the trace $\langle A_0, B_0, C_0, A_2, A_0 \rangle$. Loading $A_0$, $B_0$, and $C_0$ touches three distinct `128`-byte lines, so $C_0$ evicts line $A$'s parent tag ($rd_{\mathrm{line}}(A) = 2 \ge 2$) and clears sector $A_0$'s valid bit. Next, sibling sector $A_2$ misses and re-allocates parent tag $A$ at the MRU position with valid mask $\texttt{0100}_2$, leaving $A_0$ invalid. When the final $A_0$ arrives, `HRD` observes $\mathrm{RD}_{128\mathrm{B}}(A) = 0 < 2$—because $A_2$ just brought tag $A$ to MRU—and $\mathrm{RD}_{32\mathrm{B}}(A_0) = 3 < 8$ sectors. Both marginal coordinates report a hit, yet hardware misses!

Theorem `5.5.1` proves that a previously valid sector $s$ survives at capacity $c$ if and only if parent tag $\ell$ survived *every* intermediate touch $\tau_1, \dots, \tau_p$ to $\ell$, yielding the exact path-maximum law $rd_{\mathrm{sec}}(\ell, s) = \max_{1 \le k \le p} rd_{\mathrm{line}}(\ell, \tau_k) = \max(2, 0) = 2 \ge 2$.

Attaching an exact `Olken` tree or even a Ding-Zhong $\mathcal{O}(\log\log M)$ approximate scale-tree fails online because Theorem `5.5.1` requires an augmented range-maximum query across intermediate parent touches, thrashing host CPU caches against a `552.6 KIPS` engine (`10×`–`20×` slowdown, `+1.5`–`3.1` hours), whereas our `5`-integer hash table (`20 B/line`) adds just `1.6` to `2.1` percent (`<2` seconds on `12` threads) at `0.41`–`0.44 pp` MAE.

---

## GPUsim Q11: Theorem 5.5.2 Lane-Order Bound, Sub-4 KiB Bow & L2 Scope (`Pages 28, 31, 35, 38`)

**Committee Question:** Theorem 5.5.2 bounds intra-warp lane serialization drift by $b_r - 1 \le 31$ lines (`3.875 KiB`), which exceeds small sweep capacities (`128 B–4 KiB`) and coincides with a `1.5–2.5 pp` bow on Page 35; also, how do you validate Page 35 without `SM120`'s `88.6%` flat tail diluting MAE or L1 filtering invalidating L2 sizing?

| Audit Question | Mathematical / Physical Mechanism | Quantitative Empirical Result | Validation Hygiene Enforced |
| :--- | :--- | :--- | :--- |
| **Theorem 5.5.2 at Physical L1** | Intra-warp permutation $\sigma \in S_{b_r}$ shifts $rd_{\mathrm{sec}}$ by $\le b_r - 1 \le 31$ lines | Randomized-$\sigma$ mean spread: **`0.30 pp` (`SM86`) & `0.40 pp` (`SM120`)** | At `32`–`128 KiB` ($c \in [256, 1024]$), `31` lines is `<3%`–`12%`, setting our `0.41`–`0.44 pp` floor |
| **Sub-`4 KiB` Bow (`256B`–`2KiB`)** | For $c \in [1, 16]$ lines, a gather warp ($b_r \to 32$) spans $100\%$–$3{,}100\%$ of $c$ | Max $\sigma$ spread `2.52`/`3.07 pp`; visible `1.5`–`2.5 pp` bow on Page 35 | $(b_r-1)$ straddles $c$ and burst $\Delta V_k$ discretizes coarsely vs. small $vt_L(c)$; `<0.1 pp` above `4 KiB` |
| **Warp-Tick (`t + 1`) Ablation** | Advancing time by `1` per warp ignores $b_r \in [1, 32]$ line volume variance | `t + 1` sector MAE: `16.72 pp` (`SM86`) & `18.17 pp` (`SM120`) | Coalesced volume clock $V_t = \sum b_r$ cuts 12-size sector MAE **`38.0×` (`0.44 pp`) & `44.3×` (`0.41 pp`)** |
| **Zero Flat-Tail Dilution** | Pages 35 & 38 compare `100%` against **Software `Exact Sectored LRU`** (`pp` MAE, `0` NCU) | `21`-size MAE `0.34`/`0.42 pp` vs. stricter **`12`-size L1 grid (`128B`–`256KiB`): `0.44`/`0.41 pp`** | `SM120`'s `88.6%` floor is genuine `TMA`/`SMEM` cold streaming; headline tables report `12`-size L1 grid! |
| **L1-Filtered L2 Scope** | `128 B`–`256 KiB` sizes per-SM L1 directly; `512 KiB`–`128 MiB` gives unfiltered/streaming envelope | On `SM120`, `.EF` streams `88.6%` of L1 accesses straight through to L2 | Standalone pass flags missing global order; exact L1-filtered multi-SM L2 uses `sim-mem` (`6.82%` hit APE) |

**Key Visual Takeaway:** Theorem 5.5.2 explains both physical L1 insensitivity (`0.30–0.40 pp` mean spread) and the sub-`4 KiB` gather bow (`1.5–2.5 pp`), while our stricter 12-size L1 grid (`0.44 / 0.41 pp` vs. software Exact LRU) prevents flat-tail dilution.

**Verbal Stage Answer (`60–120s`):**
Theorem `5.5.2` explains both why physical GPU L1 caches are insensitive to intra-warp lane ordering and why a localized `1.5` to `2.5` percentage-point bow appears below `4` kilobytes on Page `35`. Because permuting intra-warp coalescer order $\sigma \in S_{b_r}$ perturbs coupled reuse distance by at most $b_r - 1 \le 31$ lines (`3.875 KiB`), physical `L1TEX` sizes (`32` to `128 KiB`, `256` to `1,024` lines) experience only `0.30` (`SM86`) to `0.40` (`SM120`) percentage points of mean randomized-$\sigma$ spread—which also sets the physical floor under our coalesced volume-clock `HOTL` accuracy (`0.44` and `0.41 pp`, a `38`- to `44`-fold error reduction over unit warp-tick `t + 1` at `16.72` and `18.17 pp`). Between `256` bytes and `2` kilobytes ($c = 2..16$ lines), however, an uncoalesced `32`-line gather exceeds the entire cache, straddling $c$ (`2.52`–`3.07 pp` max spread) and discretizing burst steps $\Delta V_k$ against small $vt_L(c)$ before vanishing above `4` kilobytes.

Ground truth on Pages `35` and `38` is `100` percent software `Exact Sectored LRU` (`pp` MAE), never hardware `NCU`. On `SM120`, the flat `88.6` percent plateau above `16 KiB` reflects `TMA` and `CUTLASS` kernels holding temporal reuse in `SMEM` and registers; to avoid diluting error across `13` flat points (`0.34 / 0.42 pp` over `21` sizes), all headline tables report the stricter `12`-size L1 grid (`128 B`–`256 KiB`: `0.44 / 0.41 pp`).

Capacities `128 B`–`256 KiB` size per-SM L1 directly, while `512 KiB`–`128 MiB` bounds unfiltered or `.EF`-streamed tile footprints; exact L1-filtered cross-SM L2 miss rates come from `GPUsim`'s timestamp-ordered multi-SM L2 engine.

---

## GPUsim Q12: Non-Stationarity, max-HOTL Gap & 20 B/Line State (`Pages 29–30, 32`)

**Committee Question:** Doesn't trace-averaged `HOTL` suffer Jensen's inequality smearing on multi-phase fused kernels, repeated-hit inflation when thresholding $rt_{\max,s} \ge vt_L(c)$, and power-of-2 stride thrashing under Smith's binomial projection—and what happens when $C \ge m$ or working sets reach `128 MiB`?

| Approximation / Edge Case | Mathematical Formulation & Counterexample | Why Real GPU Kernels Stay Accurate | Empirical Error / Exact Guarantee |
| :--- | :--- | :--- | :--- |
| **Multi-Phase Jensen Gap** | `HOTL` averages window footprint $fp(w)$ over 1 launch (`Eq. 5.6`), never pooling launches | Per-launch histogram reset eliminates cross-kernel phase mixing | **`0.44 pp` (`SM86`) & `0.41 pp` (`SM120`)** sector MAE across `23,950` launches (incl. `82` fused `SOL L2` graphs) |
| **`max` vs. `HOTL` Threshold** | Approximates $\max_k rd_{\mathrm{line}} \ge c$ via $rt_{\max,s} = \max_k \Delta V_k \ge vt_L(c)$ | Counterexample ($c=2$): $\langle A_0, B_0^{100}, A_2, A_0 \rangle$ inflates $\Delta V_1 = 100 \gg vt_L(2)$ though $rd_{\mathrm{line}}(A)=1<2$ | Round-robin SPMD warps interleave tile sweeps rather than stalling 31 warps to self-hit 1 line 100 times |
| **Smith $A=16$ Set Mapping** | Parameter-free binomial/Poisson projection from fully associative stack to `16`-way L1 | Tracks swizzled/hashed tiles closely; under-predicts pathological power-of-2 single-set thrashing | Timing cache (`sim-mem`) uses exact `[12:7]` bit-sliced set indexing (`64` sets), never Smith's projection |
| **Conservation at $C \ge m$** | Exact finite-trace identity $N = m + \sum_d h(d)$ (`Eq. 5.8`, Theorem 5.5.3) | When $C \ge m$, $fp(n) = m \le C \implies vt(C) = \infty$ and $\sum_{k > vt(C)} N(k) = 0$ | **`0` conservation violations** across `625` workloads; reduces identically to cold-miss floor $\mathrm{MR}(C) = m / N$ |
| **`20 B/Line` State Scope** | $[v_{\mathrm{prev}}(l) \mid rt_{\max,0..3}]$ = `5 × 4B` integers per unique `128B` line | `128 MiB` working set ($10^6$ lines) takes **`20 MB` host RAM** (cleared per launch; `59.4 MiB` total RSS) | Demand locality profiler only; `MEMBAR.GL` invalidations and dirty writebacks execute in `sim-mem` |

**Key Visual Takeaway:** Per-launch `HOTL` bounds multi-phase and `max`-threshold approximations to `0.41–0.44 pp` MAE across `23,950` launches, obeys exact cold-miss conservation $\mathrm{MR}(C)=m/N$ for $C \ge m$, and uses just `20 MB` per `128 MiB` tensor.

**Verbal Stage Answer (`60–120s`):**
We strictly separate exact theorems from analytical approximations. Both averaging $fp(w)$ over a kernel launch (via Jensen's inequality on multi-phase kernels) and thresholding $rt_{\max,s} = \max_k \Delta V_k$ against $vt_L(c) = fp_L^{-1}(c)$ are analytical approximations. For example, on a `2`-line cache, touching $A_0$, executing `100` consecutive self-hits to $B_0$, then touching $A_2$ and $A_0$ inflates $\Delta V_1 = 100 \gg vt_L(2)$ and predicts a false miss even though $rd_{\mathrm{line}}(A) = 1 < 2$ survives in Way `1`. Across real GPU workloads, however, SPMD warps sweep tiles in interleaved round-robin order rather than stalling `31` warps to hit one line `100` times in isolation, and resetting `HOTL` histograms on every kernel launch eliminates cross-kernel phase smearing—yielding `0.44` (`SM86`) and `0.41` (`SM120`) percentage-point end-to-end MAE across all `23,950` launches, including `82` multi-stage fused `SOL-ExecBench L2` operator graphs.

Similarly, Smith's `16`-way binomial/Poisson mapping assumes uniform set hashing; on unswizzled power-of-`2` strides that hammer a single set, our cycle-level timing cache (`sim-mem`) uses exact `[12:7]` bit-sliced set indexing rather than Smith's projection. For large sweep capacities $C \ge m$, every finite trace obeys exact conservation $N = m + \sum_d h(d)$ (`0` violations across `625` workloads): $vt(C)$ saturates to $\infty$, interior misses vanish, and $\mathrm{MR}(C)$ reduces identically to the exact cold-miss ratio $m / N$.

Memory cost is `20` bytes per unique `128B` line—just `20` megabytes for a `128 MiB` tensor ($10^6$ lines, cleared per launch inside `59.4 MiB` RSS)—profiling demand locality while `MEMBAR.GL` invalidations and dirty writebacks live in `sim-mem`.

---

## GPUsim Q13: Worked 6-Bundle Trace Permutations & Inversion Math (`Pages 33–34`)

**Committee Question:** On the `c = 2` worked trace (`11/12 = 91.7%` misses), what happens if the coalescer reverses intra-bundle order at `r = 3` vs. `r = 2` or replaces `r = 4` with two self-hits on line `C`, where does the `0.36`-miss gap between `91.7%` (cut) and `88.7%` (interpolated) come from, and why invert $fp_L(w) = c$ instead of $fp_S(w) = 4c$?

| Worked Trace Stress Test | Cache Way / Histogram Evolution ($c = 2$ Lines) | Exact Hardware Outcome | Model Outcome & Theoretical Insight |
| :--- | :--- | :--- | :--- |
| **Reverse `r = 3` (`<A_0, C_{0,1,2}>`)** | Enters `r=3` with `[MRU: A(1110), LRU: B(1000)]`; $A_0$ (`v=4`) hits MRU, $C$ (`v=5`) evicts $B$ | **`11/12` (`91.7%`) misses** (`1` hit on `r=3: A_0`) | **Invariant:** `r=4` `<B_0, D_0>` still evicts `[MRU: C, LRU: A]`, leaving `r=5,6` misses unchanged |
| **Reverse `r = 2` (`<A_1, B_0>`)** | $A_1$ (`v=2`) then $B_0$ (`v=3`) reverses order to `[MRU: B(1000), LRU: A(1110)]` | **`12/12` (`100%`) misses** ($C_{0,1,2}$ at `v=4` evicts LRU $A$ before $A_0$!) | Concrete Theorem 5.5.2 boundary when $b_r = c = 2$: a $\pm 1$ intra-bundle shift crosses cutoff $c=2$ |
| **Self-Hit `r = 4` (`<C_3, C_0>`)** | Two touches to $C$ (`v=6,7`) keep `[MRU: C(1111), LRU: A(1110)]`; $A$ never evicted | **HIT** on `r=6: A_0` ($A_0$ valid in LRU Way 1) | Two $rt=0$ self-reuses flatten $fp_L(w)$, raising $vt_L(2) = 3.45 > rt_{\max,0} = 2 \implies$ **still predicts HIT**! |
| **`91.7%` Cut vs. `88.7%` Interp** | `8` cold ($m_S=8$) + `4` re-touches (`1` at $rt_{\max}=1$, `2` at $rt_{\max}=2$, `1` at $>2$) | `11/12 = 91.7%` matched by integer cut $k \ge 2$ (`0.0 pp`) | Short trace ($n_L=9$): $fp_L(2)=1.875, fp_L(3)=2.571 \implies vt_L(2)=2.18$ ($\alpha=0.18$), crediting $0.36$ hit (`10.64/12 = 88.7%`) |
| **Why $fp_L(w)=c$ vs. $fp_S(w)=4c$** | Cache has **$c=2$ parent `128B`-line tags**, *not* $4c=8$ independent per-sector tags (`32B` sectors) | Sparse `A_0, B_0, C_0` evicts after `2` sectors (`64B`), not `8` (`256B`) | Solving $fp_S(w)=4c=8$ assumes `8` independent tags, reproducing **Flat `32B` RD's `-25.0 pp` failure (`66.7%`)**! |

**Key Visual Takeaway:** Reversing `r=2` demonstrates Theorem 5.5.2's exact $\pm 1$ boundary flip (`11/12 -> 12/12`), fractional overshoot $\alpha=0.18$ on $n_L=9$ explains `10.64/12 = 88.7%`, and tag-driven eviction mandates inverting $fp_L(w)=c$ rather than $fp_S(w)=4c$.

**Verbal Stage Answer (`60–120s`):**
Tracing the `2`-way sectored cache through those three perturbations illustrates our theory cleanly. Entering bundle `r = 3`, the cache holds `A(1110)` at MRU and `B(1000)` at LRU; reversing `r = 3` to $\langle A_0, C_{0,1,2} \rangle$ still hits `A` first and evicts `B` second, leaving `11/12` (`91.7%`) misses invariant. Reversing `r = 2` to $\langle A_1, B_0 \rangle$, however, leaves `B` at MRU and `A` at LRU, so $C_{0,1,2}$ at `r = 3` evicts `A` right before $A_0$ arrives—flipping hardware misses from `11/12` to `12/12` and demonstrating Theorem `5.5.2` when $b_r = c = 2$. If `r = 4` instead executes two repeated touches on line `C` (`C_3, C_0`), `A` stays alive in LRU so `r = 6` ($A_0$) hits; although $rt_{\max,0} = 2$, those two $rt = 0$ self-reuses flatten $fp_L(w)$ and push $vt_L(2)$ up to `3.45 > 2`, so $rt_{\max,0} < vt_L(2)$ still predicts a hit.

For the `0.36`-miss difference on Page `34`, `8` cold touches plus `3` misses out of `4` re-touches give `11/12 = 91.7%` under integer cut $k \ge 2$. Because toy trace length $n_L = 9$ yields $fp_L(2) = 1.875$ and $fp_L(3) = 2.571$, linear inversion gives $vt_L(2) = 2.18$ ($\alpha = 0.18$), crediting $0.18 \times N_S(2) = 0.36$ of a hit (`10.64/12 = 88.7%`), a finite-window bias ($1/n_L \to 0$) that shrinks below `0.2 pp` on real kernels ($n_L \sim 10^4\text{–}10^7$).

Finally, we must invert $fp_L(w) = c$ rather than $fp_S(w) = 4c$ because eviction is governed by $c = 2$ `128B`-line tags; solving $fp_S(w) = 8$ assumes `8` independent sector tags and reproduces Flat `32B` RD's `-25.0 pp` failure (`66.7%`).

---

## GPUsim Q14: Zero Calibration Leakage & Wave-Tail Formula (`Pages 36, 42`)

**Committee Question:** Your calibration table uses `42` `clock64()` microbenchmarks while your `625`-workload corpus includes `154` `Microbenchmarks` (`24.6%` of the suite): did calibration leak into evaluation, does removing all `154` microbenchmarks worsen `<10%` IPC accuracy, and is $\Delta C_{\mathrm{wave}}(G)$ empirical curve-fitting?

| Suite / Formula Component | Exact Role & Inputs | Parameter Hygiene | Measured Accuracy Impact |
| :--- | :--- | :--- | :--- |
| **`42` `clock64()` Probes** | Standalone scalar assembly pointer-chase & latency loops (§5.6.1) | Reads `ALU=2/4c`, `L1=32/33c`, `SMEM=20/29c`, `L2=160/210c`, `DRAM=466/550c` once per GPU | Frozen globally across all `625` workloads (`0` per-workload flags or fitted weights) |
| **`154` `SimBench` Kernels** | Evaluation stress suite (`86` `SM86` + `68` `SM120` = `24.6%` of `625`) | `1`-CTA atomic storms, dual-issue port hazards, MSHR thrashing (`<2,000c`) | **Hardest stress cohort:** `14.24%` Elapsed IPC APE (`SM86` `67/98` locked) & `15.69%` Active IPC (`SM120`)! |
| **`471` Real Operators/Apps** | Corpus *excluding* all `154` microbenchmarks (`SOL`, `FlashInfer`, `FP8/FP4`, `Rodinia`, `PolyBench`, `DL`) | Zero overlap with calibration or `SimBench` stress loops | **Lowers error:** `SOL L1/L2 = 9.66%`, `FP8/FP4 = 8.34%` (`SM120`), `DL & Attention = 7.47%` (`SM86`)! |
| **Wave-Tail $\Delta C_{\mathrm{wave}}(G)$** | $\lfloor (N_{\mathrm{SMSP}} - 1 + \lfloor \log_2 \max(G,1) \rfloor^2) / N_{\mathrm{SMSP}} \rfloor$ (`Eq. 5.9`) | Uses *only* launch grid size $G$ & $N_{\mathrm{SMSP}} = 4$ (`0` NCU inputs, `0` per-kernel weights) | Models GigaThread GPC/TPC tree dispatch/drain skew; cuts `SM120` *Elapsed* IPC APE `13.60% -> 9.94%` |
| **`Active IPC` Independence** | Per-SM active execution cycles exclude grid launch/drain tail skew | Does *not* invoke $\Delta C_{\mathrm{wave}}(G)$ (`Eq. 5.9`) at all | `SM120` `Active IPC` APE is **`9.36%`** (`10,796` matched) / **`9.45%`** (`11,558` all)—core stands alone! |

**Key Visual Takeaway:** Removing all `154` `SimBench` stress kernels (`14.2%–15.7%` APE) actually *improves* accuracy on the `471` real workloads (`7.5%–9.7%` APE), and `Active IPC` (`9.36%`) achieves `<10%` error without $\Delta C_{\mathrm{wave}}(G)$.

**Verbal Stage Answer (`60–120s`):**
There is zero calibration-to-evaluation leakage, and removing all `154` microbenchmarks actually *lowers* our corpus error. The `42` calibration probes in Section `5.6.1` are standalone scalar `clock64()` assembly loops—dependent pointer chases and single-instruction throughput loops—executed once per GPU to read hardware constants (`2`/`4c` ALU, `32`/`33c` L1, `20`/`29c` SMEM, `160`/`210c` L2 floor, and `466`/`550c` DRAM) that are then frozen globally with zero per-kernel flags.

The `154` `SimBench` workloads (`86` on `SM86`, `68` on `SM120`) are adversarial evaluation stress tests—`1`-CTA uncoalesced atomic storms, dual-issue port hazards, and sub-`2,000`-cycle MSHR thrashing loops where any single unmodeled sub-core effect is amplified `100` percent with zero multi-wave averaging. Consequently, `SimBench` is our highest-error cohort at `14.24` percent Elapsed IPC APE on `SM86` (`67` clock-locked of `86` total, `98` launches) and `15.69` percent Active IPC APE on `SM120`. Excluding all `154` microbenchmarks and evaluating strictly on the `471` real AI and HPC workloads improves accuracy (`SOL L1/L2 = 9.66%`, `FP8/FP4 = 8.34%` on `SM120`; `DL & Attention = 7.47%` on `SM86`).

In Equation `5.9`, $\Delta C_{\mathrm{wave}}(G)$ uses zero `NCU` inputs and zero per-kernel fitted weights—only grid size $G$ and $N_{\mathrm{SMSP}} = 4$—to capture hierarchical GigaThread GPC/TPC tree drain skew (`13.60% -> 9.94%` Elapsed IPC), while `SM120` `Active IPC` (`9.36%`) does not depend on $\Delta C_{\mathrm{wave}}(G)$ at all.

---

## GPUsim Q15: NVBit Amortization (`n_break=1`) & 21.3× Speedup Split (`Pages 15, 37`)

**Committee Question:** Once you include `NVBit` trace extraction time and disk storage across `23,950` launches, what is the honest break-even sweep count $n_{\mathrm{break}}$ against `NCU` and `Accel-Sim`/`MICRO'25`, how much of `21.3×` is Rust + pre-coalescing vs. algorithmic stall-jumping, and why benchmark `MICRO'25` on `3` kernels?

| Amortization / Speedup Factor | Measured Time / Memory / Ratio | Comparison Baseline | Honest Scope & Break-Even Conclusion |
| :--- | :--- | :--- | :--- |
| **One-Time `NVBit` Capture** | `~3.8 h` (`SM86`) + `~4.5 h` (`SM120`) = `~8.3 h` across `23,950` launches | Streaming 32-lane pre-coalescing + zstd shrinks trace `9.9×` (`588 -> 59 MB` RSS) | Already **`2×` faster than 1 multi-pass `NCU` run (`17.0 h`)** even at $n = 1$! |
| **Break-Even Count $n_{\mathrm{break}}$** | Vs. `cudaEvent` runtime only: $\infty$; vs. multi-pass `NCU` (`17.0 h`): **`n_break = 1`** | Vs. **`Accel-Sim` / `MICRO'25`**: both consume the *same* 1-time `NVBit` trace $\implies$ **`n_break = 1`** | For unbuilt pre-RTL GPU DSE, `NCU` cannot run at all; `1` trace amortizes $K=10$–$100$ sweeps (`102 s`/sweep on 12T) |
| **Factor 1: Stall-Jumping** | Skips `78.5%` (`SM86`) to `80.7%` (`SM120`) zero-issue SM cycles (`Proposition 1`) | Outer-step reduction: `3.6×` (`BF16 GEMM`), `6.1×` (`RMSNorm`), `7.0×` (`SiLU`) | **`4.7×`–`5.2×` (`~4.8×`) pure algorithmic step reduction** across the `625`-workload corpus |
| **Factor 2: $\mathcal{O}(1)$ Rust + SoA** | Replaces `76` C++ latch-array shifts/SM/clk & runtime 32-lane sorting (`533`–`641 MiB`) | Closed-form $\mathcal{O}(1)$ timestamps + pre-coalesced `(tag, 4b mask)` in `59.4 MiB` RSS | **`~4.0×`–`4.5×` (`~4.4×`) per-step systems speedup**; multiplicative total $4.8\times \cdot 4.4\times \approx \mathbf{21.3\times}$ |
| **3-Kernel vs. 625-Corpus KIPS** | Head-to-head `552.6 KIPS` (`21.3×` vs. `MICRO'25` `25.9`, `10.2×` vs. `Accel-Sim` `54.3`) | `Accel-Sim` lacks `23b` SASS/Blackwell; `MICRO'25` lacks `SM120` `UTMALDG` & needs multi-GB traces | Full `GPUsim` 1-thread speed reported across **all `625` workloads**: **`315.2 KIPS` (`SM86`) & `555.5 KIPS` (`SM120`)** (`9.3 min` 1T / `102 s` 12T) |

**Key Visual Takeaway:** One-time `NVBit` capture (`~8.3 h`, `9.9×` compressed) breaks even on Pass 1 ($n_{\mathrm{break}}=1$) against both `17.0 h` `NCU` and `MICRO'25`, while `21.3×` splits cleanly into `~4.8×` algorithmic stall-jumping $\times$ `~4.4×` $\mathcal{O}(1)$ timestamp/trace design.

**Verbal Stage Answer (`60–120s`):**
Accounting for upfront `NVBit 1.8.1` instrumentation in full, one-time trace capture with streaming `32`-lane coalescing and `zstd` chunking takes `3.8` hours on `SM86` and `4.5` hours on `SM120` (`8.3` hours total across `23,950` launches) while compressing trace footprint `9.9`-fold from `588` to `59` megabytes peak RSS. If an engineer only wants wall-clock kernel duration on an existing GPU once, native `cudaEvent` timers take seconds ($n_{\mathrm{break}} = \infty$). Whenever you need full architectural counters or `21`-size `MRC`s, however, `8.3` hours of capture plus `9.3` minutes of single-thread replay (`102` seconds on `12` threads) is already twice as fast as `17.0` hours of multi-pass `Nsight Compute` on Pass `1` ($n_{\mathrm{break}} = 1$). Against `Accel-Sim` and `MICRO'25`, both simulators consume the exact same `NVBit` trace so $n_{\mathrm{break}} = 1$, and for unbuilt pre-RTL DSE `NCU` cannot run at all while `100` sweeps take under three hours on `12` threads.

Our `21.3`-times speedup decomposes multiplicatively into two measured factors: skipping `78.5` to `80.7` percent zero-issue SM clocks yields a `4.7`-to-`5.2`-times (`~4.8×`) algorithmic step reduction (`3.6×` on `GEMM` to `7.0×` on `SiLU`), while replacing `76` C++ pipeline-latch shifts per SM and dynamic `32`-lane sorting (`533`–`641 MiB` RSS) with $\mathcal{O}(1)$ Rust timestamps and pre-coalesced records (`59.4 MiB` RSS) delivers `~4.4×` per-step efficiency ($4.8 \times 4.4 \approx 21.3\times$).

Because `Accel-Sim` lacks `23`-bit SASS scoreboards and `MICRO'25` lacks `SM120` `UTMALDG` while requiring multi-gigabyte uncompressed traces, we ran `GEMM`, `RMSNorm`, and `SiLU` head-to-head (`552.6 KIPS`) and reported `GPUsim` across all `625` workloads (`315.2` and `555.5 KIPS`).

---

## GPUsim Q16: Forensic NCU Cache Audit, L4L Scope & DRAM Boundary (`Page 40`)

**Committee Question:** Are `SM120`'s `0.00%` medians and `0.19%` L1 miss APE diluted by zero-hit streaming launches, what are your observer crosswalk rules and `SM86` `Like-for-Like` (`L4L`) vs. unfiltered numbers, where did `762` `SM120` launches go, and why are `DRAM` counters scoped out of `<10%`?

| Forensic Audit Item | Exact Cohort & Hardware Counter Scope | Measured Silicon `NCU` Accuracy | Candid Root-Cause & Presentation Hygiene |
| :--- | :--- | :--- | :--- |
| **`SM120` Nonzero-Hit L1** | `73.9%` (`7,676/10,382`) `SM120` LD launches have `0` silicon L1 hits (`TMA`/`.EF` $\implies 0.19\%$ miss APE) | **Nonzero-hit only:** `L1 Global LD Hits = 1.50%` APE (`P50=0.00%`, $r=0.987$, $n=2{,}714$) | `Unified L1 Hit Rate = 1.70%` APE ($r=0.997$, $n=4{,}758$ nonzero-hit)—zero streaming dilution artifact! |
| **`SM120` L2 APE vs. WMAPE** | `L2 Read Hits`: `6.82%` per-launch Mean APE (`P50=0.00%`, $r=0.795$); `Total L2 Lookup = 8.08%` | Sector-volume-weighted `WMAPE = 17.01%` on `L2 Read Hits` | Driven by a handful of large-tensor launches sitting right on `GB202`'s `96 MiB` capacity/NUMA cliff |
| **Observer Crosswalks** | `NCU` `l1tex__t_sectors_*` / `lts__t_sectors_*` count hardware lookup/fill semantics | Calibrated once via standalone `clock64()`/PMU probes (`SM120` `.EF` + `<=16`-sec store rule; `SM86` form hits) | Frozen in `config_counters.rs` with `0` per-workload flags across all `625` workloads |
| **`SM86` `L4L` vs. All-`286`** | `L4L` excludes non-LSU descriptor metadata: `Unified L1 6.07%`, `LD Miss 6.09%`, `LD Hit 6.85%` | Unfiltered all-`286`: `LD Miss = 12.37%`, `Elapsed IPC = 11.88%` (`9.20%` on $n=181$ locked); `L2 Lookup = 3.60%` ($115/286$) | `70` early `SM86` captures (`356 -> 286`) retired pre-evaluation due to non-deterministic CUDA Graph / `cuBLASLt` pointers |
| **`762` `SM120` Launch Delta** | `10,796 / 11,558` (`93.4%`) deterministic 1-to-1 NCU-matched launch cohort | `Active IPC` APE: **`9.36%`** (`10,796` matched) vs. **`9.45%`** (`11,558` all launches) | Excludes `762` tiny runtime setup launches with multi-pass NCU replay count mismatches |
| **Scoped-Out `DRAM` & Axes** | `<=9.94%` covers the **12 modeled L1/L2/SMEM/IPC counters**; `dram__sectors_*` is `24.1%` (`SM86`) / `49.3%` (`SM120`) | Scoped out in §5.6.2 & Backup `B40` alongside `smsp__warps_issue_stalled_*` | Silicon DRAM includes MMU page walks, ECC/refresh & cross-launch L2 writebacks; Page 40 separates `NCU %` from `HOTL pp` |

**Key Visual Takeaway:** Even restricted strictly to nonzero-hit `SM120` launches, `L1` hit error is `1.50%–1.70%` ($r \ge 0.987$); all `SM86` `L4L` vs. unfiltered (`12.37%`) cohorts, `96 MiB` L2 `WMAPE` (`17.01%`), and scoped-out `DRAM` metadata counters (`24.1%`/`49.3%`) are audited transparently.

**Verbal Stage Answer (`60–120s`):**
Across `SM120`'s `10,796` deterministically `NCU`-matched launches (`93.4%` of `11,558`, excluding `762` tiny runtime setup launches with multi-pass replay mismatches where `Active IPC` is `9.36%` versus `9.45%` across all `11,558`), `73.9` percent of global-load launches are `TMA` or `.EF` streaming kernels with exact `0` L1 hits in silicon, which naturally drives `0.19` percent L1 miss `APE`. When we restrict strictly to nonzero-hit launches, `L1 Global LD Hits` still achieves `1.50` percent Mean `APE` (`P50 = 0.00%`, $r = 0.987$ across `2,714` launches) and `Unified L1 Hit Rate` achieves `1.70` percent ($r = 0.997$ across `4,758` launches). At L2, `SM120` `L2 Read Hits` posts `6.82` percent per-launch Mean `APE` (`17.01%` sector-weighted `WMAPE` from massive-tensor launches sitting right on the `96 MiB` eviction cliff).

Because NVIDIA `l1tex` and `lts` PMUs record architecture-specific lookup/fill events rather than textbook tag hits, we calibrated fixed observer crosswalks once via standalone microbenchmarks (`config_counters.rs`) with zero per-kernel flags. On `SM86` (`286` deterministic workloads after retiring `70` early CUDA-Graph/`cuBLASLt` captures), `Like-for-Like` (`L4L`) L1 accuracy is `6.07` to `6.85` percent, versus `12.37` percent unfiltered across all `286` due to non-LSU runtime descriptor traffic (`3.60%` L2 lookup on `115/286` client-identifiable workloads).

Our `<= 9.94%` claim applies strictly to the `12` modeled core/L1/L2/SMEM counters; `dram__sectors_*` (`24.1%` / `49.3%`) includes MMU page-table walks, ECC/refresh, and cross-launch dirty L2 writebacks invisible to user-space SASS, and Page `40` visually segregates `NCU % APE` from `HOTL pp MAE` (interleaved on one compact chart in Thesis Fig. `5.12`).

---

## GPUsim Q17: Dual-Issue Bend, Clock-Lock Scope & Async Overlap (`Pages 41–43`)

**Committee Question:** Why does `SM120` `Active IPC` systematically bend below $y = x$ above `1.0 IPC` (`~1.36` simulated vs. `~2.16` silicon), why did `105` `SM86` workloads run unlocked (`16.50%` error vs. `9.20%` locked), and why do flagship `FlashInfer` (`14.06%`) and `CUTLASS` (`16.37%`) kernels show higher error than `SOL L1/L2` (`9.66%`)?

| Regime / Cohort | Observed Error / Scatter Signal | Physical Microarchitectural Root Cause | Mitigation & Scope Disclosure |
| :--- | :--- | :--- | :--- |
| **High-IPC Bend (`>1.0 IPC`)** | Above `1.0` `Active IPC`, `GPUsim` caps near `~1.36` vs. `~2.16` silicon (`~37%` under-prediction) | Silicon `SMSP`s **dual-issue** 2 disjoint ops/warp/clk (`HMMA`/`FFMA` + `IADD3`/`LDS`/branch); `Alg. 5.1` issues $\le 1$ inst/SMSP/clk | Hidden by DRAM stalls below `1.0 IPC`; serializes pointer/predicate ops behind math on compute-bound tiles |
| **`SM86` Boost-Clock Drift** | `n=181` locked (`1,350 MHz`): **`9.20%` Mean / `7.33%` P50**; `n=286` pooled: `11.88%` Mean / `9.07%` P50 | Early `105` `SOL-ExecBench` runs used default GPU Boost (`1,695`–`1,950+ MHz` drift over `7.8 h` NCU) $\implies$ **`16.50%` APE** | Both locked & pooled cohorts disclosed on Slide 40; `100%` of `339/339` `SM120` workloads locked at `2,925 MHz` |
| **`SM120` `P90 = 19.6%` Tail** | `Active IPC` `P90 = 16.9%` vs. `Elapsed IPC` `P90 = 19.6%` across `11,558` launches | Sub-microsecond single-wave micro-launches (`<5,000` cycles) suffer PCIe/GigaThread launch & drain jitter (`~3,900c`) | Fixed hardware command-processor overhead represents `15%`–`25%` of total elapsed time on tiny kernels |
| **`FlashInfer` & `CUTLASS`** | `FlashInfer`: `14.06%` Elapsed (`11.60%` Active); `CUTLASS`: `16.37%` Elapsed (`15.65%` Active, **`9.07%` P50!**) | Deep `TMA`/`LDGSTS` ping-pong stages hide `>80%` of `210`–`550c` DRAM latency, exposing 2nd-order sub-core timing | Driven by (1) omitted dual-issue, (2) async `TMA` SMEM bank-stealing vs. `LDSM`, (3) `PHASECHK` jitter, (4) `9.67%` L2 policy gap |
| **Closed-Source `cuBLAS`** | `62` `SM86` host binaries excluded where stripped ELFs block offline `cuobjdump -sass` | Open `CUTLASS 3.x`, `FlashInfer`, & `Triton` (`SOL`) cover the exact same `HMMA`/`TMA`/`FP8` idioms | Runtime `nvbit_get_instrs` SASS decoding removes offline `cuobjdump` dependency cleanly (§5.8.1) |

**Key Visual Takeaway:** Omitting intra-SMSP dual-issue explains both the `>1.0 IPC` bend (`1.36` vs. `2.16`) and half of `CUTLASS`/`FlashInfer`'s `14.1%–16.4%` async-overlapped error (`9.07%` median), while `100%` of `SM120` (`9.94%`) and `181` locked `SM86` workloads (`9.20%`) eliminate boost drift.

**Verbal Stage Answer (`60–120s`):**
The downward bend above `1.0` `Active IPC` on Page `41` (`~1.36` simulated versus `~2.16` silicon `IPC`) comes from a deliberate sub-core simplification: Ampere and Blackwell `SMSP`s can dual-issue two independent instructions from the same warp in one clock when they target disjoint ports—such as pairing an `HMMA` or `FFMA` math instruction with an `IADD3` pointer update, `LDS`, or branch—whereas Algorithm `5.1` issues at most one instruction per `SMSP` per clock. Below `1.0` `IPC`, L2 and DRAM stalls mask those extra issue cycles completely; on compute-saturated tiles, serializing address and predicate arithmetic behind math systematically under-predicts `IPC`.

That exact mechanism explains why `FlashInfer` (`14.06%` Elapsed / `11.60%` Active) and `CUTLASS` (`16.37%` Elapsed / `15.65%` Active, though median Active error stays `9.07%`) sit above `SOL L1/L2` (`9.66%`). Once multi-stage `TMA` and `LDGSTS` software pipelines hide over `80` percent of DRAM latency, cycle count becomes sensitive to four second-order interactions: omitted intra-SMSP dual-issue, asynchronous `TMA`/`LDGSTS` background `SMEM` fills competing cycle-by-cycle with foreground `LDSM` reads on the `32` banks, `SYNCS.PHASECHK` handoff jitter, and L2 prefetcher/replacement differences (`9.67%` L2 miss APE; open `CUTLASS`/`FlashInfer` also cover the idioms of `62` stripped `cuBLAS` binaries).

On `SM86`, `105` early `SOL-ExecBench` runs used default GPU Boost (`16.50%` APE from `1.7`–`1.95 GHz` drift) before we locked `SM86` (`n=181`, `9.20%` APE; `11.88%` pooled) and `100%` of `SM120` (`339/339`, `9.94%`), while `SM120`'s `19.6%` Elapsed `P90` tail reflects `<5,000`-cycle micro-launches dominated by command-processor jitter.

---

## GPUsim Q18: Deterministic Physics vs. Neural Inference Across Parts I–III (`Page 44`)

**Committee Question:** On your Part I summary (`552.6 KIPS`, `0.41 / 0.79 pp` MRC, `9.2% / 9.9%` IPC, `2.2%` SMEM, `1.7%` L1 Hit), why did `GPUsim` need zero machine learning whereas Parts II (`Tab-RD`) and III (`VitaBeta`) introduce `GPT-2` and `ImputeFormer`, and could `Tab-RD` synthesize IP-locked GPU traces for `GPUsim`?

| Dissertation Chapter | Observability & Information Boundary | Why Physics vs. Statistical / Neural Inference | Headline Accuracy & Future GPU Bridge |
| :--- | :--- | :--- | :--- |
| **Part I (`GPUsim`, Ch. 5)** | Full CUDA binary + `NVBit` SASS (`23b` scoreboards, `32`-lane addresses) observable | Zero censoring; non-speculative in-order `SIMT` physics is deterministic (`0` ML needed!) | `552.6 KIPS`, `0.00%` jump drift, `0.41`/`0.79 pp` `SM120` L1 MRC, `9.20%`/`9.94%` IPC APE |
| **Part II (`Tab-RD`, Ch. 3)** | **Commercial IP Firewall censors** proprietary binary, compiler schedule & raw addresses | Only compact privacy-safe tabular distributions cross the IP boundary | Causal generative sequence synthesis (`GPT-2` constrained by exact `64`-slot symbolic `LRU` stack) |
| **Part III (`VitaBeta`, Ch. 4)** | **`512`-Entry `ROB` retirement aggregates** per-instruction stalls into `1..6`-wide commit bursts | Ill-posed many-to-one inverse disaggregation ($y_t = \sum_{i \in W_t} x_i$) on speculative OoO CPUs | Masked `ImputeFormer` (`0.08` MAE) or parameter-light convex `1D-TV` + `PELT` (`9.23×`–`23.9×`) |
| **Summary Cohort Audit** | Two segregated ground truths on Slide 43: `MRC vs. Exact LRU (pp)` $\perp$ `Silicon NCU (% APE)` | `0.41`/`0.79 pp`: `12`-size `SM120` L1 sector/line MAE; `1.70%`: `SM120` nonzero-hit L1; `2.18%`: `SM120` SMEM | `9.20%`: `SM86` locked Elapsed IPC ($n=181$, `11.88%` all-`286`); `9.94%`: `SM120` locked Elapsed IPC ($n=339$) |
| **IP-Locked GPU Synthesis** | Cloud customer refuses to share proprietary CUDA kernels across IP firewall (§6.4) | Scalar `64B` CPU `Tab-RD` (`RD <= 64`) misses `128B`/`4×32B` coupling & warp barriers | Replace scalar `RD` with coupled `(128B line RD, 4b sector mask M_i, width b_t)` + `B0..B5` distances |

**Key Visual Takeaway:** Across Chapters 3–5, neural or statistical inference is introduced strictly when hardware ground truth is censored by an IP firewall (`Tab-RD`) or aggregated by `ROB` commit bursts (`VitaBeta`), while observable `SIMT` physics stays 100% mechanistic (`GPUsim`).

**Verbal Stage Answer (`60–120s`):**
A single methodological principle governs all three chapters of this dissertation: we introduce statistical or neural inference strictly when ground-truth execution information is censored or aggregated, and use exact mechanistic models whenever hardware semantics are directly observable. In Part I (`GPUsim`), the GPU kernel is executable: `cuobjdump` exposes exact `23`-bit SASS scoreboard headers, `NVBit` records exact `32`-lane runtime addresses, and in-order SIMT warps never speculate down wrong paths. Using a black-box neural surrogate here would sacrifice white-box microarchitectural sweeps and `0.00` percent intra-SM jump equivalence, whereas deterministic `PDES` and $\mathcal{O}(1)$ `HOTL` deliver `552.6 KIPS`, `0.41` and `0.79` percentage-point `SM120` `12`-size L1 sector and line `MRC` `MAE` against software `Exact Sectored LRU`, and `9.20` (`n=181` locked `SM86`, `11.88%` pooled) and `9.94` (`n=339` locked `SM120`) percent `Elapsed IPC` `APE` (`1.70%` nonzero-hit L1, `2.18%` `SMEM` conflicts) against `Nsight Compute`.

In Part II (`Tab-RD`), an IP firewall censors the binary and raw address trace, requiring generative distribution synthesis (`GPT-2` constrained by an exact `64`-slot symbolic `LRU` stack). In Part III (`VitaBeta`), `512`-entry `ROB` commit windows sum `1` to `6` retiring instructions together, creating an ill-posed inverse disaggregation problem solved by `ImputeFormer` or convex `1D-TV` plus `PELT` loop pruning.

As outlined in Section `6.4`, extending `Tab-RD` to IP-locked CUDA kernels requires replacing scalar `64B` `RD` tokens with coupled `(128B line RD, 4-bit sector mask M_i, coalesced width b_t)` tuples and `B0..B5` scoreboard distances.

---

## GPUsim Q19: Physical L2 Floor (`210c` / `160c`) vs. Dynamic Workload Latency (`Pages 23, 181 · A-48`)

**Committee Question:** Are the L2 hit latencies (`210c` on `RTX 3090 Ti` and `160c` on `RTX 5090`) fixed constants across all workloads, why don't they fluctuate with traffic, and why does abstracting per-flit `NUCA` crossbar jitter keep `<10%` `IPC` Mean `APE`?

| Mechanism | Calibrated Value | Physical & Discrete-Event Simulation Role (Thesis Ch. 5, Eqs. 5.3–5.4) |
| :--- | :--- | :--- |
| **1. Causal Lower-Bound Floor ($L_{\mathrm{L2\_hit}}$)** | **`210c` (`SM86`) / `160c` (`SM120`)** | Unloaded physical lower bound under locked clocks (`nvidia-smi -lgc/-lmc`); `SM120` `160c` is the GPC-local floor (`< 260.4c` cross-die pointer-chasing average) so $\underline{t}(r) = t_{\mathrm{req}} + L_{\mathrm{L2\_hit}}$ guarantees **zero rollbacks** |
| **2. In-Flight L2 MSHR & Serialized `ATOM`** | **`210c–646c` dynamic** | $t_{\mathrm{fill}}(r) = \max(t_{\mathrm{req}} + L_{\mathrm{L2\_hit}},\, t_{\mathrm{MSHR\_ready}},\, t_{\mathrm{bw\_ready}})$ stretches hits waiting behind an in-flight DRAM fill or serialized L2 `ATOM`/`RED` RMW |
| **3. Cycle-Level FIFO GDDR Serialization** | **`466c–820c+` dynamic** | Sustained `GDDR6X` (`825 GB/s`) / `GDDR7` (`1,520 GB/s`) FIFO burst queue + `64`-entry L1 MSHR saturation dynamically stretch stall durations on streaming workloads |
| **4. `NUCA` Hop-Jitter Averaging** | **`<10%` Mean IPC APE (`7.3%` P50)** | XOR hashing across `24–48` L2 slices + multi-sector `DEPBAR.LE` tails average local-vs-remote hop jitter, unlocking `>20×` lookahead speedup (`+1.37%` sync cost) |

**Key Visual Takeaway:** `210c` (`SM86`) and `160c` (`SM120`) are strict unloaded lower-bound floors for rollback-free Chandy–Misra lookahead, while effective per-request fill latency varies dynamically (`160c–820c+`) under MSHR merges, `ATOM` serialization, and FIFO `GDDR` queueing.

**Verbal Stage Answer (`60–120s`):**
No—effective L2 and DRAM arrival times vary dynamically per workload inside our global event heap $Q$. Under locked core and memory clocks (`nvidia-smi -lgc/-lmc`), `210` cycles on `RTX 3090 Ti` (`SM86`) and `160` cycles on `RTX 5090` (`SM120`—calibrated as the GPC-local physical floor below the `260.4`-cycle cross-die pointer-chasing average) serve strictly as the unloaded physical lower-bound floor $L_{\mathrm{L2\_hit}}$. Conservative Chandy–Misra–Bryant lookahead only requires that no L2 reply can physically return faster than $t_{\mathrm{req}} + L_{\mathrm{L2\_hit}}$, guaranteeing zero causal rollbacks.

Inside the global heap (`Equation 5.3`), each request's actual completion timestamp is $t_{\mathrm{fill}}(r) = \max(t_{\mathrm{req}} + L_{\mathrm{L2\_hit}},\, t_{\mathrm{MSHR\_ready}},\, t_{\mathrm{bw\_ready}})$, which stretches dynamically from `160` or `210` cycles past `800` cycles under pending L2 MSHR merges, serialized L2 `ATOM`/`RED` operations, `64`-entry L1 MSHR saturation, and cycle-level FIFO `GDDR6X`/`GDDR7` bandwidth serialization (`825` and `1,520 GB/s`). Abstracting per-flit `NUCA` crossbar hop jitter keeps `Elapsed IPC` Mean `APE` under `10%` (`7.3%` median) because XOR slice hashing across `24–48` L2 slices and multi-sector `DEPBAR.LE` waits average local and remote hops while buying `>20×` simulation speedup (`+1.37%` sync overhead).

---

## GPUsim Q20: Held-Out Silicon `NCU` Ground Truth vs. Exact Sectored Stack Tree (`Pages 32, 182 · A-49`)

**Committee Question:** On Slide `31` (`L1 Modeling (1/2)`, `44.5% -> 1.5%` error), do you compare against real silicon `Nsight Compute` (`NCU`) profiling metrics as ground truth, or only against an exact software `LRU` model?

| Validation Target | Measured Error | Ground-Truth Reference & Physical Scope (Thesis Ch. 5, Tables 5.2–5.3 & Theorem 5.5.1) |
| :--- | :--- | :--- |
| **1. Global L1 Hit (`Slide 31`, `SM120`)** | **`44.50% -> 1.50%` Mean APE (`0.00%` P50)** | Validated **directly against held-out real silicon `NCU` counters** (`l1tex__t_sectors_pipe_lsu_mem_global_op_ld_lookup_hit.sum`) across `339` `RTX 5090` workloads (`11,558` launches) |
| **2. Global L1 Miss & Unified Hit Rate** | **`0.19%` Miss / `1.70%` Hit-Rate APE** | Direct vs. silicon `NCU`: Global L1 Miss drops `6.09% -> 0.19%` (`0.00%` P50) and Unified L1 Hit Rate drops `60.72% -> 1.70%` (`0.42%` P50) |
| **3. 12-Size Unbuilt Cache MRC (`128B–256KiB`)** | **`0.41 pp` (`SM120`) / `0.44 pp` (`SM86`) MAE** | Validated against the **Exact $\mathcal{O}(\log M)$ Sectored Stack Tree** (`Theorem 5.5.1`) because physical silicon cannot resize its `128 KB` SRAM macro (`44.3×` lower than `18.17 pp` tick-gap `HOTL`) |
| **4. Dual Ground-Truth Closure (`c = 128 KB`)** | **`0.41 pp` Tree + `1.5%–1.7%` Silicon NCU** | At the physical `128 KB` L1 operating point, our $\mathcal{O}(1)$/access model matches both the exact sectored stack tree and real `RTX 5090` / `3090 Ti` silicon `NCU` counters |

**Key Visual Takeaway:** Slide `31`'s `44.5% -> 1.5%` error is validated directly against **held-out physical `RTX 5090` `NCU` hardware counters**; the exact $\mathcal{O}(\log M)$ sectored stack tree is used strictly to evaluate the `12`-size `MRC` across unbuilt cache capacities (`0.41 pp` MAE), and both ground truths agree at `c = 128 KB`.

**Verbal Stage Answer (`60–120s`):**
Slide `31`'s `44.50% -> 1.50%` Global L1 Lookup-Hit Mean `APE` (`0.00%` median) is validated **directly against held-out physical `RTX 5090` `Nsight Compute` (`NCU`) silicon counters** (`l1tex__t_sectors_pipe_lsu_mem_global_op_ld_lookup_hit.sum` and `_miss.sum`) across all `339` Blackwell workloads (`11,558` kernel launches), with `NCU` strictly excluded from calibration. Replacing textbook whole-line `128B` MSHR merging with per-sector `4`-bit pending masks also cuts Global L1 Lookup-Miss `APE` from `6.09%` to `0.19%` (`0.00%` median) and Unified L1 Hit-Rate `APE` from `60.72%` to `1.70%` (`0.42%` median) against real silicon.

We use a second, orthogonal ground truth—the exact $\mathcal{O}(\log M)$ Sectored Mattson Stack Tree (`Theorem 5.5.1`)—only when sweeping `12` hypothetical cache capacities from `128 B` to `256 KiB` (`Slides 42–49`), because physical GPUs hardwire a fixed `128 KB` L1 macro that `NCU` cannot resize. Across those `12` sizes, our $\mathcal{O}(1)$-per-access Coupled Sectored `HRD–HOTL` achieves `0.41 pp` Sector `MRC` `MAE` on `SM120` (`44.3×` lower than `18.17 pp` under tick-gap `HOTL`), and at `c = 128 KB`, both ground truths close cleanly (`0.41 pp` curve + `1.50%–1.70%` silicon `NCU`).
