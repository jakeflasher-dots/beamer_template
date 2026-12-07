# Unified PhD Thesis Defense Verbatim Transcript (Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing)

- **Whole Final Slide PDF (`113` formal + `68` appendix = `181` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)
- **Target Defense Pacing (`1.3X` Speed)**: Calibrated to **`39–41 minutes` at `1.3X` (`atempo=1.3`)** inside the strict `45-minute` defense limit (`~52 minutes` at `1.0X` base Edge-TTS rate)
- **Analytical `1.3X` Duration (`40:06`, `2405.8s` | `1.0X` Base: `52:08`)**: [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3) *(pending TTS synthesis upon request)*
- **Additional Speed Targets**: [`final_defense_audio_1x_en.mp3`](./final_defense_audio_1x_en.mp3), [`final_defense_audio_1.5x_en.mp3`](./final_defense_audio_1.5x_en.mp3), [`final_defense_audio_2.5x_en.mp3`](./final_defense_audio_2.5x_en.mp3), [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)
- **Voice & Video Sync**: `en-US-BrianMultilingualNeural` calibrated at `1.3X` pace (`0.65s` slide transitions; timestamps below reflect `1.3X` delivery)

---

## PDF Page 1 (Opening & Overview) — Slide 0 (Cover): Locality-Driven Workload Synthesis and Trace Acceleration for Accurate and Fast Architectural Simulation [`00:00 - 00:13`, `13.1s`]

Good morning, Chairperson, committee members, and guests. My name is Chengao Shi, supervised by Professor Wei Zhang and Professor Jiang Xu. Today I present my dissertation on locality-driven workload synthesis and trace acceleration for fast, accurate chip simulation.

## PDF Page 2 (Opening & Overview) — Slide 1 / 112: Why Chip Design Needs Simulation (1/2): Testing Unbuilt Silicon [`00:14 - 00:31`, `17.5s`]

Before fabricating a modern processor that costs over fifty million dollars, chip architects face a fundamental question. How do we size cores, memory caches, and data queues before any hardware circuits exist? At this early design stage, called pre-RTL exploration, engineers rely on software simulators to test hundreds of candidate designs.

## PDF Page 3 (Opening & Overview) — Slide 2 / 112: Why Chip Design Needs Simulation (2/2): The 10^5x Speed Wall [`00:32 - 00:53`, `20.9s`]

However, as the red bars on the right illustrate, detailed cycle-level software simulators hit a severe speed wall. Because software must tick every internal wire and queue on every single clock cycle, simulation runs one hundred thousand times slower than real silicon. One second of real AI or server execution takes days of simulator time, turning a hundred-design sweep into weeks.

## PDF Page 4 (Opening & Overview) — Slide 3 / 112: Foundation Primer — Caches (1/2): Fast Workbench vs. Distant Warehouse [`00:53 - 01:17`, `23.3s`]

To see why simulators spend most of their effort on memory, let us build a simple physical picture of a cache. Think of the processor core as a carpenter working at a tiny, fast workbench on the chip called SRAM cache, which responds in about four clock cycles. Off-chip main memory, called DRAM, is a giant distant warehouse that takes two hundred to five hundred cycles per trip.

## PDF Page 5 (Opening & Overview) — Slide 4 / 112: Foundation Primer — Caches (2/2): Fixed-Size Cache Lines (64B / 128B) [`01:17 - 01:38`, `20.6s`]

Crucially, hardware never walks to that distant warehouse to fetch a single four-byte number by itself. Instead, memory always moves fixed-size contiguous boxes of bytes called cache lines, specifically sixty-four bytes on CPUs and one hundred twenty-eight bytes on GPUs. For example, because one standard floating-point number occupies four bytes, one sixty-four-byte CPU cache line packs sixteen neighboring numbers together.

## PDF Page 6 (Opening & Overview) — Slide 5 / 112: Foundation Primer — Reuse Distance (1/2): Counting Distinct Lines [`01:39 - 02:05`, `26.0s`]

How can we predict whether a memory request will still sit on that fast workbench without re-simulating every possible cache size? In nineteen seventy, Mattson introduced Reuse Distance, written as RD, which counts how many distinct cache lines were touched since we last used the same line. In the stream on the left, between two touches to Line A, the program touches B, C, and B again, which is two distinct lines, so RD equals two.

## PDF Page 7 (Opening & Overview) — Slide 6 / 112: Foundation Primer — Reuse Distance (2/2): Sizing All Caches in One Pass [`02:05 - 02:29`, `23.6s`]

Think of your cache as a stack of books where every book you read moves straight to the top. Because only two distinct books, B and C, sit above Book A, any workbench that holds at least three books guarantees a cache hit, while a two-book workbench misses. This stack inclusion rule lets one single Reuse Distance pass predict miss-ratio curves, or MRCs, across every cache size at once.

## PDF Page 8 (Opening & Overview) — Slide 7 / 112: Three Simulation Bottlenecks (1/3): Idle GPU Stalls & Sectored Caches [`02:30 - 02:51`, `21.9s`]

Yet when we apply classical locality to modern heterogeneous systems, three distinct simulation bottlenecks emerge. First, in Part I on GPUs, massive parallel cores sit completely stalled on off-chip memory for roughly eighty percent of all clock cycles, while existing simulators still tick every empty clock. Even worse, modern GPUs split each one-hundred-twenty-eight-byte cache line into four thirty-two-byte sectors, breaking flat Reuse Distance math.

## PDF Page 9 (Opening & Overview) — Slide 8 / 112: Three Simulation Bottlenecks (2/3): Confidential Traces & Slow Sweeps [`02:52 - 03:11`, `19.2s`]

Second, in Part II on memory systems, cloud customers cannot share proprietary binaries or raw memory traces outside corporate boundaries due to strict confidentiality. Meanwhile, sweeping a ten-million-request trace across dozens of cache and DRAM settings in the gem5 simulator takes weeks. Architects therefore need a ten-times-shorter, confidentiality-preserving synthetic trace that still reproduces exact cache behavior.

## PDF Page 10 (Opening & Overview) — Slide 9 / 112: Three Simulation Bottlenecks (3/3): Repetitive Steady-State CPU Loops [`03:12 - 03:30`, `18.5s`]

Third, in Part III on out-of-order CPUs, even sampled five-hundred-million-instruction slices still take five hours per design configuration. Over eighty percent of each slice merely repeats already-warm steady-state inner loops that no longer change hardware state. Yet naively cutting short disconnected snippets wipes out warm multi-megabyte caches and introduces over twenty-six percent performance error.

## PDF Page 11 (Opening & Overview) — Slide 10 / 112: One Locality Principle, Three Tailored Forms (1/2): GPU & Memory [`03:31 - 03:53`, `21.9s`]

My dissertation resolves all three bottlenecks through one unified thesis, tailoring locality to each hardware paradigm's physical unit of data movement. In Part I, Chapter 3, GPUsim jumps deterministically across eighty percent idle GPU stalls and models coupled thirty-two-byte cache sectors in constant time. In Part II, Chapter 4, Tab-RD replaces fragile decimal addresses inside a generative transformer with symbolic sixty-four-byte stack Reuse Distance.

## PDF Page 12 (Opening & Overview) — Slide 11 / 112: One Locality Principle, Three Tailored Forms (2/2): CPU & Roadmap [`03:54 - 04:14`, `20.6s`]

Finally, in Part III, Chapter 5, VitaBeta uses sixty-four-byte Reuse Distance to separate overlapping CPU stalls and retain only ordered phase-transition windows. Together, these three tools deliver nine-times to over twenty-times speedups with single-digit error across seven hundred seventy workloads. Notice the blue button at the bottom right, which links to our full mathematical archive in the Appendix whenever needed.

## PDF Page 13 (Part I · Ch. 3 (GPUsim)) — Slide 12 / 112: Next-Event GPU Simulation & Sectored Cache Locality [`04:15 - 04:25`, `10.0s`]

Let us begin with Part I, Chapter 3, GPUsim, submitted to ISCA. Here we accelerate pre-RTL GPU core timing and sectored cache exploration across NVIDIA Ampere and Blackwell architectures.

## PDF Page 14 (Part I · Ch. 3 (GPUsim)) — Slide 13 / 112: Motivation: Sizing Unbuilt GPU Cores & Caches Before Hardware Design [`04:26 - 04:44`, `18.9s`]

