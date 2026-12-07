# PhD Oral Defense — 70 Basic Concepts Quick-Fire Spoken Transcript (`Q1–Q70`)

- **Detailed Written Reference & Comparison Tables**: [`BASIC_CONCEPTS_QUICK_QA.md`](./BASIC_CONCEPTS_QUICK_QA.md)
- **Basic Concepts Audio — `1X` Speed (`41:24`, `2484.0s`)**: [`final_defense_basic_qa_audio_1x_en.mp3`](./final_defense_basic_qa_audio_1x_en.mp3)
- **Basic Concepts Audio — `1.5X` Speed (`27:36`, `1656.0s`)**: [`final_defense_basic_qa_audio_1.5x_en.mp3`](./final_defense_basic_qa_audio_1.5x_en.mp3)
- **Basic Concepts Audio — `2.5X` Speed (`16:34`, `993.6s`)**: [`final_defense_basic_qa_audio_2.5x_en.mp3`](./final_defense_basic_qa_audio_2.5x_en.mp3)
- **Two-Voice Lightning Cadence**: Examiner (`en-GB-RyanNeural`) -> `0.40s` pause -> Candidate (`en-US-AndrewMultilingualNeural`) -> `0.75s` transition

---

## 1. Binary Instrumentation & Telemetry

### Q1: Intel Pin & Dynamic Binary Instrumentation [`1X: 00:00 - 00:30` | `1.5X: 00:00 - 00:20` | `2.5X: 00:00 - 00:12`]

**Examiner:** What is Intel Pin, and how does it work under the hood?

**Candidate:** Intel Pin is a dynamic binary instrumentation framework for user-space x86 executables. Right before a basic block runs on the CPU, Pin's internal JIT compiler inserts custom C plus plus analysis callbacks into a code cache without needing source code or altering the binary on disk. That is how standard ChampSim CPU traces and SimPoint vectors are captured.

### Q2: DBI vs. Compiler Passes, Static Rewriters, PMUs & Emulators [`1X: 00:31 - 01:14` | `1.5X: 00:21 - 00:49` | `2.5X: 00:12 - 00:29`]

**Examiner:** How does dynamic binary instrumentation differ from compiler passes, static rewriting, hardware counters, and emulators?

**Candidate:** Compiler passes require source code and miss precompiled libraries, while static binary rewriters patch executables on disk and break on dynamic code loading. Dynamic binary tools like Pin and NVBit instrument unmodified binaries at runtime to capture exact memory addresses, trading a moderate slowdown for full visibility. By contrast, hardware counters measure true silicon cycles without address traces, and full-system emulators like QEMU translate the entire guest operating system.

### Q3: NVBit vs. Intel Pin on GPUs [`1X: 01:14 - 01:51` | `1.5X: 00:50 - 01:14` | `2.5X: 00:30 - 00:44`]

**Examiner:** What is NVBit, and how does GPU binary instrumentation differ from Intel Pin on a CPU?

**Candidate:** NVBit is NVIDIA's dynamic machine-code instrumentation library for compiled GPU SASS binaries. Because GPU cores have no on-chip operating system to run a dynamic JIT compiler, NVBit hooks CUDA module loading on the host and patches SASS instructions with trampoline jumps to injected device functions. Those hooks stream exact thirty-two-lane warp masks and sixty-four-bit runtime addresses back to the host.

### Q4: Is Nsight Compute (NCU) Binary Instrumentation? [`1X: 01:52 - 02:29` | `1.5X: 01:14 - 01:39` | `2.5X: 00:45 - 01:00`]

**Examiner:** Is NVIDIA Nsight Compute also a binary instrumentation tool?

**Candidate:** No, Nsight Compute is primarily a hardware performance-counter and program-counter sampling profiler, not a binary trace generator. Metrics like active cycles, L1 sector hits, and DRAM traffic come directly from physical on-chip counter registers wired into silicon, though one optional source-line pass uses lightweight SASS patching. Nsight Compute takes seventeen hours across our suite because small counter-register limits force it to replay each kernel fifteen to forty times.

### Q5: Nsight Compute (NCU) vs. Nsight Systems (nsys) [`1X: 02:30 - 03:07` | `1.5X: 01:40 - 02:05` | `2.5X: 01:00 - 01:15`]

**Examiner:** What is the difference between Nsight Compute and Nsight Systems?

**Candidate:** Nsight Systems is a low-overhead system-wide timeline profiler that tracks CPU threads, CUDA launches, PCIe transfers, and multi-kernel overlap in real time without replaying kernels. Nsight Compute isolates a single kernel launch and replays it across multiple passes to read deep internal core, scoreboard, and cache counters. In short, Nsight Systems shows which kernel bottlenecks the timeline, while Nsight Compute diagnoses why that kernel stalls.

### Q6: PTX vs. SASS & cuobjdump [`1X: 03:08 - 03:46` | `1.5X: 02:05 - 02:31` | `2.5X: 01:15 - 01:31`]

**Examiner:** What is the difference between PTX and SASS on NVIDIA GPUs, and what does cuobjdump do?

**Candidate:** PTX is NVIDIA's virtual, forward-compatible intermediate assembly with unlimited virtual registers, whereas SASS is the physical machine code executed by a specific GPU generation. Simulating PTX misses real compiler register spills, instruction scheduling, and post-Volta twenty-three-bit SASS scoreboard hints, which can swing cache and throughput accuracy by over forty percent. The tool cuobjdump disassembles those compiled SASS machine binaries.

### Q7: Virtual vs. Physical Addresses in User-Space Traces [`1X: 03:47 - 04:23` | `1.5X: 02:31 - 02:55` | `2.5X: 01:31 - 01:45`]

**Examiner:** Why do Intel Pin traces record virtual addresses rather than physical addresses, and when does that matter?

**Candidate:** User-space tools like Pin run without kernel privileges to read operating-system page tables directly. Virtual addresses preserve sixty-four-byte line offsets, four-kilobyte page offsets, and stack reuse distances, which suffices for L1 caches and single-process locality. Physical frame numbers matter for operating-system page coloring, page-table walks, and DRAM bank mapping, which we capture in full-system gem5.

