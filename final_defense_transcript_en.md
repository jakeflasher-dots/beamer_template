# Unified PhD Thesis Defense Verbatim Transcript (Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing)

- **Whole Final Slide PDF (`100` formal + `162` appendix = `262` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)
- **Deck Version**: V6 zero-footnote, figure-first storyboard ([`slides/V2_STORYBOARD.md`](./slides/V2_STORYBOARD.md), page map [`slides/v2_page_map.json`](./slides/v2_page_map.json)); slides carry almost no text, so the spoken words below do the teaching
- **Target Defense Pacing (`1.3X` Speed)**: Calibrated to **`39–41 minutes` at `1.3X` (`atempo=1.3`)** inside the strict `45-minute` defense limit (`~52 minutes` at `1.0X` base Edge-TTS rate)
- **Whole Final Video (`1920x1080`, Subtitle-Free `16:9`, `1.3X` Audio)**: [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)
- **Primary Defense Audio — `1.3X` Speed (`41:35`, `2494.8s` analytical | `1.0X` Base: `54:03` | `7047` spoken words)**: [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3)
- **Voice & Video Sync**: `en-US-AriaNeural` (`Aria`) calibrated at `1.3X` pace (`0.65s` slide transitions; timestamps below match `final_defense_video_en.mp4` and `final_defense_audio_1.3x_en.mp3`)

---

## PDF Page 1 (Opening & Overview) — Slide 0 (Cover): Locality-Driven Workload Synthesis and Trace Acceleration for Accurate and Fast Architectural Simulation [`00:00 - 00:32`, `31.7s`]

Good morning, Chairperson, honorable committee members, and everyone joining our defense today.
I am Chengao Shi, advised by Professor Wei Zhang and Professor Jiang Xu.
Today I am glad to share my thesis on locality-driven workload synthesis and trace acceleration for architectural simulation.
Traditionally, simulation acceleration divides into two classic paths, trace sampling and statistical trace synthesis.
Following that taxonomy, Part II targets trace synthesis for memory hierarchies, while Part III targets trace sampling for CPUs.
Part I instead accelerates full-trace GPU simulation directly, since tightly coupled GPU threads cannot skip loops.

## PDF Page 2 (Opening & Overview) — Slide 1 / 99: Why Are Architecture Simulators So Slow? [`00:32 - 00:56`, `24.0s`]

Why do academic software simulators run orders of magnitude slower than real silicon chips?
Real silicon fires parallel circuits simultaneously, whereas host-CPU simulators step through pipeline logic sequentially.
In our GPU chart on the left, cycle simulators stretch brief silicon runs into months by ticking empty memory stalls.
On the right, full-trace memory and CPU tools stall on massive traces, while traditional synthesis and sampling lose fidelity or stay slow.

## PDF Page 3 (Opening & Overview) — Slide 2 / 99: Three Simulation Bottlenecks Across GPUs, Memory & CPUs [`00:57 - 01:14`, `16.9s`]

Across our three columns, modern GPUs stall heavily on memory and fetch cache lines in partial pieces.
Memory design sweeps replay huge traces for weeks, while naive AI synthesis splits binary cache blocks.
Sampled CPU slices still repeat warm loops endlessly, while deep instruction buffers blur individual memory stalls.

## PDF Page 4 (Opening & Overview) — Slide 3 / 99: Chip Design Pipeline: Pre-RTL Exploration Before Writing Circuit Verilog [`01:15 - 01:31`, `16.9s`]

Why do these bottlenecks hurt before engineers freeze a chip into register-transfer level, or RTL, circuit code?
During the green pre-RTL stage, architects explore candidate cache sizes, memory queues, and core schedulers in software.
Slow multi-week sweeps miss project schedules, while inaccurate models freeze badly sized caches into silicon.

## PDF Page 5 (Opening & Overview) — Slide 4 / 99: Primer (1/2): Memory Hierarchy & Cache Lines [`01:32 - 02:01`, `28.9s`]

Inside the memory hierarchy, core registers respond immediately, whereas off-chip dynamic RAM, or DRAM, takes hundreds of cycles.
Fast on-chip static random-access memory, or SRAM, bridges that latency gap through L1 and L2 caches.
When data enters cache, a CPU transfers each sixty-four-byte cache line strictly all or nothing.
Modern GPUs instead divide each one-hundred-twenty-eight-byte cache line into four sectors sharing one address tag and four valid bits.
Each sector holds thirty-two bytes, so hardware fetches only the green sectors requested by active threads.

## PDF Page 6 (Opening & Overview) — Slide 5 / 99: Primer (2/2): Reuse Distance & Miss-Ratio Curves [`02:02 - 02:25`, `23.0s`]

To size caches from a trace, stack reuse distance counts distinct blocks touched between repeated references.
In our trace, distinct blocks Y and Z sit between repeated X references, giving reuse distance two.
By least-recently-used, or LRU, stack inclusion, block X hits in any cache holding at least three blocks.
A single trace pass builds the entire miss-ratio curve, or MRC, and pinpoints the sweet-spot capacity knee.

## PDF Page 7 (Part I · Ch. 5 (GPUsim)) — Slide 6 / 99: Part I · GPUsim (Thesis Ch. 5) [`02:25 - 03:04`, `39.2s`]

Our thesis applies that locality lens across GPUs, memory, and CPUs, starting with our final chapter, GPUsim, rather than chronological order.
Let me share honestly why I put GPUsim right at the front of today's talk.
Modern AI agents have fundamentally changed how we do research, especially in computer systems.
My earlier PhD chapters on trace synthesis and sampling began before this shift and covered narrower settings.
With AI-assisted systems engineering, GPUsim goes much deeper and tackles modern GPUs in full generality.
So I wanted to share our freshest work first, hoping everyone here takes away something useful today.
GPUsim unites fast event-driven core timing with online sectored cache sizing in a single pass.

## PDF Page 8 (Part I · Ch. 5 (GPUsim)) — Slide 7 / 99: GPU Primer (1/3): Threads, Warps & SMs [`03:05 - 03:29`, `24.2s`]

To see how GPUsim works, let's first walk through how modern GPUs organize parallel work.
A GPU kernel launches thread blocks across dozens of streaming multiprocessors, or SMs.
Inside each thread block, hardware groups thirty-two parallel threads into a lockstep team called a warp.
That warp executes in single-instruction multiple-threads, or SIMT, fashion across parallel hardware lanes.
All warp lanes advance together, simply masking off any threads on untaken branches.

## PDF Page 9 (Part I · Ch. 5 (GPUsim)) — Slide 8 / 99: GPU Primer (2/3): Inside One SM [`03:30 - 03:55`, `25.5s`]

Inside an SM, four processing sub-cores, called SMSPs, hold warp schedulers, register files, and memory queues.
Each sub-core feeds pipelined scalar and tensor math units while earlier instructions finish.
As the timeline shows, zero-cycle warp switching hides short waits whenever another warp is ready.
Yet once every warp waits on memory together, the sub-core enters an idle all-warp stall.
Across modern AI kernels, those idle stalls consume roughly eighty percent of active SM cycles.

## PDF Page 10 (Part I · Ch. 5 (GPUsim)) — Slide 9 / 99: GPU Primer (3/3): Sectored L1, L2 & DRAM [`03:56 - 04:15`, `18.6s`]

Beneath the sub-cores, each SM pairs fast scratchpad shared memory with its L1 data cache.
Each parent address tag covers a one-hundred-twenty-eight-byte cache line.
In contrast, thirty-two bytes is the fundamental unit of data movement across modern GPU caches.
Every transfer across L1, shared L2, and off-chip graphics DRAM fetches individual sectors on demand.

## PDF Page 11 (Part I · Ch. 5 (GPUsim)) — Slide 10 / 99: GPU vs. CPU Core (1/2): In-Order vs. Out-of-Order [`04:15 - 04:40`, `24.8s`]

