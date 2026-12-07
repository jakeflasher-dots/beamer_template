#!/usr/bin/env python3
"""
Conversational Mentor-Style Defense Transcript Slice 2 of 3: PDF Pages 44..83
  - Section 2B: Part I · Ch. 3 GPUsim Sectored Locality & 3 Lean Evaluations (Pages 44..58, Slides 43..57)
  - Section 3:  Part II · Ch. 4 Tab-RD Memory Workload Synthesis & 2 Lean Evaluations (Pages 59..83, Slides 58..82)

Calibrated for 1.3x delivery (~40 minutes across all 113 formal pages) under the
Applied Chemistry Chairperson first-pass comprehension standard.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "overhaul_figs"))
from manifest import SLIDE_MANIFEST, FORMAL_MAX_SLIDE_NUM  # noqa: E402
from script_slice_01_44 import _clean_hdr  # noqa: E402


HEADERS_45_68: dict[int, tuple[str, str]] = {
    sp.page: (
        sp.part_label,
        f"Slide {sp.slide_num} / {FORMAL_MAX_SLIDE_NUM}: {_clean_hdr(sp.title)}",
    )
    for sp in SLIDE_MANIFEST
    if 44 <= sp.page <= 83
}

SCRIPTS_45_68: dict[int, str] = {
    # =========================================================================
    # SECTION 2B: PART I · CH. 3 GPUsim SECTORED LOCALITY & EVAL (Pages 44..58)
    # =========================================================================
    44: (
        "Now suppose an architect wants to sweep thirty candidate L1 and L2 cache sizes before choosing a chip layout. "
        "Running thirty separate cache simulations is wasteful, yet exact Mattson Reuse Distance trees update an ordered search structure on every memory access, slowing GPUsim down by more than ten times. "
        "Meanwhile, classical flat Reuse Distance mispredicts sectored GPU caches by over forty percentage points."
    ),
    45: (
        "How can we compute cache miss-ratio curves in constant O-of-one time per access without maintaining a search tree? "
        "We build on Higher-Order Theory of Locality, or HOTL, starting with two simple quantities on the left. "
        "Reuse Time simply subtracts the previous timestamp when we touched a block from the current clock, requiring just one hash-table lookup."
    ),
    46: (
        "From Reuse Time, we define Footprint, written as fp of w, which measures the average number of distinct cache lines touched inside any sliding time window of length w. "
        "Think of Denning and Ding's insight geometrically on the right. "
        "If a sliding window of length w touches C distinct cache lines, then a cache of capacity C just barely holds that window, so the discrete slope of Footprint yields the cache miss ratio."
    ),
    47: (
        "Why does classical flat HOTL break down on an NVIDIA GPU cache? "
        "Look at the coupled hit condition on the left. "
        "A GPU sector hit requires both that the parent one-hundred-twenty-eight-byte tag survived eviction and that the specific thirty-two-byte sector was fetched. "
        "Flat line and flat sector models ignore that physical coupling completely."
    ),
    48: (
        "Second, look at intra-warp thread ordering on the right. "
        "Within a single warp instruction, thirty-two parallel threads can touch up to thirty-two distinct cache lines simultaneously. "
        "Any cache holding fewer tags than that intra-warp footprint suffers immediate self-eviction inside the very same warp instruction!"
    ),
    49: (
        "How does GPUsim capture both effects in constant O-of-one time? "
        "First, on the left, instead of ticking our locality clock once per thread or once per instruction, we advance a Coalesced Volume Clock by the exact number of unique one-hundred-twenty-eight-byte tags touched per warp bundle. "
        "Thus an aligned warp advances the clock by one tag, while a scattered warp advances it by thirty-two tags."
    ),
    50: (
        "Second, on the right, we attach a tiny five-integer software shadow record to each one-hundred-twenty-eight-byte tag in a flat hash table, storing one tag timestamp plus four sector timestamps. "
        "Taking the maximum of the tag reuse gap and the sector reuse gap feeds sixty-four logarithmic bins in O-of-one time with zero search trees! "
        "Crucially, those five integers exist purely in our software locality profiler, adding zero hardware overhead while sizing every candidate cache in one pass."
    ),
    51: (
        "Let us verify this with a concrete six-bundle walkthrough on a tiny two-tag sectored cache holding eight thirty-two-byte sectors. "
        "In Steps W0 through W2, warps touch Sector 0 and Sector 1 of Line 0, followed by Sector 0 of Line 1. "
        "Both tags fit comfortably inside our two-tag cache, with three valid sectors populated."
    ),
    52: (
        "Watch Step W3 carefully as a warp requests Sector 0 of a third line, Line 2. "
        "Even though only three out of eight thirty-two-byte sectors were occupied, our cache holds only two address tags. "
        "Allocating Line 2 therefore evicts Line 0's tag and wipes out both Sector 0 and Sector 1 together! "
        "Consequently, when Step W4 re-requests Line 0 Sector 1, the real GPU cache suffers a coupled tag-eviction miss."
    ),
    53: (
        "Now compare the three locality predictors on that exact Step W4 access on the right. "
        "Flat thirty-two-byte Reuse Distance sees only three distinct sectors touched, far below the eight-sector capacity, so it falsely predicts a cache hit! "
        "Flat one-hundred-twenty-eight-byte Reuse Distance over-counts twelve sectors, whereas GPUsim's coupled five-integer state predicts the exact miss."
    ),
    54: (
        "Across real Ampere RTX 3090 Ti and Blackwell RTX 5090 workloads, that coupled model matches exact sectored LRU miss-ratio curves within half a percentage point across all cache sizes from sixteen kilobytes to sixty-four megabytes. "
        "Notice the dashed orange knee on the curve. "
        "In a single simulation pass, GPUsim pinpoints the exact cache size where working-set misses flatten out."
    ),
    55: (
        "Let us keep our Part I evaluation concise across three slides, starting with hardware setup and workloads. "
        "We calibrate latency and bandwidth parameters strictly using forty isolated microbenchmarks on a real Ampere RTX 3090 Ti and a real Blackwell RTX 5090, never tuning on test applications. "
        "We then evaluate six hundred twenty-five blind workloads spanning scientific kernels, graph analytics, CUTLASS, and FlashInfer attention."
    ),
    56: (
        "Second, look at simulation speed on the left and why it happens on the right. "
        "GPUsim reaches five hundred fifty-three KIPS, delivering a twenty-one-point-three-times geometric-mean speedup over cycle-stepped baselines while using ten times less host memory. "
        "That speedup comes directly from deterministically jumping across roughly eighty percent stalled memory cycles, paying off on the very first run."
    ),
    57: (
        "Third, does jumping empty cycles sacrifice hardware accuracy? "
        "Validating directly against silicon Nsight Compute hardware counters across all six hundred twenty-five workloads, elapsed cycle rate error stays below ten percent on both Ampere and Blackwell, cutting prior simulator error in half. "
        "Meanwhile, online sectored MRC prediction stays within zero-point-four-four percentage points of exact LRU at twenty-four-times faster profiling speed."
    ),
    58: (
        "Finally, let us state Part I's scope boundaries clearly and bridge to Part II. "
        "GPUsim requires executing the target binary once via NVBit to capture dynamic warp traces, and models single-GPU user kernels rather than operating-system drivers. "
        "What if an external enterprise customer cannot share their proprietary binary or raw trace at all? That question brings us directly to Part II."
    ),

    # =========================================================================
    # SECTION 3: PART II · CH. 4 Tab-RD (Pages 59..83)
    # =========================================================================
    59: (
        "Welcome to Part II, Chapter 4, Tab-RD, which received the Best Paper Award at ACM MEMSYS. "
        "Here we ask how to synthesize a compact, confidentiality-preserving memory trace for cache and DRAM exploration when raw binaries cannot be shared."
    ),
    60: (
        "Consider a cloud provider or enterprise customer whose proprietary database or AI service runs behind strict corporate confidentiality rules. "
        "Sharing executable binaries or raw ten-million-request Intel Pin memory traces externally is forbidden, which also blocks binary-level tools like SimPoint. "
        "Even internally, replaying ten million memory requests across a hundred cache and DRAM configurations in gem5 takes weeks."
    ),
    61: (
        "Tab-RD resolves both barriers by training a compact generative model inside the customer boundary and exporting a ten-times-shorter, one-million-request synthetic proxy trace. "
        "Because the synthetic trace exposes zero proprietary program binaries and masks raw memory segments, architects outside can replay it directly inside unmodified gem5 to sweep caches and DRAM controllers."
    ),
    62: (
        "To see why prior synthetic trace generators struggle, look at the five coupled fields inside every memory request row on the top. "
        "Each row records the CPU Instruction Count gap IC, whether the operation is a Read or Write, the byte Address, and the transfer Size. "
        "The fifth field is the Program Counter PC, which is simply the instruction address identifying which load or store issued the request."
    ),
    63: (
        "Classical statistical synthesizers like STM and HRD model those fields using separate marginal histograms and Markov chains. "
        "Splitting fields apart severs critical hardware couplings. "
        "For example, separating Reads from Writes hides shared cache-line hits when a Read immediately follows a Write to the same sixty-four-byte block, distorting downstream DRAM queue traffic."
    ),
    64: (
        "Can modern generative AI learn the joint distribution across all fields instead? "
        "Continuous GANs and VAEs inject Gaussian noise that blurs discrete byte addresses across sixty-four-byte cache-line boundaries. "
        "Instead, we build upon REaLTabFormer, which encodes each tabular row as discrete base-ten digit tokens and trains a causal GPT-2 transformer across every column jointly."
    ),
    65: (
        "However, an architecture-grade synthetic memory trace must satisfy two strict physical requirements simultaneously, shown at the bottom. "
        "First, it must preserve multi-size spatial and temporal cache locality across all cache capacities from bytes to megabytes. "
        "Second, it must sustain realistic request arrival rates so gem5's MSHR queues and DDR3 bank queues experience authentic contention."
    ),
    66: (
        "Let us test what happens when we apply an off-the-shelf tabular GPT-2 model naively across two baseline variants. "
        "Our first baseline, Tab-IC, keeps all five columns, encoding large Instruction Count numbers as eight decimal digit tokens out of twenty-one tokens per row. "
        "Spending nearly forty percent of sequence length on instruction gaps dilutes transformer attention and under-stresses DRAM queues by twenty-three percent."
    ),
    67: (
        "To fix queue arrival spacing, our second baseline, Tab-Base, drops the noisy IC column and assigns one uniform clock step per request row. "
        "Look at the left panel, where sequence length drops from twenty-one to thirteen tokens and cuts training time by forty percent! "
        "Yet notice how fragile raw decimal address tokens are when even a single middle digit slips during generation."
    ),
    68: (
        "Look at the resulting L1 miss-rate failure on the right! "
        "Across small L1 caches on SPEC CPU2017, predicting raw byte addresses in Tab-Base blows up cache miss error to nearly one hundred fifty percent, destroying spatial and temporal locality! "
        "Let us diagnose the two exact mathematical reasons behind this failure."
    ),
    69: (
        "Root Cause 1, shown at the top, is a fundamental radix mismatch between base-ten decimal tokens and base-two binary cache hardware. "
        "Decimal place values step by ten, one hundred, and one thousand, whereas CPU cache lines step by powers of two at sixty-four, one hundred twenty-eight, and two hundred fifty-six bytes. "
        "Recall that dividing a byte address by sixty-four therefore cuts straight across decimal digits!"
    ),
    70: (
        "Watch the explicit byte arithmetic at the bottom! "
        "Suppose the true address is three thousand six hundred seventy-two, which divides by sixty-four to land in Cache Block 57. "
        "Now suppose GPT-2 slips by one single decimal digit, adding one hundred bytes to emit three thousand seven hundred seventy-two. "
        "Because one hundred bytes equals sixty-four bytes plus thirty-six bytes, that tiny slip jumps into Block 59 and turns a hit into a false miss!"
    ),
    71: (
        "Root Cause 2, shown at the top, is Cross-Entropy Loss Mismatch and Cold-Stream Dilution. "
        "Standard token cross-entropy penalizes a harmless four-byte offset inside the exact same sixty-four-byte cache line just as heavily as a true cache-line miss. "
        "At the same time, it wastes model capacity memorizing millions of non-repeating cold streaming digits!"
    ),
    72: (
        "Look at the resulting loss landscape at the bottom. "
        "Because cold streaming digits dominate the vocabulary, flat token-level cross-entropy drowns out sharp sixty-four-byte block reuses during autoregressive sampling. "
        "The takeaway is unmistakable. A generative model should never predict fragile surface address digits to represent cache locality!"
    ),
    73: (
        "That brings us directly to Tab-RD's core idea on the left. "
        "Notice what happens if the operating system relocates an entire array in memory. "
        "Every single decimal address digit flips completely, yet the sequence of sixty-four-byte block reuses stays one hundred percent identical! "
        "Mapping byte address a to floor of a divided by sixty-four isolates the exact cache-block identity."
    ),
    74: (
        "Second, on the right, we maintain an LRU recency stack of sixty-four-byte blocks and record the one-based stack depth RD of each access. "
        "When Block 57 is re-referenced after two distinct blocks, Block 33 and Block 58, its symbolic stack depth is simply the single integer RD equals three. "
        "Predicting RD equals three directly tells gem5 to hit every cache holding three or more lines and miss smaller caches."
    ),
    75: (
        "Let us trace a real nine-request segment step by step to see how Tab-RD encodes a trace row. "
        "In Requests 1 and 2 on the left, the CPU touches byte three thousand six hundred seventy-two in Block 57 and byte two thousand one hundred thirty-eight in Block 33. "
        "In Request 3, stepping forward forty bytes to three thousand seven hundred twelve crosses a sixty-four-byte boundary into Block 58, so all three record cold RD infinity."
    ),
    76: (
        "Now look at Request 4 in the center! "
        "The CPU reads byte three thousand six hundred eighty, which maps back to Block 57 sitting at Slot 3 of our recency stack. "
        "We record RD equals three, promote Block 57 to Slot 1, and train GPT-2 on the compact five-column tuple of Op, Address, Size, PC, and two-digit RD."
    ),
    77: (
        "Continuing through Requests 5 to 9 on the right, subsequent hits to Block 33, Block 58, and Block 57 cleanly emit stack depths two, four, and one. "
        "Notice how a complex sequence of four-digit byte addresses collapses into tiny two-digit integers that directly encode temporal locality across all cache sizes at once."
    ),
    78: (
        "Why do we cap our symbolic LRU stack at exactly sixty-four cache blocks? "
        "Let us check the byte arithmetic. "
        "Sixty-four blocks times sixty-four bytes per block equals four kilobytes, matching the exact size of one operating-system memory page. "
        "Empirically across SPEC CPU2017, RD up to sixty-four captures nearly ninety-five percent of all finite cache reuses using just two decimal digit tokens per row!"
    ),
    79: (
        "Now let us answer the essential causal question, because gem5 requires a concrete byte address rather than an abstract integer like RD equals three! "
        "How does Tab-RD reconstruct valid byte addresses during generation? "
        "On Path 1, which covers ninety-five percent of reuses where predicted RD is at most sixty-four, our Two-Way Stack Selector bypasses GPT-2's noisy address completely. "
        "Instead, it reads the exact cached block sitting at Slot RD on the stack, emitting byte three thousand six hundred seventy-two!"
    ),
    80: (
        "What about the remaining five percent tail on Path 0, when GPT-2 predicts cold infinity or depth above sixty-four? "
        "There, the selector accepts GPT-2's generated byte address to introduce fresh working-set blocks into Slot 1 of the stack. "
        "Finally, applying a secret keyed permutation across four-kilobyte pages, each holding sixty-four aligned cache blocks, masks raw customer addresses while leaving every block's Reuse Distance completely unchanged!"
    ),
    81: (
        "We evaluate Part II concisely in two slides, starting with our experimental setup across twelve SPEC CPU2017 workloads. "
        "For each workload, Tab-RD compresses a ten-million-request Intel Pin trace by ten times into a one-million-request synthetic trace. "
        "We replay every baseline and synthetic trace inside unmodified gem5 across eight L1 cache sizes, a two-hundred-fifty-six-kilobyte L2 cache, and DDR3 main memory."
    ),
    82: (
        "Here are the core accuracy results across both cache miss curves and end-to-end memory latency. "
        "Across small L1 caches on the left, Tab-RD slashes miss-ratio error by over six times compared to statistical HRD and eliminates Tab-Base's radix error, winning nine out of twelve workloads. "
        "On the right, four-kilobyte L2 miss error drops below five percent and DDR3 read latency matches ground truth within one-point-four microseconds."
    ),
    83: (
        "Finally, where are Tab-RD's boundaries, and how do they motivate Part III? "
        "Capping the stack at four kilobytes leaves multi-megabyte plateaus to Path 0 digits, synthetic digits break linear stride prefetchers on unseen sweeps, and uniform spacing biases compute loops. "
        "When architects do have real CPU instruction traces and must evaluate two-megabyte caches, hardware prefetchers, and out-of-order cores, we need Part III, VitaBeta!"
    ),
}
