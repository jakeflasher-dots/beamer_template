# Source-to-template map

The defense project remains the authoritative source for its thesis narrative.
This map records what was extracted into the portable template without copying
or rewriting the original files.

| Source area | Reusable idea extracted | New home | Treatment |
| --- | --- | --- | --- |
| `hkustgz-mics.sty` | semantic palette, 16:9 chrome, title/divider/closing surfaces, cards, pills, source bars | `tex/ubt-core.sty`, `tex/ubt-theme.sty`, `tex/ubt-components.sty` | Renamed to generic tokens and metadata; geometry and visual rhythm retained. |
| `slides/final_defense_deck.tex` | document entry point and local asset contract | `template.tex`, `config/project.tex` | Reduced to one local showcase entry point; no thesis paths. |
| `slides/00_opening.tex` | cover, roadmap, single-message, two-column narrative | `deck/content/01_orientation.tex` | Neutral placeholder content; same header/footer and card grammar. |
| `slides/01_gpusim.tex` | progressive builds, before/after, pipeline, architecture/state diagrams | `deck/content/02_narrative_layouts.tex` | Domain labels removed; layout shapes and transitions retained. |
| `slides/02_tabrd.tex`, `03_vitabeta.tex` | charts, equations, tables, evidence matrices, code/algorithm surfaces | `deck/content/03_figures_tables.tex` | Vector placeholders replace domain plots while preserving chart/table treatment. |
| `slides/appendix_qa_slides.tex`, `slides/appendix/*.tex` | appendix cover/index, backup detail, return navigation | `tex/ubt-nav.sty`, `deck/content/04_appendix_closing.tex` | Generic UID links replace thesis page IDs. |
| `scripts/overhaul_figs/common_canvas.py` | physical millimetre canvas, rounded boxes, banners, pills, arrows | `tex/ubt-core.sty`, `tex/ubt-components.sty`, showcase TikZ | No generator or project root is carried into the template. |
| `scripts/overhaul_figs/manifest.py`, `generate_beamer_tex.py` | inventory/registry concept | `catalog/registry.tsv` | Replaced stale content-specific generator with a hand-maintained TSV catalog. |
| `figures/*`, previews, audio/video, PPTX, QA trees | project evidence and historical artifacts | none | Left in the defense project to avoid duplication and accidental content coupling. |

The template intentionally does not import the source defense package, sibling
presentation directories, or external logo paths. A future project can add
local assets under `assets/` and figures under `figures/` while keeping the
same public package API.