Why do modern GPUs need a fundamentally different timing model than speculative out-of-order CPUs?
In the upper pipeline, each GPU sub-core issues instructions in order, with no register renaming.
Fixed-latency math relies on compiler stall counts inside native GPU machine code, called SASS.
Variable-latency loads instead set dependency counters, called scoreboards, before warps read registers.
An out-of-order CPU instead renames registers, executes speculatively, and retires instructions through a reorder buffer, or ROB.

## PDF Page 12 (Part I · Ch. 5 (GPUsim)) — Slide 11 / 99: GPU vs. CPU Core (2/2): Why GPU Warps Cannot Be Skipped [`04:41 - 05:05`, `24.2s`]

Given that architectural contrast, why does CPU loop skipping fail on modern GPUs?
On a CPU core, loop iterations from one thread retire independently, letting simulators skip steady loops.
GPU warps instead synchronize explicitly at hardware barriers like BAR.SYNC.
Active warps also coalesce requests and merge sector misses inside shared cache trackers.
If we skipped even one warp's loop, peer warps would deadlock at BAR.SYNC and miss merging would break.

## PDF Page 13 (Part I · Ch. 5 (GPUsim)) — Slide 12 / 99: Two Hardware Insights (1/2): Warps Stall Together [`05:06 - 05:29`, `23.5s`]

How then can we accelerate modern NVIDIA GPUs from Volta onward?
Volta introduced AI Tensor Cores alongside compiler wakeup hints embedded inside every SASS instruction.
Those hints pre-encode stall counts, yield flags, and scoreboard IDs, replacing older dynamic scoreboards.
Because every warp's wakeup condition is known at issue, GPUsim needs zero per-cycle polling.
Whenever all sub-cores enter an all-warp stall together, GPUsim jumps straight to the earliest wakeup.

## PDF Page 14 (Part I · Ch. 5 (GPUsim)) — Slide 13 / 99: Two Hardware Insights (2/2): Sectored Cache Lines [`05:30 - 05:55`, `24.8s`]

Our companion spatial insight comes from sectored GPU cache lines on the right.
Unlike an indivisible CPU block, each GPU line tag tracks four independent sector valid bits.
A request can hit a resident line tag in L1 yet still miss on an empty sibling sector.
Meanwhile, a contiguous warp fills all four sectors under one parent line tag.
A strided warp instead scatters across thirty-two line tags and fetches isolated sectors.

## PDF Page 15 (Part I · Ch. 5 (GPUsim)) — Slide 14 / 99: Warp Coalescing (1/3): A[tid] [`05:55 - 06:15`, `20.1s`]

Let's trace hardware warp coalescing step by step, starting with unit-stride array access.
Here each thread in the warp reads an adjacent four-byte float.
Eight neighboring threads pack neatly side by side to fill a sector.
Each filled sector spans thirty-two contiguous bytes without wasting fetched data.
All warp lanes therefore coalesce cleanly under one parent line tag.

## PDF Page 16 (Part I · Ch. 5 (GPUsim)) — Slide 15 / 99: Warp Coalescing (2/3): A[tid+8] [`06:16 - 06:34`, `17.6s`]

Now shift the array index forward by eight floats.
That slides the whole warp over by thirty-two bytes, straddling Tag A and Tag B.
Even across that line boundary, the warp still touches only four green sectors.
Hardware fetches just those needed sectors and leaves siblings invalid, giving zero byte overfetch.

## PDF Page 17 (Part I · Ch. 5 (GPUsim)) — Slide 16 / 99: Warp Coalescing (3/3): A[tid*32] [`06:34 - 06:51`, `16.6s`]

Now consider a pathological one-hundred-twenty-eight-byte stride across memory.
Every thread lands in a separate cache line, so warp coalescing breaks down completely.
Because hardware fetches whole sectors, each requested float pulls in a full thirty-two-byte sector.
The warp scatters across thirty-two parent tags, wasting bandwidth and polluting L1.

## PDF Page 18 (Part I · Ch. 5 (GPUsim)) — Slide 17 / 99: Locality Primer: Why Exact Search Trees Are Slow [`06:52 - 07:17`, `25.5s`]

To size caches for those sector streams in a single pass, let's review fast locality modeling.
Recall that Mattson stack inclusion evaluates all LRU cache capacities by counting distinct intervening blocks.
Yet an exact online tracker must update a balanced search tree on every memory access.
Those logarithmic tree walks slow fast software simulators by more than ten times.
In the green box, fast locality models instead stamp each block with one stopwatch integer.

## PDF Page 19 (Part I · Ch. 5 (GPUsim)) — Slide 18 / 99: HOTL (1/2): O(1) Stopwatch Time to Window Footprint [`07:18 - 07:45`, `27.5s`]

How can a simple stopwatch timestamp recover cache locality in constant time without any search tree?
Ding and Xiang's higher-order theory of locality, or HOTL, records the last access tick for each block.
When block Y repeats in our trace, a single subtraction measures elapsed stopwatch reuse time.
We log those reuse times into an online histogram without ever rescanning the memory trace.
Below the trace, HOTL converts that histogram analytically into window footprint, the average distinct blocks per window.

## PDF Page 20 (Part I · Ch. 5 (GPUsim)) — Slide 19 / 99: HOTL (2/2): Convertible Triangle & Footprint Slope = Miss Ratio [`07:46 - 08:17`, `30.7s`]

Why must HOTL's triangle on the right route through window footprint rather than mapping reuse time directly?
Stopwatch reuse time counts total ticks, which repeated hits inflate without adding distinct blocks.
Window footprint fixes that by tracking the true working-set size across sliding window widths.
On the lower curve, where window footprint reaches cache capacity C, we locate cutoff window w-star.
When that window slides ahead by one access, footprint grows only on a cache miss.
Thus, the rise-over-run slope at w-star equals the miss ratio at capacity C.

## PDF Page 21 (Part I · Ch. 5 (GPUsim)) — Slide 20 / 99: Speed vs. Error of Existing GPU Simulators [`08:17 - 08:44`, `26.9s`]

With both primers ready, let's tackle GPUsim's core timing challenge on modern AI workloads.
Across the kernels on the left, warps spend roughly eighty percent of active cycles in idle stalls.
On the right, we plot thousands of instructions per second, or KIPS, against instructions-per-cycle, or IPC, error.
Cycle-driven tools like GPGPU-Sim, Accel-Sim, and Huerta's MICRO simulator crawl through every empty stall tick.
GPUsim leaps across those idle stalls to run over twenty times faster with accurate timing.

## PDF Page 22 (Part I · Ch. 5 (GPUsim)) — Slide 21 / 99: Per-Stage Latch Arrays vs. Next-Event Timestamps (1/3) [`08:45 - 09:16`, `31.0s`]

Why can't Accel-Sim simply advance the clock across an idle all-warp memory stall?
In cycle-driven simulation, Accel-Sim models each pipeline unit as a per-stage pipeline register array.
Accel-Sim never stores a completion cycle, encoding remaining latency as spatial stage positions and bitmask shift registers.
Every clock tick steps in-flight warps stage by stage through operand collectors, execution pipes, and memory queues.
If we jumped the clock ahead, active instructions and writeback bitmasks would freeze in place.
So every idle stall tick still polls scoreboards and shifts stage arrays across sub-cores.

## PDF Page 23 (Part I · Ch. 5 (GPUsim)) — Slide 22 / 99: Per-Stage Latch Arrays vs. Next-Event Timestamps (2/3) [`09:16 - 09:37`, `20.3s`]

Beside it, Huerta's recent MICRO simulator upgrades to post-Volta traces with static SASS hints.
Those compiler hints simplify decode, yet remaining latency still lives inside cycle-stepped shift-register arrays.
Every empty clock tick still decrements stall counters and shifts execution pipes, delay queues, and register-port arrays.
Long memory waits therefore keep burning host CPU work on every idle GPU cycle.

