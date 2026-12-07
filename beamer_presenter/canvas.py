#!/usr/bin/env python3
"""
Synchronized 16:9 Vector Slide Canvas for HyprBeamer (Speaker Current, Next & Audience Stage).

Features:
  - HiDPI sharpness: the slide rect is snapped to whole device pixels of the actual cairo target
    (`ctx.get_target().get_device_scale()`), so the cached 1.0x surface blits at identity scale
    (no fractional bilinear resample). `target_base_pixel_size()` returns exactly the width the last
    draw used, so prefetched surfaces hit the same cache key.
  - Viewport zoom up to 6.0x: when the engine offers `get_zoom_view_surface`, only the visible
    viewport is rendered at device resolution. While a new viewport renders, the stretched base and
    the previous viewport are painted underneath (no white flash, no blur pop).
  - Zoom gestures: Ctrl+Scroll / zoom-tool scroll (anchored at the cursor), double-click toggle
    (2.2x <-> 1.0x), Shift+Left-drag box zoom, touchpad pinch, and `zoom_at_pointer()` for the `Z` key.
  - Link hit targets padded by 6 px with nearest-box tie-breaking, plus an instant hover card
    (`describe_link` text + cached target thumbnail) on the speaker canvas only.
  - Audience Freeze isolation (`frozen_*` snapshots), `push_current_to_audience()` re-snapshot
    without unfreezing, and live ink when the speaker is back on the frozen page.
  - High-contrast laser (crimson core, dark + white rings, 220 ms fading trail, scroll-to-resize),
    feathered spotlight that does not flicker at slide edges, MULTIPLY highlighter that keeps black
    text black, smoothed pen strokes, Shift straight lines with angle snapping, and arrowheads.
  - True Undo (`Ctrl+Z`) even after `Clear Ink (C)`, `Ctrl+Click` guard on external URLs, and
    release-triggered links (drag-panning over link badges never triggers accidental jumps).
"""

from __future__ import annotations

import copy
from collections import deque
from dataclasses import dataclass, field
import math
import time
from typing import Any, Callable
import webbrowser
import cairo
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gtk  # noqa: E402

try:  # Pango gives glyph fallback (→, ↩, ·) and ellipsizing for the hover card.
    gi.require_version("Pango", "1.0")
    gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo  # noqa: E402

    _HAVE_PANGO = True
except (ImportError, ValueError):  # pragma: no cover - fallback to cairo toy text
    Pango = None  # type: ignore[assignment]
    PangoCairo = None  # type: ignore[assignment]
    _HAVE_PANGO = False

from .pdf_engine import PdfEngine, PdfLinkBox  # noqa: E402

MAX_ZOOM: float = 6.0
HIT_PAD_PX: float = 6.0
LASER_TRAIL_SEC: float = 0.22
DOUBLE_CLICK_ZOOM: float = 2.2
ZOOM_ANIM_SEC: float = 0.14

PEN_PALETTE: list[tuple[str, tuple[float, float, float]]] = [
    ("Crimson", (0.90, 0.18, 0.22)),
    ("Teal", (0.06, 0.76, 0.64)),
    ("Amber", (0.96, 0.62, 0.04)),
    ("Sky", (0.22, 0.68, 0.98)),
]
HL_PALETTE: list[tuple[str, tuple[float, float, float]]] = [
    ("Yellow", (1.0, 0.86, 0.10)),
    ("Teal", (0.20, 0.85, 0.80)),
    ("Pink", (1.0, 0.45, 0.70)),
    ("Green", (0.50, 0.95, 0.40)),
]


@dataclass
class InkStroke:
    points: list[tuple[float, float]] = field(default_factory=list)  # normalized [0, 1] slide coords
    rgba: tuple[float, float, float, float] = (0.88, 0.16, 0.22, 0.95)
    width_rel: float = 0.0038  # relative to unzoomed slide width
    kind: str = "pen"  # "pen" | "highlighter"
    arrow: bool = False  # draw an arrowhead at the last point

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "points": [[round(px, 5), round(py, 5)] for px, py in self.points],
            "rgba": [round(c, 4) for c in self.rgba],
            "width_rel": round(self.width_rel, 6),
            "kind": self.kind,
        }
        if self.arrow:
            d["arrow"] = True
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> InkStroke:
        pts = [(float(p[0]), float(p[1])) for p in d.get("points", []) if isinstance(p, (list, tuple)) and len(p) == 2]
        rgba_raw = d.get("rgba", [0.90, 0.18, 0.22, 0.95])
        rgba = (float(rgba_raw[0]), float(rgba_raw[1]), float(rgba_raw[2]), float(rgba_raw[3]))
        kind = str(d.get("kind", "highlighter" if rgba[3] < 0.5 else "pen"))
        if kind not in ("pen", "highlighter"):
            kind = "pen"
        return cls(
            points=pts,
            rgba=rgba,
            width_rel=float(d.get("width_rel", 0.0038)),
            kind=kind,
            arrow=bool(d.get("arrow", False)),
        )


