Please activate and strictly follow our workspace rules (`AGENTS.md`) and the `defense-overhaul` skill (`.agents/skills/defense-overhaul/SKILL.md`) to conduct a **full redesign, visual expansion, and narrative overhaul** of our PhD final defense slides, LaTeX/TikZ figures, speaker notes, and verbatim spoken transcript.

### Core Mission & Updated Constraints
1. **Teach Every Concept Clearly ("Applied Chemistry Chairperson" Standard):**
   - My school-assigned Defense Chairperson is a **Professor in Applied Chemistry**, and not all examiners work on computer architecture.
   - Explain the story, background prerequisites (e.g., NVIDIA GPU SIMT/warps, `128B Tag + 4×32B Sector` caches, MSHRs, Write-Validate, TMA; binary `64B` cache lines vs. decimal tokens; OoO CPU ROB commit blurring; Reuse Distance & Footprint theory), and our core methods **as clearly and intuitively as a master teacher**—never assuming background jargon, never skipping intermediate arithmetic (`32 threads × 4B = 128B`, `8 threads = 32B`, `A[tid+8] -> +32B`, `+100B = 64B + 36B`, `Base + 128k + 4t`), and locking every logical link tightly into the next ("环环相扣").

2. **Expand Conceptual Visuals & Unpack Cramped Slides; Cut Evaluations to the Bone ("能省则省"):**
   - **Aggressive Evaluation Compression:** Results are secondary to ideas and principles! Do **NOT** pad evaluations to 4 slides—keep each chapter's evaluation as lean as possible (**`2–3` slides per work ideal**, `<= 4` hard ceiling; e.g., for `GPUsim`: 1 Workload/Setup, 1 Speedup + Skipped Stalls, 1 `NCU` & Online MRC Accuracy).
   - **Expand & Redraw Primers / Method Walkthroughs:** Reinvest all saved slides and time into **expanding our conceptual explanations, redrawing/unpacking cramped multi-panel figures into spacious step-by-step visual walkthroughs, and adding clear logical structure and transition bridges**! Enforce **100% visual–verbal parity** (every drawn panel/formula is explained clearly; nothing on screen goes unspoken).

3. **Calibrate Pacing to `1.3x` Speed @ `~40 Minutes`:**
   - Target **`39–41 minutes` at `1.3x` playback/speaking speed (`atempo=1.3`)** to leave a clean `4–5 minute` safety buffer inside the `45-minute` defense limit (equivalent to **`~52 minutes` at `1.0x` Edge-TTS speed**, or **`~6,800–7,300` natural, conversational spoken words**—NO robotic 10-word telegraphic bullets!).
   - Also update media build scripts (if hardcoded to `1.5x`) so `1.3x` (`final_defense_audio_1.3x_en.mp3` / synchronized video) is generated cleanly alongside existing targets.

4. **Zero Blind Deletion (`\appendix` Conservation Law):**
   - Every single cut evaluation chart, ablation table, per-suite breakdown, multi-model shootout, or secondary hardware detail removed from the main deck MUST be preserved intact in a structured **`\appendix`** with bidirectional `\hyperlink` buttons.

Start with **Step 1 & Step 2** of the `defense-overhaul` skill: conduct a deep prerequisite & slide-by-slide diagnostic audit, present the complete restructured storyboard (mapping every current slide to **Expand/Redesign**, **Condense**, or **Migrate to `\appendix`** with projected `1.3x` section timings), and then execute the full LaTeX/TikZ redesign, conversational transcript rewrite, independent "Applied Chemistry Chairperson" subagent blind audit, and deliverable rebuild.
