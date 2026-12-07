# Style parity notes

The showcase is a refactor of the source deck's visual system, not a new visual
brand. The following values are kept deliberately aligned with the current
source package and figure canvas.

| Source convention | Template implementation |
| --- | --- |
| 16:9, 11pt Beamer canvas | `template.tex` document class |
| 4.2 mm text margins | `tex/ubt-core.sty` |
| TeX Gyre Heros (`qhv`) sans face | `tex/ubt-core.sty` |
| 7.2 mm title bar and 0.4 mm progress rule | `tex/ubt-theme.sty` |
| 2.8 mm footer strip | `tex/ubt-theme.sty` |
| 3.2 mm navy + 1.2 mm orange cover rail; 54 mm section rail | `tex/ubt-theme.sty` |
| Navy `#003366`, orange `#F58025`, teal `#0D8A72` | `UBTBrand`, `UBTAccent`, `UBTTeal` |
| Ink `#0F172A`, muted `#64748B`, line `#CBD5E1` | `UBTInk`, `UBTMuted`, `UBTLine` |
| Soft blue/warm/teal/red surfaces | `UBTSoftBlue`, `UBTSoftWarm`, `UBTSoftTeal`, `UBTSoftRed` |
| Rounded cards, pills, left accent rules | `ubtbox`, `ubtcompact`, `UBTCard`, `UBTPill`, `UBTCallout` |
| Booktabs/tabularx table grammar | `UBTTable`, `Y/L/C/R` column types |
| Physical figure canvas used by source generators | `\UBTFigureWidth=158.8mm`, `\UBTFigureHeight=75.2mm`; showcase TikZ figures use millimetre coordinates and fit the same content width |
| Header section tag, progress line, footer identity/counter | `UBTSectionTag`, `ubt-theme.sty` |
| Appendix jump/return pills | `UBTButtonTo`, `UBTAppendixJump`, `UBTMainJump`, `UBTIndexEntry` |

Only project-specific text, candidate metadata, thesis terminology, logos, and
absolute paths are removed. A future project can override semantic colors and
metadata in `config/project.tex` without changing the layout macros.