Why do GPU architects urgently need faster pre-RTL simulation today? Before writing hardware circuits for a new AI accelerator, architects must sweep core counts, cache capacities, and memory bandwidth across hundreds of kernels. Cycle-by-cycle GPU simulators crawl at twenty-six to fifty-four thousand instructions per second, while exact Reuse Distance search trees add another ten-times slowdown.

## PDF Page 15 (Part I · Ch. 3 (GPUsim)) — Slide 14 / 112: GPU Primer — Threads to Silicon (1/2): 32-Thread Lockstep Warps [`04:45 - 05:07`, `21.6s`]

To understand how GPUsim breaks both barriers without losing accuracy, let us first build a clear picture of how an NVIDIA GPU executes a program. Instead of running one heavy thread, a GPU groups thirty-two parallel threads into a lockstep squad called a Warp. Under Single-Instruction, Multiple-Threads execution, called SIMT, all thirty-two threads in a warp march through the exact same instruction together.

## PDF Page 16 (Part I · Ch. 3 (GPUsim)) — Slide 15 / 112: GPU Primer — Threads to Silicon (2/2): GPU Cores (SMs) & Shared L2 [`05:07 - 05:30`, `22.6s`]

Several warps are grouped into a Thread Block, also called a CTA, and assigned to a physical GPU core called a Streaming Multiprocessor, or SM. An RTX 3090 Ti Ampere chip packs eighty-four SMs, while an RTX 5090 Blackwell chip scales to one hundred seventy SMs. All SMs connect through an on-chip crossbar network of thirty-two-byte links to a shared L2 cache and off-chip GDDR memory.

## PDF Page 17 (Part I · Ch. 3 (GPUsim)) — Slide 16 / 112: GPU Primer — Sectored Caches (1/2): Over-Fetch vs. Tag-Storage Dilemma [`05:31 - 05:50`, `19.2s`]

Now look closely at how a GPU cache stores data, because it differs fundamentally from a standard CPU cache. If a GPU always fetched whole one-hundred-twenty-eight-byte lines on scattered reads, seventy-five percent of the memory bus would carry unused bytes. Conversely, shrinking the entire cache line to thirty-two bytes would quadruple the on-chip address-tag storage hardware.

## PDF Page 18 (Part I · Ch. 3 (GPUsim)) — Slide 17 / 112: GPU Primer — Sectored Caches (2/2): One 128B Tag + Four 32B Sectors [`05:50 - 06:14`, `23.7s`]

Modern NVIDIA GPUs get the best of both worlds using a Sectored Cache, shown on the right. Let us check the byte arithmetic step by step. One float is four bytes, eight threads read thirty-two bytes to form one Sector, and all thirty-two threads read one hundred twenty-eight bytes to form one Cache Line. Hardware stores one shared one-hundred-twenty-eight-byte address tag paired with four independent thirty-two-byte sector valid bits.

## PDF Page 19 (Part I · Ch. 3 (GPUsim)) — Slide 18 / 112: GPU Primer — Warp Coalescing (1/3): Aligned Contiguous Access (A[tid]) [`06:15 - 06:39`, `23.9s`]

Let us trace what happens when all thirty-two threads in a warp issue a memory load at the same instant, a hardware step called Warp Coalescing. In Case 1, when thread tid reads aligned array element A of tid, thirty-two threads times four bytes spans bytes zero through one hundred twenty-seven. That touches exactly one address tag and activates all four thirty-two-byte sectors, achieving one hundred percent useful byte transfer.

## PDF Page 20 (Part I · Ch. 3 (GPUsim)) — Slide 19 / 112: GPU Primer — Warp Coalescing (2/3): Shifted +32B Access (A[tid+8]) [`06:39 - 07:01`, `21.9s`]

Now watch Case 2, when the code shifts by eight floats to A of tid plus eight. Eight floats times four bytes shifts the warp forward by thirty-two bytes, spanning bytes thirty-two through one hundred fifty-nine across two neighboring address tags. Because the cache is sectored, hardware fetches only three sectors from Line 0 and one sector from Line 1, transferring zero wasted bytes.

## PDF Page 21 (Part I · Ch. 3 (GPUsim)) — Slide 20 / 112: GPU Primer — Warp Coalescing (3/3): Strided Gather (A[tid*32]) [`07:02 - 07:23`, `21.2s`]

Finally, look at Case 3, where threads stride by thirty-two floats so each thread lands one hundred twenty-eight bytes apart. Now the warp touches thirty-two separate one-hundred-twenty-eight-byte address tags and fetches thirty-two sectors, even though each thread uses only four bytes out of thirty-two. As we will see shortly, occupying thirty-two address tags at once rapidly evicts other lines from the cache.

## PDF Page 22 (Part I · Ch. 3 (GPUsim)) — Slide 21 / 112: GPU Primer — Inside One SM (1/2): Four Sub-Cores & Zero-Cycle Switching [`07:24 - 07:46`, `22.6s`]

Next, let us look inside one GPU core, or SM, to see how instructions actually issue. Hardware partitions each SM into four symmetric in-order sub-cores called SMSPs, and keeps every active warp's registers live inside a massive on-chip register bank. Because registers never need to be saved to memory, when one warp stalls on DRAM, the sub-core switches to another ready warp in zero clock cycles.

## PDF Page 23 (Part I · Ch. 3 (GPUsim)) — Slide 22 / 112: GPU Primer — Inside One SM (2/2): Static Stalls & Six Scoreboards [`07:47 - 08:07`, `20.2s`]

How does an in-order GPU sub-core know when a stalled warp is ready to resume without complex out-of-order CPU hardware? For fixed-latency math instructions, the NVIDIA compiler encodes an explicit stall-cycle count right inside each binary instruction word. For variable-latency memory loads, hardware maintains six per-warp Scoreboards, simple checklists that count how many thirty-two-byte sectors are still in flight.

## PDF Page 24 (Part I · Ch. 3 (GPUsim)) — Slide 23 / 112: GPU Primer — SIMT vs. Out-of-Order CPU: Why We Cannot Drop Warps [`08:08 - 08:32`, `24.0s`]

At this point, a natural question arises. If steady loops repeat on CPUs, why cannot we simply drop repetitive warps or loop iterations on GPUs? As this comparison shows, forty-eight warps on an SM synchronize at thread-block barriers called BAR.SYNC and merge misses inside a shared L1 cache. Dropping any warp would deadlock the barrier and corrupt shared cache state, so on GPUs we must accelerate the simulation engine itself.

## PDF Page 25 (Part I · Ch. 3 (GPUsim)) — Slide 24 / 112: Two Hardware Insights Unlocking GPUsim [`08:33 - 08:53`, `20.6s`]

Two physical properties of modern GPUs unlock GPUsim. First, once every resident warp on an SM is waiting on long GDDR memory loads, zero instructions can issue for hundreds of clocks, letting us jump straight to the next wakeup timestamp. Second, coupling each one-hundred-twenty-eight-byte tag with its four thirty-two-byte sectors lets us predict cache miss curves analytically in constant time.

## PDF Page 26 (Part I · Ch. 3 (GPUsim)) — Slide 25 / 112: Why Cycle-Driven GPU Simulators Crawl at 26--54 KIPS [`08:54 - 09:16`, `22.0s`]

Let us quantify that first bottleneck using KIPS, which stands for thousand simulated instructions per second. State-of-the-art cycle-stepped GPU simulators like Accel-Sim and MICRO 2025 crawl at twenty-six to fifty-four KIPS. Profiling across our workloads reveals why. GPU cores sit completely stalled on memory for nearly eighty percent of all cycles, yet cycle-stepped tools still poll seventy-six queues per SM on every empty clock.

## PDF Page 27 (Part I · Ch. 3 (GPUsim)) — Slide 26 / 112: SM Timing Redesign (1/2): Before — Shifting 76 Queues Every Idle Clock [`09:16 - 09:37`, `20.2s`]

Let us compare the SM timing architecture before and after our redesign. On the left, legacy cycle-driven simulators mimic physical hardware wires by shifting instruction slots and bitmask queues by one step on every single clock tick. Even when all forty-eight warps are asleep waiting four hundred cycles for DRAM, the host CPU executes thousands of empty loop iterations.

## PDF Page 28 (Part I · Ch. 3 (GPUsim)) — Slide 27 / 112: SM Timing Redesign (2/2): After — Six Readiness Timestamps & Sector Counts [`09:37 - 09:58`, `20.6s`]

