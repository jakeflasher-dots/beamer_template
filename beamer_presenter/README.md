# HyprBeamer V6: operations manual

HyprBeamer is the presenter console for the PhD defense, built on GTK4 and Poppler for CachyOS and Hyprland. The laptop panel (`eDP-1`, 1.6×) shows the speaker console with the teleprompter (提词器). The projector (HDMI/DP/USB-C, 1.0×) shows only the slide. It runs offline on `/usr/bin/python3` and needs no pip or AUR packages.

**Deck:** `final_defense_slides.pdf` has 262 pages.

| Range | PDF pages | Contents |
| :--- | :--- | :--- |
| Formal talk | p.1–100 | Cover, then footers `1 / 99` to `99 / 99`. Thank You / Q&A Home is `98 / 99` (p.99); Key References is `99 / 99` (p.100). |
| Appendix 0 (Limitations) | p.101–103 | Unindexed Part I / II / III Limitations immediately after References (p.100). |
| Appendix (Indexed) | p.104–262 | Cover (p.104), Master Index `1/5`–`5/5` (p.105–109), `S-01..04` (p.110–113), `A-01..49` (p.114–162), `M-01..100` (p.163–262; A-08/DQ-1 = p.121, A-14 = p.127, A-26 = p.139, A-40 = p.153, A-48 = p.161, A-49 = p.162, M-12 = p.174, M-43 = p.205, M-100 = p.262). |

**Pacing:** the target is about 40 minutes at the Aria 1.3× pace, inside the 45-minute limit.

---

## 1. Quick start and venue preflight

Run these from `final_defense/`.

```bash
./present_defense.sh --check            # preflight (< 1 s); prints a report and always exits 0
./present_defense.sh                    # live defense, 40m Target pace (default)
```

**Reading the `--check` report.** The last line should say `all checks passed — ready to present`. If it doesn't, here is what each warning means:

| Report line | Healthy value | If not |
| :--- | :--- | :--- |
| `pages:` | `262 (OK)` | Stale or half-built PDF. Rebuild the deck, or set `HYPRBEAMER_EXPECTED_PAGES`. |
| `mirror check:` | `OK (no mirrored outputs)` | The projector would show the speaker console. Relaunch with `--extend-monitors`. |
| `auto pick:` | `speaker=eDP-1 audience=<HDMI…>` | Wrong screen chosen. Pass `--audience-monitor` and `--speaker-monitor`. |
| `only one active output` | absent | Plug in the projector. Hotplug after launch also works. |
| `page N: … ms` | under 250 ms | Laptop is on battery or power-saver. Plug in the charger. |

**Launch options:**

| Flag | Use |
| :--- | :--- |
| *(none)* | Fullscreens the audience stage on the external output, keeps the console on `eDP-1`, and blocks idle and screen lock. |
| `--extend-monitors` | Un-mirrors **only** the mirrored external outputs to 1.0× extended mode. The laptop panel's 1.6× scale is never touched. |
| `--audience-monitor HDMI-A-1` / `--speaker-monitor eDP-1` | Pins the two screens. Use this when docked, with the lid closed, with two externals, or with a capture box. Matching ignores case, and an unknown name falls back to the automatic pick. |
| `--windowed` | Single-laptop rehearsal. The audience stage opens as a movable window. |
| `--fresh` / `--resume` | Ignore / restore the saved slide, timer and ink checkpoint. |
| `--quota 45m` | Pace against the hard limit instead of the 40m Target. The other modes are `Verbatim` (the script read 1:1) and `30m Fast`. |
| `--page N` | Start on PDF page N (this is a raw page number, not the footer number). |
| `--light`, `--font-size PT` | Light theme; initial teleprompter font size. |

Before launching, the launcher runs `pdfinfo`, so a half-compiled PDF exits with a clear message instead of putting blank slides on the projector. Launching a second time only raises the window that is already open; it does not open another one.

