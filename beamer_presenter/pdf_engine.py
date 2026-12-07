#!/usr/bin/env python3
"""
Two-tier vector PDF engine for HyprBeamer (Poppler + Cairo).

  - Snapshot safety: the PDF is read into memory once (`GLib.Bytes`) and every Poppler
    document (main thread, zoom worker, prefetch worker) is opened from those same bytes,
    so a `pdflatex` rebuild of the file on disk mid-session can never corrupt or mismatch
    renders. `pdf_sha1` identifies the exact deck version that was loaded.
  - Tier 1 (base surfaces): byte-bounded LRU cache of aspect-exact device-pixel surfaces.
    `schedule_prefetch()` renders neighbours on a dedicated `hyprbeamer-prefetch` worker
    thread and commits them on the GTK main thread; the cache auto-grows to fit the
    prefetch set (default cap only) and keeps current/next/previous most recently used.
  - Tier 2 (sharp zoom):
      * `get_zoom_view_surface()` renders only the visible viewport at device resolution,
        sharp at any zoom up to 6x (`hyprbeamer-zoom` worker, ~60 ms debounce).
      * `get_zoom_or_base_surface()` (legacy whole-page path) is kept for compatibility.
  - Non-blocking `peek_thumbnail()` + worker-thread thumbnail warm-up.
  - PDF hyperlink extraction with top-left normalized coordinates and named destinations.
  - `extract_all_page_texts()` is cached on disk by PDF SHA-1 (~1 s -> a few ms on relaunch).

Threading rule: the caches (`_surface_cache`, `_thumb_cache`, `_view_cache`, `_zoom_cache`)
are mutated only on the main thread. Workers render into fresh surfaces and hand them over
with `GLib.idle_add`.
"""

from __future__ import annotations

from collections import OrderedDict
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import threading
from typing import Callable

import cairo
import gi

gi.require_version("GLib", "2.0")
gi.require_version("Poppler", "0.18")
from gi.repository import GLib, Poppler  # noqa: E402

DEFAULT_MAX_BYTES = 256 * 1024 * 1024
DEFAULT_MAX_ENTRIES = 32
AUTO_MAX_BYTES = 1 << 30  # auto-grown cache never exceeds 1 GiB
MAX_VIEW_ZOOM = 6.0
VIEW_DEBOUNCE_MS = 60
VIEW_CACHE_MAX = 4  # ~2 slots (console + projector) x current/previous viewport
TEXT_CACHE_VERSION = 1

ViewParams = tuple[float, float, float]  # (zoom, center_x, center_y), normalized centers


@dataclass(frozen=True)
class PdfLinkBox:
    """Normalized [0, 1] top-left origin clickable link rectangle."""

    x0: float
    y0: float
    x1: float
    y1: float
    target_page: int | None = None  # 1-based target page for internal links
    uri: str | None = None
    label: str = ""
    named: str | None = None  # named destination, e.g. "app:M65" (None for explicit dests / URIs)

    def contains(self, nx: float, ny: float) -> bool:
        return self.x0 <= nx <= self.x1 and self.y0 <= ny <= self.y1


def _text_cache_dir() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "hyprbeamer"


def _render_page_into(
    page: Poppler.Page,
    width: int,
    height: int,
    view: ViewParams | None = None,
) -> cairo.ImageSurface:
    """Render `page` into a new white ARGB32 surface of `width x height` device pixels.

    Without `view`, the whole page is fitted to the surface. With `view = (z, cx, cy)`, the
    surface shows the window of normalized width/height `1/z` centred on `(cx, cy)`.
    """
    pw, ph = page.get_size()
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    ctx.set_source_rgb(1.0, 1.0, 1.0)
    ctx.paint()
    if pw > 0 and ph > 0:
        if view is not None:
            z, cx, cy = view
            wz, hz = width * z, height * z
            ctx.translate(-(cx - 0.5 / z) * wz, -(cy - 0.5 / z) * hz)
            ctx.scale(wz / pw, hz / ph)
        else:
            ctx.scale(width / pw, height / ph)
        page.render(ctx)
    surface.flush()
    return surface


