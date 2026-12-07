# PhD Thesis Defense — Separate Page-by-Page Oral Q&A Transcript (`Pages 1–102`)

- **Companion Slide Deck (`102` pages)**: [`../final_defense_slides.pdf`](../final_defense_slides.pdf) | [`../final_defense_slides.pptx`](../final_defense_slides.pptx)
- **Deep Technical & Quantitative Reference Guide**: [`ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md`](./ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md)
- **Whole Q&A Audio — `1X` Speed (`1:38:59`, `5938.8s`)**: [`final_defense_qa_audio_1x_en.mp3`](./final_defense_qa_audio_1x_en.mp3)
- **Whole Q&A Audio — `1.5X` Speed (`1:05:59`, `3959.2s`)**: [`final_defense_qa_audio_1.5x_en.mp3`](./final_defense_qa_audio_1.5x_en.mp3)
- **Whole Q&A Audio — `2.5X` Speed (`39:35`, `2375.5s`)**: [`final_defense_qa_audio_2.5x_en.mp3`](./final_defense_qa_audio_2.5x_en.mp3)
- **Two-Voice Setup**: Committee Examiner (`en-GB-RyanNeural`, `+0%`) -> `0.45s` pause -> Candidate (`en-US-AndrewMultilingualNeural`, `+0%`) -> `0.90s` page transition

---

## PDF Page 1 (Opening & Overview) — Slide 0 (Cover): Locality-Driven Workload Synthesis and Trace Acceleration for Accurate and Fast Architectural Simulation [`1X: 00:00 - 01:01` | `1.5X: 00:00 - 00:40` | `2.5X: 00:00 - 00:24`]

**Examiner Question:** On Page 1, your dissertation spans a Rust GPU simulator with zero neural networks, GPT-2 memory trace synthesis, and out-of-order CPU trace pruning. Are these one unified thesis, and do your speedups include upfront preprocessing?

**Candidate Answer:** All three parts solve the exact same physical failure mode across complementary stages of pre-RTL hardware exploration. Whenever event schedulers, sequence generators, or trace samplers ignore cache locality, simulation accuracy breaks down. Anchoring each method to sectored cache locality, Mattson stack locality, or reorder-buffer retirement locality restores fidelity across GPUs, memory hierarchies, and out-of-order CPUs. On wall-clock cost, each one-time trace or calibration pass amortizes cleanly across multi-configuration design sweeps, breaking even within one to two runs in Parts I and III.

## PDF Page 2 (Opening & Overview) — Slide 1 / 101: Why Are Mainstream Academic Simulators So Slow? [`1X: 01:02 - 01:58` | `1.5X: 00:41 - 01:19` | `2.5X: 00:25 - 00:47`]

**Examiner Question:** On Page 2, your left GPU chart compares raw simulator engine speeds while your right CPU chart stacks trace-pruning multipliers onto ChampSim. Why do the two panels measure throughput differently, and how does Part II fit your accuracy banner?

**Candidate Answer:** On the left, GPU kernels cannot drop warps without deadlocking barriers, so Panel a compares single-thread simulator engine speeds directly with zero trace sampling. On the right, Panel b plots effective workload instructions evaluated per wall-clock second, compounding SimPoint, ChampSim, and VitaBeta together. Regarding accuracy, strict single-digit throughput error and sub-half-point GPU miss-curve error hold across Parts I and III. In Part II, active small-L1 miss-curve error stays near two percentage points, while full-suite open-loop memory latency error sits near twelve percent.

## PDF Page 3 (Opening & Overview) — Slide 2 / 101: Mainline 1: Three Bottlenecks in Architectural Simulation [`1X: 01:59 - 02:54` | `1.5X: 01:20 - 01:56` | `2.5X: 00:48 - 01:10`]

**Examiner Question:** On Page 3, Column 2 promises privacy-safe synthetic traces across an IP firewall, yet GPT-2 trains with standard cross-entropy without differential privacy. What formal privacy guarantee does Tab-RD actually provide?

**Candidate Answer:** We do not claim cryptographic security or formal epsilon-delta differential privacy in Part II. Following standard trace-cloning work like STM and HRD, privacy-safe here means exporting neither proprietary binaries nor verbatim raw execution logs across corporate firewalls. Without differential-privacy training or address hashing, an autoregressive model can still memorize recurring program counters and cold address prefixes. Pairing Tab-RD with keyed page hashing, which stack reuse distance preserves identically, is needed under strict adversarial threat models.

## PDF Page 4 (Opening & Overview) — Slide 3 / 101: Mainline 2: Locality Theory as the Unifying Foundation [`1X: 02:55 - 03:50` | `1.5X: 01:57 - 02:33` | `2.5X: 01:10 - 01:32`]

**Examiner Question:** On Page 4, Part I uses constant-time higher-order locality theory to avoid slow exact stack trees. Why didn't you use that fast reuse-time histogram method in Parts II and III as well?

**Candidate Answer:** Higher-order locality theory is an aggregate whole-trace transform that converts a reuse-time histogram into an analytical miss-ratio curve at the end of a kernel. It cannot identify which exact sixty-four-byte cache block sits at stack depth three during an individual memory request. Part I resolves cycle timing via a set-associative sectored cache state machine and uses higher-order locality strictly to build twenty-one-size miss curves online. By contrast, Part II needs exact per-request stack lookup across sixty-four slots, and Part III needs per-instruction reuse distance to localize phase shifts.

## PDF Page 5 (Opening & Overview) — Slide 4 / 101: Dissertation Overview and Presentation Roadmap [`1X: 03:51 - 04:49` | `1.5X: 02:34 - 03:13` | `2.5X: 01:32 - 01:56`]

**Examiner Question:** On Page 5, Pillar 2 sweeps tiny L1 caches from one hundred and twenty-eight bytes to sixteen kilobytes, whereas Pillar 3 models forty-eight-kilobyte L1 caches. Also, can synthetic Tab-RD traces feed directly into VitaBeta?

**Candidate Answer:** Across our ten-million-request SPEC windows in Part II, ninety-five percent of block reuses already fit within four kilobytes, where even the reference trace hits zero L1 misses. Sweeping from two cache lines up to sixteen kilobytes therefore probes the active working-set knee plus L1-to-L2 cold-miss filtering. As for chaining tools, Tab-RD and VitaBeta serve disjoint privacy regimes rather than composing on the same trace. Tab-RD emits memory-only requests for external sharing, whereas VitaBeta prunes complete in-house CPU instruction streams containing branches and registers.

## PDF Page 6 (Part I · Ch. 5 (GPUsim)) — Slide 5 / 101: Next-Event GPU Simulation & Sectored Cache Locality [`1X: 04:50 - 05:52` | `1.5X: 03:13 - 03:55` | `2.5X: 01:56 - 02:21`]

**Examiner Question:** On Page 6, you target pre-RTL exploration of unbuilt GPUs, yet GPUsim replays compiled SASS binary traces captured via NVBit on shipping Ampere and Blackwell cards. How can SASS traces evaluate an unbuilt GPU?

**Candidate Answer:** Just as CPU architects replay x86 or ARM traces in ChampSim to size future cores, SASS traces let GPU architects sweep microarchitectural organization under a compatible instruction set. Without writing RTL, we can sweep core execution latencies, scoreboard depths, register banking, sectored cache sizes from bytes to over a hundred megabytes, and DRAM bandwidth. Our hard boundary is brand-new instruction-set opcodes that no existing compiler or GPU can emit yet, such as fifth-generation Tensor Memory instructions from an Ampere binary. Evaluating brand-new opcodes requires pairing our timing engine with an early compiler or functional PTX frontend.

## PDF Page 7 (Part I · Ch. 5 (GPUsim)) — Slide 6 / 101: Scope & Motivation: Pre-RTL GPU & Cache Design Exploration [`1X: 05:53 - 06:46` | `1.5X: 03:55 - 04:31` | `2.5X: 02:21 - 02:42`]

**Examiner Question:** On Page 7, single-pass miss-ratio curves are already classical practice since Mattson, and they output miss ratios rather than throughput. What is your real efficiency claim here, and doesn't closed-loop throughput still need a timing run?

**Candidate Answer:** We never claim a twenty-one-fold speedup simply from plotting twenty-one cache capacities, because single-pass stack profiling is already classical practice. Instead, exact single-pass stack trees run ten to twenty times slower than our engine, while constant-time CPU footprint models fail on sectored warps. Our volume-clock profiler achieves both constant-time two-percent overhead and sub-point accuracy against software exact sectored LRU. Architects use that curve to narrow cache candidates down to one or two knees before running closed-loop timing.

## PDF Page 8 (Part I · Ch. 5 (GPUsim)) — Slide 7 / 101: GPU Primer (1/4): CUDA Thread Hierarchy to Silicon Die & Sectored L2 [`1X: 06:47 - 08:00` | `1.5X: 04:31 - 05:20` | `2.5X: 02:43 - 03:12`]

**Examiner Question:** On Page 8, why does NVIDIA pair one shared cache-line tag with four thirty-two-byte sectors across one-hundred-and-twenty-eight-byte lines in L1, crossbar, L2, and GDDR memory? And how does scaling L2 from six megabytes on GA102 to ninety-six megabytes on GB202 reshape off-chip traffic?

**Candidate Answer:** Sharing one cache-line tag across four thirty-two-byte sectors in a one-hundred-and-twenty-eight-byte line cuts tag SRAM area fourfold over per-sector tags while avoiding seventy-five-percent over-fetch on uncoalesced gathers. Physically, thirty-two bytes is the universal hardware transfer atom matching one crossbar flit and one eight-beat thirty-two-bit GDDR6X or GDDR7 pin burst. Expanding shared L2 sixteenfold from forty-eight slices totaling six megabytes on Ampere to ninety-six megabytes on Blackwell absorbs multi-megabyte transformer weight tiles on chip. That ninety-six-megabyte L2 slashes five-hundred-and-fifty-cycle GDDR7 round trips and shifts the primary bottleneck onto one-hundred-and-sixty-cycle crossbar and L2 sector traffic.

## PDF Page 9 (Part I · Ch. 5 (GPUsim)) — Slide 8 / 101: GPU Primer (2/4): Inside One Post-Volta SM & Sub-Core (SMSP) Datapath [`1X: 08:01 - 09:07` | `1.5X: 05:21 - 06:05` | `2.5X: 03:12 - 03:39`]

**Examiner Question:** On Page 9, why do post-Volta SMs statically partition forty-eight warps modulo four across four SMSP sub-cores with private two-bank register files and four-slot reuse caches? And how does the four-to-one MIO arbiter throttle shared L1 and shared memory?

**Candidate Answer:** A unified forty-eight-warp scheduler feeding a sixteen-bank operand collector would burn prohibitive crossbar wire area and multi-cycle arbitration power at modern gigahertz clocks. Static modulo-four warp pinning across four sub-partition cores shrinks each CGGTY greedy-then-youngest scheduler to twelve warps over a private sixty-four-kilobyte two-bank register file. Adding a four-slot compiler-managed reuse cache bypasses repeated operand reads in zero cycles without wide multi-ported SRAM banks. Meanwhile, all four sub-cores funnel memory operations through one four-to-one memory input-output arbiter capped at one warp request every two cycles, throttling shared-memory and L1 traffic.

## PDF Page 10 (Part I · Ch. 5 (GPUsim)) — Slide 9 / 101: GPU Primer (3/4): SIMT Lockstep, Zero-Cost Warp Switching & Scoreboards [`1X: 09:08 - 10:17` | `1.5X: 06:06 - 06:51` | `2.5X: 03:39 - 04:07`]

**Examiner Question:** On Page 10, why does NVIDIA's compiler use static four-bit stalls for math pipes while reserving six scoreboards for variable-latency memory? And how do WrBar and RdBar counters interact with post-Volta per-lane program counters and WARPSYNC?

**Candidate Answer:** Because FP32 and INT32 pipelines have fixed four-cycle or two-cycle latency, static four-bit compiler stalls enforce exact hazards while eliminating twelve thousand dynamic busy bits per SM. Variable-latency memory operations instead increment one of six per-warp counters, using WrBar to guard destination registers against RAW hazards and RdBar to protect source registers against WAR hazards. Each counter decrements upon cache or DMA completion and stalls the warp only when a consumer instruction's wait mask or DEPBAR checks it. Finally, Volta replaced rigid SIMT reconvergence stacks with per-lane program counters and explicit WARPSYNC barriers, enabling deadlock-free divergent synchronization without altering scoreboard determinism.

## PDF Page 11 (Part I · Ch. 5 (GPUsim)) — Slide 10 / 101: GPU Primer (4/4): In-Order SIMT Sub-Core vs. Speculative OoO CPU Core [`1X: 10:18 - 11:23` | `1.5X: 06:52 - 07:35` | `2.5X: 04:07 - 04:33`]

**Examiner Question:** On Page 11, if GPU sub-cores issue in order without a five-hundred-and-twelve-entry reorder buffer or branch predictor, why is cycle-accurate GPU simulation still slower than CPU ChampSim? And why can't we apply VitaBeta loop pruning inside a GPU kernel?

**Candidate Answer:** Although one GPU sub-core is simpler than an out-of-order CPU core, a full GPU simulates up to one hundred and seventy SMs and thirty-two-lane address coalescing simultaneously. Worse, cycle-driven GPU simulators sweep seventy-six pipeline latch arrays per SM on every clock tick even though nearly eighty percent of active SM cycles issue zero instructions. Meanwhile, VitaBeta loop pruning works on CPU traces because private caches decouple single-thread loops from independent cores. Dropping loop iterations inside a GPU warp would deadlock thread-block barriers and corrupt cross-warp four-bit sector MSHR merging in the shared L1 cache.