### Q8: GPU clock64() Latency vs. Throughput Probes [`1X: 04:24 - 05:01` | `1.5X: 02:56 - 03:21` | `2.5X: 01:45 - 02:01`]

**Examiner:** How do GPU clock-counter microbenchmarks separate pipeline latency from initiation interval?

**Candidate:** Reading the SM's sixty-four-bit hardware cycle register around a dependent instruction chain forces serial execution and measures true single-instruction pipeline latency. Reading it around unrolled independent instructions saturates the issue port and measures reciprocal throughput, or initiation interval. Our forty-two calibration probes in Chapter 5 use this exact split once per GPU before freezing all simulator parameters.

### Q9: DVFS / GPU Boost & Clock Locking [`1X: 05:02 - 05:44` | `1.5X: 03:21 - 03:49` | `2.5X: 02:01 - 02:17`]

**Examiner:** What is GPU Boost or DVFS, and why must core clocks be locked during cycle validation?

**Candidate:** Dynamic voltage and frequency scaling opportunistically raises or throttles SM core clock speed based on temperature and power, whereas memory clocks follow separate policies or locks. If the core clock boosts twenty percent higher relative to DRAM timing, fixed-nanosecond DRAM latency spans twenty percent more core cycles and distorts instructions per cycle. Locking GPU core clocks makes hardware cycle counts repeatable and cut our Ampere validation drift from sixteen percent to nine percent.

### Q10: RTL Verilog Simulation vs. Pre-RTL Architectural Modeling [`1X: 05:44 - 06:25` | `1.5X: 03:50 - 04:17` | `2.5X: 02:18 - 02:34`]

**Examiner:** What is the difference between RTL simulation and pre-RTL architectural simulation, and why is RTL so slow?

**Candidate:** Register-transfer-level simulation in Verilog evaluates millions of physical flip-flops, wires, and boolean logic gates on every clock edge, running at tens to hundreds of cycles per second. Pre-RTL architectural simulators abstract gate-level logic into high-level C plus plus or Rust queues, tag arrays, and scoreboards running thousands of times faster. Architects use pre-RTL models to size caches and cores months before writing Verilog.

## 2. Architectural Simulation Taxonomy

### Q11: Execution-Driven vs. Trace-Driven vs. Event-Driven [`1X: 06:26 - 07:01` | `1.5X: 04:17 - 04:41` | `2.5X: 02:34 - 02:49`]

**Examiner:** What is the exact difference between execution-driven, trace-driven, cycle-driven, and event-driven simulation?

**Candidate:** Execution-driven versus trace-driven describes where instructions come from: live functional execution in gem5 versus replaying recorded instruction logs in ChampSim or GPUsim. Cycle-driven versus next-event-driven describes how simulated time advances: ticking one clock cycle at a time versus jumping directly to the next wakeup timestamp. Thus GPUsim is a trace-driven, next-event-driven timing simulator.

### Q12: Functional vs. Timing Simulation & Functional Warming [`1X: 07:02 - 07:37` | `1.5X: 04:41 - 05:05` | `2.5X: 02:49 - 03:03`]

**Examiner:** What is the difference between functional simulation and timing simulation, and what is functional warming?

**Candidate:** A functional simulator like QEMU computes architectural register and memory values at tens of MIPS without modeling pipeline stalls. A timing simulator models how many clock cycles instructions spend in reorder buffers, caches, and DRAM. Functional warming fast-forwards skipped program regions while updating caches, TLBs, branch predictors, and prefetcher state so short timing slices do not start cold.

### Q13: gem5 Full-System (FS) vs. Syscall-Emulation (SE) [`1X: 07:38 - 08:06` | `1.5X: 05:05 - 05:24` | `2.5X: 03:03 - 03:14`]

**Examiner:** How does Full-System mode differ from Syscall-Emulation mode in gem5?

**Candidate:** In Syscall-Emulation mode, gem5 runs a single user binary and forwards Linux system calls to the host machine, skipping kernel code and hardware page-table walks. In Full-System mode, gem5 boots a complete Linux operating system inside a virtual machine, modeling kernel interrupts, radix page walks, and multi-core Ruby coherence.

### Q14: Open-Loop vs. Closed-Loop Memory Simulation & Ramulator 2 [`1X: 08:07 - 08:48` | `1.5X: 05:25 - 05:52` | `2.5X: 03:15 - 03:31`]

**Examiner:** What is open-loop versus closed-loop memory simulation, what is Ramulator 2, and why can open-loop DRAM latency reach microseconds?

**Candidate:** In a closed-loop CPU model like ChampSim coupled with cycle-accurate Ramulator 2 DDR5 timing, filling reorder or miss buffers stalls fetch and caps in-flight DRAM requests. An open-loop trace player injects memory requests on schedule regardless of DRAM completion, so heavy small-cache miss rates build hundred-request queues and microsecond backlogs. That queueing sensitivity makes open-loop gem5 a strict stress test for request spacing in Chapter 3.

### Q15: SimPoint & Basic Block Vectors (BBVs) [`1X: 08:49 - 09:19` | `1.5X: 05:52 - 06:13` | `2.5X: 03:31 - 03:44`]

**Examiner:** How does SimPoint work, and what is a Basic Block Vector?

**Candidate:** A basic block is a straight-line code sequence with one entry and one branch exit. SimPoint chops a program into fixed hundred-million-instruction slices, records how often each static basic block executes as a fingerprint vector, and clusters similar slices with k-means. Simulating one representative slice per cluster and weighting by cluster size estimates whole-program throughput accurately.

### Q16: LoopPoint vs. SimPoint on Multi-Threaded Code [`1X: 09:20 - 09:48` | `1.5X: 06:13 - 06:32` | `2.5X: 03:44 - 03:55`]

**Examiner:** Why does SimPoint fail on multi-threaded programs, and how does LoopPoint solve it?

**Candidate:** In multi-threaded OpenMP code, threads waiting at barriers spin inside synchronization loops for variable instruction counts, corrupting fixed instruction boundaries. LoopPoint aligns region boundaries on deterministic loop iterations, filters out spin-wait basic blocks from its clustering vectors, and captures synchronized multi-core checkpoints.

