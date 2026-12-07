#!/usr/bin/env python3
"""
Assemble and validate the standalone 68-page Appendix Transcript:
  Output: `presentation/final_defense/final_defense_appendix_qa_transcript_en.md`

Covers PDF Pages 114..181 (68 blocks) in 1-to-1 sync with `final_defense_slides.pdf`:
  - Page 114: Appendix Section Divider
  - Page 115: Interactive Master Index (1/2) — S-01..S-04 & A-01..A-28
  - Page 116: Interactive Master Index (2/2) — Extended Main-Deck Archive M-01..M-33
  - Pages 117..120: S-01..S-04 Chapter Summaries & Scope Transitions
  - Pages 121..148: A-01..A-28 Visual Committee Q&A Matrices
  - Pages 149..181: M-01..M-33 Conserved Main-Deck Visual & Ablation Archive
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

FINAL_ROOT = Path(__file__).resolve().parents[1]
APPENDIX_DIR = FINAL_ROOT / "slides" / "appendix"
OUT_MD = FINAL_ROOT / "final_defense_appendix_qa_transcript_en.md"

sys.path.insert(0, str(FINAL_ROOT / "scripts" / "overhaul_figs"))
from generate_beamer_tex import MIGRATED_MAIN_SLIDES  # noqa: E402

SHARDS = [
    "transcript_a01_a09.md",
    "transcript_a10_a14.md",
    "transcript_a15_a20.md",
    "transcript_a21_a28.md",
]

HEADER_DOC = """# PhD Final Defense — Visual Appendix Q&A & Archive Stage Transcript (`S-01`–`S-04`, `A-01`–`A-28` & `M-01`–`M-33`)

- **Candidate:** Chengao SHI (`HKUST` ECE & `HKUST(GZ)` Microelectronics Thrust)
- **Deck Mapping:** Appended directly after Formal Slide `113` (`References`, Slide `112 / 112`) in `final_defense_slides.pdf` (**PDF Pages `114`–`181` = `68` Appendix pages**)
- **Presenter View & `.pdfpc`:** Every `Committee Question` and spoken stage explanation below is embedded into `final_defense_slides.pdfpc` (`Pages 114–181`). Use Pages `115`–`116` (Master Index) to jump directly to any summary, Q&A matrix, or conserved ablation slide.
- **Structure:**
  - **Pages `114`–`116`:** Appendix Section Divider & Two-Page Interactive Master Navigation Index
  - **Pages `117`–`120` (`S-01`–`S-04`):** Part I/II/III Chapter Summaries & Scope Transitions
  - **Pages `121`–`148` (`A-01`–`A-28`):** Cross-Thesis, `GPUsim`, `Tab-RD` & `VitaBeta` Visual Q&A Evidence Matrices
  - **Pages `149`–`181` (`M-01`–`M-33`):** Complete Conserved Main-Deck Visual, Derivation & Ablation Archive

---
"""

FRONT_MATTER_BLOCKS = """## PDF Page 114 (Appendix Cover · Overview) — Chapter Summaries, Committee Q&A & Extended Archive

**Committee Question:** Appendix Section Divider — Summaries (S-01 to S-04), Q&A Matrices (A-01 to A-28), and Extended Archive (M-01 to M-33).

Thank you to the committee for your attention during the main presentation. Our sixty-eight backup slides begin with a two-page interactive index and four chapter summaries. Next come twenty-eight visual Q&A matrices and thirty-three conserved derivation and ablation plates. Please let me jump directly to whichever topic you would like to examine first.

## PDF Page 115 (Appendix Index 1/2 · Navigation) — Summaries (S-01 to S-04) & Committee Q&A (A-01 to A-28)

**Committee Question:** Quick-Jump Master Index (1/2) — Chapter Summaries (S-01–S-04) and Committee Q&A (A-01–A-28).

This first index page organizes our four chapter summaries at the top and twenty-eight visual Q&A slides below. Cross-thesis amortization and GPUsim calibration appear in the left column. Tab-RD SPEC matrices and VitaBeta multi-core evaluations appear in the right column. Clicking the top-right header pill jumps directly to Index Page 2 covering M-01 through M-33.

## PDF Page 116 (Appendix Index 2/2 · Navigation) — Extended Main-Deck Visual & Ablation Archive (M-01 to M-33)

**Committee Question:** Quick-Jump Master Index (2/2) — Extended Main-Deck Visual & Ablation Archive (M-01–M-33).