## PDF Page 12 (Part I · Ch. 5 (GPUsim)) — Slide 11 / 101: Why Trace Synthesis & Region Sampling Break on GPUs [`1X: 11:24 - 12:18` | `1.5X: 07:36 - 08:12` | `2.5X: 04:34 - 04:55`]

**Examiner Question:** On Page 12, state-of-the-art GPU samplers like Photon and STEM sample synchronized barrier intervals across all warps rather than dropping single warps. What is the deeper reason GPU sampling alone falls short?

**Candidate Answer:** Even when a sampler keeps all warps synchronized across barriers, up to forty-eight warps share one L1 cache per core while over a hundred cores share L2. Consequently, every sampled interval must still simulate all co-resident thread blocks across all active cores to preserve cache contention and miss merging. Worse, modern fused attention and quantized inference kernels often run just one to four pipelined tile waves with no long steady plateau. Eliminating the eighty percent idle stall cycles inside the simulator engine speeds up short single-wave and multi-wave kernels alike.

## PDF Page 13 (Part I · Ch. 5 (GPUsim)) — Slide 12 / 101: Two Hardware Insights: Synchronized Warp Stalls & Sectored Caches [`1X: 12:19 - 13:19` | `1.5X: 08:13 - 08:52` | `2.5X: 04:56 - 05:19`]

**Examiner Question:** On Page 13, post-Volta SASS stall counts are static compiler minimums, whereas register-bank conflicts, reuse-cache evictions, and shared-memory bank conflicts are dynamic. Why don't those dynamic hazards break event jumping?

**Candidate Answer:** Our engine models all four dynamic intra-core hazards explicitly: two-bank register conflicts, four-slot reuse caches, shared-memory bank wavefronts, and instruction-cache misses. Because post-Volta GPU warps execute strictly in order without speculative rollbacks, every dynamic bank conflict is completely determined at the exact cycle an instruction issues. During active issue bursts, our engine steps one cycle at a time and stamps those exact dynamic penalties into completion timestamps. Once all four sub-cores block on memory or barriers, zero instructions issue, so no internal bank or reuse state can change until wakeup.

## PDF Page 14 (Part I · Ch. 5 (GPUsim)) — Slide 13 / 101: Where Our Ideas Come From: PDES Lookahead & Locality Theory [`1X: 13:19 - 14:11` | `1.5X: 08:53 - 09:27` | `2.5X: 05:20 - 05:40`]

**Examiner Question:** On Page 14, classical conservative discrete-event simulation suffers from null-message flooding and deadlocks on zero-lookahead fences, and does your probabilistic locality model drive core timing?

**Candidate Answer:** Distributed event simulators flood channels with null messages because separate nodes lack visibility into a shared event queue. All of our GPU cores share one central in-memory timestamp heap, yielding zero null messages and barely one-percent synchronization overhead. Zero-lookahead memory fences never deadlock because deterministic event ordering resolves the L2 request before waking the core for a future write acknowledgment. Finally, core cycle timing is driven strictly by our explicit set-associative sectored cache state machine, while our locality profiler taps memory traffic passively on the side.

## PDF Page 15 (Part I · Ch. 5 (GPUsim)) — Slide 14 / 101: Why Cycle-Driven GPU Simulators Are Capped at 26–54 KIPS [`1X: 14:12 - 15:08` | `1.5X: 09:28 - 10:05` | `2.5X: 05:41 - 06:03`]

**Examiner Question:** On Page 15, how did you verify that eighty percent of silicon cycles issue zero instructions? And how much of your twenty-one-times speedup comes from Rust versus event jumping?

**Candidate Answer:** On silicon, Nsight Compute reports mean active throughput near one-fifth of an instruction per cycle across four sub-cores. By simple probability bounds, at least seventy-seven to eighty percent of active core cycles must issue zero instructions across all four sub-cores, matching our simulator's exact counts. Decomposing our twenty-one-times speedup, clean Rust data layouts and offline warp coalescing provide roughly a fourfold per-step software gain over pointer-heavy C plus plus baselines. Next-event stall jumping then multiplies speed by another four to seven times across compute-heavy and memory-bound kernels.

## PDF Page 16 (Part I · Ch. 5 (GPUsim)) — Slide 15 / 101: State-of-the-Art GPU Simulators & Cache Locality Models [`1X: 15:09 - 16:05` | `1.5X: 10:06 - 10:44` | `2.5X: 06:03 - 06:26`]

**Examiner Question:** On Page 16, MGPUSim's Akita engine is already discrete-event, so why is it slow on memory stalls? And is quoting twenty-percent error on the MICRO 2025 baseline fair?

**Candidate Answer:** Akita splits a GPU into over eight hundred clocked sub-components and stops ticking a component only when every internal buffer and miss entry drains completely empty. During a four-hundred-cycle DRAM stall with resident warps and pending misses, Akita still pushes single-cycle heap events on every clock. Regarding the MICRO 2025 baseline, its authors reported fourteen-to-seventeen-percent error on classical Rodinia and PolyBench suites. The twenty-percent throughput error and forty-to-sixty-percent cache error in Table 5 reflect running legacy uncalibrated cache policies on our modern Blackwell AI workloads.

## PDF Page 17 (Part I · Ch. 5 (GPUsim)) — Slide 16 / 101: Legacy Collector Models vs. Post-Volta Compiler-Guided SMs [`1X: 16:06 - 17:00` | `1.5X: 10:44 - 11:20` | `2.5X: 06:27 - 06:48`]

**Examiner Question:** On Page 17, Ampere splits integer and floating-point pipes whereas Blackwell unifies them. Also, what happens if an async load fill writes the register bank while math reads it?

**Candidate Answer:** We parameterize sub-core pipelines separately per generation: Ampere uses four-cycle split integer and floating-point pipes, while Blackwell uses unified two-cycle cores. At instruction issue, we check operand bank parity against our four-slot reuse cache and add the calibrated three-cycle conflict stall whenever three-source operands collide. Asynchronous load writebacks use the bank's write port and are modeled through pipe release timestamps rather than cycle-by-cycle wire arbitration. That writeback abstraction is one reason compute-dense CUTLASS kernels show slightly higher active throughput error than memory-bound kernels.

## PDF Page 18 (Part I · Ch. 5 (GPUsim)) — Slide 17 / 101: Per-Stage Latch Arrays vs. Next-Event Timestamps [`1X: 17:01 - 17:56` | `1.5X: 11:21 - 11:58` | `2.5X: 06:49 - 07:11`]

**Examiner Question:** On Page 18, stamping fixed release rings at issue time assumes queue occupancy is known upfront. What happens when all L1 miss buffers fill up, and does offline warp coalescing lose branch divergence?

**Candidate Answer:** Fixed-duration release rings are used strictly for decoupled execution pipes whose internal drain latency is deterministic once an instruction enters. Variable-latency cache misses never assume fixed occupancy: when all L1 miss buffers fill up, admission halts and schedules an explicit retry at the earliest sector fill. Offline thirty-two-lane warp coalescing is completely lossless because GPUs never execute speculative wrong-path instructions. Every warp instruction's active thread mask and per-lane byte addresses are invariant to timing, shrinking simulator memory tenfold with zero cycle drift.

## PDF Page 19 (Part I · Ch. 5 (GPUsim)) — Slide 18 / 101: Next-Event Engine (1/3): 23-Bit Control & Warp Readiness [`1X: 17:57 - 18:52` | `1.5X: 11:58 - 12:35` | `2.5X: 07:11 - 07:33`]

**Examiner Question:** On Page 19, the six control fields drawn on your slide sum to twenty-one bits rather than twenty-three, and how do you handle software-pipelined dependency barriers with non-zero thresholds?

**Candidate Answer:** In NVIDIA's post-Volta SASS encoding, the twenty-three-bit control section comprises those twenty-one active scheduling and scoreboard bits plus two upper reserved issue-control bits. Also, bits one-twenty-seven down to one-oh-five of the full instruction are identical to bits sixty-three down to forty-one of the upper sixty-four-bit control word in our thesis text. For software-pipelined async copies with non-zero barrier thresholds, we do not wait for total pending sectors to hit zero. Each barrier maintains an issue-order FIFO queue and wakes the warp as soon as the oldest required async-copy group finishes its sectors.

## PDF Page 20 (Part I · Ch. 5 (GPUsim)) — Slide 19 / 101: Next-Event Engine (2/3): Loop Taxonomy & Exact Cycle Parity [`1X: 18:53 - 19:53` | `1.5X: 12:35 - 13:15` | `2.5X: 07:33 - 07:57`]

**Examiner Question:** On Page 20, your banner reports zero-percent cycle error across six hundred and twenty-five workloads, whereas your silicon evaluation reports nine-to-twelve-percent error. What exactly does zero percent compare, and when would parity break?

**Candidate Answer:** Zero-percent error in Proposition 1 compares our next-event jumping loop against stepping the exact same core and cache state machine cycle by cycle across all six hundred and twenty-five workloads. That proves skipping idle stall cycles introduces zero simulation discretization drift, whereas the nine-percent throughput error compares our architectural model against physical RTX silicon. Exact jump parity relies on non-speculative execution, explicit wakeup timestamps for every cache fill, and time-invariant warp priority across idle gaps. If a hypothetical scheduler used non-linear saturating age counters, event jumps would additionally clamp at counter-saturation points.

## PDF Page 21 (Part I · Ch. 5 (GPUsim)) — Slide 20 / 101: Next-Event Engine (3/3): Cross-SM L2 Lookahead Window [`1X: 19:54 - 20:48` | `1.5X: 13:16 - 13:52` | `2.5X: 07:57 - 08:19`]

**Examiner Question:** On Page 21, non-blocking global stores leave the core jump window unbounded, and Blackwell's ninety-six-megabyte L2 has non-uniform cross-die latency. Why doesn't an unbounded store jump violate cross-core L2 order?

**Candidate Answer:** When Core 0 issues a non-blocking store at cycle one hundred and jumps to five hundred, its L2 store at one-oh-eight is already queued in the heap. Before sleeping Core 1 can wake at cycle one hundred and fifty, the central heap pops and commits that store at one hundred and eight in exact timestamp order. Because Core 0 has no pending blocking replies during that jump, nothing Core 1 touches at one hundred and fifty can alter Core 0's private execution. For Blackwell's multi-slice L2, lookahead must use the one-hundred-and-sixty-cycle local floor for safety, while modeling cross-die hop variance is future work.

## PDF Page 22 (Part I · Ch. 5 (GPUsim)) — Slide 21 / 101: Worked Example: 514-Cycle BF16 Tensor Core GEMM Tile [`1X: 20:49 - 21:42` | `1.5X: 13:52 - 14:28` | `2.5X: 08:19 - 08:41`]

**Examiner Question:** On Page 22, why didn't Warp 4's async copy at cycle one force a second horizon stop at two-eleven, and why is this worked GEMM tile unpipelined?

**Candidate Answer:** Both Warp 0's request at cycle zero and Warp 4's request at cycle one enter the central event queue with timestamps well below two hundred and ten. When Core 0 pauses at its first horizon check at cycle two-ten, the central queue has already resolved both DRAM misses together, needing no stop at two-eleven. We traced a single-stage unpipelined micro-tile here so all six scoreboard, lookahead, barrier, and wavefront mechanisms fit clearly on one page. On full multi-stage CUTLASS GEMMs where math hides memory, active issue cycles rise to twenty-eight percent and our engine still runs ten times faster.

## PDF Page 23 (Part I · Ch. 5 (GPUsim)) — Slide 22 / 101: From Core Timing to Memory Layouts: CuTe & 32B Coalescing [`1X: 21:43 - 22:48` | `1.5X: 14:29 - 15:12` | `2.5X: 08:41 - 09:07`]

**Examiner Question:** On Page 23, your layout panel writes static affine formulas in NVIDIA's CuTe algebra, whereas LLM serving kernels use dynamic paged indirection. Does GPUsim restrict inputs to affine layouts or hide uncoalesced replay stalls?

**Candidate Answer:** NVIDIA's CuTe layout algebra on this slide explains why modern kernels generate diverse four-bit sector masks rather than restricting what workloads GPUsim can trace. Our NVBit frontend intercepts exact runtime sixty-four-bit addresses from active lanes, capturing dynamic paged caches in FlashInfer and compressing traces nearly tenfold. For Blackwell TMA tile loads with no per-lane registers, our tracer decodes uniform tensor-map descriptors directly with sub-percent sector error. Uncoalesced thirty-two-line gathers do not add a dynamic issue-port replay stall, instead paying their penalty through miss-buffer saturation and thirty-two-fold sector bandwidth serialization.

## PDF Page 24 (Part I · Ch. 5 (GPUsim)) — Slide 23 / 101: Shared-Memory Bank Conflicts & F₂ Linear Swizzle Layouts [`1X: 22:49 - 23:52` | `1.5X: 15:13 - 15:54` | `2.5X: 09:08 - 09:33`]

**Examiner Question:** On Page 24, narrow sixty-four-byte tiles still suffer multi-phase bank conflicts, and NVBit records exact shared addresses. Why does SM120 still show around two-percent bank-conflict error instead of zero?

**Candidate Answer:** GPUsim never assumes conflict-free swizzling and splits every shared access into one, two, or four hardware wavefront phases based on access width. Within each phase, identical word addresses multicast in one cycle while distinct words on the same bank serialize, cutting SM120 error from ninety percent down to two percent. The remaining two-percent mean error comes from asynchronous TMA and LDGSTS background fills colliding dynamically with foreground matrix reads on the same cycle. On Ampere SM86, raw conflict counters were omitted from our profiler pass, so we validated shared-memory splitting through delivered wavefront counts instead.

