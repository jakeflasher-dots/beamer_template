# Universal Beamer Template

This is a portable, content-agnostic Beamer template extracted from the visual
patterns in the PhD defense package at
`/home/jakeshea/5090_branch_1016/presentation/final_defense`. The original
defense sources and their logic, formatting, figures, tables, and media remain
untouched. The new workspace keeps the same 16:9 geometry, neutral academic
palette, compact header/footer rhythm, rounded cards, TikZ vocabulary, and
booktabs/table conventions while removing thesis-specific names and absolute
paths.

## Quick start

```bash
cd /home/jakeshea/universal_beamer_template
make pdf
make profile
```

The showcase PDF and build log are written to `build/template.pdf` and
`build/template.log`. `make clean` removes only generated build files.

The standalone build uses a standard TeX Live installation with Beamer, TikZ,
`tcolorbox`, `booktabs`, `tabularx`, `listings`, and the TeX Gyre Heros font.
No Python generator, thesis checkout, media tool, or external data service is
needed for the showcase.

To start a project, copy this directory, edit `config/project.tex`, replace the
content files in `deck/content/`, and retain the UID registry in
`catalog/registry.tsv`. No thesis directory, logo, data file, Python generator,
or external absolute path is required.

## Directory contract

```text
template.tex                 # stable PDF entry point
tex/universal-beamer.sty     # one public package import
tex/ubt-core.sty             # Beamer/TikZ/table/listing setup and tokens
tex/ubt-theme.sty            # cover, section, header, footer, closing
tex/ubt-uid.sty              # stable typed UIDs and hyperlink anchors
tex/ubt-components.sty       # cards, metrics, callouts, figures, tables
tex/ubt-layouts.sty          # columns, contrasts, timelines, pipelines
tex/ubt-nav.sty              # appendix/index links
config/project.tex           # metadata and optional palette overrides
deck/content/                # neutral showcase frames, split by family
catalog/registry.tsv         # UID catalog
assets/ figures/             # project-local optional inputs
build/                       # generated PDF and log only
```

## Public building blocks

* `\UBTTitleSlide`, `\UBTSectionSlide`, and `\UBTClosingSlide` provide the
  familiar cover/divider/closing surfaces.
* A normal Beamer `frame` followed immediately by `\UBTRegister{SLD-...}`
  registers a stable frame UID, creates a hyperlink target, and displays the
  UID beside the frame number.  Use Beamer's ordinary `[plain]` option for a
  plain frame and call `\UBTRegister` in the same way.
* `\UBTCard`, `\UBTMetric`, `\UBTCallout`, `\UBTQuote`, `\UBTDefinition`,
  `\UBTEquation`, `\UBTPill`, `\UBTSource`, `\UBTGraphic`, `\UBTQEOA`, and
  `\UBTTakeaway`, and `\UBTBackupHeader` cover the recurring content components.
* `UBTFigure` and `UBTTable` attach an independent UID to every evidence
  surface.
* `UBTTwoColumn`, `UBTThreeColumn`, `\UBTBeforeAfter`,
  `\UBTTimelineEvent`, `\UBTPipelineNode`, and `\UBTProgressiveStep` provide
  layout grammar without imposing domain content.
* `\UBTButtonTo`, `\UBTMainJump`, `\UBTAppendixJump`, and `\UBTIndexEntry`
  create internal navigation links.

## Style preservation and generalization

The default semantic tokens intentionally mirror the source package's navy,
orange, teal, ink, muted gray, soft surfaces, 16:9 margins, and compact
progress/header/footer treatment. Metadata and colors live in one config file,
so a future project can preserve the visual system or override it without
editing layout logic. Figure examples use vector TikZ shapes and the same
rounded cards, pills, arrows, and whitespace rhythm used by the source
defense; they do not import the thesis's domain-specific plots.

## UID policy

UIDs are stable typed handles rather than page numbers. The registry documents
the frame, layout, figure, table, and component families. A slide can move or
become an appendix backup without renaming its UID. This keeps references,
speaker notes, and future maintenance links durable.

## Research and plan

`RESEARCH.md` records the source audit and extraction boundary. `PLAN.md`
records the implementation sequence and the build/profile evidence used for
this initial catalog. They are short, domain-focused notes; generated output is
not mixed into them.