Hyprland window rules are applied at runtime, re-applied after `hyprctl reload`, and removed on exit. You don't need to edit any config. For reference only: [`hyprland_defense_rules.lua`](./hyprland_defense_rules.lua) and [`hyprland_defense_rules.conf`](./hyprland_defense_rules.conf).

---

## 2. Layouts and teleprompter (提词器)

`V` cycles the layout: **Prompter XL → Zen → Classic**. The choice is saved with the session.

| Layout | Teleprompter share of console | What else is on screen |
| :--- | :--- | :--- |
| **Prompter XL** (default) | about 68% at 1920×1080 (62% at a 900 px half-tile, with no clipping) | Left column: current slide (16:9, no letterbox), chapter scrubber, Next slide, timer and pace |
| **Zen** | about 85% or more | Left column hidden; a small floating Next-slide preview (PiP) in the top-right corner |
| **Classic** | about 55% | Larger slide previews, for heavy zooming or drawing |

**How the teleprompter works.** Each newline-separated line in the transcript maps 1-to-1 to one `↓` rehearsal beat (single-paragraph blocks split automatically by sentence). Even if a line holds two short clauses such as `"Wait a second. Why does that happen?"`, keeping them on one line keeps them as one `↓` step. The active beat is highlighted with an amber bar and scrolls to eye level, about 30% from the top of the window. Past beats fade out, and the next beat is marked `▸`. A thin bar under the active beat shows its time used: teal is on time, amber is up to 1.5× over, red is beyond that. The header shows the chapter, the words left, about how many seconds are left, the beat number (`3/4`), and two top-bar edit pills (`✎ Line (E)` and `📝 Edit All (Ctrl+E)`).

| Key | Action |
| :--- | :--- |
| `J` / `↓`, `K` / `↑` | Step to the next / previous rehearsal line (or click once on any line to jump straight to it) |
| `E` or double-click any line | **In-place single-line editor** right inside the teleprompter (`✎ Line (E)`). Clicker and navigation shortcuts pause automatically. `Enter` or `Ctrl+S` saves directly to disk Markdown + `.pdfpc` and recomputes formal timestamps; `Ctrl+Enter` (`+ Line Below`) saves and inserts a new line below; `🗑 Delete` removes the line; `Esc` cancels. |
| `Ctrl+E` | **Full-slide multi-line transcript editor** (`📝 Edit All (Ctrl+E)`). Pre-populates one rehearsal line per row, pre-selects the active line, shows live `Lines · Words · Est. 1.3x Pace` telemetry, and writes edits atomically to `final_defense_transcript_en.md` + `transcript_parts/*.md` (or `final_defense_appendix_qa_transcript_en.md`) + `final_defense_slides.pdfpc` + `.presenter_edits.json`. |
| `M` | Auto-pace chip. **AUTO** follows your own recent speaking rate. A manual `J`/`K` step switches it to **HELD**, and it rejoins the timer once you are back on pace. **OFF** disables it. |
| `[` / `]` (also `Ctrl+−` / `Ctrl+=`) | Font smaller / larger. In XL and Zen this is an offset on top of auto-fit, which aims for about 10 words per line. |
| `Ctrl+0` | Resets zoom if the slide is zoomed; otherwise resets the font to auto-fit |
| `Ctrl+B` | Collapse / restore the left column |
| `Q` | Switch the right pane between **Speech** and that slide's prepared **Slide Q&A**. `Shift+Q` expands the collapsed question card. |
| `Ctrl+K` | **Q&A Bank** (all 121 entries, with domain filter chips). Only the speaker sees it. |
| `D` | Dark / light theme |

**Pace HUD.** The timer auto-starts when you leave slide 1, and the time already spent on slide 1 is counted. Pace shows the **Δ first**: green within ±30 s, amber 30–90 s ("behind" or "rushing"), red beyond 90 s. It also shows `Finish ≈ mm:ss`. When you reach the Thank You slide, the clock splits into `Talk` and `Q&A`. `T` pauses and resumes the timer.

---

## 3. Q&A firefight workflow