On the right, GPUsim replaces per-cycle queue shifting with an exact Next-Event timestamp engine. Using the compiler's static stall count and six scoreboard readiness timestamps per warp, a warp's exact wakeup time is simply the maximum timestamp across its required scoreboards. Whenever all warps on an SM are waiting on memory, GPUsim advances the SM clock in one arithmetic jump.

## PDF Page 29 (Part I · Ch. 3 (GPUsim)) — Slide 28 / 112: Safe Cross-SM L2 Lookahead (1/3): Shared-Cache Causality Hazard [`09:59 - 10:22`, `23.6s`]

However, jumping clocks across eighty-four or one hundred seventy parallel SMs introduces a classic shared-cache causality hazard. Suppose SM 0 is at cycle two hundred and wants to jump straight to cycle six hundred, while SM 1 is at cycle two hundred ten. If SM 1 requests the same thirty-two-byte sector in shared L2 at cycle two hundred ten, jumping SM 0 early would miss their shared miss merge.

## PDF Page 30 (Part I · Ch. 3 (GPUsim)) — Slide 29 / 112: Safe Cross-SM L2 Lookahead (2/3): Minimum L2 Hit-Latency Horizon [`10:23 - 10:46`, `23.0s`]

How do we guarantee zero causality violations across SMs? We exploit physical hardware latency. No L2 cache response can ever return to an SM faster than the minimum L2 hit latency, namely two hundred ten cycles on Ampere and one hundred sixty cycles on Blackwell. That physical floor gives every SM a mathematically safe lookahead window within which no external SM event can alter its local state.

## PDF Page 31 (Part I · Ch. 3 (GPUsim)) — Slide 30 / 112: Safe Cross-SM L2 Lookahead (3/3): Exact DRAM Wakeup & Store Rules [`10:46 - 11:06`, `19.8s`]

When all SMs are stalled beyond that L2 hit horizon, a global min-heap pops in-flight DRAM sector fills in exact timestamp order and decrements each waiting warp's pending sector counter. When we validate our next-event engine against a cycle-stepped reference across identical hardware parameters, cycle drift is literally zero percent, while multi-SM synchronization adds under two percent overhead.

## PDF Page 32 (Part I · Ch. 3 (GPUsim)) — Slide 31 / 112: Worked GEMM Tile (1/3): Async Copy Burst & Short Barrier Jump [`11:07 - 11:27`, `20.6s`]

Let us make this concrete by tracing one real five-hundred-fourteen-cycle Tensor Core matrix-multiply tile step by step. During cycles zero through four, four warps issue asynchronous global-to-shared memory copies to load matrix tiles from GDDR6X memory. At cycle four, all warps hit a short six-cycle pipeline wait, and GPUsim jumps straight from cycle four to cycle ten in one step.

## PDF Page 33 (Part I · Ch. 3 (GPUsim)) — Slide 32 / 112: Worked GEMM Tile (2/3): Crossing 457 Stalled GDDR6X Cycles in 2 Jumps [`11:28 - 11:50`, `21.6s`]

At cycle ten, every warp hits DEPBAR, an instruction barrier that waits until pending asynchronous copy sectors finish arriving in shared memory. Cycle-stepped simulators would tick four hundred fifty-seven empty GDDR6X stall cycles one by one. Instead, GPUsim leaps cleanly to the safe L2 horizon at cycle two hundred twenty and then jumps straight to the sector fill at cycle four hundred sixty-seven.

## PDF Page 34 (Part I · Ch. 3 (GPUsim)) — Slide 33 / 112: Worked GEMM Tile (3/3): Tensor Math & Exact 514-Cycle Parity [`11:50 - 12:10`, `20.1s`]

At cycle four hundred sixty-seven, the pending sector counter hits zero, waking the warps to issue Tensor Core matrix math and finish at cycle five hundred fourteen. In total, twelve active issue clocks plus eight event jumps, just twenty simulation steps, reproduce all five hundred fourteen cycle-stepped clocks with zero cycle error, eliminating nearly ninety-eight percent of queue updates.

## PDF Page 35 (Part I · Ch. 3 (GPUsim)) — Slide 34 / 112: L1/TEX & L2 Tag-Sector Anatomy and DEPBAR Completion FIFOs [`12:11 - 12:34`, `22.9s`]

With core timing clear, let us examine how GPU caches actually manage tags, sectors, and asynchronous copies. As shown at the top, evicting one one-hundred-twenty-eight-byte tag invalidates up to four resident thirty-two-byte sectors together, whereas a sector miss under a resident tag refills only thirty-two bytes. Below, each warp tracks asynchronous copies in a completion-time queue so DEPBAR wakes at the exact moment the required batch finishes.

## PDF Page 36 (Part I · Ch. 3 (GPUsim)) — Slide 35 / 112: GPU Cache Pitfall 1 (1/2): CPU Tag-Only MSHRs Cause 44.5% L1 Error [`12:35 - 12:55`, `20.6s`]

Why did prior GPU simulators still suffer forty to eighty percent cache miss errors even when ticking every cycle? Let us unpack seven concrete hardware mechanisms, starting on the left with Miss Status Holding Registers, or MSHRs, the checklists that merge concurrent cache misses. Tracking misses only at one-hundred-twenty-eight-byte line granularity falsely merges requests to different thirty-two-byte sectors into hits.

## PDF Page 37 (Part I · Ch. 3 (GPUsim)) — Slide 36 / 112: GPU Cache Pitfall 1 (2/2): 4-Bit Per-Sector MSHRs Cut Error to 1.5% [`12:56 - 13:19`, `22.6s`]

On the right, GPUsim models four-bit sector masks inside every MSHR entry, matching real Ampere and Blackwell silicon. When Warp 0 misses on Sector 0, only bit zero is requested from L2. If Warp 1 arrives ten cycles later asking for Sector 2 of that same line, bit two is zero, so hardware issues a separate thirty-two-byte sector request while coalescing duplicate requests to Sector 0.

## PDF Page 38 (Part I · Ch. 3 (GPUsim)) — Slide 37 / 112: GPU Cache Pitfall 2 (1/2): Streaming Hints (LDG.EF) Protect Hot Tiles [`13:19 - 13:38`, `18.9s`]

Second, look at how compilers mark once-only streaming loads in L1 using the dot-EF cache hint on the left. Naively bypassing L1 altogether destroys immediate intra-tile reuse across warps in the same thread block. In GPUsim, streaming loads allocate at the eviction-candidate slot so sibling warps reuse the data immediately without evicting hot inner-loop tiles.

## PDF Page 39 (Part I · Ch. 3 (GPUsim)) — Slide 38 / 112: GPU Cache Pitfall 2 (2/2): Same-SM Store Residency vs. Shared-L2 Sync [`13:39 - 13:57`, `18.2s`]

Now look at the right half of Pitfall 2, covering global memory writes. When a warp issues a write-through global store STG, it updates only already-resident thirty-two-byte sectors inside its own SM's L1 cache while forwarding the write to shared L2. Modeling this exact write-no-allocate residency prevents false L1 write pollution across warps.

## PDF Page 40 (Part I · Ch. 3 (GPUsim)) — Slide 39 / 112: GPU Cache Pitfall 3 (1/2): Full-Sector Write-Validate vs. CPU RFO [`13:58 - 14:22`, `24.3s`]

Third, look at what happens at the shared L2 cache on the left when a GPU kernel writes output results back to memory. A conventional CPU cache triggers a Read-For-Ownership, or RFO, wasting DRAM read bandwidth to fetch ninety-six old bytes just to overwrite one sector! Instead, NVIDIA GPUs implement L2 Write-Validate, marking any overwritten full thirty-two-byte sector valid and dirty on-chip with zero DRAM reads, while sub-sector writes still read-merge.

## PDF Page 41 (Part I · Ch. 3 (GPUsim)) — Slide 40 / 112: GPU Cache Pitfall 3 (2/2): 8-Cycle Store Coalescer Prevents False Self-Hits [`14:23 - 14:44`, `21.6s`]

On the right half of Pitfall 3, before writes even reach L2 slices, hardware passes them through an eight-cycle, thirty-two-entry Store Coalescer buffer. When neighboring threads emit partial four-byte writes to the same thirty-two-byte sector across consecutive cycles, this buffer combines them into one clean sector write. Modeling that buffer prevents back-to-back warp stores from generating false self-hits or duplicate L2 sector traffic.

## PDF Page 42 (Part I · Ch. 3 (GPUsim)) — Slide 41 / 112: GPU Cache Pitfall 4 (1/2): Word-Interleaved Spills (Base + 128k + 4t) [`14:45 - 15:10`, `25.0s`]

