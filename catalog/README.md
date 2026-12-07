# Showcase registry

`registry.tsv` is the human-maintained catalog for the showcase. It has no
generated identifiers and no page-number semantics. Add a row whenever a new
frame family, figure surface, table surface, layout, or reusable component is
introduced.

## UID grammar

* `SEC-<family>-NNN` — section dividers;
* `SLD-<family>-NNN` — frames;
* `FIG-<family>-NNN` — figures and chart surfaces;
* `TAB-<family>-NNN` — tables;
* `LYT-<family>-NNN` — layout families;
* `CMP-<family>-NNN` — reusable components.

The family token is descriptive, while the numeric suffix is stable within that
family. Never recycle a UID after deleting or replacing a slide; leave an
archival note in the registry instead. A frame may link to another UID with
`\UBTButtonTo{SLD-...}{label}` or `\UBTMainJump{SLD-...}{label}`.

## How to add a showcase entry

1. Copy the closest content file under `deck/content/`.
2. Choose a new typed UID and add the registry row.
3. Start a normal Beamer `frame` and call `\UBTRegister{SLD-...}` immediately
   after its opening line (or use a themed cover/section macro).
4. Give every embedded figure/table its own `UBTFigure`/`UBTTable` UID.
5. Keep generated PDF/log files under `build/`; source and assets stay outside
   that directory.