### Jump to what the examiner names
- **"Go back to slide 37":** type `37 Enter`. You land on the slide whose footer reads `37 / 119`, which is PDF p.38. Digit jumps always use the number the audience sees.
- **"Show A-14" / "M-43":** type `/a14 Enter` or `/m43 Enter`. Search accepts `a14`, `A-14` and `a-014`. A bare number such as `37` lists footer slide 37 first, then p.37, A-37 and M-37.
- The slide pill always shows both numbers, e.g. `37 / 119 · p.38` or `A-14 · p.147`.

### Follow backup links, then come home
- **Link chips.** Every on-slide backup link appears as a clickable chip under the teleprompter header, labelled `M-39`, `A-08`, or `⤺ Slide 48` on appendix pages. `📚` chips open the related Deep Q&A entries. This works in every pane mode. Hovering over a link on the current-slide preview shows its target title and a thumbnail; only you see this.
- **Detour strip.** When you are in the appendix or have jumped out of order, a strip appears: `⤺ Return to 37/119 · <title> [Backspace]  ⌂ Q&A Home [End]  ≣ Index [I]`.
  - `Backspace` (or `Alt+←`) returns to the slide you jumped from, and `Alt+→` goes forward again. History older than three clicker advances is dropped, so a stale jump cannot pull the projector backwards.
  - `End` goes to Thank You / Q&A Home (`118 / 119`, p.119). `Shift+End` goes to the last formal slide (`119 / 119`, p.120).
  - `I` goes to Master Index `1/5` (p.125). Press it again to cycle `2/5 … 5/5` (p.126–129).

### Private preview and push (the projector never shows you searching)
1. Press `F` to freeze the projector. The audience keeps seeing the current slide. The banner reads `❄ Projector: … │ You: …`, and the Next card turns into **AUDIENCE SEES**.
2. Browse privately on the laptop: link chips, `/` search, `G` grid, or digit jumps. In search and grid, `Shift+Enter` previews privately, and it auto-freezes if you forgot step 1. `Enter` jumps live.
3. Press `Shift+F` or `Enter` (or click `▶ Push … to Projector`) to send the slide you are previewing to the projector. **The projector stays frozen**, so you can keep browsing.
4. Press `F` to unfreeze. The projector follows the console again.

---

## 4. Pointer, spotlight, ink and zoom

Every tool draws on the projector live. Press `Esc` to return to the plain pointer; it also clears blackout and resets zoom.

| Tool | Activate | Details |
| :--- | :--- | :--- |
| **Laser** | Hold the right mouse button (any time), or `L` | Crimson core with dark and white rings, so it stays visible on white slides; leaves a short trail. Scroll to resize it (0.6–2×). |
| **Spotlight** | `S` | Dims everything outside a circle with a soft edge. Scroll changes the radius. Left-drag pins a rectangular cutout (useful for a table row); click to unpin. |
| **Highlighter** | `H` | Blends in multiply mode, so black text stays black underneath. Click `🎨` in `✏ Tools ▾` to cycle yellow → teal → pink → green. |
| **Pen** | `P` | Smoothed strokes. Click `🎨` in `✏ Tools ▾` to cycle the pen colour. Hold `Shift` while dragging for a straight line, which snaps to 45° steps. `A` toggles arrowheads. |
| **Undo / clear** | `Ctrl+Z` / `C` (or `✏ Tools ▾ → ⌫ Clear Ink`) | `C` clears ink on the current slide; `Ctrl+Z` undoes strokes and also brings back ink that was cleared. |
| **Zoom** (up to 6×, sharp at any level) | `Z` zooms 2× at the pointer (press again to reset) | Double-click toggles 2.2×. `Shift`+left-drag zooms to a box. `Ctrl+Scroll` and touchpad pinch zoom around the cursor. `Shift+Z` or `Ctrl+0` resets. |

**Screen controls:**