Fourth, consider register spilling on the left, when a complex kernel runs out of registers and spills variables to local memory. Instead of placing each thread's variables far apart across thirty-two cache lines, the compiler interleaves addresses as Base plus one hundred twenty-eight k plus four t. Multiplying thread ID t by four packs all thirty-two threads into thirty-two times four equals one hundred twenty-eight contiguous bytes, coalescing into one fast L1 line!

## PDF Page 43 (Part I · Ch. 3 (GPUsim)) — Slide 42 / 112: GPU Cache Pitfall 4 (2/2): Blackwell Hardware TMA & mbarrier Bytes [`15:10 - 15:30`, `19.6s`]

Rounding out Pitfall 4 on the right, NVIDIA Blackwell introduces the Tensor Memory Accelerator, or TMA. TMA is a dedicated hardware copy engine that transfers multi-kilobyte tensor tiles directly from global memory into shared memory without occupying warp registers. GPUsim models TMA's asynchronous barrier byte counters so warps wake at the exact cycle the tile transfer completes.

## PDF Page 44 (Part I · Ch. 3 (GPUsim)) — Slide 43 / 112: Sizing Unbuilt GPU Caches: The Speed--Accuracy Profiling Dilemma [`15:31 - 15:52`, `21.6s`]

Now suppose an architect wants to sweep thirty candidate L1 and L2 cache sizes before choosing a chip layout. Running thirty separate cache simulations is wasteful, yet exact Mattson Reuse Distance trees update an ordered search structure on every memory access, slowing GPUsim down by more than ten times. Meanwhile, classical flat Reuse Distance mispredicts sectored GPU caches by over forty percentage points.

## PDF Page 45 (Part I · Ch. 3 (GPUsim)) — Slide 44 / 112: Tree-Free Locality Primer (1/2): Plain Step Gaps & Window Footprint [`15:53 - 16:12`, `19.2s`]

How can we compute cache miss-ratio curves in constant O-of-one time per access without maintaining a search tree? We build on Higher-Order Theory of Locality, or HOTL, starting with two simple quantities on the left. Reuse Time simply subtracts the previous timestamp when we touched a block from the current clock, requiring just one hash-table lookup.

## PDF Page 46 (Part I · Ch. 3 (GPUsim)) — Slide 45 / 112: Tree-Free Locality Primer (2/2): Footprint Slope Gives Miss Rate (HOTL) [`16:13 - 16:38`, `25.0s`]

From Reuse Time, we define Footprint, written as fp of w, which measures the average number of distinct cache lines touched inside any sliding time window of length w. Think of Denning and Ding's insight geometrically on the right. If a sliding window of length w touches C distinct cache lines, then a cache of capacity C just barely holds that window, so the discrete slope of Footprint yields the cache miss ratio.

## PDF Page 47 (Part I · Ch. 3 (GPUsim)) — Slide 46 / 112: GPU Sectored Locality (1/2): Coupled 128B Tag Survival Law [`16:38 - 16:57`, `18.3s`]

Why does classical flat HOTL break down on an NVIDIA GPU cache? Look at the coupled hit condition on the left. A GPU sector hit requires both that the parent one-hundred-twenty-eight-byte tag survived eviction and that the specific thirty-two-byte sector was fetched. Flat line and flat sector models ignore that physical coupling completely.

## PDF Page 48 (Part I · Ch. 3 (GPUsim)) — Slide 47 / 112: GPU Sectored Locality (2/2): Intra-Warp Thread Order Bounded < 0.4 pp [`16:57 - 17:13`, `15.2s`]

Second, look at intra-warp thread ordering on the right. Within a single warp instruction, thirty-two parallel threads can touch up to thirty-two distinct cache lines simultaneously. Any cache holding fewer tags than that intra-warp footprint suffers immediate self-eviction inside the very same warp instruction!

## PDF Page 49 (Part I · Ch. 3 (GPUsim)) — Slide 48 / 112: Volume-Clock HOTL (1/2): Advancing Time by Coalesced 128B Lines (V_t) [`17:13 - 17:35`, `21.9s`]

How does GPUsim capture both effects in constant O-of-one time? First, on the left, instead of ticking our locality clock once per thread or once per instruction, we advance a Coalesced Volume Clock by the exact number of unique one-hundred-twenty-eight-byte tags touched per warp bundle. Thus an aligned warp advances the clock by one tag, while a scattered warp advances it by thirty-two tags.

## PDF Page 50 (Part I · Ch. 3 (GPUsim)) — Slide 49 / 112: Volume-Clock HOTL (2/2): Online \mathcal{O(1) 5-Integer State Machine [`17:36 - 18:02`, `26.0s`]

Second, on the right, we attach a tiny five-integer software shadow record to each one-hundred-twenty-eight-byte tag in a flat hash table, storing one tag timestamp plus four sector timestamps. Taking the maximum of the tag reuse gap and the sector reuse gap feeds sixty-four logarithmic bins in O-of-one time with zero search trees! Crucially, those five integers exist purely in our software locality profiler, adding zero hardware overhead while sizing every candidate cache in one pass.

## PDF Page 51 (Part I · Ch. 3 (GPUsim)) — Slide 50 / 112: Worked 6-Step Sectored Trace (1/3): Cold Loads & Initial Sector Gap [`18:02 - 18:21`, `18.5s`]

Let us verify this with a concrete six-bundle walkthrough on a tiny two-tag sectored cache holding eight thirty-two-byte sectors. In Steps W0 through W2, warps touch Sector 0 and Sector 1 of Line 0, followed by Sector 0 of Line 1. Both tags fit comfortably inside our two-tag cache, with three valid sectors populated.

## PDF Page 52 (Part I · Ch. 3 (GPUsim)) — Slide 51 / 112: Worked 6-Step Sectored Trace (2/3): Warm Hit & Full 128B Tag Eviction [`18:22 - 18:46`, `24.0s`]

Watch Step W3 carefully as a warp requests Sector 0 of a third line, Line 2. Even though only three out of eight thirty-two-byte sectors were occupied, our cache holds only two address tags. Allocating Line 2 therefore evicts Line 0's tag and wipes out both Sector 0 and Sector 1 together! Consequently, when Step W4 re-requests Line 0 Sector 1, the real GPU cache suffers a coupled tag-eviction miss.

## PDF Page 53 (Part I · Ch. 3 (GPUsim)) — Slide 52 / 112: Worked 6-Step Sectored Trace (3/3): Broadcast Catches Post-Eviction Miss [`18:46 - 19:04`, `18.2s`]

Now compare the three locality predictors on that exact Step W4 access on the right. Flat thirty-two-byte Reuse Distance sees only three distinct sectors touched, far below the eight-sector capacity, so it falsely predicts a cache hit! Flat one-hundred-twenty-eight-byte Reuse Distance over-counts twelve sectors, whereas GPUsim's coupled five-integer state predicts the exact miss.

## PDF Page 54 (Part I · Ch. 3 (GPUsim)) — Slide 53 / 112: Locating Real Ampere (32 KiB) vs. Blackwell (16 KiB) L1 Knees [`19:05 - 19:25`, `20.2s`]

Across real Ampere RTX 3090 Ti and Blackwell RTX 5090 workloads, that coupled model matches exact sectored LRU miss-ratio curves within half a percentage point across all cache sizes from sixteen kilobytes to sixty-four megabytes. Notice the dashed orange knee on the curve. In a single simulation pass, GPUsim pinpoints the exact cache size where working-set misses flatten out.

## PDF Page 55 (Part I · Ch. 3 (GPUsim)) — Slide 54 / 112: Part I Evaluation (1/3): Zero-Tuning Calibration & 625-Workload Corpus [`19:26 - 19:48`, `21.6s`]

Let us keep our Part I evaluation concise across three slides, starting with hardware setup and workloads. We calibrate latency and bandwidth parameters strictly using forty isolated microbenchmarks on a real Ampere RTX 3090 Ti and a real Blackwell RTX 5090, never tuning on test applications. We then evaluate six hundred twenty-five blind workloads spanning scientific kernels, graph analytics, CUTLASS, and FlashInfer attention.

## PDF Page 56 (Part I · Ch. 3 (GPUsim)) — Slide 55 / 112: Part I Evaluation (2/3): 552.6 KIPS (21.3x) via Skipped Idle Stalls [`19:48 - 20:08`, `19.6s`]