### Q17: SMARTS Statistical Sampling vs. SimPoint & VitaBeta [`1X: 09:49 - 10:17` | `1.5X: 06:33 - 06:52` | `2.5X: 03:56 - 04:07`]

**Examiner:** How does SMARTS statistical sampling differ from SimPoint and VitaBeta?

**Candidate:** SMARTS times tiny thousand-instruction micro-windows every million instructions while keeping a live functional cache warmer running continuously across the entire program. SimPoint instead exports standalone multi-hundred-million-instruction trace files that need no live emulator, and VitaBeta prunes redundant loops inside those standalone traces.

### Q18: Conservative PDES Lookahead vs. Optimistic Time Warp [`1X: 10:18 - 10:51` | `1.5X: 06:52 - 07:14` | `2.5X: 04:07 - 04:20`]

**Examiner:** In parallel discrete-event simulation, what is conservative lookahead versus optimistic Time Warp?

**Candidate:** Optimistic Time Warp executes events speculatively and rolls back state whenever a late cross-core message violates causality. Conservative simulation never rolls back, advancing each core only across a proven lower-bound lookahead horizon, such as our minimum GPU L2 hit latency. In GPUsim, sharing one central in-memory timestamp heap also avoids distributed null-message flooding.

### Q19: KIPS / MIPS vs. Workload IPC [`1X: 10:52 - 11:17` | `1.5X: 07:15 - 07:31` | `2.5X: 04:21 - 04:31`]

**Examiner:** What is the difference between simulator KIPS and workload IPC?

**Candidate:** Workload IPC measures target hardware efficiency: how many instructions the simulated chip retires per simulated clock cycle. Simulator KIPS or MIPS measures host software speed: how many thousands or millions of instructions the simulator processes per wall-clock second on the workstation.

### Q20: Amdahl's Law & DSE Break-Even Count [`1X: 11:17 - 11:49` | `1.5X: 07:32 - 07:53` | `2.5X: 04:31 - 04:44`]

**Examiner:** How does Amdahl's Law determine the break-even design count in design-space exploration?

**Candidate:** When a tool pays a one-time preprocessing cost before accelerating each hardware run, total campaign runtime equals preprocessing time plus design count times accelerated run time. Break-even occurs at the first integer design count where cumulative simulation time saved exceeds that one-time upfront pass, which happens at one to two configs in Chapters 4 and 5.

## 3. Out-of-Order CPU Microarchitecture

### Q21: Out-of-Order Execution vs. In-Order Retirement [`1X: 11:50 - 12:22` | `1.5X: 07:53 - 08:15` | `2.5X: 04:44 - 04:57`]

**Examiner:** Why do out-of-order CPUs execute instructions out of order yet always commit them in strict program order?

**Candidate:** Executing independent instructions out of order hides long cache-miss stalls behind useful computation. Committing results strictly in program order from the reorder-buffer head guarantees precise exceptions and clean branch-misprediction recovery. If an older load page-faults or a branch mispredicts, every younger entry behind it is flushed before touching architectural state.

### Q22: RAW, WAR, WAW Hazards & Register Renaming [`1X: 12:23 - 13:04` | `1.5X: 08:15 - 08:42` | `2.5X: 04:57 - 05:13`]

**Examiner:** What are RAW, WAR, and WAW hazards, and which ones does register renaming eliminate?

**Candidate:** Read-after-write is a true producer-consumer data dependency, whereas write-after-read and write-after-write are false name collisions from reusing finite architectural register names. Register renaming maps every destination write to a fresh physical register in the alias table, eliminating register WAR and WAW hazards completely. Among register dependencies only true RAW chains remain, alongside structural, control, and memory hazards.

### Q23: ROB vs. Reservation Stations vs. Load-Store Queue [`1X: 13:04 - 13:35` | `1.5X: 08:43 - 09:03` | `2.5X: 05:14 - 05:26`]

**Examiner:** What are the distinct roles of the Reservation Station, Load-Store Queue, and Reorder Buffer?

**Candidate:** The reservation station or issue queue wakes instructions out of order as soon as their physical source operands become ready. The load-store queue tracks in-flight memory addresses in program order to check aliasing and forward uncommitted store data directly to younger loads. The reorder buffer is a program-order FIFO that holds completed instructions until safe in-order retirement.

### Q24: Head-of-Line ROB Blocking & Retirement Windows [`1X: 13:36 - 14:10` | `1.5X: 09:04 - 09:27` | `2.5X: 05:26 - 05:40`]

**Examiner:** What is head-of-line reorder-buffer blocking, and why does it create bursty retirement windows?

**Candidate:** When an older load stalls at the head of the reorder buffer waiting for DRAM, dozens of younger cache-hit instructions finish early and pile up behind it. On the cycle the DRAM fill finally returns, the wide retirement port sweeps the stalled head instruction and several completed followers out together in one retirement burst. That burst retirement masks which individual instruction caused the stall, motivating Stage 2 of VitaBeta.

### Q25: Memory-Level Parallelism (MLP) vs. ILP [`1X: 14:11 - 14:44` | `1.5X: 09:27 - 09:49` | `2.5X: 05:40 - 05:54`]

**Examiner:** What is Memory-Level Parallelism, and why can two loops with identical miss rates have very different IPC?

**Candidate:** Instruction-level parallelism overlaps arithmetic per cycle, whereas memory-level parallelism overlaps multiple concurrent cache or DRAM misses in flight across miss buffers. Pointer chasing issues one serialized DRAM miss at a time and pays full latency on every miss, whereas array streaming overlaps ten misses at once and divides effective stall cost tenfold.

### Q26: BTB & TAGE / Hashed Perceptron Branch Prediction [`1X: 14:45 - 15:11` | `1.5X: 09:50 - 10:08` | `2.5X: 05:54 - 06:05`]

**Examiner:** How do the Branch Target Buffer and TAGE or Hashed Perceptron direction predictors work together?

**Candidate:** During fetch, the Branch Target Buffer identifies whether the current instruction is a branch and predicts its jump target address immediately. In parallel, TAGE or Hashed Perceptron predicts whether the branch is taken or not taken using hashes of global branch-history bitstrings across multiple history lengths.