## PDF Page 25 (Part I · Ch. 5 (GPUsim)) — Slide 24 / 101: Sectored Cache (1/3): Coalescer, Sectored SRAM & DEPBAR FIFO [`1X: 23:53 - 24:45` | `1.5X: 15:55 - 16:30` | `2.5X: 09:33 - 09:54`]

**Examiner Question:** On Page 25, what happens on DEPBAR when an older async copy misses in DRAM while younger copies hit in L2, and do you shrink L1 when shared memory grows?

**Candidate Answer:** Under NVIDIA's asynchronous copy model, a non-zero DEPBAR threshold bounds how many youngest committed copies may remain in flight in issue order. We therefore wake the warp at the prefix maximum completion time across the oldest required FIFO entries, waiting whenever an early copy misses to DRAM. Regarding the unified one-hundred-and-twenty-eight-kilobyte SRAM macro, GPUsim currently fixes L1 capacity at its ceiling rather than shrinking ways per launch. That approximation adds under two-percent L1 error because shared-memory-heavy CUTLASS and FlashInfer kernels bypass L1 through TMA or evict-first hints anyway.

## PDF Page 26 (Part I · Ch. 5 (GPUsim)) — Slide 25 / 101: Sectored Cache (2/3): Sector MSHRs, .EF Policy & Write-Validate [`1X: 24:46 - 25:47` | `1.5X: 16:31 - 17:11` | `2.5X: 09:54 - 10:19`]

**Examiner Question:** On Page 26, omitting evict-first hints or write-validate inflates cache errors past sixty percent, yet HOTL assumes pure LRU. Why does your thesis figure label the cache architecture HOTL-guided and HOTL-calibrated, and does HOTL tune runtime counters?

**Candidate Answer:** In our thesis figure, HOTL-guided means offline working-set regime diagnosis across the one-hundred-and-twenty-eight-kilobyte L1 wall, never runtime counter calibration. Inspecting footprint curves separated short-reuse miss-buffer and store hits from large streaming footprints that motivate evict-first bypass and write-validate. At runtime, our set-associative cache simulator and our sixty-four-bin HOTL analyzer run completely independently, so HOTL never alters Nsight Compute counters. The remaining eight-percent SM120 L2 hit error comes from our fixed eight-cycle store coalescer approximating dynamic crossbar backpressure.

## PDF Page 27 (Part I · Ch. 5 (GPUsim)) — Slide 26 / 101: Sectored Cache (3/3): L1/SMEM, Local-Memory Spills & TMA [`1X: 25:48 - 26:44` | `1.5X: 17:12 - 17:49` | `2.5X: 10:19 - 10:42`]

**Examiner Question:** On Page 27, do background TMA fills steal foreground shared-memory bank cycles, and if we sweep slower DRAM, won't recorded phase-check instructions let warps wake too early?

**Candidate Answer:** Foreground shared loads contend explicitly on the bank crossbar, whereas background TMA and async-copy fills update completion timestamps without stealing foreground bank cycles. We highlight that unmodeled bank stealing in Chapter 5 as a primary driver of the fourteen-to-sixteen-percent throughput error on deeply pipelined CUTLASS and FlashInfer kernels. Consumer warps never wake prematurely under slower DRAM because our barrier tracker stamps phase completion with the final arriving thirty-two-byte sector timestamp. Trace replay holds the consumer warp stalled until that timestamp, although the static count of spin-poll instructions inside the trace stays fixed.

## PDF Page 28 (Part I · Ch. 5 (GPUsim)) — Slide 27 / 101: Why Fixed-Cache Simulation Cannot Size Next-Gen Caches [`1X: 26:45 - 27:39` | `1.5X: 17:50 - 18:26` | `2.5X: 10:42 - 11:03`]

**Examiner Question:** On Page 28, shared L2 sees an L1-filtered multi-SM stream rather than raw warp demand, and why not just attach an exact Mattson stack tree?

**Candidate Answer:** We enforce a strict boundary between per-SM L1 demand sizing and shared multi-SM L2 sizing in both our thesis and codebase. Capacities up to two hundred and fifty-six kilobytes size per-SM L1 directly, while larger capacities reflect unfiltered footprint or L1-bypassed TMA streams. Exact L1-filtered multi-SM L2 miss rates under a chosen L1 capacity come from our timestamp-ordered multi-SM cache state machine. Attaching an exact augmented stack tree would slow our half-million-instruction-per-second engine by ten to twenty times, whereas our five-integer profiler adds two percent.

## PDF Page 29 (Part I · Ch. 5 (GPUsim)) — Slide 28 / 101: Locality Fundamentals (1/2): LRU Stack Inclusion & Reuse Distance [`1X: 27:39 - 28:41` | `1.5X: 18:26 - 19:07` | `2.5X: 11:04 - 11:28`]

**Examiner Question:** On Page 29, sixteen-way caches violate pure stack inclusion, and logarithmic scale-trees already avoid linear tree scans. How much error comes from associativity, and why avoid approximate trees?

**Candidate Answer:** At sixteen-way associativity, projecting our stack curve through Smith's set-conflict mapping stays within under one percentage point of exact sectored LRU across six hundred and twenty-five workloads. Where hardware deviates sharply from pure LRU is compiler evict-first hints rather than sixteen-way set conflicts, which our cycle cache models explicitly. Even approximate logarithmic scale-trees still fail on sectored GPUs because Theorem 1 requires a path-maximum query across all intermediate touches to a parent line. Maintaining augmented range-max trees per coalesced bundle pollutes host CPU caches, whereas our flat twenty-byte hash state adds barely two-percent runtime overhead.

## PDF Page 30 (Part I · Ch. 5 (GPUsim)) — Slide 29 / 101: Locality Fundamentals (2/2): Tree-Free Reuse Time & Window Footprint [`1X: 28:42 - 29:38` | `1.5X: 19:08 - 19:45` | `2.5X: 11:29 - 11:51`]

**Examiner Question:** On Page 30, averaging window footprint across a multi-phase fused kernel introduces Jensen's inequality error, and what happens when cache capacity exceeds total unique lines?

**Candidate Answer:** Averaging footprint across non-stationary phases within one launch is indeed an analytical approximation rather than an exact identity. Because GPUsim resets histograms per kernel launch, cross-launch phase mixing vanishes, and measured error across eighty-two fused operator graphs stays below half a percentage point. When target capacity equals or exceeds total distinct lines in a finite trace, fill time saturates to infinity so every interior reuse hits. By our finite-trace conservation identity, the predicted miss ratio reduces identically to the exact compulsory cold-miss floor with zero violations.

## PDF Page 31 (Part I · Ch. 5 (GPUsim)) — Slide 30 / 101: GPU Sectored Locality (1/3): Coupling 128B-Line Tags with 32B Sectors [`1X: 29:38 - 30:33` | `1.5X: 19:46 - 20:22` | `2.5X: 11:51 - 12:13`]

**Examiner Question:** On Page 31, doesn't a thirty-one-line lane-ordering bound destabilize sub-four-kilobyte caches, and can you give a concrete trace where HRD's two-dimensional reuse tuple fails?

**Candidate Answer:** Theorem 2 explains both why realistic thirty-two-to-one-hundred-and-twenty-eight-kilobyte L1 caches are insensitive to lane ordering and why sub-four-kilobyte caches show a three-point spread. When an uncoalesced thirty-two-line gather straddles a tiny two-line cache cutoff, intra-warp lane order directly flips boundary evictions. To see why HRD fails on a two-line cache, touch sector A-zero, then B-zero, then C-zero, then A-two, and finally A-zero again. On the final A-zero touch, line A has depth zero and sector A-zero has distance three, so HRD falsely predicts a hit after C-zero evicted A.

## PDF Page 32 (Part I · Ch. 5 (GPUsim)) — Slide 31 / 101: GPU Sectored Locality (2/3): Coalesced Volume Clock & 5-Integer State [`1X: 30:34 - 31:26` | `1.5X: 20:23 - 20:57` | `2.5X: 12:14 - 12:34`]

**Examiner Question:** On Page 32, couldn't repeated hits to one hot line inflate your volume-time gap and predict a false miss, and how much host memory does your five-integer table need?

**Candidate Answer:** Comparing the maximum volume-time gap against average fill time is indeed an analytical approximation of Theorem 1 rather than an algebraic identity. If one warp hammered line B a hundred times in isolation between two touches to line A, volume time would grow without evicting line A. Across six hundred and twenty-five GPU workloads, round-robin warp interleaving prevents isolated single-line hammering, keeping mean curve error under half a percentage point. Because each unique line stores just five thirty-two-bit integers, even a one-hundred-and-twenty-eight-megabyte tensor footprint uses only twenty megabytes of host RAM, cleared each launch.

## PDF Page 33 (Part I · Ch. 5 (GPUsim)) — Slide 32 / 101: Worked Locality Trace (1/2): Sectored Cache Ways & 5-Integer State [`1X: 31:27 - 32:17` | `1.5X: 20:58 - 21:32` | `2.5X: 12:35 - 12:55`]

**Examiner Question:** On Page 33, on this two-line worked trace, what happens to the eleven-out-of-twelve hardware miss count if the coalescer reverses bundle three versus reversing bundle two?

**Candidate Answer:** Reversing bundle three so A-zero executes before C leaves the eleven-out-of-twelve hardware miss count completely unchanged. A-zero still hits at the top of the two-way stack, C evicts B, and bundle four still evicts both C and A before bundle five arrives. By contrast, reversing bundle two so A-one runs before B-zero leaves B in the most-recently-used slot and demotes A to the eviction slot. Bundle three's touch to C then evicts A just before A-zero arrives, flipping hardware misses from eleven out of twelve to twelve out of twelve, matching Theorem 2.

## PDF Page 34 (Part I · Ch. 5 (GPUsim)) — Slide 33 / 101: Worked Locality Trace (2/2): Footprint Inversion & Model Comparison [`1X: 32:18 - 33:14` | `1.5X: 21:32 - 22:09` | `2.5X: 12:55 - 13:18`]

**Examiner Question:** On Page 34, why does your interpolated miss ratio drop from ninety-two percent to eighty-nine percent on this trace, and why invert line footprint instead of sector footprint?

**Candidate Answer:** Hardware records eleven misses out of twelve accesses because only bundle three's touch to A-zero finds its parent tag and sector bit still resident. Because this toy trace has only nine line accesses, finite-window boundary math places interpolated fill time slightly above two, crediting a tiny fractional hit in bin two. On real GPU traces with tens of thousands of accesses, that short-trace boundary bias vanishes and error stays under half a percentage point. Inverting sector footprint at eight sectors would wrongly assume eight independent sector tags, reproducing flat thirty-two-byte reuse distance's twenty-five-point underestimate.

## PDF Page 35 (Part I · Ch. 5 (GPUsim)) — Slide 34 / 101: GPU Sectored Locality (3/3): Single-Pass 21-Size Miss-Ratio Curves [`1X: 33:15 - 34:11` | `1.5X: 22:10 - 22:47` | `2.5X: 13:18 - 13:40`]

**Examiner Question:** On Page 35, are your sub-point miss-curve errors measured against hardware Nsight Compute or a software stack, and doesn't SM120's flat tail dilute error?

**Candidate Answer:** On Page 35, miss-ratio curves are evaluated strictly against a software exact sectored LRU stack across identical coalesced streams, never against Nsight Compute. Hardware Nsight Compute validation is kept completely separate and compares only our fixed-capacity set-associative cache simulator against silicon counters. On Blackwell, nearly eighty-nine percent of per-launch L1 loads are genuine compulsory TMA or streaming misses because tile reuse stays in shared memory. To avoid diluting error across thirteen flat tail points, all headline tables report the stricter twelve-size L1 grid where error stays below half a point.

## PDF Page 36 (Part I · Ch. 5 (GPUsim)) — Slide 35 / 101: Microbenchmark Calibration & 625-Workload Benchmark Corpus [`1X: 34:12 - 35:09` | `1.5X: 22:48 - 23:26` | `2.5X: 13:41 - 14:04`]

**Examiner Question:** On Page 36, one quarter of your six hundred and twenty-five workloads are microbenchmarks. Did calibration leak into evaluation, and is your wave-tail cycle formula curve-fitted?

**Candidate Answer:** Our forty-two calibration probes are standalone clock-cycle assembly loops used once per GPU to read raw pipeline latencies before freezing every simulator parameter. The one hundred and fifty-four evaluation microbenchmarks come from SimBench stress suites and actually represent our hardest cohort, averaging around fifteen-percent throughput error. Removing all microbenchmarks and scoring only the four hundred and seventy-one real AI and scientific workloads lowers error below ten percent across suites. Our wave-tail term uses zero fitted weights, only grid size and four sub-cores, and Active IPC accuracy under ten percent does not use that term at all.

## PDF Page 37 (Part I · Ch. 5 (GPUsim)) — Slide 36 / 101: GPU Evaluation (1/6): Simulation Speedup & Skipped Stall Cycles [`1X: 35:10 - 36:06` | `1.5X: 23:27 - 24:04` | `2.5X: 14:04 - 14:26`]

**Examiner Question:** On Page 37, once you include four hours of NVBit tracing, when does GPUsim actually break even, and how much of your twenty-one-times speedup is just Rust versus stall-jumping?

**Candidate Answer:** One-time NVBit tracing takes around four hours per GPU, which is already twice as fast as a single seventeen-hour multi-pass hardware-profiler run on pass one. Against Accel-Sim and the MICRO 2025 simulator, all tools consume the exact same one-time NVBit trace, so GPUsim breaks even on the very first run. Regarding the twenty-one-times speedup, skipping eighty percent of idle stall cycles provides nearly a fivefold algorithmic step reduction across the full corpus. Flat timestamp state and pre-coalesced records in Rust contribute the remaining four-and-a-half-fold per-step speedup by eliminating seventy-six pipeline-array shifts every cycle.