Second, look at simulation speed on the left and why it happens on the right. GPUsim reaches five hundred fifty-three KIPS, delivering a twenty-one-point-three-times geometric-mean speedup over cycle-stepped baselines while using ten times less host memory. That speedup comes directly from deterministically jumping across roughly eighty percent stalled memory cycles, paying off on the very first run.

## PDF Page 57 (Part I · Ch. 3 (GPUsim)) — Slide 56 / 112: Part I Evaluation (3/3): Silicon NCU Counters & Online MRC Accuracy [`20:08 - 20:29`, `20.2s`]

Third, does jumping empty cycles sacrifice hardware accuracy? Validating directly against silicon Nsight Compute hardware counters across all six hundred twenty-five workloads, elapsed cycle rate error stays below ten percent on both Ampere and Blackwell, cutting prior simulator error in half. Meanwhile, online sectored MRC prediction stays within zero-point-four-four percentage points of exact LRU at twenty-four-times faster profiling speed.

## PDF Page 58 (Part I · Ch. 3 (GPUsim)) — Slide 57 / 112: Part I Scope Boundaries & Bridge to Confidential Memory Synthesis [`20:29 - 20:50`, `21.0s`]

Finally, let us state Part I's scope boundaries clearly and bridge to Part II. GPUsim requires executing the target binary once via NVBit to capture dynamic warp traces, and models single-GPU user kernels rather than operating-system drivers. What if an external enterprise customer cannot share their proprietary binary or raw trace at all? That question brings us directly to Part II.

## PDF Page 59 (Part II · Ch. 4 (Tab-RD)) — Slide 58 / 112: Memory Workload Synthesis Using Generative AI [`20:51 - 21:04`, `13.0s`]

Welcome to Part II, Chapter 4, Tab-RD, which received the Best Paper Award at ACM MEMSYS. Here we ask how to synthesize a compact, confidentiality-preserving memory trace for cache and DRAM exploration when raw binaries cannot be shared.

## PDF Page 60 (Part II · Ch. 4 (Tab-RD)) — Slide 59 / 112: Motivation (1/2): Corporate IP Boundaries & Weeks-Long gem5 Sweeps [`21:05 - 21:24`, `19.6s`]

Consider a cloud provider or enterprise customer whose proprietary database or AI service runs behind strict corporate confidentiality rules. Sharing executable binaries or raw ten-million-request Intel Pin memory traces externally is forbidden, which also blocks binary-level tools like SimPoint. Even internally, replaying ten million memory requests across a hundred cache and DRAM configurations in gem5 takes weeks.

## PDF Page 61 (Part II · Ch. 4 (Tab-RD)) — Slide 60 / 112: Motivation (2/2): Synthesizing a 10x Shorter Proxy for gem5 [`21:25 - 21:42`, `17.4s`]

Tab-RD resolves both barriers by training a compact generative model inside the customer boundary and exporting a ten-times-shorter, one-million-request synthetic proxy trace. Because the synthetic trace exposes zero proprietary program binaries and masks raw memory segments, architects outside can replay it directly inside unmodified gem5 to sweep caches and DRAM controllers.

## PDF Page 62 (Part II · Ch. 4 (Tab-RD)) — Slide 61 / 112: Why Statistical Synthesizers Fail (1/2): Five Coupled Request Fields [`21:43 - 22:06`, `23.3s`]

To see why prior synthetic trace generators struggle, look at the five coupled fields inside every memory request row on the top. Each row records the CPU Instruction Count gap IC, whether the operation is a Read or Write, the byte Address, and the transfer Size. The fifth field is the Program Counter PC, which is simply the instruction address identifying which load or store issued the request.

## PDF Page 63 (Part II · Ch. 4 (Tab-RD)) — Slide 62 / 112: Why Statistical Synthesizers Fail (2/2): Histograms Split Field Coupling [`22:07 - 22:24`, `17.5s`]

Classical statistical synthesizers like STM and HRD model those fields using separate marginal histograms and Markov chains. Splitting fields apart severs critical hardware couplings. For example, separating Reads from Writes hides shared cache-line hits when a Read immediately follows a Write to the same sixty-four-byte block, distorting downstream DRAM queue traffic.

## PDF Page 64 (Part II · Ch. 4 (Tab-RD)) — Slide 63 / 112: Tabular Sequence Modeling (1/2): Continuous Noise vs. Discrete Digits [`22:25 - 22:43`, `18.2s`]

Can modern generative AI learn the joint distribution across all fields instead? Continuous GANs and VAEs inject Gaussian noise that blurs discrete byte addresses across sixty-four-byte cache-line boundaries. Instead, we build upon REaLTabFormer, which encodes each tabular row as discrete base-ten digit tokens and trains a causal GPT-2 transformer across every column jointly.

## PDF Page 65 (Part II · Ch. 4 (Tab-RD)) — Slide 64 / 112: Tabular Sequence Modeling (2/2): Two Requirements — Spacing & Locality [`22:44 - 23:02`, `18.5s`]

However, an architecture-grade synthetic memory trace must satisfy two strict physical requirements simultaneously, shown at the bottom. First, it must preserve multi-size spatial and temporal cache locality across all cache capacities from bytes to megabytes. Second, it must sustain realistic request arrival rates so gem5's MSHR queues and DDR3 bank queues experience authentic contention.

## PDF Page 66 (Part II · Ch. 4 (Tab-RD)) — Slide 65 / 112: Ablation 1 (Tab-IC): Raw Instruction Counts Drain Memory Queues [`23:03 - 23:24`, `21.2s`]

Let us test what happens when we apply an off-the-shelf tabular GPT-2 model naively across two baseline variants. Our first baseline, Tab-IC, keeps all five columns, encoding large Instruction Count numbers as eight decimal digit tokens out of twenty-one tokens per row. Spending nearly forty percent of sequence length on instruction gaps dilutes transformer attention and under-stresses DRAM queues by twenty-three percent.

## PDF Page 67 (Part II · Ch. 4 (Tab-RD)) — Slide 66 / 112: Ablation 2 (Tab-Base) (1/2): One Digit Slip Evicts Cached Block 57 [`23:25 - 23:46`, `21.2s`]

To fix queue arrival spacing, our second baseline, Tab-Base, drops the noisy IC column and assigns one uniform clock step per request row. Look at the left panel, where sequence length drops from twenty-one to thirteen tokens and cuts training time by forty percent! Yet notice how fragile raw decimal address tokens are when even a single middle digit slips during generation.

## PDF Page 68 (Part II · Ch. 4 (Tab-RD)) — Slide 67 / 112: Ablation 2 (Tab-Base) (2/2): Raw Address Digits Double L1 Misses [`23:47 - 24:04`, `17.2s`]

Look at the resulting L1 miss-rate failure on the right! Across small L1 caches on SPEC CPU2017, predicting raw byte addresses in Tab-Base blows up cache miss error to nearly one hundred fifty percent, destroying spatial and temporal locality! Let us diagnose the two exact mathematical reasons behind this failure.

## PDF Page 69 (Part II · Ch. 4 (Tab-RD)) — Slide 68 / 112: Root Cause 1 (1/2): Binary 64-Byte Blocks vs. Base-10 Address Digits [`24:04 - 24:27`, `22.3s`]

Root Cause 1, shown at the top, is a fundamental radix mismatch between base-ten decimal tokens and base-two binary cache hardware. Decimal place values step by ten, one hundred, and one thousand, whereas CPU cache lines step by powers of two at sixty-four, one hundred twenty-eight, and two hundred fifty-six bytes. Recall that dividing a byte address by sixty-four therefore cuts straight across decimal digits!

## PDF Page 70 (Part II · Ch. 4 (Tab-RD)) — Slide 69 / 112: Root Cause 1 (2/2): Why +100B (64\text{B+36\text{B) Shatters Cache Lines [`24:27 - 24:53`, `25.1s`]

Watch the explicit byte arithmetic at the bottom! Suppose the true address is three thousand six hundred seventy-two, which divides by sixty-four to land in Cache Block 57. Now suppose GPT-2 slips by one single decimal digit, adding one hundred bytes to emit three thousand seven hundred seventy-two. Because one hundred bytes equals sixty-four bytes plus thirty-six bytes, that tiny slip jumps into Block 59 and turns a hit into a false miss!

## PDF Page 71 (Part II · Ch. 4 (Tab-RD)) — Slide 70 / 112: Root Cause 2 (1/2): Equal Token Penalty for Harmless & Fatal Digit Slips [`24:53 - 25:11`, `17.9s`]