This second index page preserves every detailed ablation, per-suite breakdown, CDF, and full mathematical derivation condensed from the main talk. Items M-01 through M-15 cover Overview and Chapter 3 GPUsim. Items M-16 through M-33 cover Chapter 4 Tab-RD and Chapter 5 VitaBeta. Every archive slide includes a one-click return button back to its main-deck counterpart.

## PDF Page 117 (Appendix S-01 · Part I: GPUsim) — Part I Summary & Transition to Memory & CPU Simulation

**Committee Question:** Can you summarize Chapter 3 (GPUsim) and how it transitions to Parts II and III?

Two bottlenecks slow GPU simulation: roughly 80 percent idle SM stalls and unmodeled 4-by-32-byte sector caches. Legacy cycle-stepped queues crawl at 26 to 54 KIPS, while naive cache models err by 44 to 84 percent. GPUsim uses static compiler stalls and 160-to-210-cycle L2 lookahead to jump idle stalls deterministically. Online sectored HOTL pairs a coalesced volume clock with five shadow integers to predict MRCs analytically. Across 625 workloads on RTX 3090 Ti and RTX 5090, GPUsim reaches 552.6 KIPS, a 21.3x speedup. Elapsed IPC matches Nsight Compute within 9.2 to 9.9 percent error, and sectored HOTL matches LRU within 0.44 points.

## PDF Page 118 (Appendix S-02 · Part II: Tab-RD) — Tab-RD Scope Boundary, Synthesis Cost, and Motivation for Part III

**Committee Question:** What are Tab-RD's scope boundaries and synthesis costs, and why does Part III move to real instruction pruning?

Tab-RD targets confidentiality-preserving memory sweeps when primary working sets fit within 4 kilobytes. It exports synthetic 1-million-request memory traces with zero binary, branch, ROB, or coherence state. When workloads exceed 4-kilobyte tiles or use strided prefetchers and multi-core coherence, real instruction streams are needed. Fitting and generating one GPT-2 model also takes 2 hours and 44 minutes on an A100 GPU. That per-trace GPU cost makes refitting across 100 or more internal benchmark traces impractical. Therefore, Part III introduces VitaBeta to prune real 64-byte out-of-order CPU instruction traces directly. VitaBeta needs zero per-trace GPU retraining and delivers 9.23x speedup across 126 CPU traces.

## PDF Page 119 (Appendix S-03 · Part II: Tab-RD) — Part II Summary: Memory Workload Synthesis (Tab-RD)

**Committee Question:** Can you summarize Part II (Chapter 4, Tab-RD) and its multi-level memory accuracy?

Tab-RD replaces private 10-million-request traces with synthetic 1-million-request traces for external uncore exploration. Naive Tab-Base corrupts decimal address digits, raising L1 miss error to 149.3 percent. Naive Tab-IC adds 8 instruction-count tokens per row, diluting attention and draining queues by 22.8 percent. Tab-RD instead predicts two-digit LRU stack reuse distances up to depth 64, cutting attention pairs by 38 percent. Depth 64 captures 94.7 percent of reuses on Path 1, while Path 0 keeps cold GPT-2 seeds. Across 12 SPEC CPU2017 workloads, Tab-RD cuts small-L1 miss error to 2.0 percentage points, 6.2x below HRD. Local 4-kilobyte L2 error drops to 4.9 percent versus 96.7 percent for HRD, at 1.37 microseconds latency error.

## PDF Page 120 (Appendix S-04 · Part III: VitaBeta) — Part III Summary: Out-of-Order CPU Trace Pruning (VitaBeta)

**Committee Question:** Can you summarize Part III (Chapter 5, VitaBeta) and its out-of-order CPU trace pruning results?

