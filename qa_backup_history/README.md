# Separate Page-by-Page PhD Oral Defense Q&A Package (`qa_defense`)

Self-contained adversarial Q&A preparation package covering every single page (`Pages 1–102`) of [`../final_defense_slides.pdf`](../final_defense_slides.pdf) in the unified `Opening (1–5) -> Part I GPUsim (6–44) -> Part II Tab-RD (45–68) -> Part III VitaBeta (69–99) -> Synthesis & Closing (100–102)` progression, kept completely separate from the main stage presentation deliverables.

## Deliverables

| Deliverable | File | Details |
| :--- | :--- | :--- |
| **Determined Human Committee Q&A (`<= 120s` Short)** | [`DETERMINED_HUMAN_QA_SHORT.md`](./DETERMINED_HUMAN_QA_SHORT.md) | Standalone stage-ready short spoken answers (`<= 120s` verified `1X` podium pace, zero whiteboard appendices or tables). |
| **Determined Human Committee Q&A (Living)** | [`DETERMINED_HUMAN_QA.md`](./DETERMINED_HUMAN_QA.md) | Living deep-dive reference for probing human committee questions (`60s` podium answer + first-principles whiteboard proofs, minimal trace counterexamples, code-verified controls, and candid scope boundaries). |
| **Adversarial Page-by-Page Technical Review** | [`ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md`](./ADVERSARIAL_PAGE_BY_PAGE_REVIEW.md) | Deep visual + manuscript cross-checked adversarial review across all `102` individual pages (`Pages 1–102`), with exact theorems, counterexamples, thesis table/equation citations, and candid scope boundaries. |
| **Companion `4K` Q&A PowerPoint Deck** | [`final_defense_qa_slides.pptx`](./final_defense_qa_slides.pptx) | `102` native `16:9` slides (`3840 × 2160` `4K UHD`) with searchable Outline slide titles + Examiner Question, numbered Candidate Answer, and `1X / 1.5X / 2.5X` timestamps in **Speaker Notes**. |
| **Verbatim Spoken Q&A Transcript** | [`final_defense_qa_transcript_en.md`](./final_defense_qa_transcript_en.md) | Timestamped spoken Examiner Question + Candidate Answer for all `102` pages (`1X`, `1.5X`, and `2.5X` timestamps). |
| **Two-Voice Q&A Audio (`1X` Speed)** | [`final_defense_qa_audio_1x_en.mp3`](./final_defense_qa_audio_1x_en.mp3) | `1:38:59` (`5,938.8s`), `24 kHz` mono `96 kbps` MP3: Committee Examiner (`en-GB-RyanNeural`) -> `0.45s` pause -> Candidate (`en-US-AndrewMultilingualNeural`) -> `0.90s` page transition. |
| **Two-Voice Q&A Audio (`1.5X` Speed)** | [`final_defense_qa_audio_1.5x_en.mp3`](./final_defense_qa_audio_1.5x_en.mp3) | `1:05:59` (`3,959.2s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |
| **Two-Voice Q&A Audio (`2.5X` Speed)** | [`final_defense_qa_audio_2.5x_en.mp3`](./final_defense_qa_audio_2.5x_en.mp3) | `39:35` (`2,375.5s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |

---

## Separate Basic Concepts Quick-Fire Q&A (`70` Foundational Gems · `Q1–Q70`)

| Deliverable | File | Details |
| :--- | :--- | :--- |
| **70 Basic Concepts Reference Guide** | [`BASIC_CONCEPTS_QUICK_QA.md`](./BASIC_CONCEPTS_QUICK_QA.md) | `70` textbook & foundational computer-architecture, binary-instrumentation (`Intel Pin`, `NVBit`, `NCU` vs. `nsys`, `PTX` vs. `SASS`), simulation, CPU/GPU hardware, locality-theory, ML, and statistics quick-fire Q&As with comparison tables and trap alerts. |
| **Spoken Quick-Fire Transcript** | [`final_defense_basic_qa_transcript_en.md`](./final_defense_basic_qa_transcript_en.md) | Timestamped two-voice rapid-fire Q&A script across all `70` foundational gems (`1X`, `1.5X`, and `2.5X` timestamps). |
| **Basic Concepts Audio (`1X` Speed)** | [`final_defense_basic_qa_audio_1x_en.mp3`](./final_defense_basic_qa_audio_1x_en.mp3) | `41:24` (`2,484.0s`), two-voice rapid-fire Q&A (`en-GB-RyanNeural` Examiner + `en-US-AndrewMultilingualNeural` Candidate). |
| **Basic Concepts Audio (`1.5X` Speed)** | [`final_defense_basic_qa_audio_1.5x_en.mp3`](./final_defense_basic_qa_audio_1.5x_en.mp3) | `27:36` (`1,656.0s`), pitch-preserving `1.5x` WSOLA time-scale (`atempo=1.5`). |
| **Basic Concepts Audio (`2.5X` Speed)** | [`final_defense_basic_qa_audio_2.5x_en.mp3`](./final_defense_basic_qa_audio_2.5x_en.mp3) | `16:34` (`993.6s`), pitch-preserving `2.5x` WSOLA time-scale (`atempo=2.0,atempo=1.25`). |

## Rebuild Commands

```bash
cd .. && make qa        # Rebuilds 102-page adversarial Q&A audio + transcript + 4K PPTX
cd .. && make basic-qa  # Rebuilds 70-gem foundational Basic Concepts audio + transcript
```