class PdfEngine:
    def __init__(
        self,
        pdf_path: Path,
        max_cache_entries: int = DEFAULT_MAX_ENTRIES,
        max_cache_bytes: int = DEFAULT_MAX_BYTES,
    ) -> None:
        self.pdf_path = Path(pdf_path).resolve()
        if not self.pdf_path.is_file():
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")
        self._uri = self.pdf_path.as_uri()

        # Snapshot the file once: every document (main + workers) reads these exact bytes.
        raw = self.pdf_path.read_bytes()
        self.pdf_sha1: str = hashlib.sha1(raw).hexdigest()
        self.pdf_nbytes: int = len(raw)
        self._pdf_bytes = GLib.Bytes.new(raw)
        del raw
        self.doc: Poppler.Document = Poppler.Document.new_from_bytes(self._pdf_bytes, None)
        self.total_pages: int = self.doc.get_n_pages()

        self.max_cache_entries = max_cache_entries
        self.max_cache_bytes = max_cache_bytes
        # An explicit (non-default) cap is a hard limit; only the default cap auto-grows.
        self._explicit_cache_cap: bool = max_cache_bytes != DEFAULT_MAX_BYTES
        self._explicit_entries_cap: bool = max_cache_entries != DEFAULT_MAX_ENTRIES
        self._base_max_cache_bytes = max_cache_bytes
        self._base_max_cache_entries = max_cache_entries

        self._surface_cache: OrderedDict[tuple[int, int, int], cairo.ImageSurface] = OrderedDict()
        self._surface_cache_bytes: int = 0
        self._zoom_cache: OrderedDict[tuple[int, int, int], cairo.ImageSurface] = OrderedDict()
        self._thumb_cache: dict[int, cairo.ImageSurface] = {}
        self._links_cache: dict[int, list[PdfLinkBox]] = {}
        self._texts_cache: dict[int, str] | None = None

        # Worker prefetch state (main thread only)
        self._prefetch_queue: list[tuple[int, int, int]] = []  # kept for introspection
        self._prefetch_idle_id: int | None = None  # legacy attribute (unused; always None)
        self._prefetch_gen: int = 0
        self._prefetch_futures: list[Future] = []
        self._prefetch_inflight: set[tuple[int, int, int]] = set()
        self._prefetch_priority: list[tuple[int, int, int]] = []

        # Thumbnail warm-up state
        self._bg_thumb_next_pg: int = 1
        self._bg_thumb_idle_id: int | None = None  # legacy attribute (unused; always None)
        self._thumb_warmup_active: bool = False
        self._thumb_inflight: set[int] = set()

        # Sharp zoom (legacy whole-page) + viewport zoom state
        self._zoom_debounce_timers: dict[str, int] = {}
        self._zoom_req_gen: int = 0
        self._view_cache: OrderedDict[tuple, tuple[cairo.ImageSurface, ViewParams]] = OrderedDict()
        self._view_last: dict[str, tuple[int, int, int, cairo.ImageSurface, ViewParams]] = {}
        self._view_inflight: set[tuple] = set()
        self._view_debounce_timers: dict[str, int] = {}

        self._worker_local = threading.local()
        self._zoom_executor: ThreadPoolExecutor | None = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="hyprbeamer-zoom"
        )
        self._prefetch_executor: ThreadPoolExecutor | None = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="hyprbeamer-prefetch"
        )
        self._closed: bool = False

        p0 = self.doc.get_page(0)
        pw, ph = p0.get_size()
        self.aspect_ratio: float = pw / ph if ph > 0 else (16.0 / 9.0)

    # ------------------------------------------------------------------
    # Basics
    # ------------------------------------------------------------------
    @property
    def _shutting_down(self) -> bool:  # backward-compatible alias
        return self._closed

    def _quantize_dims(self, pixel_w: int, pixel_h: int | None = None) -> tuple[int, int]:
        """Lock height strictly to `round(w / aspect_ratio)` so fractional scales never skew aspect."""
        w = max(64, int(pixel_w))
        h = max(36, int(round(w / self.aspect_ratio)))
        return (w, h)

    @staticmethod
    def _surface_nbytes(surf: cairo.ImageSurface) -> int:
        return int(surf.get_stride() * surf.get_height())

    def _clamp_idx(self, page_num: int) -> int:
        return max(0, min(self.total_pages - 1, int(page_num) - 1))

    def _worker_doc(self) -> Poppler.Document:
        """Thread-private Poppler document opened from the in-memory snapshot."""
        wdoc: Poppler.Document | None = getattr(self._worker_local, "doc", None)
        if wdoc is None:
            wdoc = Poppler.Document.new_from_bytes(self._pdf_bytes, None)
            self._worker_local.doc = wdoc
        return wdoc

    def get_page_size(self, page_num: int) -> tuple[float, float]:
        p = self.doc.get_page(self._clamp_idx(page_num))
        return p.get_size()

    # ------------------------------------------------------------------
    # Page texts (disk-cached by PDF SHA-1)
    # ------------------------------------------------------------------
    def _texts_cache_path(self) -> Path:
        return _text_cache_dir() / f"texts_{self.pdf_sha1}.json"

    def extract_all_page_texts(self) -> dict[int, str]:
        """Return `{page: text}` for pages 1..N.

        Cold extraction takes ~1 s for the 279-page deck; the result is cached in
        `~/.cache/hyprbeamer/texts_<sha1>.json`, so relaunches on the same PDF take a few ms.
        """
        if self._texts_cache is not None:
            return dict(self._texts_cache)

        cache_p = self._texts_cache_path()
        try:
            data = json.loads(cache_p.read_text(encoding="utf-8"))
            if (
                isinstance(data, dict)
                and data.get("version") == TEXT_CACHE_VERSION
                and data.get("sha1") == self.pdf_sha1
                and int(data.get("total_pages", -1)) == self.total_pages
            ):
                pages = data.get("pages", [])
                if isinstance(pages, list) and len(pages) == self.total_pages:
                    texts = {i + 1: str(t or "") for i, t in enumerate(pages)}
                    self._texts_cache = texts
                    return dict(texts)
        except Exception:
            pass

        texts: dict[int, str] = {}
        for idx in range(self.total_pages):
            texts[idx + 1] = self.doc.get_page(idx).get_text() or ""
        self._texts_cache = texts

        tmp_p = cache_p.with_name(f".{cache_p.name}.{os.getpid()}.tmp")
        try:
            cache_p.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "version": TEXT_CACHE_VERSION,
                "sha1": self.pdf_sha1,
                "total_pages": self.total_pages,
                "pdf_name": self.pdf_path.name,
                "pages": [texts[i] for i in range(1, self.total_pages + 1)],
            }
            tmp_p.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_p, cache_p)
        except Exception:
            try:
                tmp_p.unlink(missing_ok=True)
            except Exception:
                pass
        return dict(texts)

    # ------------------------------------------------------------------
    # Tier 1: base surfaces
    # ------------------------------------------------------------------
    def _evict_surfaces(self) -> None:
        while len(self._surface_cache) > 1 and (
            len(self._surface_cache) > self.max_cache_entries
            or self._surface_cache_bytes > self.max_cache_bytes
        ):
            _, evicted = self._surface_cache.popitem(last=False)
            self._surface_cache_bytes = max(0, self._surface_cache_bytes - self._surface_nbytes(evicted))

    def _insert_surface(self, key: tuple[int, int, int], surface: cairo.ImageSurface) -> None:
        old = self._surface_cache.pop(key, None)
        if old is not None:
            self._surface_cache_bytes = max(0, self._surface_cache_bytes - self._surface_nbytes(old))
        self._surface_cache[key] = surface
        self._surface_cache_bytes += self._surface_nbytes(surface)

    def render_surface(self, page_num: int, pixel_w: int, pixel_h: int | None = None) -> cairo.ImageSurface:
        """Render 1-based `page_num` into a byte-bounded LRU base surface (main thread)."""
        page_idx = self._clamp_idx(page_num)
        qw, qh = self._quantize_dims(pixel_w, pixel_h)
        key = (page_idx, qw, qh)

        cached = self._surface_cache.get(key)
        if cached is not None:
            self._surface_cache.move_to_end(key)
            return cached

        surface = _render_page_into(self.doc.get_page(page_idx), qw, qh)
        self._insert_surface(key, surface)
        self._evict_surfaces()
        return surface

    def peek_surface(self, page_num: int, pixel_w: int) -> cairo.ImageSurface | None:
        """Non-rendering base-surface lookup (no LRU touch)."""
        qw, qh = self._quantize_dims(pixel_w)
        return self._surface_cache.get((self._clamp_idx(page_num), qw, qh))

    # ------------------------------------------------------------------
    # Tier 2a: legacy whole-page sharp zoom
    # ------------------------------------------------------------------
    def get_zoom_or_base_surface(
        self,
        slot_id: str,
        page_num: int,
        base_w: int,
        zoom_w: int,
        on_sharp_ready: Callable[[], None],
    ) -> cairo.ImageSurface:
        """
        Whole-page zoom path (kept for compatibility; prefer `get_zoom_view_surface`):
          1. If the exact sharp `zoom_w` surface is cached, return it.
          2. Otherwise return the largest cached zoom surface of the same page (no blur pop),
             or the base surface, and schedule a 110 ms-debounced worker render of `zoom_w`.
        """
        page_idx = self._clamp_idx(page_num)
        zqw, zqh = self._quantize_dims(zoom_w)
        zkey = (page_idx, zqw, zqh)
        sharp = self._zoom_cache.get(zkey)
        if sharp is not None:
            self._zoom_cache.move_to_end(zkey)
            return sharp

        prev_tid = self._zoom_debounce_timers.pop(slot_id, None)
        if prev_tid is not None:
            GLib.source_remove(prev_tid)

        req_gen = self._zoom_req_gen

        def _fire_bg() -> bool:
            self._zoom_debounce_timers.pop(slot_id, None)
            if self._closed or self._zoom_executor is None:
                return False
            try:
                self._zoom_executor.submit(
                    self._worker_render_zoom, page_idx, zqw, zqh, req_gen, on_sharp_ready
                )
            except RuntimeError:
                pass
            return False

        self._zoom_debounce_timers[slot_id] = GLib.timeout_add(110, _fire_bg)

        best: cairo.ImageSurface | None = None
        for (pidx, w, _h), surf in self._zoom_cache.items():
            if pidx == page_idx and (best is None or w > best.get_width()):
                best = surf
        if best is not None:
            return best
        return self.render_surface(page_num, base_w)

    def _worker_render_zoom(
        self,
        page_idx: int,
        qw: int,
        qh: int,
        req_gen: int,
        on_sharp_ready: Callable[[], None],
    ) -> None:
        if self._closed or req_gen != self._zoom_req_gen:
            return
        surface = _render_page_into(self._worker_doc().get_page(page_idx), qw, qh)

        def _commit_on_main() -> bool:
            if self._closed or req_gen != self._zoom_req_gen:
                return False
            self._zoom_cache[(page_idx, qw, qh)] = surface
            # Cap whole-page zoom cache to 2 surfaces (console + projector) to bound RAM.
            while len(self._zoom_cache) > 2:
                self._zoom_cache.popitem(last=False)
            on_sharp_ready()
            return False

        GLib.idle_add(_commit_on_main)

    # ------------------------------------------------------------------
    # Tier 2b: viewport zoom (sharp at any zoom up to 6x)
    # ------------------------------------------------------------------
    @staticmethod
    def _norm_view(z: float, cx: float, cy: float) -> ViewParams:
        z = max(1.0, min(MAX_VIEW_ZOOM, float(z)))
        half = 0.5 / z
        cx = max(half, min(1.0 - half, float(cx)))
        cy = max(half, min(1.0 - half, float(cy)))
        return (round(z, 4), round(cx, 5), round(cy, 5))

    def get_zoom_view_surface(
        self,
        slot: str,
        page: int,
        vw: int,
        vh: int,
        z: float,
        cx: float,
        cy: float,
        on_ready: Callable[[], None] | None = None,
    ) -> tuple[cairo.ImageSurface | None, ViewParams | None]:
        """Return a device-resolution render of only the visible viewport.

        `(vw, vh)` is the slide rectangle in device pixels; `z` is the zoom (clamped to
        `[1, 6]`); `(cx, cy)` is the normalized view centre (clamped so the window stays on
        the page). The surface covers normalized x in `[cx - 0.5/z, cx + 0.5/z]` (same for y)
        and is meant to be painted 1:1 over the slide rectangle.

        Returns:
          * `(surface, (z, cx, cy))` on an exact cache hit;
          * otherwise the most recent viewport of the same page for this slot (or any slot)
            with *its* parameters `(z0, cx0, cy0)`, or `(None, None)` if there is none. The
            caller paints the stretched base surface, then the stale viewport placed at
            widget x = `sx + sw*(0.5 + (cx0 - 0.5/z0 - cx)*z)` with width `sw*z/z0` (same
            for y). An exact render is scheduled (~60 ms debounce) and `on_ready()` is called
            on the main thread when it lands.
        """
        page_idx = self._clamp_idx(page)
        vw = max(16, int(vw))
        vh = max(16, int(vh))
        params = self._norm_view(z, cx, cy)
        key = (page_idx, vw, vh) + params

        hit = self._view_cache.get(key)
        if hit is not None:
            self._view_cache.move_to_end(key)
            self._view_last[slot] = (page_idx, vw, vh, hit[0], params)
            return hit

        self._schedule_view_render(slot, key, page_idx, vw, vh, params, on_ready)

        last = self._view_last.get(slot)
        if last is not None and last[0] == page_idx:
            return (last[3], last[4])
        best: tuple[cairo.ImageSurface, ViewParams] | None = None
        for k, (surf, prm) in reversed(self._view_cache.items()):
            if k[0] == page_idx:
                best = (surf, prm)
                break
        if best is not None:
            return best
        return (None, None)

    def _schedule_view_render(
        self,
        slot: str,
        key: tuple,
        page_idx: int,
        vw: int,
        vh: int,
        params: ViewParams,
        on_ready: Callable[[], None] | None,
    ) -> None:
        prev_tid = self._view_debounce_timers.pop(slot, None)
        if prev_tid is not None:
            GLib.source_remove(prev_tid)
        if self._closed or key in self._view_inflight:
            return
        req_gen = self._zoom_req_gen

        def _fire() -> bool:
            self._view_debounce_timers.pop(slot, None)
            if self._closed or self._zoom_executor is None or req_gen != self._zoom_req_gen:
                return False
            if key in self._view_cache or key in self._view_inflight:
                return False
            self._view_inflight.add(key)
            try:
                self._zoom_executor.submit(
                    self._worker_render_view, slot, key, page_idx, vw, vh, params, req_gen, on_ready
                )
            except RuntimeError:
                self._view_inflight.discard(key)
            return False

        self._view_debounce_timers[slot] = GLib.timeout_add(VIEW_DEBOUNCE_MS, _fire)

    def _worker_render_view(
        self,
        slot: str,
        key: tuple,
        page_idx: int,
        vw: int,
        vh: int,
        params: ViewParams,
        req_gen: int,
        on_ready: Callable[[], None] | None,
    ) -> None:
        surface: cairo.ImageSurface | None = None
        if not self._closed and req_gen == self._zoom_req_gen:
            try:
                surface = _render_page_into(self._worker_doc().get_page(page_idx), vw, vh, params)
            except Exception:
                surface = None

        def _commit_on_main() -> bool:
            self._view_inflight.discard(key)
            if surface is None or self._closed or req_gen != self._zoom_req_gen:
                return False
            self._view_cache[key] = (surface, params)
            self._view_cache.move_to_end(key)
            while len(self._view_cache) > VIEW_CACHE_MAX:
                self._view_cache.popitem(last=False)
            self._view_last[slot] = (page_idx, vw, vh, surface, params)
            if on_ready is not None:
                on_ready()
            return False

        GLib.idle_add(_commit_on_main)

    def clear_zoom_cache(self) -> None:
        """Cancel pending sharp-zoom renders and free zoom/viewport buffers immediately."""
        self._zoom_req_gen += 1
        for tid in list(self._zoom_debounce_timers.values()):
            GLib.source_remove(tid)
        self._zoom_debounce_timers.clear()
        for tid in list(self._view_debounce_timers.values()):
            GLib.source_remove(tid)
        self._view_debounce_timers.clear()
        self._zoom_cache.clear()
        self._view_cache.clear()
        self._view_last.clear()
        self._view_inflight.clear()

    # ------------------------------------------------------------------
    # Thumbnails
    # ------------------------------------------------------------------
    def peek_thumbnail(self, page_num: int) -> cairo.ImageSurface | None:
        """O(1) non-blocking thumbnail lookup for instant Grid dialog open."""
        return self._thumb_cache.get(page_num)

    def _thumb_dims(self, thumb_w: int) -> tuple[int, int]:
        return (int(thumb_w), max(36, int(round(thumb_w / self.aspect_ratio))))

    def get_thumbnail(self, page_num: int, thumb_w: int = 320) -> cairo.ImageSurface:
        """Synchronous thumbnail (main thread); prefer `peek_thumbnail` + warm-up for UI."""
        if page_num in self._thumb_cache:
            return self._thumb_cache[page_num]
        tw, th = self._thumb_dims(thumb_w)
        surface = _render_page_into(self.doc.get_page(self._clamp_idx(page_num)), tw, th)
        self._thumb_cache[page_num] = surface
        return surface

    def start_background_thumbnail_warmup(
        self,
        thumb_w: int = 320,
        on_page_ready: Callable[[int], None] | None = None,
    ) -> None:
        """Pre-warm all thumbnails on the prefetch worker, one page per job.

        Jobs are chained one at a time so slide prefetch requests interleave (at most one
        ~11 ms thumbnail ahead of them). Each finished thumbnail is committed on the main
        thread, then `on_page_ready(page)` is called there.
        """
        if self._thumb_warmup_active or self._closed or self._prefetch_executor is None:
            return
        self._thumb_warmup_active = True
        tw, th = self._thumb_dims(thumb_w)
        self._submit_next_thumb(tw, th, on_page_ready)

    def _submit_next_thumb(
        self, tw: int, th: int, on_page_ready: Callable[[int], None] | None
    ) -> None:
        """Pick the next uncached page and submit it (safe to call from any thread)."""
        while not self._closed:
            pg = self._bg_thumb_next_pg
            if pg > self.total_pages:
                self._thumb_warmup_active = False
                return
            self._bg_thumb_next_pg = pg + 1
            if pg in self._thumb_cache:
                continue
            ex = self._prefetch_executor
            if ex is None:
                break
            try:
                ex.submit(self._worker_render_thumb, pg, tw, th, on_page_ready)
            except RuntimeError:
                break
            return
        self._thumb_warmup_active = False

    def _worker_render_thumb(
        self, pg: int, tw: int, th: int, on_page_ready: Callable[[int], None] | None
    ) -> None:
        if self._closed:
            return
        surface: cairo.ImageSurface | None = None
        if pg not in self._thumb_cache:
            try:
                surface = _render_page_into(self._worker_doc().get_page(pg - 1), tw, th)
            except Exception:
                surface = None

        if surface is not None:
            def _commit_on_main() -> bool:
                if self._closed:
                    return False
                if pg not in self._thumb_cache:
                    self._thumb_cache[pg] = surface
                if on_page_ready is not None:
                    on_page_ready(pg)
                return False

            GLib.idle_add(_commit_on_main, priority=GLib.PRIORITY_LOW)
        self._submit_next_thumb(tw, th, on_page_ready)

    # ------------------------------------------------------------------
    # Prefetch (worker thread render, main-thread commit)
    # ------------------------------------------------------------------
    def schedule_prefetch(
        self,
        center_page: int,
        sizes: list[tuple[int, int]],
        extra_pages: list[int] | None = None,
    ) -> None:
        """Prefetch neighbours (+1, -1, +2, -2, +3) and `extra_pages` at every canvas width.

        Already-cached targets are touched in reverse priority so the current page, then +1,
        then -1 end up most recently used. Misses render on the prefetch worker.
        """
        if self._closed:
            return
        targets: list[int] = []
        for delta in (1, -1, 2, -2, 3):
            cand = center_page + delta
            if 1 <= cand <= self.total_pages:
                targets.append(cand)
        if extra_pages:
            for ep in extra_pages:
                if ep is not None and 1 <= ep <= self.total_pages and ep != center_page and ep not in targets:
                    targets.append(ep)

        qsizes: list[tuple[int, int]] = []
        for w, _h in sizes:
            qd = self._quantize_dims(w)
            if qd not in qsizes:
                qsizes.append(qd)

        # Size the cache to the prefetch set (default cap only; explicit caps are hard limits).
        need = len(targets) + 3
        if not self._explicit_cache_cap:
            per_page = sum(4 * qw * qh for qw, qh in qsizes)
            self.max_cache_bytes = max(self._base_max_cache_bytes, min(AUTO_MAX_BYTES, per_page * need))
        if not self._explicit_entries_cap:
            self.max_cache_entries = max(self._base_max_cache_entries, len(qsizes) * need)

        # Priority-ordered keys: center first, then targets in order.
        priority: list[tuple[int, int, int]] = []
        for pg in [center_page] + targets:
            if 1 <= pg <= self.total_pages:
                for qw, qh in qsizes:
                    priority.append((pg - 1, qw, qh))
        self._prefetch_priority = priority
        self._touch_priority()
        self._evict_surfaces()

        # Invalidate pending jobs from the previous schedule.
        self._prefetch_gen += 1
        gen = self._prefetch_gen
        for fut in self._prefetch_futures:
            fut.cancel()
        self._prefetch_futures = [f for f in self._prefetch_futures if not f.done()]

        self._prefetch_queue = []
        for pg in targets:
            pidx = pg - 1
            for qw, qh in qsizes:
                key = (pidx, qw, qh)
                if qw >= 128 and key not in self._surface_cache and key not in self._prefetch_inflight:
                    self._prefetch_queue.append((pg, qw, qh))

        ex = self._prefetch_executor
        if ex is None:
            return
        for pg, qw, qh in self._prefetch_queue:
            key = (pg - 1, qw, qh)
            self._prefetch_inflight.add(key)
            try:
                self._prefetch_futures.append(ex.submit(self._worker_render_prefetch, key, gen))
            except RuntimeError:
                self._prefetch_inflight.discard(key)
                break
            else:
                self._prefetch_futures[-1].add_done_callback(
                    lambda f, k=key: self._on_prefetch_future_done(f, k)
                )

    def _on_prefetch_future_done(self, fut: Future, key: tuple[int, int, int]) -> None:
        """Release the in-flight marker for cancelled jobs (worker jobs release it on commit)."""
        if fut.cancelled():
            # set.discard is atomic under the GIL; safe from any thread
            self._prefetch_inflight.discard(key)

    def _touch_priority(self) -> None:
        for key in reversed(self._prefetch_priority):
            if key in self._surface_cache:
                self._surface_cache.move_to_end(key)

    def _worker_render_prefetch(self, key: tuple[int, int, int], gen: int) -> None:
        surface: cairo.ImageSurface | None = None
        if not self._closed and gen == self._prefetch_gen and key not in self._surface_cache:
            try:
                page_idx, qw, qh = key
                surface = _render_page_into(self._worker_doc().get_page(page_idx), qw, qh)
            except Exception:
                surface = None

        def _commit_on_main() -> bool:
            self._prefetch_inflight.discard(key)
            if surface is None or self._closed or key in self._surface_cache:
                return False
            self._insert_surface(key, surface)
            self._touch_priority()
            self._evict_surfaces()
            return False

        GLib.idle_add(_commit_on_main, priority=GLib.PRIORITY_DEFAULT_IDLE)

    def _run_one_prefetch(self) -> bool:
        """Legacy synchronous single-step prefetch (main thread); kept for compatibility."""
        if self._closed or not self._prefetch_queue:
            return False
        pg, qw, qh = self._prefetch_queue.pop(0)
        self.render_surface(pg, qw, qh)
        return bool(self._prefetch_queue)

    # ------------------------------------------------------------------
    # Shutdown
    # ------------------------------------------------------------------
    def shutdown(self) -> None:
        self.clear_zoom_cache()
        self._closed = True
        self._prefetch_gen += 1
        for fut in self._prefetch_futures:
            fut.cancel()
        self._prefetch_futures.clear()
        self._prefetch_queue.clear()
        self._prefetch_inflight.clear()
        self._thumb_warmup_active = False
        for attr in ("_zoom_executor", "_prefetch_executor"):
            ex = getattr(self, attr)
            if ex is not None:
                ex.shutdown(wait=False, cancel_futures=True)
                setattr(self, attr, None)

    # ------------------------------------------------------------------
    # Hyperlinks
    # ------------------------------------------------------------------
    def get_links(self, page_num: int) -> list[PdfLinkBox]:
        """Return normalized top-left [0, 1] clickable links on 1-based page_num."""
        if page_num in self._links_cache:
            return self._links_cache[page_num]

        page = self.doc.get_page(self._clamp_idx(page_num))
        pw, ph = page.get_size()
        if pw <= 0 or ph <= 0:
            self._links_cache[page_num] = []
            return []

        boxes: list[PdfLinkBox] = []
        for lm in page.get_link_mapping():
            area = lm.area
            x0 = max(0.0, min(1.0, area.x1 / pw))
            x1 = max(0.0, min(1.0, area.x2 / pw))
            y0 = max(0.0, min(1.0, (ph - area.y2) / ph))
            y1 = max(0.0, min(1.0, (ph - area.y1) / ph))
            if x1 <= x0 or y1 <= y0:
                continue

            act = lm.action
            if act.type == Poppler.ActionType.GOTO_DEST:
                dest = act.goto_dest.dest
                named = dest.named_dest if dest.type == Poppler.DestType.NAMED else None
                resolved = self.doc.find_dest(named) if named else dest
                if resolved is not None and 1 <= resolved.page_num <= self.total_pages:
                    boxes.append(
                        PdfLinkBox(
                            x0=x0,
                            y0=y0,
                            x1=x1,
                            y1=y1,
                            target_page=int(resolved.page_num),
                            label=f"Jump to Page {resolved.page_num}" + (f" ({named})" if named else ""),
                            named=str(named) if named else None,
                        )
                    )
            elif act.type == Poppler.ActionType.URI:
                uri = getattr(act.uri, "uri", None)
                if uri:
                    boxes.append(
                        PdfLinkBox(
                            x0=x0,
                            y0=y0,
                            x1=x1,
                            y1=y1,
                            uri=str(uri),
                            label=f"Ctrl+Click to open external URI: {uri}",
                        )
                    )

        self._links_cache[page_num] = boxes
        return boxes
