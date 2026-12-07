# Universal Beamer template implementation plan

## Goal

Produce a portable, content-agnostic 16:9 PDF Beamer template that future
projects can copy, configure, and maintain without importing the thesis deck's
absolute paths, branding, generators, media pipeline, or historical backups.
The first compiled showcase must expose one clear example of every distinct
style family observed during repository research and label each artifact with a
stable UID.

## Sequence

1. **Freeze the boundary.** Keep the original `final_defense` tree untouched as
   the source archive. Work only in `/home/jakeshea/universal_beamer_template`.
   Do not pull thesis figures, audio, video, PPTX, or QA code into the template
   build.
2. **Extract semantic configuration.** Put title, author, institute, date,
   optional logo, and palette tokens in `config/project.tex`. Empty/default
   metadata must still produce a complete PDF.
3. **Build the package layers.**
   * `ubt-core.sty`: Beamer setup, typography, dimensions, table columns, and
     package imports.
   * `ubt-theme.sty`: semantic colors, title/header/footer chrome, cover,
     section, appendix, and closing surfaces.
   * `ubt-uid.sty`: typed UID registration, visible UID marks, hyperlink anchors,
     and registry-friendly labels.
   * `ubt-components.sty`: cards, pills, callouts, equations, quotes, source
     bars, metrics, tables, and figure wrappers.
   * `ubt-layouts.sty`: two/three-column, before/after, timeline, pipeline,
     architecture, matrix, and progressive-step arrangements.
   * `ubt-nav.sty`: appendix/index links and return pills.
   * `universal-beamer.sty`: one public import that loads the layers in a stable
     order.
4. **Create the showcase deck.** `deck/showcase.tex` and its content files
   instantiate every public style once. Each frame declares a UID explicitly;
   each figure/table wrapper declares its own UID. The deck remains readable
   when copied and edited as plain TeX.
5. **Catalog the examples.** `catalog/registry.tsv` records UID, kind, family,
   source file, title/caption, and notes. `catalog/README.md` explains how to
   add a new row and how to choose a family without renumbering existing work.
6. **Document extension and migration.** `README.md` gives the copy/configure/
   compile recipe, public macro inventory, directory contract, and a short
   mapping from source-defense patterns to generic families. It explicitly
   distinguishes source examples from generated output.
7. **Compile and profile.** Run the dedicated Makefile from the new directory,
   inspect the resulting PDF page count, dimensions, embedded fonts, and log
   summary, then report the artifact paths. This is a build/profile exercise,
   not a test suite or a hash/checksum workflow.
8. **Polish for maintenance.** Remove redundant macros, keep UID names stable,
   keep generated files under `build/`, and ensure every public command has one
   obvious responsibility.

## Showcase coverage target

The catalog will include: cover, section divider, agenda/roadmap, single
message, full-bleed figure, two-column, card grid, before/after, progressive
steps, timeline, pipeline, architecture hierarchy, state/causal walkthrough,
equation/theorem, quote/definition, metric cards, bar/line/scatter/heatmap/
Pareto/CDF/ablation charts, compact and long comparison tables, evidence
matrix, code/algorithm, publications/references, appendix cover/index/backup,
and thank-you, plus the compact Q/E/O/A, takeaway, and backup-header strips
used for oral defense answers. A style is included once unless a progressive
state is itself the teaching point.

## Delivered artifacts

Completion is demonstrated by the new directory containing:

* the layered package and configuration files;
* the showcase source and UID registry;
* the README/research/plan documentation;
* a successfully compiled showcase PDF in `build/` with a matching profile
  note (page count, page size, and font summary);
* no dependency on an absolute path from the original defense tree.

