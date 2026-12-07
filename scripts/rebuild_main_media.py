#!/usr/bin/env python3
"""
Rebuild primary 1.3X defense audio (`final_defense_audio_1.3x_en.mp3`),
subtitle-free 1080p video (`final_defense_video_en.mp4`), and synchronized
transcript timestamps directly from the 122-slide V6 conversational transcript
(`POLISHED_SCRIPTS` in `update_polished_transcript.py`, loaded from
`transcript_parts/v2_p001_062.md` + `v2_p063_129.md`) using `en-US-AriaNeural`.

Run via:
  uv run --with "edge-tts>=7.2.0" python3 scripts/rebuild_main_media.py
"""

from __future__ import annotations

import asyncio
import hashlib
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
FINAL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from update_polished_transcript import (
    APPENDIX_PAGES,
    POLISHED_SCRIPTS,
    SENT_SPLIT_RE,
    SLIDE_HEADERS,
    TOTAL_PAGES,
    validate_all_scripts,
)

SLIDES_DIR = FINAL_ROOT / "slides"
PREVIEW_DIR = SLIDES_DIR / "preview"
AUDIO_DIR = FINAL_ROOT / "audio"
TTS_CACHE_DIR = AUDIO_DIR / "tts_cache"
SLIDE_AUDIO_DIR = AUDIO_DIR / "slides"

OUT_PDF = FINAL_ROOT / "final_defense_slides.pdf"
OUT_MP3_1X = FINAL_ROOT / "final_defense_audio_1x_en.mp3"
OUT_MP3_1_3X = FINAL_ROOT / "final_defense_audio_1.3x_en.mp3"
OUT_MP3_1_5X = FINAL_ROOT / "final_defense_audio_1.5x_en.mp3"
OUT_MP3_2_5X = FINAL_ROOT / "final_defense_audio_2.5x_en.mp3"
OUT_MP4 = FINAL_ROOT / "final_defense_video_en.mp4"
TRANSCRIPT_MD = FINAL_ROOT / "final_defense_transcript_en.md"
README_MD = FINAL_ROOT / "README.md"

VOICE = "en-US-AriaNeural"
RATE = "+0%"
SLIDE_PAUSE_1_3X_SEC = 0.65

ALLOWED_UPPER_LEXICON = {"CPU", "CPUs", "GPU", "GPUs", "PhD", "AI", "OS", "IO"}