## PDF Page 38 (Part I · Ch. 5 (GPUsim)) — Slide 37 / 101: GPU Evaluation (2/6): Online MRC Clock & Profiling Ablation [`1X: 36:07 - 37:12` | `1.5X: 24:04 - 24:48` | `2.5X: 14:27 - 14:53`]

**Examiner Question:** On Page 38, your coalesced volume clock cuts sector miss-curve error roughly fortyfold down below half a percentage point against exact sectored LRU. Why does request-count time fail so badly, and what sets that error floor?

**Candidate Answer:** Every curve on Page 38 is validated strictly against software exact sectored LRU across identical coalesced streams rather than hardware counters. Unit request-count clocks suffer seventeen-to-eighteen-percentage-point sector error because treating thirty-two-line warp scatters and single-line broadcasts as equal steps distorts tag eviction rates. Advancing our volume clock by exact coalesced line count per warp cuts sector error thirty-eight-fold on Ampere and forty-four-fold on Blackwell down below half a percentage point. That residual error sits right inside Theorem 2's intra-warp lane-ordering bound while adding just two-percent runtime overhead, versus a ten-to-twenty-fold slowdown for exact Olken stack trees.

## PDF Page 39 (Part I · Ch. 5 (GPUsim)) — Slide 38 / 101: GPU Evaluation (3/6): Fixed-Cache Hardware Mechanism Ablation [`1X: 37:13 - 38:21` | `1.5X: 24:49 - 25:34` | `2.5X: 14:53 - 15:21`]

**Examiner Question:** On Page 39, disabling write-validate, evict-first policy, or four-bit sector miss merging inflates silicon counter error to between forty-five and eighty-four percent. Did you tune any parameters per kernel, and why does Ampere L2 write error stay near twelve percent?

**Candidate Answer:** Every simulation on Page 39 runs with frozen per-architecture parameters calibrated once on microbenchmarks and zero per-kernel tuning across six hundred and twenty-five workloads. Standard CPU write-allocate rules fetch dead sectors on streaming GPU stores, inflating L2 read traffic by eighty-four percent until Jouppi write-validate is modeled. Likewise, ignoring compiler evict-first hints or four-bit sector miss-buffer merging mispredicts streaming eviction priority and concurrent warp coalescing by forty-five to sixty-one percent. Residual Ampere L2 write error stays near twelve percent because unfiltered hardware counters bundle runtime launch-descriptor flushes alongside user store instructions.

## PDF Page 40 (Part I · Ch. 5 (GPUsim)) — Slide 39 / 101: GPU Evaluation (4/6): Dynamic Silicon Counter & Locality Accuracy [`1X: 38:22 - 39:29` | `1.5X: 25:35 - 26:19` | `2.5X: 15:21 - 15:47`]

**Examiner Question:** On Page 40, why did your thesis dashboard interleave percent counter error and percentage-point curve error whereas your slides visually segregate them? Also, are your cache hit errors diluted by zero-hit streaming launches or counter crosswalks, or flattered outside like-for-like and DRAM scopes?

**Candidate Answer:** Our thesis dashboard shared one compact chart, whereas Page 40 isolates locality error on a dedicated axis and Pages 38 and 39 split exact-stack from silicon ablations. In Blackwell, seventy-four percent of global-load launches have zero L1 hits, yet across two thousand seven hundred nonzero-hit launches L1 hit error stays under two percent. Counters use microbenchmark-calibrated lookup rules, and on Ampere like-for-like L1 miss error is six percent versus twelve percent across all two hundred eighty-six workloads. Finally, our sub-ten-percent claim covers strictly the twelve modeled L1, L2, shared-memory, and throughput counters, scoping out OS page-table walks in DRAM counters.

## PDF Page 41 (Part I · Ch. 5 (GPUsim)) — Slide 40 / 101: GPU Evaluation (5/6): Cycle & IPC Parity and Error CDFs [`1X: 39:29 - 40:29` | `1.5X: 26:20 - 27:00` | `2.5X: 15:48 - 16:12`]

**Examiner Question:** On Page 41, why does SM120 Active IPC bend systematically below the diagonal above one instruction per cycle, and why were one hundred and five SM86 workloads unlocked?

**Candidate Answer:** That downward bend above one instruction per cycle reflects a genuine model simplification: our core models single-issue per sub-core rather than intra-sub-core dual-issue. On compute-dense kernels where warps co-issue address arithmetic or branches alongside math pipes in one cycle, single-issue slightly over-counts active cycles. On Ampere SM86, our earliest one hundred and five operator captures ran under dynamic boost clocks before we enforced locked clocks across all remaining Ampere and Blackwell runs. We kept both cohorts for transparency, while the nineteen-percent ninetieth-percentile elapsed tail comes from sub-microsecond single-wave launches sensitive to command-processor jitter.

## PDF Page 42 (Part I · Ch. 5 (GPUsim)) — Slide 41 / 101: GPU Evaluation (6/6): Per-Suite Accuracy & Clock-Lock Scope [`1X: 40:30 - 41:30` | `1.5X: 27:00 - 27:40` | `2.5X: 16:12 - 16:36`]

**Examiner Question:** On Page 42, flagship LLM suites like FlashInfer and CUTLASS reach fourteen-to-sixteen-percent IPC error, higher than simpler operators. What specific physical mechanisms drive that gap?

**Candidate Answer:** In standard operator graphs, multi-hundred-cycle L2 and DRAM stalls dominate runtime, where our sectored cache and scoreboard model stays within a few percent of silicon. Deeply software-pipelined CUTLASS TMA GEMMs and FlashInfer attention kernels hide over eighty percent of DRAM latency behind asynchronous tile overlap. Once memory latency is hidden, cycle count becomes sensitive to second-order effects we simplified for speed: dual-issue, background TMA bank stealing, barrier jitter, and L2 prefetching. Even so, median CUTLASS throughput error stays near nine percent while running over twenty times faster than cycle-stepped simulation.

## PDF Page 43 (Part I · Ch. 5 (GPUsim)) — Slide 42 / 101: Limitations: Async-Overlapped Kernels & Architectural Scope [`1X: 41:31 - 42:32` | `1.5X: 27:41 - 28:21` | `2.5X: 16:36 - 17:01`]

**Examiner Question:** On Page 43, datacenter Hopper and Blackwell clusters copy across SMs in thirty cycles via distributed shared memory, bypassing L2. Doesn't that break your two-hundred-cycle parallel lookahead window?

**Candidate Answer:** A flat chip-wide two-hundred-cycle barrier would indeed violate causality if two cores exchanged cluster shared memory in thirty cycles. However, distributed shared memory is hardware-restricted to co-scheduled thread-block clusters inside one graphics processing cluster of eight to sixteen cores. Conservative parallel simulation therefore extends cleanly via a two-tier window: thirty-cycle synchronization inside active clusters and two-hundred-cycle synchronization across clusters, with warpgroup scoreboards handling tensor memory. Sweeping longer fixed-pipe math latencies without recompiling binaries only requires adding lightweight register-dependency timestamps alongside our existing variable-latency scoreboards.

## PDF Page 44 (Part I · Ch. 5 (GPUsim)) — Slide 43 / 101: Part I Summary & Transition to Memory & CPU Simulation [`1X: 42:33 - 43:41` | `1.5X: 28:22 - 29:07` | `2.5X: 17:01 - 17:28`]

**Examiner Question:** On Page 44, GPUsim achieves twenty-one-times speedup and sub-half-point cache-curve error with zero machine learning. Why can't that exact next-event and volume-clock design solve Parts II and III directly?

**Candidate Answer:** Next-event stall jumping exploits two GPU-specific properties: observable SASS binary traces and synchronized in-order warp stalls across nearly eighty percent of active SM cycles. In Part II, corporate IP firewalls forbid exporting raw memory traces at all, requiring a generative model anchored to an explicit LRU stack to synthesize privacy-safe proxies. In Part III, speculative five-hundred-and-twelve-entry reorder buffers overlap hits under misses continuously instead of stalling idle, spending over eighty percent of long slices inside redundant steady-state loops. Crossing into memory hierarchies and out-of-order CPUs therefore shifts our acceleration target from skipping idle simulator clocks to synthesizing compact traces and pruning redundant loop plateaus.

## PDF Page 45 (Part II · Ch. 3 (Tab-RD)) — Slide 44 / 101: Memory Workload Synthesis Using Generative AI [`1X: 43:42 - 44:38` | `1.5X: 29:08 - 29:46` | `2.5X: 17:29 - 17:51`]

**Examiner Question:** On Page 45, if ninety-five percent of reuses overwrite GPT-2's address from a deterministic 1970 LRU stack, what is the six-layer GPT-2 model actually contributing over fast CPU histograms?

**Candidate Answer:** The sixty-four-entry LRU stack enforces exact sixty-four-byte block identity only after a stack depth has been chosen. Predicting which exact stack depth occurs at every step, jointly conditioned on read-or-write type, request size, program counter, and prior rows, comes entirely from GPT-2 self-attention. If independent CPU histograms captured those sequential correlations, STM and HRD would match our L1 accuracy. Instead, conditioning stack-depth generation through GPT-2 cuts active L1 miss-curve error more than sixfold compared to both statistical baselines.

## PDF Page 46 (Part II · Ch. 3 (Tab-RD)) — Slide 45 / 101: Scope: Early Architectural Simulation Before RTL Design [`1X: 44:39 - 45:39` | `1.5X: 29:46 - 30:26` | `2.5X: 17:52 - 18:16`]

**Examiner Question:** On Page 46, you position Tab-RD for sweeping hundreds of cache and DRAM designs. Since Tab-RD fixes sixty-four-byte blocks, a sixty-four-line stack cap, and constant unit request spacing, which hardware knobs stay valid?

**Candidate Answer:** Tab-RD accurately supports sweeping sixty-four-byte-line cache capacities within the four-kilobyte active knee, set associativity, writeback buffers, and DRAM queueing under heavy miss traffic. Accuracy degrades when sweeping capacities well beyond four kilobytes on tiled loops, where deeper reuses fall back to raw GPT-2 digits. Constant one-instruction request spacing can also over-pack sparse misses on compute-heavy loops when tuning burst-sensitive DRAM schedulers. Finally, non-sixty-four-byte cache lines and hardware stride prefetchers require multi-scale locality tracking or full instruction traces from Part III.

## PDF Page 47 (Part II · Ch. 3 (Tab-RD)) — Slide 46 / 101: Motivation: Trace Privacy and Simulation Speed in Memory Design [`1X: 45:40 - 46:34` | `1.5X: 30:27 - 31:03` | `2.5X: 18:16 - 18:38`]

**Examiner Question:** On Page 47, you state no raw addresses are exported, yet cold misses still emit GPT-2-sampled training addresses, and gem5 replay ignores the program-counter column. Why train on program counters at all?

**Candidate Answer:** No raw address export on Page 47 means the verbatim ten-million-row reference trace never crosses the firewall. However, because cold steps sample from GPT-2's learned address distribution, applying a random page-aligned offset before export is advisable to mask raw virtual ranges completely. Even though unprefetched gem5 replay ignores the program counter, keeping it inside every training row is vital during generation. Knowing which static load or store instruction fired strongly conditions whether the next access hits near the top of the stack or misses cold.

## PDF Page 48 (Part II · Ch. 3 (Tab-RD)) — Slide 47 / 101: Limitation of Traditional Statistical Trace Synthesis [`1X: 46:35 - 47:31` | `1.5X: 31:03 - 31:41` | `2.5X: 18:38 - 19:00`]

**Examiner Question:** On Page 48, you critique statistical models for breaking timestamp-to-address coupling, yet Tab-RD drops the instruction counter completely, and you omit Mocktails from your gem5 benchmarks. How do you justify both choices?

**Candidate Answer:** Candidly, Tab-RD does trade away variable inter-request arrival gaps in order to eliminate cumulative timestamp noise and shorten token sequences. When we kept the raw eight-digit counter in Tab-IC, timestamp jumps drained memory queues empty and hurt cache locality severely. Replacing cumulative counters with compact log-quantized arrival deltas is a natural next step documented in Chapter 6. As for Mocktails, it synthesizes post-cache system-on-chip memory transactions without program counters, so STM and HRD are the direct baselines for core-to-L1 synthesis.

## PDF Page 49 (Part II · Ch. 3 (Tab-RD)) — Slide 48 / 101: Representing a Memory Trace as a Discrete Tabular Sequence [`1X: 47:32 - 48:26` | `1.5X: 31:41 - 32:17` | `2.5X: 19:01 - 19:22`]

**Examiner Question:** On Page 49, a six-layer GPT-2 context window of one thousand and twenty-four tokens holds fewer than fifty trace rows. How can Tab-RD capture cache reuses separated by hundreds of intervening requests?

**Candidate Answer:** That fifty-row attention horizon explains exactly why pure address generation in Tab-Base fails on medium-range cache hits while Tab-RD succeeds. Once an earlier touch to a cache block scrolls past fifty rows, Tab-Base has zero attention access to the address digits it generated earlier. In Tab-RD, GPT-2 never needs to look back hundreds of rows to copy an old byte address. GPT-2 only predicts the integer stack depth from local program-counter context, while our external sixty-four-entry LRU stack persists across all one million rows.

## PDF Page 50 (Part II · Ch. 3 (Tab-RD)) — Slide 49 / 101: Two Requirements for Accurate Memory Timing: Spacing and Locality [`1X: 48:26 - 49:26` | `1.5X: 32:18 - 32:57` | `2.5X: 19:23 - 19:46`]