### Q27: Hardware Prefetchers: Stride, SPP, Bingo & BERTI [`1X: 15:12 - 15:48` | `1.5X: 10:08 - 10:32` | `2.5X: 06:05 - 06:19`]

**Examiner:** How do stride prefetching, SPP, Bingo, and BERTI differ from one another?

**Candidate:** A stride prefetcher tracks constant address steps per load program counter. SPP hashes variable multi-step deltas within a page into a compact path signature for L2 and last-level caches, while Bingo records spatial footprint bitmasks indexed by both coarse and fine events. BERTI is a timeliness-aware L1 prefetcher that measures fetch latency in cycles so prefetched lines arrive right before demand.

### Q28: TLBs & 4-Level Radix Page-Table Walks [`1X: 15:48 - 16:28` | `1.5X: 10:32 - 10:59` | `2.5X: 06:19 - 06:35`]

**Examiner:** What is a TLB, what happens on a page-table walk, and why do cloud server workloads stress TLBs?

**Candidate:** A Translation Lookaside Buffer caches virtual-to-physical page translations so loads avoid consulting in-memory page tables. Under standard forty-eight-bit x86-64 paging with four-kilobyte pages, an L2 TLB miss triggers up to a four-level radix page-table walk, or five levels under LA57. Managed cloud runtimes scatter heap objects across gigabytes of four-kilobyte pages, triggering frequent TLB misses.

### Q29: MESI Coherence & Directory vs. Snooping [`1X: 16:29 - 17:01` | `1.5X: 10:59 - 11:21` | `2.5X: 06:36 - 06:48`]

**Examiner:** What do the four MESI states mean, and how does directory coherence differ from bus snooping?

**Candidate:** Modified means dirty and exclusive, Exclusive means clean in one cache, Shared means clean across one or more caches, and Invalid means unusable. Snooping broadcasts every coherence request across a shared bus, whereas directory coherence tracks sharer bitmasks in last-level cache slices and sends targeted invalidations only to cores holding copies.

### Q30: IPC vs. CPI & Harmonic Mean [`1X: 17:02 - 17:31` | `1.5X: 11:21 - 11:40` | `2.5X: 06:49 - 07:00`]

**Examiner:** When aggregating IPC across equal-instruction traces, why use the harmonic mean rather than the arithmetic mean?

**Candidate:** Instructions per cycle is a rate whose denominator is cycle count, while cycles per instruction is its reciprocal. Across traces of equal instruction length, total elapsed cycles equal the sum of per-trace cycles, so aggregate throughput equals the reciprocal of average CPI, which is the harmonic mean of IPC.

## 4. Cache Hierarchy & Memory Systems

### Q31: Tag, Set Index & Byte Offset Slicing [`1X: 17:31 - 18:05` | `1.5X: 11:41 - 12:04` | `2.5X: 07:01 - 07:14`]

**Examiner:** How does a set-associative cache split a sixty-four-bit byte address into tag, set index, and offset?

**Candidate:** The lowest log-base-two-of-block-size bits select the byte offset, where sectored one-hundred-and-twenty-eight-byte GPU lines use two upper offset bits to pick the thirty-two-byte sector. The middle log-base-two-of-set-count bits index one SRAM set, vanishing to zero bits in a fully associative cache where every line is a way. The remaining upper bits form the tag compared in parallel across all ways in that set.

### Q32: The Four Cs of Cache Misses [`1X: 18:06 - 18:36` | `1.5X: 12:04 - 12:24` | `2.5X: 07:14 - 07:26`]

**Examiner:** What are the four Cs of cache misses?

**Candidate:** Compulsory misses are unavoidable first touches to cold blocks, and capacity misses occur when the active working set exceeds total cache size even under full associativity. Fully associative LRU stack curves capture capacity and cold misses directly and HOTL approximates them analytically, whereas conflict misses come from set hash collisions and coherence misses come from cross-core invalidations.

### Q33: VIPT L1 Caches & Why Sunny Cove L1D Is 48 KiB 12-Way [`1X: 18:37 - 19:12` | `1.5X: 12:25 - 12:48` | `2.5X: 07:27 - 07:41`]

**Examiner:** What is a virtually indexed, physically tagged L1 cache, and why is Sunny Cove's L1 data cache forty-eight kilobytes and twelve-way?

**Candidate:** With four-kilobyte operating-system pages, the lowest twelve address bits never change during virtual-to-physical translation. Keeping each cache way at four kilobytes lets hardware index L1 SRAM using untranslated virtual bits in parallel with the TLB lookup. Sunny Cove then scales capacity cleanly without aliasing by stacking twelve ways for forty-eight kilobytes.

### Q34: MSHRs (Lockup-Free Caches) & Miss Merging [`1X: 19:13 - 19:41` | `1.5X: 12:48 - 13:07` | `2.5X: 07:41 - 07:52`]

**Examiner:** What is an MSHR, and what happens on an MSHR merge versus MSHR exhaustion?

**Candidate:** Miss Status Holding Registers make a cache non-blocking by tracking outstanding missed cache lines and their waiting targets while serving hits under misses. Secondary misses to an already in-flight line or sector merge into the existing MSHR without sending duplicate downstream traffic, whereas filling all MSHRs stalls new cache requests.

### Q35: Sectored Caches (Shared Line Tag + Four 32B Sectors) [`1X: 19:42 - 20:12` | `1.5X: 13:08 - 13:28` | `2.5X: 07:53 - 08:05`]

**Examiner:** What is a sectored cache, and why do modern GPUs use one-hundred-and-twenty-eight-byte cache lines with four thirty-two-byte sectors under one shared line tag?

**Candidate:** Fetching full one-hundred-and-twenty-eight-byte lines on sparse warp gathers wastes up to three-quarters of memory bandwidth, while tagging every thirty-two-byte sector independently quadruples tag SRAM area. A sectored cache pairs one shared line tag and LRU entry with four thirty-two-byte valid bits, fetching only requested sectors while keeping tag storage compact.

### Q36: Write-Allocate (RFO) vs. Jouppi Write-Validate [`1X: 20:13 - 20:43` | `1.5X: 13:29 - 13:49` | `2.5X: 08:05 - 08:17`]

