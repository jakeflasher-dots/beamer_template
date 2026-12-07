#!/usr/bin/env python3
"""
Deterministic Modular Beamer Generator for the PhD Final Defense Overhaul:
  - `slides/00_opening.tex`           (Pages 1..12, Slides 0..11)
  - `slides/01_gpusim.tex`            (Pages 13..58, Slides 12..57)
  - `slides/02_tabrd.tex`             (Pages 59..83, Slides 58..82)
  - `slides/03_vitabeta.tex`          (Pages 84..109, Slides 83..108)
  - `slides/04_synthesis_closing.tex` (Pages 110..113, Slides 109..112)
  - `slides/appendix/part0_migrated_main.tex` (Pages 149..181, M-01..M-33)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import SLIDE_MANIFEST, SlideSpec  # noqa: E402

FINAL_ROOT = Path(__file__).resolve().parents[2]
SLIDES_DIR = FINAL_ROOT / "slides"
PRES_ROOT = FINAL_ROOT.parent


@dataclass(frozen=True)
class MigratedSlide:
    code: str          # "M-01" .. "M-33"
    target: str        # "M01" .. "M33"
    tag: str           # Section tag label
    color: str         # Index pill color
    title: str         # Frame title & index description
    ret_page: int      # Main-deck PDF page (1..113)
    ret_slide: int     # Main-deck numbered slide (1..112)
    pdf_path: str      # Absolute vector PDF path


MIGRATED_MAIN_SLIDES: tuple[MigratedSlide, ...] = (
    # Opening (M-01)
    MigratedSlide("M-01", "M01", "OVERVIEW ARCHIVE", "hkustnavy",
                  r"Extended Formula \& Locality Trilogy Architecture Map",
                  12, 11, f"{PRES_ROOT}/tabrd_opening/figures/fig_front_mainline2.pdf"),
    # Part I: GPUsim (M-02 .. M-15)
    MigratedSlide("M-02", "M02", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Full SIMT GPU vs.\ Out-of-Order CPU Pipeline Comparison",
                  24, 23, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_01e_gpu_vs_ooo_cpu.pdf"),
    MigratedSlide("M-03", "M03", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Pre-Volta Lockstep Masking vs.\ Post-Volta Per-Thread Register File",
                  22, 21, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_06_post_volta_sm.pdf"),
    MigratedSlide("M-04", "M04", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Theoretical Origins: Chandy-Misra PDES \& Mattson/HOTL Locality",
                  25, 24, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_02b_idea_origins.pdf"),
    MigratedSlide("M-05", "M05", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"State-of-the-Art GPU Simulator Taxonomy \& Feature Matrix",
                  26, 25, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_04_sota_taxonomy.pdf"),
    MigratedSlide("M-06", "M06", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Three-Panel Cycle-Stepped vs.\ Next-Event SM Simulator Loops",
                  27, 26, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_09_simulator_loops.pdf"),
    MigratedSlide("M-07", "M07", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Complete Five-Class Shared-L2 Latency \& Lookahead Table",
                  31, 30, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_10_causal_lookahead.pdf"),
    MigratedSlide("M-08", "M08", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Shared-Memory Bank Conflict Geometry \& \texttt{CuTe} Tensor Layouts",
                  43, 42, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_12_cute_geometry.pdf"),
    MigratedSlide("M-09", "M09", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Algebraic $\mathbb{F}_2$ XOR Shared-Memory Bank Swizzling",
                  43, 42, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_12b_f2_xor_swizzle.pdf"),
    MigratedSlide("M-10", "M10", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Consolidated Four-Panel Sectored L1/L2 \& Async \texttt{TMA} Reference",
                  43, 42, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_14_sectored_mechanisms.pdf"),
    MigratedSlide("M-11", "M11", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Worked Six-Bundle Sectored \texttt{HOTL} Histogram Closure Audit",
                  53, 52, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_20_hotl_worked_closure.pdf"),
    MigratedSlide("M-12", "M12", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Sectored Cache Locality Ablation Study (\texttt{SM86} \& \texttt{SM120})",
                  57, 56, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_23_ablation.pdf"),
    MigratedSlide("M-13", "M13", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Hardware Calibration \& \texttt{NVBit} Reconciliation Ablation",
                  57, 56, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_23b_hw_ablation.pdf"),
    MigratedSlide("M-14", "M14", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Full 625-Workload Scatter Parity \& Error CDF Distributions",
                  57, 56, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_25_parity_cdf.pdf"),
    MigratedSlide("M-15", "M15", r"CH.\ 3 \texttt{GPUSIM} ARCHIVE", "micsteal",
                  r"Per-Suite Accuracy Breakdown Across All Six GPU Benchmark Suites",
                  57, 56, f"{PRES_ROOT}/gpusim_opening/figures/fig_ch5_26_suites_scope.pdf"),
    # Part II: Tab-RD (M-16 .. M-17)
    MigratedSlide("M-16", "M16", r"CH.\ 4 \texttt{TAB-RD} ARCHIVE", "micshl",
                  r"Autoregressive Token-Count \& Training Overhead of \texttt{Tab-Base}",
                  66, 65, f"{PRES_ROOT}/tabrd_opening/figures/fig_open_08.pdf"),
    MigratedSlide("M-17", "M17", r"CH.\ 4 \texttt{TAB-RD} ARCHIVE", "micshl",
                  r"End-to-End \texttt{Tab-RD} Synthesis, 2-Way Selector \& Page Hashing",
                  80, 79, f"{PRES_ROOT}/tabrd_opening/figures/fig_open_14.pdf"),
    # Part III: VitaBeta (M-18 .. M-33)
    MigratedSlide("M-18", "M18", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Three-Generation CPU Sampling: \texttt{SimPoint}, \texttt{LoopPoint} \& \texttt{VitaBeta}",
                  86, 85, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_03.pdf"),
    MigratedSlide("M-19", "M19", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Preliminary Study 1: Why Instruction Filtering Stalls Below $1.08\times$",
                  90, 89, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_08.pdf"),
    MigratedSlide("M-20", "M20", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Preliminary Study 2: Why 1M Snippets Suffer $26.4\%$ Cold LLC Error",
                  91, 90, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_09.pdf"),
    MigratedSlide("M-21", "M21", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Methodological Origins: Masked Sequence Imputation \& Trend Cuts",
                  93, 92, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_05.pdf"),
    MigratedSlide("M-22", "M22", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Complete 12-D Stage-1 Locality Feature Schema \& Z-Score Alignment",
                  97, 96, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_13.pdf"),
    MigratedSlide("M-23", "M23", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Cross-Window Reuse Consistency \& Linear-Time Stall Recovery",
                  97, 96, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_14.pdf"),
    MigratedSlide("M-24", "M24", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Stage 2a Architecture: Self-Supervised Pre-Trained \texttt{ImputeFormer}",
                  98, 97, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_15.pdf"),
    MigratedSlide("M-25", "M25", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Stage 2b Architecture: Exact $\mathcal{O}(L)$ 1D Total-Variation Solver",
                  98, 97, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_16.pdf"),
    MigratedSlide("M-26", "M26", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Stage 3 Five-Tuple Prefix-Sum \& \texttt{AR(1)-PELT} Dynamic Programming",
                  100, 99, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_17.pdf"),
    MigratedSlide("M-27", "M27", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Cross-Suite Zero-Retraining Transferability \& Break-Even Curve",
                  103, 102, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_20.pdf"),
    MigratedSlide("M-28", "M28", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Eight-Model Sequence Backbone \& Changepoint Detector Matrix",
                  103, 102, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_21.pdf"),
    MigratedSlide("M-29", "M29", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Single-Core Error Quartile Boxplots Across 126 Traces ($2\times$--$10\times$)",
                  104, 103, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_22a.pdf"),
    MigratedSlide("M-30", "M30", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Per-Suite Single-Core IPC \& Miss-Rate Breakdown Across Four Suites",
                  104, 103, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_22b.pdf"),
    MigratedSlide("M-31", "M31", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Hardware Prefetcher Mechanisms (\texttt{BERTI}, \texttt{Bingo}, \texttt{SPP}) \& Profiling",
                  105, 104, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_23.pdf"),
    MigratedSlide("M-32", "M32", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Multi-Level L1D \& L2 Cache Capacity Sensitivity Curves",
                  105, 104, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_25.pdf"),
    MigratedSlide("M-33", "M33", r"CH.\ 5 \texttt{VITABETA} ARCHIVE", "micsblue",
                  r"Cloud Server Workloads (\texttt{Nginx}, \texttt{Redis}, \texttt{RocksDB}) \& Savings",
                  108, 107, f"{PRES_ROOT}/vitabeta_opening/figures/fig_vb_ch4_26.pdf"),
)

assert len(MIGRATED_MAIN_SLIDES) == 33


THANKYOU_AND_REFS_TEX = r"""
% ---------------------------------------------------------------------------
% Closing Slide 1 (Page 112, Slide 111 / 112): Thank You + Full 6-Paper PhD Record
% ---------------------------------------------------------------------------
\SetSectionTag{CONCLUSION\quad$\cdot$\quad PUBLICATIONS}
\begin{frame}[plain]
  \hypertarget{main:p112}{}
  \begin{tikzpicture}[remember picture,overlay]
    \fill[white] (current page.south west) rectangle (current page.north east);
    \fill[hkustnavy] (current page.south west) rectangle ([xshift=3.2mm]current page.north west);
    \fill[micsorange] ([xshift=3.2mm]current page.south west) rectangle ([xshift=4.4mm]current page.north west);

    \node[anchor=north west, inner sep=0pt] at ([xshift=9.6mm,yshift=-3.9mm]current page.north west) {%
      \includegraphics[height=6.6mm]{\ThreeLogoStrip}%
    };
    \node[
      anchor=east,
      rounded corners=2.0pt,
      fill=micsslatesoft,
      draw=micsborder,
      line width=0.42pt,
      inner xsep=4.8pt,
      inner ysep=2.0pt,
      font=\sffamily\bfseries\fontsize{6.1pt}{7.3pt}\selectfont,
      text=hkustnavy
    ] at ([xshift=-6.5mm,yshift=-7.2mm]current page.north east) {%
      \textcolor{micsorange}{$\bullet$}\hspace{2.4pt}PhD Thesis Defense\enspace$\cdot$\enspace HKUST \& HKUST(GZ)%
    };

    \draw[micsborder, line width=0.45pt]
      ([xshift=9.6mm,yshift=-12.0mm]current page.north west) -- ([xshift=-6.5mm,yshift=-12.0mm]current page.north east);

    \node[
      anchor=north west,
      inner sep=0pt,
      text=hkustnavy,
      font=\sffamily\bfseries\fontsize{14.2pt}{16.8pt}\selectfont
    ] at ([xshift=9.6mm,yshift=-13.6mm]current page.north west) {Thank You --- Questions \& Discussion};

    \node[
      anchor=north west,
      inner sep=0pt,
      text=micsink,
      text width=143.9mm,
      align=left,
      font=\sffamily\fontsize{6.15pt}{7.6pt}\selectfont
    ] at ([xshift=9.6mm,yshift=-19.8mm]current page.north west) {%
      \textbf{\color{hkustnavy}Candidate:}\enspace \textbf{Chengao SHI} ({\ttfamily\color{hkustnavy}cshiag@connect.ust.hk})\quad$\cdot$\quad
      \textbf{\color{hkustnavy}Supervisors:}\enspace \textbf{Prof.\ Wei ZHANG} {\color{micsgray}(ECE, HKUST)} \& \textbf{Prof.\ Jiang XU} {\color{micsgray}(MICS, HKUST(GZ))}%
    };

    \node[
      anchor=north west,
      inner sep=0pt,
      text width=143.9mm
    ] at ([xshift=9.6mm,yshift=-25.2mm]current page.north west) {%
      \begin{tcolorbox}[
        enhanced,
        colback=micsslatesoft!65,
        colframe=micsborder!85,
        boxrule=0.40pt,
        borderline west={2.2pt}{0pt}{hkustnavy},
        arc=1.0mm,
        left=2.6mm,right=2.2mm,top=2.0mm,bottom=2.0mm,
        boxsep=0pt,
        before skip=0pt,
        after skip=0pt,
        fontupper=\sffamily\fontsize{6.35pt}{8.15pt}\selectfont\color{micsink}\micsragged
      ]
        {\fontsize{6.95pt}{8.5pt}\selectfont\textbf{\color{hkustnavy}Peer-Reviewed Journal \& Conference Publications:}}\par\vspace{3.0pt}%
        \PubItem[hkustnavy]{1}{\textbf{\color{micshl}Chengao Shi}, Fan Jiang, Zhenguo Liu, Chen Ding, and Jiang Xu, ``Memory Workload Synthesis Using Generative AI,'' in \textit{Proc.\ Int.\ Symp.\ on Memory Systems (MEMSYS)}, Oct.\ 2023, pp.~1--7, doi:~10.1145/3631882.3631889.\ \PubStatusBadge[micshl]{$\bigstar$ Best Paper Award $\cdot$ Part~II / Ch.~4}}\vspace{3.2pt}%
        \PubItem[hkustnavy]{2}{Zhenguo Liu, Fan Jiang, \textbf{\color{micshl}Chengao Shi}, Chen Ding, and Jiang Xu, ``Beyond Clustering: Adaptive-Fidelity Simulation via Program Behavior Memoization,'' \textit{IEEE Trans.\ Comput.-Aided Des.\ (TCAD)}, 2026, doi:~10.1109/TCAD.2026.3734011.\enspace\PubStatusBadge[hkustnavy]{Published}}\vspace{3.2pt}%
        \PubItem[hkustnavy]{3}{Zhenguo Liu, \textbf{\color{micshl}Chengao Shi}, Chen Ding, and Jiang Xu, ``Stop Replacing Simulators: Sensitivity-Guided Interval Selection for Incremental Microarchitecture Design,'' in \textit{Proc.\ 44th IEEE Int.\ Conf.\ on Computer Design (ICCD)}, 2026.\enspace\PubStatusBadge[micsteal]{Accepted}}\vspace{3.2pt}%
        \PubItem[hkustnavy]{4}{Zhenguo Liu, \textbf{\color{micshl}Chengao Shi}, Chen Ding, and Jiang Xu, ``SemanticBBV: A Semantic Signature for Cross-Program Knowledge Reuse in Microarchitecture Simulation,'' in \textit{Proc.\ 31st IEEE/ACM ASP-DAC}, Jan.\ 2026, pp.~362--369.\enspace\PubStatusBadge[hkustnavy]{Published}}%
      \end{tcolorbox}%
    };

    \node[
      anchor=north west,
      inner sep=0pt,
      text width=143.9mm
    ] at ([xshift=9.6mm,yshift=-63.2mm]current page.north west) {%
      \begin{tcolorbox}[
        enhanced,
        colback=micswarmbg!70,
        colframe=micsorange!45,
        boxrule=0.40pt,
        borderline west={2.2pt}{0pt}{micsteal},
        arc=1.0mm,
        left=2.6mm,right=2.2mm,top=2.0mm,bottom=2.0mm,
        boxsep=0pt,
        before skip=0pt,
        after skip=0pt,
        fontupper=\sffamily\fontsize{6.35pt}{8.15pt}\selectfont\color{micsink}\micsragged
      ]
        {\fontsize{6.95pt}{8.5pt}\selectfont\textbf{\color{micsteal!90!black}Submitted First-Author Dissertation Manuscripts:}}\par\vspace{3.0pt}%
        \PubItem[micsteal!90!black]{5}{\textbf{\color{micshl}Chengao Shi}, Zhenguo Liu, Chen Ding, and Jiang Xu, ``Accelerating Architectural Simulation through Phase-Transition-Aware Trace Pruning,'' submitted to \textit{ACM Trans.\ Archit.\ Code Optim.\ (TACO)}, 2026.\enspace\PubStatusBadge[micsteal]{Submitted $\cdot$ Part~III / Ch.~5}}\vspace{3.2pt}%
        \PubItem[micsteal!90!black]{6}{\textbf{\color{micshl}Chengao Shi}, Zhenguo Liu, Chen Ding, and Jiang Xu, ``Next-Event GPU Simulation and Sectored Cache Locality Modeling Across Ampere and Blackwell Architectures,'' submitted to \textit{Proc.\ 54th ACM/IEEE ISCA}, 2027.\enspace\PubStatusBadge[hkustnavy]{Submitted $\cdot$ Part~I / Ch.~3}}%
      \end{tcolorbox}%
    };

    \fill[hkustnavy] (current page.south west) rectangle ([xshift=0.65\paperwidth,yshift=1.2mm]current page.south west);
    \fill[micsorange] ([xshift=0.65\paperwidth]current page.south west) rectangle ([yshift=1.2mm]current page.south east);
    \node[
      anchor=south east,
      rounded corners=1.4pt,
      fill=hkustnavy,
      draw=none,
      text=white,
      inner xsep=4.5pt,
      inner ysep=1.3pt,
      font=\sffamily\bfseries\fontsize{5.6pt}{6.6pt}\selectfont
    ] at ([xshift=-6.5mm,yshift=2.6mm]current page.south east) {\insertframenumber\ / \inserttotalframenumber};
  \end{tikzpicture}