| Key | Action |
| :--- | :--- |
| `B` / `.` | Blackout the projector |
| `W` | Whiteout the projector |
| `F5` / `Shift+F5` | Make sure the audience stage is live and fullscreen. This is safe on a clicker because it never hides the stage. |
| `Shift+S` | Swap the laptop and projector roles |
| `F11` | Toggle the audience window between fullscreen and windowed |
| `Ctrl+Shift+F5` | Explicitly hide the audience stage |

---

## 5. Keyboard and clicker reference

Clicker keys (`PageDown`, `PageUp`, `F5`, `.`, `B`) work even while the Bank search box, Help, Search or Grid has focus. A clicker can never get trapped.

| Key | Action |
| :--- | :--- |
| `→` `Space` `PageDown` `N` `Enter` | Next slide (`Enter` pushes to the projector instead while it is frozen) |
| `←` `PageUp` | Previous slide |
| `Home` / `End` / `Shift+End` | Cover / Thank You (Q&A Home) / last formal slide |
| `0–9` then `Enter` | Jump to audience slide number (`37 Enter` → `37 / 119`; the buffer expires after 4 s) |
| `Backspace` / `Alt+←` / `Alt+→` | Return from detour / back / forward in history |
| `Alt+1` … `Alt+9` | Activate on-slide link chip *n* (header chips) |
| `I` | Master Index; press again to cycle `1/5 → 5/5` |
| `/` `Ctrl+S` `Ctrl+F` `Ctrl+P` | Search slides, codes, slide Q&As and the bank (`Shift+Enter` = private preview) |
| `G` / `Tab` | Slide grid, with chapter tabs `1–7` and arrow keys (`Shift+Enter` = private preview) |
| `F` / `Shift+F` | Freeze / unfreeze the projector; push the previewed slide while frozen |
| `B` `.` / `W` / `Esc` | Blackout / whiteout / clear (also resets tool and zoom) |
| `F5` `Shift+F5` / `Ctrl+Shift+F5` / `Shift+S` / `F11` | Ensure stage live / hide stage / swap monitors / stage fullscreen |
| `V` `Shift+V` / `Ctrl+B` | Cycle layout (XL → Zen → Classic, `Shift+V` reverses) / collapse left column |
| `J` `↓` / `K` `↑` / `M` | Next beat / previous beat / auto-pace `AUTO · HELD · OFF` |
| `[` `]` `Ctrl+−` `Ctrl+=` / `Ctrl+0` | Font smaller / larger / reset zoom, otherwise auto-fit font |
| `Q` / `Shift+Q` / `Ctrl+K` | Speech ↔ Slide Q&A / expand question / Q&A Bank |
| `L` / right-hold | Laser |
| `S` / `H` / `P` / `A` | Spotlight / highlighter / pen / arrowheads (`🎨` in `✏ Tools ▾` cycles colour) |
| `C` / `Ctrl+Z` | Clear slide ink / undo stroke (also restores cleared ink) |
| `Z` / `Shift+Z` / `Ctrl+Scroll` / double-click / `Shift`+drag | Zoom at pointer / reset / zoom / 2.2× toggle / box zoom |
| `T` / `R` / `D` / `E` / `Ctrl+E` | Timer start-pause / restart answer timer / theme / in-place line edit / full transcript edit |
| `Alt+A` | Rehearsal audio for this slide (disabled with a toast if the MP3 is stale or `mpv` is missing) |
| `?` / `F1` | Help |
| `Ctrl+Q` | Quit. In the dialog, `Enter` and `Esc` mean **Stay**; exit with a second `Ctrl+Q` or the button. |

**Mouse:** left-click an on-slide link to follow it; it is pushed onto history. `Shift`+click a link chip to preview it privately. Right-hold anywhere shows the laser.

**Crash recovery:** HyprBeamer saves the slide, timer and ink continuously. After a crash, relaunch with `./present_defense.sh --resume`. Without `--resume`, a "Restore Session" banner appears instead. It dismisses itself on the first advance; clicking it moves the projector to the saved slide.
