#!/usr/bin/env python3
"""
Canonical 113-Page Formal Main-Deck Manifest (`Pages 1..113`: Cover + Slides `1..112`)
and 68-Page Structured Appendix (`Pages 114..181`: Cover + 2-Page Index + `S-01..S-04` + `A-01..A-28` + `M-01..M-33`).

Every progressive build uses `Focus + Dim + Hide` page cloning:
  - Unspoken future panels: 100% hidden
  - Previously spoken panels: softly dimmed for spatial continuity
  - Active spoken panel: 100% full contrast + accent focus frame
"""

from __future__ import annotations

from dataclasses import dataclass

FORMAL_TOTAL_PAGES = 113          # Cover (Page 1) + Slides 1..112 (Pages 2..113)
FORMAL_MAX_SLIDE_NUM = 112        # Denominator shown on formal slides: X / 112
APPENDIX_TOTAL_PAGES = 68         # Cover (1) + Index (2) + S-01..04 (4) + A-01..28 (28) + M-01..33 (33)
UNIFIED_TOTAL_PAGES = FORMAL_TOTAL_PAGES + APPENDIX_TOTAL_PAGES  # 181 pages


@dataclass(frozen=True)
class SlideSpec:
    page: int                 # 1..113
    slide_num: int            # 0 for Cover, 1..112 for numbered frames
    section_tag: str          # Beamer \SetSectionTag
    part_label: str           # Canonical transcript part label
    kind: str                 # "cover" | "sec_cover" | "fig" | "thankyou" | "refs"
    title: str                # Exact Beamer frame title (or cover title)
    fig_stem: str             # PDF stem under figures/main/ (or absolute/relative path)
    pill_color: str           # "hkustnavy" | "micsteal" | "micshl" | "micscrimson" | "micsblue"
    pill_label: str           # Short left pill in bottom strip
    strip_tex: str            # Concise bottom strip LaTeX (plain-English gloss + optional \AppJumpBtn)
    app_links: tuple[tuple[str, str], ...] = ()  # ((target_id, button_label), ...)
    sec_subtitle_tex: str = ""  # Only for kind == "sec_cover"