## PDF Page 24 (Part I · Ch. 5 (GPUsim)) — Slide 23 / 99: Per-Stage Latch Arrays vs. Next-Event Timestamps (3/3) [`09:37 - 10:07`, `29.7s`]

Finally, GPUsim replaces per-stage shift-register arrays with completion-timestamp scoreboarding for next-event simulation.
Execution pipes, register ports, memory queues, and scoreboards each store an explicit resource-availability timestamp.
When a warp issues an instruction, GPUsim stamps those exact completion cycles immediately in constant time.
Because availability is stored as a future cycle, in-flight operations need zero cycle-by-cycle stage stepping.
Whenever every resident warp stalls on dependencies, GPUsim reads the earliest wakeup timestamp across resources.
The clock then leaps straight across empty memory stalls in a single next-event jump.

## PDF Page 25 (Part I · Ch. 5 (GPUsim)) — Slide 24 / 99: Next-Event Engine (1/2): Control Bits & Readiness [`10:08 - 10:38`, `30.0s`]

How does GPUsim compute each warp's ready cycle directly from decoded instructions?
In the left table, each instruction's twenty-three-bit compiler prefix encodes stall counts, register reuse, and scoreboard barriers.
Asynchronous LDGSTS copies stream global sectors into shared memory while raising a scoreboard barrier.
The DEPBAR barrier then holds the warp until those pending cache fills finish.
Through the maximum gate on the right, each warp becomes ready at the latest of six resource timers.
Ready warps issue immediately, while all-warp stalls jump straight to the earliest wakeup.

## PDF Page 26 (Part I · Ch. 5 (GPUsim)) — Slide 25 / 99: Next-Event Engine (2/2): Six Readiness Scopes [`10:38 - 10:58`, `20.0s`]

Inside each sub-core, four local timers track compiler stalls, scoreboards, math pipes, and memory queues.
The remaining two timers arbitrate SM-wide cache and scratchpad ports plus block barriers.
Beside them, fixed-latency math and scratchpad loads receive exact completion timestamps right at issue.
Variable-latency cache misses instead start a four-sector countdown, clearing the scoreboard once the final sector fills.

## PDF Page 27 (Part I · Ch. 5 (GPUsim)) — Slide 26 / 99: Cross-SM L2 Lookahead (1/3) [`10:59 - 11:28`, `28.9s`]

When we coordinate next-event jumps across all SMs in a global min-heap, shared L2 creates a causality hazard.
Suppose an earlier SM misses sector zero in L2 and launches an off-chip DRAM fetch.
Moments later, another SM requests that missing sector while DRAM is still fetching.
Real silicon merges both overlapping requests inside an L2 in-flight miss tracker, called a miss-status holding register or MSHR.
If the first SM jumped straight to DRAM completion, it would leapfrog the later request and break MSHR merging.

## PDF Page 28 (Part I · Ch. 5 (GPUsim)) — Slide 27 / 99: Cross-SM L2 Lookahead (2/3) [`11:29 - 11:59`, `30.3s`]

How far can each stalled SM jump safely without rolling back state?
GPUsim applies Chandy-Misra conservative lookahead bounded by the unloaded L2 hit floor, about two hundred cycles on Ampere.
That minimum round-trip floor acts as a physical speed-of-light horizon across the on-chip interconnect.
Across Ampere and Blackwell, no shared L2 reply can cross the interconnect before that floor.
When we clamp jumps at that horizon, fast L2 sector hits return right on schedule.
Meanwhile, both SMs enter our global min-heap in strict timestamp order before DRAM finishes.

## PDF Page 29 (Part I · Ch. 5 (GPUsim)) — Slide 28 / 99: Cross-SM L2 Lookahead (3/3) [`11:59 - 12:19`, `19.7s`]

Finally, off-chip graphics DRAM returns that missing sector to shared L2.
Because earlier clamping preserved arrival order in our min-heap, L2 MSHR miss merging stays exact.
One sector fill satisfies the merged MSHR entry and wakes waiting warps across SMs together.
Together with kernel launch and tail overheads, lookahead clamping yields full-kernel cycle counts with zero rollbacks.

## PDF Page 30 (Part I · Ch. 5 (GPUsim)) — Slide 29 / 99: Worked Example: 514-Cycle Tensor Core Tile [`12:20 - 12:54`, `33.8s`]

Let's trace this five-hundred-fourteen-cycle Ampere Tensor Core tile from start to finish.
Warps first issue asynchronous LDGSTS copies, jump a short barrier wait, and update pointers.
Every warp then stalls together at DEPBAR while waiting on off-chip DRAM sector fills.
Instead of ticking empty latches, GPUsim crosses that long stall in two L2-clamped heap jumps.
After a block barrier, warps load shared-memory tiles into Tensor Core matrix math.
Across the tile, GPUsim skips nearly ninety-eight percent of cycles without timing drift.
Yet exact stall jumps depend on accurate sectored cache rules underneath, so let's check L1 and L2.

## PDF Page 31 (Part I · Ch. 5 (GPUsim)) — Slide 30 / 99: L1 Modeling (1/2): Per-Sector Miss Tracking [`12:54 - 13:22`, `27.9s`]

At L1, in-flight MSHRs merge concurrent misses to the exact same pending sector, saving extra L2 fetches.
What happens in the red box when another warp requests an unfetched sibling sector?
A CPU whole-line MSHR matches the pending parent tag and falsely merges without fetching L2.
In the green box, our four-bit sector mask tracks each sibling separately and fetches the missing sector.
That cuts L1 miss error from over forty percent down to real NVIDIA Nsight Compute, or NCU, counters.

## PDF Page 32 (Part I · Ch. 5 (GPUsim)) — Slide 31 / 99: L1 Modeling (2/2): Streaming Loads & Store Residency [`13:23 - 13:46`, `23.4s`]

For streaming loads in our L1 set, normal MRU insertion puts one-off weights up front and evicts reused tiles.
Blackwell instead tags streams as evict-first, or dot-EF, placing them in the victim slot to protect hot tiles.
Meanwhile, GPU L1 caches do not auto-sync writes across SMs, so barriers flush stale lines.
Within the writing SM, however, a store keeps its sectors valid locally for fast read-after-write hits.

## PDF Page 33 (Part I · Ch. 5 (GPUsim)) — Slide 32 / 99: L2 Modeling (1/2): Write-Validate vs. Read-for-Ownership [`13:47 - 14:14`, `27.3s`]

Before shared L2, a per-SM store coalescer merges nearby sector writes.
Suppose a warp overwrites a full sector whose parent tag misses in L2.
A CPU cache would trigger read-for-ownership, or RFO, fetching the entire line from DRAM first.
That wastes bandwidth reading ninety-six bytes of sibling sectors nobody needs.
GPU L2 write-validate instead marks that full sector valid and dirty directly, with zero DRAM reads.
For partial sub-sector writes, hardware uses byte-enable masks to merge modified bytes cleanly.

## PDF Page 34 (Part I · Ch. 5 (GPUsim)) — Slide 33 / 99: L2 Modeling (2/2): Register Spills & TMA Copies [`14:15 - 14:57`, `42.6s`]

What happens in the lower-left card when a heavy kernel runs out of on-chip registers per thread?
The compiler offloads, or spills, extra variables into local memory, which actually routes through sectored L1 and L2.
If a simulator used CPU-style contiguous thread stacks, a warp spill would scatter across thirty-two cache lines.
That naive layout would falsely inflate simulated L1 and L2 sector misses on register-heavy kernels.
Real GPU hardware instead interleaves four-byte thread words side by side, packing the whole warp spill into a single line.
Beside it, Blackwell's Tensor Memory Accelerator, or TMA, streams tiles straight from L2 into shared memory, bypassing L1 and registers.
Each arriving sector decrements a hardware byte counter called mbarrier, waking warps once remaining bytes reach zero.