**Examiner Question:** On Page 50, physical DDR3 access takes tens of nanoseconds, yet your reference gem5 read latency exceeds thirty-two microseconds, and your size and workload geometric means do not match. Why?

**Candidate Answer:** Unlike a closed-loop CPU that stalls fetch when reorder buffers fill, Part II uses an open-loop gem5 trace injector to stress memory queues directly. In tiny L1 caches where miss rates are high, requests arrive faster than DDR3 service bandwidth and build up microsecond-scale queueing backlogs. Regarding the two geometric means, four-to-sixteen-kilobyte L1 caches drop to zero recurring misses and two-microsecond cold-burst latency. Averaging across cache sizes arithmetically per benchmark before taking a twelve-workload geometric mean weights that bimodal step differently than taking geometric means per size.

## PDF Page 51 (Part II · Ch. 3 (Tab-RD)) — Slide 50 / 101: Why Predicting Raw Instruction Counts Causes Timing and Cache Errors [`1X: 49:27 - 50:27` | `1.5X: 32:58 - 33:38` | `2.5X: 19:47 - 20:11`]

**Examiner Question:** On Page 51, you report twenty-three-percent workload latency error for Tab-IC, yet in Thesis Table 3 across cache sizes, Tab-IC's geometric-mean latency sits within four percent of Reference. Why doesn't that make Tab-IC accurate?

**Candidate Answer:** Inspecting Table 3 row by row shows that Tab-IC's close eight-size geometric mean is purely an opposite-sign cancellation artifact. Across small caches from one hundred and twenty-eight bytes to two kilobytes, Tab-IC understates latency by up to thirty percent because stretched timestamps drain DRAM queues. Then at four to sixteen kilobytes, Tab-IC overstates latency by nearly seventy percent because single-digit address errors trigger false DRAM misses. Multiplying five large underestimates with three large overestimates cancels out algebraically, even though Tab-IC misses every single cache size.

## PDF Page 52 (Part II · Ch. 3 (Tab-RD)) — Slide 51 / 101: Why Predicting Raw Byte Addresses Alone Loses Cache Locality [`1X: 50:28 - 51:24` | `1.5X: 33:39 - 34:16` | `2.5X: 20:11 - 20:34`]

**Examiner Question:** On Page 52, your Tab-Base curve still drops to zero L1 misses at four kilobytes, while Tab-RD uses a fully associative stack on a two-way cache. How do you explain both?

**Candidate Answer:** On stationary small-footprint benchmarks, GPT-2 concentrates probability mass on the program's active block prefixes, scrambling short-range order while staying inside sixty-four blocks. Once stationary benchmarks hit zero misses at four kilobytes, the cross-benchmark geometric mean collapses to zero even though larger workloads like GCC still miss heavily. As for set associativity, we avoid per-set stacks because tying synthesis to one set count would break multi-size cache sweeps. Replaying exact block sequences in recency order already matches gem5's two-way set-associative L1 within two percentage points.

## PDF Page 53 (Part II · Ch. 3 (Tab-RD)) — Slide 52 / 101: Root Cause 1: Decimal Address Digits Do Not Align with 64-Byte Lines [`1X: 51:25 - 52:17` | `1.5X: 34:17 - 34:51` | `2.5X: 20:34 - 20:55`]

**Examiner Question:** On Page 53, decimal digits misalign with sixty-four-byte cache boundaries because one hundred is not a power of two. Wouldn't converting addresses to hexadecimal or splitting block ID and byte offset fix that immediately?

**Candidate Answer:** Splitting an address into hexadecimal tokens or separate block-ID and byte-offset columns removes base-ten boundary misalignment cleanly. However, it still fails to rescue pure neural generation for two deeper reasons. First, a cache block ID is still a wide multi-digit identifier where mispredicting any single digit jumps to a cold cache block. Second, block reuses separated by more than fifty requests still fall outside GPT-2's context window unless anchored by an external LRU stack.

## PDF Page 54 (Part II · Ch. 3 (Tab-RD)) — Slide 53 / 101: Root Cause 2: Cross-Entropy Loss Treats Every Address Digit Equally [`1X: 52:18 - 53:08` | `1.5X: 34:52 - 35:26` | `2.5X: 20:55 - 21:15`]

**Examiner Question:** On Page 54, uniform cross-entropy over eleven address digits is misaligned with cache hits. Why does Tab-RD still generate all eleven address digits when ninety-five percent get overwritten?

**Candidate Answer:** In our MEMSYS implementation, REaLTabFormer enforces a fixed rectangular column schema across every row of the table. We retained the eleven-digit address column to provide program-counter-conditioned seed addresses whenever the model predicts a cold access beyond stack depth sixty-four. You are completely right that decoding eleven address tokens on the ninety-five percent of rows served by the stack wastes nearly half our token budget. Reordering the row to predict stack depth first and decoding an address only on cold misses would cut generation tokens nearly in half.

## PDF Page 55 (Part II · Ch. 3 (Tab-RD)) — Slide 54 / 101: Using LRU Reuse Distance for Address-Independent Cache Locality [`1X: 53:09 - 54:00` | `1.5X: 35:26 - 36:00` | `2.5X: 21:16 - 21:36`]

**Examiner Question:** On Page 55, you state stack reuse distance is shift-invariant and guarantees cache hits whenever depth is at most cache size. Doesn't unaligned heap padding or two-way set conflicts break that exact equivalence?

**Candidate Answer:** Both qualifications are mathematically important. Exact shift invariance holds for cache-line-aligned relocations, such as four-kilobyte operating-system virtual-to-physical paging and address-space layout randomization. Sub-line heap shifts of sixteen bytes can nudge elements across sixty-four-byte boundaries while preserving loop temporal reuse. Likewise, Mattson's hit equivalence is exact for fully associative LRU caches, and our gem5 experiments then validate how closely that invariant tracks two-way and eight-way caches.

## PDF Page 56 (Part II · Ch. 3 (Tab-RD)) — Slide 55 / 101: Example: Tracking 64-Byte Block Reuse Distance Across Requests [`1X: 54:01 - 54:52` | `1.5X: 36:01 - 36:35` | `2.5X: 21:36 - 21:57`]

**Examiner Question:** On Page 56, GPT-2 predicts reuse distance at the end of each row after sampling a noisy byte address, and stack correction runs only in post-processing. Doesn't that create training-versus-inference exposure bias?

**Candidate Answer:** Yes, that intra-row causal ordering is a real exposure bias in our fixed-column implementation. On eleven of our twelve benchmarks, reuse distance stays accurate because request size and program counter sit right before it and anchor local access behavior. However, on our chess benchmark deepsjeng, where operation, size, and program counter stay constant across a linear sweep, noisy address tokens cause GPT-2 to default to infinite depth. Moving reuse distance ahead of the address column eliminates that exposure bias directly.

## PDF Page 57 (Part II · Ch. 3 (Tab-RD)) — Slide 56 / 101: Why Track Reuse Distance Up to 64 Cache Blocks? [`1X: 54:53 - 55:50` | `1.5X: 36:35 - 37:14` | `2.5X: 21:57 - 22:20`]

**Examiner Question:** On Page 57, ninety-five-percent reuse coverage excludes cold misses, and stencil codes like bwaves and lbm exceed eighty-seven-percent coverage yet still show high L1 miss rates in Table 3. Why?

**Candidate Answer:** Across our eleven post-startup benchmarks, compulsory cold misses represent well under one-tenth of a percent of requests, and share one two-digit sentinel token with depths beyond sixty-four. As for three-dimensional stencil codes like bwaves and lbm, their reuses cluster between eight and sixty-four blocks with almost zero immediate MRU hits. Because our eight-size sweep starts at tiny two-line and four-line caches, even the ground-truth trace misses heavily at those smallest sizes. Even with their five-to-twelve-percent tail beyond sixty-four blocks, Tab-RD still beats HRD on three of those four scientific workloads.

## PDF Page 58 (Part II · Ch. 3 (Tab-RD)) — Slide 57 / 101: Shorter Token Sequences Reduce Training and Generation Time [`1X: 55:51 - 56:48` | `1.5X: 37:14 - 37:52` | `2.5X: 22:20 - 22:43`]

**Examiner Question:** On Page 58, Tab-RD spends nearly three hours on an A100 GPU, whereas replaying all eight L1 cache sizes in gem5 takes under half an hour on a CPU. When does Tab-RD actually break even?

**Candidate Answer:** For a small eight-point in-house cache sweep, running gem5 directly or using fifty-five-second HRD on a CPU is definitely faster end to end. Tab-RD's nearly three-hour GPU cost is justified first by cross-company sharing, where privacy rules forbid exporting the raw ten-million-request trace at all. Second, when external architects sweep hundreds of cache, miss-buffer, and DRAM controller combinations, ten-times-faster replay breaks even around sixty to one hundred gem5 runs. Chapter 6 also outlines cross-workload pre-training and low-rank adaptation to cut synthesis cost down to minutes.

## PDF Page 59 (Part II · Ch. 3 (Tab-RD)) — Slide 58 / 101: End-to-End Memory Trace Synthesis and Evaluation Workflow [`1X: 56:49 - 57:46` | `1.5X: 37:53 - 38:30` | `2.5X: 22:44 - 23:06`]

**Examiner Question:** On Page 59, comparing a one-million-request synthetic trace directly against a ten-million-request reference trace gives cold misses ten times more weight in the L2 cache. Does that distort L2 evaluation?

**Candidate Answer:** In small L1 caches up to two kilobytes, warmup takes fewer than one hundred requests, so cold-start distortion is negligible. At four-to-sixteen-kilobyte L1 sizes, gem5's local L2 miss ratio divides L2 cold misses by L1 cold misses, which cancels length scaling near one. Across the twelve-benchmark L2 average, however, our ten-times-shorter window and out-of-stack cold samples do raise L2 miss ratio by eighteen percent over Reference. Also, to state Stage 4 precisely, zero IP exposure means zero export of raw binaries or logs rather than zero statistical information.

## PDF Page 60 (Part II · Ch. 3 (Tab-RD)) — Slide 59 / 101: Reconstructing Byte Addresses from Predicted Reuse Distance [`1X: 57:46 - 58:37` | `1.5X: 38:31 - 39:04` | `2.5X: 23:07 - 23:27`]

**Examiner Question:** On Page 60, when GPT-2 predicts an out-of-stack cold miss on Path 0, what if its sampled byte address accidentally matches a block already sitting inside your sixty-four-entry LRU stack?

**Candidate Answer:** Our reconstruction stack tracks strictly unique sixty-four-byte block IDs, so if a Path 0 block already sits in the stack, we promote it without creating duplicates. However, our MEMSYS post-processor did not rejection-sample Path 0 addresses to force them outside the current sixty-four-block stack. That occasional accidental stack hit explains why Tab-RD slightly under-predicts L1 miss rates on compact benchmarks like perlbench and imagick. Adding a simple check to resample cold blocks outside the active sixty-four-slot stack is a clean two-line refinement.

## PDF Page 61 (Part II · Ch. 3 (Tab-RD)) — Slide 60 / 101: Experimental Setup: SPEC CPU2017 Benchmarks and Cache Hierarchy [`1X: 58:38 - 59:33` | `1.5X: 39:05 - 39:42` | `2.5X: 23:27 - 23:49`]

**Examiner Question:** On Page 61, why evaluate a legacy two-way L1 cache with DDR3 memory using a single random seed, and why skip a fixed ten billion instructions instead of using SimPoint?

**Candidate Answer:** We chose two-way associativity so tiny power-of-two capacities down to one hundred and twenty-eight bytes, which hold just two cache lines, remain well-defined in gem5. Modern twelve-way forty-eight-kilobyte caches and DDR5 memory are then evaluated thoroughly in Part III. Each method synthesized one million-request trace replayed deterministically across ninety-six gem5 runs, though multi-seed generation variance was not tabulated. Finally, fast-forwarding a blind ten billion instructions left deepsjeng inside board startup, and we kept that outlier intact rather than cherry-picking windows.

## PDF Page 62 (Part II · Ch. 3 (Tab-RD)) — Slide 61 / 101: L1 Cache Miss-Ratio Curves and Error Across Cache Sizes [`1X: 59:34 - 1:00:32` | `1.5X: 39:42 - 40:21` | `2.5X: 23:49 - 24:13`]

**Examiner Question:** On Page 62, your suite-level L1 miss-curve error is two percentage points, yet per-benchmark error on the next slide is fourteen to twenty points. Is cross-benchmark sign cancellation helping this curve, and why does HRD miss so badly?

**Candidate Answer:** Yes, taking a cross-benchmark geometric mean per cache size allows slight under-predictions on perlbench and imagick to partially offset over-predictions on GCC and bwaves. That exact sign offset is why we immediately show all twelve unaveraged per-benchmark bars on the very next slide. As for why HRD over-predicts small-L1 misses by twelve percentage points despite profiling sixty-four-byte blocks, HRD generates addresses top-down from coarse four-kilobyte page buckets. Splitting read and write streams and switching page buckets introduces artificial short-range block jumps that inflate small-cache misses.

## PDF Page 63 (Part II · Ch. 3 (Tab-RD)) — Slide 62 / 101: L1 Cache Miss-Ratio Error Across Individual SPEC CPU2017 Benchmarks [`1X: 1:00:33 - 1:01:27` | `1.5X: 40:22 - 40:58` | `2.5X: 24:13 - 24:35`]

**Examiner Question:** On Page 63, in deepsjeng's four-byte linear sweep, fifteen out of every sixteen accesses have stack depth one. Why didn't GPT-2 learn that simple sixteen-step rhythm in the reuse-distance column?