\end{frame}

% ---------------------------------------------------------------------------
% Closing Slide 2 (Page 113, Slide 112 / 112): Dedicated 30-Entry References Page
% ---------------------------------------------------------------------------
\SetSectionTag{REFERENCES}
\begin{frame}[t]{References --- Key Dissertation Bibliography (Chapters~1--5)}
  \hypertarget{main:p113}{}
  \begin{tikzpicture}[remember picture,overlay]
    \draw[micsborder!85, line width=0.45pt]
      ([xshift=80.0mm,yshift=-8.4mm]current page.north west) -- ([xshift=80.0mm,yshift=-79.4mm]current page.north west);

    \node[
      anchor=north west,
      inner sep=0pt,
      text width=74.8mm,
      font=\sffamily\fontsize{4.95pt}{5.72pt}\selectfont,
      text=micsink,
      align=left,
      execute at begin node={\hyphenpenalty=10000\exhyphenpenalty=10000}
    ] at ([xshift=3.6mm,yshift=-8.3mm]current page.north west) {%
      \RefSubGroup[hkustnavy]{Locality \& Reuse Theory \textnormal{\color{micsgray}[1--4]}}%
      \RefItemL{1}{R.\ L.\ Mattson et al., ``Evaluation Techniques for Storage Hierarchies,'' \textit{IBM Systems Journal}, vol.\ 9, no.\ 2, 1970.}%
      \RefItemL{2}{C.\ Ding and Y.\ Zhong, ``Predicting Whole-Program Locality through Reuse Distance Analysis,'' \textit{ACM PLDI}, 2003.}%
      \RefItemL{3}{X.\ Xiang, C.\ Ding, H.\ Luo, and B.\ Bao, ``\texttt{HOTL}: A Higher Order Theory of Locality,'' \textit{ACM ASPLOS}, 2013.}%
      \RefItemL{4}{R.\ K.\ V.\ Maeda et al., ``Fast and Accurate Exploration of Multi-Level Caches Using Hierarchical Reuse Distance,'' \textit{IEEE HPCA}, 2017.}%
      \vspace{1.1pt}%
      \RefSubGroup[hkustnavy]{Tabular Trace Synthesis \& Setup \textnormal{\color{micsgray}[5--9]}}%
      \RefItemL{5}{A.\ Awad and Y.\ Solihin, ``\texttt{STM}: Cloning the Spatial and Temporal Memory Access Behavior,'' \textit{IEEE HPCA}, 2014.}%
      \RefItemL{6}{A.\ V.\ Solatorio and O.\ Dupriez, ``\texttt{REaLTabFormer}: Generating Realistic Relational and Tabular Data using Transformers,'' \textit{arXiv:2302.02041}, 2023.}%
      \RefItemL{7}{C.-K.\ Luk et al., ``\texttt{Pin}: Building Customized Program Analysis Tools with Dynamic Instrumentation,'' \textit{ACM PLDI}, 2005.}%
      \RefItemL{8}{N.\ Binkert et al., ``The \texttt{gem5} Simulator,'' \textit{ACM SIGARCH CAN}, 2011.}%
      \RefItemL{9}{J.\ Bucek et al., ``\texttt{SPEC CPU2017}: Next-Generation Compute Benchmark,'' \textit{ACM ICPE}, 2018.}%
      \vspace{1.1pt}%
      \RefSubGroup[hkustnavy]{CPU Sampling, Simulators \& PELT \textnormal{\color{micsgray}[10--15]}}%
      \RefItemL{10}{T.\ Sherwood et al., ``Automatically Characterizing Large Scale Program Behavior (\texttt{SimPoint}),'' \textit{ACM ASPLOS}, 2002.}%
      \RefItemL{11}{A.\ Sabu et al., ``\texttt{LoopPoint}: Checkpoint-Driven Sampled Simulation for Multi-Threaded Applications,'' \textit{IEEE HPCA}, 2022.}%
      \RefItemL{12}{N.\ Gober et al., ``The Championship Simulator (\texttt{ChampSim}),'' \textit{arXiv:2210.14324}, 2022.}%
      \RefItemL{13}{H.\ Luo et al., ``\texttt{Ramulator 2.0}: A Modern, Modular, and Extensible DRAM Simulator,'' \textit{arXiv:2308.11030}, 2023.}%
      \RefItemL{14}{R.\ Killick, P.\ Fearnhead, and I.\ A.\ Eckley, ``Optimal Detection of Changepoints With a Linear Computational Cost (\texttt{PELT}),'' \textit{JASA}, 2012.}%
      \par\hangindent=4.4mm\hangafter=1\noindent\makebox[4.4mm][l]{\textbf{\color{hkustnavy}[15]}}L.\ Condat, ``A Direct Algorithm for 1-D Total Variation Denoising,'' \textit{IEEE Signal Processing Letters}, vol.\ 20, no.\ 11, 2013.\par%
    };

    \node[
      anchor=north west,
      inner sep=0pt,
      text width=74.8mm,
      font=\sffamily\fontsize{4.95pt}{5.72pt}\selectfont,
      text=micsink,
      align=left,
      execute at begin node={\hyphenpenalty=10000\exhyphenpenalty=10000}
    ] at ([xshift=81.6mm,yshift=-8.3mm]current page.north west) {%
      \RefSubGroup[micsteal]{Sequence Imputation Backbones \textnormal{\color{micsgray}[16--18]}}%
      \RefItemR{16}{T.\ Nie et al., ``\texttt{ImputeFormer}: Low Rankness-Induced Transformers for Spatiotemporal Imputation,'' \textit{ACM KDD}, 2024.}%
      \RefItemR{17}{S.\ Wang et al., ``\texttt{TimeMixer}: Decomposable Multiscale Mixing for Time Series Forecasting,'' \textit{ICLR}, 2024.}%
      \RefItemR{18}{H.\ Wu et al., ``\texttt{TimesNet}: Temporal 2D-Variation Modeling for General Time Series Analysis,'' \textit{ICLR}, 2023.}%
      \vspace{1.1pt}%
      \RefSubGroup[micsteal]{Hardware Data Prefetchers \textnormal{\color{micsgray}[19--21]}}%
      \RefItemR{19}{J.\ Kim et al., ``Path Confidence Based Lookahead Prefetching (\texttt{SPP}),'' \textit{MICRO}, 2016.}%
      \RefItemR{20}{M.\ Bakhshalipour et al., ``\texttt{Bingo} Spatial Data Prefetcher,'' \textit{IEEE HPCA}, 2019.}%
      \RefItemR{21}{A.\ Navarro-Torres et al., ``\texttt{Berti}: An Accurate Local-Delta Data Prefetcher,'' \textit{IEEE/ACM MICRO}, 2022.}%
      \vspace{1.1pt}%
      \RefSubGroup[micsteal]{GPU Architecture, PDES \& Simulators \textnormal{\color{micsgray}[22--30]}}%
      \RefItemR{22}{A.\ Bakhoda et al., ``Analyzing CUDA Workloads Using a Detailed GPU Simulator (\texttt{GPGPU-Sim}),'' \textit{IEEE ISPASS}, 2009.}%
      \RefItemR{23}{Y.\ Sun et al., ``\texttt{MGPUSim}: Enabling Multi-GPU Performance Modeling and Optimization,'' \textit{ACM/IEEE ISCA}, 2019.}%
      \RefItemR{24}{O.\ Villa et al., ``\texttt{NVBit}: Dynamic Binary Instrumentation for NVIDIA GPUs,'' \textit{MICRO}, 2019;\enspace ``Need for Speed (\texttt{NVArchSim}),'' \textit{IEEE HPCA}, 2021.}%
      \RefItemR{25}{M.\ Khairy et al., ``\texttt{Accel-Sim}: An Extensible Simulation Framework for Validated GPU Modeling,'' \textit{ACM/IEEE ISCA}, 2020.}%
      \RefItemR{26}{C.\ Liu, Y.\ Sun, and T.\ E.\ Carlson, ``\texttt{Photon}: Fine-Grained Sampled Simulation for GPU Workloads,'' \textit{IEEE/ACM MICRO}, 2023.}%
      \RefItemR{27}{R.\ Huerta et al., ``Dissecting and Modeling the Architecture of Modern GPU Cores,'' \textit{IEEE/ACM MICRO}, 2025.}%
      \RefItemR{28}{K.\ M.\ Chandy and J.\ Misra, ``Distributed Simulation,'' \textit{IEEE TSE}, 1979;\enspace R.\ M.\ Fujimoto, ``Parallel Discrete Event Simulation,'' \textit{CACM}, 1990.}%
      \RefItemR{29}{Z.\ Jia et al., ``Dissecting Volta,'' \textit{arXiv:1804.06826}, 2018;\enspace A.\ Jarmusch et al., ``Dissecting Blackwell,'' \textit{arXiv:2507.10789}, 2025.}%
      \par\hangindent=4.8mm\hangafter=1\noindent\makebox[4.8mm][l]{\textbf{\color{micsteal!90!black}[30]}}NVIDIA Corp., ``\textit{Ampere GA102} \& \textit{RTX Blackwell} Whitepapers; \textit{CUTLASS 3.x / CuTe},'' 2025;\enspace Z.\ Ye et al., ``\texttt{FlashInfer},'' \textit{MLSys}, 2025.\par%
    };
  \end{tikzpicture}