## PDF Page 35 (Part I · Ch. 5 (GPUsim)) — Slide 34 / 99: Sizing GPU Caches: The Speed–Accuracy Dilemma [`14:58 - 15:44`, `46.4s`]

Accurate L1 and L2 rules time a fixed GPU, yet pre-RTL architects must also sweep dozens of candidate cache sizes.
On the Ampere miss-ratio curve on the left, designers hunt for the sharp thirty-two-kilobyte working-set knee.
That true knee tells designers how big L1 needs to be without wasting on-chip SRAM area.
Exact sectored search trees give the dark blue ground-truth curve, yet run over ten times too slow.
If standard HOTL instead ticks once per warp regardless of stride, the orange curve shifts sharply rightward.
That rightward shift badly overestimates working-set size and tricks architects into over-sizing L1.
On the right, our roadmap couples Maeda and Xu's hierarchical reuse distance, or HRD, with a coalesced line-volume clock.
Our green coupled HRD-HOTL hugs the exact knee in constant time per access without any search trees.

## PDF Page 36 (Part I · Ch. 5 (GPUsim)) — Slide 35 / 99: Sectored HRD (1/3): GPU Line as Two-Level HRD [`15:45 - 16:12`, `27.3s`]

To build that model, we represent each sectored GPU line as a two-level HRD hierarchy.
At the coarse level, each parent cache-line tag governs LRU eviction across lines.
At the fine level, four valid bits track which sectors were fetched on demand.
Why do simpler shortcuts fail in the two pitfalls shown below?
In pitfall one, parent-tag-only models count unfetched sibling sectors as false cache hits.
In pitfall two, separate sector stacks miss parent-tag evictions that wipe resident sectors.

## PDF Page 37 (Part I · Ch. 5 (GPUsim)) — Slide 36 / 99: Sectored HRD (2/3): Coupled Sibling Refresh & Max-Gap Law [`16:13 - 16:44`, `31.0s`]

Picture each parent line as four sibling sectors sharing a single eviction tag.
In the green panel, touching sibling sector S-zero refreshes parent tag A to MRU.
Because siblings reset tag age, sector survival tracks the largest single gap rather than the sum.
In the red panel, once any gap reaches capacity C, parent eviction wipes every sector.
When a line returns after parent eviction, hardware suffers a Type I tag-eviction miss.
When a warp touches an empty sibling under a resident tag, hardware takes a Type II sector miss.

## PDF Page 38 (Part I · Ch. 5 (GPUsim)) — Slide 37 / 99: Sectored HRD (3/3): Intra-Warp Lane Order Bound [`16:45 - 17:04`, `19.7s`]

What happens if hardware serializes the active lanes inside a warp in arbitrary order?
Any lane shuffle inside a warp shifts stack depth by at most thirty-two sectors.
Against the full green cache bar, that tiny orange sliver is under one percent.
So lane order inside a warp leaves the working-set knee unchanged on our miss curve.

## PDF Page 39 (Part I · Ch. 5 (GPUsim)) — Slide 38 / 99: Coupled HRD–HOTL (1/3): Line-Volume Clock [`17:05 - 17:31`, `25.6s`]

Now let's fix the clock distortion that shifted scalar HOTL rightward.
A scattered strided warp touches four distinct cache lines at once.
Beside it, a coalesced warp touches only one cache line.
In the red panel, a naive warp clock gives each warp one tick and undercounts evictions.
In the green panel, our line-volume clock instead counts distinct parent lines per warp.
Scattered bursts advance our clock proportionally faster, matching true cache-line eviction traffic.

## PDF Page 40 (Part I · Ch. 5 (GPUsim)) — Slide 39 / 99: Coupled HRD–HOTL (2/3): Five Integers Per Line [`17:31 - 17:57`, `25.6s`]

How do we track coupled sibling refresh in constant time per access?
Each cache line keeps a shadow state of just five integers.
The leading slot stores the last volume timestamp, followed by four sector gaps.
After elapsed volume delta-V, each sibling keeps the larger of its gap and delta-V.
The touched sector logs its maximum gap into our histogram and resets to zero.
Every update finishes in constant time with no search tree.

## PDF Page 41 (Part I · Ch. 5 (GPUsim)) — Slide 40 / 99: Coupled HRD–HOTL (3/3): From State to Miss-Ratio Curve [`17:58 - 18:18`, `20.8s`]

After the trace pass, a fast histogram sweep evaluates every cache size in microseconds.
Our volume-clock histogram first gives the parent-line footprint curve.
Where footprint matches cache size C, we read off cutoff window w-star.
That cutoff splits recorded sector gaps into hits below w-star and misses above.
One linear pass plus bin readout recovers the entire sectored miss curve.

## PDF Page 42 (Part I · Ch. 5 (GPUsim)) — Slide 41 / 99: Finding the L1 Knee on Ampere & Blackwell [`18:19 - 18:39`, `20.0s`]

Now let's apply that readout to real AI kernel traces across GPU generations.
On the left, Ampere caches full matrix tiles and forms a sharp working-set knee.
On the right, Blackwell streams weights with dot-EF hints, shrinking that persistent tile knee.
Whereas scalar warp clocks shift knees rightward, coupled HRD-HOTL tracks exact LRU within half a percentage point.

## PDF Page 43 (Part I · Ch. 5 (GPUsim)) — Slide 42 / 99: Evaluation (1/3): Calibration & 625 Workloads [`18:40 - 18:58`, `18.6s`]

We validate GPUsim against Ampere RTX 3090 Ti and Blackwell RTX 5090 silicon.
Microbenchmarks freeze base latencies up front with zero per-kernel tuning, holding out NCU counters.
Our unseen corpus spans large language model, FlashInfer attention, and CUTLASS Tensor Core kernels.
On a multi-core host, GPUsim replays the entire corpus in under two minutes.

## PDF Page 44 (Part I · Ch. 5 (GPUsim)) — Slide 43 / 99: Evaluation (2/3): 21.3× Speedup by Skipping Stalls [`18:59 - 19:18`, `19.0s`]

On the left, cycle-driven Accel-Sim and the MICRO baseline stay bottlenecked by empty ticks.
By contrast, full-trace GPUsim runs more than twenty times faster.
The breakdown on the right shows why, as memory stalls consume roughly eighty percent of active cycles.
Instead of ticking idle latches, GPUsim leaps straight across stalls past five hundred KIPS.

## PDF Page 45 (Part I · Ch. 5 (GPUsim)) — Slide 44 / 99: Evaluation (3/3): Hardware Counters & MRC Accuracy [`19:19 - 19:39`, `20.4s`]

High speed means nothing without strict accuracy against real silicon.
Most held-out NCU hardware counters hit zero median error across Ampere and Blackwell.
Full-kernel timing tracks silicon closely, keeping mean IPC error under ten percent.
Online sectored miss curves also stay within half a percentage point of exact LRU.
That wraps up Part I on fast, silicon-validated GPU simulation.

## PDF Page 46 (Part II · Ch. 3 (Tab-RD)) — Slide 45 / 99: Part II · Tab-RD (Thesis Ch. 3) [`19:40 - 20:07`, `26.9s`]

Now let's step back in time from AI-era GPUsim to Part II, our earlier MEMSYS Best Paper project, Tab-RD.
Back when generative models were smaller, we asked whether a compact transformer could synthesize shorter memory traces.
Normally, when architects sweep cache and DRAM designs across long traces, simulation takes days.
Tab-RD instead generates a synthetic memory trace ten times shorter than the original.
When simulators run that compact stream, multi-level miss rates and DRAM queueing latency stay intact.

## PDF Page 47 (Part II · Ch. 3 (Tab-RD)) — Slide 46 / 99: The Simulated Memory System (1/2): Compact 10× Trace Synthesis [`20:07 - 20:26`, `19.3s`]