**Candidate Answer:** That paradox comes straight from our intra-row column order: operation, byte address, size, program counter, and finally reuse distance. Inside deepsjeng's board-init sweep, operation, four-byte size, and program counter stay completely identical on every single row. Only the byte address modulo sixty-four tells GPT-2 which sixteenth write crosses into a fresh cache block. Because novel sweeping addresses push GPT-2 out of distribution at generation time, those garbled address tokens cause the reuse-distance head to predict cold misses almost every step.

## PDF Page 64 (Part II · Ch. 3 (Tab-RD)) — Slide 63 / 101: L2 Cache Miss-Ratio Accuracy and L1 Cache Filtering [`1X: 1:01:28 - 1:02:26` | `1.5X: 40:59 - 41:37` | `2.5X: 24:35 - 24:58`]

**Examiner Question:** On Page 64, isn't HRD's ninety-seven-percent local L2 error at four kilobytes just a near-zero denominator artifact, and doesn't CPU-based STM actually match or beat Tab-RD on L2 error?

**Candidate Answer:** Yes on both points, and we highlight that denominator physics explicitly in Section 3 of the thesis. At four-kilobyte L1, recurring misses drop near zero, so a tiny one-in-a-thousand L1 miss leak in HRD dominates the local L2 ratio even though global DRAM traffic stays tiny. Likewise, STM matches our eighteen-percent twelve-benchmark L2 filtering error in four minutes on a CPU because ten-million-request windows fit inside a quarter-megabyte L2. Tab-RD's decisive win over STM is cutting L1 miss-curve error nearly sevenfold while avoiding STM's latency collapse on deepsjeng.

## PDF Page 65 (Part II · Ch. 3 (Tab-RD)) — Slide 64 / 101: Memory Read-Latency Error Across Cache Sizes and Benchmarks [`1X: 1:02:26 - 1:03:28` | `1.5X: 41:38 - 42:19` | `2.5X: 24:59 - 25:23`]

**Examiner Question:** On Page 65, you narrowed the small-cache bracket to one kilobyte, while HRD beats Tab-RD on overall twelve-benchmark read latency despite seventy-seven-percent L1 miss error. What explains that reversal?

**Candidate Answer:** Across the full one-hundred-and-twenty-eight-byte to two-kilobyte active bracket, Tab-RD still holds a slight latency edge over HRD, though two-kilobyte error rises near the working-set knee. Across all twelve workloads and larger four-to-sixteen-kilobyte caches, HRD is candidly closer on aggregate read latency: four percent error versus twelve percent for Tab-RD. Almost all of HRD's excess L1 misses hit in fast ten-cycle L2 SRAM rather than DRAM, so they barely move microsecond-scale latency. Meanwhile, Tab-RD's unit request spacing and five-percent out-of-stack tail send occasional cold bursts to DDR3 queues at larger cache sizes.

## PDF Page 66 (Part II · Ch. 3 (Tab-RD)) — Slide 65 / 101: Workload Limitations: Cache Tiling, Strides, and Compute Overlap [`1X: 1:03:29 - 1:04:25` | `1.5X: 42:19 - 42:57` | `2.5X: 25:24 - 25:46`]

**Examiner Question:** On Page 66, when cold store addresses scatter across blocks on out-of-stack steps, doesn't that also multiply dirty writebacks, and where specifically does Tab-RD fail on non-LRU replacement?

**Candidate Answer:** Yes, scattering cold store addresses amplifies both write-allocate fetches and dirty writeback evictions in the DDR3 write queue. We see that directly on deepsjeng, where scattered four-byte writes saturate gem5's eight writeback buffers and inflate read latency by over fifty percent. Regarding non-LRU policies, within a tight sixty-four-block working set our reconstructed stream actually replays cleanly through pseudo-LRU or FIFO caches. Where our sixty-four-slot LRU stack breaks non-LRU policies is scan resistance, since a hundred-block streaming scan flushes hot blocks past slot sixty-four.

## PDF Page 67 (Part II · Ch. 3 (Tab-RD)) — Slide 66 / 101: Scope Boundary, Synthesis Cost, and Motivation for Part III (Chapter 4) [`1X: 1:04:26 - 1:05:23` | `1.5X: 42:57 - 43:36` | `2.5X: 25:46 - 26:09`]

**Examiner Question:** On Page 67, your decision table recommends Tab-RD only for single-threaded workloads with working sets under four kilobytes and no prefetchers. Isn't that commercial sweet spot quite narrow today?

**Candidate Answer:** Candidly, our MEMSYS prototype with a sixty-four-block cap and per-trace fine-tuning is a foundational proof of concept rather than a turnkey server-LLC generator. Its core scientific contribution was proving why language models break binary cache locality and showing how an explicit recency stack restores it. Scaling Tab-RD to megabyte server workloads requires hierarchical page-and-line stacks, quantized arrival-time and stride tokens, and cross-workload pre-training. Also, where Page 67 notes zero training time for VitaBeta, that refers to zero neural weight updates, since Stage 1 still runs one baseline pass.

## PDF Page 68 (Part II · Ch. 3 (Tab-RD)) — Slide 67 / 101: Part II Summary: Memory Workload Synthesis (Tab-RD) [`1X: 1:05:24 - 1:06:23` | `1.5X: 43:36 - 44:15` | `2.5X: 26:10 - 26:33`]

**Examiner Question:** On Page 68, your summary chart highlights four active-regime metrics against HRD while omitting synthesis runtime and full-suite latency where HRD or STM win. When should an architect still pick HRD or STM?

**Candidate Answer:** Tab-RD complements analytical generators rather than replacing them everywhere, which is why we presented all synthesis-cost and latency trade-offs on earlier slides. Architects should choose HRD or STM for rapid under-five-minute CPU prototyping, pure linear initialization sweeps, or coarse latency checks above four kilobytes. Architects should choose Tab-RD when multi-column attribute correlation and active L1 miss-curve accuracy matter under strict cross-company privacy barriers. Once inside an organization where real binaries are available, Part III eliminates per-trace generative training altogether.

## PDF Page 69 (Part III · Ch. 4 (VitaBeta)) — Slide 68 / 101: Intra-Region CPU Trace Pruning (VitaBeta) [`1X: 1:06:24 - 1:07:14` | `1.5X: 44:16 - 44:50` | `2.5X: 26:34 - 26:54`]

**Examiner Question:** On Page 69, you describe VitaBeta as hardware-independent trace pruning, yet Stage 1 collects retirement rates on one specific out-of-order CPU core. How portable is a pruned trace in practice?

**Candidate Answer:** We separate portability of our pre-trained model from portability of a single pruned trace. Because locality features and standardized retirement rates are dimensionless, one pre-trained neural model transfers across unseen benchmark suites without retraining. A single pruned trace transfers directly across hardware prefetchers and nearby cache sizes, preserving design rankings up to ten-times compression. However, changing core issue width, reorder-buffer depth, or the instruction set requires running one fresh Stage 1 profiling pass.

## PDF Page 70 (Part III · Ch. 4 (VitaBeta)) — Slide 69 / 101: Motivation: Pre-RTL CPU Exploration & Portable Trace Pruning [`1X: 1:07:15 - 1:08:05` | `1.5X: 44:50 - 45:23` | `2.5X: 26:54 - 27:14`]

**Examiner Question:** On Page 70, analytical surrogates like Concorde already accept cache and core knobs as inputs, while VitaBeta still runs a profiling pass per trace. How do the two approaches compare?

**Candidate Answer:** Parameterized surrogates like Concorde estimate scalar throughput across pre-defined knobs after large training campaigns, making them complementary to our approach. However, a scalar regressor cannot execute newly written C plus plus logic for an unseen prefetcher or report detailed cache-miss telemetry. By zero training, we mean zero neural weight updates on unseen programs, though Stage 1 still runs one no-prefetch pass per region. That upfront pass breaks even as soon as an architect compares two or more memory designs.

## PDF Page 71 (Part III · Ch. 4 (VitaBeta)) — Slide 70 / 101: Background: Region-Level Sampling From SimPoint to LoopPoint [`1X: 1:08:06 - 1:08:50` | `1.5X: 45:24 - 45:54` | `2.5X: 27:14 - 27:32`]

**Examiner Question:** On Page 71, if VitaBeta drops eighty percent of a fast steady loop while keeping slow phase transitions without re-weighting SimPoint clusters, why doesn't region throughput skew too low?

**Candidate Answer:** Purely keeping stall spikes with zero steady-state instructions would indeed bias cumulative region throughput downward. Two mechanisms in Stage 3 and Stage 4 prevent spike-only selection in practice. Symmetric windows around every change point retain both the exit plateau of the old loop and the warmed plateau of the new phase. Binary search then widens those windows to fill the instruction budget, keeping mean throughput error near five percent at ten-times compression.

## PDF Page 72 (Part III · Ch. 4 (VitaBeta)) — Slide 71 / 101: Core Insight: Ordered Phase-Transition Windows Inside Each Slice [`1X: 1:08:51 - 1:09:41` | `1.5X: 45:54 - 46:27` | `2.5X: 27:32 - 27:52`]

**Examiner Question:** On Page 72, splicing kept windows together jumps abruptly across millions of skipped instructions on unmodified ChampSim. Why doesn't that jump corrupt registers or thrash large streaming caches?

**Candidate Answer:** Trace-driven ChampSim pre-records every virtual memory address and branch outcome in the trace file, so skipping instructions never causes functional crashes. False register dependencies across a splice drain within one reorder-buffer window, keeping branch-prediction error well below one percent. On streaming loops whose working set exceeds the last-level cache, skipping iterations can rotate cache tags out of phase with the next window. That tag rotation explains why large-footprint streaming solvers represent our worst-case outliers at ten-times compression.

## PDF Page 73 (Part III · Ch. 4 (VitaBeta)) — Slide 72 / 101: Where Our Ideas Come From: Recovering Stalls & Isolating Phase Shifts [`1X: 1:09:42 - 1:10:31` | `1.5X: 46:28 - 47:01` | `2.5X: 27:53 - 28:12`]

**Examiner Question:** On Page 73, since Stage 1 already computes Mattson stack reuse distance, why spend over three hours profiling an out-of-order core instead of segmenting reuse distance directly?

**Candidate Answer:** Purely functional stack reuse distance tracks single-level data recency, which misses three major sources of out-of-order CPU stalls. Independent cache misses overlapped across sixteen miss buffers have very different throughput impact than serialized pointer-chasing misses with identical reuse distance. Functional data locality also misses instruction-cache misses, branch-misprediction flushes, and DRAM bank conflicts. Anchoring segmentation to observed retirement rates weights locality shifts by whether they actually stall the out-of-order pipeline.

## PDF Page 74 (Part III · Ch. 4 (VitaBeta)) — Slide 73 / 101: Steady-State Loop Redundancy in 602.gcc [`1X: 1:10:32 - 1:11:21` | `1.5X: 47:01 - 47:34` | `2.5X: 28:13 - 28:32`]

**Examiner Question:** On Page 74, your two GCC plots come from different instruction intervals, and the data-cache plot ignores recurring eight-percent miss swings in the middle. Why are no phase boundaries placed there?

**Candidate Answer:** Those two GCC plots highlight representative data-cache and instruction-cache regions from Chapter 4 rather than the exact same instruction span. When both cache levels shift inside one region, both stalls depress retirement rate and get captured on the unified stall trajectory. In the middle of the data-cache plot, those moderate eight-percent L1 misses hit in the fast L2 cache and hide behind out-of-order execution. Because retirement throughput stays stationary across that loop, our detector rightly keeps it as one steady phase.

## PDF Page 75 (Part III · Ch. 4 (VitaBeta)) — Slide 74 / 101: Warm Steady-State Loops vs. Phase Transitions [`1X: 1:11:22 - 1:12:11` | `1.5X: 47:34 - 48:07` | `2.5X: 28:33 - 28:52`]

**Examiner Question:** On Page 75, spatial prefetchers like Bingo commit footprint patterns to history tables mainly upon cache eviction. If you skip nine hundred steady loop iterations, how does Bingo finish training?

**Candidate Answer:** Bingo flushes its spatial accumulation table into pattern history whenever incoming cache lines evict older regions. Phase transitions are the exact moments where fresh working sets enter and trigger burst evictions, populating Bingo's history table inside our kept windows. During a cache-resident steady loop, lines stay warm without evicting spatial regions, so very few new pattern transfers occur anyway. Across all one hundred and twenty-six traces at ten-times compression, Bingo's speedup error stays near one-and-a-half percent.

## PDF Page 76 (Part III · Ch. 4 (VitaBeta)) — Slide 75 / 101: Why Instruction Filtering Gives < 1.08× Speedup [`1X: 1:12:12 - 1:13:03` | `1.5X: 48:08 - 48:42` | `2.5X: 28:53 - 29:13`]

**Examiner Question:** On Page 76, Constable is a hardware energy-saving mechanism rather than a trace pruner, and you dropped under nine percent of instructions. Could more aggressive instruction filtering achieve higher speedup?

**Candidate Answer:** Constable was indeed designed to save silicon energy rather than speed up software simulation, which is the exact contrast this experiment quantifies. Even when dropping under nine percent of instructions, deleting individual loads breaks producer-consumer scheduling chains and pushes throughput error toward six percent. More fundamentally, memory loads and stores make up barely a quarter of dynamic instructions, while arithmetic and branches make up the rest. Even deleting every single memory instruction could never reach two-times trace compression, while destroying memory timing completely.

## PDF Page 77 (Part III · Ch. 4 (VitaBeta)) — Slide 76 / 101: Why Million-Instruction Sub-Sampling Hurts Accuracy [`1X: 1:13:04 - 1:13:56` | `1.5X: 48:43 - 49:17` | `2.5X: 29:14 - 29:34`]