Root Cause 2, shown at the top, is Cross-Entropy Loss Mismatch and Cold-Stream Dilution. Standard token cross-entropy penalizes a harmless four-byte offset inside the exact same sixty-four-byte cache line just as heavily as a true cache-line miss. At the same time, it wastes model capacity memorizing millions of non-repeating cold streaming digits!

## PDF Page 72 (Part II · Ch. 4 (Tab-RD)) — Slide 71 / 112: Root Cause 2 (2/2): Flat Digit Loss vs. Sharp 64-Byte Hardware Step [`25:12 - 25:28`, `16.0s`]

Look at the resulting loss landscape at the bottom. Because cold streaming digits dominate the vocabulary, flat token-level cross-entropy drowns out sharp sixty-four-byte block reuses during autoregressive sampling. The takeaway is unmistakable. A generative model should never predict fragile surface address digits to represent cache locality!

## PDF Page 73 (Part II · Ch. 4 (Tab-RD)) — Slide 72 / 112: Core Idea (1/2): Relocation Flips Digits Yet Preserves Block Sequence [`25:28 - 25:49`, `20.3s`]

That brings us directly to Tab-RD's core idea on the left. Notice what happens if the operating system relocates an entire array in memory. Every single decimal address digit flips completely, yet the sequence of sixty-four-byte block reuses stays one hundred percent identical! Mapping byte address a to floor of a divided by sixty-four isolates the exact cache-block identity.

## PDF Page 74 (Part II · Ch. 4 (Tab-RD)) — Slide 73 / 112: Core Idea (2/2): Symbolic 64-Byte Stack Reuse Distance (\mathrm{RD) [`25:49 - 26:13`, `23.6s`]

Second, on the right, we maintain an LRU recency stack of sixty-four-byte blocks and record the one-based stack depth RD of each access. When Block 57 is re-referenced after two distinct blocks, Block 33 and Block 58, its symbolic stack depth is simply the single integer RD equals three. Predicting RD equals three directly tells gem5 to hit every cache holding three or more lines and miss smaller caches.

## PDF Page 75 (Part II · Ch. 4 (Tab-RD)) — Slide 74 / 112: Worked Stack Trace (1/3): Cold First Touches (Requests #1--#3) [`26:14 - 26:39`, `25.6s`]

Let us trace a real nine-request segment step by step to see how Tab-RD encodes a trace row. In Requests 1 and 2 on the left, the CPU touches byte three thousand six hundred seventy-two in Block 57 and byte two thousand one hundred thirty-eight in Block 33. In Request 3, stepping forward forty bytes to three thousand seven hundred twelve crosses a sixty-four-byte boundary into Block 58, so all three record cold RD infinity.

## PDF Page 76 (Part II · Ch. 4 (Tab-RD)) — Slide 75 / 112: Worked Stack Trace (2/3): Stack Hit (#4, \mathrm{RD=3) & Training Row [`26:40 - 27:00`, `19.9s`]

Now look at Request 4 in the center! The CPU reads byte three thousand six hundred eighty, which maps back to Block 57 sitting at Slot 3 of our recency stack. We record RD equals three, promote Block 57 to Slot 1, and train GPT-2 on the compact five-column tuple of Op, Address, Size, PC, and two-digit RD.

## PDF Page 77 (Part II · Ch. 4 (Tab-RD)) — Slide 76 / 112: Worked Stack Trace (3/3): Continued Promotions Across Requests #5--#9 [`27:00 - 27:18`, `17.8s`]

Continuing through Requests 5 to 9 on the right, subsequent hits to Block 33, Block 58, and Block 57 cleanly emit stack depths two, four, and one. Notice how a complex sequence of four-digit byte addresses collapses into tiny two-digit integers that directly encode temporal locality across all cache sizes at once.

## PDF Page 78 (Part II · Ch. 4 (Tab-RD)) — Slide 77 / 112: Why Cap the Symbolic Stack at 64 Cache Blocks (64x 64\text{B = 4 KB)? [`27:19 - 27:41`, `21.7s`]

Why do we cap our symbolic LRU stack at exactly sixty-four cache blocks? Let us check the byte arithmetic. Sixty-four blocks times sixty-four bytes per block equals four kilobytes, matching the exact size of one operating-system memory page. Empirically across SPEC CPU2017, RD up to sixty-four captures nearly ninety-five percent of all finite cache reuses using just two decimal digit tokens per row!

## PDF Page 79 (Part II · Ch. 4 (Tab-RD)) — Slide 78 / 112: Reconstructing gem5 Addresses (1/2): 2-Way Stack Selector (\mathrm{RD\le 64) [`27:41 - 28:08`, `27.1s`]

Now let us answer the essential causal question, because gem5 requires a concrete byte address rather than an abstract integer like RD equals three! How does Tab-RD reconstruct valid byte addresses during generation? On Path 1, which covers ninety-five percent of reuses where predicted RD is at most sixty-four, our Two-Way Stack Selector bypasses GPT-2's noisy address completely. Instead, it reads the exact cached block sitting at Slot RD on the stack, emitting byte three thousand six hundred seventy-two!

## PDF Page 80 (Part II · Ch. 4 (Tab-RD)) — Slide 79 / 112: Reconstructing gem5 Addresses (2/2): 5.3% Tail & Page-Hash Privacy [`28:09 - 28:31`, `22.3s`]

What about the remaining five percent tail on Path 0, when GPT-2 predicts cold infinity or depth above sixty-four? There, the selector accepts GPT-2's generated byte address to introduce fresh working-set blocks into Slot 1 of the stack. Finally, applying a secret keyed permutation across four-kilobyte pages, each holding sixty-four aligned cache blocks, masks raw customer addresses while leaving every block's Reuse Distance completely unchanged!

## PDF Page 81 (Part II · Ch. 4 (Tab-RD)) — Slide 80 / 112: Part II Evaluation (1/2): 12 SPEC CPU2017 Workloads & gem5 Setup [`28:32 - 28:52`, `20.2s`]

We evaluate Part II concisely in two slides, starting with our experimental setup across twelve SPEC CPU2017 workloads. For each workload, Tab-RD compresses a ten-million-request Intel Pin trace by ten times into a one-million-request synthetic trace. We replay every baseline and synthetic trace inside unmodified gem5 across eight L1 cache sizes, a two-hundred-fifty-six-kilobyte L2 cache, and DDR3 main memory.

## PDF Page 82 (Part II · Ch. 4 (Tab-RD)) — Slide 81 / 112: Part II Evaluation (2/2): L1/L2 Miss-Curve & Read-Latency Accuracy [`28:53 - 29:15`, `22.6s`]

Here are the core accuracy results across both cache miss curves and end-to-end memory latency. Across small L1 caches on the left, Tab-RD slashes miss-ratio error by over six times compared to statistical HRD and eliminates Tab-Base's radix error, winning nine out of twelve workloads. On the right, four-kilobyte L2 miss error drops below five percent and DDR3 read latency matches ground truth within one-point-four microseconds.

## PDF Page 83 (Part II · Ch. 4 (Tab-RD)) — Slide 82 / 112: Part II Scope Boundaries & Bridge to Out-of-Order CPUs (Part III) [`29:16 - 29:38`, `21.6s`]

Finally, where are Tab-RD's boundaries, and how do they motivate Part III? Capping the stack at four kilobytes leaves multi-megabyte plateaus to Path 0 digits, synthetic digits break linear stride prefetchers on unseen sweeps, and uniform spacing biases compute loops. When architects do have real CPU instruction traces and must evaluate two-megabyte caches, hardware prefetchers, and out-of-order cores, we need Part III, VitaBeta!

## PDF Page 84 (Part III · Ch. 5 (VitaBeta)) — Slide 83 / 112: Intra-Region CPU Trace Pruning (VitaBeta) [`29:38 - 29:49`, `11.0s`]

Let us now turn to Part III, Chapter 5, VitaBeta, submitted to ACM TACO. Here we accelerate cycle-accurate out-of-order CPU and hardware prefetcher simulation without modifying the simulator or retraining per design.

## PDF Page 85 (Part III · Ch. 5 (VitaBeta)) — Slide 84 / 112: Why CPUs Can Prune Loops Unlike GPUs (1/2): No Lockstep Warp Barriers [`29:50 - 30:11`, `21.2s`]

Before diving in, let us connect Part III directly back to Part I. In Part I, forty-eight GPU warps shared an L1 cache and synchronized at BAR.SYNC barriers, so dropping any warp would deadlock the SM. On a CPU core with private L1 and L2 caches and no lockstep warp barriers, once hardware is warm, steady loop iterations can be skipped safely!