Tab-RD compresses a long reference trace down to one million synthetic packets.
If we keep only the opening ten percent, we capture cold startup rather than steady state.
If we sample every tenth request instead, we break cache reuse and drain memory queues.
Tab-RD pairs GPT-2 with a symbolic LRU stack to preserve reuse and bursts.

## PDF Page 48 (Part II · Ch. 3 (Tab-RD)) — Slide 47 / 99: The Simulated Memory System (2/2): Unmodified gem5 Hierarchy [`20:27 - 20:44`, `17.0s`]

Unmodified gem5 feeds those synthetic packets straight through a realistic memory hierarchy.
Packets check a non-blocking L1 data cache whose MSHRs track in-flight fills.
Misses cross unified L2 to a multi-bank DRAM controller with open-row-first scheduling.
Across every design point, we measure cache miss ratios and average read latency.

## PDF Page 49 (Part II · Ch. 3 (Tab-RD)) — Slide 48 / 99: Five Coupled Trace Fields (1/2) [`20:45 - 21:10`, `25.2s`]

Why is trace synthesis so challenging when real execution couples five fields per request?
In the table on screen, each request logs arrival timing, read-or-write type, byte address, and size.
Hardware divides that byte address into a sixty-four-byte cache block plus a byte offset.
The final column records the program counter, or PC, identifying which instruction issued the access.
Each PC locks the operation type, transfer size, arrival burst, and address stride together.

## PDF Page 50 (Part II · Ch. 3 (Tab-RD)) — Slide 49 / 99: Prior Statistical Synthesis Breaks the Coupling (2/2) [`21:11 - 21:31`, `20.3s`]

In the three cards below, prior statistical generators break that cross-field coupling.
On the left, WEST and STM flip random read-or-write coins while dropping PCs, sizes, and bursts.
In the middle, standalone HRD omits PCs and bursts, picking random lines on cold page misses.
On the right, Mocktails runs four unlinked chains with no PC and no reuse stack.

## PDF Page 51 (Part II · Ch. 3 (Tab-RD)) — Slide 50 / 99: A Trace as a Table (1/2) [`21:32 - 21:54`, `22.4s`]

To keep all five fields coupled, we format the memory trace on the left as an ordered table.
Why do continuous neural generators, such as adversarial networks or variational autoencoders, fail on memory addresses?
In the center plot, continuous sampling noise blurs sharp cache-line boundaries across adjacent blocks.
Even a tiny byte nudge crosses that boundary and turns a warm hit into a false miss.

## PDF Page 52 (Part II · Ch. 3 (Tab-RD)) — Slide 51 / 99: GPT-2 Writes Rows Digit by Digit (2/2) [`21:55 - 22:20`, `25.5s`]

On the right, following REaLTabFormer, GPT-2 writes each table row character by character as digit tokens.
Causal self-attention conditions each new token on the earlier fields within that same row.
At the bottom right, softmax forms a sharp probability peak on digit six for our target address.
By sampling exact digits, GPT-2 avoids continuous blur, though small tail probabilities remain on neighboring hundreds digits.
Those rare high-order digit slips are what we test next.

## PDF Page 53 (Part II · Ch. 3 (Tab-RD)) — Slide 52 / 99: Timing Needs Request Spacing (1/2) [`22:21 - 22:40`, `19.0s`]

Before we test GPT-2 traces, look on the left at what drives realistic memory timing.
Dense request bursts quickly fill the L1 MSHR miss buffers and stall newer misses.
Concurrent off-chip misses then queue up together inside the unified DDR3 read queue.
Only an active queue exercises open-row hits against bank conflicts across memory banks.

## PDF Page 54 (Part II · Ch. 3 (Tab-RD)) — Slide 53 / 99: Hits Need 64B Block Reuse (2/2) [`22:40 - 23:00`, `19.3s`]

On the right, accurate cache hit rates require exact reuse of sixty-four-byte blocks.
Hardware drops the low byte offset and matches cache tags by aligned block ID.
In the four-line cache timeline below, nearby repeats hit cleanly while older blocks get evicted.
Even a single wrong block ID turns those warm green hits into false misses.

## PDF Page 55 (Part II · Ch. 3 (Tab-RD)) — Slide 54 / 99: Predicting Raw Instruction Counts (1/2) [`23:00 - 23:20`, `20.0s`]

First let's test Tab-IC, where GPT-2 predicts raw instruction-count timestamps inside every row.
At the top, those timestamp digits consume nearly a third of the row, diluting attention.
Worse, when we compress the full program span into a shorter trace, arrival gaps stretch tenfold.
In the timeline below, each request finishes alone, leaving the memory queues completely empty.

## PDF Page 56 (Part II · Ch. 3 (Tab-RD)) — Slide 55 / 99: Why That Drains the Queues (2/2) [`23:21 - 23:36`, `15.2s`]

The bar chart on the right shows what happens inside gem5 across our SPEC benchmarks.
Because stretched gaps empty the memory queues, Tab-IC underestimates DRAM read latency by over twenty percent.
Meanwhile, noisy timestamp tokens corrupt address predictions and more than double cache misses.

## PDF Page 57 (Part II · Ch. 3 (Tab-RD)) — Slide 56 / 99: Predicting Raw Addresses (1/2): A False Miss [`23:37 - 23:57`, `20.3s`]

Next, Tab-Base drops raw timestamps and paces requests by row order to keep queues active.
However, it still predicts raw decimal byte addresses with no cache-block tracking.
In the worked trace on the left, opening misses warm up three resident cache blocks.
On the final step, Tab-Base slips on the hundreds digit, jumping to an uncached block and missing.

## PDF Page 58 (Part II · Ch. 3 (Tab-RD)) — Slide 57 / 99: Predicting Raw Addresses (2/2): +149% L1 Error [`23:58 - 24:13`, `15.5s`]

On the right, those occasional digit slips shatter temporal reuse across active L1 cache sizes.
Across that active region, Tab-Base inflates average miss ratios by nearly one hundred fifty percent.
The curves meet only at four kilobytes, once the entire trace footprint fits inside cache.

## PDF Page 59 (Part II · Ch. 3 (Tab-RD)) — Slide 58 / 99: Root Cause 1 (1/2): Binary Blocks vs. Decimal Digits [`24:14 - 24:45`, `31.0s`]

Why does a minor digit slip hurt cache accuracy so badly in real hardware?
The culprit is a base mismatch between binary cache hardware and decimal text tokens.
On the left, hardware slices memory on binary boundaries so sixty-four contiguous bytes share a block.
Every byte offset inside that range maps to the exact same cache block ID.
On the right, our language model instead spells out every byte address in base-ten digits.
Because decimal places never align with binary blocks, any change in the hundreds digit crosses block boundaries.

## PDF Page 60 (Part II · Ch. 3 (Tab-RD)) — Slide 59 / 99: Root Cause 1 (2/2): +100B = 64B + 36B [`24:46 - 25:07`, `21.8s`]

Look at the cache-line strips and perturbation table below to check the byte math.
Low-order digit shifts stay inside our sixty-four-byte block and still hit cleanly.
However, a single digit slip there adds one hundred bytes at once.
That jump crosses into the next block with thirty-six extra bytes left over.
Decimal token noise therefore scrambles block IDs and offsets, breaking cache-line locality.

## PDF Page 61 (Part II · Ch. 3 (Tab-RD)) — Slide 60 / 99: Root Cause 2 (1/2): Every Digit Costs the Same [`25:08 - 25:27`, `19.3s`]

Why doesn't standard training teach GPT-2 to avoid those high-order digit slips?
Token cross-entropy weights every digit position equally, blind to binary block boundaries.
In the worked check on the left, the green candidate misses three digits yet hits its block.
Below it, the orange and red candidates miss one digit yet jump blocks and miss.