class SharedStageState:
    """Single source of truth shared between Speaker Console and Audience Projector window."""

    HL_PALETTE = HL_PALETTE
    PEN_PALETTE = PEN_PALETTE

    def __init__(self, total_pages: int) -> None:
        self.total_pages = total_pages
        self.current_page: int = 1
        self.frozen: bool = False
        self.frozen_page: int = 1
        self.frozen_zoom: float = 1.0
        self.frozen_zoom_center: tuple[float, float] = (0.5, 0.5)
        self.frozen_strokes: list[InkStroke] = []
        self.frozen_spotlight_rect: tuple[float, float, float, float] | None = None

        self.screen_blank: str = "none"  # "none" | "black" | "white"
        self.tool: str = "pointer"  # "pointer" | "laser" | "spotlight" | "pen" | "highlighter" | "zoom"
        self.pen_color: tuple[float, float, float] = (0.90, 0.18, 0.22)
        self.pen_color_idx: int = 0
        self.hl_color_idx: int = 0
        self.arrow_mode: bool = False
        self.laser_pos: tuple[float, float] | None = None  # normalized [0, 1]
        self.laser_trail: deque[tuple[float, float, float]] = deque(maxlen=96)  # (monotonic_t, nx, ny)
        self.laser_scale: float = 1.0  # 0.6 .. 2.0 (Scroll in laser mode)
        self.spotlight_radius: float = 0.14
        self.spotlight_rect: tuple[float, float, float, float] | None = None  # pinned (x0, y0, x1, y1)

        self.strokes: dict[int, list[InkStroke]] = {}
        self._cleared_strokes_backup: dict[int, list[InkStroke]] = {}
        self.zoom: float = 1.0
        self.zoom_center: tuple[float, float] = (0.5, 0.5)
        self._listeners: list[Callable[[str], None]] = []

    def subscribe(self, cb: Callable[[str], None]) -> None:
        self._listeners.append(cb)

    def notify(self, kind: str = "overlay") -> None:
        for cb in self._listeners:
            cb(kind)

    @property
    def audience_page(self) -> int:
        return self.frozen_page if self.frozen else self.current_page

    @property
    def hl_color(self) -> tuple[float, float, float]:
        return HL_PALETTE[self.hl_color_idx % len(HL_PALETTE)][1]

    @property
    def hl_color_name(self) -> str:
        return HL_PALETTE[self.hl_color_idx % len(HL_PALETTE)][0]

    def _snapshot_frozen(self) -> None:
        self.frozen_page = self.current_page
        self.frozen_zoom = self.zoom
        self.frozen_zoom_center = self.zoom_center
        self.frozen_strokes = copy.deepcopy(self.strokes.get(self.current_page, []))
        self.frozen_spotlight_rect = self.spotlight_rect

    def set_frozen(self, freeze: bool) -> None:
        self.frozen = freeze
        if freeze:
            self._snapshot_frozen()
        self.notify("slide")

    def push_current_to_audience(self) -> bool:
        """While frozen, re-snapshot the projector onto the speaker's current view and STAY frozen."""
        if not self.frozen:
            return False
        self._snapshot_frozen()
        self.notify("freeze")
        return True

    def reset_zoom(self, pdf: PdfEngine | None = None) -> None:
        self.zoom = 1.0
        self.zoom_center = (0.5, 0.5)
        if pdf is not None:
            pdf.clear_zoom_cache()
        self.notify("overlay")

    def cycle_pen_color(self) -> tuple[str, tuple[float, float, float]]:
        """Highlighter tool: cycle HL_PALETTE. Any other tool: cycle PEN_PALETTE and switch to pen."""
        if self.tool == "highlighter":
            self.hl_color_idx = (self.hl_color_idx + 1) % len(HL_PALETTE)
            self.notify("overlay")
            return HL_PALETTE[self.hl_color_idx]
        cur = next((i for i, (_, rgb) in enumerate(PEN_PALETTE) if rgb == self.pen_color), self.pen_color_idx)
        self.pen_color_idx = (cur + 1) % len(PEN_PALETTE)
        name, rgb = PEN_PALETTE[self.pen_color_idx]
        self.pen_color = rgb
        if self.tool != "pen":
            self.tool = "pen"
        self.notify("overlay")
        return (name, rgb)

    def toggle_arrow_mode(self) -> bool:
        self.arrow_mode = not self.arrow_mode
        self.notify("overlay")
        return self.arrow_mode

    def push_laser_point(self, nx: float, ny: float, now: float | None = None) -> None:
        t = time.monotonic() if now is None else now
        self.laser_trail.append((t, nx, ny))
        while self.laser_trail and t - self.laser_trail[0][0] > LASER_TRAIL_SEC:
            self.laser_trail.popleft()

    def laser_trail_active(self, now: float | None = None) -> bool:
        if not self.laser_trail:
            return False
        t = time.monotonic() if now is None else now
        return (t - self.laser_trail[-1][0]) <= LASER_TRAIL_SEC

    def clear_page_ink(self, page: int | None = None) -> bool:
        pg = page or self.current_page
        cur = self.strokes.get(pg, [])
        if cur:
            self._cleared_strokes_backup[pg] = copy.deepcopy(cur)
            cur.clear()
            self.notify("overlay")
            return True
        return False

    def undo_page_ink(self, page: int | None = None) -> bool:
        pg = page or self.current_page
        cur = self.strokes.get(pg, [])
        if cur:
            cur.pop()
            self.notify("overlay")
            return True
        backup = self._cleared_strokes_backup.pop(pg, None)
        if backup:
            self.strokes[pg] = backup
            self.notify("overlay")
            return True
        return False

    def serialize_strokes(self) -> dict[str, list[dict[str, Any]]]:
        return {
            str(pg): [st.to_dict() for st in slist if st.points]
            for pg, slist in self.strokes.items()
            if slist
        }

    def restore_strokes(self, raw: dict[str, Any]) -> None:
        self.strokes.clear()
        for k, v in (raw or {}).items():
            try:
                pg = int(k)
                if 1 <= pg <= self.total_pages and isinstance(v, list):
                    self.strokes[pg] = [InkStroke.from_dict(item) for item in v if isinstance(item, dict)]
            except Exception:
                continue


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = max(0.0, min(r, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def _unpack_view_result(res: Any) -> tuple[Any, tuple[float, float, float] | None]:
    """Accept `(surf, (z, cx, cy))`, `(surf, None)`, `(None, None)`, a bare surface, or None."""
    if res is None:
        return (None, None)
    if isinstance(res, tuple):
        if len(res) == 2:
            surf, params = res
            if params is not None:
                try:
                    params = (float(params[0]), float(params[1]), float(params[2]))
                except Exception:
                    params = None
            return (surf, params)
        return (None, None)
    return (res, None)


class SlideCanvas(Gtk.DrawingArea):
    """
    Roles:
      - "audience": Clean borderless projector view (respects Freeze isolation, never shows link hovers
        or a mouse cursor).
      - "speaker_current": Interactive stage control canvas (links, laser, spotlight, ink, zoom).
      - "speaker_next": Preview of upcoming slide (only redraws on slide change!).
    """

    MAX_ZOOM = MAX_ZOOM
    HIT_PAD_PX = HIT_PAD_PX

    def __init__(
        self,
        pdf_engine: PdfEngine,
        state: SharedStageState,
        role: str = "speaker_current",
        on_navigate: Callable[[int, bool], None] | None = None,
        on_advance: Callable[[int], None] | None = None,
        on_ink_changed: Callable[[], None] | None = None,
        describe_link: Callable[[Any], str] | None = None,
    ) -> None:
        super().__init__()
        self.pdf = pdf_engine
        self.state = state
        self.role = role
        self.on_navigate = on_navigate
        self.on_advance = on_advance
        self.on_ink_changed = on_ink_changed
        self.describe_link = describe_link

        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_has_tooltip(False)  # Hover card is drawn instantly instead of the ~500 ms GTK tooltip
        self.set_draw_func(self._on_draw)

        self._hover_link: PdfLinkBox | None = None
        self._active_stroke: InkStroke | None = None
        self._right_laser_held: bool = False
        self._pan_start_mouse: tuple[float, float] | None = None
        self._pan_start_center: tuple[float, float] = (0.5, 0.5)
        self._spot_drag_start: tuple[float, float] | None = None
        self._press_widget_xy: tuple[float, float] | None = None
        self._last_pointer_xy: tuple[float, float] | None = None
        self._last_slide_rect: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)
        self._last_drawn_next_page: int | None = -1
        self._last_cursor_name: str | None = None
        self._last_dev_scale: float | None = None
        self._last_base_w: int | None = None
        self._last_alloc: tuple[int, int] | None = None
        self._box_zoom_start: tuple[float, float] | None = None
        self._box_zoom_cur: tuple[float, float] | None = None
        self._pinch_z0: float = 1.0
        self._pinch_anchor: tuple[float, float] | None = None
        self._trail_tick_id: int | None = None
        self._zoom_anim: dict[str, Any] | None = None
        self._zoom_anim_tick_id: int | None = None

        if role == "audience":
            self._set_cursor("none")  # Never show a stray mouse arrow on the projector

        self.state.subscribe(self._on_state_event)
        self._setup_controllers()

    # ------------------------------------------------------------------
    # State plumbing
    # ------------------------------------------------------------------
    def _on_state_event(self, kind: str) -> None:
        if self.role == "speaker_next":
            nxt = self._display_page()
            if kind != "slide" and nxt == self._last_drawn_next_page:
                return
        elif self.state.laser_trail and self.state.laser_trail_active():
            self._ensure_trail_tick()
        self.queue_draw()

    def _set_cursor(self, name: str) -> None:
        if name != self._last_cursor_name:
            self._last_cursor_name = name
            self.set_cursor_from_name(name)

    def _ensure_trail_tick(self) -> None:
        if self._trail_tick_id is not None:
            return

        def _tick(_w: Gtk.Widget, _clock: Gdk.FrameClock) -> bool:
            self.queue_draw()
            if self.state.laser_trail_active():
                return True
            self._trail_tick_id = None
            return False

        self._trail_tick_id = self.add_tick_callback(_tick)

    # ------------------------------------------------------------------
    # Geometry
    # ------------------------------------------------------------------
    def _current_dev_scale(self) -> float:
        return self._last_dev_scale if self._last_dev_scale else self._device_scale()

    def _snapped_device_rect(self, alloc_w: float, alloc_h: float, s: float) -> tuple[int, int, int, int]:
        """Slide rect in whole device pixels; `dh == round(dw / ar)` matches the engine's surface height."""
        pad = 0.0 if self.role == "audience" else 4.0
        ar = self.pdf.aspect_ratio
        aw = max(16.0, alloc_w - 2.0 * pad) * s
        ah = max(9.0, alloc_h - 2.0 * pad) * s
        dw = int(min(math.floor(aw + 1e-6), math.floor(ah * ar) + 1))
        dw = max(16, dw)
        while dw > 16 and int(round(dw / ar)) > ah + 1e-6:
            dw -= 1
        dh = max(9, int(round(dw / ar)))
        dx = int((alloc_w * s - dw) // 2)
        dy = int((alloc_h * s - dh) // 2)
        return (dx, dy, dw, dh)

    def _compute_slide_rect(
        self, alloc_w: float, alloc_h: float, dev_scale: float | None = None
    ) -> tuple[float, float, float, float]:
        s = dev_scale if dev_scale and dev_scale > 0.1 else self._current_dev_scale()
        dx, dy, dw, dh = self._snapped_device_rect(alloc_w, alloc_h, s)
        return (dx / s, dy / s, dw / s, dh / s)

    def target_base_pixel_size(self) -> tuple[int, int] | None:
        w = self.get_width()
        h = self.get_height()
        if w < 64 or h < 36:
            return None
        if self._last_base_w is not None and self._last_alloc == (w, h):
            bw = self._last_base_w
        else:
            s = self._current_dev_scale()
            _, _, dw, _ = self._snapped_device_rect(float(w), float(h), s)
            bw = min(3840, max(128, dw))
        bh = max(72, int(round(bw / self.pdf.aspect_ratio)))
        return (bw, bh)

    def _display_page(self) -> int | None:
        if self.role == "audience":
            return self.state.audience_page
        if self.role == "speaker_current":
            return self.state.current_page
        if self.role == "speaker_next":
            nxt = self.state.current_page + 1
            return nxt if nxt <= self.pdf.total_pages else None
        return self.state.current_page

    def _effective_zoom_and_center(self) -> tuple[float, tuple[float, float]]:
        if self.role == "speaker_next":
            return (1.0, (0.5, 0.5))
        if self.role == "audience" and self.state.frozen:
            z = self.state.frozen_zoom
            return (z, self._clamped_zoom_center_vals(self.state.frozen_zoom_center[0], self.state.frozen_zoom_center[1], z))
        z = self.state.zoom
        return (z, self._clamped_zoom_center_vals(self.state.zoom_center[0], self.state.zoom_center[1], z))

    def _widget_to_slide_norm(self, wx: float, wy: float) -> tuple[float, float] | None:
        sx, sy, sw, sh = self._last_slide_rect
        if sw <= 1.0 or sh <= 1.0:
            return None
        ux = (wx - sx) / sw
        uy = (wy - sy) / sh
        if not (0.0 <= ux <= 1.0 and 0.0 <= uy <= 1.0):
            return None
        z, (cx, cy) = self._effective_zoom_and_center()
        if z > 1.001:
            nx = cx + (ux - 0.5) / z
            ny = cy + (uy - 0.5) / z
            return (max(0.0, min(1.0, nx)), max(0.0, min(1.0, ny)))
        return (ux, uy)

    def _norm_to_widget(self, nx: float, ny: float) -> tuple[float, float]:
        sx, sy, sw, sh = self._last_slide_rect
        z, (cx, cy) = self._effective_zoom_and_center()
        if z > 1.001:
            return (sx + (0.5 + (nx - cx) * z) * sw, sy + (0.5 + (ny - cy) * z) * sh)
        return (sx + nx * sw, sy + ny * sh)

    def _pointer_in_slide(self, wx: float, wy: float) -> bool:
        sx, sy, sw, sh = self._last_slide_rect
        return sx <= wx <= sx + sw and sy <= wy <= sy + sh

    @staticmethod
    def _clamped_zoom_center_vals(cx: float, cy: float, z: float) -> tuple[float, float]:
        half = 0.5 / max(1.0, z)
        return (max(half, min(1.0 - half, cx)), max(half, min(1.0 - half, cy)))

    def _hit_link(self, page: int, wx: float, wy: float) -> PdfLinkBox | None:
        """Nearest link within HIT_PAD_PX of the pointer; ties broken by distance to the box centre."""
        best: PdfLinkBox | None = None
        best_key: tuple[float, float] | None = None
        for lk in self.pdf.get_links(page):
            x0, y0 = self._norm_to_widget(lk.x0, lk.y0)
            x1, y1 = self._norm_to_widget(lk.x1, lk.y1)
            d = math.hypot(max(x0 - wx, 0.0, wx - x1), max(y0 - wy, 0.0, wy - y1))
            if d <= HIT_PAD_PX:
                key = (d, math.hypot(wx - (x0 + x1) * 0.5, wy - (y0 + y1) * 0.5))
                if best_key is None or key < best_key:
                    best, best_key = lk, key
        return best

    # ------------------------------------------------------------------
    # Controllers
    # ------------------------------------------------------------------
    def _setup_controllers(self) -> None:
        if self.role == "audience":
            return  # Audience projector never exposes mouse cursors/clicks on hyperlinks

        if self.role == "speaker_next":
            click_next = Gtk.GestureClick.new()
            click_next.set_button(1)
            click_next.connect("released", lambda _g, _n, _x, _y: self.on_advance(1) if self.on_advance else None)
            self.add_controller(click_next)
            return

        # Speaker Current Stage interactive controllers
        motion = Gtk.EventControllerMotion.new()
        motion.connect("motion", self._on_motion)
        motion.connect("leave", self._on_leave)
        self.add_controller(motion)

        click = Gtk.GestureClick.new()
        click.set_button(1)
        click.connect("pressed", self._on_click_pressed)
        click.connect("released", self._on_click_released)
        self.add_controller(click)

        drag = Gtk.GestureDrag.new()
        drag.set_button(1)
        drag.connect("drag-begin", self._on_drag_begin)
        drag.connect("drag-update", self._on_drag_update)
        drag.connect("drag-end", self._on_drag_end)
        self.add_controller(drag)

        # Middle-button pan anytime when zoomed
        mdrag = Gtk.GestureDrag.new()
        mdrag.set_button(2)
        mdrag.connect("drag-begin", self._on_mid_drag_begin)
        mdrag.connect("drag-update", self._on_mid_drag_update)
        mdrag.connect("drag-end", self._on_mid_drag_end)
        self.add_controller(mdrag)

        rclick = Gtk.GestureClick.new()
        rclick.set_button(3)
        rclick.connect("pressed", self._on_right_pressed)
        rclick.connect("released", self._on_right_released)
        rclick.connect("cancel", lambda *_: self._clear_right_laser())
        self.add_controller(rclick)

        scroll = Gtk.EventControllerScroll.new(Gtk.EventControllerScrollFlags.VERTICAL)
        scroll.connect("scroll", self._on_scroll)
        self.add_controller(scroll)

        # Touchpad / touchscreen pinch-to-zoom
        pinch = Gtk.GestureZoom.new()
        pinch.connect("begin", self._on_pinch_begin)
        pinch.connect("scale-changed", self._on_pinch_scale_changed)
        pinch.connect("end", self._on_pinch_end)
        self.add_controller(pinch)

    def _idle_cursor_name(self) -> str:
        tool = self.state.tool
        if tool in ("laser", "spotlight") or self._right_laser_held:
            return "crosshair"
        if tool in ("pen", "highlighter"):
            return "crosshair"
        if tool == "zoom":
            return "grab" if self.state.zoom > 1.001 else "zoom-in"
        return "grab" if self.state.zoom > 1.001 else "default"

    def _clear_right_laser(self) -> None:
        self._right_laser_held = False
        if self.state.tool not in ("laser", "spotlight"):
            self.state.laser_pos = None
            self._set_cursor(self._idle_cursor_name())
            self.state.notify("overlay")

    def _set_hover(self, hit: PdfLinkBox | None) -> None:
        if hit != self._hover_link:
            self._hover_link = hit
            self.queue_draw()

    def _on_motion(self, _ctrl: Gtk.EventControllerMotion, x: float, y: float) -> None:
        self._last_pointer_xy = (x, y)
        pt = self._widget_to_slide_norm(x, y)
        if pt is None:
            self._set_hover(None)
            self._set_cursor("default")
            # Spotlight keeps its last position at the slide edge so the projector never undims/flickers.
            if self.state.laser_pos is not None and self.state.tool != "spotlight":
                self.state.laser_pos = None
                self.state.notify("overlay")
            return

        nx, ny = pt
        if self.state.tool in ("laser", "spotlight") or self._right_laser_held:
            self.state.laser_pos = (nx, ny)
            if self.state.tool != "spotlight":
                self.state.push_laser_point(nx, ny)
            self.state.notify("overlay")
            self._set_cursor("crosshair")
            return

        pg = self._display_page()
        if pg is not None and self.state.tool == "pointer":
            hit = self._hit_link(pg, x, y)
            self._set_hover(hit)
            self._set_cursor("pointer" if hit else self._idle_cursor_name())
        else:
            self._set_hover(None)
            self._set_cursor(self._idle_cursor_name())

    def _on_leave(self, _ctrl: Gtk.EventControllerMotion) -> None:
        self._last_pointer_xy = None
        self._right_laser_held = False
        self._set_hover(None)
        self._set_cursor("default")
        if self.state.laser_pos is not None and self.state.tool != "spotlight":
            self.state.laser_pos = None
            self.state.notify("overlay")

    def _on_click_pressed(self, _gesture: Gtk.GestureClick, _n_press: int, x: float, y: float) -> None:
        self._press_widget_xy = (x, y)

    def _on_click_released(self, gesture: Gtk.GestureClick, n_press: int, x: float, y: float) -> None:
        press_xy = self._press_widget_xy
        self._press_widget_xy = None
        if press_xy is not None and math.hypot(x - press_xy[0], y - press_xy[1]) > 5.0:
            return  # Was a drag (ink / spotlight box / zoom pan / box zoom), NOT a click!

        if self.state.tool == "spotlight" and self.state.spotlight_rect is not None:
            self.state.spotlight_rect = None
            self.state.notify("overlay")
            return

        pt = self._widget_to_slide_norm(x, y)
        if pt is None:
            return

        pg = self._display_page()
        hit = self._hit_link(pg, x, y) if (pg is not None and self.state.tool == "pointer") else None
        if hit is not None:
            mods = gesture.get_current_event_state()
            ctrl_held = bool(mods & Gdk.ModifierType.CONTROL_MASK)
            if hit.target_page is not None and self.on_navigate:
                self.on_navigate(hit.target_page, True)
            elif hit.uri and ctrl_held:
                webbrowser.open(hit.uri)
            return

        if n_press == 2 and self.state.tool in ("pointer", "zoom"):
            if self.state.zoom > 1.01:
                self.reset_zoom()
            else:
                self._animate_zoom_to(DOUBLE_CLICK_ZOOM, self._anchored_center(DOUBLE_CLICK_ZOOM, x, y))

    def _on_right_pressed(self, _gesture: Gtk.GestureClick, _n_press: int, x: float, y: float) -> None:
        self._right_laser_held = True
        pt = self._widget_to_slide_norm(x, y)
        self.state.laser_pos = pt
        if pt is not None and self.state.tool != "spotlight":
            self.state.push_laser_point(pt[0], pt[1])
        self._set_cursor("crosshair")
        self.state.notify("overlay")

    def _on_right_released(self, _gesture: Gtk.GestureClick, _n_press: int, _x: float, _y: float) -> None:
        self._clear_right_laser()

    # ------------------------------------------------------------------
    # Ink
    # ------------------------------------------------------------------
    def _begin_new_ink_stroke(self, pt: tuple[float, float]) -> None:
        is_hl = self.state.tool == "highlighter"
        r, g, b = self.state.hl_color if is_hl else self.state.pen_color
        alpha = 0.55 if is_hl else 0.95
        base_w = 0.016 if is_hl else 0.0040
        # Normalize width by zoom so zoomed-in equation annotations stay fine and crisp!
        w_rel = base_w / max(1.0, self.state.zoom)
        stroke = InkStroke(
            points=[pt],
            rgba=(r, g, b, alpha),
            width_rel=w_rel,
            kind="highlighter" if is_hl else "pen",
            arrow=bool(self.state.arrow_mode and not is_hl),
        )
        pg = self.state.current_page
        self.state.strokes.setdefault(pg, []).append(stroke)
        self._active_stroke = stroke
        self.state.notify("overlay")

    def _snap_straight_point(self, p0: tuple[float, float], pt: tuple[float, float]) -> tuple[float, float]:
        """Snap to 0/45/90 degree multiples when within 8 degrees (in true aspect-corrected slide space)."""
        ar = self.pdf.aspect_ratio
        dx, dy = (pt[0] - p0[0]) * ar, pt[1] - p0[1]
        if abs(dx) < 1e-9 and abs(dy) < 1e-9:
            return pt
        a = math.atan2(dy, dx)
        s = round(a / (math.pi / 4)) * (math.pi / 4)
        if abs(a - s) < math.radians(8.0):
            length = math.hypot(dx, dy)
            pt = (p0[0] + length * math.cos(s) / ar, p0[1] + length * math.sin(s))
        return (max(0.0, min(1.0, pt[0])), max(0.0, min(1.0, pt[1])))

    # ------------------------------------------------------------------
    # Left drag: ink / spotlight box / laser / pan / Shift box zoom
    # ------------------------------------------------------------------
    def _on_drag_begin(self, gesture: Gtk.GestureDrag, start_x: float, start_y: float) -> None:
        mods = gesture.get_current_event_state()
        shift_held = bool(mods & Gdk.ModifierType.SHIFT_MASK)
        if shift_held and self.state.tool in ("pointer", "zoom") and self._pointer_in_slide(start_x, start_y):
            self._cancel_zoom_anim()
            self._box_zoom_start = (start_x, start_y)
            self._box_zoom_cur = (start_x, start_y)
            self._set_cursor("crosshair")
            return

        pt = self._widget_to_slide_norm(start_x, start_y)
        if pt is None:
            return
        if self.state.tool in ("pen", "highlighter"):
            self._begin_new_ink_stroke(pt)
        elif self.state.tool == "spotlight":
            self._spot_drag_start = pt
        elif self.state.zoom > 1.001 and self.state.tool in ("zoom", "pointer"):
            self._cancel_zoom_anim()
            self._pan_start_mouse = (start_x, start_y)
            self._pan_start_center = self.state.zoom_center
            self._set_cursor("grabbing")

    def _on_drag_update(self, gesture: Gtk.GestureDrag, offset_x: float, offset_y: float) -> None:
        ok, sx, sy = gesture.get_start_point()
        if not ok:
            return
        cx, cy = sx + offset_x, sy + offset_y

        if self._box_zoom_start is not None:
            self._box_zoom_cur = (cx, cy)
            self.queue_draw()  # Rubber band is speaker-only: never notify the shared state
            return

        if self.state.tool in ("pen", "highlighter"):
            pt = self._widget_to_slide_norm(cx, cy)
            if pt is None:
                self._active_stroke = None  # Break stroke cleanly on slide exit
                return
            if self._active_stroke is None:
                self._begin_new_ink_stroke(pt)
                return
            mods = gesture.get_current_event_state()
            if mods & Gdk.ModifierType.SHIFT_MASK:
                p0 = self._active_stroke.points[0]
                self._active_stroke.points = [p0, self._snap_straight_point(p0, pt)]
                self.state.notify("overlay")
                return
            last = self._active_stroke.points[-1]
            min_step = 0.0014 / max(1.0, self.state.zoom)
            if math.hypot(pt[0] - last[0], pt[1] - last[1]) > min_step:
                self._active_stroke.points.append(pt)
                self.state.notify("overlay")
        elif self.state.tool == "spotlight" and self._spot_drag_start is not None:
            pt = self._widget_to_slide_norm(cx, cy)
            if pt is not None and math.hypot(offset_x, offset_y) > 8.0:
                x0, x1 = sorted((self._spot_drag_start[0], pt[0]))
                y0, y1 = sorted((self._spot_drag_start[1], pt[1]))
                if (x1 - x0) > 0.015 and (y1 - y0) > 0.015:
                    self.state.spotlight_rect = (x0, y0, x1, y1)
                    self.state.notify("overlay")
        elif self.state.tool == "laser":
            pt = self._widget_to_slide_norm(cx, cy)
            self.state.laser_pos = pt
            if pt is not None:
                self.state.push_laser_point(pt[0], pt[1])
            self.state.notify("overlay")
        elif self._pan_start_mouse is not None and math.hypot(offset_x, offset_y) > 4.0:
            self._pan_by(offset_x, offset_y)

    def _on_drag_end(self, _gesture: Gtk.GestureDrag, _offset_x: float, _offset_y: float) -> None:
        if self._box_zoom_start is not None:
            start, cur = self._box_zoom_start, self._box_zoom_cur or self._box_zoom_start
            self._box_zoom_start = None
            self._box_zoom_cur = None
            self._finish_box_zoom(start, cur)
            self._set_cursor(self._idle_cursor_name())
            self.queue_draw()
            return
        if self._active_stroke is not None:
            self._active_stroke = None
            if self.on_ink_changed:
                self.on_ink_changed()
        self._spot_drag_start = None
        if self._pan_start_mouse is not None:
            self._pan_start_mouse = None
            self._set_cursor(self._idle_cursor_name())

    def _pan_by(self, offset_x: float, offset_y: float) -> None:
        _, _, sw, sh = self._last_slide_rect
        if sw > 1 and sh > 1:
            dx = -offset_x / (sw * self.state.zoom)
            dy = -offset_y / (sh * self.state.zoom)
            self.state.zoom_center = self._clamped_zoom_center_vals(
                self._pan_start_center[0] + dx,
                self._pan_start_center[1] + dy,
                self.state.zoom,
            )
            self.state.notify("overlay")

    def _finish_box_zoom(self, a: tuple[float, float], b: tuple[float, float]) -> None:
        sx, sy, sw, sh = self._last_slide_rect
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 8.0 or sw <= 1.0 or sh <= 1.0:
            return

        def clamp_w(p: tuple[float, float]) -> tuple[float, float]:
            return (max(sx, min(sx + sw, p[0])), max(sy, min(sy + sh, p[1])))

        n0 = self._widget_to_slide_norm(*clamp_w(a))
        n1 = self._widget_to_slide_norm(*clamp_w(b))
        if n0 is None or n1 is None:
            return
        wn = abs(n1[0] - n0[0])
        hn = abs(n1[1] - n0[1])
        if wn < 1e-4 and hn < 1e-4:
            return
        z = max(1.0, min(MAX_ZOOM, min(1.0 / max(wn, 1e-4), 1.0 / max(hn, 1e-4))))
        center = ((n0[0] + n1[0]) * 0.5, (n0[1] + n1[1]) * 0.5)
        self._animate_zoom_to(z, self._clamped_zoom_center_vals(center[0], center[1], z))

    # ------------------------------------------------------------------
    # Middle-button pan
    # ------------------------------------------------------------------
    def _on_mid_drag_begin(self, _g: Gtk.GestureDrag, x: float, y: float) -> None:
        if self.state.zoom > 1.001:
            self._cancel_zoom_anim()
            self._pan_start_mouse = (x, y)
            self._pan_start_center = self.state.zoom_center
            self._set_cursor("grabbing")

    def _on_mid_drag_update(self, _g: Gtk.GestureDrag, ox: float, oy: float) -> None:
        if self._pan_start_mouse is not None:
            self._pan_by(ox, oy)

    def _on_mid_drag_end(self, _g: Gtk.GestureDrag, _ox: float, _oy: float) -> None:
        if self._pan_start_mouse is not None:
            self._pan_start_mouse = None
            self._set_cursor(self._idle_cursor_name())

    # ------------------------------------------------------------------
    # Zoom helpers
    # ------------------------------------------------------------------
    def _anchored_center(self, new_z: float, wx: float | None, wy: float | None) -> tuple[float, float]:
        """Centre that keeps the slide point under widget (wx, wy) fixed when zooming to `new_z`."""
        old_z = max(1.0, self.state.zoom)
        old_cx, old_cy = self._clamped_zoom_center_vals(self.state.zoom_center[0], self.state.zoom_center[1], old_z)
        sx, sy, sw, sh = self._last_slide_rect
        if wx is None or wy is None or sw <= 1.0 or sh <= 1.0:
            return self._clamped_zoom_center_vals(old_cx, old_cy, new_z)
        ux = max(0.0, min(1.0, (wx - sx) / sw))
        uy = max(0.0, min(1.0, (wy - sy) / sh))
        anchor_nx = old_cx + (ux - 0.5) / old_z
        anchor_ny = old_cy + (uy - 0.5) / old_z
        new_cx = anchor_nx - (ux - 0.5) / new_z
        new_cy = anchor_ny - (uy - 0.5) / new_z
        return self._clamped_zoom_center_vals(new_cx, new_cy, new_z)

    def _apply_zoom_anchored(
        self, new_z: float, wx: float | None, wy: float | None, allow_reset: bool = True
    ) -> None:
        self._cancel_zoom_anim()
        new_z = max(1.0, min(MAX_ZOOM, new_z))
        if new_z <= 1.02:
            if allow_reset:
                self.state.reset_zoom(self.pdf)
            else:
                self.state.zoom = 1.0
                self.state.zoom_center = (0.5, 0.5)
                self.state.notify("overlay")
            return
        self.state.zoom_center = self._anchored_center(new_z, wx, wy)
        self.state.zoom = new_z
        self.state.notify("overlay")

    def reset_zoom(self, animate: bool = True) -> None:
        if animate and self.state.zoom > 1.01:
            self._animate_zoom_to(1.0, (0.5, 0.5))
        else:
            self._cancel_zoom_anim()
            self.state.reset_zoom(self.pdf)

    def zoom_at_pointer(self, target_z: float = 2.0) -> bool:
        """`Z` key helper. Zooms at the pointer (or slide centre); resets if already zoomed.

        Returns True when the view is zoomed in afterwards, False when it was reset to 1.0x.
        """
        if self.state.zoom > 1.01:
            self.reset_zoom()
            return False
        target_z = max(1.0, min(MAX_ZOOM, target_z))
        xy = self._last_pointer_xy
        if xy is not None and self._pointer_in_slide(*xy):
            center = self._anchored_center(target_z, xy[0], xy[1])
        else:
            center = (0.5, 0.5)
        self._animate_zoom_to(target_z, center)
        return True

    def _cancel_zoom_anim(self) -> None:
        self._zoom_anim = None
        if self._zoom_anim_tick_id is not None:
            try:
                self.remove_tick_callback(self._zoom_anim_tick_id)
            except Exception:
                pass
            self._zoom_anim_tick_id = None

    def _animate_zoom_to(self, target_z: float, target_center: tuple[float, float]) -> None:
        """~140 ms ease-out lerp of the visible viewport so the committee can follow the jump."""
        self._cancel_zoom_anim()
        target_z = max(1.0, min(MAX_ZOOM, target_z))
        tcx, tcy = self._clamped_zoom_center_vals(target_center[0], target_center[1], target_z)
        if not self.get_mapped():
            self._finish_zoom_at(target_z, (tcx, tcy))
            return
        z0 = max(1.0, self.state.zoom)
        c0 = self._clamped_zoom_center_vals(self.state.zoom_center[0], self.state.zoom_center[1], z0)
        w0, w1 = 1.0 / z0, 1.0 / target_z
        self._zoom_anim = {
            "t0": None,
            "w0": w0,
            "l0": c0[0] - w0 * 0.5,
            "t_0": c0[1] - w0 * 0.5,
            "w1": w1,
            "l1": tcx - w1 * 0.5,
            "t_1": tcy - w1 * 0.5,
            "z1": target_z,
            "c1": (tcx, tcy),
        }

        def _tick(_w: Gtk.Widget, clock: Gdk.FrameClock) -> bool:
            anim = self._zoom_anim
            if anim is None:
                self._zoom_anim_tick_id = None
                return False
            now = clock.get_frame_time() / 1e6
            if anim["t0"] is None:
                anim["t0"] = now
            t = min(1.0, (now - anim["t0"]) / ZOOM_ANIM_SEC)
            e = 1.0 - (1.0 - t) ** 3
            if t >= 1.0:
                self._zoom_anim = None
                self._zoom_anim_tick_id = None
                self._finish_zoom_at(anim["z1"], anim["c1"])
                return False
            w = anim["w0"] + (anim["w1"] - anim["w0"]) * e
            left = anim["l0"] + (anim["l1"] - anim["l0"]) * e
            top = anim["t_0"] + (anim["t_1"] - anim["t_0"]) * e
            z = max(1.0, 1.0 / max(1e-6, w))
            self.state.zoom = z
            self.state.zoom_center = self._clamped_zoom_center_vals(left + w * 0.5, top + w * 0.5, z)
            self.state.notify("overlay")
            return True

        self._zoom_anim_tick_id = self.add_tick_callback(_tick)

    def _finish_zoom_at(self, z: float, center: tuple[float, float]) -> None:
        if z <= 1.02:
            self.state.reset_zoom(self.pdf)
            return
        self.state.zoom = z
        self.state.zoom_center = self._clamped_zoom_center_vals(center[0], center[1], z)
        self.state.notify("overlay")

    # Pinch-to-zoom -----------------------------------------------------
    def _on_pinch_begin(self, gesture: Gtk.GestureZoom, _seq: Any) -> None:
        self._cancel_zoom_anim()
        self._pinch_z0 = max(1.0, self.state.zoom)
        ok, ax, ay = gesture.get_bounding_box_center()
        if ok:
            self._pinch_anchor = (ax, ay)
        else:
            self._pinch_anchor = self._last_pointer_xy

    def _on_pinch_scale_changed(self, _gesture: Gtk.GestureZoom, scale: float) -> None:
        anchor = self._pinch_anchor or (None, None)
        self._apply_zoom_anchored(self._pinch_z0 * max(0.05, scale), anchor[0], anchor[1], allow_reset=False)

    def _on_pinch_end(self, _gesture: Gtk.GestureZoom, _seq: Any) -> None:
        self._pinch_anchor = None
        if self.state.zoom <= 1.02:
            self.state.reset_zoom(self.pdf)

    # Scroll --------------------------------------------------------------
    def _on_scroll(self, ctrl: Gtk.EventControllerScroll, _dx: float, dy: float) -> bool:
        if abs(dy) < 1e-4:
            return False  # Ignore Wayland 0.0 touchpad kinetic-stop events!

        mods = ctrl.get_current_event_state()
        ctrl_held = bool(mods & Gdk.ModifierType.CONTROL_MASK)

        # In Spotlight mode (without Ctrl), scroll wheel resizes spotlight radius smoothly!
        if self.state.tool == "spotlight" and not ctrl_held and self.state.spotlight_rect is None:
            step = -0.018 * max(-2.5, min(2.5, dy))
            self.state.spotlight_radius = max(0.045, min(0.38, self.state.spotlight_radius + step))
            self.state.notify("overlay")
            return True

        # In Laser mode (without Ctrl), scroll resizes the laser dot (0.6x .. 2.0x).
        if self.state.tool == "laser" and not ctrl_held:
            factor = math.pow(1.08, -max(-2.5, min(2.5, dy)))
            self.state.laser_scale = max(0.6, min(2.0, self.state.laser_scale * factor))
            self.state.notify("overlay")
            return True

        if ctrl_held or self.state.tool == "zoom":
            clamped_dy = max(-3.0, min(3.0, dy))
            factor = math.pow(1.18, -clamped_dy)
            new_z = self.state.zoom * factor
            xy = self._last_pointer_xy
            self._apply_zoom_anchored(new_z, xy[0] if xy else None, xy[1] if xy else None)
            return True
        return False

    def _device_scale(self) -> float:
        native = self.get_native()
        if native is not None:
            surf = native.get_surface()
            if surf is not None and hasattr(surf, "get_scale"):
                sc = float(surf.get_scale())
                if sc > 0.5:
                    return sc
        return float(self.get_scale_factor() or 1)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def _paint_surface_rect(
        self, ctx: cairo.Context, surf: cairo.ImageSurface, x: float, y: float, w: float, h: float
    ) -> None:
        sw_px, sh_px = surf.get_width(), surf.get_height()
        if sw_px <= 0 or sh_px <= 0 or w <= 0 or h <= 0:
            return
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(w / sw_px, h / sh_px)
        ctx.set_source_surface(surf, 0.0, 0.0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.paint()
        ctx.restore()

    def _paint_slide(
        self,
        ctx: cairo.Context,
        pg: int,
        rect: tuple[float, float, float, float],
        dev_rect: tuple[int, int, int, int],
        base_w: int,
        zoom: float,
        zcx: float,
        zcy: float,
        dev_scale: float,
    ) -> None:
        sx, sy, sw, sh = rect
        _, _, dw, dh = dev_rect
        ctx.save()
        ctx.rectangle(sx, sy, sw, sh)
        ctx.clip()

        if zoom <= 1.001:
            self._paint_surface_rect(ctx, self.pdf.render_surface(pg, base_w), sx, sy, sw, sh)
            ctx.restore()
            return

        if hasattr(self.pdf, "get_zoom_view_surface"):
            try:
                res = self.pdf.get_zoom_view_surface(
                    f"{self.role}:{pg}", pg, dw, dh, zoom, zcx, zcy, on_ready=self.queue_draw
                )
            except Exception:
                res = None
            vsurf, vparams = _unpack_view_result(res)
            if vsurf is not None and vparams is None:
                self._paint_surface_rect(ctx, vsurf, sx, sy, sw, sh)  # Engine says: exact viewport
                ctx.restore()
                return
            if vsurf is not None and vparams is not None:
                z0, cx0, cy0 = vparams
                z0 = max(1.0, z0)
                l0, t0 = cx0 - 0.5 / z0, cy0 - 0.5 / z0
                vx = sx + sw * (0.5 + (l0 - zcx) * zoom)
                vy = sy + sh * (0.5 + (t0 - zcy) * zoom)
                vw_l = sw * zoom / z0
                vh_l = sh * zoom / z0
                tol = 0.25 / max(1.0, dev_scale)
                if abs(vx - sx) <= tol and abs(vy - sy) <= tol and abs(vw_l - sw) <= tol and abs(vh_l - sh) <= tol:
                    self._paint_surface_rect(ctx, vsurf, sx, sy, sw, sh)  # Exact: identity device blit
                    ctx.restore()
                    return
                # Stale viewport while the new one renders: stretched base underneath, old viewport on top.
                self._paint_zoomed_base(ctx, pg, rect, base_w, zoom, zcx, zcy)
                self._paint_surface_rect(ctx, vsurf, vx, vy, vw_l, vh_l)
                ctx.restore()
                return
            self._paint_zoomed_base(ctx, pg, rect, base_w, zoom, zcx, zcy)
            ctx.restore()
            return

        # Legacy engine: whole-page zoom surface (capped at 4608 px) or the 1.0x base while rendering.
        zoom_w = min(4608, max(base_w, int(round(sw * dev_scale * zoom))))
        surf = self.pdf.get_zoom_or_base_surface(
            slot_id=self.role,
            page_num=pg,
            base_w=base_w,
            zoom_w=zoom_w,
            on_sharp_ready=self.queue_draw,
        )
        origin_x = sx + sw * 0.5 - zcx * sw * zoom
        origin_y = sy + sh * 0.5 - zcy * sh * zoom
        self._paint_surface_rect(ctx, surf, origin_x, origin_y, sw * zoom, sh * zoom)
        ctx.restore()

    def _paint_zoomed_base(
        self,
        ctx: cairo.Context,
        pg: int,
        rect: tuple[float, float, float, float],
        base_w: int,
        zoom: float,
        zcx: float,
        zcy: float,
    ) -> None:
        sx, sy, sw, sh = rect
        base = self.pdf.render_surface(pg, base_w)
        origin_x = sx + sw * 0.5 - zcx * sw * zoom
        origin_y = sy + sh * 0.5 - zcy * sh * zoom
        self._paint_surface_rect(ctx, base, origin_x, origin_y, sw * zoom, sh * zoom)

    @staticmethod
    def _stroke_path(ctx: cairo.Context, pts: list[tuple[float, float]]) -> None:
        """Quadratic midpoint spline through widget-space points (smooth, no 60 Hz jaggies)."""
        ctx.move_to(*pts[0])
        if len(pts) == 2:
            ctx.line_to(*pts[1])
            return
        cur = pts[0]
        for i in range(1, len(pts) - 1):
            ctrl = pts[i]
            mid = ((pts[i][0] + pts[i + 1][0]) * 0.5, (pts[i][1] + pts[i + 1][1]) * 0.5)
            c1 = (cur[0] + 2.0 / 3.0 * (ctrl[0] - cur[0]), cur[1] + 2.0 / 3.0 * (ctrl[1] - cur[1]))
            c2 = (mid[0] + 2.0 / 3.0 * (ctrl[0] - mid[0]), mid[1] + 2.0 / 3.0 * (ctrl[1] - mid[1]))
            ctx.curve_to(c1[0], c1[1], c2[0], c2[1], mid[0], mid[1])
            cur = mid
        ctx.line_to(*pts[-1])

    @staticmethod
    def _draw_arrowhead(ctx: cairo.Context, pts: list[tuple[float, float]], lw: float, head: float) -> None:
        tip = pts[-1]
        base = pts[0]
        for p in reversed(pts[:-1]):  # Stable direction: first point at least ~0.6 head length back
            base = p
            if math.hypot(tip[0] - p[0], tip[1] - p[1]) >= head * 0.6:
                break
        ang = math.atan2(tip[1] - base[1], tip[0] - base[0])
        if math.hypot(tip[0] - base[0], tip[1] - base[1]) < 1e-3:
            return
        spread = math.radians(24.0)
        left = (tip[0] - head * math.cos(ang - spread), tip[1] - head * math.sin(ang - spread))
        right = (tip[0] - head * math.cos(ang + spread), tip[1] - head * math.sin(ang + spread))
        ctx.move_to(*tip)
        ctx.line_to(*left)
        ctx.line_to(*right)
        ctx.close_path()
        ctx.fill_preserve()
        ctx.set_line_width(max(1.0, lw * 0.6))
        ctx.stroke()

    def _draw_strokes(self, ctx: cairo.Context, strokes: list[InkStroke], rect: tuple[float, float, float, float], zoom: float) -> None:
        sx, sy, sw, sh = rect
        ctx.save()
        ctx.rectangle(sx, sy, sw, sh)
        ctx.clip()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        for st in strokes:
            if not st.points:
                continue
            pts = [self._norm_to_widget(px, py) for px, py in st.points]
            lw = max(1.5, st.width_rel * sw * zoom)
            is_hl = st.kind == "highlighter"
            ctx.save()
            if is_hl:
                # MULTIPLY keeps black text pure black under yellow/teal highlights.
                ctx.set_operator(cairo.OPERATOR_MULTIPLY)
                ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            else:
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(*st.rgba)
            if len(pts) == 1:
                if is_hl:
                    ctx.rectangle(pts[0][0] - lw * 0.25, pts[0][1] - lw * 0.5, lw * 0.5, lw)
                else:
                    ctx.arc(pts[0][0], pts[0][1], lw * 0.5, 0.0, 2.0 * math.pi)
                ctx.fill()
            else:
                ctx.set_line_width(lw)
                self._stroke_path(ctx, pts)
                ctx.stroke()
                if st.arrow:
                    head = max(9.0, 0.018 * sw, lw * 4.0)
                    self._draw_arrowhead(ctx, pts, lw, head)
            ctx.restore()
        ctx.restore()

    def _draw_laser(self, ctx: cairo.Context, rect: tuple[float, float, float, float], draw_dot: bool) -> None:
        sx, sy, sw, sh = rect
        r = max(6.0, sw * 0.0095) * max(0.6, min(2.0, self.state.laser_scale))
        now = time.monotonic()
        trail = [(t, nx, ny) for (t, nx, ny) in list(self.state.laser_trail) if now - t <= LASER_TRAIL_SEC]

        ctx.save()
        ctx.rectangle(sx, sy, sw, sh)
        ctx.clip()

        # Tapering 220 ms trail
        if len(trail) >= 2:
            # Isolated group + SOURCE: younger segments replace (not stack on) the joints of older
            # ones, so the round caps never show as darker beads along the trail.
            ctx.push_group()
            ctx.set_operator(cairo.OPERATOR_SOURCE)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            prev = self._norm_to_widget(trail[0][1], trail[0][2])
            for t, nx, ny in trail[1:]:
                cur = self._norm_to_widget(nx, ny)
                k = max(0.0, 1.0 - (now - t) / LASER_TRAIL_SEC)
                if k > 0.02:
                    ctx.set_source_rgba(0.90, 0.08, 0.14, 0.70 * k)
                    ctx.set_line_width(max(1.0, r * 1.25 * k))
                    ctx.move_to(*prev)
                    ctx.line_to(*cur)
                    ctx.stroke()
                prev = cur
            ctx.pop_group_to_source()
            ctx.set_operator(cairo.OPERATOR_OVER)
            ctx.paint()

        if draw_dot and self.state.laser_pos is not None:
            lx, ly = self._norm_to_widget(*self.state.laser_pos)
            if sx <= lx <= sx + sw and sy <= ly <= sy + sh:
                halo = cairo.RadialGradient(lx, ly, r * 0.6, lx, ly, r * 2.4)
                halo.add_color_stop_rgba(0.0, 0.92, 0.08, 0.14, 0.55)
                halo.add_color_stop_rgba(1.0, 0.92, 0.08, 0.14, 0.0)
                ctx.set_source(halo)
                ctx.arc(lx, ly, r * 2.4, 0.0, 2.0 * math.pi)
                ctx.fill()
                # White outer ring (visible on red / dark figures)
                ctx.set_source_rgba(1.0, 1.0, 1.0, 0.85)
                ctx.set_line_width(max(1.2, 0.16 * r))
                ctx.arc(lx, ly, r * 1.18, 0.0, 2.0 * math.pi)
                ctx.stroke()
                # Solid crimson core
                ctx.set_source_rgba(0.86, 0.08, 0.14, 1.0)
                ctx.arc(lx, ly, r, 0.0, 2.0 * math.pi)
                ctx.fill()
                # Thin dark ring (visible on white slides)
                ctx.set_source_rgba(0.12, 0.0, 0.0, 0.75)
                ctx.set_line_width(max(1.2, 0.14 * r))
                ctx.arc(lx, ly, r, 0.0, 2.0 * math.pi)
                ctx.stroke()
                # White hot centre
                ctx.set_source_rgba(1.0, 1.0, 1.0, 0.95)
                ctx.arc(lx, ly, r * 0.35, 0.0, 2.0 * math.pi)
                ctx.fill()
        ctx.restore()

    def _draw_spotlight(
        self,
        ctx: cairo.Context,
        rect: tuple[float, float, float, float],
        zoom: float,
        spot_rect: tuple[float, float, float, float] | None,
        spot_circle: tuple[float, float] | None,
    ) -> None:
        sx, sy, sw, sh = rect
        ctx.save()
        ctx.rectangle(sx, sy, sw, sh)
        ctx.clip()
        if spot_rect is not None:
            rx0, ry0 = self._norm_to_widget(spot_rect[0], spot_rect[1])
            rx1, ry1 = self._norm_to_widget(spot_rect[2], spot_rect[3])
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            ctx.rectangle(sx, sy, sw, sh)
            ctx.rectangle(rx0, ry0, rx1 - rx0, ry1 - ry0)
            ctx.set_source_rgba(0.02, 0.04, 0.08, 0.62)
            ctx.fill()
            ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
            ctx.set_source_rgba(0.96, 0.62, 0.04, 0.95)
            ctx.set_line_width(2.2)
            ctx.rectangle(rx0, ry0, rx1 - rx0, ry1 - ry0)
            ctx.stroke()
        elif spot_circle is not None:
            cx_w, cy_w = self._norm_to_widget(*spot_circle)
            rad = max(24.0, self.state.spotlight_radius * sw * zoom)
            # Feathered mask: clear inside 0.92r, 62% dim beyond 1.08r (radial gradients EXTEND_PAD).
            pat = cairo.RadialGradient(cx_w, cy_w, rad * 0.92, cx_w, cy_w, rad * 1.08)
            pat.add_color_stop_rgba(0.0, 0.02, 0.04, 0.08, 0.0)
            pat.add_color_stop_rgba(1.0, 0.02, 0.04, 0.08, 0.62)
            pat.set_extend(cairo.EXTEND_PAD)
            ctx.set_source(pat)
            ctx.paint()
            ctx.set_source_rgba(0.96, 0.62, 0.04, 0.55)
            ctx.set_line_width(1.6)
            ctx.arc(cx_w, cy_w, rad, 0.0, 2.0 * math.pi)
            ctx.stroke()
        ctx.restore()

    def _text_size(self, ctx: cairo.Context, text: str, font_px: float, bold: bool, max_w: float) -> tuple[Any, float, float]:
        if _HAVE_PANGO:
            layout = PangoCairo.create_layout(ctx)
            desc = Pango.FontDescription.from_string(f"Sans {'Bold' if bold else ''}")
            desc.set_absolute_size(font_px * Pango.SCALE)
            layout.set_font_description(desc)
            layout.set_text(text, -1)
            layout.set_width(int(max(10.0, max_w) * Pango.SCALE))
            layout.set_ellipsize(Pango.EllipsizeMode.END)
            w, h = layout.get_pixel_size()
            return (layout, float(w), float(h))
        ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(font_px)
        while len(text) > 4 and ctx.text_extents(text).x_advance > max_w:
            text = text[:-2] + "…"
        ext = ctx.text_extents(text)
        return (text, float(ext.x_advance), font_px * 1.25)

    def _show_text(self, ctx: cairo.Context, handle: Any, x: float, y: float, font_px: float) -> None:
        if _HAVE_PANGO:
            ctx.move_to(x, y)
            PangoCairo.show_layout(ctx, handle)
        else:
            ctx.move_to(x, y + font_px)
            ctx.show_text(handle)

    def _describe_hover(self, lk: PdfLinkBox) -> str:
        if self.describe_link is not None:
            try:
                txt = self.describe_link(lk)
                if txt:
                    return str(txt)
            except Exception:
                pass
        if lk.target_page is not None:
            return f"Jump → Slide {lk.target_page}"
        if lk.uri:
            return f"Ctrl+Click to open {lk.uri}"
        return lk.label or "Link"

    def _draw_hover_card(self, ctx: cairo.Context, rect: tuple[float, float, float, float]) -> None:
        lk = self._hover_link
        if lk is None:
            return
        sx, sy, sw, sh = rect
        x0, y0 = self._norm_to_widget(lk.x0, lk.y0)
        x1, y1 = self._norm_to_widget(lk.x1, lk.y1)

        # Glowing border around the hovered link box
        ctx.save()
        ctx.rectangle(sx, sy, sw, sh)
        ctx.clip()
        pad = 2.0
        _rounded_rect(ctx, x0 - pad, y0 - pad, (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad, 3.0)
        ctx.set_source_rgba(0.05, 0.65, 0.58, 0.16)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.10, 0.85, 0.75, 0.35)
        ctx.set_line_width(5.0)
        ctx.stroke_preserve()
        ctx.set_source_rgba(0.08, 0.80, 0.70, 0.98)
        ctx.set_line_width(1.6)
        ctx.stroke()
        ctx.restore()

        thumb = None
        if lk.target_page is not None and hasattr(self.pdf, "peek_thumbnail"):
            try:
                thumb = self.pdf.peek_thumbnail(lk.target_page)
            except Exception:
                thumb = None

        text = self._describe_hover(lk)
        font_px = 12.5
        inner = 8.0
        max_card_w = max(120.0, min(420.0, sw - 16.0))
        tw = th = 0.0
        if thumb is not None and thumb.get_width() > 0:
            tw = min(200.0, sw * 0.42, max_card_w - 2 * inner)
            th = tw * thumb.get_height() / thumb.get_width()
            if th > sh * 0.45:
                th = sh * 0.45
                tw = th * thumb.get_width() / thumb.get_height()
        handle, txt_w, txt_h = self._text_size(ctx, text, font_px, True, max_card_w - 2 * inner)
        card_w = max(txt_w, tw) + 2 * inner
        card_h = inner + txt_h + ((6.0 + th) if th > 0 else 0.0) + inner

        cx_link = (x0 + x1) * 0.5
        card_x = cx_link - card_w * 0.5
        card_x = max(sx + 6.0, min(sx + sw - 6.0 - card_w, card_x))
        if y1 + 8.0 + card_h <= sy + sh - 6.0:
            card_y = y1 + 8.0
        else:
            card_y = y0 - 8.0 - card_h
        card_y = max(sy + 6.0, min(sy + sh - 6.0 - card_h, card_y))

        ctx.save()
        _rounded_rect(ctx, card_x + 1.5, card_y + 2.5, card_w, card_h, 8.0)
        ctx.set_source_rgba(0.0, 0.0, 0.0, 0.28)
        ctx.fill()
        _rounded_rect(ctx, card_x, card_y, card_w, card_h, 8.0)
        ctx.set_source_rgba(0.06, 0.09, 0.14, 0.95)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.10, 0.80, 0.70, 0.85)
        ctx.set_line_width(1.2)
        ctx.stroke()
        ctx.set_source_rgb(0.95, 0.97, 1.0)
        self._show_text(ctx, handle, card_x + inner, card_y + inner, font_px)
        if thumb is not None and th > 0:
            ty = card_y + inner + txt_h + 6.0
            tx = card_x + (card_w - tw) * 0.5
            self._paint_surface_rect(ctx, thumb, tx, ty, tw, th)
            ctx.set_source_rgba(0.35, 0.45, 0.58, 0.9)
            ctx.set_line_width(1.0)
            ctx.rectangle(tx, ty, tw, th)
            ctx.stroke()
        ctx.restore()

    def _draw_box_zoom_band(self, ctx: cairo.Context, rect: tuple[float, float, float, float]) -> None:
        if self._box_zoom_start is None or self._box_zoom_cur is None:
            return
        sx, sy, sw, sh = rect
        (ax, ay), (bx, by) = self._box_zoom_start, self._box_zoom_cur
        x0, x1 = sorted((max(sx, min(sx + sw, ax)), max(sx, min(sx + sw, bx))))
        y0, y1 = sorted((max(sy, min(sy + sh, ay)), max(sy, min(sy + sh, by))))
        ctx.save()
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
        ctx.set_source_rgba(0.08, 0.16, 0.36, 0.16)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.96, 0.62, 0.04, 0.95)
        ctx.set_line_width(1.6)
        ctx.set_dash([6.0, 4.0])
        ctx.stroke()
        ctx.restore()

    def _on_draw(self, _area: Gtk.DrawingArea, ctx: cairo.Context, width: int, height: int) -> None:
        if self.role == "audience":
            ctx.set_source_rgb(0.0, 0.0, 0.0)
        else:
            ctx.set_source_rgb(0.055, 0.078, 0.118)
        ctx.paint()

        if self.role == "audience" and self.state.screen_blank != "none":
            if self.state.screen_blank == "white":
                ctx.set_source_rgb(1.0, 1.0, 1.0)
            else:
                ctx.set_source_rgb(0.0, 0.0, 0.0)
            ctx.paint()
            return

        pg = self._display_page()
        if self.role == "speaker_next":
            self._last_drawn_next_page = pg

        # Actual raster scale of this cairo target (1.6 fractional or ceil 2), else the surface scale.
        dev_scale = 0.0
        try:
            dsx, _dsy = ctx.get_target().get_device_scale()
            dev_scale = float(dsx)
        except Exception:
            dev_scale = 0.0
        if dev_scale <= 0.1:
            dev_scale = self._device_scale()
        self._last_dev_scale = dev_scale

        dev_rect = self._snapped_device_rect(float(width), float(height), dev_scale)
        dx, dy, dw, dh = dev_rect
        sx, sy, sw, sh = dx / dev_scale, dy / dev_scale, dw / dev_scale, dh / dev_scale
        rect = (sx, sy, sw, sh)
        self._last_slide_rect = rect
        base_w = min(3840, max(128, dw))
        self._last_base_w = base_w
        self._last_alloc = (int(width), int(height))

        if pg is None:
            ctx.set_source_rgb(0.11, 0.15, 0.21)
            ctx.rectangle(sx, sy, sw, sh)
            ctx.fill()
            ctx.set_source_rgb(0.62, 0.69, 0.78)
            ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(max(12.0, sw * 0.042))
            msg = "End of Presentation"
            ext = ctx.text_extents(msg)
            ctx.move_to(sx + (sw - ext.width) * 0.5, sy + (sh + ext.height) * 0.5)
            ctx.show_text(msg)
            return

        zoom, (zcx, zcy) = self._effective_zoom_and_center()
        self._paint_slide(ctx, pg, rect, dev_rect, base_w, zoom, zcx, zcy, dev_scale)

        same_live_page = (
            self.role == "speaker_current"
            or not self.state.frozen
            or self.state.frozen_page == self.state.current_page
        )

        # Synchronized ink (frozen snapshot only while the speaker is on a different page)
        if self.role in ("speaker_current", "audience"):
            if self.role == "audience" and self.state.frozen and not same_live_page:
                page_strokes = self.state.frozen_strokes
            else:
                page_strokes = self.state.strokes.get(pg, [])  # includes the live _active_stroke
            if page_strokes:
                self._draw_strokes(ctx, page_strokes, rect, zoom)

        # Synchronized Stage Spotlight / Curtain Dimmer (`S` key)
        if self.role in ("speaker_current", "audience"):
            spot_rect = (
                self.state.frozen_spotlight_rect
                if (self.role == "audience" and self.state.frozen and not same_live_page)
                else self.state.spotlight_rect
            )
            spot_circle = (
                self.state.laser_pos
                if (self.state.tool == "spotlight" and spot_rect is None and same_live_page)
                else None
            )
            if spot_rect is not None or spot_circle is not None:
                self._draw_spotlight(ctx, rect, zoom, spot_rect, spot_circle)

        # Synchronized Laser Pointer + fading trail
        if self.role in ("speaker_current", "audience") and same_live_page and self.state.tool != "spotlight":
            draw_dot = self.state.laser_pos is not None and (
                self.state.tool == "laser" or self._right_laser_held or self.role == "audience"
            )
            if draw_dot or self.state.laser_trail_active():
                self._draw_laser(ctx, rect, draw_dot)

        # Speaker-only link hover card + rubber band + frame border + badges
        if self.role == "speaker_current":
            if self._hover_link is not None and self.state.tool == "pointer":
                self._draw_hover_card(ctx, rect)
            self._draw_box_zoom_band(ctx, rect)

            ctx.set_source_rgba(0.28, 0.36, 0.48, 0.75)
            ctx.set_line_width(1.0)
            ctx.rectangle(sx, sy, sw, sh)
            ctx.stroke()

            badges: list[tuple[str, tuple[float, float, float]]] = []
            if self.state.screen_blank != "none":
                badges.append((f"AUDIENCE {self.state.screen_blank.upper()}OUT", (0.85, 0.20, 0.22)))
            if self.state.frozen:
                badges.append((f"AUDIENCE FROZEN @ SLIDE {self.state.frozen_page}", (0.85, 0.48, 0.06)))
            if self.state.zoom > 1.01:
                badges.append((f"ZOOM {self.state.zoom:.1f}× (DRAG TO PAN · DOUBLE-CLICK RESETS)", (0.06, 0.56, 0.48)))
            if self.state.spotlight_rect is not None:
                badges.append(("SPOTLIGHT PINNED (CLICK TO CLEAR)", (0.76, 0.48, 0.04)))
            if self.state.arrow_mode and self.state.tool == "pen":
                badges.append(("ARROW MODE", (0.30, 0.42, 0.70)))

            by = sy + 10.0
            for b_txt, b_rgb in badges:
                ctx.save()
                ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                ctx.set_font_size(11.5)
                ext = ctx.text_extents(b_txt)
                bw = ext.width + 16.0
                bh = 22.0
                bx = sx + 10.0
                ctx.set_source_rgba(b_rgb[0], b_rgb[1], b_rgb[2], 0.92)
                ctx.rectangle(bx, by, bw, bh)
                ctx.fill()
                ctx.set_source_rgb(1.0, 1.0, 1.0)
                ctx.move_to(bx + 8.0, by + 15.0)
                ctx.show_text(b_txt)
                ctx.restore()
                by += 26.0
        elif self.role == "speaker_next":
            ctx.set_source_rgba(0.24, 0.31, 0.42, 0.65)
            ctx.set_line_width(1.0)
            ctx.rectangle(sx, sy, sw, sh)
            ctx.stroke()