**Examiner:** How does Jouppi's write-validate policy in GPU L2 caches differ from traditional CPU write-allocate?

**Candidate:** Traditional write-allocate issues a read-for-ownership request to fetch the entire old cache line from DRAM before overwriting bytes, wasting huge bandwidth on write-only output tensors. Write-validate allocates the L2 tag on a store miss with zero DRAM read fetch, marking only the written thirty-two-byte sectors valid and dirty in place.

### Q37: Write-Through vs. Write-Back & Incoherent GPU L1s [`1X: 20:44 - 21:26` | `1.5X: 13:49 - 14:18` | `2.5X: 08:18 - 08:35`]

**Examiner:** What is write-through versus write-back caching, and why are private GPU L1 caches incoherent?

**Candidate:** Write-through forwards every store immediately to the next level, whereas write-back buffers dirty lines and writes them out only on eviction. Running hardware snooping across one hundred and seventy private GPU L1 caches would burn prohibitive crossbar area and power, so GPUs keep private L1s incoherent and make the shared write-back L2 the device coherence point. Cross-SM visibility therefore requires CUDA memory-model synchronization such as release-acquire atomics, L1-bypassing loads, or explicit memory-ordering fences.

### Q38: Scan Thrashing, SRRIP & GPU .EF Evict-First Hints [`1X: 21:27 - 22:01` | `1.5X: 14:18 - 14:40` | `2.5X: 08:35 - 08:48`]

**Examiner:** Why does pure LRU thrash on streaming scans, and how do CPU SRRIP and GPU evict-first hints prevent it?

**Candidate:** When a streaming scan exceeds cache size, pure LRU inserts one-time streaming blocks at the top of the stack and flushes hot reused blocks before they are needed again. CPU caches use re-reference prediction counters like SRRIP to insert new lines near eviction, while Ampere and Blackwell GPUs use SASS hints like evict-first and cache-streaming to demote or bypass streaming loads.

### Q39: Inclusive vs. Exclusive vs. Non-Inclusive (NINE) Caches [`1X: 22:01 - 22:34` | `1.5X: 14:41 - 15:03` | `2.5X: 08:49 - 09:02`]

**Examiner:** What is the difference between inclusive, exclusive, and non-inclusive cache hierarchies?

**Candidate:** An inclusive L2 duplicates every line in L1 and back-invalidates L1 on L2 eviction, whereas an exclusive L2 stores only victim lines evicted from L1. Modern GPUs use non-inclusive hierarchies where L2 neither forces back-invalidations on L1 nor forbids shared residency, allowing streaming TMA tiles to bypass L1 cleanly.

### Q40: SRAM vs. DRAM Row Buffers & DDR5 vs. GDDR7 vs. HBM3e [`1X: 22:35 - 23:15` | `1.5X: 15:03 - 15:30` | `2.5X: 09:02 - 09:18`]

**Examiner:** How do SRAM and DRAM differ physically, what is a DRAM row buffer, and how do DDR5, GDDR7, and HBM3e compare?

**Candidate:** On-chip SRAM uses fast six-transistor latches, while off-chip DRAM stores charge in tiny capacitor arrays backed by per-bank SRAM row buffers where open-row hits are three times faster than bank conflicts. DDR5 targets high-capacity CPU channels, GDDR7 uses high-speed board signaling for consumer GPUs, and HBM3e stacks wide-bus DRAM dies on a silicon interposer for multi-terabyte bandwidth.

## 5. Modern GPU Architecture

### Q41: SIMT Warps vs. CPU SIMD [`1X: 23:16 - 23:45` | `1.5X: 15:30 - 15:50` | `2.5X: 09:18 - 09:30`]

**Examiner:** How does GPU SIMT execution in thirty-two-thread warps differ from CPU SIMD vector instructions?

**Candidate:** In CPU SIMD, one single thread explicitly packs values into wide vector registers managed by the compiler. In GPU SIMT, programmers write scalar code per thread while hardware groups thirty-two threads into a warp that shares instruction issue and manages thirty-two-bit branch-divergence masks automatically.

### Q42: Thread, Warp, CTA & Grid Mapping to SMSP, SM & GPC [`1X: 23:46 - 24:30` | `1.5X: 15:51 - 16:20` | `2.5X: 09:30 - 09:48`]

**Examiner:** How do CUDA threads, warps, thread blocks, and clusters map onto GPU hardware units?

**Candidate:** Threads map to SIMD lanes, and post-Volta SMs statically partition forty-eight warps modulo four across four SMSP sub-cores, each with a twelve-warp CGGTY greedy-then-youngest scheduler. All four sub-cores funnel memory requests through a four-to-one MIO arbiter into one SM's shared memory, L1 cache, and thread-block barriers. At the chip level, Hopper and Blackwell co-schedule thread-block clusters inside one graphics processing cluster across shared L2 slices.

### Q43: Hiding 500-Cycle Latency via Zero-Overhead Warp Switching [`1X: 24:31 - 25:00` | `1.5X: 16:20 - 16:40` | `2.5X: 09:48 - 10:00`]

**Examiner:** How do in-order GPU cores hide five-hundred-cycle DRAM latency without reorder buffers or branch speculation?

**Candidate:** Instead of deep speculation for one thread, each GPU core holds a quarter-megabyte SRAM register file keeping up to forty-eight or sixty-four warps resident simultaneously. Whenever the active warp hits a scoreboard stall, the warp scheduler switches to another ready warp on the very next cycle with zero context-switch cost.

### Q44: Pre-Volta Operand Collectors vs. Post-Volta 23-Bit SASS Control [`1X: 25:00 - 25:40` | `1.5X: 16:40 - 17:07` | `2.5X: 10:00 - 10:16`]

**Examiner:** How did post-Volta NVIDIA GPUs replace hardware operand collectors with twenty-three-bit SASS control words?

**Candidate:** Pre-Volta GPUs tracked register hazards dynamically in twelve thousand busy bits and sixteen-bank operand collectors per SM. Post-Volta GPUs use static four-bit compiler stalls over a two-bank register file and four-slot RFC reuse cache for fixed-latency math pipes. Variable-latency memory and special math instead use six per-warp counters, tracking WrBar for RAW hazards and RdBar for WAR hazards at DEPBAR.

