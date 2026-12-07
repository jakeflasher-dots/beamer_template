"""70 Spoken Quick-Fire Foundational Concept Q&As for Oral Defense Basic-Knowledge Drilling."""

BASIC_QA_ENTRIES = [
    # --- 1. Binary Instrumentation, Profiling & Hardware Telemetry (Q1-Q10) ---
    {
        "id": 1,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "Intel Pin & Dynamic Binary Instrumentation",
        "question": "What is Intel Pin, and how does it work under the hood?",
        "answer": (
            "Intel Pin is a dynamic binary instrumentation framework for user-space x86 executables. "
            "Right before a basic block runs on the CPU, Pin's internal JIT compiler inserts custom C plus plus analysis callbacks into a code cache without needing source code or altering the binary on disk. "
            "That is how standard ChampSim CPU traces and SimPoint vectors are captured."
        ),
    },
    {
        "id": 2,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "DBI vs. Compiler Passes, Static Rewriters, PMUs & Emulators",
        "question": "How does dynamic binary instrumentation differ from compiler passes, static rewriting, hardware counters, and emulators?",
        "answer": (
            "Compiler passes require source code and miss precompiled libraries, while static binary rewriters patch executables on disk and break on dynamic code loading. "
            "Dynamic binary tools like Pin and NVBit instrument unmodified binaries at runtime to capture exact memory addresses, trading a moderate slowdown for full visibility. "
            "By contrast, hardware counters measure true silicon cycles without address traces, and full-system emulators like QEMU translate the entire guest operating system."
        ),
    },
    {
        "id": 3,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "NVBit vs. Intel Pin on GPUs",
        "question": "What is NVBit, and how does GPU binary instrumentation differ from Intel Pin on a CPU?",
        "answer": (
            "NVBit is NVIDIA's dynamic machine-code instrumentation library for compiled GPU SASS binaries. "
            "Because GPU cores have no on-chip operating system to run a dynamic JIT compiler, NVBit hooks CUDA module loading on the host and patches SASS instructions with trampoline jumps to injected device functions. "
            "Those hooks stream exact thirty-two-lane warp masks and sixty-four-bit runtime addresses back to the host."
        ),
    },
    {
        "id": 4,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "Is Nsight Compute (NCU) Binary Instrumentation?",
        "question": "Is NVIDIA Nsight Compute also a binary instrumentation tool?",
        "answer": (
            "No, Nsight Compute is primarily a hardware performance-counter and program-counter sampling profiler, not a binary trace generator. "
            "Metrics like active cycles, L1 sector hits, and DRAM traffic come directly from physical on-chip counter registers wired into silicon, though one optional source-line pass uses lightweight SASS patching. "
            "Nsight Compute takes seventeen hours across our suite because small counter-register limits force it to replay each kernel fifteen to forty times."
        ),
    },
    {
        "id": 5,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "Nsight Compute (NCU) vs. Nsight Systems (nsys)",
        "question": "What is the difference between Nsight Compute and Nsight Systems?",
        "answer": (
            "Nsight Systems is a low-overhead system-wide timeline profiler that tracks CPU threads, CUDA launches, PCIe transfers, and multi-kernel overlap in real time without replaying kernels. "
            "Nsight Compute isolates a single kernel launch and replays it across multiple passes to read deep internal core, scoreboard, and cache counters. "
            "In short, Nsight Systems shows which kernel bottlenecks the timeline, while Nsight Compute diagnoses why that kernel stalls."
        ),
    },
    {
        "id": 6,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "PTX vs. SASS & cuobjdump",
        "question": "What is the difference between PTX and SASS on NVIDIA GPUs, and what does cuobjdump do?",
        "answer": (
            "PTX is NVIDIA's virtual, forward-compatible intermediate assembly with unlimited virtual registers, whereas SASS is the physical machine code executed by a specific GPU generation. "
            "Simulating PTX misses real compiler register spills, instruction scheduling, and post-Volta twenty-three-bit SASS scoreboard hints, which can swing cache and throughput accuracy by over forty percent. "
            "The tool cuobjdump disassembles those compiled SASS machine binaries."
        ),
    },
    {
        "id": 7,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "Virtual vs. Physical Addresses in User-Space Traces",
        "question": "Why do Intel Pin traces record virtual addresses rather than physical addresses, and when does that matter?",
        "answer": (
            "User-space tools like Pin run without kernel privileges to read operating-system page tables directly. "
            "Virtual addresses preserve sixty-four-byte line offsets, four-kilobyte page offsets, and stack reuse distances, which suffices for L1 caches and single-process locality. "
            "Physical frame numbers matter for operating-system page coloring, page-table walks, and DRAM bank mapping, which we capture in full-system gem5."
        ),
    },
    {
        "id": 8,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "GPU clock64() Latency vs. Throughput Probes",
        "question": "How do GPU clock-counter microbenchmarks separate pipeline latency from initiation interval?",
        "answer": (
            "Reading the SM's sixty-four-bit hardware cycle register around a dependent instruction chain forces serial execution and measures true single-instruction pipeline latency. "
            "Reading it around unrolled independent instructions saturates the issue port and measures reciprocal throughput, or initiation interval. "
            "Our forty-two calibration probes in Chapter 5 use this exact split once per GPU before freezing all simulator parameters."
        ),
    },
    {
        "id": 9,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "DVFS / GPU Boost & Clock Locking",
        "question": "What is GPU Boost or DVFS, and why must core clocks be locked during cycle validation?",
        "answer": (
            "Dynamic voltage and frequency scaling opportunistically raises or throttles SM core clock speed based on temperature and power, whereas memory clocks follow separate policies or locks. "
            "If the core clock boosts twenty percent higher relative to DRAM timing, fixed-nanosecond DRAM latency spans twenty percent more core cycles and distorts instructions per cycle. "
            "Locking GPU core clocks makes hardware cycle counts repeatable and cut our Ampere validation drift from sixteen percent to nine percent."
        ),
    },
    {
        "id": 10,
        "domain": "1. Binary Instrumentation & Telemetry",
        "topic": "RTL Verilog Simulation vs. Pre-RTL Architectural Modeling",
        "question": "What is the difference between RTL simulation and pre-RTL architectural simulation, and why is RTL so slow?",
        "answer": (
            "Register-transfer-level simulation in Verilog evaluates millions of physical flip-flops, wires, and boolean logic gates on every clock edge, running at tens to hundreds of cycles per second. "
            "Pre-RTL architectural simulators abstract gate-level logic into high-level C plus plus or Rust queues, tag arrays, and scoreboards running thousands of times faster. "
            "Architects use pre-RTL models to size caches and cores months before writing Verilog."
        ),
    },
    # --- 2. Architectural Simulation Taxonomy (Q11-Q20) ---
    {
        "id": 11,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "Execution-Driven vs. Trace-Driven vs. Event-Driven",
        "question": "What is the exact difference between execution-driven, trace-driven, cycle-driven, and event-driven simulation?",
        "answer": (
            "Execution-driven versus trace-driven describes where instructions come from: live functional execution in gem5 versus replaying recorded instruction logs in ChampSim or GPUsim. "
            "Cycle-driven versus next-event-driven describes how simulated time advances: ticking one clock cycle at a time versus jumping directly to the next wakeup timestamp. "
            "Thus GPUsim is a trace-driven, next-event-driven timing simulator."
        ),
    },
    {
        "id": 12,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "Functional vs. Timing Simulation & Functional Warming",
        "question": "What is the difference between functional simulation and timing simulation, and what is functional warming?",
        "answer": (
            "A functional simulator like QEMU computes architectural register and memory values at tens of MIPS without modeling pipeline stalls. "
            "A timing simulator models how many clock cycles instructions spend in reorder buffers, caches, and DRAM. "
            "Functional warming fast-forwards skipped program regions while updating caches, TLBs, branch predictors, and prefetcher state so short timing slices do not start cold."
        ),
    },
    {
        "id": 13,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "gem5 Full-System (FS) vs. Syscall-Emulation (SE)",
        "question": "How does Full-System mode differ from Syscall-Emulation mode in gem5?",
        "answer": (
            "In Syscall-Emulation mode, gem5 runs a single user binary and forwards Linux system calls to the host machine, skipping kernel code and hardware page-table walks. "
            "In Full-System mode, gem5 boots a complete Linux operating system inside a virtual machine, modeling kernel interrupts, radix page walks, and multi-core Ruby coherence."
        ),
    },
    {
        "id": 14,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "Open-Loop vs. Closed-Loop Memory Simulation & Ramulator 2",
        "question": "What is open-loop versus closed-loop memory simulation, what is Ramulator 2, and why can open-loop DRAM latency reach microseconds?",
        "answer": (
            "In a closed-loop CPU model like ChampSim coupled with cycle-accurate Ramulator 2 DDR5 timing, filling reorder or miss buffers stalls fetch and caps in-flight DRAM requests. "
            "An open-loop trace player injects memory requests on schedule regardless of DRAM completion, so heavy small-cache miss rates build hundred-request queues and microsecond backlogs. "
            "That queueing sensitivity makes open-loop gem5 a strict stress test for request spacing in Chapter 3."
        ),
    },
    {
        "id": 15,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "SimPoint & Basic Block Vectors (BBVs)",
        "question": "How does SimPoint work, and what is a Basic Block Vector?",
        "answer": (
            "A basic block is a straight-line code sequence with one entry and one branch exit. "
            "SimPoint chops a program into fixed hundred-million-instruction slices, records how often each static basic block executes as a fingerprint vector, and clusters similar slices with k-means. "
            "Simulating one representative slice per cluster and weighting by cluster size estimates whole-program throughput accurately."
        ),
    },
    {
        "id": 16,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "LoopPoint vs. SimPoint on Multi-Threaded Code",
        "question": "Why does SimPoint fail on multi-threaded programs, and how does LoopPoint solve it?",
        "answer": (
            "In multi-threaded OpenMP code, threads waiting at barriers spin inside synchronization loops for variable instruction counts, corrupting fixed instruction boundaries. "
            "LoopPoint aligns region boundaries on deterministic loop iterations, filters out spin-wait basic blocks from its clustering vectors, and captures synchronized multi-core checkpoints."
        ),
    },
    {
        "id": 17,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "SMARTS Statistical Sampling vs. SimPoint & VitaBeta",
        "question": "How does SMARTS statistical sampling differ from SimPoint and VitaBeta?",
        "answer": (
            "SMARTS times tiny thousand-instruction micro-windows every million instructions while keeping a live functional cache warmer running continuously across the entire program. "
            "SimPoint instead exports standalone multi-hundred-million-instruction trace files that need no live emulator, and VitaBeta prunes redundant loops inside those standalone traces."
        ),
    },
    {
        "id": 18,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "Conservative PDES Lookahead vs. Optimistic Time Warp",
        "question": "In parallel discrete-event simulation, what is conservative lookahead versus optimistic Time Warp?",
        "answer": (
            "Optimistic Time Warp executes events speculatively and rolls back state whenever a late cross-core message violates causality. "
            "Conservative simulation never rolls back, advancing each core only across a proven lower-bound lookahead horizon, such as our minimum GPU L2 hit latency. "
            "In GPUsim, sharing one central in-memory timestamp heap also avoids distributed null-message flooding."
        ),
    },
    {
        "id": 19,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "KIPS / MIPS vs. Workload IPC",
        "question": "What is the difference between simulator KIPS and workload IPC?",
        "answer": (
            "Workload IPC measures target hardware efficiency: how many instructions the simulated chip retires per simulated clock cycle. "
            "Simulator KIPS or MIPS measures host software speed: how many thousands or millions of instructions the simulator processes per wall-clock second on the workstation."
        ),
    },
    {
        "id": 20,
        "domain": "2. Architectural Simulation Taxonomy",
        "topic": "Amdahl's Law & DSE Break-Even Count",
        "question": "How does Amdahl's Law determine the break-even design count in design-space exploration?",
        "answer": (
            "When a tool pays a one-time preprocessing cost before accelerating each hardware run, total campaign runtime equals preprocessing time plus design count times accelerated run time. "
            "Break-even occurs at the first integer design count where cumulative simulation time saved exceeds that one-time upfront pass, which happens at one to two configs in Chapters 4 and 5."
        ),
    },
    # --- 3. Out-of-Order CPU Microarchitecture (Q21-Q30) ---
    {
        "id": 21,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "Out-of-Order Execution vs. In-Order Retirement",
        "question": "Why do out-of-order CPUs execute instructions out of order yet always commit them in strict program order?",
        "answer": (
            "Executing independent instructions out of order hides long cache-miss stalls behind useful computation. "
            "Committing results strictly in program order from the reorder-buffer head guarantees precise exceptions and clean branch-misprediction recovery. "
            "If an older load page-faults or a branch mispredicts, every younger entry behind it is flushed before touching architectural state."
        ),
    },
    {
        "id": 22,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "RAW, WAR, WAW Hazards & Register Renaming",
        "question": "What are RAW, WAR, and WAW hazards, and which ones does register renaming eliminate?",
        "answer": (
            "Read-after-write is a true producer-consumer data dependency, whereas write-after-read and write-after-write are false name collisions from reusing finite architectural register names. "
            "Register renaming maps every destination write to a fresh physical register in the alias table, eliminating register WAR and WAW hazards completely. "
            "Among register dependencies only true RAW chains remain, alongside structural, control, and memory hazards."
        ),
    },
    {
        "id": 23,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "ROB vs. Reservation Stations vs. Load-Store Queue",
        "question": "What are the distinct roles of the Reservation Station, Load-Store Queue, and Reorder Buffer?",
        "answer": (
            "The reservation station or issue queue wakes instructions out of order as soon as their physical source operands become ready. "
            "The load-store queue tracks in-flight memory addresses in program order to check aliasing and forward uncommitted store data directly to younger loads. "
            "The reorder buffer is a program-order FIFO that holds completed instructions until safe in-order retirement."
        ),
    },
    {
        "id": 24,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "Head-of-Line ROB Blocking & Retirement Windows",
        "question": "What is head-of-line reorder-buffer blocking, and why does it create bursty retirement windows?",
        "answer": (
            "When an older load stalls at the head of the reorder buffer waiting for DRAM, dozens of younger cache-hit instructions finish early and pile up behind it. "
            "On the cycle the DRAM fill finally returns, the wide retirement port sweeps the stalled head instruction and several completed followers out together in one retirement burst. "
            "That burst retirement masks which individual instruction caused the stall, motivating Stage 2 of VitaBeta."
        ),
    },
    {
        "id": 25,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "Memory-Level Parallelism (MLP) vs. ILP",
        "question": "What is Memory-Level Parallelism, and why can two loops with identical miss rates have very different IPC?",
        "answer": (
            "Instruction-level parallelism overlaps arithmetic per cycle, whereas memory-level parallelism overlaps multiple concurrent cache or DRAM misses in flight across miss buffers. "
            "Pointer chasing issues one serialized DRAM miss at a time and pays full latency on every miss, whereas array streaming overlaps ten misses at once and divides effective stall cost tenfold."
        ),
    },
    {
        "id": 26,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "BTB & TAGE / Hashed Perceptron Branch Prediction",
        "question": "How do the Branch Target Buffer and TAGE or Hashed Perceptron direction predictors work together?",
        "answer": (
            "During fetch, the Branch Target Buffer identifies whether the current instruction is a branch and predicts its jump target address immediately. "
            "In parallel, TAGE or Hashed Perceptron predicts whether the branch is taken or not taken using hashes of global branch-history bitstrings across multiple history lengths."
        ),
    },
    {
        "id": 27,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "Hardware Prefetchers: Stride, SPP, Bingo & BERTI",
        "question": "How do stride prefetching, SPP, Bingo, and BERTI differ from one another?",
        "answer": (
            "A stride prefetcher tracks constant address steps per load program counter. "
            "SPP hashes variable multi-step deltas within a page into a compact path signature for L2 and last-level caches, while Bingo records spatial footprint bitmasks indexed by both coarse and fine events. "
            "BERTI is a timeliness-aware L1 prefetcher that measures fetch latency in cycles so prefetched lines arrive right before demand."
        ),
    },
    {
        "id": 28,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "TLBs & 4-Level Radix Page-Table Walks",
        "question": "What is a TLB, what happens on a page-table walk, and why do cloud server workloads stress TLBs?",
        "answer": (
            "A Translation Lookaside Buffer caches virtual-to-physical page translations so loads avoid consulting in-memory page tables. "
            "Under standard forty-eight-bit x86-64 paging with four-kilobyte pages, an L2 TLB miss triggers up to a four-level radix page-table walk, or five levels under LA57. "
            "Managed cloud runtimes scatter heap objects across gigabytes of four-kilobyte pages, triggering frequent TLB misses."
        ),
    },
    {
        "id": 29,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "MESI Coherence & Directory vs. Snooping",
        "question": "What do the four MESI states mean, and how does directory coherence differ from bus snooping?",
        "answer": (
            "Modified means dirty and exclusive, Exclusive means clean in one cache, Shared means clean across one or more caches, and Invalid means unusable. "
            "Snooping broadcasts every coherence request across a shared bus, whereas directory coherence tracks sharer bitmasks in last-level cache slices and sends targeted invalidations only to cores holding copies."
        ),
    },
    {
        "id": 30,
        "domain": "3. Out-of-Order CPU Microarchitecture",
        "topic": "IPC vs. CPI & Harmonic Mean",
        "question": "When aggregating IPC across equal-instruction traces, why use the harmonic mean rather than the arithmetic mean?",
        "answer": (
            "Instructions per cycle is a rate whose denominator is cycle count, while cycles per instruction is its reciprocal. "
            "Across traces of equal instruction length, total elapsed cycles equal the sum of per-trace cycles, so aggregate throughput equals the reciprocal of average CPI, which is the harmonic mean of IPC."
        ),
    },
    # --- 4. Cache Hierarchy & Memory Systems (Q31-Q40) ---
    {
        "id": 31,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Tag, Set Index & Byte Offset Slicing",
        "question": "How does a set-associative cache split a sixty-four-bit byte address into tag, set index, and offset?",
        "answer": (
            "The lowest log-base-two-of-block-size bits select the byte offset, where sectored one-hundred-and-twenty-eight-byte GPU lines use two upper offset bits to pick the thirty-two-byte sector. "
            "The middle log-base-two-of-set-count bits index one SRAM set, vanishing to zero bits in a fully associative cache where every line is a way. "
            "The remaining upper bits form the tag compared in parallel across all ways in that set."
        ),
    },
    {
        "id": 32,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "The Four Cs of Cache Misses",
        "question": "What are the four Cs of cache misses?",
        "answer": (
            "Compulsory misses are unavoidable first touches to cold blocks, and capacity misses occur when the active working set exceeds total cache size even under full associativity. "
            "Fully associative LRU stack curves capture capacity and cold misses directly and HOTL approximates them analytically, whereas conflict misses come from set hash collisions and coherence misses come from cross-core invalidations."
        ),
    },
    {
        "id": 33,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "VIPT L1 Caches & Why Sunny Cove L1D Is 48 KiB 12-Way",
        "question": "What is a virtually indexed, physically tagged L1 cache, and why is Sunny Cove's L1 data cache forty-eight kilobytes and twelve-way?",
        "answer": (
            "With four-kilobyte operating-system pages, the lowest twelve address bits never change during virtual-to-physical translation. "
            "Keeping each cache way at four kilobytes lets hardware index L1 SRAM using untranslated virtual bits in parallel with the TLB lookup. "
            "Sunny Cove then scales capacity cleanly without aliasing by stacking twelve ways for forty-eight kilobytes."
        ),
    },
    {
        "id": 34,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "MSHRs (Lockup-Free Caches) & Miss Merging",
        "question": "What is an MSHR, and what happens on an MSHR merge versus MSHR exhaustion?",
        "answer": (
            "Miss Status Holding Registers make a cache non-blocking by tracking outstanding missed cache lines and their waiting targets while serving hits under misses. "
            "Secondary misses to an already in-flight line or sector merge into the existing MSHR without sending duplicate downstream traffic, whereas filling all MSHRs stalls new cache requests."
        ),
    },
    {
        "id": 35,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Sectored Caches (Shared Line Tag + Four 32B Sectors)",
        "question": "What is a sectored cache, and why do modern GPUs use one-hundred-and-twenty-eight-byte cache lines with four thirty-two-byte sectors under one shared line tag?",
        "answer": (
            "Fetching full one-hundred-and-twenty-eight-byte lines on sparse warp gathers wastes up to three-quarters of memory bandwidth, while tagging every thirty-two-byte sector independently quadruples tag SRAM area. "
            "A sectored cache pairs one shared line tag and LRU entry with four thirty-two-byte valid bits, fetching only requested sectors while keeping tag storage compact."
        ),
    },
    {
        "id": 36,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Write-Allocate (RFO) vs. Jouppi Write-Validate",
        "question": "How does Jouppi's write-validate policy in GPU L2 caches differ from traditional CPU write-allocate?",
        "answer": (
            "Traditional write-allocate issues a read-for-ownership request to fetch the entire old cache line from DRAM before overwriting bytes, wasting huge bandwidth on write-only output tensors. "
            "Write-validate allocates the L2 tag on a store miss with zero DRAM read fetch, marking only the written thirty-two-byte sectors valid and dirty in place."
        ),
    },
    {
        "id": 37,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Write-Through vs. Write-Back & Incoherent GPU L1s",
        "question": "What is write-through versus write-back caching, and why are private GPU L1 caches incoherent?",
        "answer": (
            "Write-through forwards every store immediately to the next level, whereas write-back buffers dirty lines and writes them out only on eviction. "
            "Running hardware snooping across one hundred and seventy private GPU L1 caches would burn prohibitive crossbar area and power, so GPUs keep private L1s incoherent and make the shared write-back L2 the device coherence point. "
            "Cross-SM visibility therefore requires CUDA memory-model synchronization such as release-acquire atomics, L1-bypassing loads, or explicit memory-ordering fences."
        ),
    },
    {
        "id": 38,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Scan Thrashing, SRRIP & GPU .EF Evict-First Hints",
        "question": "Why does pure LRU thrash on streaming scans, and how do CPU SRRIP and GPU evict-first hints prevent it?",
        "answer": (
            "When a streaming scan exceeds cache size, pure LRU inserts one-time streaming blocks at the top of the stack and flushes hot reused blocks before they are needed again. "
            "CPU caches use re-reference prediction counters like SRRIP to insert new lines near eviction, while Ampere and Blackwell GPUs use SASS hints like evict-first and cache-streaming to demote or bypass streaming loads."
        ),
    },
    {
        "id": 39,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "Inclusive vs. Exclusive vs. Non-Inclusive (NINE) Caches",
        "question": "What is the difference between inclusive, exclusive, and non-inclusive cache hierarchies?",
        "answer": (
            "An inclusive L2 duplicates every line in L1 and back-invalidates L1 on L2 eviction, whereas an exclusive L2 stores only victim lines evicted from L1. "
            "Modern GPUs use non-inclusive hierarchies where L2 neither forces back-invalidations on L1 nor forbids shared residency, allowing streaming TMA tiles to bypass L1 cleanly."
        ),
    },
    {
        "id": 40,
        "domain": "4. Cache Hierarchy & Memory Systems",
        "topic": "SRAM vs. DRAM Row Buffers & DDR5 vs. GDDR7 vs. HBM3e",
        "question": "How do SRAM and DRAM differ physically, what is a DRAM row buffer, and how do DDR5, GDDR7, and HBM3e compare?",
        "answer": (
            "On-chip SRAM uses fast six-transistor latches, while off-chip DRAM stores charge in tiny capacitor arrays backed by per-bank SRAM row buffers where open-row hits are three times faster than bank conflicts. "
            "DDR5 targets high-capacity CPU channels, GDDR7 uses high-speed board signaling for consumer GPUs, and HBM3e stacks wide-bus DRAM dies on a silicon interposer for multi-terabyte bandwidth."
        ),
    },
    # --- 5. Modern GPU Architecture & Programming Model (Q41-Q50) ---
    {
        "id": 41,
        "domain": "5. Modern GPU Architecture",
        "topic": "SIMT Warps vs. CPU SIMD",
        "question": "How does GPU SIMT execution in thirty-two-thread warps differ from CPU SIMD vector instructions?",
        "answer": (
            "In CPU SIMD, one single thread explicitly packs values into wide vector registers managed by the compiler. "
            "In GPU SIMT, programmers write scalar code per thread while hardware groups thirty-two threads into a warp that shares instruction issue and manages thirty-two-bit branch-divergence masks automatically."
        ),
    },
    {
        "id": 42,
        "domain": "5. Modern GPU Architecture",
        "topic": "Thread, Warp, CTA & Grid Mapping to SMSP, SM & GPC",
        "question": "How do CUDA threads, warps, thread blocks, and clusters map onto GPU hardware units?",
        "answer": (
            "Threads map to SIMD lanes, and post-Volta SMs statically partition forty-eight warps modulo four across four SMSP sub-cores, each with a twelve-warp CGGTY greedy-then-youngest scheduler. "
            "All four sub-cores funnel memory requests through a four-to-one MIO arbiter into one SM's shared memory, L1 cache, and thread-block barriers. "
            "At the chip level, Hopper and Blackwell co-schedule thread-block clusters inside one graphics processing cluster across shared L2 slices."
        ),
    },
    {
        "id": 43,
        "domain": "5. Modern GPU Architecture",
        "topic": "Hiding 500-Cycle Latency via Zero-Overhead Warp Switching",
        "question": "How do in-order GPU cores hide five-hundred-cycle DRAM latency without reorder buffers or branch speculation?",
        "answer": (
            "Instead of deep speculation for one thread, each GPU core holds a quarter-megabyte SRAM register file keeping up to forty-eight or sixty-four warps resident simultaneously. "
            "Whenever the active warp hits a scoreboard stall, the warp scheduler switches to another ready warp on the very next cycle with zero context-switch cost."
        ),
    },
    {
        "id": 44,
        "domain": "5. Modern GPU Architecture",
        "topic": "Pre-Volta Operand Collectors vs. Post-Volta 23-Bit SASS Control",
        "question": "How did post-Volta NVIDIA GPUs replace hardware operand collectors with twenty-three-bit SASS control words?",
        "answer": (
            "Pre-Volta GPUs tracked register hazards dynamically in twelve thousand busy bits and sixteen-bank operand collectors per SM. "
            "Post-Volta GPUs use static four-bit compiler stalls over a two-bank register file and four-slot RFC reuse cache for fixed-latency math pipes. "
            "Variable-latency memory and special math instead use six per-warp counters, tracking WrBar for RAW hazards and RdBar for WAR hazards at DEPBAR."
        ),
    },
    {
        "id": 45,
        "domain": "5. Modern GPU Architecture",
        "topic": "Trap Question: Is GPU Local Memory On-Chip SRAM?",
        "question": "Is GPU Local Memory fast on-chip SRAM, and how does it differ from Shared Memory?",
        "answer": (
            "No, GPU Local Memory physically resides in off-chip global DRAM cached through L1 and L2, where local refers only to per-thread private scope. "
            "Compiler register spills go to Local Memory interleaved four bytes per lane for coalescing, whereas Shared Memory is fast user-managed thirty-two-bank on-chip SRAM."
        ),
    },
    {
        "id": 46,
        "domain": "5. Modern GPU Architecture",
        "topic": "Shared-Memory Bank Conflicts & XOR F2 Swizzling vs. Padding",
        "question": "What causes a shared-memory bank conflict, and why use XOR swizzling instead of classic column padding?",
        "answer": (
            "Shared memory has thirty-two four-byte banks, so reading distinct words in the same bank serializes into multiple wavefronts, whereas reading the identical word broadcasts in one cycle. "
            "Padding columns wastes SRAM and breaks vector alignment, whereas XORing row bits into bank indices eliminates conflicts on aligned one-hundred-and-twenty-eight-byte tiles with zero wasted space and bounds narrower sixty-four-byte tiles to two-way conflicts."
        ),
    },
    {
        "id": 47,
        "domain": "5. Modern GPU Architecture",
        "topic": "Tensor Cores vs. CUDA Cores & BF16 vs. FP16 / FP8 / FP4",
        "question": "How do Tensor Cores differ from CUDA cores, and why do LLMs prefer BF16 over FP16 alongside FP8 and FP4?",
        "answer": (
            "CUDA cores execute scalar fused multiply-adds per thread, while Tensor Cores compute whole warp-level matrix tiles at roughly an order of magnitude higher throughput per watt. "
            "Unlike FP16 which has a narrow five-bit exponent prone to overflow, BF16 keeps the full eight-bit exponent range of FP32, while FP8 and FP4 further cut memory traffic for inference."
        ),
    },
    {
        "id": 48,
        "domain": "5. Modern GPU Architecture",
        "topic": "Async Copies: LDGSTS + DEPBAR vs. TMA + mbarrier",
        "question": "How do Ampere async copies and Hopper or Blackwell TMA differ from classic register-staged loads?",
        "answer": (
            "Classic loads stage tiles through warp registers before writing shared memory, wasting register capacity. "
            "Ampere async copies bypass registers using per-warp FIFO dependency barriers, and Blackwell TMA offloads multi-dimensional address math and swizzling to a dedicated DMA unit synchronized via byte-counted barriers."
        ),
    },
    {
        "id": 49,
        "domain": "5. Modern GPU Architecture",
        "topic": "CUTLASS, CuTe, FlashAttention & FlashInfer PagedAttention",
        "question": "What are CUTLASS, CuTe, FlashAttention, and FlashInfer's PagedAttention?",
        "answer": (
            "CUTLASS is NVIDIA's C plus plus template library for Tensor Core kernels, built on CuTe's hierarchical shape-and-stride layout algebra. "
            "FlashAttention fuses attention tiling and online softmax inside on-chip SRAM to avoid quadratic DRAM traffic, while FlashInfer stores serving key-value caches in non-contiguous pages like virtual memory."
        ),
    },
    {
        "id": 50,
        "domain": "5. Modern GPU Architecture",
        "topic": "BAR.SYNC (__syncthreads) vs. MEMBAR.GL (__threadfence)",
        "question": "What is the difference between a thread-block barrier and a global memory fence on a GPU?",
        "answer": (
            "A thread-block barrier halts warp execution until all sibling warps inside the CTA arrive and orders CTA-scope memory accesses. "
            "By contrast, a global memory fence is strictly a device-scope memory-ordering fence rather than an execution barrier, so no other warp waits. "
            "It orders the calling thread's prior global writes before its subsequent accesses, requiring matching atomic, volatile, or L1-bypassing reads on observing SMs under the CUDA memory model."
        ),
    },
    # --- 6. Quantitative Cache Locality Theory (Q51-Q56) ---
    {
        "id": 51,
        "domain": "6. Cache Locality Theory",
        "topic": "Temporal vs. Spatial Locality",
        "question": "How do temporal locality and spatial locality differ, and which hardware structures exploit each?",
        "answer": (
            "Temporal locality is re-accessing the exact same address soon, exploited by cache residency, LRU replacement, and register reuse. "
            "Spatial locality is accessing nearby virtual or physical addresses in the reference stream, exploited by wide cache lines, thirty-two-byte sector coalescing, spatial prefetchers, and open DRAM row buffers."
        ),
    },
    {
        "id": 52,
        "domain": "6. Cache Locality Theory",
        "topic": "Mattson's Stack Algorithm, LRU Reuse Distance & HRD",
        "question": "What are Mattson's stack inclusion property, LRU reuse distance, and Hierarchical Reuse Distance?",
        "answer": (
            "LRU reuse distance counts distinct cache blocks touched since the previous access to the same block. "
            "Mattson proved that stack-inclusion policies evaluate all cache sizes in one pass, and specifically under fully associative LRU an access hits at capacity C if and only if its reuse distance is below C. "
            "Hierarchical Reuse Distance, or HRD, extends single-block profiling by tracking coupled reuse-distance histograms across coarse pages or tags and fine cache lines or sectors."
        ),
    },
    {
        "id": 53,
        "domain": "6. Cache Locality Theory",
        "topic": "Belady's Anomaly (FIFO vs. LRU)",
        "question": "What is Belady's anomaly, and why can fully associative LRU never suffer from it?",
        "answer": (
            "Belady's anomaly occurs when enlarging a cache actually increases total cache misses, which famously happens under FIFO replacement. "
            "Fully associative LRU is mathematically immune because Mattson's stack inclusion guarantees every block kept in a smaller LRU cache is also kept in any larger LRU cache."
        ),
    },
    {
        "id": 54,
        "domain": "6. Cache Locality Theory",
        "topic": "Reuse Time O(1) vs. Reuse Distance O(log M) & No K-Run Strawman",
        "question": "What is the difference between reuse time and reuse distance, and why can't you claim K-fold speedup just from plotting a K-point miss-ratio curve?",
        "answer": (
            "Reuse time counts raw references between two touches in constant time via one hash lookup, whereas reuse distance counts unique blocks in logarithmic time via an Olken tree. "
            "Because Mattson's stack algorithm already builds all K fully associative LRU capacity points in one pass, claiming K-fold speedup over K separate LRU runs is a strawman. "
            "Instead, HOTL is a constant-time analytical miss-ratio estimator from reuse-time histograms and boundary terms that avoids ten-to-twenty-fold slower logarithmic stack trees."
        ),
    },
    {
        "id": 55,
        "domain": "6. Cache Locality Theory",
        "topic": "Denning Window Footprint & HOTL Miss-Ratio Inversion",
        "question": "How does Higher-Order Locality Theory estimate a miss-ratio curve from a constant-time reuse-time histogram without trees?",
        "answer": (
            "Window footprint is the average number of distinct blocks in a sliding window of length w, estimated in constant time from the interior reuse-time histogram plus first-touch prefix and last-touch suffix boundary terms. "
            "Under boundary-completed stationarity, extending window w by one step adds a new block when reuse time exceeds w, so inverting footprint at capacity C yields HOTL's analytical miss-ratio estimate at fill time."
        ),
    },
    {
        "id": 56,
        "domain": "6. Cache Locality Theory",
        "topic": "Asymptotic Footprint Concavity, Finite Boundaries & Jensen's Inequality",
        "question": "When is window footprint concave in HOTL, and how do finite-trace boundaries and Jensen's inequality enter locality modeling?",
        "answer": (
            "Under asymptotic boundary-completed HOTL accounting, discrete footprint slope equals the tail probability that reuse time exceeds w, which is non-increasing with w and makes asymptotic footprint concave. "
            "On ultra-short unpadded finite traces, endpoint windows can introduce tiny local boundary deviations that vanish on long GPU traces. "
            "For concave footprint, Jensen's inequality bounds the small multi-phase gap from replacing fluctuating instantaneous fill times with one trace-averaged fill time."
        ),
    },
    # --- 7. Machine Learning & Sequence Modeling (Q57-Q62) ---
    {
        "id": 57,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Autoregressive GPT-2 vs. Masked Bidirectional Encoders",
        "question": "Why did Chapter 3 use causal autoregressive GPT-2 while Chapter 4 used a bidirectional masked encoder?",
        "answer": (
            "Chapter 3 generates brand-new synthetic memory traces token by token from scratch without future inputs, requiring GPT-2's causal left-to-right probability factorization. "
            "In Chapter 4, the entire instruction window is already observed, so a bidirectional masked encoder leverages both past and future locality context to recover hidden stalls."
        ),
    },
    {
        "id": 58,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Quadratic Self-Attention vs. Linear Router Attention",
        "question": "Why does standard self-attention scale quadratically with window length, and how does router attention make it linear?",
        "answer": (
            "Standard dot-product attention multiplies queries against keys across every token pair in the window, forming a quadratic attention matrix. "
            "Router attention routes tokens through a small fixed bank of learnable router vectors that gather global window context and broadcast it back in linear time."
        ),
    },
    {
        "id": 59,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Why Tabular GANs & VAEs Fail on Memory Traces",
        "question": "Why do tabular GANs and VAEs struggle on memory traces compared to autoregressive Transformers with reuse distance?",
        "answer": (
            "Standard tabular GANs and VAEs sample rows independently, destroying the multi-row sequential loop order that governs cache hits and misses. "
            "GANs also suffer discrete gradient instability while VAEs blur sharp discrete block boundaries through continuous Gaussian latents."
        ),
    },
    {
        "id": 60,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Cross-Entropy, Teacher Forcing & Exposure Bias",
        "question": "What are cross-entropy loss, teacher forcing, and exposure bias in sequence generation?",
        "answer": (
            "Cross-entropy minimizes negative log-likelihood of the ground-truth next token. "
            "Teacher forcing feeds clean ground-truth prefix tokens during training, whereas inference feeds back the model's own sampled tokens, so early sampling errors can push generation out of distribution, known as exposure bias."
        ),
    },
    {
        "id": 61,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Self-Supervised Learning & Zero-Shot Transfer vs. Fine-Tuning",
        "question": "What is self-supervised learning, and how does zero-shot transfer differ from per-workload fine-tuning?",
        "answer": (
            "Whereas supervised learning trains on explicit external target labels, self-supervised learning creates pretext targets from input structure itself, such as masking fifteen percent of locality features for reconstruction. "
            "Zero-shot transfer applies frozen pre-trained weights directly to unseen programs with zero gradient updates, whereas fine-tuning optimizes weights on each trace."
        ),
    },
    {
        "id": 62,
        "domain": "7. Machine Learning & Sequence Modeling",
        "topic": "Huber Loss vs. MSE (L2) and MAE (L1)",
        "question": "Why use Huber loss instead of squared error or pure absolute error when supervising stall scores?",
        "answer": (
            "Squared L2 loss amplifies rare five-hundred-cycle DRAM stall spikes quadratically and distorts normal cache phases, while pure L1 loss has discontinuous gradients at zero. "
            "Huber loss behaves quadratically near zero for smooth convergence and switches to linear tails on large outliers for robustness."
        ),
    },
    # --- 8. Optimization, Statistics & Evaluation Metrics (Q63-Q70) ---
    {
        "id": 63,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "1D Total Variation & Condat Taut-String vs. L2 Smoothing",
        "question": "Why does 1D total-variation smoothing keep sharp phase cliffs while L2 moving averages blur them?",
        "answer": (
            "Quadratic L2 penalties punish one single jump ten times more than ten small steps of one-tenth height, forcing sharp phase cliffs to round into blurry ramps. "
            "L1 total variation penalizes one sharp step identically to gradual steps, and Condat's taut-string algorithm solves it exactly in linear CPU time."
        ),
    },
    {
        "id": 64,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "PELT Change-Point Detection & BIC Log-Length Penalty",
        "question": "How does PELT find exact change points in expected linear time, and why use a log-length penalty?",
        "answer": (
            "Standard dynamic programming checks every prior split index in quadratic time, whereas PELT permanently prunes candidates that can never beat a newer split, achieving exact optimality in expected linear time under bounded segment density. "
            "While worst-case runtime on changepoint-free plateaus remains quadratic, scaling the BIC split penalty with log trace length prevents false noise splits on long traces."
        ),
    },
    {
        "id": 65,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "Log-Scaling Reuse Distance & Z-Score Standardization",
        "question": "Why cap cold misses and log-scale reuse distance before Z-scoring, and why add an epsilon floor?",
        "answer": (
            "After capping infinite cold-miss distances at a finite sentinel, raw reuse distances still span eight orders of magnitude with heavy Pareto tails, so log-one-plus scaling maps power-of-two cache sizes onto balanced linear steps. "
            "Z-scoring then centers mean zero and unit variance across diverse programs, using a small denominator epsilon guard so flat zero-variance loops never divide by zero."
        ),
    },
    {
        "id": 66,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "Geometric, Harmonic & Arithmetic Means Plus WMAPE, P50 & P90",
        "question": "When should you use geometric, harmonic, or arithmetic means in architecture benchmarks, and what are WMAPE, P50, and P90?",
        "answer": (
            "Geometric mean is the standard equal-weight summary for dimensionless speedup ratios because design rankings stay invariant to baseline choice, while harmonic mean aggregates rates like IPC across equal-instruction workloads. "
            "Arithmetic mean summarizes additive cycle counts, unweighted MAPE, and percentage-point curve MAE, whereas WMAPE weights errors by total traffic volume. "
            "Alongside means, reporting the P50 median and P90 ninetieth-percentile tail characterizes skewed kernel distributions without single-outlier distortion."
        ),
    },
    {
        "id": 67,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "APE (%) vs. MAE (pp), Exact Stack vs. NCU Ground Truth & Thesis Axis Convention",
        "question": "What is the difference between percent relative error and percentage-point error, how do Pearson and Spearman differ, and how do your slides segregate the thesis dashboard?",
        "answer": (
            "Moving from fifty-percent misses to fifty-two percent is two percentage points MAE versus four percent relative APE, while Pearson measures linear proportionality and Spearman measures monotonic design ranking. "
            "Multi-size miss-ratio curves validate analytical HOTL estimators against a software exact LRU stack in percentage points. "
            "Silicon counter accuracy validates the fixed-capacity cache state machine against hardware Nsight Compute counters in percent relative error, never mixing the two. "
            "While our thesis dashboard shared one compact chart with unit labels, Pages thirty-eight, thirty-nine, and forty-four use separate horizontal scales and Page forty isolates the shaded HOTL rows on a dedicated axis."
        ),
    },
    {
        "id": 68,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "Calibration vs. Ablation vs. Data Leakage & Meaning of HOTL-Guided in Thesis",
        "question": "How do simulator calibration, ablation, sensitivity sweeps, and data leakage differ, and does HOTL-guided in your thesis mean HOTL tunes runtime cache counters?",
        "answer": (
            "Calibration measures fixed hardware latencies once on standalone micro-probes before freezing simulator parameters. "
            "Ablation disables one mechanism at a time to prove each part is load-bearing, sensitivity sweeps vary sizes or compression ratios, and data leakage means tuning parameters on test benchmarks, which we strictly avoid. "
            "Similarly, calling our Chapter 5 cache diagram HOTL-guided means offline working-set regime diagnosis around the L1 wall, never feeding HOTL predictions into runtime Nsight Compute counters."
        ),
    },
    {
        "id": 69,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "Benchmark Suites: SPEC, GAP, NPB, Rodinia, PolyBench & SOL-ExecBench",
        "question": "What workloads do SPEC CPU2017, GAP, NAS Parallel Benchmarks, Rodinia, PolyBench, and SOL-ExecBench represent?",
        "answer": (
            "SPEC CPU2017 covers general integer and floating-point CPU applications, GAP covers irregular pointer-chasing graph analytics, and NAS covers multi-threaded OpenMP scientific solvers. "
            "On GPUs, Rodinia and PolyBench cover classical heterogeneous and linear-algebra kernels, while SOL-ExecBench, FlashInfer, and CUTLASS cover modern AI and LLM operators."
        ),
    },
    {
        "id": 70,
        "domain": "8. Optimization, Statistics & Metrics",
        "topic": "Why Rust for High-Speed Multi-Core Architecture Simulation",
        "question": "Why implement GPUsim in Rust rather than Python or pointer-heavy C plus plus?",
        "answer": (
            "Simulating one hundred and seventy SMs at over half a million instructions per second demands compact host cache locality and data-race-free multithreading. "
            "Rust compiles flat arena arrays directly to native machine code with zero garbage-collection pauses, and safe Rust's ownership and Send and Sync type system prevents data races across twelve-thread parallel event windows at compile time."
        ),
    },
]