SLIDE_MANIFEST: tuple[SlideSpec, ...] = (
    # =========================================================================
    # SECTION 1: OPENING & UNIFIED LOCALITY PRIMER (Pages 1..12, Slides 0..11)
    # =========================================================================
    SlideSpec(
        1, 0, "OVERVIEW", "Opening & Overview", "cover",
        "Slide 0 (Cover): Locality-Driven Workload Synthesis and Trace Acceleration for Accurate and Fast Architectural Simulation",
        "", "hkustnavy", "", ""
    ),
    SlideSpec(
        2, 1, "OVERVIEW", "Opening & Overview", "fig",
        "Why Chip Design Needs Simulation (1/2): Testing Unbuilt Silicon",
        "fig_ov_01_speedwall_step1", "hkustnavy", "Pre-Silicon DSE",
        r"Before fabricating \$50M+ silicon (\textbf{Pre-RTL}), architects must test hundreds of unbuilt cache and queue designs in software."
    ),
    SlideSpec(
        3, 2, "OVERVIEW", "Opening & Overview", "fig",
        "Why Chip Design Needs Simulation (2/2): The $10^5\\times$ Speed Wall",
        "fig_ov_01_speedwall", "micscrimson", "Speed Wall",
        r"Ticking every wire on every clock runs \hl{$10^5\text{--}10^6\times$ slower} than real chips---turning seconds of execution into weeks."
    ),
    SlideSpec(
        4, 3, "OVERVIEW", "Opening & Overview", "fig",
        "Foundation Primer --- Caches (1/2): Fast Workbench vs.\\ Distant Warehouse",
        "fig_ov_02_cache_lines_step1", "hkustnavy", "Memory Gap",
        r"On-chip \textbf{SRAM Cache} responds in $\sim 4$ cycles (fast workbench), whereas off-chip \textbf{DRAM} takes $200\text{--}500$ cycles (warehouse)."
    ),
    SlideSpec(
        5, 4, "OVERVIEW", "Opening & Overview", "fig",
        "Foundation Primer --- Caches (2/2): Fixed-Size Cache Lines (64B / 128B)",
        "fig_ov_02_cache_lines", "micsteal", "Cache Lines",
        r"Hardware never fetches 4 bytes alone; it moves contiguous boxes called \textbf{Cache Lines} (\hl{64B on CPUs}, \hl{128B on GPUs})."
    ),
    SlideSpec(
        6, 5, "OVERVIEW", "Opening & Overview", "fig",
        "Foundation Primer --- Reuse Distance (1/2): Counting Distinct Lines",
        "fig_ov_03_reuse_distance_step1", "hkustnavy", "Reuse Distance",
        r"\textbf{Reuse Distance ($\mathrm{RD}$)} counts \emph{distinct} cache lines touched since the last access ($\mathrm{A}\to\mathrm{B}\to\mathrm{C}\to\mathrm{A} \implies \mathrm{RD}=2$)."
    ),
    SlideSpec(
        7, 6, "OVERVIEW", "Opening & Overview", "fig",
        "Foundation Primer --- Reuse Distance (2/2): Sizing All Caches in One Pass",
        "fig_ov_03_reuse_distance", "micsteal", "Stack Inclusion",
        r"Mattson's stack property (\hl{$\text{Hit} \iff \mathrm{RD} < C$}) predicts miss-ratio curves (\textbf{MRC}) across \emph{every} cache size $C$ in one pass."
    ),
    SlideSpec(
        8, 7, "OVERVIEW", "Opening & Overview", "fig",
        "Three Simulation Bottlenecks (1/3): Idle GPU Stalls \\& Sectored Caches",
        "fig_ov_04_bottlenecks_step1", "micshl", "Part I Bottleneck",
        r"\textbf{Part I (GPUs):} GPU cores sit completely stalled \hl{$\sim 80\%$ of cycles} on memory while splitting 128B lines into four 32B sectors."
    ),
    SlideSpec(
        9, 8, "OVERVIEW", "Opening & Overview", "fig",
        "Three Simulation Bottlenecks (2/3): Confidential Traces \\& Slow Sweeps",
        "fig_ov_04_bottlenecks_step2", "hkustnavy", "Part II Bottleneck",
        r"\textbf{Part II (Memory):} Strict corporate confidentiality blocks sharing raw traces or binaries, while \texttt{gem5} cache sweeps take weeks."
    ),
    SlideSpec(
        10, 9, "OVERVIEW", "Opening & Overview", "fig",
        "Three Simulation Bottlenecks (3/3): Repetitive Steady-State CPU Loops",
        "fig_ov_04_bottlenecks", "micsteal", "Part III Bottleneck",
        r"\textbf{Part III (CPUs):} Over \hl{$80\%$ of sampled CPU slices} repeat already-warm loops, yet naive cuts wipe warm cache state."
    ),
    SlideSpec(
        11, 10, "OVERVIEW", "Opening & Overview", "fig",
        "One Locality Principle, Three Tailored Forms (1/2): GPU \\& Memory",
        "fig_ov_05_trilogy_map_step1", "hkustnavy", "Parts I & II",
        r"\textbf{Part I (\texttt{GPUsim}):} Skips idle stalls + couples 32B sectors.\enspace \textbf{Part II (\texttt{Tab-RD}):} Predicts 64-slot stack depth instead of fragile digits."
    ),
    SlideSpec(
        12, 11, "OVERVIEW", "Opening & Overview", "fig",
        "One Locality Principle, Three Tailored Forms (2/2): CPU \\& Roadmap",
        "fig_ov_05_trilogy_map", "micsteal", "Unified Trilogy",
        r"\textbf{Part III (\texttt{VitaBeta}):} Uses $\mathrm{RD}$ to separate blurred CPU stalls and keep warm transition windows across \hl{770 total workloads}.",
        (("app:M01", "Formula Map M-01"),)
    ),

    # =========================================================================
    # SECTION 2: PART I · CHAPTER 3 — GPUsim (Pages 13..58, Slides 12..57)
    # =========================================================================
    SlideSpec(
        13, 12, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "sec_cover",
        r"Next-Event GPU Simulation \& Sectored Cache Locality",
        "", "hkustnavy", "", "", (),
        r"{\bfseries\color{hkustnavy}\texttt{GPUsim}\enspace$\cdot$\enspace Fast Pre-RTL GPU \& Cache Simulation}\\[3.2pt]{\fontsize{8.3pt}{11.5pt}\selectfont\color{micsmuted}Submitted to ACM/IEEE ISCA}"
    ),
    SlideSpec(
        14, 13, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Motivation: Sizing Unbuilt GPU Cores \\& Caches Before Hardware Design",
        "fig_gpu_01_motivation", "micsteal", "Pre-RTL Scope",
        r"Before writing hardware \texttt{RTL}, architects size \textbf{SMs} (GPU cores) and caches; cycle ticking and exact search trees are $10\text{--}20\times$ too slow."
    ),
    SlideSpec(
        15, 14, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Threads to Silicon (1/2): 32-Thread Lockstep Warps",
        "fig_gpu_02_hierarchy_step1", "hkustnavy", "SIMT Warp",
        r"\textbf{Warp} = 32 threads marching in lockstep (\textbf{SIMT}: Single-Instruction, Multiple-Threads), grouped into Thread Blocks (\textbf{CTAs})."
    ),
    SlideSpec(
        16, 15, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Threads to Silicon (2/2): GPU Cores (SMs) \\& Shared L2",
        "fig_gpu_02_hierarchy", "micsteal", "Chip Hierarchy",
        r"Thread blocks run on \textbf{SMs} (84 on Ampere, 170 on Blackwell) linked via a \hl{32B crossbar} to shared \textbf{L2} and \textbf{GDDR} memory."
    ),
    SlideSpec(
        17, 16, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Sectored Caches (1/2): Over-Fetch vs.\\ Tag-Storage Dilemma",
        "fig_gpu_03_sectors_step1", "micscrimson", "Design Tension",
        r"Fetching whole 128B lines wastes 75\% bandwidth on scattered reads, whereas tracking separate 32B lines quadruples tag storage."
    ),
    SlideSpec(
        18, 17, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Sectored Caches (2/2): One Shared Tag + Four 32B Sectors (128B)",
        "fig_gpu_03_sectors", "hkustnavy", "4x32B Sectors",
        r"\hl{$1\text{ float}=4\text{B} \to 8\times 4\text{B}=32\text{B (1 Sector)} \to 32\times 4\text{B}=128\text{B (1 Line)}$}: one shared line tag guards four 32B sectors."
    ),
    SlideSpec(
        19, 18, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Warp Coalescing (1/3): Aligned Contiguous Access (A[tid])",
        "fig_gpu_04_coalescing_step1", "micsteal", "Case 1: 100% Used",
        r"In \texttt{A[tid]}, 32 threads read $32\times 4\text{B}=128\text{B}$ inside Line 0 (\texttt{0..127B}): \hl{1 tag, 4 sectors}, 100\% useful bytes."
    ),
    SlideSpec(
        20, 19, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Warp Coalescing (2/3): Shifted +32B Access (A[tid+8])",
        "fig_gpu_04_coalescing_step2", "micshl", "Case 2: 0B Waste",
        r"\texttt{A[tid+8]} shifts forward by $8\times 4\text{B}=\hl{+32\text{B}}$ across two 128B-line tags, yet fetches \emph{only} the 4 needed 32B sectors (\hl{0B over-fetch})."
    ),
    SlideSpec(
        21, 20, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Warp Coalescing (3/3): Strided Gather (A[tid*32])",
        "fig_gpu_04_coalescing", "micscrimson", "Case 3: 32 Lines",
        r"Spacing threads by $\ge 128\text{B}$ touches \hl{32 separate line tags} (32 sectors, only $4\text{B}/32\text{B}=12.5\%$ useful), accelerating evictions."
    ),
    SlideSpec(
        22, 21, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Inside One SM (1/2): Four Sub-Cores \\& Zero-Cycle Switching",
        "fig_gpu_05_sm_mechanics_step1", "hkustnavy", "Sub-Core & RF",
        r"Each SM splits warps across \textbf{4 in-order sub-cores (\texttt{SMSPs})}; keeping all warp registers live on-chip enables \hl{0-cycle warp switching}.",
        (("app:M03", "Pre-Volta RF M-03"),)
    ),
    SlideSpec(
        23, 22, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- Inside One SM (2/2): Static Stalls \\& Six Scoreboards",
        "fig_gpu_05_sm_mechanics", "micsteal", "Scoreboards",
        r"Fixed math uses compiler stall counts; variable memory loads use \textbf{6 Scoreboards} (checklists counting pending 32B sectors per warp)."
    ),
    SlideSpec(
        24, 23, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Primer --- SIMT vs.\\ Out-of-Order CPU: Why We Cannot Drop Warps",
        "fig_gpu_06_gpu_vs_cpu", "hkustnavy", "Why No Loop Drop",
        r"GPU warps synchronize at barriers (\texttt{BAR.SYNC}) and merge misses in shared L1---dropping any warp deadlocks the SM, so we accelerate the engine.",
        (("app:M02", "Full CPU/GPU M-02"),)
    ),
    SlideSpec(
        25, 24, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Two Hardware Insights Unlocking \\texttt{GPUsim}",
        "fig_gpu_07_two_insights", "micsteal", "Core Insights",
        r"(1) Deterministically jump across \hl{$\sim 80\%$ synchronized all-warp stalls}; (2) Track coupled \hl{shared line tags + 4$\times$32B sectors} in $\mathcal{O}(1)$ time.",
        (("app:M04", "Design Origins M-04"),)
    ),
    SlideSpec(
        26, 25, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Why Cycle-Driven GPU Simulators Crawl at 26--54 KIPS",
        "fig_gpu_08_cycle_wall", "micscrimson", "80% Idle Wall",
        r"\textbf{KIPS} = thousand simulated instructions/sec. Cycle-stepped tools shift 76 queues/SM on every clock across \hl{$78.5\text{--}80.7\%$ empty stalls}.",
        (("app:M05", "SOTA Table M-05"),)
    ),
    SlideSpec(
        27, 26, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "SM Timing Redesign (1/2): Before --- Shifting 76 Queues Every Idle Clock",
        "fig_gpu_09_before_after_sm_step1", "micscrimson", "Before: O(Cycles)",
        r"Cycle-stepped engines (\texttt{Accel-Sim}, \texttt{MICRO '25}) poll warps and shift bitmask latch arrays on every single idle memory cycle.",
        (("app:M06", "3-Panel SM M-06"),)
    ),
    SlideSpec(
        28, 27, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "SM Timing Redesign (2/2): After --- Six Readiness Timestamps \\& Sector Counts",
        "fig_gpu_09_before_after_sm", "micsteal", "After: O(Events)",
        r"\texttt{GPUsim} stamps 6 readiness timestamps per warp ($\tau_{\mathrm{ready}}=\max_k \tau_k$) + pending sectors $C_{\mathrm{pend}}$, jumping across empty stalls."
    ),
    SlideSpec(
        29, 28, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Safe Cross-SM L2 Lookahead (1/3): Shared-Cache Causality Hazard",
        "fig_gpu_10_lookahead_step1", "hkustnavy", "Cross-SM Merge",
        r"SM 0 ($t{=}200$) and SM 1 ($t{=}210$) share L2; jumping SM 0 straight to $t{=}600$ alone would miss SM 1's shared sector-miss merge."
    ),
    SlideSpec(
        30, 29, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Safe Cross-SM L2 Lookahead (2/3): Minimum L2 Hit-Latency Horizon",
        "fig_gpu_10_lookahead_step2", "micshl", "Safe Horizon",
        r"No L2 reply can physically return faster than $L_{\mathrm{L2,hit}}$ ($210\text{c}$ Ampere / $160\text{c}$ Blackwell), defining a safe jump horizon."
    ),
    SlideSpec(
        31, 30, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Safe Cross-SM L2 Lookahead (3/3): Exact DRAM Wakeup \\& Store Rules",
        "fig_gpu_10_lookahead", "micsteal", "0.00% Jump Drift",
        r"Global min-heap pops DRAM fills in exact timestamp order (\hl{$0.00\%$ cycle drift} vs.\ cycle stepping; $+1.4\%$ multi-SM sync cost).",
        (("app:M07", "5-Class L2 Table M-07"),)
    ),
    SlideSpec(
        32, 31, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked GEMM Tile (1/3): Async Copy Burst \\& Short Barrier Jump",
        "fig_gpu_11_gemm_tile_step1", "hkustnavy", "Cycles 0..10",
        r"Tracing a 514-cycle Tensor Core tile: 4 warps issue async global-to-shared copies and jump a 6-cycle wait in one step."
    ),
    SlideSpec(
        33, 32, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked GEMM Tile (2/3): Crossing 457 Stalled GDDR6X Cycles in 2 Jumps",
        "fig_gpu_11_gemm_tile_step2", "micshl", "Cycles 10..467",
        r"All warps wait on \texttt{DEPBAR} (pending-copy barrier); \texttt{GPUsim} leaps to the $210\text{c}$ L2 horizon and sleeps until sector fill at $467\text{c}$."
    ),
    SlideSpec(
        34, 33, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked GEMM Tile (3/3): Tensor Math \\& Exact 514-Cycle Parity",
        "fig_gpu_11_gemm_tile", "micsteal", "20 Steps = 514c",
        r"12 active issue clocks + 8 event jumps reproduce all 514 cycle-stepped clocks (\hl{$0$ cycle error}; $97.7\%$ queue shifts eliminated)."
    ),
    SlideSpec(
        35, 34, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "L1/TEX \\& L2 Tag-Sector Anatomy and \\texttt{DEPBAR} Completion FIFOs",
        "fig_gpu_12_line_anatomy", "hkustnavy", "Tag vs. Sector",
        r"Evicting a parent line tag clears all 4 sector valid bits; async copies push completion times into a FIFO so \texttt{DEPBAR} wakes in order."
    ),
    SlideSpec(
        36, 35, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 1 (1/2): CPU Tag-Only MSHRs Cause 44.5\\% L1 Error",
        "fig_gpu_13_pitfall1_mshr_step1", "micscrimson", "Naive CPU Trap",
        r"\textbf{MSHR} (in-flight miss tracker) merges duplicate misses; checking only the line tag falsely treats unrequested Sector 2 as already fetched."
    ),
    SlideSpec(
        37, 36, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 1 (2/2): 4-Bit Per-Sector MSHRs Cut Error to 1.5\\%",
        "fig_gpu_13_pitfall1_mshr", "micsteal", "4-Bit Sector MSHR",
        r"Tracking a 4-bit pending mask per line tag merges repeated \texttt{S0} reads while issuing a separate L2 fetch for \texttt{S2} (\hl{$44.5\% \to 1.5\%$ error})."
    ),
    SlideSpec(
        38, 37, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 2 (1/2): Streaming Hints (\\texttt{LDG.EF}) Protect Hot Tiles",
        "fig_gpu_14_pitfall2_ef_step1", "micshl", "Evict-First (.EF)",
        r"One-pass streaming scans flush reusable tiles under pure LRU; \texttt{LDG.EF} (\emph{Evict-First}) inserts streams at the victim slot (\hl{$60.7\% \to 1.7\%$})."
    ),
    SlideSpec(
        39, 38, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 2 (2/2): Same-SM Store Residency vs.\\ Shared-L2 Sync",
        "fig_gpu_14_pitfall2_ef", "micsteal", "Store Residency",
        r"Global stores validate sectors in the same SM's private L1 for fast readback, while \texttt{MEMBAR.GL} / atomics synchronize at shared L2."
    ),
    SlideSpec(
        40, 39, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 3 (1/2): Full-Sector Write-Validate vs.\\ CPU RFO",
        "fig_gpu_15_pitfall3_wv_step1", "micscrimson", "0-Read Write-Val",
        r"Overwriting a \textbf{full 32B sector}: CPU \textbf{RFO} wastes DRAM reads fetching 96B of unused data ($84.2\%$ err); GPU L2 validates \texttt{S0} with \hl{0 DRAM reads}."
    ),
    SlideSpec(
        41, 40, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 3 (2/2): 8-Cycle Store Coalescer Prevents False Self-Hits",
        "fig_gpu_15_pitfall3_wv", "micsteal", "Store Coalescer",
        r"Sub-32B partial writes still merge sectors; an 8-cycle buffer merges \texttt{S0..S3} cold writes into one 128B packet (\hl{$57.9\% \to 8.1\%$ error})."
    ),
    SlideSpec(
        42, 41, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 4 (1/2): Word-Interleaved Spills (Base + 128$k$ + 4$t$)",
        "fig_gpu_16_pitfall4_spill_tma_step1", "hkustnavy", "128B Spill Pack",
        r"CPU 4\,KiB thread stacks cause 32 misses/spill; GPU interleaves 32 threads' 4B words (\hl{$\text{Base}+128k+4t$}) into \hl{1 single 128B line} ($0.00\%$ median err)."
    ),
    SlideSpec(
        43, 42, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Cache Pitfall 4 (2/2): Blackwell Hardware TMA \\& \\texttt{mbarrier} Bytes",
        "fig_gpu_16_pitfall4_spill_tma", "micsteal", "TMA + 8-Lane SMEM",
        r"\textbf{TMA} streams 32B sectors into Shared Memory and counts down \texttt{mbarrier} bytes ($0.32\%$ err); 8-lane crossbar phases cut bank-conflict err to $2.2\%$.",
        (("app:M08", "CuTe M-08"), ("app:M09", "F2 Swizzle M-09"), ("app:M10", "4-Panel M-10"))
    ),
    SlideSpec(
        44, 43, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Sizing Unbuilt GPU Caches: The Speed--Accuracy Profiling Dilemma",
        "fig_gpu_17_locality_dilemma", "hkustnavy", "MRC Dilemma",
        r"Exact search trees slow simulation \hl{$10\text{--}20\times$}, while CPU $\mathcal{O}(1)$ footprint models mispredict sectored GPU bursts by \hl{$16.7\text{--}18.2\text{ pp}$}."
    ),
    SlideSpec(
        45, 44, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Tree-Free Locality Primer (1/2): Plain Step Gaps \\& Window Footprint",
        "fig_gpu_18_hotl_primer_step1", "hkustnavy", "O(1) Reuse Time",
        r"\textbf{Reuse Time} records plain elapsed steps via one hash lookup ($\mathcal{O}(1)$), averaging distinct blocks inside sliding windows of length $w$ (\textbf{Footprint})."
    ),
    SlideSpec(
        46, 45, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Tree-Free Locality Primer (2/2): Footprint Slope Gives Miss Rate (HOTL)",
        "fig_gpu_18_hotl_primer", "micsteal", "HOTL Slope",
        r"Extending a window by 1 step adds 1 block iff the access misses: footprint slope $\Delta\operatorname{fp}$ gives miss ratio without search trees."
    ),
    SlideSpec(
        47, 46, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Sectored Locality (1/2): Coupled Line-Tag Survival Law",
        "fig_gpu_19_coupled_law_step1", "micscrimson", "Sibling Trap",
        r"In $\langle A_0,B_0,C_0,A_2,A_0\rangle$ ($c{=}2$), $C_0$ evicts $A$ and sibling $A_2$ re-allocates tag $A$ with $A_0$ empty---sector $s$ hits iff tag $\ell$ survived \emph{every} step."
    ),
    SlideSpec(
        48, 47, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "GPU Sectored Locality (2/2): Intra-Warp Thread Order Bounded $< 0.4$ pp",
        "fig_gpu_19_coupled_law", "micsteal", "Lane-Order Bound",
        r"Coalescing 32 threads touches $b_r \le 32$ lines, so thread ordering shifts $\mathrm{RD}$ by $\le 31$ lines (\hl{$0.30\text{--}0.40\text{ pp}$} across physical L1 sizes)."
    ),
    SlideSpec(
        49, 48, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Volume-Clock HOTL (1/2): Advancing Time by Coalesced 128B Lines ($V_t$)",
        "fig_gpu_20_volume_5int_step1", "micshl", "Line Volume Clock",
        r"Ticking $+1$ per warp hides multi-line bursts ($17\text{--}18\text{ pp}$ err); advancing $V_t$ by unique coalesced 128B lines $b_r$ restores $\operatorname{fp}_L(1)=1$."
    ),
    SlideSpec(
        50, 49, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Volume-Clock HOTL (2/2): Online $\\mathcal{O}(1)$ 5-Integer State Machine",
        "fig_gpu_20_volume_5int", "micsteal", "20 Bytes / Line",
        r"5 integers per active line ($[v_{\mathrm{prev}} \mid rt_{0..3}]$) broadcast line gaps $\Delta V$ across sibling sectors and build MRCs at \hl{$<2.1\%$ overhead}."
    ),
    SlideSpec(
        51, 50, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked 6-Step Sectored Trace (1/3): Cold Loads \\& Initial Sector Gap",
        "fig_gpu_21_trace6_step1", "hkustnavy", "Steps 1..2",
        r"On a 2-line cache: Step 1 loads $A_0, A_2$ cold; Step 2 loads $B_0$ and $A_1$, recording gap $\Delta V{=}1$ onto untouched $A_0$."
    ),
    SlideSpec(
        52, 51, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked 6-Step Sectored Trace (2/3): Warm Hit \\& Parent Line-Tag Eviction",
        "fig_gpu_21_trace6_step2", "micshl", "Steps 3..4",
        r"Step 3 hits $A_0$ cleanly ($rt_0{=}1 < 2$); Step 4 touches $B$ and $D$, evicting tag $A$ and clearing all four sector valid bits together."
    ),
    SlideSpec(
        53, 52, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Worked 6-Step Sectored Trace (3/3): Broadcast Catches Post-Eviction Miss",
        "fig_gpu_21_trace6", "micsteal", "Steps 5..6 Exact",
        r"Step 5's return to $A_2$ broadcasts $\Delta V{=}2$ onto idle $A_0$, catching Step 6's miss even though tag $A$ is back (\hl{$11/12$ exact}).",
        (("app:M11", "Closure Audit M-11"),)
    ),
    SlideSpec(
        54, 53, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Locating Real Ampere (32 KiB) vs.\\ Blackwell (16 KiB) L1 Knees",
        "fig_gpu_22_mrc_knees", "hkustnavy", "Knee Discovery",
        r"Matches exact sectored LRU within \hl{$0.41\text{--}0.44\text{ pp}$}: Ampere knees at $32\text{\,KiB}$, while Blackwell \texttt{TMA} bypass flattens L1 at $16\text{\,KiB}$."
    ),
    SlideSpec(
        55, 54, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Part I Evaluation (1/3): Zero-Tuning Calibration \\& 625-Workload Corpus",
        "fig_gpu_23_eval1_setup", "hkustnavy", "Eval 1/3: Setup",
        r"42 standalone microbenchmarks frozen with \hl{0 tuning} across 625 AI workloads (\texttt{RTX 3090 Ti} \& \texttt{5090}): \hl{102\,s} vs.\ 17\,h in \texttt{NCU}.",
        (("app:A08", "Calib Table A-08"), ("app:A12", "Suites A-12"))
    ),
    SlideSpec(
        56, 55, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Part I Evaluation (2/3): 552.6 KIPS (21.3$\\times$) via Skipped Idle Stalls",
        "fig_gpu_24_eval2_speedup", "micsteal", "Eval 2/3: Speed",
        r"\hl{$552.6\text{ KIPS}$} geomean (\hl{$21.3\times$} faster than \texttt{MICRO '25}, beating closed \texttt{NVArchSim}) by jumping across $78.5\text{--}80.7\%$ idle stalls.",
        (("app:A09", "Per-Kernel A-09"), ("app:A13", "PDES A-13"))
    ),
    SlideSpec(
        57, 56, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Part I Evaluation (3/3): Silicon \\texttt{NCU} Counters \\& Online MRC Accuracy",
        "fig_gpu_25_eval3_accuracy", "micsteal", "Eval 3/3: Accuracy",
        r"\hl{$0.00\%$ median error} on $8\text{--}10/12$ \texttt{NCU} counters, $<10\%$ mean IPC error ($r{=}0.9998$ cycles), and \hl{$\le 0.44\text{ pp}$} sector MRC at $<2.1\%$ cost.",
        (("app:M12", "MRC Abl M-12"), ("app:M13", "HW Abl M-13"), ("app:M14", "CDFs M-14"), ("app:M15", "Per-Suite M-15"))
    ),
    SlideSpec(
        58, 57, r"PART I\quad$\cdot$\quad CHAPTER 3", "Part I · Ch. 3 (GPUsim)", "fig",
        "Part I Scope Boundaries \\& Bridge to Confidential Memory Synthesis",
        "fig_gpu_26_limits_bridge", "micshl", "Scope -> Part II",
        r"Async \texttt{TMA}+Tensor overlap narrows jumps ($10.2\times$, $\sim 15\%$ err). \textbf{Next:} What when corporate IP rules forbid sharing binaries or traces?",
        (("app:S01", "Part I Summary S-01"),)
    ),

    # =========================================================================
    # SECTION 3: PART II · CHAPTER 4 — Tab-RD (Pages 59..83, Slides 58..82)
    # =========================================================================
    SlideSpec(
        59, 58, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "sec_cover",
        "Memory Workload Synthesis Using Generative AI",
        "", "hkustnavy", "", "", (),
        r"{\bfseries\color{hkustnavy}\texttt{Tab-RD}\enspace$\cdot$\enspace Privacy-Preserving Memory Trace Synthesis}\\[3.2pt]{\fontsize{8.3pt}{11.5pt}\selectfont\color{micshl}\textbf{ACM MEMSYS 2023 Best Paper Award}}"
    ),
    SlideSpec(
        60, 59, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Motivation (1/2): Corporate IP Boundaries \\& Weeks-Long \\texttt{gem5} Sweeps",
        "fig_trd_01_motivation_step1", "micscrimson", "IP Boundary",
        r"Proprietary binaries and raw 10M-request \texttt{Intel Pin} traces cannot leave corporate boundaries, blocking external \texttt{SimPoint} sampling."
    ),
    SlideSpec(
        61, 60, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Motivation (2/2): Synthesizing a 10$\\times$ Shorter Proxy for \\texttt{gem5}",
        "fig_trd_01_motivation", "micsteal", "10M -> 1M Proxy",
        r"\texttt{Tab-RD} trains locally and exports a \hl{$10\times$ shorter (1M-row)} synthetic stream replayed directly in unmodified \texttt{gem5}."
    ),
    SlideSpec(
        62, 61, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Why Statistical Synthesizers Fail (1/2): Five Coupled Request Fields",
        "fig_trd_02_stat_limits_step1", "hkustnavy", "5-Field Tuple",
        r"Each request couples Instruction Count (\texttt{IC}), Read/Write (\texttt{Op}), \texttt{Address}, \texttt{Size}, and \textbf{Program Counter (\texttt{PC}: instruction site ID)}."
    ),
    SlideSpec(
        63, 62, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Why Statistical Synthesizers Fail (2/2): Histograms Split Field Coupling",
        "fig_trd_02_stat_limits", "micscrimson", "Broken Coupling",
        r"Prior statistical tools (\texttt{STM}, \texttt{HRD}) split fields into independent histograms, severing \texttt{PC}-to-address and Read/Write cache sharing."
    ),
    SlideSpec(
        64, 63, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Tabular Sequence Modeling (1/2): Continuous Noise vs.\\ Discrete Digits",
        "fig_trd_03_tabular_req_step1", "hkustnavy", "Tabular GPT-2",
        r"Continuous GAN/VAE Gaussian noise smears addresses across 64B boundaries; \texttt{REaLTabFormer} uses causal \texttt{GPT-2} over discrete base-10 digits."
    ),
    SlideSpec(
        65, 64, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Tabular Sequence Modeling (2/2): Two Requirements --- Spacing \\& Locality",
        "fig_trd_03_tabular_req", "micsteal", "Bursts + 64B Reuse",
        r"Accurate \texttt{gem5} timing requires preserving both \hl{dense arrival bursts} (filling MSHR/DRAM queues) and \hl{64-byte cache-block reuse}."
    ),
    SlideSpec(
        66, 65, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Ablation 1 (\\texttt{Tab-IC}): Raw Instruction Counts Drain Memory Queues",
        "fig_trd_04_tab_ic", "micscrimson", "Tab-IC Failure",
        r"8-digit \texttt{IC} wastes $\sim 30\%$ of tokens and stretches arrival gaps under $10\times$ compression, draining queues (\hl{$22.8\%$ latency}, \hl{$116\%$ L1 error}).",
        (("app:M16", "Token Time M-16"),)
    ),
    SlideSpec(
        67, 66, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Ablation 2 (\\texttt{Tab-Base}) (1/2): One Digit Slip Evicts Cached Block 57",
        "fig_trd_05_tab_base_step1", "micshl", "Digit Eviction",
        r"Dropping \texttt{IC} restores bursty queue timing, yet one hundreds-digit slip ($3{,}672 \to 3{,}872$) evicts cached \texttt{Block 57} and causes a false miss."
    ),
    SlideSpec(
        68, 67, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Ablation 2 (\\texttt{Tab-Base}) (2/2): Raw Address Digits Double L1 Misses",
        "fig_trd_05_tab_base", "micscrimson", "+149% L1 Error",
        r"Across small L1 caches ($128\text{B}\text{--}2\text{\,KB}$), raw decimal address generation (\texttt{Tab-Base}) inflates L1 miss ratio by \hl{$+149.3\%$}."
    ),
    SlideSpec(
        69, 68, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Root Cause 1 (1/2): Binary 64-Byte Blocks vs.\\ Base-10 Address Digits",
        "fig_trd_06_radix_mismatch_step1", "hkustnavy", "Binary vs. Base-10",
        r"Hardware slices addresses by $2^6{=}64\text{B}$ ($3{,}672 = 57\times 64 + 24 \implies \text{Block }57$), whereas \texttt{GPT-2} predicts base-10 digits."
    ),
    SlideSpec(
        70, 69, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Root Cause 1 (2/2): Why $+100$B ($64\\text{B}+36\\text{B}$) Shatters Cache Lines",
        "fig_trd_06_radix_mismatch", "micscrimson", "+100B = 64B + 36B",
        r"Changing the hundreds digit adds \hl{$+100\text{B} = 1\times 64\text{B} + 36\text{B}$} (shifting both block and offset); $+200\text{B}$ jumps across \hl{3 cache blocks}."
    ),
    SlideSpec(
        71, 70, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Root Cause 2 (1/2): Equal Token Penalty for Harmless \\& Fatal Digit Slips",
        "fig_trd_07_ce_mismatch_step1", "micshl", "Equal 1/4 Loss",
        r"Cross-entropy penalizes $+1\text{B}$ ($3{,}673$: same \texttt{Block 57}, \textbf{HIT}) and $+200\text{B}$ ($3{,}872$: cold \texttt{Block 60}, \textbf{MISS}) identically ($1/4$ digits)."
    ),
    SlideSpec(
        72, 71, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Root Cause 2 (2/2): Flat Digit Loss vs.\\ Sharp 64-Byte Hardware Step",
        "fig_trd_07_ce_mismatch", "micscrimson", "Step Discontinuity",
        r"Token loss forms a flat horizontal line at $1/4$, completely blind to the sharp hardware miss cliff at the 64-byte block boundary."
    ),
    SlideSpec(
        73, 72, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Core Idea (1/2): Relocation Flips Digits Yet Preserves Block Sequence",
        "fig_trd_08_stack_rd_step1", "hkustnavy", "Shift Invariance",
        r"Shifting data by $+2{,}048$ blocks ($+131{,}072\text{B}$) rewrites every decimal digit, yet touches the exact same sequence of 64B cache blocks."
    ),
    SlideSpec(
        74, 73, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Core Idea (2/2): Symbolic 64-Byte Stack Reuse Distance ($\\mathrm{RD}$)",
        "fig_trd_08_stack_rd", "micsteal", "Symbolic Stack RD",
        r"Two intervening distinct blocks yield 1-based depth \hl{$\mathrm{RD}=3$}, hitting every cache with $C \ge 3$ lines and missing $C \in \{1,2\}$."
    ),
    SlideSpec(
        75, 74, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Worked Stack Trace (1/3): Cold First Touches (Requests \\#1--\\#3)",
        "fig_trd_09_trace9_step1", "hkustnavy", "Cold Stack Fill",
        r"Requests 1--3 touch distinct 64B blocks (\texttt{57}, \texttt{33}, \texttt{58}) for the first time ($+40\text{B}$ crosses $3{,}712$), recording $\mathrm{RD}=\infty$."
    ),
    SlideSpec(
        76, 75, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Worked Stack Trace (2/3): Stack Hit (\\#4, $\\mathrm{RD}=3$) \\& Training Row",
        "fig_trd_09_trace9_step2", "micsteal", "5-Col Tab-RD Row",
        r"Request 4 re-touches \texttt{Block 57} at Slot 3 (\hl{$\mathrm{RD}=3$}); \texttt{Tab-RD} drops \texttt{IC} and trains \texttt{GPT-2} on \texttt{(Op, Addr, Size, PC, RD)}."
    ),
    SlideSpec(
        77, 76, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Worked Stack Trace (3/3): Continued Promotions Across Requests \\#5--\\#9",
        "fig_trd_09_trace9", "micsteal", "Recency Tracking",
        r"Requests 7--9 hit Slots 2, 4, and 1 ($\mathrm{RD}=2,4,1$), encoding multi-size temporal reuse in compact 2-digit integers."
    ),
    SlideSpec(
        78, 77, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Why Cap the Symbolic Stack at 64 Cache Blocks ($64\\times 64\\text{B} = 4$ KB)?",
        "fig_trd_10_cap64", "micsteal", "94.7% in 2 Digits",
        r"Depth $\mathrm{RD}\le 64$ ($4\text{\,KB}$) captures \hl{$94.7\%$ of finite reuses} in 2 digits, matching exact misses/hits across all 8 L1 sizes."
    ),
    SlideSpec(
        79, 78, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Reconstructing \\texttt{gem5} Addresses (1/2): 2-Way Stack Selector ($\\mathrm{RD}\\le 64$)",
        "fig_trd_11_reconstruct_step1", "micsteal", "Path 1: 94.7% Stack",
        r"How does $\widehat{\mathrm{RD}}=3$ become a byte address for \texttt{gem5}? On $\widehat{\mathrm{RD}}\le 64$, a \textbf{2-Way Selector} reads exact cached block $\mathcal{S}[\widehat{\mathrm{RD}}]$ (\texttt{3,672})."
    ),
    SlideSpec(
        80, 79, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Reconstructing \\texttt{gem5} Addresses (2/2): 5.3\\% Tail \\& Page-Hash Privacy",
        "fig_trd_11_reconstruct", "hkustnavy", "Path 0 + Privacy",
        r"On $\widehat{\mathrm{RD}}>64/\infty$ ($5.3\%$), Path 0 keeps \texttt{GPT-2}'s address; keyed $4\text{\,KB}$ ($64{\times}64\text{B}$) page hashing masks prefixes with zero $\mathrm{RD}$ drift.",
        (("app:M17", "Full Workflow M-17"), ("app:A19", "Privacy Proof A-19"))
    ),
    SlideSpec(
        81, 80, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Part II Evaluation (1/2): 12 SPEC CPU2017 Workloads \\& \\texttt{gem5} Setup",
        "fig_trd_12_eval1_setup", "hkustnavy", "Eval 1/2: Setup",
        r"12 \texttt{SPEC CPU2017} workloads ($10\text{M}\to 1\text{M}$ rows = \hl{$10\times$ compression}), swept across 8 L1 sizes ($128\text{B}\text{--}16\text{\,KB}$), $256\text{\,KB}$ L2 \& DDR3.",
        (("app:A20", "A100 Cost A-20"),)
    ),
    SlideSpec(
        82, 81, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Part II Evaluation (2/2): L1/L2 Miss-Curve \\& Read-Latency Accuracy",
        "fig_trd_13_eval2_results", "micsteal", "Eval 2/2: Results",
        r"Cuts small-L1 error \hl{$>6\times$ ($0.020$ MAE vs.\ $0.123$ \texttt{HRD})}, wins $9/12$ workloads, hits $4.9\%$ 4\,KB L2 error \& \hl{$1.37\,\mu\text{s}$ latency MAE}.",
        (("app:A15", "L1 Matrix A-15"), ("app:A16", "Latency A-16"), ("app:A17", "deepsjeng A-17"), ("app:A18", "Knobs A-18"))
    ),
    SlideSpec(
        83, 82, r"PART II\quad$\cdot$\quad CHAPTER 4", "Part II · Ch. 4 (Tab-RD)", "fig",
        "Part II Scope Boundaries \\& Bridge to Out-of-Order CPUs (Part III)",
        "fig_trd_14_limits_bridge", "micshl", "Scope -> Part III",
        r"$>4\text{\,KB}$ tiles, stride prefetchers, and compute-loop spacing require real CPU pipelines---motivating \textbf{Part III (\texttt{VitaBeta})}.",
        (("app:S02", "Bridge S-02"), ("app:S03", "Summary S-03"))
    ),

    # =========================================================================
    # SECTION 4: PART III · CHAPTER 5 — VitaBeta (Pages 84..109, Slides 83..108)
    # =========================================================================
    SlideSpec(
        84, 83, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "sec_cover",
        r"Intra-Region CPU Trace Pruning (\texttt{VitaBeta})",
        "", "hkustnavy", "", "", (),
        r"{\bfseries\color{hkustnavy}Out-of-Order CPU \& Prefetcher Trace Acceleration}\\[2.8pt]{\fontsize{8.6pt}{12.0pt}\selectfont\color{micsink}Pruning 400M--500M Sampled CPU Slices for Unmodified Cycle Replay Without Per-Design Retraining}\\[3.0pt]{\fontsize{8.1pt}{11.2pt}\selectfont\color{micsmuted}Submitted to ACM TACO}"
    ),
    SlideSpec(
        85, 84, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Why CPUs Can Prune Loops Unlike GPUs (1/2): No Lockstep Warp Barriers",
        "fig_vb_01_bridge_sampling_step1", "hkustnavy", "GPU vs. CPU Loops",
        r"In Part I, GPU warps synchronized at \texttt{BAR.SYNC}; on a CPU core with private caches, steady loop iterations can be skipped safely."
    ),
    SlideSpec(
        86, 85, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Why Sampled CPU Slices Still Take 5 Hours (2/2): \\texttt{SimPoint} \\& \\texttt{LoopPoint}",
        "fig_vb_01_bridge_sampling", "micsteal", "500M Slice Cost",
        r"\texttt{SimPoint} and \texttt{LoopPoint} select 500M-instruction slices from $100\text{B}+$ programs, yet each slice still takes \hl{$\sim 5\text{\,h}$ per CPU design}.",
        (("app:M18", "3-Row Sampling M-18"),)
    ),
    SlideSpec(
        87, 86, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Empirical Diagnosis (\\texttt{602.gcc}): $>80\\%$ Steady-State Loop Redundancy",
        "fig_vb_02_gcc_redundancy", "micshl", ">80% Plateaus",
        r"Even inside a sampled \texttt{602.gcc} slice, \hl{$>80\%$ repeats flat steady loops}; $<20\%$ brief transitions drive real cache-miss shifts."
    ),
    SlideSpec(
        88, 87, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Warm Loop Physics (1/2): Steady Iterations Leave Hardware Unchanged",
        "fig_vb_03_warm_physics_step1", "micsteal", "Warm Loop State",
        r"Iteration 1,000 sees the same cache tags, \textbf{TLB} (\emph{page-address lookup cache}), and \textbf{Prefetcher} (\emph{stride predictor}) as Iteration 10."
    ),
    SlideSpec(
        89, 88, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Warm Loop Physics (2/2): Brief Transitions Drive All State Refills",
        "fig_vb_03_warm_physics", "micshl", "<20% Transitions",
        r"Only brief working-set shifts ($<20\%$) evict L2/LLC ways, trigger 4-level page-table walks, and retrain hardware prefetchers."
    ),
    SlideSpec(
        90, 89, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Why Naive Pruning Fails (1/2): Instruction Filtering Stalls $< 1.08\\times$",
        "fig_vb_04_naive_pitfalls_step1", "micscrimson", "Amdahl <1.08x",
        r"Dropping isolated redundant loads leaves $>90\%$ ALU, branch, and address instructions clocking the pipeline (\hl{$<1.08\times$ Amdahl wall}).",
        (("app:M19", "Filter Study M-19"),)
    ),
    SlideSpec(
        91, 90, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Why Naive Pruning Fails (2/2): Disconnected Cuts Wipe Warm State",
        "fig_vb_04_naive_pitfalls", "micscrimson", "Cold LLC: 26% Err",
        r"Cutting 32 disconnected 1M snippets (\texttt{Re-SimPoint}) leaves $>88\%$ of the $2\text{\,MB}$ LLC and prefetchers cold (\hl{$26.4\%$ IPC error}).",
        (("app:M20", "Cold-Cut Study M-20"),)
    ),
    SlideSpec(
        92, 91, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Core Insight (1/2): Skipping Steady Loops Between Ordered Windows",
        "fig_vb_05_ordered_windows_step1", "micsteal", "Chronological Keep",
        r"\texttt{VitaBeta} keeps brief transition windows in chronological program order and skips tens of millions of steady loop iterations in 0 cycles."
    ),
    SlideSpec(
        93, 92, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Core Insight (2/2): Carrying Warm Cache, TLB \\& Prefetcher State Forward",
        "fig_vb_05_ordered_windows", "micsteal", "Zero Cold Resets",
        r"Warm L2/LLC tags, TLB translations, and prefetcher strides carry seamlessly from Window 1 into Window 2 with \hl{0 simulator edits}.",
        (("app:M21", "Idea Origins M-21"),)
    ),
    SlideSpec(
        94, 93, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Four-Stage \\texttt{VitaBeta} Offline Trace-Pruning Architecture",
        "fig_vb_06_pipeline", "hkustnavy", "4-Stage Pipeline",
        r"1 prefetcher-off pass $\to$ Stall recovery (\textbf{Neural} or \textbf{Zero-GPU CPU}) $\to$ Trend \texttt{AR(1)-PELT} $\to$ Window bisection for \texttt{ChampSim} \& \texttt{gem5}."
    ),
    SlideSpec(
        95, 94, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Out-of-Order CPU Primer (1/2): Execute Out of Order, Commit In Order",
        "fig_vb_07_rob_primer_step1", "hkustnavy", "ROB Exit Rule",
        r"An Out-of-Order CPU executes ready ops early, but its \textbf{Reorder Buffer (\texttt{ROB})} graduates instructions in \emph{strict program order}."
    ),
    SlideSpec(
        96, 95, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Out-of-Order CPU Primer (2/2): Why a 200c Miss Hides Two 4c L1 Hits",
        "fig_vb_07_rob_primer", "micscrimson", "ROB Burst Rate",
        r"A $200\text{c}$ DRAM miss at the \texttt{ROB} exit blocks two finished $4\text{c}$ L1 hits behind it; all three exit together under \hl{one shared average rate}."
    ),
    SlideSpec(
        97, 96, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stages 1 \\& 2 (1/2): 64B-Line Reuse Distance Separates Hits From Misses",
        "fig_vb_08_stage12_unblur_step1", "micsteal", "RD Separation",
        r"Pairing commit bursts with 64B-line stack $\mathrm{RD}$ immediately separates fast L1 hits ($\mathrm{RD}=2,3$) from cold DRAM misses ($\mathrm{RD}=\infty$).",
        (("app:M22", "12 Features M-22"), ("app:M23", "Anchor Math M-23"))
    ),
    SlideSpec(
        98, 97, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stages 1 \\& 2 (2/2): Frozen \\texttt{ImputeFormer} \\& Zero-GPU \\texttt{1D-TV} Modes",
        "fig_vb_08_stage12_unblur", "micsblue", "Neural & CPU Modes",
        r"Frozen \texttt{ImputeFormer} ($0$ retraining, $0.5\text{\,h}$ GPU) and learning-free \textbf{CPU \texttt{1D-TV}} ($0$ GPUs, \hl{$2.78\%$ IPC err}) both preserve sharp stall cliffs.",
        (("app:M24", "Stage 2a M-24"), ("app:M25", "Stage 2b M-25"))
    ),
    SlideSpec(
        99, 98, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stage 3 (1/2): Why Constant-Mean PELT Makes False Cuts on Warmup",
        "fig_vb_09_stage3_pelt_step1", "micscrimson", "False Staircases",
        r"Gradual LLC and prefetcher warmup creates a smooth upward throughput slope that constant-mean \texttt{PELT} chops into 3 false phases."
    ),
    SlideSpec(
        100, 99, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stage 3 (2/2): Trend-Aware \\texttt{AR(1)-PELT} Cuts Only at True Cliffs",
        "fig_vb_09_stage3_pelt", "micsteal", "O(L) Trend PELT",
        r"Fitting a local linear slope via 5 running prefix sums in $\mathcal{O}(L)$ time absorbs smooth warmup as one phase (\hl{0 false cuts}).",
        (("app:M26", "PELT Math M-26"),)
    ),
    SlideSpec(
        101, 100, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stage 4 (1/2): Contrast-Weighted Windows \\& Monotone Budget Bisection",
        "fig_vb_10_stage4_windows_step1", "hkustnavy", "Budget Bisection",
        r"Larger stall jumps get wider symmetric windows $[b-h_b, b+h_b]$ ($\ge 256$ insts); monotone bisection matches any target budget $L/\rho$."
    ),
    SlideSpec(
        102, 101, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Stage 4 (2/2): Worked 1M-Instruction $4\\times$ Pruning Walkthrough",
        "fig_vb_10_stage4_windows", "micsteal", "Overlap Merge",
        r"Nearby shifts merge without duplicate 64B records and edge-clamped width reallocates cleanly to hit 250K records at $4\times$ reduction."
    ),
    SlideSpec(
        103, 102, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Part III Evaluation (1/3a): 126-Trace \\texttt{ChampSim} Setup \\& Break-Even",
        "fig_vb_11_eval1_singlecore_step1", "hkustnavy", "Eval 1/3a: Setup",
        r"8-wide OoO core ($512$-ROB, $2\text{\,MB}$ LLC + \texttt{DDR5} \texttt{Ramulator 2}) across 126 slices: breaks even at \hl{$n_{\mathrm{break}}=2$} configs ($1$ on CPU).",
        (("app:M27", "Transfer M-27"), ("app:M28", "8-Model M-28"))
    ),
    SlideSpec(
        104, 103, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Part III Evaluation (1/3b): 9.2$\\times$ Speedup \\& $<5.5\\%$ IPC Error (504 Runs)",
        "fig_vb_11_eval1_singlecore", "micsteal", "Eval 1/3b: 126 Traces",
        r"Reaches \hl{$9.23\times$ wall-clock speedup} at $10\times$ pruning with \hl{$3.46\% / 4.32\% / 5.47\%$ IPC error} ($2\times/4\times/10\times$) across all 504 runs.",
        (("app:M29", "Boxplots M-29"), ("app:M30", "Suite Tables M-30"))
    ),
    SlideSpec(
        105, 104, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Part III Evaluation (2/3): Exact Prefetcher Ranking ($\\tau=1.00$) \\& Cache Reuse",
        "fig_vb_12_eval2_prefetch_cache", "micsteal", "Eval 2/3: Unbiased",
        r"One prefetcher-off trace preserves \hl{\texttt{SPP > Bingo > BERTI} ($\tau=1.00$, $\le 1.43\%$ err)} and sweeps $16\text{\,KB}\text{--}2\text{\,MB}$ caches with 0 re-pruning.",
        (("app:M31", "Prefetch Primer M-31"), ("app:M32", "Cache Sweep M-32"))
    ),
    SlideSpec(
        106, 105, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Multi-Core System Bridge (1/2): Why Live Binaries Cannot Concatenate Windows",
        "fig_vb_13_multicore_bridge_step1", "micscrimson", "Live OS State",
        r"Offline \texttt{ChampSim} records carry pre-resolved addresses, whereas skipping loop bytes in live 4-core Linux \texttt{gem5} would corrupt registers."
    ),
    SlideSpec(
        107, 106, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Multi-Core System Bridge (2/2): Per-Thread $\\langle\\text{PC}, \\text{Inst}\\rangle$ Checkpoints",
        "fig_vb_13_multicore_bridge", "hkustnavy", "Valid MESI & OS",
        r"Converting windows into per-thread $\langle\text{PC},\Delta\text{inst}\rangle$ warmup markers preserves Linux page tables, OpenMP barriers, and \texttt{MESI} coherence."
    ),
    SlideSpec(
        108, 107, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Part III Evaluation (3/3): 4-Core \\texttt{gem5} 23.9$\\times$ Speedup \\& Campaign Cost",
        "fig_vb_14_eval3_multicore", "micsteal", "Eval 3/3: 4-Core FS",
        r"\texttt{LoopPoint + VitaBeta} reaches \hl{$23.9\times$ speedup} ($9.6\%$ weighted IPC err) on 4-core \texttt{gem5} and cuts 504-run campaigns from $78.7\text{\,h} \to \hl{19.3\text{\,h}}$.",
        (("app:M33", "Cloud & Cost M-33"), ("app:A27", "NPB Table A-27"))
    ),
    SlideSpec(
        109, 108, r"PART III\quad$\cdot$\quad CHAPTER 5", "Part III · Ch. 5 (VitaBeta)", "fig",
        "Part III Scope Boundaries \\& Paradigm Comparison Across Chapters",
        "fig_vb_15_limits", "hkustnavy", "Scope Boundaries",
        r"Software tiles, core/ROB width re-anchoring, and \texttt{LU} \texttt{MESI} invalidations bound \texttt{VitaBeta}---complementing Part I GPU event skipping.",
        (("app:S04", "Part III Summary S-04"),)
    ),

    # =========================================================================
    # SECTION 5: SYNTHESIS & CLOSING (Pages 110..113, Slides 109..112)
    # =========================================================================
    SlideSpec(
        110, 109, "SYNTHESIS", "Trilogy Synthesis & Closing", "fig",
        "Dissertation Synthesis (1/2): Matching Locality to Each Hardware Atom",
        "fig_syn_01_trilogy_step1", "hkustnavy", "Locality Atoms",
        r"One Mattson locality principle adapts to \hl{128B/4$\times$32B GPU sectors} (Ch.\ 3), \hl{64B symbolic stacks} (Ch.\ 4), and \hl{ROB-blurred CPU windows} (Ch.\ 5)."
    ),
    SlideSpec(
        111, 110, "SYNTHESIS", "Trilogy Synthesis & Closing", "fig",
        "Dissertation Synthesis (2/2): Speed \\& Fidelity Across 770 Workloads",
        "fig_syn_01_trilogy", "micsteal", "770 Workloads",
        r"Delivers \hl{$21.3\times$ GPU}, \hl{$10\times$ privacy-preserving memory}, and \hl{$9.2\text{--}23.9\times$ CPU} speedups with $<10\%$ error across 770 workloads.",
        (("app:A01", "Break-Even A-01"), ("app:A04", "Decision Guide A-04"))
    ),
    SlideSpec(
        112, 111, r"CONCLUSION\quad$\cdot$\quad PUBLICATIONS", "Trilogy Synthesis & Closing", "thankyou",
        "Thank You --- Questions & Discussion",
        "", "hkustnavy", "", ""
    ),
    SlideSpec(
        113, 112, "REFERENCES", "Trilogy Synthesis & Closing", "refs",
        "References --- Key Dissertation Bibliography (Chapters 1--5)",
        "", "hkustnavy", "", ""
    ),
)

assert len(SLIDE_MANIFEST) == FORMAL_TOTAL_PAGES, (
    f"Manifest length {len(SLIDE_MANIFEST)} != {FORMAL_TOTAL_PAGES}"
)
for _idx, _sp in enumerate(SLIDE_MANIFEST, start=1):
    assert _sp.page == _idx, f"Page mismatch at {_idx}: {_sp}"
    assert _sp.slide_num == _idx - 1, f"Slide num mismatch at {_idx}: {_sp}"