## PDF Page 86 (Part III · Ch. 5 (VitaBeta)) — Slide 85 / 112: Why Sampled CPU Slices Still Take 5 Hours (2/2): SimPoint & LoopPoint [`30:12 - 30:32`, `20.2s`]

Why is intra-slice loop pruning still needed if architects already use SimPoint and LoopPoint? Look at the right panel, where SimPoint and LoopPoint select representative five-hundred-million-instruction slices out of hundred-billion-instruction programs. Yet simulating just one five-hundred-million-instruction slice through an out-of-order core with DDR5 memory still takes five hours, totaling over two thousand five hundred CPU-hours across a benchmark campaign!

## PDF Page 87 (Part III · Ch. 5 (VitaBeta)) — Slide 86 / 112: Empirical Diagnosis (602.gcc): >80% Steady-State Loop Redundancy [`30:33 - 30:54`, `21.9s`]

To see where those five hours go, look at a real five-hundred-million-instruction SimPoint slice of the GCC compiler, 602.gcc. Across both the data cache on the left and the instruction cache on the right, over eighty percent of dynamic instructions sit on flat, repetitive steady-state inner loops. Fewer than twenty percent of instructions span the sharp phase transitions where cache miss rates actually change.

## PDF Page 88 (Part III · Ch. 5 (VitaBeta)) — Slide 87 / 112: Warm Loop Physics (1/2): Steady Iterations Leave Hardware Unchanged [`30:55 - 31:18`, `23.3s`]

Why do those eighty percent steady-state loop iterations add virtually zero new architectural information? Compare Iteration 10 and Iteration 1,000 of a warm inner loop on the left across three key hardware structures. Cache line tags stay resident, the TLB, a fast lookup cache translating virtual to physical memory page numbers, hits every time, and the Hardware Prefetcher stays locked onto repeating memory strides like plus sixty-four bytes!

## PDF Page 89 (Part III · Ch. 5 (VitaBeta)) — Slide 88 / 112: Warm Loop Physics (2/2): Brief Transitions Drive All State Refills [`31:19 - 31:40`, `21.2s`]

Now contrast that with the brief twenty percent phase transitions on the right, when execution jumps to a new data array, graph frontier, or code function. Suddenly, fresh sixty-four-byte blocks evict old cache ways, unseen four-kilobyte pages miss in the TLB and trigger eighty-cycle page-table walks, and old prefetcher strides reset and retrain. Those brief transitions govern almost all microarchitectural state refills!

## PDF Page 90 (Part III · Ch. 5 (VitaBeta)) — Slide 89 / 112: Why Naive Pruning Fails (1/2): Instruction Filtering Stalls < 1.08x [`31:41 - 32:02`, `21.0s`]

Can we prune those redundant steady loops using simple heuristics? Look at Naive Pitfall 1 on the left, dropping individual redundant load instructions. Because isolated loads make up under eight percent of instructions, over ninety-two percent of arithmetic, branch, and index instructions still clock the eight-wide CPU pipeline. That hits an Amdahl speedup ceiling below one-point-zero-eight times while breaking register dependencies.

## PDF Page 91 (Part III · Ch. 5 (VitaBeta)) — Slide 90 / 112: Why Naive Pruning Fails (2/2): Disconnected Cuts Wipe Warm State [`32:03 - 32:25`, `22.0s`]

What about Naive Pitfall 2 on the right, applying Re-SimPoint to cut thirty-two disconnected one-million-instruction snippets at ten-times compression? Let us check the cache capacity math. A two-megabyte Last-Level Cache holds thirty-two thousand seven hundred sixty-eight sixty-four-byte lines, yet one million instructions touch fewer than four thousand lines! Resetting state thirty-two times leaves eighty-eight percent of the LLC cold, causing twenty-six-point-four percent IPC error.

## PDF Page 92 (Part III · Ch. 5 (VitaBeta)) — Slide 91 / 112: Core Insight (1/2): Skipping Steady Loops Between Ordered Windows [`32:25 - 32:42`, `16.5s`]

VitaBeta solves both pitfalls simultaneously through one clean physical insight, shown at the top. Instead of dropping isolated instructions or cutting cold snippets, we retain contiguous phase-transition windows in exact chronological program order. Between those windows, VitaBeta skips tens of millions of steady-loop instructions in zero simulator cycles.

## PDF Page 93 (Part III · Ch. 5 (VitaBeta)) — Slide 92 / 112: Core Insight (2/2): Carrying Warm Cache, TLB & Prefetcher State Forward [`32:42 - 33:05`, `22.6s`]

Watch what happens at the boundary between Window W1 and Window W2 at the bottom! Steady loop iterations 11 through 990 would have left the exact same warm working set in the two-megabyte LLC, active TLB entries, and locked prefetcher strides as the end of Window W1. Consequently, Window W1 flows directly into Window W2 with zero cold resets and zero edits to ChampSim or gem5!

## PDF Page 94 (Part III · Ch. 5 (VitaBeta)) — Slide 93 / 112: Four-Stage VitaBeta Offline Trace-Pruning Architecture [`33:06 - 33:27`, `21.3s`]

Here is VitaBeta's four-stage offline pipeline. Stage 1 runs one fast profiling pass with prefetchers turned off to extract twelve locality features and windowed retirement rates. Stage 2 separates per-instruction stalls via either a frozen neural model or a zero-GPU CPU solver. Stage 3 detects phase cliffs via trend-aware AR1-PELT, and Stage 4 bisects window widths to emit a portable pruned trace.

## PDF Page 95 (Part III · Ch. 5 (VitaBeta)) — Slide 94 / 112: Out-of-Order CPU Primer (1/2): Execute Out of Order, Commit In Order [`33:28 - 33:49`, `20.9s`]

Before looking at Stage 1 and Stage 2, let us understand a crucial CPU hardware puzzle. Why cannot a profiler directly read each instruction's true stall cost? An out-of-order CPU executes ready instructions early out of order, yet for exact crash and branch recovery, every instruction must exit through a strict first-in, first-out waiting room called the Reorder Buffer, or ROB.

## PDF Page 96 (Part III · Ch. 5 (VitaBeta)) — Slide 95 / 112: Out-of-Order CPU Primer (2/2): Why a 200c Miss Hides Two 4c L1 Hits [`33:49 - 34:12`, `23.0s`]

Follow the concrete three-instruction integer timeline on the right! Instruction 1 misses in off-chip DRAM and stalls at the ROB exit door for two hundred cycles. Behind it, Instruction 2 and Instruction 3 hit in L1 cache in just four cycles, yet sit trapped inside the ROB until cycle two hundred. At cycle two hundred, all three graduate together in one burst, hiding which instruction actually stalled!

## PDF Page 97 (Part III · Ch. 5 (VitaBeta)) — Slide 96 / 112: Stages 1 & 2 (1/2): 64B Reuse Distance Separates Hits From Misses [`34:13 - 34:34`, `20.9s`]

How does Stage 1 separate that shared burst back into true hits and misses? Once again, Mattson's sixty-four-byte stack Reuse Distance gives us the exact physical key! Pairing the burst rate with sixty-four-byte stack RD immediately shows that Instruction 1 has cold RD infinity, whereas Instructions 2 and 3 have tiny stack depths two and three, without hardcoding any cache-size thresholds.

## PDF Page 98 (Part III · Ch. 5 (VitaBeta)) — Slide 97 / 112: Stages 1 & 2 (2/2): Frozen ImputeFormer & Zero-GPU 1D-TV Modes [`34:34 - 34:57`, `22.6s`]

In Stage 2 on the right, VitaBeta offers two interchangeable stall-recovery modes to match any user's hardware budget. Mode 2a uses a frozen pre-trained ImputeFormer transformer that requires zero target retraining and runs in half an hour on one GPU. Mode 2b uses an exact linear-time CPU One-Dimensional Total-Variation solver that needs zero GPUs and zero neural weights, achieving two-point-seven-eight percent IPC error at four-times pruning!

## PDF Page 99 (Part III · Ch. 5 (VitaBeta)) — Slide 98 / 112: Stage 3 (1/2): Why Constant-Mean PELT Makes False Cuts on Warmup [`34:58 - 35:17`, `18.9s`]

Once per-instruction stalls are recovered, Stage 3 must locate true working-set cliffs without wasting budget on gradual cache warmup. Look at the red failure on the left, where throughput rises along a smooth ramp as a two-megabyte LLC warms up. Standard constant-mean PELT fits horizontal steps, chopping that smooth warmup slope into false staircase cuts!