### Q45: Trap Question: Is GPU Local Memory On-Chip SRAM? [`1X: 25:41 - 26:09` | `1.5X: 17:07 - 17:26` | `2.5X: 10:16 - 10:27`]

**Examiner:** Is GPU Local Memory fast on-chip SRAM, and how does it differ from Shared Memory?

**Candidate:** No, GPU Local Memory physically resides in off-chip global DRAM cached through L1 and L2, where local refers only to per-thread private scope. Compiler register spills go to Local Memory interleaved four bytes per lane for coalescing, whereas Shared Memory is fast user-managed thirty-two-bank on-chip SRAM.

### Q46: Shared-Memory Bank Conflicts & XOR F2 Swizzling vs. Padding [`1X: 26:09 - 26:45` | `1.5X: 17:26 - 17:50` | `2.5X: 10:28 - 10:42`]

**Examiner:** What causes a shared-memory bank conflict, and why use XOR swizzling instead of classic column padding?

**Candidate:** Shared memory has thirty-two four-byte banks, so reading distinct words in the same bank serializes into multiple wavefronts, whereas reading the identical word broadcasts in one cycle. Padding columns wastes SRAM and breaks vector alignment, whereas XORing row bits into bank indices eliminates conflicts on aligned one-hundred-and-twenty-eight-byte tiles with zero wasted space and bounds narrower sixty-four-byte tiles to two-way conflicts.

### Q47: Tensor Cores vs. CUDA Cores & BF16 vs. FP16 / FP8 / FP4 [`1X: 26:46 - 27:23` | `1.5X: 17:51 - 18:15` | `2.5X: 10:42 - 10:57`]

**Examiner:** How do Tensor Cores differ from CUDA cores, and why do LLMs prefer BF16 over FP16 alongside FP8 and FP4?

**Candidate:** CUDA cores execute scalar fused multiply-adds per thread, while Tensor Cores compute whole warp-level matrix tiles at roughly an order of magnitude higher throughput per watt. Unlike FP16 which has a narrow five-bit exponent prone to overflow, BF16 keeps the full eight-bit exponent range of FP32, while FP8 and FP4 further cut memory traffic for inference.

### Q48: Async Copies: LDGSTS + DEPBAR vs. TMA + mbarrier [`1X: 27:24 - 27:54` | `1.5X: 18:16 - 18:36` | `2.5X: 10:57 - 11:10`]

**Examiner:** How do Ampere async copies and Hopper or Blackwell TMA differ from classic register-staged loads?

**Candidate:** Classic loads stage tiles through warp registers before writing shared memory, wasting register capacity. Ampere async copies bypass registers using per-warp FIFO dependency barriers, and Blackwell TMA offloads multi-dimensional address math and swizzling to a dedicated DMA unit synchronized via byte-counted barriers.

### Q49: CUTLASS, CuTe, FlashAttention & FlashInfer PagedAttention [`1X: 27:55 - 28:25` | `1.5X: 18:36 - 18:57` | `2.5X: 11:10 - 11:22`]

**Examiner:** What are CUTLASS, CuTe, FlashAttention, and FlashInfer's PagedAttention?

**Candidate:** CUTLASS is NVIDIA's C plus plus template library for Tensor Core kernels, built on CuTe's hierarchical shape-and-stride layout algebra. FlashAttention fuses attention tiling and online softmax inside on-chip SRAM to avoid quadratic DRAM traffic, while FlashInfer stores serving key-value caches in non-contiguous pages like virtual memory.

### Q50: BAR.SYNC (__syncthreads) vs. MEMBAR.GL (__threadfence) [`1X: 28:26 - 29:05` | `1.5X: 18:57 - 19:23` | `2.5X: 11:22 - 11:38`]

**Examiner:** What is the difference between a thread-block barrier and a global memory fence on a GPU?

**Candidate:** A thread-block barrier halts warp execution until all sibling warps inside the CTA arrive and orders CTA-scope memory accesses. By contrast, a global memory fence is strictly a device-scope memory-ordering fence rather than an execution barrier, so no other warp waits. It orders the calling thread's prior global writes before its subsequent accesses, requiring matching atomic, volatile, or L1-bypassing reads on observing SMs under the CUDA memory model.

## 6. Cache Locality Theory

### Q51: Temporal vs. Spatial Locality [`1X: 29:05 - 29:36` | `1.5X: 19:24 - 19:44` | `2.5X: 11:38 - 11:51`]

**Examiner:** How do temporal locality and spatial locality differ, and which hardware structures exploit each?

**Candidate:** Temporal locality is re-accessing the exact same address soon, exploited by cache residency, LRU replacement, and register reuse. Spatial locality is accessing nearby virtual or physical addresses in the reference stream, exploited by wide cache lines, thirty-two-byte sector coalescing, spatial prefetchers, and open DRAM row buffers.

### Q52: Mattson's Stack Algorithm, LRU Reuse Distance & HRD [`1X: 29:37 - 30:19` | `1.5X: 19:45 - 20:13` | `2.5X: 11:51 - 12:08`]

**Examiner:** What are Mattson's stack inclusion property, LRU reuse distance, and Hierarchical Reuse Distance?

**Candidate:** LRU reuse distance counts distinct cache blocks touched since the previous access to the same block. Mattson proved that stack-inclusion policies evaluate all cache sizes in one pass, and specifically under fully associative LRU an access hits at capacity C if and only if its reuse distance is below C. Hierarchical Reuse Distance, or HRD, extends single-block profiling by tracking coupled reuse-distance histograms across coarse pages or tags and fine cache lines or sectors.

### Q53: Belady's Anomaly (FIFO vs. LRU) [`1X: 30:20 - 30:47` | `1.5X: 20:13 - 20:31` | `2.5X: 12:08 - 12:19`]

**Examiner:** What is Belady's anomaly, and why can fully associative LRU never suffer from it?

**Candidate:** Belady's anomaly occurs when enlarging a cache actually increases total cache misses, which famously happens under FIFO replacement. Fully associative LRU is mathematically immune because Mattson's stack inclusion guarantees every block kept in a smaller LRU cache is also kept in any larger LRU cache.

