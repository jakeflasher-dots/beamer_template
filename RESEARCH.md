# Repository research record

This note records the reconnaissance performed before extracting a reusable
template from `/home/jakeshea/5090_branch_1016/presentation/final_defense`.
The source defense package is intentionally left in place; the new directory is
a clean, content-agnostic workspace rather than an in-place rewrite of the
thesis deck.

## 1. What is in the source package

| Area | Observed source of truth | Observation |
| --- | --- | --- |
| Document entry point | `slides/final_defense_deck.tex` | Beamer, 16:9, 11pt; inputs five main sections and an appendix wrapper. |
| Main narrative | `slides/00_opening.tex`, `01_gpusim.tex`, `02_tabrd.tex`, `03_vitabeta.tex`, `04_synthesis_closing.tex` | 96 explicit `frame` environments; title/section macros add the formal cover and dividers. |
| Appendix | `slides/appendix_qa_slides.tex`, `slides/appendix/*.tex` | Preserves limitations, indexes, Q&A, and migrated main-deck material. |
| Theme | Sibling `/home/jakeshea/5090_branch_1016/presentation/hkustgz-mics.sty` | Strong HKUST/MICS branding, candidate-specific footer, fixed logo paths, and thesis helper names. |
| Figure production | `scripts/overhaul_figs/*.py`, `figures/main`, `figures/appendix`, `figures/v2_*` | Matplotlib/TikZ/PDF/PNG/SVG outputs; progressive `_stepN` and full variants coexist. |
| Generated deck source | `scripts/overhaul_figs/generate_beamer_tex.py`, `manifest.py` | Older, thesis-specific manifests and absolute sibling-project paths; not a portable template layer. |
| Build orchestration | `Makefile` | Figure generation, LaTeX, transcript/media, PPTX, Q&A, and presenter workflows are coupled. |
| Spoken/support material | `final_defense_transcript_en.md`, `final_defense_appendix_qa_transcript_en.md`, `qa_unified/`, `qa_defense/` | Valuable project content, but not reusable template code. |

The source tree also contains rendered PDF/PPTX/video/audio outputs, preview
images, historical backups, and duplicate manuscript assets. Those artifacts
are retained for the defense project and are not copied into the universal
template's build path.

## 2. Measured shape and duplication

The source package contains 100 formal PDF pages and a 262-page combined PDF
according to its current README/build outputs. The explicit main-section frame
counts are:

* opening: 5;
* GPUsim: 38;
* Tab-RD: 26;
* VitaBeta: 24;
* synthesis/closing: 3.

The appendix sources add 100 migrated main-deck frames plus Q&A/summary/index
frames. The main sources use roughly 60 direct `includegraphics` calls, 51
`tabularx` tables, 54 two-column regions, and a small number of hand-written
TikZ overlays. The generated figure directories contain the same concepts in
multiple render formats (`v2_pdf`, `v2_png`, `v2_svg`) and multiple progressive
states (`full`, `step1`, `step2`, `step3`). Historical `v2_backup_orig`, preview,
QA, and manuscript trees add another layer of intentional archival duplication.

The duplication is useful evidence for a catalog, but it should not become a
dependency of a generic deck. The template therefore keeps one source example
for each presentation pattern and records the pattern in a registry instead of
copying every thesis artifact.

## 3. Reusable visual vocabulary extracted from the source

The existing deck repeatedly uses the following primitives and compositions:

* a narrow title header with a progress rule and compact footer;
* cover, section-divider, agenda/roadmap, limitations, appendix-index, and
  thank-you frames;
* single-message figure pages and figure-plus-caption pages;
* two-column, two-card, three-card, and metric-card layouts;
* before/after comparisons, progressive step builds, timelines, process/pipeline
  diagrams, layered hierarchies, architecture block diagrams, and state/causal
  walkthroughs;
* equations, theorem/proof callouts, definitions, quotes, Q&A strips, and source
  bars;
* bar, line, scatter, heatmap, Pareto, CDF, ablation, and trend chart surfaces;
* compact comparison tables, evidence matrices, KPI tables, publication lists,
  references, and appendix tables;
* navigation pills and return links between a concise frame and its backup.

The new template names these patterns semantically. No macro name contains
`GPUsim`, `Tab-RD`, `VitaBeta`, `HKUST`, a candidate name, or a thesis chapter.

## 4. Portability observations

The source deck currently depends on absolute `/home/jakeshea/...` graphics
paths, the external `hkustgz-mics.sty`, sibling presentation directories, and
project-specific logo assets. The generic package replaces those with:

1. local relative `tex/`, `config/`, `deck/`, `assets/`, and `figures/` paths;
2. semantic color tokens that can be overridden in one configuration file;
3. optional logo and author metadata (empty by default);
4. TikZ primitives that draw simple example figures without external data;
5. a small `Makefile` whose only build concerns are PDF compilation, profiling,
   and cleanup of generated files.

## 5. Research conclusions

The right extraction boundary is a small Beamer package plus a showcase deck,
not a second thesis-specific generator. The package is split into core setup,
theme chrome, reusable content components, layouts, navigation, and UID
helpers. The showcase is intentionally content-neutral: its labels describe
the visual role of a slide, and its diagrams use generic shapes, symbols, and
placeholder values.

Every showcased frame, figure, table, layout, section, and component receives a
stable typed UID. UIDs are semantic registry keys, not page numbers; changing
the order of the deck does not rename an artifact. The registry is a plain TSV
file so it remains easy to diff and edit without a database or generated
metadata service.