## PDF Page 62 (Part II · Ch. 3 (Tab-RD)) — Slide 61 / 99: Root Cause 2 (2/2): Hardware Misses Are a Step [`25:28 - 25:46`, `18.3s`]

On the right, real cache hardware follows a sharp step aligned with binary block boundaries.
Inside the green resident block, miss cost stays zero, then jumps sharply outside.
In the lower plot, flat per-digit error ignores where that binary boundary sits.
Standard loss therefore penalizes harmless in-block shifts harder than cross-block false misses.

## PDF Page 63 (Part II · Ch. 3 (Tab-RD)) — Slide 62 / 99: Reuse Distance Survives Relocation (1/2) [`25:47 - 26:16`, `29.3s`]

How can we align our representation with binary cache blocks instead of fragile decimal digits?
Tab-RD replaces raw byte reuse with symbolic LRU stack depth, which we denote RD.
On the left, operating-system base relocation shifts addresses and rewrites every decimal digit.
A raw-address model sees unfamiliar digit tokens even though cache hits stay identical.
In the center panel, the count of distinct intervening blocks stays completely unchanged under relocation.
Cold blocks record infinity, while the repeat touch still lands cleanly at stack slot three.

## PDF Page 64 (Part II · Ch. 3 (Tab-RD)) — Slide 63 / 99: One Stack Answers Every Cache Size (2/2) [`26:17 - 26:43`, `25.8s`]

On the right, our stack orders active blocks from the top MRU slot downward.
Whenever a block is touched, it moves to the top and pushes intervening blocks down.
By Mattson's stack inclusion, any larger LRU cache holds every block in a smaller cache.
With our target block at slot three, smaller caches above the cut miss while larger caches hit.
This inclusion rule is exact for fully associative LRU and closely tracks set-associative caches.

## PDF Page 65 (Part II · Ch. 3 (Tab-RD)) — Slide 64 / 99: Worked Stack (1/2): Warm Locality & MRU Promotion [`26:43 - 27:07`, `23.1s`]

Let's trace this nine-request example from opening warmup on the left to warm hits on the right.
Two unseen blocks arrive cold up front, recording infinity and pushing older entries down.
Warm locality then takes over across the final three green requests.
Each repeat touch outputs its shallow stack slot and promotes that block to MRU.
Symbolic slots replace fragile multi-digit addresses with compact, relocation-invariant reuse indices.

## PDF Page 66 (Part II · Ch. 3 (Tab-RD)) — Slide 65 / 99: Worked Stack (2/2): Five-Column Tab-RD Row [`27:07 - 27:34`, `26.5s`]

In the bottom panel, Tab-RD splits the work cleanly between GPT-2 and our symbolic stack.
On the left, we drop raw timestamps and pace requests by row order to keep queues active.
Inside each row, GPT-2 predicts operation, a fallback seed address, size, PC, and stack depth.
Because stack depth comes last, causal attention links the PC and earlier fields directly to reuse.
Across rows, our external symbolic stack tracks exact binary cache blocks with zero drift.

## PDF Page 67 (Part II · Ch. 3 (Tab-RD)) — Slide 66 / 99: Why 64 Slots (1/2): 94.7% Coverage [`27:34 - 27:54`, `19.3s`]

Why do we cap our symbolic stack at sixty-four active slots on the left?
At standard CPU cache-line width, those slots cover a compact four-kilobyte working set.
Every stack slot also fits neatly into just two digit tokens inside each row.
Across our SPEC traces, that compact window captures nearly ninety-five percent of finite block reuses.

## PDF Page 68 (Part II · Ch. 3 (Tab-RD)) — Slide 67 / 99: Why 64 Slots (2/2): Preserves Block Hits Across L1 Sizes [`27:54 - 28:11`, `16.5s`]

On the right, only the remaining five percent of far or cold accesses use the fallback address.
Across the cache-size grid below, Tab-Base loses every warm hit, whereas Tab-RD matches the reference row.
Even in set-associative caches, our stack keeps active miss-ratio error down to two percentage points.

## PDF Page 69 (Part II · Ch. 3 (Tab-RD)) — Slide 68 / 99: Rebuilding Addresses (1/2): Stack & Two-Way Mux [`28:11 - 28:38`, `26.6s`]

Let's see how Tab-RD rebuilds exact memory addresses at generation time.
On the left, GPT-2 emits the operation, size, PC, and a noisy red seed.
Beneath that seed, the green RD token predicts stack slot three.
Path zero uses that seed only on cold or out-of-window misses.
On a stack hit, Path one tells our selector mux to ignore that noisy seed.
It reads the exact block address straight from slot three and promotes it to MRU.

## PDF Page 70 (Part II · Ch. 3 (Tab-RD)) — Slide 69 / 99: Rebuilding Addresses (2/2): Exact Block Restored [`28:39 - 28:58`, `19.0s`]

On the right, Tab-RD packs all five fields into a finished synthetic packet.
It copies forward GPT-2's coupled operation, size, and PC alongside the uniform row index.
The selector mux attaches the restored binary block address, free of any decimal digit slip.
Let's now replay this synthetic packet stream inside unmodified gem5 across real benchmarks.

## PDF Page 71 (Part II · Ch. 3 (Tab-RD)) — Slide 70 / 99: Evaluation (1/2): L1 Miss Ratio [`28:58 - 29:28`, `29.3s`]

We test twelve post-warmup SPEC benchmarks against prior statistical HRD and STM generators.
After GPU synthesis on an A100, our compact traces speed up every gem5 sweep ten times.
On the left, Tab-RD hugs the reference L1 miss curve within two percentage points.
Across active caches, that error is over six times lower than HRD and STM.
On the right, Tab-RD wins nine workloads, missing mainly on the chess engine deepsjeng.
Its sequential table initialization creates rising seed digits that pull RD toward cold misses.

## PDF Page 72 (Part II · Ch. 3 (Tab-RD)) — Slide 71 / 99: Evaluation (2/2): L2 & Read Latency [`29:28 - 29:55`, `26.5s`]

In the lower-left chart, local L2 miss ratio measures what fraction of L1 misses also miss in L2.
When L1 reaches four kilobytes, it filters out warm hits and creates a sharp upward step.
Tab-RD captures that step within five percent error, whereas HRD misses it almost entirely.
In the lower-right chart, Tab-RD preserves bursty request arrivals for the lowest DRAM read-latency error.
That wraps up memory synthesis, so what if we need full out-of-order CPU simulation?

## PDF Page 73 (Part III · Ch. 4 (VitaBeta)) — Slide 72 / 99: Part III · VitaBeta (Thesis Ch. 4) [`29:55 - 30:20`, `24.5s`]

Part III answers that question with VitaBeta, our CPU trace-pruning work submitted to ACM TACO.
Recall from Part I that GPU warps could not skip loops because hardware barriers lock warps together.
By contrast, a CPU thread executes loops independently, with no warp barrier inside its core.
That freedom lets VitaBeta prune repetitive steady-state loops right inside each sampled slice.
Unmodified cycle simulators then replay those pruned slices without per-design retraining.

## PDF Page 74 (Part III · Ch. 4 (VitaBeta)) — Slide 73 / 99: Sampling Background (1/3): SimPoint [`30:21 - 30:46`, `25.2s`]

Look at the top banner to see how CPU sampling works across two complementary scales.
Macro-samplers pick representative slices from long runs, while VitaBeta trims repetition inside each slice.
In panel a, SimPoint cuts execution into fixed slices and counts Basic Block Vectors, or BBVs.
Each BBV is a code-frequency fingerprint showing how often each loop block ran.
Random projection and k-means clustering group similar fingerprints to pick one weighted slice per cluster.

## PDF Page 75 (Part III · Ch. 4 (VitaBeta)) — Slide 74 / 99: Sampling Background (2/3): BarrierPoint [`30:46 - 31:09`, `22.5s`]

