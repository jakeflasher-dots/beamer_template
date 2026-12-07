#!/usr/bin/env python3
"""
Synthesize the Separate, Self-Contained 102-Page Oral Defense Q&A Transcript and
Three-Speed Audio Package (1X, 1.5X, 2.5X) inside presentation/final_defense/qa_defense/.

Voices & Acoustic Separation:
  - Committee Examiner: en-GB-RyanNeural (+0%)
  - Q -> A Pause:       0.45s clean silence
  - PhD Candidate:      en-US-AndrewMultilingualNeural (+0%)
  - Inter-Page Pause:   0.90s clean silence

Outputs in presentation/final_defense/qa_defense/:
  - final_defense_qa_transcript_en.md
  - final_defense_qa_audio_1x_en.mp3
  - final_defense_qa_audio_1.5x_en.mp3   (WSOLA pitch-preserving atempo=1.5)
  - final_defense_qa_audio_2.5x_en.mp3   (WSOLA pitch-preserving atempo=2.0,atempo=1.25)
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

QA_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(QA_ROOT))

AUDIO_DIR = QA_ROOT / "audio"
TTS_CACHE_DIR = AUDIO_DIR / "tts_cache"
PAGES_AUDIO_DIR = AUDIO_DIR / "pages"

OUT_MD = QA_ROOT / "final_defense_qa_transcript_en.md"
OUT_QA_README = QA_ROOT / "README.md"
OUT_MP3_1X = QA_ROOT / "final_defense_qa_audio_1x_en.mp3"
OUT_MP3_1_5X = QA_ROOT / "final_defense_qa_audio_1.5x_en.mp3"
OUT_MP3_2_5X = QA_ROOT / "final_defense_qa_audio_2.5x_en.mp3"
OUT_TIMING_JSON = AUDIO_DIR / "qa_timing_metadata.json"

EXAMINER_VOICE = "en-GB-RyanNeural"
CANDIDATE_VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+0%"

QA_PAUSE_SEC = 0.45
PAGE_PAUSE_SEC = 0.90

ALLOWED_UPPER_LEXICON = {"CPU", "CPUs", "GPU", "GPUs", "PhD", "AI", "OS", "IO"}

BANNED_SPOKEN_PATTERNS = [
    (r"\bVitaBeta-alpha\b", "VitaBeta-alpha (use 'neural mode')"),
    (r"\bVitaBeta-beta\b", "VitaBeta-beta (use 'CPU-only mode')"),
    (r"VitaBeta-[αβ]", "VitaBeta Greek suffix (use 'neural mode' / 'CPU-only mode')"),
    (r"\balpha mode\b", "alpha mode (use 'neural mode')"),
    (r"\bbeta mode\b", "beta mode (use 'CPU-only mode')"),
    (r"\b\d+\.\d+\b", "raw decimal number in speech"),
    (r"\bCuTe abstraction\b", "CuTe abstraction ('cute' ambiguity)"),
    (r"\beven request spacing\b", "even request spacing ('even' ambiguity)"),
    (r"\bor HOTL\b", "spoken 'or HOTL' pronunciation trap"),
    (r"(?i)\bnotably\b", "formulaic AI opener 'Notably'"),
    (r"(?i)\bimportantly\b", "formulaic AI opener 'Importantly'"),
    (r"(?i)\bcrucially,\s*however\b", "clunky transition"),
    (r"(?i)\b(great|excellent|good|wonderful|fantastic) question\b", "repetitive sycophantic filler"),
    (r"(?i)\bthank you for (?:that|the|this|your) question\b", "repetitive thank-you filler"),
    (r"(?i)\bcommit[- ]batch(?:es)?\b", "banned AI-slop phrase 'commit batch'"),
    (r"(?i)\bROB[- ]batch(?:es)?\b", "banned AI-slop phrase 'ROB batch'"),
    (r"(?i)\bbatch[- ]commit(?:s|ted|ting)?\b", "banned AI-slop phrase 'batch commit'"),
    (r"(?i)\bbatch[- ](?:rate|rates|width|widths|mean|means|size|sizes)\b", "banned AI-slop phrase 'batch rate/width'"),
    (r"(?i)\bcross[- ]batch\b", "banned AI-slop phrase 'cross-batch'"),
    (r"(?i)\b(?:sub|intra|solo|copy|warp)[- ]batch(?:es)?\b", "banned AI-slop phrase '*-batch'"),
    (r"(?i)\bgrouped[- ](?:stall|stalls|average|averages|retirement)\b", "banned AI-slop phrase 'grouped stalls/averages'"),
    (r"(?i)\b(?:digit|byte|address)[- ]slip(?:s)?\b", "banned AI-slop phrase 'digit/byte/address slip'"),
    (r"(?i)\buniform[- ]pac(?:e|ing)\b", "banned AI-slop phrase 'uniform pace/pacing'"),
    (r"(?i)\bfour[- ](?:out[- ]of[- ]|of[- ])five\b", "banned phrase 'four of five'"),
    (r"\bOoO\b", "raw 'OoO' in spoken script (write 'out-of-order')"),
    (r"—", "em-dash interruption"),
    (r";", "semicolon in spoken script"),
    (r"[()]", "parentheses in spoken script"),
]

SENT_SPLIT_RE = re.compile(
    r"(?<!\bProf)(?<!\bDr)(?<!\bvs)(?<!\bFig)(?<!\bEq)(?<!\bCh)(?<=[.!?])\s+"
)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_SPLIT_RE.split(text.strip()) if s.strip()]


def clean_for_tts(raw_sentence: str) -> str:
    """
    Convert a display sentence into natural, humane neural TTS text with:
      1. Preserved '?' intonation on questions and '.' on statements.
      2. Natural spoken pronunciations for pronounceable capital-letter acronyms
         (GEMM -> 'gem', HOTL -> 'hottle', PELT -> 'pelt', CuTe -> 'cute',
          CUTLASS -> 'cutlass', DRAM -> 'D-ram', SRAM -> 'S-ram', ISCA -> 'iska',
          MEMSYS -> 'mem-sis', BERTI -> 'berti', MESI -> 'messy', SASS -> 'sass', etc.).
      3. Clean letter-spacing for true initialisms (LRU -> 'L R U', TMA -> 'T M A', etc.).
      4. Zero internal periods or stray punctuation inside sentence body.
    """
    text = raw_sentence.strip()
    text = text.replace("`", "").replace("**", "").replace("*", "")
    end_punct = "?" if text.endswith("?") else "."
    text = re.sub(r"[.!?]+$", "", text).strip()

    dotted_fixes = [
        (r"\bParts\s+I\s+through\s+III\b", "Parts one through three"),
        (r"\bParts\s+I\s+and\s+III\b", "Parts one and three"),
        (r"\bParts\s+II\s+and\s+III\b", "Parts two and three"),
        (r"\bParts\s+I\s+and\s+II\b", "Parts one and two"),
        (r"\bPart\s+III\b", "Part three"),
        (r"\bPart\s+II\b", "Part two"),
        (r"\bPart\s+I\b", "Part one"),
        (r"HKUST\(GZ\)", "H K U S T Guangzhou"),
        (r"\bHKUST\b", "H K U S T"),
        (r"\bMICS\b", "microelectronics thrust"),
        (r"\bECE\b", "E C E"),
        (r"\bProf\.\s*", "Professor "),
        (r"\bet\s+al\.", "et al"),
        (r"\bvs\.(?=\s|$)", "versus"),
        (r"\be\.g\.(?=\s|,|$)", "for example"),
        (r"\bi\.e\.(?=\s|,|$)", "that is"),
        (r"\bNode\.js\b", "Node J S"),
        (r"\bPHP\b", "P H P"),
        (r"\bSPEC\s+CPU2017\b", "Speck CPU twenty-seventeen"),
        (r"\bSPEC\s+2017\b", "Speck twenty-seventeen"),
        (r"\bSPEC17\b", "Speck seventeen"),
        (r"\bMEMSYS\s+2023\b", "Mem-sis twenty twenty-three"),
        (r"\bMICRO\s+2025\b", "micro twenty twenty-five"),
        (r"\bSOL-ExecBench\b", "sol exec-bench"),
        (r"\bAR\(1\)-PELT\b", "A R one pelt"),
        (r"\bAR\(1\)\b", "A R one"),
        (r"\b1D-TV\b", "one-D total variation"),
        (r"\bF_2\b", "F two"),
        (r"\bGF\(2\)\b", "G F two"),
        (r"\bO\(1\)\b", "order one"),
        (r"\bO\(N\)\b", "linear time"),
        (r"\bO\(N\s*log\s*M\)\b", "N log M"),
        (r"([0-9]+)x\b", r"\1 times"),
        (r"([0-9]+)-fold\b", r"\1 fold"),
    ]
    for pat, rep in dotted_fixes:
        text = re.sub(pat, rep, text)

    word_fixes = [
        # Pronounceable acronyms -> natural phonetic words (never spelled out letter-by-letter)
        (r"\bGEMMs\b", "gems"),
        (r"\bGEMM\b", "gem"),
        (r"\bHOTL-guided\b", "hottle-guided"),
        (r"\bHOTL\b", "hottle"),
        (r"\bPELT\b", "pelt"),
        (r"\bCuTe\b", "cute"),
        (r"\bCUTLASS\b", "cutlass"),
        (r"\bXOR\b", "ex-or"),
        (r"\bSASS\b", "sass"),
        (r"\bPTX\b", "P T X"),
        (r"\bSIMT\b", "sim-tee"),
        (r"\bSIMD\b", "sim-dee"),
        (r"\bCUDA\b", "cuda"),
        (r"\bNVIDIA's\b", "Nvidia's"),
        (r"\bNVIDIA\b", "Nvidia"),
        (r"\bNsight\b", "En-sight"),
        (r"\bNVRAM\b", "N V ram"),
        (r"\bDRAM\b", "D-ram"),
        (r"\bSRAM\b", "S-ram"),
        (r"\bVRAM\b", "V-ram"),
        (r"\bDIMMs\b", "dimms"),
        (r"\bDIMM\b", "dimm"),
        (r"\bRAM\b", "ram"),
        (r"\bSMEM\b", "shared memory"),
        (r"\bFIFOs\b", "fie-foes"),
        (r"\bFIFO\b", "fie-foe"),
        (r"\bLIFO\b", "lie-foe"),
        (r"\bKIPS\b", "kips"),
        (r"\bMIPS\b", "mips"),
        (r"\bGIPS\b", "gips"),
        (r"\bTFLOPS\b", "tera-flops"),
        (r"\bGFLOPS\b", "giga-flops"),
        (r"\bFLOPS\b", "flops"),
        (r"\bMICRO\b", "micro"),
        (r"\bISCA\b", "iska"),
        (r"\bASPLOS\b", "asplos"),
        (r"\bMEMSYS\b", "mem-sis"),
        (r"\bTACO\b", "taco"),
        (r"\bTCAD\b", "T-cad"),
        (r"\bICCD\b", "I C C D"),
        (r"\bASP-DAC\b", "A S P dack"),
        (r"\bSemanticBBV\b", "Semantic B B V"),
        (r"\bISPASS\b", "is-pass"),
        (r"\bHPCA\b", "H P C A"),
        (r"\bSPEC\b", "speck"),
        (r"\bGAP\b", "gap"),
        (r"\bNAS\b", "nass"),
        (r"\bPARSEC\b", "par-seck"),
        (r"\bBERTI\b", "berti"),
        (r"\bSAITS\b", "sates"),
        (r"\bMESI\b", "messy"),
        (r"\bMOESI\b", "moesy"),
        (r"\bCTGAN\b", "C T gan"),
        (r"\bWGAN\b", "W gan"),
        (r"\bGANs\b", "gans"),
        (r"\bGAN\b", "gan"),
        (r"\bRISC-V\b", "risk five"),
        (r"\bRISC\b", "risk"),
        (r"\bCISC\b", "sisk"),
        (r"\bLUTs\b", "luts"),
        (r"\bLUT\b", "lut"),
        (r"\bMACs\b", "macks"),
        (r"\bMAC\b", "mack"),
        (r"\bNoC\b", "knock"),
        (r"\bCMOS\b", "see-moss"),
        (r"\bASLR\b", "A S L R"),
        (r"\bJIT\b", "jit"),
        (r"\bNUMA\b", "nooma"),
        (r"\bDMA\b", "D M A"),
        (r"\bMMU\b", "M M U"),
        (r"\bIOMMU\b", "I O M M U"),
        # Simulator, model & benchmark names
        (r"\bFlashAttention-3\b", "Flash Attention three"),
        (r"\bFlashAttention-2\b", "Flash Attention two"),
        (r"\bFlashAttention\b", "Flash Attention"),
        (r"\bFlashInfer\b", "Flash Infer"),
        (r"\bVitaBeta's\b", "Vita-Beta's"),
        (r"\bVitaBeta\b", "Vita-Beta"),
        (r"\bGPUsim's\b", "GPU-sim's"),
        (r"\bGPUsim\b", "GPU-sim"),
        (r"\bTab-RD's\b", "Tab R D's"),
        (r"\bTab-RD\b", "Tab R D"),
        (r"\bTab-Base\b", "Tab Base"),
        (r"\bTab-IC\b", "Tab I C"),
        (r"\bREaLTabFormer\b", "Real Tab Former"),
        (r"\bImputeFormer\b", "Impute-Former"),
        (r"\bTimeMixer\b", "Time-Mixer"),
        (r"\bTimesNet\b", "Times-Net"),
        (r"\bModernTCN\b", "Modern T C N"),
        (r"\bGemsFDTD\b", "Gems F D T D"),
        (r"\bPatchTST\b", "Patch T S T"),
        (r"\biTransformer\b", "I-Transformer"),
        (r"\bDLinear\b", "D-Linear"),
        (r"\bBRITS\b", "brits"),
        (r"\bSimNet\b", "Sim-Net"),
        (r"\bConcorde\b", "concord"),
        (r"\bConcord\b", "concord"),
        (r"\bRe-SimPoint\b", "Re-Sim-Point"),
        (r"\bBarrierPoint\b", "Barrier-Point"),
        (r"\bSimPoint\b", "Sim-Point"),
        (r"\bLoopPoint\b", "Loop-Point"),
        (r"\bTBPoint\b", "T B point"),
        (r"\bSMARTS\b", "smarts"),
        (r"\bSTEM\b", "stem"),
        (r"\bARM\b", "arm"),
        (r"\bx86\b", "X eighty-six"),
        (r"\blbm\b", "L B M"),
        (r"\bmcf\b", "M C F"),
        (r"\bgcc\b", "G C C"),
        (r"\bSimBench\b", "Sim-Bench"),
        (r"\bPolyBench\b", "Poly-Bench"),
        (r"\bt3\b", "T three"),
        (r"\bt4\b", "T four"),
        (r"\bt5\b", "T five"),
        (r"\bM5a\b", "M five A"),
        (r"\bM5b\b", "M five B"),
        (r"\bM1\b", "M one"),
        (r"\bM2\b", "M two"),
        (r"\bM4\b", "M four"),
        (r"\bM5\b", "M five"),
        (r"\bM8\b", "M eight"),
        (r"\bGPGPU-Sim\b", "G P G P U sim"),
        (r"\bMGPUSim\b", "M G P U sim"),
        (r"\bAccel-Sim\b", "Accel Sim"),
        (r"\bNVArchSim\b", "N V arch sim"),
        (r"\bNVAS\b", "N-vass"),
        (r"\bNVBit\b", "N V bit"),
        (r"\bMacSim\b", "Mac-Sim"),
        (r"\bZSim\b", "Z-sim"),
        (r"\bSniper\b", "Sniper"),
        (r"\bgem5's\b", "gem-five's"),
        (r"\bgem5\b", "gem-five"),
        (r"\bChampSim's\b", "Champ-Sim's"),
        (r"\bChampSim\b", "Champ-Sim"),
        (r"\bRamulator\b", "ramulator"),
        (r"\bOpenMP\b", "Open M P"),
        (r"\bPyTorch\b", "Pie-Torch"),
        (r"\bdeepsjeng\b", "deep-sheng"),
        (r"\bbwaves\b", "B-waves"),
        (r"\bperlbench\b", "perl-bench"),
        (r"\bxalancbmk\b", "xalan C B M K"),
        (r"\bcactuBSSN\b", "cactu B S S N"),
        (r"\bimagick\b", "image-ick"),
        (r"\bomnetpp\b", "omnet P P"),
        # Hardware structures & initialisms
        (r"\bROBs\b", "reorder buffers"),
        (r"\bROB\b", "reorder buffer"),
        (r"\bMSHRs\b", "miss buffers"),
        (r"\bMSHR\b", "miss buffer"),
        (r"\bLSQ\b", "load-store queue"),
        (r"\bLSU\b", "load-store unit"),
        (r"\bDEPBAR\b", "dep-bar"),
        (r"\bLDGSTS\b", "async global-to-shared copy"),
        (r"\bLDSM\b", "shared-memory matrix load"),
        (r"\bHMMA\b", "tensor core math"),
        (r"\bWGMMA\b", "warpgroup matrix multiply"),
        (r"\bTCGEN05\b", "fifth-gen tensor core"),
        (r"\bDSMEM\b", "distributed shared memory"),
        (r"\bPDES\b", "parallel discrete-event simulation"),
        (r"\bL1TEX\b", "L-one-tex"),
        (r"\bL1D\b", "L-one D"),
        (r"\bL1I\b", "L-one I"),
        (r"\bL1\b", "L-one"),
        (r"\bL2\b", "L-two"),
        (r"\bL3\b", "L-three"),
        (r"\bLLC\b", "last-level cache"),
        (r"\bTLBs\b", "T L B caches"),
        (r"\bTLB\b", "T L B"),
        (r"\bPTW\b", "page-table walk"),
        (r"\bMRCs\b", "miss-ratio curves"),
        (r"\bMRC\b", "miss-ratio curve"),
        (r"\bLRU\b", "L R U"),
        (r"\bMRU\b", "M R U"),
        (r"\bLFU\b", "L F U"),
        (r"\bSRRIP\b", "S R R I P"),
        (r"\bDRRIP\b", "D R R I P"),
        (r"\bPLRU\b", "pseudo L R U"),
        (r"\bHRD\b", "H R D"),
        (r"\bSTM\b", "S T M"),
        (r"\bSPP\b", "S P P"),
        (r"\bBOP\b", "B O P"),
        (r"\bIPC\b", "I P C"),
        (r"\bCPI\b", "C P I"),
        (r"\bMPKI\b", "M P K I"),
        (r"\bAPEs\b", "A P Es"),
        (r"\bAPE\b", "A P E"),
        (r"\bMAPE\b", "M A P E"),
        (r"\bMAE\b", "M A E"),
        (r"\bCDF\b", "C D F"),
        (r"\bCDFs\b", "C D Fs"),
        (r"\bTMA\b", "T M A"),
        (r"\bNCU\b", "N C U"),
        (r"\bKVM\b", "K V M"),
        (r"\bGCC\b", "G C C"),
        (r"\bMCF\b", "M C F"),
        (r"\bLBM\b", "L B M"),
        (r"\bLU\b", "L-U"),
        (r"\bBT\b", "B-T"),
        (r"\bCG\b", "C-G"),
        (r"\bEP\b", "E-P"),
        (r"\bFFT\b", "F F T"),
        (r"\bIQR\b", "I Q R"),
        (r"\bBWAcc\b", "boundary-window accuracy"),
        (r"\bTEFN\b", "T E F N"),
        (r"\bFT\b", "F-T"),
        (r"\bMG\b", "M-G"),
        (r"\bSP\b", "S-P"),
        (r"\bBFS\b", "B F S"),
        (r"\bPR\b", "page-rank"),
        (r"\bCC\b", "connected components"),
        (r"\bBC\b", "betweenness centrality"),
        (r"\bSSSP\b", "single-source shortest path"),
        (r"\bISAs\b", "instruction sets"),
        (r"\bISA\b", "instruction set"),
        (r"\bpre-RTL\b", "pre R T L"),
        (r"\bPre-RTL\b", "Pre R T L"),
        (r"\bRTL\b", "R T L"),
        (r"\bFPGA\b", "F P G A"),
        (r"\bFPGAs\b", "F P G As"),
        (r"\bEDA\b", "E D A"),
        (r"\bDSE\b", "D S E"),
        (r"\bSMs\b", "S Ms"),
        (r"\bSM\b", "S M"),
        (r"\bSM86\b", "S M eighty-six"),
        (r"\bSM120\b", "S M one-twenty"),
        (r"\bBF16\b", "B F sixteen"),
        (r"\bFP16\b", "F P sixteen"),
        (r"\bFP32\b", "F P thirty-two"),
        (r"\bFP8\b", "F P eight"),
        (r"\bFP4\b", "F P four"),
        (r"\bINT8\b", "int eight"),
        (r"\bINT4\b", "int four"),
        (r"\bDDR3\b", "D D R three"),
        (r"\bDDR4\b", "D D R four"),
        (r"\bDDR5\b", "D D R five"),
        (r"\bGDDR7\b", "G D D R seven"),
        (r"\bGDDR6X\b", "G D D R six X"),
        (r"\bHBM3e\b", "H B M three E"),
        (r"\bHBM3\b", "H B M three"),
        (r"\bHBM\b", "H B M"),
        (r"\bGPT-2's\b", "G P T two's"),
        (r"\bGPT-2\b", "G P T two"),
        (r"\bGPT\b", "G P T"),
        (r"\bTVAE\b", "T V A E"),
        (r"\bVAEs\b", "V A E models"),
        (r"\bVAE\b", "V A E"),
        (r"\bLLM\b", "L L M"),
        (r"\bLLMs\b", "L L Ms"),
        (r"\bMLP\b", "M L P"),
        (r"\bCNN\b", "C N N"),
        (r"\bCNNs\b", "C N Ns"),
        (r"\bA100\b", "A one-hundred"),
        (r"\bH100\b", "H one-hundred"),
        (r"\bB200\b", "B two-hundred"),
        (r"\bRTX\b", "R T X"),
        (r"\bPCs\b", "program counters"),
        (r"\bPC\b", "program counter"),
        (r"\bIDs\b", "I Ds"),
        (r"\bID\b", "I D"),
        (r"\bIP\b", "I P"),
        (r"\bRD\b", "R D"),
        (r"\bACM\b", "A C M"),
        (r"\bIEEE\b", "I triple E"),
        (r"\bDP\b", "dynamic programming"),
        (r"\bGC\b", "garbage collection"),
        (r"\bOS\b", "O S"),
        # Post-Volta GPU & OoO CPU Primer Acronyms
        (r"\bSMSPs\b", "S M S Ps"),
        (r"\bSMSP\b", "S M S P"),
        (r"\bCGGTY\b", "C G G T Y"),
        (r"\bOCUs\b", "O C Us"),
        (r"\bOCU\b", "O C U"),
        (r"\bRFC\b", "R F C"),
        (r"\bRRF\b", "R R F"),
        (r"\bURF\b", "U R F"),
        (r"\bMIO\b", "M I O"),
        (r"\bXBAR\b", "crossbar"),
        (r"\bWARPSYNC\b", "warp-sync"),
        (r"\bWrBar\b", "write-barrier"),
        (r"\bRdBar\b", "read-barrier"),
        (r"\bCTAs\b", "C T As"),
        (r"\bCTA\b", "C T A"),
        (r"\bGPCs\b", "G P Cs"),
        (r"\bGPC\b", "G P C"),
        (r"\bTPCs\b", "T P Cs"),
        (r"\bTPC\b", "T P C"),
        (r"\bMCs\b", "M Cs"),
        (r"\bMC\b", "M C"),
        (r"\bGA102\b", "G A one-oh-two"),
        (r"\bGB202\b", "G B two-oh-two"),
        (r"\bSM70\b", "S M seventy"),
        (r"\bSM75\b", "S M seventy-five"),
        (r"\bSM80\b", "S M eighty"),
        (r"\bSM86\b", "S M eighty-six"),
        (r"\bSM90\b", "S M ninety"),
        (r"\bSM100\b", "S M one-hundred"),
        (r"\bSM120\b", "S M one-twenty"),
        (r"\bINT32\b", "int thirty-two"),
        (r"\bFP32\b", "F P thirty-two"),
        (r"\bFP16\b", "F P sixteen"),
        (r"\bBF16\b", "B F sixteen"),
        (r"\bTF32\b", "T F thirty-two"),
        (r"\bFP8\b", "F P eight"),
        (r"\bFP4\b", "F P four"),
        (r"\bGDDR6X\b", "G D D R six X"),
        (r"\bGDDR7\b", "G D D R seven"),
        (r"\bGDDR\b", "G D D R"),
        (r"\bHBM3e\b", "H B M three E"),
        (r"\bRAW\b", "R A W"),
        (r"\bWAR\b", "W A R"),
        (r"\bWAW\b", "W A W"),
        (r"\bALUs\b", "A L Us"),
        (r"\bALU\b", "A L U"),
        (r"\bFMAs\b", "F M As"),
        (r"\bFMA\b", "F M A"),
        (r"\bSFUs\b", "S F Us"),
        (r"\bSFU\b", "S F U"),
        (r"\bAGUs\b", "A G Us"),
        (r"\bAGU\b", "A G U"),
        (r"\bPRF\b", "P R F"),
        (r"\bRAT\b", "R A T"),
        (r"\bBTB\b", "B T B"),
        (r"\bLSQ\b", "L S Q"),
        (r"\bCAMs\b", "C A Ms"),
        (r"\bCAM\b", "C A M"),
        (r"\bTAGE\b", "tage"),
        (r"\bRTT\b", "R T T"),
        (r"\bNoC\b", "network on chip"),
        (r"\bWE\b", "write-enable"),
    ]
    for pat, rep in word_fixes:
        text = re.sub(pat, rep, text)

    for bad_sep in ("—", "–", ";", ":"):
        text = text.replace(bad_sep, ", ")
    for bad_mark in ("?", "!", "."):
        text = text.replace(bad_mark, "")

    text = re.sub(r"\s*,\s*,+", ",", text)
    text = re.sub(r"\s+", " ", text).strip(" ,")
    return f"{text}{end_punct}"


def lint_qa_entries(entries: list[dict]) -> None:
    if len(entries) != 102:
        raise AssertionError(f"Expected exactly 102 Q&A entries, found {len(entries)}")

    seen_pages = [e["page"] for e in entries]
    if seen_pages != list(range(1, 103)):
        raise AssertionError(f"Pages must be strictly 1..102 in order; got {seen_pages}")

    max_q_sent = 0
    max_a_sent = 0
    q_words_all = []
    a_words_all = []
    unmapped_upper: set[str] = set()

    for entry in entries:
        p = entry["page"]
        q = entry["question"].strip()
        a = entry["answer"].strip()

        for label, txt in (("Question", q), ("Answer", a)):
            for pat, desc in BANNED_SPOKEN_PATTERNS:
                m = re.search(pat, txt)
                if m:
                    raise AssertionError(
                        f"Page {p} {label} matched banned pattern ({desc}): '{m.group(0)}' in '{txt}'"
                    )

        q_sents = split_sentences(q)
        a_sents = split_sentences(a)
        if not (1 <= len(q_sents) <= 3):
            raise AssertionError(f"Page {p} Question has {len(q_sents)} sentences (expected 1..3): {q}")
        if not q_sents[-1].endswith("?"):
            raise AssertionError(f"Page {p} Question must end with '?': {q}")
        if not (3 <= len(a_sents) <= 5):
            raise AssertionError(f"Page {p} Answer has {len(a_sents)} sentences (expected 3..5): {a}")

        for s in q_sents:
            wc = len(s.split())
            max_q_sent = max(max_q_sent, wc)
            if wc > 30:
                raise AssertionError(f"Page {p} Question sentence > 30 words ({wc}): {s}")

        for s in a_sents:
            wc = len(s.split())
            max_a_sent = max(max_a_sent, wc)
            if wc > 30:
                raise AssertionError(f"Page {p} Answer sentence > 30 words ({wc}): {s}")

        # Verify clean_for_tts leaves zero unexpected multi-letter ALLCAPS tokens
        for s in q_sents + a_sents:
            tts_s = clean_for_tts(s)
            for tok in re.findall(r"\b[A-Z]{2,}s?\b", tts_s):
                if tok not in ALLOWED_UPPER_LEXICON:
                    unmapped_upper.add(f"Page {p}: {tok} (from '{s}' -> '{tts_s}')")

        q_words_all.append(len(q.split()))
        a_words_all.append(len(a.split()))

    if unmapped_upper:
        sample = "\n  ".join(sorted(unmapped_upper)[:20])
        raise AssertionError(f"Unmapped uppercase acronyms remain after clean_for_tts:\n  {sample}")

    print(
        f"[QA Lint OK] 102/102 pages passed!\n"
        f"  Question words/page: min={min(q_words_all)}, avg={sum(q_words_all)/102:.1f}, max={max(q_words_all)} (max sent={max_q_sent})\n"
        f"  Answer   words/page: min={min(a_words_all)}, avg={sum(a_words_all)/102:.1f}, max={max(a_words_all)} (max sent={max_a_sent})"
    )


def get_audio_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def format_mmss(seconds: float) -> str:
    total_sec = int(round(seconds))
    if total_sec >= 3600:
        h = total_sec // 3600
        m = (total_sec % 3600) // 60
        s = total_sec % 60
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{total_sec // 60:02d}:{total_sec % 60:02d}"


def make_silence_mp3(path: Path, seconds: float) -> float:
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", f"{seconds:.2f}", "-ar", "24000", "-ac", "1",
            "-c:a", "libmp3lame", "-b:a", "96k",
            str(path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    return get_audio_duration(path)


async def _synth_single_utterance(voice: str, text: str, out_mp3: Path, digest_tag: str) -> None:
    import edge_tts

    tmp_raw = TTS_CACHE_DIR / f"{digest_tag}.raw.mp3"
    last_err: Exception | None = None
    for attempt in range(1, 16):
        try:
            comm = edge_tts.Communicate(text, voice=voice, rate=RATE)
            await asyncio.wait_for(comm.save(str(tmp_raw)), timeout=35.0)
            if tmp_raw.exists() and tmp_raw.stat().st_size > 512:
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", str(tmp_raw),
                        "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                        str(out_mp3),
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=True,
                )
                tmp_raw.unlink(missing_ok=True)
                await asyncio.sleep(0.35)
                return
        except Exception as exc:
            last_err = exc
            tmp_raw.unlink(missing_ok=True)
            await asyncio.sleep(min(4.0 * attempt, 25.0))
    raise RuntimeError(f"TTS failed after 15 attempts for '{text[:60]}...': {last_err}")


async def synth_one_clip(voice: str, tts_text: str, sem: asyncio.Semaphore) -> Path:
    digest = hashlib.sha256(f"{voice}|{RATE}|{tts_text}".encode("utf-8")).hexdigest()[:24]
    cached_mp3 = TTS_CACHE_DIR / f"{digest}.mp3"
    if cached_mp3.exists() and cached_mp3.stat().st_size > 512:
        return cached_mp3

    async with sem:
        sents = split_sentences(tts_text)
        if len(sents) <= 1:
            await _synth_single_utterance(voice, tts_text, cached_mp3, digest)
            return cached_mp3

        # Try single-shot synthesis twice first; if multi-sentence payload hits WebSocket limits,
        # cleanly synthesize sentence-by-sentence with natural 0.16s breath pause.
        tmp_raw = TTS_CACHE_DIR / f"{digest}.raw.mp3"
        for _ in range(2):
            try:
                comm = edge_tts.Communicate(tts_text, voice=voice, rate=RATE)
                await asyncio.wait_for(comm.save(str(tmp_raw)), timeout=25.0)
                if tmp_raw.exists() and tmp_raw.stat().st_size > 512:
                    subprocess.run(
                        [
                            "ffmpeg", "-y", "-i", str(tmp_raw),
                            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                            str(cached_mp3),
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        check=True,
                    )
                    tmp_raw.unlink(missing_ok=True)
                    await asyncio.sleep(0.40)
                    return cached_mp3
            except Exception:
                tmp_raw.unlink(missing_ok=True)
                await asyncio.sleep(4.0)

        pause_sent = TTS_CACHE_DIR / "_sent_pause_016s.mp3"
        if not pause_sent.exists():
            make_silence_mp3(pause_sent, 0.16)
        part_files: list[Path] = []
        for idx, s in enumerate(sents):
            s_mp3 = TTS_CACHE_DIR / f"{digest}.s{idx}.mp3"
            if not (s_mp3.exists() and s_mp3.stat().st_size > 512):
                await _synth_single_utterance(voice, s, s_mp3, f"{digest}.s{idx}")
            if idx > 0:
                part_files.append(pause_sent)
            part_files.append(s_mp3)
        concat_list = TTS_CACHE_DIR / f"{digest}.concat.txt"
        concat_list.write_text("".join(f"file '{p.resolve()}'\n" for p in part_files), encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", str(concat_list),
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                str(cached_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        concat_list.unlink(missing_ok=True)
        for p in part_files:
            if p != pause_sent:
                p.unlink(missing_ok=True)
        return cached_mp3


def build_speed_variant(src_mp3: Path, dst_mp3: Path, atempo_chain: str, label: str) -> float:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src_mp3),
            "-filter:a", atempo_chain,
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(dst_mp3),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    dur = get_audio_duration(dst_mp3)
    print(f"      Built {dst_mp3.name} ({label}): {format_mmss(dur)} ({dur:.1f}s)")
    return dur


async def synthesize_all(entries: list[dict]) -> None:
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    PAGES_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # Remove stale 2-digit or leftover per-page MP3s/temp files before building 001..102
    for old_f in PAGES_AUDIO_DIR.iterdir():
        if old_f.is_file():
            old_f.unlink()

    qa_pause_mp3 = AUDIO_DIR / "_pause_qa_045s.mp3"
    page_pause_mp3 = AUDIO_DIR / "_pause_page_090s.mp3"
    make_silence_mp3(qa_pause_mp3, QA_PAUSE_SEC)
    page_pause_dur = make_silence_mp3(page_pause_mp3, PAGE_PAUSE_SEC)

    sem = asyncio.Semaphore(1)

    async def build_page_clip(entry: dict) -> dict:
        p = entry["page"]
        q_tts = " ".join(clean_for_tts(s) for s in split_sentences(entry["question"]))
        a_tts = " ".join(clean_for_tts(s) for s in split_sentences(entry["answer"]))

        q_mp3 = await synth_one_clip(EXAMINER_VOICE, q_tts, sem)
        a_mp3 = await synth_one_clip(CANDIDATE_VOICE, a_tts, sem)

        page_mp3 = PAGES_AUDIO_DIR / f"page_{p:03d}_qa.mp3"
        concat_list = PAGES_AUDIO_DIR / f"_concat_{p:03d}.txt"
        concat_list.write_text(
            f"file '{q_mp3}'\nfile '{qa_pause_mp3}'\nfile '{a_mp3}'\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                str(page_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        concat_list.unlink(missing_ok=True)

        q_dur = get_audio_duration(q_mp3)
        a_dur = get_audio_duration(a_mp3)
        tot_dur = get_audio_duration(page_mp3)
        if p % 5 == 0 or p == 102:
            print(f"      Synthesized Page {p:03d}/102 ({tot_dur:.1f}s)", flush=True)
        return {
            **entry,
            "q_tts": q_tts,
            "a_tts": a_tts,
            "q_duration_sec": q_dur,
            "a_duration_sec": a_dur,
            "duration_sec": tot_dur,
            "mp3": page_mp3,
        }

    print("[1/4] Synthesizing two-voice Examiner + Candidate Q&A clips for all 102 pages...", flush=True)
    built_items = []
    for e in entries:
        built_items.append(await build_page_clip(e))
    built_items.sort(key=lambda x: x["page"])

    print(f"[2/4] Concatenating 102 Q&A tracks into {OUT_MP3_1X.name} (1X)...")
    full_concat = AUDIO_DIR / "_full_qa_concat.txt"
    fc_lines = []
    cur_t = 0.0
    for idx, item in enumerate(built_items):
        item["start_sec"] = cur_t
        item["end_sec"] = cur_t + item["duration_sec"]
        fc_lines.append(f"file '{item['mp3']}'")
        if idx + 1 < len(built_items):
            fc_lines.append(f"file '{page_pause_mp3}'")
            cur_t += item["duration_sec"] + page_pause_dur
        else:
            cur_t += item["duration_sec"]
    full_concat.write_text("\n".join(fc_lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(full_concat),
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(OUT_MP3_1X),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    full_concat.unlink(missing_ok=True)
    qa_pause_mp3.unlink(missing_ok=True)
    page_pause_mp3.unlink(missing_ok=True)
    for tmp_f in AUDIO_DIR.rglob("*"):
        if tmp_f.is_file() and (
            "concat" in tmp_f.name
            or "pause" in tmp_f.name
            or tmp_f.name.endswith(".raw.mp3")
        ):
            tmp_f.unlink(missing_ok=True)

    dur_1x = get_audio_duration(OUT_MP3_1X)
    print(f"      Built {OUT_MP3_1X.name} (1X): {format_mmss(dur_1x)} ({dur_1x:.1f}s)")

    print("[3/4] Generating pitch-preserving 1.5X and 2.5X Q&A audio versions...")
    dur_1_5x = build_speed_variant(OUT_MP3_1X, OUT_MP3_1_5X, "atempo=1.5", "1.5X")
    dur_2_5x = build_speed_variant(OUT_MP3_1X, OUT_MP3_2_5X, "atempo=2.0,atempo=1.25", "2.5X")

    print(f"[4/4] Writing timestamped verbatim Q&A transcript {OUT_MD.name}...")
    md_lines = [
        "# PhD Thesis Defense — Separate Page-by-Page Oral Q&A Transcript (`Pages 1–102`)",
        "",
        "- **Companion Slide Deck (`102` pages)**: [`../final_defense_slides.pdf`](../final_defense_slides.pdf) | [`../final_defense_slides.pptx`](../final_defense_slides.pptx)",
        "- **Deep Technical & Quantitative Reference Guide**: [`ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md`](./ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md)",
        f"- **Whole Q&A Audio — `1X` Speed (`{format_mmss(dur_1x)}`, `{dur_1x:.1f}s`)**: [`final_defense_qa_audio_1x_en.mp3`](./final_defense_qa_audio_1x_en.mp3)",
        f"- **Whole Q&A Audio — `1.5X` Speed (`{format_mmss(dur_1_5x)}`, `{dur_1_5x:.1f}s`)**: [`final_defense_qa_audio_1.5x_en.mp3`](./final_defense_qa_audio_1.5x_en.mp3)",
        f"- **Whole Q&A Audio — `2.5X` Speed (`{format_mmss(dur_2_5x)}`, `{dur_2_5x:.1f}s`)**: [`final_defense_qa_audio_2.5x_en.mp3`](./final_defense_qa_audio_2.5x_en.mp3)",
        f"- **Two-Voice Setup**: Committee Examiner (`{EXAMINER_VOICE}`, `+0%`) -> `{QA_PAUSE_SEC:.2f}s` pause -> Candidate (`{CANDIDATE_VOICE}`, `+0%`) -> `{PAGE_PAUSE_SEC:.2f}s` page transition",
        "",
        "---",
        "",
    ]

    meta_records = []
    for item in built_items:
        p = item["page"]
        ts_1x = f"{format_mmss(item['start_sec'])} - {format_mmss(item['end_sec'])}"
        ts_15x = f"{format_mmss(item['start_sec'] / 1.5)} - {format_mmss(item['end_sec'] / 1.5)}"
        ts_25x = f"{format_mmss(item['start_sec'] / 2.5)} - {format_mmss(item['end_sec'] / 2.5)}"
        md_lines.append(
            f"## PDF Page {p} ({item['part']}) — {item['slide_title']} "
            f"[`1X: {ts_1x}` | `1.5X: {ts_15x}` | `2.5X: {ts_25x}`]"
        )
        md_lines.append("")
        md_lines.append(f"**Examiner Question:** {item['question']}")
        md_lines.append("")
        md_lines.append(f"**Candidate Answer:** {item['answer']}")
        md_lines.append("")

        meta_records.append(
            {
                "page": p,
                "part": item["part"],
                "slide_title": item["slide_title"],
                "start_1x_sec": round(item["start_sec"], 2),
                "end_1x_sec": round(item["end_sec"], 2),
                "duration_1x_sec": round(item["duration_sec"], 2),
                "question": item["question"],
                "answer": item["answer"],
            }
        )

    OUT_MD.write_text("\n".join(md_lines).rstrip() + "\n", encoding="utf-8")
    if OUT_QA_README.exists():
        qa_rm = OUT_QA_README.read_text(encoding="utf-8")
        qa_rm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`1X` Speed\)\*\* \| \[`final_defense_qa_audio_1x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`1X` Speed)** | [`final_defense_qa_audio_1x_en.mp3`](./final_defense_qa_audio_1x_en.mp3) | `{format_mmss(dur_1x)}` (`{dur_1x:,.1f}s`), `24 kHz` mono `96 kbps` MP3: Committee Examiner (`{EXAMINER_VOICE}`) -> `{QA_PAUSE_SEC:.2f}s` pause -> Candidate (`{CANDIDATE_VOICE}`) -> `{PAGE_PAUSE_SEC:.2f}s` page transition. |",
            qa_rm,
        )
        qa_rm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`1\.5X` Speed\)\*\* \| \[`final_defense_qa_audio_1\.5x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`1.5X` Speed)** | [`final_defense_qa_audio_1.5x_en.mp3`](./final_defense_qa_audio_1.5x_en.mp3) | `{format_mmss(dur_1_5x)}` (`{dur_1_5x:,.1f}s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |",
            qa_rm,
        )
        qa_rm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`2\.5X` Speed\)\*\* \| \[`final_defense_qa_audio_2\.5x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`2.5X` Speed)** | [`final_defense_qa_audio_2.5x_en.mp3`](./final_defense_qa_audio_2.5x_en.mp3) | `{format_mmss(dur_2_5x)}` (`{dur_2_5x:,.1f}s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |",
            qa_rm,
        )
        OUT_QA_README.write_text(qa_rm, encoding="utf-8")

    top_readme = QA_ROOT.parent / "README.md"
    if "--skip-top-readme" not in sys.argv and top_readme.exists():
        trm = top_readme.read_text(encoding="utf-8")
        trm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`1X` Speed\)\*\* \| \[`qa_defense/final_defense_qa_audio_1x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`1X` Speed)** | [`qa_defense/final_defense_qa_audio_1x_en.mp3`](./qa_defense/final_defense_qa_audio_1x_en.mp3) | `{format_mmss(dur_1x)}` (`{dur_1x:,.1f}s`), two-voice Q&A (`{EXAMINER_VOICE}` Examiner + `{CANDIDATE_VOICE}` Candidate). |",
            trm,
        )
        trm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`1\.5X` Speed\)\*\* \| \[`qa_defense/final_defense_qa_audio_1\.5x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`1.5X` Speed)** | [`qa_defense/final_defense_qa_audio_1.5x_en.mp3`](./qa_defense/final_defense_qa_audio_1.5x_en.mp3) | `{format_mmss(dur_1_5x)}` (`{dur_1_5x:,.1f}s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |",
            trm,
        )
        trm = re.sub(
            r"\| \*\*Two-Voice Q&A Audio \(`2\.5X` Speed\)\*\* \| \[`qa_defense/final_defense_qa_audio_2\.5x_en\.mp3`\].*\|",
            f"| **Two-Voice Q&A Audio (`2.5X` Speed)** | [`qa_defense/final_defense_qa_audio_2.5x_en.mp3`](./qa_defense/final_defense_qa_audio_2.5x_en.mp3) | `{format_mmss(dur_2_5x)}` (`{dur_2_5x:,.1f}s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |",
            trm,
        )
        top_readme.write_text(trm, encoding="utf-8")
    OUT_TIMING_JSON.write_text(
        json.dumps(
            {
                "total_1x_sec": round(dur_1x, 2),
                "total_1_5x_sec": round(dur_1_5x, 2),
                "total_2_5x_sec": round(dur_2_5x, 2),
                "pages": meta_records,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"      Done! Wrote {OUT_MD.name} and {OUT_TIMING_JSON.name}.")


def main() -> None:
    from qa_data import QA_ENTRIES

    lint_qa_entries(QA_ENTRIES)
    if "--lint-only" in sys.argv:
        return
    asyncio.run(synthesize_all(QA_ENTRIES))


if __name__ == "__main__":
    main()