### Q54: Reuse Time O(1) vs. Reuse Distance O(log M) & No K-Run Strawman [`1X: 30:48 - 31:34` | `1.5X: 20:32 - 21:03` | `2.5X: 12:19 - 12:38`]

**Examiner:** What is the difference between reuse time and reuse distance, and why can't you claim K-fold speedup just from plotting a K-point miss-ratio curve?

**Candidate:** Reuse time counts raw references between two touches in constant time via one hash lookup, whereas reuse distance counts unique blocks in logarithmic time via an Olken tree. Because Mattson's stack algorithm already builds all K fully associative LRU capacity points in one pass, claiming K-fold speedup over K separate LRU runs is a strawman. Instead, HOTL is a constant-time analytical miss-ratio estimator from reuse-time histograms and boundary terms that avoids ten-to-twenty-fold slower logarithmic stack trees.

### Q55: Denning Window Footprint & HOTL Miss-Ratio Inversion [`1X: 31:35 - 32:11` | `1.5X: 21:03 - 21:28` | `2.5X: 12:38 - 12:53`]

**Examiner:** How does Higher-Order Locality Theory estimate a miss-ratio curve from a constant-time reuse-time histogram without trees?

**Candidate:** Window footprint is the average number of distinct blocks in a sliding window of length w, estimated in constant time from the interior reuse-time histogram plus first-touch prefix and last-touch suffix boundary terms. Under boundary-completed stationarity, extending window w by one step adds a new block when reuse time exceeds w, so inverting footprint at capacity C yields HOTL's analytical miss-ratio estimate at fill time.

### Q56: Asymptotic Footprint Concavity, Finite Boundaries & Jensen's Inequality [`1X: 32:12 - 32:55` | `1.5X: 21:28 - 21:57` | `2.5X: 12:53 - 13:10`]

**Examiner:** When is window footprint concave in HOTL, and how do finite-trace boundaries and Jensen's inequality enter locality modeling?

**Candidate:** Under asymptotic boundary-completed HOTL accounting, discrete footprint slope equals the tail probability that reuse time exceeds w, which is non-increasing with w and makes asymptotic footprint concave. On ultra-short unpadded finite traces, endpoint windows can introduce tiny local boundary deviations that vanish on long GPU traces. For concave footprint, Jensen's inequality bounds the small multi-phase gap from replacing fluctuating instantaneous fill times with one trace-averaged fill time.

## 7. Machine Learning & Sequence Modeling

### Q57: Autoregressive GPT-2 vs. Masked Bidirectional Encoders [`1X: 32:56 - 33:28` | `1.5X: 21:57 - 22:19` | `2.5X: 13:10 - 13:23`]

**Examiner:** Why did Chapter 3 use causal autoregressive GPT-2 while Chapter 4 used a bidirectional masked encoder?

**Candidate:** Chapter 3 generates brand-new synthetic memory traces token by token from scratch without future inputs, requiring GPT-2's causal left-to-right probability factorization. In Chapter 4, the entire instruction window is already observed, so a bidirectional masked encoder leverages both past and future locality context to recover hidden stalls.

### Q58: Quadratic Self-Attention vs. Linear Router Attention [`1X: 33:29 - 33:56` | `1.5X: 22:19 - 22:37` | `2.5X: 13:24 - 13:34`]

**Examiner:** Why does standard self-attention scale quadratically with window length, and how does router attention make it linear?

**Candidate:** Standard dot-product attention multiplies queries against keys across every token pair in the window, forming a quadratic attention matrix. Router attention routes tokens through a small fixed bank of learnable router vectors that gather global window context and broadcast it back in linear time.

### Q59: Why Tabular GANs & VAEs Fail on Memory Traces [`1X: 33:57 - 34:26` | `1.5X: 22:38 - 22:58` | `2.5X: 13:35 - 13:47`]

**Examiner:** Why do tabular GANs and VAEs struggle on memory traces compared to autoregressive Transformers with reuse distance?

**Candidate:** Standard tabular GANs and VAEs sample rows independently, destroying the multi-row sequential loop order that governs cache hits and misses. GANs also suffer discrete gradient instability while VAEs blur sharp discrete block boundaries through continuous Gaussian latents.

### Q60: Cross-Entropy, Teacher Forcing & Exposure Bias [`1X: 34:27 - 34:54` | `1.5X: 22:58 - 23:16` | `2.5X: 13:47 - 13:58`]

**Examiner:** What are cross-entropy loss, teacher forcing, and exposure bias in sequence generation?

**Candidate:** Cross-entropy minimizes negative log-likelihood of the ground-truth next token. Teacher forcing feeds clean ground-truth prefix tokens during training, whereas inference feeds back the model's own sampled tokens, so early sampling errors can push generation out of distribution, known as exposure bias.

### Q61: Self-Supervised Learning & Zero-Shot Transfer vs. Fine-Tuning [`1X: 34:55 - 35:28` | `1.5X: 23:17 - 23:39` | `2.5X: 13:58 - 14:11`]

**Examiner:** What is self-supervised learning, and how does zero-shot transfer differ from per-workload fine-tuning?

**Candidate:** Whereas supervised learning trains on explicit external target labels, self-supervised learning creates pretext targets from input structure itself, such as masking fifteen percent of locality features for reconstruction. Zero-shot transfer applies frozen pre-trained weights directly to unseen programs with zero gradient updates, whereas fine-tuning optimizes weights on each trace.

### Q62: Huber Loss vs. MSE (L2) and MAE (L1) [`1X: 35:29 - 35:57` | `1.5X: 23:39 - 23:58` | `2.5X: 14:12 - 14:23`]

**Examiner:** Why use Huber loss instead of squared error or pure absolute error when supervising stall scores?

**Candidate:** Squared L2 loss amplifies rare five-hundred-cycle DRAM stall spikes quadratically and distorts normal cache phases, while pure L1 loss has discontinuous gradients at zero. Huber loss behaves quadratically near zero for smooth convergence and switches to linear tails on large outliers for robustness.

## 8. Optimization, Statistics & Metrics