What happens when a parallel program spreads threads across multiple CPU cores?
In panel b, BarrierPoint cuts execution at global synchronization barriers where all threads meet.
Between barriers, it pairs code fingerprints with reuse-distance profiles to cluster parallel intervals.
Yet on the right, lock-free or task-parallel programs have no global barriers at all.
Even with barriers, an inter-barrier interval can span billions of dynamic instructions.

## PDF Page 76 (Part III · Ch. 4 (VitaBeta)) — Slide 75 / 99: Sampling Background (3/3): LoopPoint, Still 5 Hours [`31:10 - 31:34`, `24.2s`]

In panel c, LoopPoint handles multi-threaded programs by cutting at loop boundaries instead of barriers.
It masks spin-wait libraries so idle waiting threads never distort region clustering.
Yet on the right, a sampled slice in ChampSim or gem5 still takes roughly five hours.
Across a multi-design sweep, total simulation time quickly stretches into days.
To shrink that five-hour slice, let's open a sampled region and see where its time goes.

## PDF Page 77 (Part III · Ch. 4 (VitaBeta)) — Slide 76 / 99: >80% of a Slice Repeats Warm Loops (602.gcc) [`31:34 - 31:56`, `21.8s`]

Here we inspect a representative SimPoint slice from the GCC compiler in SPEC.
In panel a, L1 data-cache misses stay flat except during brief working-set spikes.
In panel b, L1 instruction-cache misses spike only when execution enters fresh code.
Together, those data and code transitions occupy under twenty percent of the slice.
Over eighty percent of the slice simply repeats flat, steady loops.

## PDF Page 78 (Part III · Ch. 4 (VitaBeta)) — Slide 77 / 99: Warm Loops Leave Hardware Unchanged (1/2) [`31:57 - 32:22`, `25.5s`]

Why do those steady loop iterations add almost nothing new in a cycle simulator?
In panel a, once L2 and the shared last-level cache, or LLC, warm up, residency stays stationary.
Page-translation caches, called TLBs, also hit locally without slow page-table walks.
Hardware prefetchers like BERTI, SPP, and Bingo, which fetch upcoming blocks ahead of demand, stay locked on strides.
Late loop iterations therefore see almost the exact same hardware state as early ones.

## PDF Page 79 (Part III · Ch. 4 (VitaBeta)) — Slide 78 / 99: Phase Shifts Change Hardware State (2/2) [`32:23 - 32:46`, `22.8s`]

Now contrast that quiet loop with a working-set phase shift in panel b.
Fresh data triggers L2 and LLC miss bursts that evict resident cache lines.
Off-chip misses saturate MSHRs and contend across DRAM banks, while cold pages trigger TLB walks.
Meanwhile, BERTI, SPP, and Bingo reset confidence to relearn strides and spatial bitmaps.
These brief transitions drive the timing changes a cycle simulator must capture.

## PDF Page 80 (Part III · Ch. 4 (VitaBeta)) — Slide 79 / 99: Dropping Single Instructions Gives <1.08× [`32:46 - 33:11`, `24.2s`]

Could we speed up simulation by dropping repeatable load instructions individually?
At the top of panel a, real silicon gates stable loads to save cache-port energy.
In a software simulator below, however, over ninety percent of instructions still remain.
Branches, arithmetic, and pointer ops still step through fetch, dispatch, and the ROB every cycle.
That hits Amdahl's speedup wall, so single-instruction filters in panel b barely accelerate simulation at all.

## PDF Page 81 (Part III · Ch. 4 (VitaBeta)) — Slide 80 / 99: Disconnected 1M Cuts Leave Caches Cold [`33:11 - 33:34`, `22.5s`]

What if we instead sample short disconnected intervals across the slice?
In panel a, narrow cuts step right past most brief working-set phase shifts.
Short warmup prefixes leave almost ninety percent of the shared LLC cold.
Every cut boundary also resets Bingo spatial tables and wipes SPP prefetcher history.
In panel b, those false cold misses push IPC error past twenty-six percent, far above VitaBeta.

## PDF Page 82 (Part III · Ch. 4 (VitaBeta)) — Slide 81 / 99: Transition Windows Keep Caches Warm [`33:34 - 34:01`, `27.0s`]

VitaBeta avoids cold resets on GCC by replaying only phase-transition windows in time order.
The opening loop-entry window pays cold misses once, warming L2 and the LLC.
It also trains BERTI and Bingo until their prefetcher tables lock in.
VitaBeta then skips the steady loop while keeping caches, TLBs, and prefetchers warm.
That warm state flows straight into Window two to reproduce true phase evictions.
Now how do we spot which memory accesses actually stall an out-of-order CPU?

## PDF Page 83 (Part III · Ch. 4 (VitaBeta)) — Slide 82 / 99: Why the ROB Hides Individual Stalls (1/3) [`34:02 - 34:29`, `26.9s`]

That task is tricky because an out-of-order core blurs individual instruction retirement.
In panel a, the circular ROB executes instructions out of order yet retires them in program order.
In the timeline below, an isolated DRAM miss commits slowly, whereas an isolated cache hit commits quickly.
In the bottom group, fast cache hits finish right while an older overlapping DRAM miss is still waiting.
Once that miss completes, the ROB graduates them together in one shared retirement batch.

## PDF Page 84 (Part III · Ch. 4 (VitaBeta)) — Slide 83 / 99: Why the ROB Hides Individual Stalls (2/3) [`34:30 - 34:54`, `24.2s`]

In panel b, look at the five-instruction trace table recorded by our profiler.
The top rows retired alone, separating a slow DRAM miss from a fast hit.
In the bottom batch, however, fast cache hits retired alongside a stalling DRAM load.
Because hardware logs only retired ops per cycle, every row in that batch gets one rate.
That shared rate blurs the hits and miss together, hiding which instruction stalled.

## PDF Page 85 (Part III · Ch. 4 (VitaBeta)) — Slide 84 / 99: Why the ROB Hides Individual Stalls (3/3) [`34:55 - 35:20`, `25.5s`]

In panel c, stack reuse distance provides the clue needed to split that blurred batch.
Although those instructions retired together, their cache-block reuse histories look very different.
Warm hits touch blocks near stack top, whereas the cold DRAM miss has infinite reuse distance.
We therefore assign positive throughput scores to the hits and a deep stall spike to the miss.
Across the batch, their average still matches the exact commit rate observed by hardware.

## PDF Page 86 (Part III · Ch. 4 (VitaBeta)) — Slide 85 / 99: The Four-Stage VitaBeta Pipeline [`35:21 - 35:48`, `27.0s`]

This overview connects all four stages of VitaBeta from left to right.
Stage one runs an anchor pass with prefetchers off to log locality and ROB batch rates.
Stage two recovers per-instruction stalls via our frozen neural router or CPU-only smoother.
Stage three fits smooth warmup trends in linear time to isolate working-set cliffs.
Stage four scales and merges windows to hit any target instruction budget.
Ordered windows then replay in ChampSim over nine times faster on SimPoint.

## PDF Page 87 (Part III · Ch. 4 (VitaBeta)) — Slide 86 / 99: Stage 2 (Neural): Masked Stall Recovery (1/2) [`35:48 - 36:14`, `25.5s`]

With Stage one's trace recorded, let's see how ImputeFormer learns to un-mix stalls.
In panel a, each window groups PCs, access types, block IDs, and reuse distances with unmasked ROB rates.
In pre-training, we mask fifteen percent of the locality cells and train attention routers to reconstruct them.
That cross-feature link learns that infinite reuse distance drives sharp batch slowdowns.
Trained on one graph trace, the frozen router transfers across unseen suites without retraining.

## PDF Page 88 (Part III · Ch. 4 (VitaBeta)) — Slide 87 / 99: Stage 2 (Neural): Recovered Throughput (2/2) [`36:14 - 36:40`, `25.2s`]