**Examiner Question:** On Page 77, Re-SimPoint suffers over twenty-five percent error because each million-instruction slice gets only fifty thousand warmup instructions. Wouldn't continuous functional cache warming fix that baseline?

**Candidate Answer:** Continuous functional warming, as in SMARTS, would certainly eliminate most of that cold-cache miss inflation. Here Re-SimPoint specifically tests pure trace-file sub-sampling on unmodified ChampSim without attaching a full-program emulator or storing dozens of cache checkpoints. Even if we lengthened warmup inside ChampSim, refilling a two-megabyte cache before fifty short slices would double simulated instructions and halve speedup. Keeping ordered transition windows preserves both warm caches and trained prefetcher tables with zero separate warmup slices.

## PDF Page 78 (Part III · Ch. 4 (VitaBeta)) — Slide 77 / 101: Preserving Warm State With Transition Windows [`1X: 1:13:57 - 1:14:48` | `1.5X: 49:18 - 49:52` | `2.5X: 29:35 - 29:55`]

**Examiner Question:** On Page 78, the opening compilation burst on GCC consumes three-quarters of your ten-percent budget, while the skipped loop still has five-percent L1 misses. Is hardware state truly unchanged across that skip?

**Candidate Answer:** Hardware state across that skipped loop stays invariant at the macro working-set level rather than identical tag for tag. When a loop exceeds the forty-eight-kilobyte L1 cache but fits in the half-megabyte L2 cache, iterations cycle through the same L1 pool while L2 tags stay warm. Concentrating three-quarters of the budget on the opening irregular burst intentionally spends simulation time where throughput varies rapidly. That unweighted focus leaves a modest three-to-five-percent cumulative throughput drift in exchange for ninefold faster simulation.

## PDF Page 79 (Part III · Ch. 4 (VitaBeta)) — Slide 78 / 101: Four-Stage VitaBeta Trace-Pruning Pipeline [`1X: 1:14:49 - 1:15:45` | `1.5X: 49:53 - 50:30` | `2.5X: 29:56 - 30:18`]

**Examiner Question:** On Page 79, Stage 1 and Stage 2 take nearly five hours per trace, almost matching a single baseline run, and profile with prefetchers disabled. What if an aggressive prefetcher creates new memory contention?

**Candidate Answer:** On wall-clock cost, VitaBeta is strictly a multi-design exploration tool: upfront profiling loses slightly on one run, breaks even at two configs, and saves days across sweeps. Profiling with prefetchers off works because prefetchers change how well stalls are hidden, whereas working-set boundaries come from the underlying address stream. Keeping Stage 1 free of any specific prefetcher avoids biasing kept windows toward one prefetcher's trigger mechanism. Across BERTI, Bingo, and SPP, prefetcher-off windows match true prefetcher speedups within roughly one percent.

## PDF Page 80 (Part III · Ch. 4 (VitaBeta)) — Slide 79 / 101: Why In-Order Retirement Hides Individual Stalls [`1X: 1:15:46 - 1:16:44` | `1.5X: 50:30 - 51:09` | `2.5X: 30:18 - 30:41`]

**Examiner Question:** On Page 80, your diagram shows completed L1 hit t4 waiting behind t3 while younger DRAM load t5 overlaps almost completely and sweeps all three out together. How does that refine Thesis Table 4?

**Candidate Answer:** In ChampSim's reorder buffer, retirement commits strictly in program order, so older instructions never wait on a younger load to retire. Instead, head-of-line blocking holds completed L1 hit t4 behind older instruction t3 while an even older miss blocks the commit head. Meanwhile, younger DRAM load t5 issued out of order over one hundred and seventy cycles earlier and finished inside the exact nine-cycle window when t3 reached commit. Our slide refines the simplified prose in Thesis Table 4 to depict that exact in-order retirement burst, where three heterogeneous instructions share one averaged retirement rate.

## PDF Page 81 (Part III · Ch. 4 (VitaBeta)) — Slide 80 / 101: Stage 1: Locality Features & Normalization [`1X: 1:16:45 - 1:17:38` | `1.5X: 51:10 - 51:45` | `2.5X: 30:42 - 31:03`]

**Examiner Question:** On Page 81, you call your twelve Stage 1 features hardware-independent, yet feature twelve is the simulated reorder-buffer retirement width, and per-slice Z-scoring magnifies noise on flat loops. How do you handle both?

**Candidate Answer:** That distinction is exact: features one through eleven come purely from the instruction stream and Mattson's stack, whereas feature twelve logs the profiled core's retirement-window width. Including retirement width lets the network separate narrow front-end fetch bubbles from genuine data-cache stalls. Within-slice Z-scoring does magnify tiny jitter on a completely flat compute loop because variance in the denominator is near zero. Thankfully, on a genuinely flat compute loop, every sub-window has virtually the same throughput anyway, so pruning still yields near-zero error.

## PDF Page 82 (Part III · Ch. 4 (VitaBeta)) — Slide 81 / 101: Primer: Recovering Individual Stalls From ROB Retirement Windows [`1X: 1:17:39 - 1:18:40` | `1.5X: 51:46 - 52:27` | `2.5X: 31:04 - 31:28`]

**Examiner Question:** On Page 82, single-instruction retirement windows often follow branch flushes, and your thesis equation feeds only twelve locality features into the network. Why do the slide diagrams show thirteen input channels?

**Candidate Answer:** A single-instruction retirement window caps throughput at one instruction per cycle versus six in a full drain burst, which is why feature twelve conditions explicitly on retirement width. Regarding input channels, our thesis equation feeds only the twelve locality features into the encoder and uses window retirement rates strictly in the Huber supervision loss. The thirteen-channel matrix drawn on Pages 82 and 83 simplified that diagram by displaying the supervision target alongside the features. Under that exact formulation, fifteen-percent feature masking acts as a self-supervised regularizer so the encoder learns transferable locality patterns from one trace.

## PDF Page 83 (Part III · Ch. 4 (VitaBeta)) — Slide 82 / 101: Stage 2a: Self-Supervised Stall Recovery: VitaBeta (Neural) [`1X: 1:18:41 - 1:19:43` | `1.5X: 52:27 - 53:09` | `2.5X: 31:28 - 31:53`]

**Examiner Question:** On Page 83, how do you stitch predictions across five-hundred-and-twelve-instruction Transformer windows without seam jumps? Also, how are your four loss weights calibrated without ground-truth per-instruction stalls?

**Candidate Answer:** To prevent seam jumps across five-hundred-and-twelve-instruction windows, we step with fifty-percent overlap, average interior predictions, and penalize abrupt steps through total-variation regularization. Meanwhile, Mattson stack reuse distance in Stage 1 already carries global lookback across the entire five-hundred-million-instruction slice before windowing begins. For loss calibration without per-instruction ground truth, window-mean Huber alignment and masked-feature reconstruction have unit weight while total-variation weight is fixed at one tenth. We froze those hyperparameters once on four single-core training regions, holding four-times throughput error near four percent across one hundred and twenty-six traces.

## PDF Page 84 (Part III · Ch. 4 (VitaBeta)) — Slide 83 / 101: Stage 2b: Total-Variation Smoothing: VitaBeta (CPU-Only) [`1X: 1:19:44 - 1:20:37` | `1.5X: 53:09 - 53:45` | `2.5X: 31:53 - 32:15`]

**Examiner Question:** On Page 84, your zero-training CPU-only mode beats your pre-trained neural mode on both mean throughput error and cache-miss error at four-times compression. Why keep the neural Transformer at all?

**Candidate Answer:** We highlighted that comparison deliberately because up to four-times compression, our CPU-only mode really is the best practical default. Convex total-variation smoothing optimizes directly on the target trace with zero domain-transfer gap, though mathematically its solution stays constant inside each retirement window. Where our neural mode wins in that same experiment is tighter cross-benchmark error variance and lower memory-latency error on bursty outlier workloads. Our neural mode also provides the extensible backbone when architects fuse multi-subsystem stall anchors beyond retirement rate alone.

## PDF Page 85 (Part III · Ch. 4 (VitaBeta)) — Slide 84 / 101: Stage 3: Linear-Time Trend Segmentation (AR(1)-PELT) [`1X: 1:20:38 - 1:21:36` | `1.5X: 53:45 - 54:24` | `2.5X: 32:15 - 32:39`]

**Examiner Question:** On Page 85, total-variation smoothing shrinks residual variance, yet your slope-aware PELT uses a log-length penalty and takes fifty-three minutes on a Xeon CPU. What explains both calibration and runtime?

**Candidate Answer:** Statistically, ordinary-least-squares segmentation requires scaling the log-length penalty to residual variance, plus small ridge regularization on flat segments. Also, to be exact on attribution, the roughly three-percent versus two-percent comparison annotated on that plot comes from our three-suite detector ablation rather than BFS alone. As for the fifty-three-minute CPU runtime, our research prototype streams thirty-two-gigabyte trace files through Python-coupled segmentation, and PELT's candidate list grows across long flat plateaus. Porting strided segmentation and binary trace slicing to multithreaded C plus plus would cut that step to seconds.

## PDF Page 86 (Part III · Ch. 4 (VitaBeta)) — Slide 85 / 101: Stage 4: Adaptive Window Sizing & Worked Example [`1X: 1:21:37 - 1:22:33` | `1.5X: 54:25 - 55:02` | `2.5X: 32:39 - 33:01`]

**Examiner Question:** On Page 86, why place symmetric windows that spend half your budget before each phase shift, and what happens when the two-hundred-and-fifty-six-instruction floor exceeds the target budget?

**Candidate Answer:** Keeping a pre-boundary lead-in ensures the core enters each phase transition with warmed L1 state and balances transition refills against steady-loop throughput. Near the extreme right edge of a trace, clamping can leave mostly pre-boundary instructions, so an asymmetric twenty-five-to-seventy-five split is a clean future refinement. Across real regions, PELT detects sparse macro-shifts, so binary search scales windows up to tens of thousands of instructions rather than stopping at the floor. When dense transitions do hit that floor clamp, compression stops safely above budget, explaining why ten-times pruning averages just over ninefold speedup.

## PDF Page 87 (Part III · Ch. 4 (VitaBeta)) — Slide 86 / 101: Experimental Setup: Out-of-Order Core & Memory Hierarchy [`1X: 1:22:34 - 1:23:30` | `1.5X: 55:03 - 55:40` | `2.5X: 33:02 - 33:24`]

**Examiner Question:** On Page 87, ChampSim replays committed trace records without wrong-path execution, and your pipeline diagram shows BERTI, SPP, and Bingo together. Were those prefetchers enabled together or tested separately?

**Candidate Answer:** All one hundred and twenty-six traces were filtered for meaningful last-level-cache miss rates, and BERTI, Bingo, and SPP were evaluated as separate hardware designs alongside a no-prefetch baseline. After ten million warmup instructions, kept windows replay continuously without flushing caches or branch tables across splices. You are right that trace-driven ChampSim models branch-misprediction fetch stalls and store-queue drains, yet cannot model wrong-path cache pollution. That exact trace limitation is why we also validate live register and operating-system execution in full-system gem5.

## PDF Page 88 (Part III · Ch. 4 (VitaBeta)) — Slide 87 / 101: Cross-Program Generalization & One-Time Setup Cost [`1X: 1:23:31 - 1:24:23` | `1.5X: 55:41 - 56:15` | `2.5X: 33:25 - 33:45`]

**Examiner Question:** On Page 88, why doesn't pre-training on pointer-chasing BFS hallucinate stalls on floating-point loops, and doesn't your single-run break-even claim for CPU-only mode assume ten-times pruning?

**Candidate Answer:** Cross-domain transfer works because Z-scoring removes absolute throughput scale, while sixty-four-byte stack reuse distance obeys the same physical locality rules across graphs and floating-point code. Hashed program counters and fifteen-percent feature masking also prevent memorizing benchmark-specific instruction addresses. On break-even math, you are completely right: breaking even on one run in CPU-only mode holds only at ten-times compression against a slower prefetcher baseline. At milder two-times or eight-times compression, both modes require at least two hardware configurations to amortize Stage 1.

## PDF Page 89 (Part III · Ch. 4 (VitaBeta)) — Slide 88 / 101: Comparing Time-Series Models & Change-Point Detectors [`1X: 1:24:24 - 1:25:30` | `1.5X: 56:16 - 57:00` | `2.5X: 33:46 - 34:12`]

**Examiner Question:** On Page 89, why do local backbones like ModernTCN and TEFN suffer three-times higher cache-miss error than masked attention? Also, why does boundary-window fidelity drop from ninety-five percent at four-times pruning to eighty-five percent at ten-times pruning?

**Candidate Answer:** Short-kernel convolutional models smooth away sharp reorder-buffer stall spikes, blurring working-set boundaries and tripling four-times cache-miss error past four and a half percent. By contrast, low-rank masked attention and total-variation smoothing preserve sharp locality edges, keeping four-times cache-miss error below two percent. Pairing that smooth trajectory with slope-aware PELT avoids false splits on gradual warmup ramps, cutting throughput error near two percent versus three percent for flat-mean PELT. Boundary-window accuracy stays above ninety-five percent up to four-times compression and dips to eighty-five percent at ten-times compression only where tight budgets narrow million-instruction transition neighborhoods.

## PDF Page 90 (Part III · Ch. 4 (VitaBeta)) — Slide 89 / 101: Single-Core Error Distributions Across 126 Traces [`1X: 1:25:31 - 1:26:37` | `1.5X: 57:01 - 57:45` | `2.5X: 34:12 - 34:39`]

**Examiner Question:** On Page 90, across your one hundred and twenty-six BERTI boxplots, mean throughput error exceeds the median and several outliers reach past ten percent at ninefold speedup. Which workloads drive that upper tail?