### Q63: 1D Total Variation & Condat Taut-String vs. L2 Smoothing [`1X: 35:58 - 36:27` | `1.5X: 23:59 - 24:18` | `2.5X: 14:23 - 14:35`]

**Examiner:** Why does 1D total-variation smoothing keep sharp phase cliffs while L2 moving averages blur them?

**Candidate:** Quadratic L2 penalties punish one single jump ten times more than ten small steps of one-tenth height, forcing sharp phase cliffs to round into blurry ramps. L1 total variation penalizes one sharp step identically to gradual steps, and Condat's taut-string algorithm solves it exactly in linear CPU time.

### Q64: PELT Change-Point Detection & BIC Log-Length Penalty [`1X: 36:28 - 37:02` | `1.5X: 24:19 - 24:42` | `2.5X: 14:35 - 14:49`]

**Examiner:** How does PELT find exact change points in expected linear time, and why use a log-length penalty?

**Candidate:** Standard dynamic programming checks every prior split index in quadratic time, whereas PELT permanently prunes candidates that can never beat a newer split, achieving exact optimality in expected linear time under bounded segment density. While worst-case runtime on changepoint-free plateaus remains quadratic, scaling the BIC split penalty with log trace length prevents false noise splits on long traces.

### Q65: Log-Scaling Reuse Distance & Z-Score Standardization [`1X: 37:03 - 37:39` | `1.5X: 24:42 - 25:06` | `2.5X: 14:49 - 15:04`]

**Examiner:** Why cap cold misses and log-scale reuse distance before Z-scoring, and why add an epsilon floor?

**Candidate:** After capping infinite cold-miss distances at a finite sentinel, raw reuse distances still span eight orders of magnitude with heavy Pareto tails, so log-one-plus scaling maps power-of-two cache sizes onto balanced linear steps. Z-scoring then centers mean zero and unit variance across diverse programs, using a small denominator epsilon guard so flat zero-variance loops never divide by zero.

### Q66: Geometric, Harmonic & Arithmetic Means Plus WMAPE, P50 & P90 [`1X: 37:40 - 38:29` | `1.5X: 25:07 - 25:39` | `2.5X: 15:04 - 15:23`]

**Examiner:** When should you use geometric, harmonic, or arithmetic means in architecture benchmarks, and what are WMAPE, P50, and P90?

**Candidate:** Geometric mean is the standard equal-weight summary for dimensionless speedup ratios because design rankings stay invariant to baseline choice, while harmonic mean aggregates rates like IPC across equal-instruction workloads. Arithmetic mean summarizes additive cycle counts, unweighted MAPE, and percentage-point curve MAE, whereas WMAPE weights errors by total traffic volume. Alongside means, reporting the P50 median and P90 ninetieth-percentile tail characterizes skewed kernel distributions without single-outlier distortion.

### Q67: APE (%) vs. MAE (pp), Exact Stack vs. NCU Ground Truth & Thesis Axis Convention [`1X: 38:29 - 39:27` | `1.5X: 25:40 - 26:18` | `2.5X: 15:24 - 15:47`]

**Examiner:** What is the difference between percent relative error and percentage-point error, how do Pearson and Spearman differ, and how do your slides segregate the thesis dashboard?

**Candidate:** Moving from fifty-percent misses to fifty-two percent is two percentage points MAE versus four percent relative APE, while Pearson measures linear proportionality and Spearman measures monotonic design ranking. Multi-size miss-ratio curves validate analytical HOTL estimators against a software exact LRU stack in percentage points. Silicon counter accuracy validates the fixed-capacity cache state machine against hardware Nsight Compute counters in percent relative error, never mixing the two. While our thesis dashboard shared one compact chart with unit labels, Pages thirty-eight, thirty-nine, and forty-four use separate horizontal scales and Page forty isolates the shaded HOTL rows on a dedicated axis.

### Q68: Calibration vs. Ablation vs. Data Leakage & Meaning of HOTL-Guided in Thesis [`1X: 39:28 - 40:15` | `1.5X: 26:18 - 26:50` | `2.5X: 15:47 - 16:06`]

**Examiner:** How do simulator calibration, ablation, sensitivity sweeps, and data leakage differ, and does HOTL-guided in your thesis mean HOTL tunes runtime cache counters?

**Candidate:** Calibration measures fixed hardware latencies once on standalone micro-probes before freezing simulator parameters. Ablation disables one mechanism at a time to prove each part is load-bearing, sensitivity sweeps vary sizes or compression ratios, and data leakage means tuning parameters on test benchmarks, which we strictly avoid. Similarly, calling our Chapter 5 cache diagram HOTL-guided means offline working-set regime diagnosis around the L1 wall, never feeding HOTL predictions into runtime Nsight Compute counters.

### Q69: Benchmark Suites: SPEC, GAP, NPB, Rodinia, PolyBench & SOL-ExecBench [`1X: 40:16 - 40:51` | `1.5X: 26:50 - 27:14` | `2.5X: 16:06 - 16:21`]

**Examiner:** What workloads do SPEC CPU2017, GAP, NAS Parallel Benchmarks, Rodinia, PolyBench, and SOL-ExecBench represent?

**Candidate:** SPEC CPU2017 covers general integer and floating-point CPU applications, GAP covers irregular pointer-chasing graph analytics, and NAS covers multi-threaded OpenMP scientific solvers. On GPUs, Rodinia and PolyBench cover classical heterogeneous and linear-algebra kernels, while SOL-ExecBench, FlashInfer, and CUTLASS cover modern AI and LLM operators.

### Q70: Why Rust for High-Speed Multi-Core Architecture Simulation [`1X: 40:52 - 41:24` | `1.5X: 27:15 - 27:36` | `2.5X: 16:21 - 16:34`]

**Examiner:** Why implement GPUsim in Rust rather than Python or pointer-heavy C plus plus?

**Candidate:** Simulating one hundred and seventy SMs at over half a million instructions per second demands compact host cache locality and data-race-free multithreading. Rust compiles flat arena arrays directly to native machine code with zero garbage-collection pauses, and safe Rust's ownership and Send and Sync type system prevents data races across twelve-thread parallel event windows at compile time.
