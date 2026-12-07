#!/usr/bin/env python3
"""
Conversational Mentor-Style Defense Transcript Slice 3 of 3: PDF Pages 84..113
  - Section 4: Part III · Ch. 5 VitaBeta Intra-Region CPU Trace Pruning (Pages 84..109, Slides 83..108)
  - Section 5: Unified Dissertation Synthesis, Publications & References (Pages 110..113, Slides 109..112)

Calibrated for 1.3x delivery (~40 minutes across all 113 formal pages) under the
Applied Chemistry Chairperson first-pass comprehension standard.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "overhaul_figs"))
from manifest import SLIDE_MANIFEST, FORMAL_MAX_SLIDE_NUM  # noqa: E402
from script_slice_01_44 import _clean_hdr  # noqa: E402


HEADERS_69_102: dict[int, tuple[str, str]] = {
    sp.page: (
        sp.part_label,
        f"Slide {sp.slide_num} / {FORMAL_MAX_SLIDE_NUM}: {_clean_hdr(sp.title)}",
    )
    for sp in SLIDE_MANIFEST
    if 84 <= sp.page <= 113
}

SCRIPTS_69_102: dict[int, str] = {
    # =========================================================================
    # SECTION 4: PART III · CH. 5 VitaBeta (Pages 84..109)
    # =========================================================================
    84: (
        "Let us now turn to Part III, Chapter 5, VitaBeta, submitted to ACM TACO. "
        "Here we accelerate cycle-accurate out-of-order CPU and hardware prefetcher simulation without modifying the simulator or retraining per design."
    ),
    85: (
        "Before diving in, let us connect Part III directly back to Part I. "
        "In Part I, forty-eight GPU warps shared an L1 cache and synchronized at BAR.SYNC barriers, so dropping any warp would deadlock the SM. "
        "On a CPU core with private L1 and L2 caches and no lockstep warp barriers, once hardware is warm, steady loop iterations can be skipped safely!"
    ),
    86: (
        "Why is intra-slice loop pruning still needed if architects already use SimPoint and LoopPoint? "
        "Look at the right panel, where SimPoint and LoopPoint select representative five-hundred-million-instruction slices out of hundred-billion-instruction programs. "
        "Yet simulating just one five-hundred-million-instruction slice through an out-of-order core with DDR5 memory still takes five hours, totaling over two thousand five hundred CPU-hours across a benchmark campaign!"
    ),
    87: (
        "To see where those five hours go, look at a real five-hundred-million-instruction SimPoint slice of the GCC compiler, 602.gcc. "
        "Across both the data cache on the left and the instruction cache on the right, over eighty percent of dynamic instructions sit on flat, repetitive steady-state inner loops. "
        "Fewer than twenty percent of instructions span the sharp phase transitions where cache miss rates actually change."
    ),
    88: (
        "Why do those eighty percent steady-state loop iterations add virtually zero new architectural information? "
        "Compare Iteration 10 and Iteration 1,000 of a warm inner loop on the left across three key hardware structures. "
        "Cache line tags stay resident, the TLB, a fast lookup cache translating virtual to physical memory page numbers, hits every time, and the Hardware Prefetcher stays locked onto repeating memory strides like plus sixty-four bytes!"
    ),
    89: (
        "Now contrast that with the brief twenty percent phase transitions on the right, when execution jumps to a new data array, graph frontier, or code function. "
        "Suddenly, fresh sixty-four-byte blocks evict old cache ways, unseen four-kilobyte pages miss in the TLB and trigger eighty-cycle page-table walks, and old prefetcher strides reset and retrain. "
        "Those brief transitions govern almost all microarchitectural state refills!"
    ),
    90: (
        "Can we prune those redundant steady loops using simple heuristics? "
        "Look at Naive Pitfall 1 on the left, dropping individual redundant load instructions. "
        "Because isolated loads make up under eight percent of instructions, over ninety-two percent of arithmetic, branch, and index instructions still clock the eight-wide CPU pipeline. "
        "That hits an Amdahl speedup ceiling below one-point-zero-eight times while breaking register dependencies."
    ),
    91: (
        "What about Naive Pitfall 2 on the right, applying Re-SimPoint to cut thirty-two disconnected one-million-instruction snippets at ten-times compression? "
        "Let us check the cache capacity math. "
        "A two-megabyte Last-Level Cache holds thirty-two thousand seven hundred sixty-eight sixty-four-byte lines, yet one million instructions touch fewer than four thousand lines! "
        "Resetting state thirty-two times leaves eighty-eight percent of the LLC cold, causing twenty-six-point-four percent IPC error."
    ),
    92: (
        "VitaBeta solves both pitfalls simultaneously through one clean physical insight, shown at the top. "
        "Instead of dropping isolated instructions or cutting cold snippets, we retain contiguous phase-transition windows in exact chronological program order. "
        "Between those windows, VitaBeta skips tens of millions of steady-loop instructions in zero simulator cycles."
    ),
    93: (
        "Watch what happens at the boundary between Window W1 and Window W2 at the bottom! "
        "Steady loop iterations 11 through 990 would have left the exact same warm working set in the two-megabyte LLC, active TLB entries, and locked prefetcher strides as the end of Window W1. "
        "Consequently, Window W1 flows directly into Window W2 with zero cold resets and zero edits to ChampSim or gem5!"
    ),
    94: (
        "Here is VitaBeta's four-stage offline pipeline. "
        "Stage 1 runs one fast profiling pass with prefetchers turned off to extract twelve locality features and windowed retirement rates. "
        "Stage 2 separates per-instruction stalls via either a frozen neural model or a zero-GPU CPU solver. "
        "Stage 3 detects phase cliffs via trend-aware AR1-PELT, and Stage 4 bisects window widths to emit a portable pruned trace."
    ),
    95: (
        "Before looking at Stage 1 and Stage 2, let us understand a crucial CPU hardware puzzle. "
        "Why cannot a profiler directly read each instruction's true stall cost? "
        "An out-of-order CPU executes ready instructions early out of order, yet for exact crash and branch recovery, every instruction must exit through a strict first-in, first-out waiting room called the Reorder Buffer, or ROB."
    ),
    96: (
        "Follow the concrete three-instruction integer timeline on the right! "
        "Instruction 1 misses in off-chip DRAM and stalls at the ROB exit door for two hundred cycles. "
        "Behind it, Instruction 2 and Instruction 3 hit in L1 cache in just four cycles, yet sit trapped inside the ROB until cycle two hundred. "
        "At cycle two hundred, all three graduate together in one burst, hiding which instruction actually stalled!"
    ),
    97: (
        "How does Stage 1 separate that shared burst back into true hits and misses? "
        "Once again, Mattson's sixty-four-byte stack Reuse Distance gives us the exact physical key! "
        "Pairing the burst rate with sixty-four-byte stack RD immediately shows that Instruction 1 has cold RD infinity, whereas Instructions 2 and 3 have tiny stack depths two and three, without hardcoding any cache-size thresholds."
    ),
    98: (
        "In Stage 2 on the right, VitaBeta offers two interchangeable stall-recovery modes to match any user's hardware budget. "
        "Mode 2a uses a frozen pre-trained ImputeFormer transformer that requires zero target retraining and runs in half an hour on one GPU. "
        "Mode 2b uses an exact linear-time CPU One-Dimensional Total-Variation solver that needs zero GPUs and zero neural weights, achieving two-point-seven-eight percent IPC error at four-times pruning!"
    ),
    99: (
        "Once per-instruction stalls are recovered, Stage 3 must locate true working-set cliffs without wasting budget on gradual cache warmup. "
        "Look at the red failure on the left, where throughput rises along a smooth ramp as a two-megabyte LLC warms up. "
        "Standard constant-mean PELT fits horizontal steps, chopping that smooth warmup slope into false staircase cuts!"
    ),
    100: (
        "On the right, our trend-aware AR1-PELT detector fits a local linear slope plus lag-one autocorrelation on each segment using five running prefix sums in exact O-of-L linear time. "
        "The linear trend absorbs the entire smooth cache warmup ramp as one single segment with zero false cuts, firing exclusively at the true working-set cliff!"
    ),
    101: (
        "In Stage 4 on the left, each detected cliff b receives a symmetric window whose half-width scales with its stall-jump magnitude, subject to a two-hundred-fifty-six-instruction minimum floor so pipelines warm cleanly. "
        "Because total kept trace length grows smoothly with a single scale factor lambda, binary search matches any target compression ratio within two percent in under thirty steps."
    ),
    102: (
        "Let us check the concrete integer arithmetic on a one-million-instruction slice pruned four times to two hundred fifty thousand instructions on the right. "
        "First, a cliff near instruction twenty thousand clamps cleanly at zero to retain seventy thousand prefix instructions. "
        "Second, two nearby windows at one hundred eighty thousand and two hundred forty thousand merge without duplicate records into one hundred thirty thousand instructions. "
        "Adding fifty thousand at Cliff 4 yields an exact union of two hundred fifty thousand instructions!"
    ),
    103: (
        "We compress Part III's evaluation into three focused topics, starting on the left with our single-core setup and break-even cost. "
        "We model an eight-wide out-of-order core with a five-hundred-twelve-entry ROB, two-megabyte LLC, and cycle-accurate DDR5 Ramulator 2 across one hundred twenty-six SimPoint slices. "
        "Including one-time profiling, VitaBeta breaks even at just two hardware configurations in Neural mode, and on the very first run in CPU-Only mode!"
    ),
    104: (
        "Look at single-core speed and accuracy across all five hundred four ChampSim runs on the right. "
        "VitaBeta reaches one-point-nine-five-times, three-point-nine-times, and nine-point-two-three-times wall-clock speedups at two-times, four-times, and ten-times pruning. "
        "All-config IPC error stays tightly bounded at three-point-five, four-point-three, and five-point-five percent, cutting cold Re-SimPoint's twenty-six-point-four percent error by nearly five times!"
    ),
    105: (
        "Second, does a single trace profiled with prefetchers off generalize to unseen hardware prefetchers and cache sizes without re-pruning? "
        "On the left, replaying that one pruned trace preserves the exact prefetcher speedup ranking SPP above Bingo above BERTI, with Kendall rank correlation tau equal to one-point-zero-zero and under one-point-five percent error. "
        "On the right, sweeping seven unseen L1D and L2 sizes tracks ground-truth miss curves within five percent."
    ),
    106: (
        "Before showing our third evaluation on multi-core Linux servers, notice an important system distinction at the top. "
        "Offline single-core ChampSim traces store pre-computed sixty-four-byte instruction records that concatenate directly. "
        "In contrast, four-core full-system gem5 executes a live compiled binary on Ubuntu Linux, where naively jumping instruction pointers over loops would corrupt live CPU registers, OS page tables, and multi-core cache state!"
    ),
    107: (
        "How do we bridge VitaBeta cleanly into live multi-core full-system gem5? "
        "As shown in Panel c at the bottom, we convert VitaBeta's selected windows into synchronized per-thread Program Counter and instruction-count markers. "
        "gem5 fast-forwards functionally across skipped loops so registers and OS page tables stay valid, warms caches briefly, and then measures four-core Skylake timing with MESI, the multi-core cache invalidation protocol!"
    ),
    108: (
        "Here is our third evaluation, showing four-core full-system gem5 on the left and total cluster campaign cost on the right. "
        "Combining LoopPoint with four-times VitaBeta achieves up to twenty-three-point-nine-times end-to-end speedup, with an eleven-times geometric mean across NAS Parallel Benchmarks at nine-point-six percent weighted IPC error. "
        "Across a five-hundred-four-run design sweep including all setup time, cluster compute drops four-times from seventy-nine hours down to nineteen hours!"
    ),
    109: (
        "Finally, let us state VitaBeta's scope boundaries transparently. "
        "Uniform software-tiled loops without phase cliffs fall back to a warm prefix, and changing core width or ROB size requires re-running the single profiling pass. "
        "Intensive cross-core MESI invalidations in kernels like LU also raise shared-cache variance, while Panel d reminds us why GPU warps required Part I's next-event engine."
    ),

    # =========================================================================
    # SECTION 5: UNIFIED SYNTHESIS & CLOSING (Pages 110..113)
    # =========================================================================
    110: (
        "Let us step back and synthesize all three chapters of this dissertation. "
        "Rather than forcing one rigid heuristic onto every processor, our unifying principle adapts Mattson's locality invariant to each architecture's physical atom of data movement. "
        "Specifically, we model coupled one-hundred-twenty-eight-byte tags and four thirty-two-byte sectors on GPUs, sixty-four-byte symbolic stack depths for confidential memory traces, and Reuse-Distance stall separation for warm CPU windows."
    ),
    111: (
        "Look at the quantitative synthesis across all seven hundred seventy evaluated workloads on the right. "
        "Together, GPUsim, Tab-RD, and VitaBeta deliver twenty-one-times GPU simulation speedup, ten-times confidential memory trace compression, and nine-to-twenty-four-times out-of-order CPU speedups. "
        "All three maintain single-digit hardware error and break even within just one to two design runs."
    ),
    112: (
        "That concludes my presentation. "
        "This research produced four peer-reviewed publications, including the ACM MEMSYS Best Paper Award, plus two first-author manuscripts under review at ISCA and ACM TACO. "
        "I am deeply grateful to Professor Wei Zhang, Professor Jiang Xu, my labmates, and the committee, and I warmly welcome your questions."
    ),
    113: (
        "For reference during our discussion, Slide 112 lists the thirty foundational citations across locality theory, tabular synthesis, CPU sampling, and GPU simulation, followed immediately by our sixty-eight-page interactive Appendix."
    ),
}