**Candidate Answer:** All boxplots evaluate unweighted cumulative ChampSim replay with the BERTI L1 prefetcher enabled at roughly two-times, four-times, and nine-times wall-clock speedups. Core accuracy is tightly concentrated, with median throughput error near one to two and a half percent and interquartile bounds staying below five percent even at ninefold speedup. Mean throughput error sits slightly higher, rising from just over two percent to under four percent, because a handful of large-footprint streaming solvers pull the upper tail. Specifically, stencil and pointer-heavy traces like GemsFDTD, bwaves, roms, and mcf suffer last-level-cache tag rotation across long skips, yet every single outlier remains bounded below eighteen percent.

## PDF Page 91 (Part III · Ch. 4 (VitaBeta)) — Slide 90 / 101: Consolidated & Per-Suite Accuracy Across Benchmark Suites [`1X: 1:26:38 - 1:27:46` | `1.5X: 57:45 - 58:31` | `2.5X: 34:39 - 35:06`]

**Examiner Question:** On Page 91, why does consolidated throughput error exceed eight percent on irregular GAP graphs at ten-times pruning yet stay near one percent on Server traces? Also, why is your four-design consolidated error slightly higher than BERTI alone?

**Candidate Answer:** Our consolidated table averages error across all four memory configurations, including unprefetched and spatial-prefetcher runs, rising from three and a half percent to five and a half percent. Irregular GAP graph kernels reach around eight-and-a-half-percent throughput error at ten-times compression because data-dependent pointer chasing exhibits rapid bursty locality shifts with minimal steady-loop redundancy. By contrast, steady event-driven Server loops stay near one-percent throughput error at two-times pruning and four percent at ten-times pruning, with TLB behavior detailed on Page 95. Even at ten-times compression, cache-latency error stays below four and a half percent across every single suite, confirming that kept windows preserve memory queueing fidelity.

## PDF Page 92 (Part III · Ch. 4 (VitaBeta)) — Slide 91 / 101: Primer: Hardware Prefetcher Mechanisms & Unbiased Profiling [`1X: 1:27:47 - 1:28:44` | `1.5X: 58:31 - 59:09` | `2.5X: 35:07 - 35:30`]

**Examiner Question:** On Page 92, Stage 1 disables all prefetchers to stay unbiased. What if aggressive spatial prefetching in Bingo or SPP saturates DDR5 bandwidth during a loop that looked calm without prefetching?

**Candidate Answer:** Working-set transitions that trigger heavy spatial or path prefetching almost always show up first as jumps in stack reuse distance, page footprints, and demand misses. Because our neural mode fuses retirement rates with those locality features, kept windows capture where prefetcher traffic shifts. Candidly, if two loops had identical demand locality yet differed solely in speculative DDR5 bank conflicts, a single-anchor pass could not separate them. Across our hundred-and-twenty-six traces, however, prefetcher-off windows keep speedup error near one percent across BERTI, Bingo, and SPP.

## PDF Page 93 (Part III · Ch. 4 (VitaBeta)) — Slide 92 / 101: Prefetcher Ranking Preservation & Error Bounds [`1X: 1:28:45 - 1:29:37` | `1.5X: 59:10 - 59:45` | `2.5X: 35:30 - 35:51`]

**Examiner Question:** On Page 93, SPP, Bingo, and BERTI stay ordered because seven percentage points separate their suite averages, yet max GAP error hits nine percent at ten-times pruning. What about fine threshold tuning?

**Candidate Answer:** That distinction between family selection and fine threshold tuning is critical in real pre-RTL work. Ten-times compression preserves suite-level rankings across distinct prefetcher families, yet nine-percent worst-case graph drift is too noisy for one-point threshold tuning. When an architect tunes confidence thresholds within one prefetcher, two-times or four-times compression keeps worst-case drift below one percent. Also, prefetch accuracy error is higher than coverage error because window splices leave brief orphan prefetches at segment tails.

## PDF Page 94 (Part III · Ch. 4 (VitaBeta)) — Slide 93 / 101: Cache-Size Sensitivity Without Re-Pruning [`1X: 1:29:38 - 1:30:31` | `1.5X: 59:46 - 1:00:21` | `2.5X: 35:51 - 36:13`]

**Examiner Question:** On Page 94, your note discloses that only forty-eight-kilobyte L1 and half-megabyte L2 were directly simulated across all traces, while other sizes use analytical power-law scaling. What about sharp tile cliffs?

**Candidate Answer:** We disclosed that projection explicitly because running four thousand five hundred extra ChampSim sweeps exceeded our single-core compute budget. Anchored on our directly measured baseline caches, power-law decay models the ensemble average across one hundred and twenty-six diverse workloads. For an individual hand-tiled kernel with a sharp working-set cliff, smooth power-law scaling does not hold if L1 shrinks below the tile size. We highlight that exact sub-tile cliff on Page 98, where shrinking L1 below a software tile raises error past eight percent.

## PDF Page 95 (Part III · Ch. 4 (VitaBeta)) — Slide 94 / 101: Cloud Server Workloads & Runtime Savings [`1X: 1:30:32 - 1:31:29` | `1.5X: 1:00:22 - 1:01:00` | `2.5X: 36:13 - 36:36`]

**Examiner Question:** On Page 95, why does server TLB-miss error jump to forty percent while throughput error stays under four percent? Also, why is cluster speedup fourfold rather than ninefold?

**Candidate Answer:** Managed Java, Node.js, and PHP runtimes trigger brief garbage-collection sweeps whose page walks barely dent retirement rate, so ten-times pruning skips some of them. Because second-level TLBs still hit over ninety-nine percent of translations, forty-percent error on a tiny residual miss count keeps throughput error under four percent. On our sixty-four-worker cluster sweeping four prefetcher designs, one-time Stage 1 and Stage 2 preprocessing accounts for three-quarters of total wall time. By Amdahl's law, net speedup is fourfold across four designs and approaches ninefold only across larger sweeps.

## PDF Page 96 (Part III · Ch. 4 (VitaBeta)) — Slide 95 / 101: Extending Trace Pruning to Multi-Core Full-System gem5 [`1X: 1:31:30 - 1:32:28` | `1.5X: 1:01:00 - 1:01:39` | `2.5X: 36:36 - 36:59`]

**Examiner Question:** On Page 96, jumping between multi-core gem5 checkpoints via functional fast-forwarding loses long-range MESI directory state across skipped loops. How do you synchronize threads and limit cold-directory drift?

**Candidate Answer:** After filtering out OpenMP spin-wait loops via Linux memory maps, gem5's instruction tracker switches all four Skylake cores synchronously from functional warmup into Ruby MESI timing. Each kept sub-slice begins with an explicit architectural warmup marker to refill local L1 caches and active coherence permissions before timing starts. Even so, jumping across checkpoints candidly loses long-range two-megabyte L2 and sharer history accumulated outside that warmup window. That lost cross-window directory state is why multi-core weighted cache-miss error rises to sixteen percent versus three percent in single-core ChampSim.

## PDF Page 97 (Part III · Ch. 4 (VitaBeta)) — Slide 96 / 101: Multi-Core Full-System Evaluation on 4-Core gem5 [`1X: 1:32:29 - 1:33:23` | `1.5X: 1:01:39 - 1:02:15` | `2.5X: 36:59 - 37:21`]

**Examiner Question:** On Page 97, how can a four-times pruning target give over fivefold speedup beyond LoopPoint, and how could unweighted cache-miss error drop below LoopPoint alone while LU hits thirty-eight percent?

**Candidate Answer:** LoopPoint fixes every region at four hundred million instructions, so uniform kernels like EP and FT have zero internal phase shifts and compress down to one short prefix. Excluding EP and FT gives an elevenfold whole-program speedup, while barrier-heavy LU and BT compress by under twofold inside regions. Unweighted miss error dipping below LoopPoint alone is strictly opposite-sign cancellation between inter-region and intra-region sampling biases, not extra information. Multiplicity-weighted miss error rises to sixteen percent, led by cross-core write-sharing invalidations on the LU solver.

## PDF Page 98 (Part III · Ch. 4 (VitaBeta)) — Slide 97 / 101: Limitations & Scope Boundaries [`1X: 1:33:24 - 1:34:17` | `1.5X: 1:02:16 - 1:02:51` | `2.5X: 37:22 - 37:43`]

**Examiner Question:** On Page 98, did you empirically test multi-anchor TLB and coherence supervision in Chapter 4? Also, what happens in Algorithm 4 when a uniform kernel has zero change points?

**Candidate Answer:** To distinguish tested results from extensions clearly: every experiment in Chapter 4 used single-anchor retirement-rate supervision. Multi-anchor Huber loss fusing TLB and coherence counters is formulated in Section 4 as an extension, whereas restricting compression to four times is our verified mitigation. When a uniform tiled kernel has zero interior change points, Stage 4 falls back to keeping a single contiguous prefix from the start of the slice. That single prefix stays accurate across cache sweeps unless L1 shrinks below the software tile size.

## PDF Page 99 (Part III · Ch. 4 (VitaBeta)) — Slide 98 / 101: Part III Summary: Out-of-Order CPU Trace Pruning (VitaBeta) [`1X: 1:34:17 - 1:35:25` | `1.5X: 1:02:52 - 1:03:37` | `2.5X: 37:43 - 38:10`]

**Examiner Question:** On Page 99, looking across all one hundred and thirty-three CPU evaluations, when should an architect deploy VitaBeta's neural mode versus CPU-only mode? And why cap multi-core gem5 pruning at four times rather than ten times?

**Candidate Answer:** Up to four-times compression, training-free CPU-only total-variation smoothing is the ideal default because its Stage 2 solver runs in seconds with zero GPU hours and sub-three-percent fourfold error. At aggressive ten-times single-core compression or on bursty pointer-chasing workloads, our frozen neural encoder provides tighter cross-suite variance and lower memory-latency drift. In four-core full-system gem5, checkpoint fast-forwarding resets shared Ruby MESI directory history between sub-slices, unlike continuous single-core ChampSim trace splicing. Capping multi-core compression at four times preserves sufficient per-window coherence warmup to hold throughput error at nine point six percent while still delivering up to twenty-four-fold end-to-end speedup.

## PDF Page 100 (Trilogy Synthesis & Closing) — Slide 99 / 101: Dissertation Synthesis: Locality Across GPU, Memory & CPU [`1X: 1:35:26 - 1:36:36` | `1.5X: 1:03:37 - 1:04:24` | `2.5X: 38:10 - 38:39`]

**Examiner Question:** On Page 100, your unified synthesis contrasts deterministic GPUsim against neural Tab-RD and VitaBeta. What principled boundary governs when you use machine learning versus exact physics, and can VitaBeta compose with GPUsim?

**Candidate Answer:** This dissertation invokes machine learning strictly where hardware observations are censored or aggregated, and relies on exact mechanistic laws wherever architectural invariants remain observable. Part I exploits explicit twenty-three-bit SASS scoreboards and coalesced volume conservation so GPUsim generalizes across unbuilt GPUs with zero black-box drift. Part II pairs causal GPT-2 with a sixty-four-slot stack to cross corporate IP firewalls, while Part III uses masked attention or convex smoothing to invert reorder-buffer retirement windows. Finally, although dropping warps inside a thread block deadlocks GPU barriers, PELT change-point pruning can compose orthogonally atop GPUsim across whole thread-block waves while HOTL warms shared L2.

## PDF Page 101 (Trilogy Synthesis & Closing) — Slide 100 / 101: Thank You — Questions & Discussion [`1X: 1:36:37 - 1:37:50` | `1.5X: 1:04:25 - 1:05:13` | `2.5X: 38:39 - 39:08`]

**Examiner Question:** On Page 101, your publication record includes three co-authored papers in TCAD, ICCD, and ASP-DAC alongside your three first-author thesis chapters. How do those co-authored works differ from your independent thesis contributions, and what works on day one for an unbuilt GPU?

**Candidate Answer:** Those three co-authored papers explore cross-program basic-block signatures, sensitivity-guided region selection, and behavior memoization across macro-level CPU intervals, led by my labmate Zhenguo Liu. My independent thesis contributions are the three locality engines in Parts I through III: next-event sectored GPU simulation, Tab-RD memory synthesis, and VitaBeta intra-region CPU pruning. On day one for an unbuilt GPU, hardware microbenchmarks are unnecessary because RTL architects supply target pipeline latencies, cache sizes, and bandwidths from design specs. GPUsim sizes caches, miss buffers, and core counts immediately on existing workloads, narrowing thousands of candidates down to two or three designs for RTL.

## PDF Page 102 (Trilogy Synthesis & Closing) — Slide 101 / 101: References — Key Dissertation Bibliography (Chapters 1–5) [`1X: 1:37:51 - 1:38:59` | `1.5X: 1:05:14 - 1:05:59` | `2.5X: 39:08 - 39:36`]

**Examiner Question:** On Page 102, how does GPUsim compare against cited simulators like NVArchSim and barrier-sampling Photon, and how do Parts II and III advance beyond HRD and LoopPoint?

**Candidate Answer:** In Part I, NVArchSim is a closed internal simulator without single-pass sectored miss curves, while Photon is an orthogonal barrier-sampling layer built atop slow cycle-stepped Accel-Sim. Because Photon samples intervals rather than accelerating the core engine, wave-level sampling stacks multiplicatively atop GPUsim's twenty-one-times engine, which adds zero intra-core sampling error. In Part II, Tab-RD outperforms decoupled HRD histograms over sixfold on active small-cache error through causal Transformer conditioning anchored to a live LRU stack. In Part III, VitaBeta operates orthogonally inside the five-hundred-million-instruction slices produced by SimPoint and LoopPoint, compounding macro-level region sampling with ninefold to twenty-four-fold intra-region pruning.