\end{frame}
"""


def _tex_esc(s: str) -> str:
    return (
        s.replace("&", r"\&")
        .replace("%", r"\%")
        .replace("#", r"\#")
        .replace("_", r"\_")
        .replace("->", r"$\to$")
        .replace(">=", r"$\ge$")
        .replace("<=", r"$\le$")
        .replace(">", r"$>$")
        .replace("<", r"$<$")
    )


def _render_slide(sp: SlideSpec) -> str:
    if sp.kind == "cover":
        return (
            "% PDF Page 1 (Slide 0: Cover)\n"
            "\\TitleCoverSlide\n"
            "  {Locality-Driven Workload Synthesis and Trace Acceleration\\\\for Accurate and Fast Architectural Simulation}\n"
            "  {Chengao SHI}\n"
            "  {HKUST \\& HKUST(GZ)}\n"
            "  {PhD Thesis Defense\\enspace$\\cdot$\\enspace HKUST \\& HKUST(GZ)}\n"
        )
    if sp.kind == "sec_cover":
        return (
            f"% PDF Page {sp.page} (Slide {sp.slide_num} / 112)\n"
            f"\\SectionCoverSlide{{{sp.section_tag}}}{{{sp.title}}}{{{sp.sec_subtitle_tex}}}{{main:p{sp.page}}}\n"
        )
    if sp.kind in ("thankyou", "refs"):
        return ""  # Handled together in THANKYOU_AND_REFS_TEX

    btns = ""
    if sp.app_links:
        btn_items = [f"\\AppJumpBtn{{{tgt}}}{{{_tex_esc(lbl)}}}" for tgt, lbl in sp.app_links]
        btns = "\\enspace" + "\\hspace{1.8pt}".join(btn_items)

    return (
        f"% PDF Page {sp.page} (Slide {sp.slide_num} / 112)\n"
        f"\\SetSectionTag{{{sp.section_tag}}}\n"
        f"\\begin{{frame}}{{{sp.title}}}\n"
        f"  \\hypertarget{{main:p{sp.page}}}{{}}\n"
        f"  \\OverhaulMainFig{{{sp.fig_stem}.pdf}}\n"
        f"  \\OverhaulStrip{{{sp.pill_color}}}{{{_tex_esc(sp.pill_label)}}}{{{sp.strip_tex}{btns}}}\n"
        f"\\end{{frame}}\n"
    )


def _write_section_tex(filename: str, pages: range, extra_tail: str = "") -> None:
    chunks = [
        f"% Auto-generated modular Beamer slides: {filename} (PDF Pages {pages.start}..{pages.stop - 1})\n"
    ]
    for sp in SLIDE_MANIFEST:
        if sp.page in pages:
            rendered = _render_slide(sp)
            if rendered:
                chunks.append(rendered)
    if extra_tail:
        chunks.append(extra_tail.strip() + "\n")
    out_path = SLIDES_DIR / filename
    out_path.write_text("\n".join(chunks), encoding="utf-8")


def _write_migrated_appendix() -> None:
    lines = [
        "% =============================================================================",
        "% Part E: Extended Main-Deck Visual & Ablation Archive (M-01 .. M-33, Pages 149..181)",
        "% Zero Blind Deletion Conservation Law: 100% of cut/condensed main-deck figures",
        "% preserved intact with bidirectional return hyperlinks and ZERO footlines.",
        "% =============================================================================",
        "",
    ]
    for idx, ms in enumerate(MIGRATED_MAIN_SLIDES, start=149):
        if not Path(ms.pdf_path).is_file():
            raise FileNotFoundError(f"Missing archival PDF for {ms.code}: {ms.pdf_path}")
        lines.append(f"% {ms.code} (PDF Page {idx}, returns to Main Page {ms.ret_page} / Slide {ms.ret_slide})")
        lines.append(f"\\AppArchiveTag{{{ms.tag}}}{{main:p{ms.ret_page}}}{{Slide {ms.ret_slide}}}")
        lines.append(f"\\begin{{frame}}{{{ms.code} $\\cdot$ {ms.title}}}")
        lines.append(f"  \\hypertarget{{app:{ms.target}}}{{}}")
        lines.append("  \\begin{tikzpicture}[remember picture,overlay]")
        lines.append("    \\node[inner sep=0pt,anchor=center] at ([yshift=42.20mm]current page.south) {%")
        lines.append(f"      \\includegraphics[width=157.8mm,height=76.0mm,keepaspectratio]{{{ms.pdf_path}}}%")
        lines.append("    };")
        lines.append("  \\end{tikzpicture}")
        lines.append("\\end{frame}")
        lines.append("")
    out_path = SLIDES_DIR / "appendix" / "part0_migrated_main.tex"
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    _write_section_tex("00_opening.tex", range(1, 13))
    _write_section_tex("01_gpusim.tex", range(13, 59))
    _write_section_tex("02_tabrd.tex", range(59, 84))
    _write_section_tex("03_vitabeta.tex", range(84, 110))
    _write_section_tex("04_synthesis_closing.tex", range(110, 114), extra_tail=THANKYOU_AND_REFS_TEX)
    _write_migrated_appendix()
    print("[Beamer .tex OK] Generated 5 formal section files + 33-slide migrated archive (M-01..M-33).")


if __name__ == "__main__":
    main()