## PDF Page 100 (Part III · Ch. 5 (VitaBeta)) — Slide 99 / 112: Stage 3 (2/2): Trend-Aware AR(1)-PELT Cuts Only at True Cliffs [`35:17 - 35:35`, `18.1s`]

On the right, our trend-aware AR1-PELT detector fits a local linear slope plus lag-one autocorrelation on each segment using five running prefix sums in exact O-of-L linear time. The linear trend absorbs the entire smooth cache warmup ramp as one single segment with zero false cuts, firing exclusively at the true working-set cliff!

## PDF Page 101 (Part III · Ch. 5 (VitaBeta)) — Slide 100 / 112: Stage 4 (1/2): Contrast-Weighted Windows & Monotone Budget Bisection [`35:36 - 35:56`, `19.8s`]

In Stage 4 on the left, each detected cliff b receives a symmetric window whose half-width scales with its stall-jump magnitude, subject to a two-hundred-fifty-six-instruction minimum floor so pipelines warm cleanly. Because total kept trace length grows smoothly with a single scale factor lambda, binary search matches any target compression ratio within two percent in under thirty steps.

## PDF Page 102 (Part III · Ch. 5 (VitaBeta)) — Slide 101 / 112: Stage 4 (2/2): Worked 1M-Instruction 4x Pruning Walkthrough [`35:56 - 36:24`, `27.4s`]

Let us check the concrete integer arithmetic on a one-million-instruction slice pruned four times to two hundred fifty thousand instructions on the right. First, a cliff near instruction twenty thousand clamps cleanly at zero to retain seventy thousand prefix instructions. Second, two nearby windows at one hundred eighty thousand and two hundred forty thousand merge without duplicate records into one hundred thirty thousand instructions. Adding fifty thousand at Cliff 4 yields an exact union of two hundred fifty thousand instructions!

## PDF Page 103 (Part III · Ch. 5 (VitaBeta)) — Slide 102 / 112: Part III Evaluation (1/3a): 126-Trace ChampSim Setup & Break-Even [`36:24 - 36:47`, `22.6s`]

We compress Part III's evaluation into three focused topics, starting on the left with our single-core setup and break-even cost. We model an eight-wide out-of-order core with a five-hundred-twelve-entry ROB, two-megabyte LLC, and cycle-accurate DDR5 Ramulator 2 across one hundred twenty-six SimPoint slices. Including one-time profiling, VitaBeta breaks even at just two hardware configurations in Neural mode, and on the very first run in CPU-Only mode!

## PDF Page 104 (Part III · Ch. 5 (VitaBeta)) — Slide 103 / 112: Part III Evaluation (1/3b): 9.2x Speedup & <5.5% IPC Error (504 Runs) [`36:48 - 37:06`, `17.9s`]

Look at single-core speed and accuracy across all five hundred four ChampSim runs on the right. VitaBeta reaches one-point-nine-five-times, three-point-nine-times, and nine-point-two-three-times wall-clock speedups at two-times, four-times, and ten-times pruning. All-config IPC error stays tightly bounded at three-point-five, four-point-three, and five-point-five percent, cutting cold Re-SimPoint's twenty-six-point-four percent error by nearly five times!

## PDF Page 105 (Part III · Ch. 5 (VitaBeta)) — Slide 104 / 112: Part III Evaluation (2/3): Exact Prefetcher Ranking (tau=1.00) & Cache Reuse [`37:06 - 37:30`, `23.3s`]

Second, does a single trace profiled with prefetchers off generalize to unseen hardware prefetchers and cache sizes without re-pruning? On the left, replaying that one pruned trace preserves the exact prefetcher speedup ranking SPP above Bingo above BERTI, with Kendall rank correlation tau equal to one-point-zero-zero and under one-point-five percent error. On the right, sweeping seven unseen L1D and L2 sizes tracks ground-truth miss curves within five percent.

## PDF Page 106 (Part III · Ch. 5 (VitaBeta)) — Slide 105 / 112: Multi-Core System Bridge (1/2): Why Live Binaries Cannot Concatenate Windows [`37:30 - 37:51`, `20.9s`]

Before showing our third evaluation on multi-core Linux servers, notice an important system distinction at the top. Offline single-core ChampSim traces store pre-computed sixty-four-byte instruction records that concatenate directly. In contrast, four-core full-system gem5 executes a live compiled binary on Ubuntu Linux, where naively jumping instruction pointers over loops would corrupt live CPU registers, OS page tables, and multi-core cache state!

## PDF Page 107 (Part III · Ch. 5 (VitaBeta)) — Slide 106 / 112: Multi-Core System Bridge (2/2): Per-Thread \langle\text{PC, \text{Inst\rangle Checkpoints [`37:52 - 38:13`, `21.2s`]

How do we bridge VitaBeta cleanly into live multi-core full-system gem5? As shown in Panel c at the bottom, we convert VitaBeta's selected windows into synchronized per-thread Program Counter and instruction-count markers. gem5 fast-forwards functionally across skipped loops so registers and OS page tables stay valid, warms caches briefly, and then measures four-core Skylake timing with MESI, the multi-core cache invalidation protocol!

## PDF Page 108 (Part III · Ch. 5 (VitaBeta)) — Slide 107 / 112: Part III Evaluation (3/3): 4-Core gem5 23.9x Speedup & Campaign Cost [`38:14 - 38:36`, `22.6s`]

Here is our third evaluation, showing four-core full-system gem5 on the left and total cluster campaign cost on the right. Combining LoopPoint with four-times VitaBeta achieves up to twenty-three-point-nine-times end-to-end speedup, with an eleven-times geometric mean across NAS Parallel Benchmarks at nine-point-six percent weighted IPC error. Across a five-hundred-four-run design sweep including all setup time, cluster compute drops four-times from seventy-nine hours down to nineteen hours!

## PDF Page 109 (Part III · Ch. 5 (VitaBeta)) — Slide 108 / 112: Part III Scope Boundaries & Paradigm Comparison Across Chapters [`38:37 - 38:57`, `19.9s`]

Finally, let us state VitaBeta's scope boundaries transparently. Uniform software-tiled loops without phase cliffs fall back to a warm prefix, and changing core width or ROB size requires re-running the single profiling pass. Intensive cross-core MESI invalidations in kernels like LU also raise shared-cache variance, while Panel d reminds us why GPU warps required Part I's next-event engine.

## PDF Page 110 (Trilogy Synthesis & Closing) — Slide 109 / 112: Dissertation Synthesis (1/2): Matching Locality to Each Hardware Atom [`38:57 - 39:19`, `21.9s`]

Let us step back and synthesize all three chapters of this dissertation. Rather than forcing one rigid heuristic onto every processor, our unifying principle adapts Mattson's locality invariant to each architecture's physical atom of data movement. Specifically, we model coupled one-hundred-twenty-eight-byte tags and four thirty-two-byte sectors on GPUs, sixty-four-byte symbolic stack depths for confidential memory traces, and Reuse-Distance stall separation for warm CPU windows.

## PDF Page 111 (Trilogy Synthesis & Closing) — Slide 110 / 112: Dissertation Synthesis (2/2): Speed & Fidelity Across 770 Workloads [`39:20 - 39:37`, `17.5s`]

Look at the quantitative synthesis across all seven hundred seventy evaluated workloads on the right. Together, GPUsim, Tab-RD, and VitaBeta deliver twenty-one-times GPU simulation speedup, ten-times confidential memory trace compression, and nine-to-twenty-four-times out-of-order CPU speedups. All three maintain single-digit hardware error and break even within just one to two design runs.

## PDF Page 112 (Trilogy Synthesis & Closing) — Slide 111 / 112: Thank You — Questions & Discussion [`39:38 - 39:55`, `17.2s`]

That concludes my presentation. This research produced four peer-reviewed publications, including the ACM MEMSYS Best Paper Award, plus two first-author manuscripts under review at ISCA and ACM TACO. I am deeply grateful to Professor Wei Zhang, Professor Jiang Xu, my labmates, and the committee, and I warmly welcome your questions.

## PDF Page 113 (Trilogy Synthesis & Closing) — Slide 112 / 112: References — Key Dissertation Bibliography (Chapters 1--5) [`39:56 - 40:06`, `9.9s`]

For reference during our discussion, Slide 112 lists the thirty foundational citations across locality theory, tabular synthesis, CPU sampling, and GPU simulation, followed immediately by our sixty-eight-page interactive Appendix.