SimPoint and LoopPoint still leave 400M to 500M instruction slices where over 80 percent repeats warm steady loops. Prior single-metric filters stall below 1.08x speedup, while 1-million-instruction cuts hit 26.4 percent cold-LLC error. VitaBeta solves this with a four-stage pipeline anchored by 512-entry ROB retirement rates. Stage 1 extracts 12-D locality features and ROB rates, and Stage 2 scores shifts via neural or CPU smoothing. Stage 3 runs linear-time AR(1)-PELT at 96.8 percent boundary fidelity, and Stage 4 selects contrast-sized warm windows. Across 504 single-core runs, VitaBeta reaches 9.23x speedup at 5.5 percent IPC error and 2.97 percent latency error. It also ranks unseen prefetchers with zero flips and achieves 23.91x speedup on 4-core full-system gem5.
"""

MIGRATED_NOTES: dict[str, str] = {
    "M-01": "This archival diagram shows the complete mathematical mapping across all three chapters. GPUsim uses coupled 128-byte tags and 32-byte sectors in O(1) time. Tab-RD encodes 64-slot 64-byte stack depths, and VitaBeta recovers per-instruction stalls across ROB windows.",
    "M-02": "This four-panel comparison contrasts an in-order SIMT GPU sub-core against a speculative out-of-order CPU core. GPU sub-cores omit branch speculation, register renaming, and ROBs, relying on six scoreboards. Dropping coupled warps deadlocks BAR.SYNC barriers and corrupts shared L1 state.",
    "M-03": "Pre-Volta GPUs shared one program counter per warp and used operand-collector queues. Post-Volta Ampere and Blackwell SMs give each thread an independent PC and compiler control bits. A two-bank register file plus register file cache feeds operands deterministically.",
    "M-04": "GPUsim combines conservative Chandy-Misra parallel discrete-event simulation with Higher-Order Theory of Locality. Minimum L2 hit latency provides a physical lookahead floor across parallel SMs. Simultaneously, five shadow timestamps extend Denning-Ding footprint math to sectored GPU caches.",
    "M-05": "This taxonomy compares GPUsim against GPGPU-Sim, Accel-Sim, MGPUSim, Photon, NVArchSim, and MICRO 2025. Cycle-stepped tools run at 26 to 54 KIPS and lack online sectored MRC prediction. GPUsim delivers 552.6 KIPS with online sectored MRCs across Ampere and Blackwell.",
    "M-06": "These three pseudocode loops contrast legacy cycle ticking against GPUsim's next-event loop. Cycle-driven engines iterate over every clock, every SM, every sub-core, and every warp queue. GPUsim advances directly to the minimum warp readiness or DRAM fill timestamp.",
    "M-07": "This reference table lists all five shared-L2 transaction classes and their causal lookahead bounds. Clean hits, write-validate hits, sector misses, atomic operations, and evictions all respect the physical L2 hit floor. Multi-SM min-heap synchronization adds only 1.4 percent runtime overhead.",
    "M-08": "Shared memory splits into 32 four-byte banks accessed in parallel by a warp. Column-major tensor accesses map multiple threads onto the same bank, serializing throughput. CuTe layout algebra models stride-to-bank mappings explicitly before RTL design.",
    "M-09": "NVIDIA CUTLASS eliminates shared-memory bank conflicts using bitwise XOR address swizzling over F2. XORing row bits into column bank indices makes every row and column permutation bijective. GPUsim models exact XOR swizzled bank conflicts in a single bit-matrix step.",
    "M-10": "This consolidated four-panel plate groups four sectored cache and async copy mechanisms on one page. In the main deck, we unpacked these mechanisms across Slides 35 through 42 for clarity. All underlying hardware rules and latencies remain identical.",
    "M-11": "This closure audit traces the exact 64-bin logarithmic reuse-time histogram updates across our six-bundle GPU trace. Coupled tag-and-sector max gaps assign Line 0 Sector 1 to its exact eviction bin. All 63 non-straddling bins evaluate analytically with zero quantization drift.",
    "M-12": "This ablation isolates each component of GPUsim's sectored locality model on SM86 and SM120. Removing tag-sector coupling or the coalesced volume clock raises MRC error above 15 percentage points. Combining all components brings mean absolute error down to 0.44 and 0.41 points.",
    "M-13": "This hardware ablation removes microarchitectural fidelity features one by one across 625 workloads. Disabling L2 Write-Validate, 4-bit sector MSHRs, or local spill interleaving doubles cache and IPC error. Full calibration keeps elapsed IPC error at 9.9 percent on Ampere and 9.2 percent on Blackwell.",
    "M-14": "These scatter plots and cumulative distribution curves cover all 625 workloads across RTX 3090 Ti and RTX 5090. Over 85 percent of kernels fall within 15 percent of silicon Nsight Compute elapsed cycles. Remaining outliers come from dynamic boost-clock drift on ultra-short micro-kernels.",
    "M-15": "This per-suite breakdown reports speed and accuracy across all six benchmark suites totaling 625 workloads. Dense CUTLASS, FlashInfer attention, LonestarGPU graph, and scientific suites all stay within single-digit mean IPC error. Throughput exceeds 500 KIPS consistently across compute-bound and memory-bound suites.",
    "M-16": "This plate quantifies why keeping the Instruction Count column hurts tabular GPT-2 training. Encoding multi-digit IC gaps consumes 8 of 21 tokens per row, increasing attention cost by 2.6x. Dropping IC in Tab-RD cuts token count and keeps memory queues realistically utilized.",
    "M-17": "This unified workflow plate shows Tab-RD's complete training, two-way address selector, and keyed 4-kilobyte page permutation. In the main deck, we unpacked Path 1, Path 0, and privacy hashing onto Slides 78 and 79. Every architectural step and 94.7 percent coverage number is preserved.",
    "M-18": "This three-row comparison traces CPU sampling from 100M SimPoint regions to multi-threaded LoopPoint and intra-region VitaBeta. SimPoint and LoopPoint choose which 500M slices to run across a program. VitaBeta operates orthogonally inside each slice to prune steady-state loops.",
    "M-19": "This preliminary study tests dropping individual redundant memory instructions inside ChampSim. Because isolated redundant loads represent under 8 percent of dynamic instructions, over 92 percent of instructions remain. Amdahl's law caps speedup below 1.08x while breaking register chains.",
    "M-20": "This preliminary study tests cutting 32 disconnected 1-million-instruction snippets via Re-SimPoint at 10x compression. A 2-megabyte LLC holds 32,768 lines, whereas 1 million instructions touch under 4,000 lines. Cold cache resets across 32 snippets push IPC error to 26.4 percent.",
    "M-21": "This conceptual diagram links VitaBeta's two core algorithms to time-series imputation and trend changepoint detection. Self-supervised masked attention separates ROB retirement bursts using 64-byte reuse distances. Five-prefix-sum AR(1)-PELT isolates true working-set shifts without false warmup cuts.",
    "M-22": "This table lists all 12 architecture-agnostic Stage-1 features extracted during our single profiling pass. Features cover instruction mix, branch behavior, address strides, and 64-byte data and instruction stack reuse distances. Per-slice Z-score normalization aligns diverse workloads onto zero mean and unit variance.",
    "M-23": "This derivation shows how window-average consistency constrains per-instruction stall recovery across 64-instruction ROB windows. Pairing observed window retirement rates with 15 percent feature masking makes per-instruction stalls identifiable. Low-rank router attention keeps complexity linear in window length.",
    "M-24": "Stage 2a runs a frozen pre-trained ImputeFormer model with zero target-program retraining. One 30-minute GPU inference pass recovers per-instruction stalls across a 500M-instruction slice. Four-times pruned IPC error stays at 3.70 percent without prefetchers and 4.32 percent across all prefetcher modes.",
    "M-25": "Stage 2b replaces neural inference with Condat's exact O(L) one-dimensional total-variation solver on CPU. Total variation flattens high-frequency ROB commit jitter while preserving sharp step jumps at phase boundaries. It requires zero GPUs and achieves 2.78 percent IPC error at 4x pruning.",
    "M-26": "This plate gives the complete five-tuple prefix-sum algebra and dynamic programming recursion for AR(1)-PELT. Maintaining running sums of t, y, t-squared, t-times-y, and lagged products evaluates any segment fit in O(1) time. PELT pruning reduces total segmentation time across 500M instructions to O(L).",
    "M-27": "Cross-suite transfer experiments train ImputeFormer on disjoint benchmark families and test on unseen suites. Leaving out SPEC, GAP graph, or server suites shifts IPC error by less than 0.25 percentage points. One-time profiling breaks even by the second hardware configuration.",
    "M-28": "This eight-backbone and changepoint ablation compares ImputeFormer and 1D-TV against 1D-CNN, BiLSTM, SAITS, TimesNet, and TimeMixer. Attention backbones and CPU 1D-TV cut cache miss error 3x compared to local convolutions. Boundary-weighted accuracy reaches 96.8 percent at 2x and 95.4 percent at 4x.",
    "M-29": "These boxplots show per-trace error quartiles across all 126 single-core traces at 2x, 4x, and 10x pruning. Interquartile spreads remain tightly concentrated below 6 percent across all three compression ratios. Wall-clock replay speedup reaches 9.23x at 10x pruning.",
    "M-30": "This consolidated table reports IPC, L1D miss, L2 miss, and DDR5 latency error across SPEC17, GAP, PARSEC, and Server suites. All-configuration IPC error averages 3.46, 4.32, and 5.47 percent at 2x, 4x, and 10x pruning. Memory latency error stays below 3 percent across all suites.",
    "M-31": "This prefetcher primer explains spatial Bingo, local-delta BERTI, and path-confidence SPP alongside unbiased profiling. Profiling with prefetchers turned off avoids biasing retained windows toward any single predictor's hits. Ten-times pruning drift stays 10x smaller than true inter-prefetcher performance gaps.",
    "M-32": "These sensitivity curves replay the exact same 4x pruned trace across unseen L1D sizes from 16 to 128 kilobytes and L2 sizes up to 2 megabytes. Because Stage 1 avoids hardcoded cache-size tags, miss-per-kilo-instruction curves track full traces within 2.4 to 4.8 percent.",
    "M-33": "Evaluating cloud server traces including Nginx, Redis, and RocksDB keeps IPC error at or below 4.0 percent. Including all one-time profiling overhead, a 504-run architecture campaign drops from 78.7 cluster hours down to 19.3 hours.",
}


def normalize_text(s: str) -> str:
    s = s.replace("---", "—").replace("--", "–")
    s = s.replace("VitaBeta-alpha", "VitaBeta-α").replace("VitaBeta-beta", "VitaBeta-β")
    s = s.replace("F_2", "F₂")
    return s


def _clean_tex(s: str) -> str:
    return (
        s.replace(r"\&", "&")
        .replace(r"\%", "%")
        .replace(r"\texttt{", "")
        .replace(r"\mathbb{F}_2", "F₂")
        .replace(r"\mathcal{O}", "O")
        .replace(r"\times", "x")
        .replace(r"\ ", " ")
        .replace("}", "")
        .replace("$", "")
    )


def main() -> None:
    parts = [normalize_text(FRONT_MATTER_BLOCKS.strip())]
    for shard_name in SHARDS:
        p = APPENDIX_DIR / shard_name
        if not p.exists():
            raise FileNotFoundError(f"Missing transcript shard: {p}")
        raw = p.read_text(encoding="utf-8").strip()
        lines = [ln for ln in raw.splitlines() if ln.strip() != "---"]
        while lines and not lines[0].startswith("## PDF Page"):
            lines.pop(0)
        cleaned = normalize_text("\n".join(lines).strip())
        if "$" in cleaned:
            raise ValueError(f"Found raw LaTeX '$' in spoken transcript shard {shard_name}!")
        parts.append(cleaned)

    # Append M-01 .. M-33 (PDF Pages 149 .. 181)
    m_blocks: list[str] = []
    for idx, ms in enumerate(MIGRATED_MAIN_SLIDES, start=149):
        clean_t = _clean_tex(ms.title)
        note = MIGRATED_NOTES[ms.code]
        m_blocks.append(
            f"## PDF Page {idx} (Appendix {ms.code} · Archive) — {clean_t}\n\n"
            f"**Committee Question:** Extended Archive {ms.code} (Linked from Slide {ms.ret_slide}) — {clean_t}.\n\n"
            f"{note}"
        )
    parts.append(normalize_text("\n\n".join(m_blocks)))

    full_body = "\n\n".join(parts) + "\n"
    full_doc = HEADER_DOC + "\n" + full_body
    OUT_MD.write_text(full_doc, encoding="utf-8")

    # Validate exact sequential page coverage 114..181 (68 blocks)
    _, rest = full_doc.split("\n---\n", 1)
    blocks = re.split(r"(?=^##\s+PDF Page\s+)", rest.strip(), flags=re.MULTILINE)
    blocks = [b.strip() for b in blocks if b.strip()]
    if len(blocks) != 68:
        raise RuntimeError(f"Expected 68 Appendix transcript blocks (Pages 114..181), got {len(blocks)}")

    seen_pages = []
    total_words = 0
    for idx, blk in enumerate(blocks, start=114):
        b_lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        m = re.match(
            r"^##\s+PDF Page\s+(?P<page>\d+)\s+\((?P<tag>[^)]+)\)\s+[—–-]\s+(?P<title>.+)$",
            b_lines[0],
        )
        if not m:
            raise ValueError(f"Malformed header on block {idx}: {b_lines[0]}")
        pg = int(m.group("page"))
        if pg != idx:
            raise ValueError(f"Expected PDF Page {idx}, found PDF Page {pg}: {b_lines[0]}")
        if len(b_lines) < 3 or not b_lines[1].startswith("**Committee Question:**"):
            raise ValueError(f"Page {pg} missing '**Committee Question:**' line!")
        ans = " ".join(b_lines[2:])
        words = len(ans.split())
        total_words += words
        seen_pages.append(pg)

    print(
        f"Assembled and verified {OUT_MD.name}: "
        f"Pages {seen_pages[0]}..{seen_pages[-1]} ({len(seen_pages)} slides, {total_words} spoken words)."
    )


if __name__ == "__main__":
    main()