def clean_for_tts(raw_sentence: str) -> str:
    """
    Convert a display sentence into natural, humane neural TTS text with:
      1. Preserved '?' intonation for spoken questions and '.' for statements.
      2. Natural spoken pronunciations for pronounceable capital-letter acronyms
         (GEMM -> 'gem', HOTL -> 'hottle', PELT -> 'pelt', CuTe -> 'cute',
          CUTLASS -> 'cutlass', DRAM -> 'D-ram', ISCA -> 'iska', MEMSYS -> 'mem-sis',
          BERTI -> 'berti', SASS -> 'sass', DEPBAR -> 'dep-bar', etc.).
      3. Clean letter-spacing for true initialisms (LRU -> 'L R U', TMA -> 'T M A',
         MSHRs -> 'M S H Rs', CTA -> 'C T A', SMSP -> 'S M S P', etc.).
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
        (r"\bType\s+III\b", "Type three"),
        (r"\bType\s+II\b", "Type two"),
        (r"\bType\s+I\b", "Type one"),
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
        (r"\bSPEC\s+CPU2017\b", "Speck CPU twenty-seventeen"),
        (r"\bSPEC\s+2017\b", "Speck twenty-seventeen"),
        (r"\bSPEC17\b", "Speck seventeen"),
        (r"\bMEMSYS\s+2023\b", "Mem-sis twenty twenty-three"),
        (r"\bMICRO\s+2025\b", "micro twenty twenty-five"),
        (r"\bSOL-ExecBench\b", "sol exec-bench"),
        (r"\bBAR\.SYNC\b", "bar-sink"),
        (r"\bDEPBAR\.LE\b", "dep-bar dot L E"),
        (r"\bdot-EF\b", "dot E F"),
        (r"(\d),(\d{3})\b", r"\1\2"),
        (r"([0-9]+\.[0-9]+)x\b", r"\1 times"),
        (r"([0-9]+)x\b", r"\1 times"),
        (r"(\d)\.(\d)", r"\1 point \2"),
        (r"([0-9]+)-fold\b", r"\1 fold"),
    ]
    for pat, rep in dotted_fixes:
        text = re.sub(pat, rep, text)

    word_fixes = [
        # Compound V6 locality & volume-clock terms (before component acronyms)
        (r"\bHRD-HOTL\b", "H R D hottle"),
        (r"\bHRD–HOTL\b", "H R D hottle"),
        (r"\bdelta-V\b", "delta V"),
        # Pronounceable acronyms -> natural phonetic words
        (r"\bGEMMs\b", "gems"),
        (r"\bGEMM\b", "gem"),
        (r"\bHOTL-guided\b", "hottle-guided"),
        (r"\bHOTL\b", "hottle"),
        (r"\bAR1-PELT\b", "A R one pelt"),
        (r"\bAR1\b", "A R one"),
        (r"\bPELT\b", "pelt"),
        (r"\bCuTe\b", "cute"),
        (r"\bCUTLASS\b", "cutlass"),
        (r"\bXOR\b", "ex-or"),
        (r"\bSASS\b", "sass"),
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
        (r"\bFLOPS\b", "flops"),
        (r"\bASIM\b", "A-sim"),
        (r"\bZSim\b", "Z-sim"),
        (r"\bSMARTS\b", "smarts"),
        (r"\bARM\b", "arm"),
        (r"\bMICRO\b", "micro"),
        (r"\bISCA\b", "iska"),
        (r"\bASPLOS\b", "asplos"),
        (r"\bMEMSYS\b", "mem-sis"),
        (r"\bTACO\b", "taco"),
        (r"\bTCAD\b", "T-cad"),
        (r"\bICCD\b", "I C C D"),
        (r"\bASP-DAC\b", "A S P dack"),
        (r"\bISPASS\b", "is-pass"),
        (r"\bSPEC\b", "speck"),
        (r"\bGAP\b", "gap"),
        (r"\bNAS\b", "nass"),
        (r"\bPARSEC\b", "par-seck"),
        (r"\bBERTI\b", "berti"),
        (r"\bSAITS\b", "sates"),
        (r"\bMESI\b", "messy"),
        (r"\bTAGE\b", "tage"),
        (r"\bMOESI\b", "moesy"),
        (r"\bGANs\b", "gans"),
        (r"\bGAN\b", "gan"),
        (r"\bRISC-V\b", "risk five"),
        (r"\bRISC\b", "risk"),
        (r"\bCISC\b", "sisk"),
        (r"\bDEPBAR\b", "dep-bar"),
        # Simulator, model & benchmark proper names
        (r"\bGigaThread\b", "Giga-Thread"),
        (r"\bStage\s+2a\b", "Stage two A"),
        (r"\bStage\s+2b\b", "Stage two B"),
        (r"\bFlashAttention\b", "Flash Attention"),
        (r"\bFlashInfer\b", "Flash Infer"),
        (r"\bRMSNorm\b", "R M S norm"),
        (r"\bSiLU\b", "sigh-loo"),
        (r"\bFR-FCFS\b", "F R F C F S"),
        (r"\bFCFS\b", "F C F S"),
        (r"\bL2XBar\b", "L-two crossbar"),
        (r"\bDRAMCtrl\b", "D-ram controller"),
        (r"\bTrafficGen\b", "Traffic-Gen"),
        (r"\bTraceCPU\b", "Trace CPU"),
        (r"\bPcCountTracker\b", "P C count tracker"),
        (r"\bSkyLakeCPU\b", "Sky-Lake CPU"),
        (r"\bSkyLake\b", "Sky-Lake"),
        (r"\bIADD3\b", "I add three"),
        (r"\bSTLB\b", "S T L B"),
        (r"\bL2C\b", "L-two C"),
        (r"\bBIC\b", "B I C"),
        (r"\bLDV\b", "L D V"),
        (r"\bJVM\b", "J V M"),
        (r"\bSM86\b", "S M eighty-six"),
        (r"\bSM120\b", "S M one-twenty"),
        (r"\bAPE\b", "A P E"),
        (r"\bOLS\b", "O L S"),
        (r"\bSDP\b", "S D P"),
        (r"\bSPEC06\b", "Speck oh-six"),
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
        (r"\bSimNet\b", "Sim-Net"),
        (r"\bConcorde\b", "concord"),
        (r"\bBarrierPoint\b", "Barrier-Point"),
        (r"\bSimPoint\b", "Sim-Point"),
        (r"\bLoopPoint\b", "Loop-Point"),
        (r"\bGPGPU-Sim\b", "G P G P U sim"),
        (r"\bMGPUSim\b", "M G P U sim"),
        (r"\bAccel-Sim\b", "Accel Sim"),
        (r"\bNVArchSim\b", "N V arch sim"),
        (r"\bNVBit\b", "N V bit"),
        (r"\bgem5's\b", "gem-five's"),
        (r"\bgem5\b", "gem-five"),
        (r"\bChampSim's\b", "Champ-Sim's"),
        (r"\bChampSim\b", "Champ-Sim"),
        (r"\bRamulator\b", "ramulator"),
        (r"\bOpenMP\b", "Open M P"),
        (r"\bPyTorch\b", "Pie-Torch"),
        (r"\bdeepsjeng\b", "deep-sheng"),
        # Hardware & OS initialisms
        (r"\bPHP\b", "P H P"),
        (r"\bROBs\b", "R O Bs"),
        (r"\bROB\b", "R O B"),
        (r"\bMSHRs\b", "M S H Rs"),
        (r"\bMSHR\b", "M S H R"),
        (r"\bMAEs\b", "M A Es"),
        (r"\bMAE\b", "M A E"),
        (r"\bCTAs\b", "C T As"),
        (r"\bCTA\b", "C T A"),
        (r"\bGPCs\b", "G P Cs"),
        (r"\bGPC\b", "G P C"),
        (r"\bSMSPs\b", "S M S Ps"),
        (r"\bSMSP\b", "S M S P"),
        (r"\bIDs\b", "I Ds"),
        (r"\bID\b", "I D"),
        (r"\bCGGTY\b", "C G G T Y"),
        (r"\bRFCs\b", "R F Cs"),
        (r"\bRFC\b", "R F C"),
        (r"\bMIO\b", "M I O"),
        (r"\bPDES\b", "P D E S"),
        (r"\bCDFs\b", "C D Fs"),
        (r"\bCDF\b", "C D F"),
        (r"\bIPs\b", "I Ps"),
        (r"\bIP\b", "I P"),
        (r"\bICs\b", "I Cs"),
        (r"\bIC\b", "I C"),
        (r"\bSemanticBBV\b", "Semantic B B V"),
        (r"\bBBVs\b", "B B Vs"),
        (r"\bBBV\b", "B B V"),
        (r"\b1D-TV\b", "one-D T V"),
        (r"\bTV\b", "T V"),
        (r"\bL1TEX\b", "L-one-tex"),
        (r"\bL1D\b", "L-one D"),
        (r"\bL1I\b", "L-one I"),
        (r"\bL0\b", "L-zero"),
        (r"\bL1\b", "L-one"),
        (r"\bL2\b", "L-two"),
        (r"\bL3\b", "L-three"),
        (r"\bTLB-miss\b", "T L B miss"),
        (r"\bTLBs\b", "T L Bs"),
        (r"\bTLB\b", "T L B"),
        (r"\bMRCs\b", "M R Cs"),
        (r"\bMRC\b", "M R C"),
        (r"\bexact-LRU\b", "exact L R U"),
        (r"\bLRU\b", "L R U"),
        (r"\bMRU\b", "M R U"),
        (r"\bHRDs\b", "H R Ds"),
        (r"\bHRD\b", "H R D"),
        (r"\bSTM\b", "S T M"),
        (r"\bSPP\b", "S P P"),
        (r"\bIPC\b", "I P C"),
        (r"\bTMA\b", "T M A"),
        (r"\bNCU\b", "N C U"),
        (r"\bLLCs\b", "L L Cs"),
        (r"\bLLC\b", "L L C"),
        (r"\bGCC\b", "G C C"),
        (r"\bLU\b", "L-U"),
        (r"\bISAs\b", "I S As"),
        (r"\bISA\b", "I S A"),
        (r"\bpre-RTL\b", "pre R T L"),
        (r"\bPre-RTL\b", "Pre R T L"),
        (r"\bRTL\b", "R T L"),
        (r"\bFPGAs\b", "F P G As"),
        (r"\bFPGA\b", "F P G A"),
        (r"\bSOL\b", "sol"),
        (r"\bBOS\b", "B O S"),
        (r"\bEOS\b", "E O S"),
        (r"\bEP\b", "E-P"),
        (r"\bFT\b", "F-T"),
        (r"\bCG\b", "C-G"),
        (r"\bcross-SM\b", "cross S M"),
        (r"\bSMs\b", "S Ms"),
        (r"\bSM\b", "S M"),
        (r"\bBF16\b", "B F sixteen"),
        (r"\bFP32\b", "F P thirty-two"),
        (r"\bINT32\b", "int thirty-two"),
        (r"\bFP16\b", "F P sixteen"),
        (r"\bFP8\b", "F P eight"),
        (r"\bFP4\b", "F P four"),
        (r"\bALUs\b", "A L Us"),
        (r"\bALU\b", "A L U"),
        (r"\bFMAs\b", "F M As"),
        (r"\bFMA\b", "F M A"),
        (r"\bSFUs\b", "S F Us"),
        (r"\bSFU\b", "S F U"),
        (r"\bLSQ\b", "L S Q"),
        (r"\bRFO\b", "R F O"),
        (r"\bCNNs\b", "C N Ns"),
        (r"\bCNN\b", "C N N"),
        (r"\bLDGSTS\b", "L D G S T S"),
        (r"\bLDSM\b", "L D S M"),
        (r"\bHMMA\b", "H M M A"),
        (r"\bDDR3\b", "D D R three"),
        (r"\bDDR4\b", "D D R four"),
        (r"\bDDR5\b", "D D R five"),
        (r"\bGDDR7\b", "G D D R seven"),
        (r"\bGDDR6X\b", "G D D R six X"),
        (r"\bGDDR\b", "G D D R"),
        (r"\bGPT-2's\b", "G P T two's"),
        (r"\bGPT-2\b", "G P T two"),
        (r"\bGPT\b", "G P T"),
        (r"\bVAEs\b", "V A Es"),
        (r"\bVAE\b", "V A E"),
        (r"\bA100\b", "A one-hundred"),
        (r"\bH100\b", "H one-hundred"),
        (r"\bRTX\b", "R T X"),
        (r"\b3090\s+Ti\b", "thirty-ninety T I"),
        (r"\b3090\b", "thirty-ninety"),
        (r"\b5090\b", "fifty-ninety"),
        (r"\b4090\b", "forty-ninety"),
        (r"\bPC-plus-address\b", "P C plus address"),
        (r"\bPCs\b", "P Cs"),
        (r"\bPC\b", "P C"),
        (r"\bRDs\b", "R Ds"),
        (r"\bRD\b", "R D"),
        (r"\bACM\b", "A C M"),
        (r"\bIEEE\b", "I triple E"),
        (r"\bOS\b", "O S"),
        (r"\bSPMD\b", "S P M D"),
        (r"\bGAM\b", "G A M"),
        (r"\bPTS\b", "P T S"),
        (r"\bCPD\b", "C P D"),
        (r"\bPLRU\b", "P L R U"),
        (r"\bSRRIP\b", "S R R I P"),
        (r"\bMPKI\b", "M P K I"),
        (r"\bDTLB\b", "D T L B"),
        (r"\bITLB\b", "I T L B"),
        (r"\bDSE\b", "D S E"),
        (r"\bPMU\b", "P M U"),
        (r"\bGTO\b", "G T O"),
        (r"\bWEST\b", "west"),
        (r"\bGSLs\b", "G S Ls"),
        (r"\bGSL\b", "G S L"),
        (r"\bCPI\b", "C P I"),
        (r"\bNPB\b", "N P B"),
        (r"\bKV\b", "K V"),
        (r"\bNVFP4\b", "N V F P four"),
        (r"\bSTG\b", "S T G"),
        (r"\bLDG\b", "L D G"),
        (r"\bLLM\b", "L L M"),
        (r"\bDMA\b", "D M A"),
        (r"\bKVM\b", "K V M"),
        (r"\bROI\b", "R O I"),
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


def verify_tts_expansions() -> dict[int, list[str]]:
    assert TOTAL_PAGES == 100, f"Expected TOTAL_PAGES == 100, got {TOTAL_PAGES}"
    validate_all_scripts()
    tts_sents_map: dict[int, list[str]] = {}
    unmapped: set[str] = set()
    for page in range(1, TOTAL_PAGES + 1):
        sents = [s.strip() for s in SENT_SPLIT_RE.split(POLISHED_SCRIPTS[page]) if s.strip()]
        cleaned_sents = []
        for s in sents:
            cs = clean_for_tts(s)
            for tok in re.findall(r"\b[A-Z]{2,}s?\b", cs):
                if tok not in ALLOWED_UPPER_LEXICON:
                    unmapped.add(f"Page {page}: {tok} (in '{cs}')")
            cleaned_sents.append(cs)
        tts_sents_map[page] = cleaned_sents

    if unmapped:
        sample = "\n  ".join(sorted(unmapped)[:20])
        raise AssertionError(f"Unmapped uppercase tokens in POLISHED_SCRIPTS:\n  {sample}")
    print(
        f"[TTS Lexicon OK] {TOTAL_PAGES}/{TOTAL_PAGES} polished slide scripts verified "
        f"with zero unmapped acronyms."
    )
    return tts_sents_map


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


def ensure_preview_pngs() -> list[Path]:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    pngs = sorted(PREVIEW_DIR.glob("slide-*.png"))
    pdf_mtime = OUT_PDF.stat().st_mtime if OUT_PDF.exists() else 0.0
    if len(pngs) == TOTAL_PAGES and all(p.stat().st_mtime >= pdf_mtime for p in pngs):
        return pngs
    print("[Preview] Rasterizing final_defense_slides.pdf at 305 DPI...")
    for old_png in PREVIEW_DIR.glob("slide*.png"):
        old_png.unlink()
    subprocess.run(
        [
            "pdftoppm",
            "-f",
            "1",
            "-l",
            str(TOTAL_PAGES),
            "-png",
            "-r",
            "305",
            str(OUT_PDF),
            str(PREVIEW_DIR / "slide"),
        ],
        check=True,
    )
    pngs = sorted(PREVIEW_DIR.glob("slide-*.png"))
    if len(pngs) != TOTAL_PAGES:
        raise RuntimeError(f"Expected {TOTAL_PAGES} preview PNGs, got {len(pngs)}")
    return pngs


async def _synth_single_utterance(text: str, out_mp3: Path, digest_tag: str) -> None:
    import edge_tts

    tmp_raw = TTS_CACHE_DIR / f"{digest_tag}.raw.mp3"
    last_err: Exception | None = None
    for attempt in range(1, 9):
        try:
            comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
            await asyncio.wait_for(comm.save(str(tmp_raw)), timeout=30.0)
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
                await asyncio.sleep(0.25)
                return
        except Exception as exc:
            last_err = exc
            tmp_raw.unlink(missing_ok=True)
            await asyncio.sleep(min(2.5 * attempt, 12.0))
    raise RuntimeError(f"TTS failed after 8 attempts for '{text[:60]}...': {last_err}")


async def synth_slide(page: int, cleaned_sents: list[str], sem: asyncio.Semaphore) -> Path:
    import edge_tts

    tts_text = " ".join(cleaned_sents)
    digest = hashlib.sha256(f"{VOICE}|{RATE}|{tts_text}".encode("utf-8")).hexdigest()[:24]
    cached_mp3 = TTS_CACHE_DIR / f"{digest}.mp3"
    slide_mp3 = SLIDE_AUDIO_DIR / f"slide_{page:03d}.mp3"

    if not (cached_mp3.exists() and cached_mp3.stat().st_size > 512):
        tmp_raw = TTS_CACHE_DIR / f"{digest}.raw.mp3"
        async with sem:
            if len(cleaned_sents) <= 1:
                await _synth_single_utterance(tts_text, cached_mp3, digest)
            else:
                synthesized_whole = False
                for attempt in range(1, 6):
                    try:
                        comm = edge_tts.Communicate(tts_text, voice=VOICE, rate=RATE)
                        await asyncio.wait_for(comm.save(str(tmp_raw)), timeout=40.0)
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
                            await asyncio.sleep(0.08)
                            synthesized_whole = True
                            break
                    except Exception:
                        tmp_raw.unlink(missing_ok=True)
                        await asyncio.sleep(min(2.5 * attempt, 10.0))

                if not synthesized_whole:
                    pause_sent = TTS_CACHE_DIR / f"{digest}.sentgap.mp3"
                    make_silence_mp3(pause_sent, 0.16)
                    part_files: list[Path] = []
                    for idx, s in enumerate(cleaned_sents):
                        s_mp3 = TTS_CACHE_DIR / f"{digest}.s{idx}.mp3"
                        await _synth_single_utterance(s, s_mp3, f"{digest}.s{idx}")
                        if idx > 0:
                            part_files.append(pause_sent)
                        part_files.append(s_mp3)
                    concat_list = TTS_CACHE_DIR / f"{digest}.sentlist.txt"
                    concat_list.write_text(
                        "".join(f"file '{p.resolve()}'\n" for p in part_files),
                        encoding="utf-8",
                    )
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
                    pause_sent.unlink(missing_ok=True)
                    for p in part_files:
                        p.unlink(missing_ok=True)

    cached_1_3x_mp3 = TTS_CACHE_DIR / f"{digest}.1_3x.mp3"
    if not (cached_1_3x_mp3.exists() and cached_1_3x_mp3.stat().st_size > 512):
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(cached_mp3),
                "-filter:a", "atempo=1.3",
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                str(cached_1_3x_mp3),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

    if not slide_mp3.exists() or slide_mp3.read_bytes() != cached_1_3x_mp3.read_bytes():
        slide_mp3.write_bytes(cached_1_3x_mp3.read_bytes())
    if page % 15 == 0 or page == TOTAL_PAGES:
        print(f"      Synthesized Slide {page:03d}/{TOTAL_PAGES} (1.3X)", flush=True)
    return slide_mp3


def update_transcript_timestamps(
    timings: list[dict], dur_1_3x: float, vid_dur: float
) -> None:
    if len(timings) != TOTAL_PAGES:
        raise RuntimeError(f"Expected {TOTAL_PAGES} timings, got {len(timings)}")

    preamble_lines = [
        "# Unified PhD Thesis Defense Verbatim Transcript (Complete Dissertation: Opening + Part I (`GPUsim`) + Part II (`Tab-RD`) + Part III (`VitaBeta`) + Synthesis & Closing)",
        "",
        f"- **Whole Final Slide PDF (`{TOTAL_PAGES}` formal + `{APPENDIX_PAGES}` appendix = `{TOTAL_PAGES + APPENDIX_PAGES}` pages)**: [`final_defense_slides.pdf`](./final_defense_slides.pdf)",
        f"- **Whole Final Video (`1920x1080`, Subtitle-Free `16:9`, `1.3X` Audio, `{format_mmss(vid_dur)}`)**: [`final_defense_video_en.mp4`](./final_defense_video_en.mp4)",
        f"- **Primary Defense Audio — `1.3X` Speed (`{format_mmss(dur_1_3x)}`, `{dur_1_3x:.1f}s`)**: [`final_defense_audio_1.3x_en.mp3`](./final_defense_audio_1.3x_en.mp3)",
        f"- **Voice & Video Sync**: `{VOICE}` synthesized and embedded at `1.3X` pace (`{SLIDE_PAUSE_1_3X_SEC:.2f}s` slide transitions; timestamps below match `final_defense_video_en.mp4` and `final_defense_audio_1.3x_en.mp3`)",
        "",
        "---",
        "",
    ]

    out_lines = list(preamble_lines)
    for idx, tm in enumerate(timings, start=1):
        part, hdr_title = SLIDE_HEADERS[idx]
        ts_str = f"{format_mmss(tm['start_sec'])} - {format_mmss(tm['end_sec'])}"
        out_lines.append(f"## PDF Page {idx} ({part}) — {hdr_title} [`{ts_str}`, `{tm['duration_sec']:.1f}s`]")
        out_lines.append("")
        out_lines.append(POLISHED_SCRIPTS[idx])
        out_lines.append("")

    TRANSCRIPT_MD.write_text("\n".join(out_lines).rstrip() + "\n", encoding="utf-8")
    print(
        f"      Updated {TRANSCRIPT_MD.name} with {TOTAL_PAGES} canonical headers "
        f"and synchronized 1.3X timestamps.",
        flush=True,
    )


async def rebuild_all(tts_sents_map: dict[int, list[str]]) -> None:
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    SLIDE_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    expected_slide_names = {f"slide_{page:03d}.mp3" for page in range(1, TOTAL_PAGES + 1)}
    for stale_mp3 in SLIDE_AUDIO_DIR.glob("slide_*.mp3"):
        if stale_mp3.name not in expected_slide_names:
            stale_mp3.unlink(missing_ok=True)
    for extra_mp3 in (OUT_MP3_1X, OUT_MP3_1_5X, OUT_MP3_2_5X):
        extra_mp3.unlink(missing_ok=True)
    pngs = ensure_preview_pngs()

    print(
        f"[1/4] Synthesizing 1.3X neural TTS audio ({VOICE}) for all {TOTAL_PAGES} slide scripts...",
        flush=True,
    )
    sem = asyncio.Semaphore(6)
    slide_mp3s = await asyncio.gather(
        *(synth_slide(page, tts_sents_map[page], sem) for page in range(1, TOTAL_PAGES + 1))
    )

    pause_mp3 = AUDIO_DIR / "_pause_1_3x.mp3"
    pause_dur = make_silence_mp3(pause_mp3, SLIDE_PAUSE_1_3X_SEC)

    print(
        f"[2/4] Concatenating {TOTAL_PAGES} 1.3X slide MP3s into {OUT_MP3_1_3X.name} (1.3X)...",
        flush=True,
    )
    audio_concat = AUDIO_DIR / "_main_audio_concat.txt"
    ac_lines = []
    timings = []
    cur_t = 0.0
    for idx, mp3_p in enumerate(slide_mp3s):
        d = get_audio_duration(mp3_p)
        timings.append(
            {
                "page": idx + 1,
                "mp3": mp3_p,
                "duration_sec": d,
                "start_sec": cur_t,
                "end_sec": cur_t + d,
            }
        )
        ac_lines.append(f"file '{mp3_p}'")
        if idx + 1 < len(slide_mp3s):
            ac_lines.append(f"file '{pause_mp3}'")
            cur_t += d + pause_dur
        else:
            cur_t += d
    audio_concat.write_text("\n".join(ac_lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(audio_concat),
            "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            str(OUT_MP3_1_3X),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    audio_concat.unlink(missing_ok=True)
    pause_mp3.unlink(missing_ok=True)

    dur_1_3x = get_audio_duration(OUT_MP3_1_3X)
    print(f"      Built {OUT_MP3_1_3X.name} (1.3X): {format_mmss(dur_1_3x)} ({dur_1_3x:.1f}s)", flush=True)

    print(f"[3/4] Muxing 1920x1080 16:9 subtitle-free video ({OUT_MP4.name}) with 1.3X audio...", flush=True)
    vid_concat = AUDIO_DIR / "_main_video_ffconcat.txt"
    vc_lines = ["ffconcat version 1.0"]
    for idx, (tm, png_p) in enumerate(zip(timings, pngs)):
        seg_dur = tm["duration_sec"] + (pause_dur if idx + 1 < len(timings) else 0.0)
        vc_lines.append(f"file '{png_p}'")
        vc_lines.append(f"duration {seg_dur:.4f}")
    vc_lines.append(f"file '{pngs[-1]}'")
    vid_concat.write_text("\n".join(vc_lines) + "\n", encoding="utf-8")

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(vid_concat),
            "-i", str(OUT_MP3_1_3X),
            "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
            "-r", "24",
            "-c:v", "libx264", "-preset", "fast", "-tune", "stillimage", "-crf", "19",
            "-c:a", "aac", "-b:a", "128k",
            "-sn",
            "-t", f"{dur_1_3x:.3f}",
            str(OUT_MP4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    vid_concat.unlink(missing_ok=True)
    vid_dur = get_audio_duration(OUT_MP4)
    print(
        f"      Built {OUT_MP4.name} (1920x1080 subtitle-free 16:9, 1.3X audio): "
        f"{format_mmss(vid_dur)} ({vid_dur:.1f}s)",
        flush=True,
    )

    print("[4/4] Synchronizing transcript timestamps...", flush=True)
    update_transcript_timestamps(timings, dur_1_3x, vid_dur)


def main() -> None:
    tts_sents_map = verify_tts_expansions()
    if "--lint-only" in sys.argv:
        return
    asyncio.run(rebuild_all(tts_sents_map))


if __name__ == "__main__":
    main()
