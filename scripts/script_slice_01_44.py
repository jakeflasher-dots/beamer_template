#!/usr/bin/env python3
"""
Conversational Mentor-Style Defense Transcript Slice 1 of 3: PDF Pages 1..43
  - Section 1: Opening & Unified Locality Primer (Pages 1..12, Slides 0..11)
  - Section 2A: Part I · Ch. 3 GPUsim Primers, Engine & Cache Pitfalls (Pages 13..43, Slides 12..42)

Calibrated for 1.3x delivery (~40 minutes across all 113 formal pages) under the
Applied Chemistry Chairperson first-pass comprehension standard.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "overhaul_figs"))
from manifest import SLIDE_MANIFEST, FORMAL_MAX_SLIDE_NUM  # noqa: E402


def _clean_hdr(tex_title: str) -> str:
    return (
        tex_title.replace(r"\&", "&")
        .replace(r"\%", "%")
        .replace(r"\#", "#")
        .replace(r"\_", "_")
        .replace(r"\texttt{", "")
        .replace(r"\textbf{", "")
        .replace(r"\emph{", "")
        .replace(r"\ ", " ")
        .replace("}", "")
        .replace("$\\times$", "x")
        .replace("\\times", "x")
        .replace("$\\mathrm{RD}$", "RD")
        .replace("\\mathrm{RD}", "RD")
        .replace("$\\tau=1.00$", "tau=1.00")
        .replace("$\\langle\\text{PC}, \\text{Inst}\\rangle$", "<PC, Inst>")
        .replace("$10^5x$", "10^5x")
        .replace("$", "")
        .replace("---", "—")
    )


HEADERS_01_44: dict[int, tuple[str, str]] = {
    sp.page: (
        sp.part_label,
        sp.title if sp.slide_num == 0 else f"Slide {sp.slide_num} / {FORMAL_MAX_SLIDE_NUM}: {_clean_hdr(sp.title)}",
    )
    for sp in SLIDE_MANIFEST
    if 1 <= sp.page <= 43
}

SCRIPTS_01_44: dict[int, str] = {
    # =========================================================================
    # SECTION 1: OPENING & UNIFIED LOCALITY PRIMER (Pages 1..12)
    # =========================================================================
    1: (
        "Good morning, Chairperson, committee members, and guests. "
        "My name is Chengao Shi, supervised by Professor Wei Zhang and Professor Jiang Xu. "
        "Today I present my dissertation on locality-driven workload synthesis and trace acceleration for fast, accurate chip simulation."
    ),
    2: (
        "Before fabricating a modern processor that costs over fifty million dollars, chip architects face a fundamental question. "
        "How do we size cores, memory caches, and data queues before any hardware circuits exist? "
        "At this early design stage, called pre-RTL exploration, engineers rely on software simulators to test hundreds of candidate designs."
    ),
    3: (
        "However, as the red bars on the right illustrate, detailed cycle-level software simulators hit a severe speed wall. "
        "Because software must tick every internal wire and queue on every single clock cycle, simulation runs one hundred thousand times slower than real silicon. "
        "One second of real AI or server execution takes days of simulator time, turning a hundred-design sweep into weeks."
    ),
    4: (
        "To see why simulators spend most of their effort on memory, let us build a simple physical picture of a cache. "
        "Think of the processor core as a carpenter working at a tiny, fast workbench on the chip called SRAM cache, which responds in about four clock cycles. "
        "Off-chip main memory, called DRAM, is a giant distant warehouse that takes two hundred to five hundred cycles per trip."
    ),
    5: (
        "Crucially, hardware never walks to that distant warehouse to fetch a single four-byte number by itself. "
        "Instead, memory always moves fixed-size contiguous boxes of bytes called cache lines, specifically sixty-four bytes on CPUs and one hundred twenty-eight bytes on GPUs. "
        "For example, because one standard floating-point number occupies four bytes, one sixty-four-byte CPU cache line packs sixteen neighboring numbers together."
    ),
    6: (
        "How can we predict whether a memory request will still sit on that fast workbench without re-simulating every possible cache size? "
        "In nineteen seventy, Mattson introduced Reuse Distance, written as RD, which counts how many distinct cache lines were touched since we last used the same line. "
        "In the stream on the left, between two touches to Line A, the program touches B, C, and B again, which is two distinct lines, so RD equals two."
    ),
    7: (
        "Think of your cache as a stack of books where every book you read moves straight to the top. "
        "Because only two distinct books, B and C, sit above Book A, any workbench that holds at least three books guarantees a cache hit, while a two-book workbench misses. "
        "This stack inclusion rule lets one single Reuse Distance pass predict miss-ratio curves, or MRCs, across every cache size at once."
    ),
    8: (
        "Yet when we apply classical locality to modern heterogeneous systems, three distinct simulation bottlenecks emerge. "
        "First, in Part I on GPUs, massive parallel cores sit completely stalled on off-chip memory for roughly eighty percent of all clock cycles, while existing simulators still tick every empty clock. "
        "Even worse, modern GPUs split each one-hundred-twenty-eight-byte cache line into four thirty-two-byte sectors, breaking flat Reuse Distance math."
    ),
    9: (
        "Second, in Part II on memory systems, cloud customers cannot share proprietary binaries or raw memory traces outside corporate boundaries due to strict confidentiality. "
        "Meanwhile, sweeping a ten-million-request trace across dozens of cache and DRAM settings in the gem5 simulator takes weeks. "
        "Architects therefore need a ten-times-shorter, confidentiality-preserving synthetic trace that still reproduces exact cache behavior."
    ),
    10: (
        "Third, in Part III on out-of-order CPUs, even sampled five-hundred-million-instruction slices still take five hours per design configuration. "
        "Over eighty percent of each slice merely repeats already-warm steady-state inner loops that no longer change hardware state. "
        "Yet naively cutting short disconnected snippets wipes out warm multi-megabyte caches and introduces over twenty-six percent performance error."
    ),
    11: (
        "My dissertation resolves all three bottlenecks through one unified thesis, tailoring locality to each hardware paradigm's physical unit of data movement. "
        "In Part I, Chapter 3, GPUsim jumps deterministically across eighty percent idle GPU stalls and models coupled thirty-two-byte cache sectors in constant time. "
        "In Part II, Chapter 4, Tab-RD replaces fragile decimal addresses inside a generative transformer with symbolic sixty-four-byte stack Reuse Distance."
    ),
    12: (
        "Finally, in Part III, Chapter 5, VitaBeta uses sixty-four-byte Reuse Distance to separate overlapping CPU stalls and retain only ordered phase-transition windows. "
        "Together, these three tools deliver nine-times to over twenty-times speedups with single-digit error across seven hundred seventy workloads. "
        "Notice the blue button at the bottom right, which links to our full mathematical archive in the Appendix whenever needed."
    ),

    # =========================================================================
    # SECTION 2A: PART I · CH. 3 GPUsim PRIMERS & ENGINE (Pages 13..43)
    # =========================================================================
    13: (
        "Let us begin with Part I, Chapter 3, GPUsim, submitted to ISCA. "
        "Here we accelerate pre-RTL GPU core timing and sectored cache exploration across NVIDIA Ampere and Blackwell architectures."
    ),
    14: (
        "Why do GPU architects urgently need faster pre-RTL simulation today? "
        "Before writing hardware circuits for a new AI accelerator, architects must sweep core counts, cache capacities, and memory bandwidth across hundreds of kernels. "
        "Cycle-by-cycle GPU simulators crawl at twenty-six to fifty-four thousand instructions per second, while exact Reuse Distance search trees add another ten-times slowdown."
    ),
    15: (
        "To understand how GPUsim breaks both barriers without losing accuracy, let us first build a clear picture of how an NVIDIA GPU executes a program. "
        "Instead of running one heavy thread, a GPU groups thirty-two parallel threads into a lockstep squad called a Warp. "
        "Under Single-Instruction, Multiple-Threads execution, called SIMT, all thirty-two threads in a warp march through the exact same instruction together."
    ),
    16: (
        "Several warps are grouped into a Thread Block, also called a CTA, and assigned to a physical GPU core called a Streaming Multiprocessor, or SM. "
        "An RTX 3090 Ti Ampere chip packs eighty-four SMs, while an RTX 5090 Blackwell chip scales to one hundred seventy SMs. "
        "All SMs connect through an on-chip crossbar network of thirty-two-byte links to a shared L2 cache and off-chip GDDR memory."
    ),
    17: (
        "Now look closely at how a GPU cache stores data, because it differs fundamentally from a standard CPU cache. "
        "If a GPU always fetched whole one-hundred-twenty-eight-byte lines on scattered reads, seventy-five percent of the memory bus would carry unused bytes. "
        "Conversely, shrinking the entire cache line to thirty-two bytes would quadruple the on-chip address-tag storage hardware."
    ),
    18: (
        "Modern NVIDIA GPUs get the best of both worlds using a Sectored Cache, shown on the right. "
        "Let us check the byte arithmetic step by step. "
        "One float is four bytes, eight threads read thirty-two bytes to form one Sector, and all thirty-two threads read one hundred twenty-eight bytes to form one Cache Line. "
        "Hardware stores one shared one-hundred-twenty-eight-byte address tag paired with four independent thirty-two-byte sector valid bits."
    ),
    19: (
        "Let us trace what happens when all thirty-two threads in a warp issue a memory load at the same instant, a hardware step called Warp Coalescing. "
        "In Case 1, when thread tid reads aligned array element A of tid, thirty-two threads times four bytes spans bytes zero through one hundred twenty-seven. "
        "That touches exactly one address tag and activates all four thirty-two-byte sectors, achieving one hundred percent useful byte transfer."
    ),
    20: (
        "Now watch Case 2, when the code shifts by eight floats to A of tid plus eight. "
        "Eight floats times four bytes shifts the warp forward by thirty-two bytes, spanning bytes thirty-two through one hundred fifty-nine across two neighboring address tags. "
        "Because the cache is sectored, hardware fetches only three sectors from Line 0 and one sector from Line 1, transferring zero wasted bytes."
    ),
    21: (
        "Finally, look at Case 3, where threads stride by thirty-two floats so each thread lands one hundred twenty-eight bytes apart. "
        "Now the warp touches thirty-two separate one-hundred-twenty-eight-byte address tags and fetches thirty-two sectors, even though each thread uses only four bytes out of thirty-two. "
        "As we will see shortly, occupying thirty-two address tags at once rapidly evicts other lines from the cache."
    ),
    22: (
        "Next, let us look inside one GPU core, or SM, to see how instructions actually issue. "
        "Hardware partitions each SM into four symmetric in-order sub-cores called SMSPs, and keeps every active warp's registers live inside a massive on-chip register bank. "
        "Because registers never need to be saved to memory, when one warp stalls on DRAM, the sub-core switches to another ready warp in zero clock cycles."
    ),
    23: (
        "How does an in-order GPU sub-core know when a stalled warp is ready to resume without complex out-of-order CPU hardware? "
        "For fixed-latency math instructions, the NVIDIA compiler encodes an explicit stall-cycle count right inside each binary instruction word. "
        "For variable-latency memory loads, hardware maintains six per-warp Scoreboards, simple checklists that count how many thirty-two-byte sectors are still in flight."
    ),
    24: (
        "At this point, a natural question arises. "
        "If steady loops repeat on CPUs, why cannot we simply drop repetitive warps or loop iterations on GPUs? "
        "As this comparison shows, forty-eight warps on an SM synchronize at thread-block barriers called BAR.SYNC and merge misses inside a shared L1 cache. "
        "Dropping any warp would deadlock the barrier and corrupt shared cache state, so on GPUs we must accelerate the simulation engine itself."
    ),
    25: (
        "Two physical properties of modern GPUs unlock GPUsim. "
        "First, once every resident warp on an SM is waiting on long GDDR memory loads, zero instructions can issue for hundreds of clocks, letting us jump straight to the next wakeup timestamp. "
        "Second, coupling each one-hundred-twenty-eight-byte tag with its four thirty-two-byte sectors lets us predict cache miss curves analytically in constant time."
    ),
    26: (
        "Let us quantify that first bottleneck using KIPS, which stands for thousand simulated instructions per second. "
        "State-of-the-art cycle-stepped GPU simulators like Accel-Sim and MICRO 2025 crawl at twenty-six to fifty-four KIPS. "
        "Profiling across our workloads reveals why. "
        "GPU cores sit completely stalled on memory for nearly eighty percent of all cycles, yet cycle-stepped tools still poll seventy-six queues per SM on every empty clock."
    ),
    27: (
        "Let us compare the SM timing architecture before and after our redesign. "
        "On the left, legacy cycle-driven simulators mimic physical hardware wires by shifting instruction slots and bitmask queues by one step on every single clock tick. "
        "Even when all forty-eight warps are asleep waiting four hundred cycles for DRAM, the host CPU executes thousands of empty loop iterations."
    ),
    28: (
        "On the right, GPUsim replaces per-cycle queue shifting with an exact Next-Event timestamp engine. "
        "Using the compiler's static stall count and six scoreboard readiness timestamps per warp, a warp's exact wakeup time is simply the maximum timestamp across its required scoreboards. "
        "Whenever all warps on an SM are waiting on memory, GPUsim advances the SM clock in one arithmetic jump."
    ),
    29: (
        "However, jumping clocks across eighty-four or one hundred seventy parallel SMs introduces a classic shared-cache causality hazard. "
        "Suppose SM 0 is at cycle two hundred and wants to jump straight to cycle six hundred, while SM 1 is at cycle two hundred ten. "
        "If SM 1 requests the same thirty-two-byte sector in shared L2 at cycle two hundred ten, jumping SM 0 early would miss their shared miss merge."
    ),
    30: (
        "How do we guarantee zero causality violations across SMs? "
        "We exploit physical hardware latency. "
        "No L2 cache response can ever return to an SM faster than the minimum L2 hit latency, namely two hundred ten cycles on Ampere and one hundred sixty cycles on Blackwell. "
        "That physical floor gives every SM a mathematically safe lookahead window within which no external SM event can alter its local state."
    ),
    31: (
        "When all SMs are stalled beyond that L2 hit horizon, a global min-heap pops in-flight DRAM sector fills in exact timestamp order and decrements each waiting warp's pending sector counter. "
        "When we validate our next-event engine against a cycle-stepped reference across identical hardware parameters, cycle drift is literally zero percent, while multi-SM synchronization adds under two percent overhead."
    ),
    32: (
        "Let us make this concrete by tracing one real five-hundred-fourteen-cycle Tensor Core matrix-multiply tile step by step. "
        "During cycles zero through four, four warps issue asynchronous global-to-shared memory copies to load matrix tiles from GDDR6X memory. "
        "At cycle four, all warps hit a short six-cycle pipeline wait, and GPUsim jumps straight from cycle four to cycle ten in one step."
    ),
    33: (
        "At cycle ten, every warp hits DEPBAR, an instruction barrier that waits until pending asynchronous copy sectors finish arriving in shared memory. "
        "Cycle-stepped simulators would tick four hundred fifty-seven empty GDDR6X stall cycles one by one. "
        "Instead, GPUsim leaps cleanly to the safe L2 horizon at cycle two hundred twenty and then jumps straight to the sector fill at cycle four hundred sixty-seven."
    ),
    34: (
        "At cycle four hundred sixty-seven, the pending sector counter hits zero, waking the warps to issue Tensor Core matrix math and finish at cycle five hundred fourteen. "
        "In total, twelve active issue clocks plus eight event jumps, just twenty simulation steps, reproduce all five hundred fourteen cycle-stepped clocks with zero cycle error, eliminating nearly ninety-eight percent of queue updates."
    ),
    35: (
        "With core timing clear, let us examine how GPU caches actually manage tags, sectors, and asynchronous copies. "
        "As shown at the top, evicting one one-hundred-twenty-eight-byte tag invalidates up to four resident thirty-two-byte sectors together, whereas a sector miss under a resident tag refills only thirty-two bytes. "
        "Below, each warp tracks asynchronous copies in a completion-time queue so DEPBAR wakes at the exact moment the required batch finishes."
    ),
    36: (
        "Why did prior GPU simulators still suffer forty to eighty percent cache miss errors even when ticking every cycle? "
        "Let us unpack seven concrete hardware mechanisms, starting on the left with Miss Status Holding Registers, or MSHRs, the checklists that merge concurrent cache misses. "
        "Tracking misses only at one-hundred-twenty-eight-byte line granularity falsely merges requests to different thirty-two-byte sectors into hits."
    ),
    37: (
        "On the right, GPUsim models four-bit sector masks inside every MSHR entry, matching real Ampere and Blackwell silicon. "
        "When Warp 0 misses on Sector 0, only bit zero is requested from L2. "
        "If Warp 1 arrives ten cycles later asking for Sector 2 of that same line, bit two is zero, so hardware issues a separate thirty-two-byte sector request while coalescing duplicate requests to Sector 0."
    ),
    38: (
        "Second, look at how compilers mark once-only streaming loads in L1 using the dot-EF cache hint on the left. "
        "Naively bypassing L1 altogether destroys immediate intra-tile reuse across warps in the same thread block. "
        "In GPUsim, streaming loads allocate at the eviction-candidate slot so sibling warps reuse the data immediately without evicting hot inner-loop tiles."
    ),
    39: (
        "Now look at the right half of Pitfall 2, covering global memory writes. "
        "When a warp issues a write-through global store STG, it updates only already-resident thirty-two-byte sectors inside its own SM's L1 cache while forwarding the write to shared L2. "
        "Modeling this exact write-no-allocate residency prevents false L1 write pollution across warps."
    ),
    40: (
        "Third, look at what happens at the shared L2 cache on the left when a GPU kernel writes output results back to memory. "
        "A conventional CPU cache triggers a Read-For-Ownership, or RFO, wasting DRAM read bandwidth to fetch ninety-six old bytes just to overwrite one sector! "
        "Instead, NVIDIA GPUs implement L2 Write-Validate, marking any overwritten full thirty-two-byte sector valid and dirty on-chip with zero DRAM reads, while sub-sector writes still read-merge."
    ),
    41: (
        "On the right half of Pitfall 3, before writes even reach L2 slices, hardware passes them through an eight-cycle, thirty-two-entry Store Coalescer buffer. "
        "When neighboring threads emit partial four-byte writes to the same thirty-two-byte sector across consecutive cycles, this buffer combines them into one clean sector write. "
        "Modeling that buffer prevents back-to-back warp stores from generating false self-hits or duplicate L2 sector traffic."
    ),
    42: (
        "Fourth, consider register spilling on the left, when a complex kernel runs out of registers and spills variables to local memory. "
        "Instead of placing each thread's variables far apart across thirty-two cache lines, the compiler interleaves addresses as Base plus one hundred twenty-eight k plus four t. "
        "Multiplying thread ID t by four packs all thirty-two threads into thirty-two times four equals one hundred twenty-eight contiguous bytes, coalescing into one fast L1 line!"
    ),
    43: (
        "Rounding out Pitfall 4 on the right, NVIDIA Blackwell introduces the Tensor Memory Accelerator, or TMA. "
        "TMA is a dedicated hardware copy engine that transfers multi-kilobyte tensor tiles directly from global memory into shared memory without occupying warp registers. "
        "GPUsim models TMA's asynchronous barrier byte counters so warps wake at the exact cycle the tile transfer completes."
    ),
}