At inference time in panel b, unmasked traces pass straight through that frozen router.
Inside our blurred batch, the router separates the green cache hits from the red stalling load.
The warm hits recover positive throughput bars matching the solo hit next door.
The cold DRAM miss drops into a deep negative bar, while the batch average stays unchanged.
At the bottom, step smoothness keeps steady loops flat while preserving sharp phase cliffs.

## PDF Page 89 (Part III · Ch. 4 (VitaBeta)) — Slide 88 / 99: Stage 2 (CPU-Only): Step-Preserving Smoothing [`36:40 - 37:05`, `24.2s`]

What if an architect has no GPU available during trace preparation?
In panel a, our CPU-only mode runs Condat's linear-time taut-string smoother on ROB batch rates.
Picture pulling a string taut inside a narrow tube around the cumulative ROB walk.
Unlike moving averages that blur edges, the taut string keeps loops flat and cliffs sharp.
In panel b, this CPU-only mode already beats unpruned simulation on the very first run.

## PDF Page 90 (Part III · Ch. 4 (VitaBeta)) — Slide 89 / 99: Stage 3 (1/2): Expected O(L) Trend Segmentation [`37:05 - 37:30`, `24.8s`]

In Stage three, we segment that throughput signal to locate true working-set cliffs.
An all-pairs search across a full slice would take quadratic time, which is infeasible.
At the top of panel a, we fit a local autoregressive trend, called AR1, via running prefix sums.
Prefix subtraction scores any candidate span in constant time without rescanning.
Below, Pruned Exact Linear Time segmentation, or PELT, drops weak candidates early for expected linear time.

## PDF Page 91 (Part III · Ch. 4 (VitaBeta)) — Slide 90 / 99: Stage 3 (2/2): No False Cuts in Warmup [`37:31 - 37:55`, `24.8s`]

In panel b, compare both segmentation models side by side on a graph trace during warmup.
As the LLC fills and prefetchers train, throughput climbs along a smooth ramp.
On the left, flat-mean PELT mistakes that warmup ramp for three false staircase cuts, wasting budget.
On the right, trend-aware AR1-PELT fits each smooth warmup slope without splitting it.
It triggers zero false cuts on warmup, saving our budget for abrupt working-set cliffs.

## PDF Page 92 (Part III · Ch. 4 (VitaBeta)) — Slide 91 / 99: Stage 4: Cliff-Scaled Window Merge & Budget Search [`37:56 - 38:22`, `25.8s`]

Once those cliffs are marked, Stage four wraps time-ordered windows around them.
In panel a, bigger cliffs get wider windows above a minimum floor that refills the ROB.
In panel b, a global width dial scales all windows up or down monotonically.
Adjacent windows merge when they touch, while binary search on that dial hits our exact budget.
In panel c, two nearby shifts merge up front, while warm caches carry into the final cliff.

## PDF Page 93 (Part III · Ch. 4 (VitaBeta)) — Slide 92 / 99: Evaluation (1/3): 9.23× Speedup, Low IPC Error [`38:23 - 38:48`, `25.3s`]

We test VitaBeta in ChampSim across SPEC, GAP graph, and server suites with three prefetchers.
Every run uses our frozen neural router without retraining.
At twofold pruning in panel c, IPC, cache-miss, and TLB errors stay minimal.
Under aggressive pruning in panels a and b, mean IPC error stays near five percent.
Mean cache-latency error stays under three percent across the test matrix.
Overall, VitaBeta delivers nine point two times speedup on SimPoint.

## PDF Page 94 (Part III · Ch. 4 (VitaBeta)) — Slide 93 / 99: Evaluation (2/3): Prefetcher Ranking Preserved [`38:48 - 39:13`, `24.2s`]

In early exploration, architects care most about ranking candidate designs in the right order.
Because Stage one runs with prefetchers off, windows never favor any prefetcher design.
In panel a, VitaBeta preserves exact Kendall rank correlation across pruning ratios, with zero flips.
Panels b through d show why SPP ranks ahead of Bingo and BERTI everywhere.
Prefetcher speedup drift stays near one percent, far smaller than true gaps between designs.

## PDF Page 95 (Part III · Ch. 4 (VitaBeta)) — Slide 94 / 99: Multi-Core gem5 (1/2): Offline vs. Live Execution [`39:13 - 39:38`, `24.8s`]

Why does full-system multi-core gem5 require more care than offline ChampSim replay?
In panel a, ChampSim reads pre-recorded trace files, so file seeks jump straight past steady loops.
In panel b, live SkyLake cores run Linux over a shared cache-coherence directory called MESI.
That directory tracks which core owns or shares every cached memory block.
If we skipped live instructions, we would corrupt registers, page tables, and coherence, so we save micro-checkpoints.

## PDF Page 96 (Part III · Ch. 4 (VitaBeta)) — Slide 95 / 99: Multi-Core gem5 (2/2): Synchronized 4-Core Timeline [`39:39 - 40:02`, `23.1s`]

At the bottom in panel c, we stack VitaBeta onto LoopPoint inside four-core gem5.
Host KVM virtualization fast-forwards Linux boot, and LoopPoint picks representative multi-thread regions.
Inside each region, VitaBeta finds phase cliffs from elastic traces and saves synchronized checkpoints.
Unmodified gem5 restores all cores together to warm L1, shared MESI L2, and TLBs.
All cores then time each transition window together without corrupting live OS state.

## PDF Page 97 (Part III · Ch. 4 (VitaBeta)) — Slide 96 / 99: Evaluation (3/3): 23.9× on 4-Core gem5 [`40:03 - 40:27`, `24.5s`]

Across the NAS Parallel Benchmarks in panel a, VitaBeta delivers twenty-four times raw speedup over full execution.
Stacked onto LoopPoint, intra-slice pruning still adds five point six times speedup on LoopPoint.
Geomean IPC, DRAM-latency, and cache-latency errors all stay under ten percent.
In panel b, our toughest case is cache-miss sensitivity on the LU matrix solver under MESI synchronization.
Even there, panel c shows strong whole-program speedups across every parallel benchmark.

## PDF Page 98 (Trilogy Synthesis & Closing) — Slide 97 / 99: Dissertation Synthesis [`40:28 - 40:56`, `28.2s`]

To bring all three chapters together, this thesis adapts reuse-distance locality to each machine's native granularity.
In Part I, GPUsim pairs sectored HRD-HOTL with next-event stall jumps for over twenty times speedup.
In Part II, Tab-RD pairs tabular generation with a symbolic LRU stack, accelerating sweeps tenfold.
In Part III, VitaBeta un-mixes ROB batches via reuse distance for nine point two times speedup on SimPoint.
With synchronized checkpoints, intra-slice pruning also adds five point six times speedup on LoopPoint in multi-core gem5.

## PDF Page 99 (Trilogy Synthesis & Closing) — Slide 98 / 99: Thank You: Questions & Discussion [`40:57 - 41:17`, `20.3s`]

This thesis produced four published or accepted papers, highlighted by our ACM MEMSYS Best Paper Award.
Two manuscripts on VitaBeta and GPUsim are now under review at ACM TACO and ISCA.
I deeply thank my supervisors, Professor Wei Zhang and Professor Jiang Xu, and all my labmates.
Thank you, Chairperson and committee members, and I gladly welcome your questions.

## PDF Page 100 (Trilogy Synthesis & Closing) — Slide 99 / 99: References: Key Dissertation Bibliography (Chapters 1–5) [`41:17 - 41:35`, `17.3s`]

For reference during discussion, this final slide groups the core bibliography across our thesis.
The left column covers locality theory, trace synthesis, CPU sampling, and changepoint detection.
The right column covers sequence imputation, hardware prefetchers, discrete-event simulation, and GPU architectures.
Limitation summaries and indexed backup slides follow in the appendix.
