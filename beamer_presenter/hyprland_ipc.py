#!/usr/bin/env python3
"""
CachyOS + Hyprland (Wayland) Multi-Monitor, Hotplug & Dual-Parser (Lua + Legacy) Orchestrator.

Verified against CachyOS Hyprland v0.57.2 (`CONFIG_LUA`, `~/.config/hypr/hyprland.lua`) C++ source:
  1. Native Lua Mode (`HyprCtl.cpp:1092–1145`, `LuaBindingsInternal.hpp:49–110`, `LuaBindingsDispatchers.cpp:749–843`):
     - `hyprctl keyword` is unsupported in `CONFIG_LUA` (returns error text with exit code 0!).
     - Uses `hyprctl eval` managing `_G._hyprbeamer_rules` (`r:set_enabled(false)` before refresh so
       `RuleWithEffects.hpp` never accumulates stale monitor effects across swaps/hotplugs).
     - Enforces `opaque = true`, `no_blur = true`, `no_shadow = true`, `no_dim = true`,
       `render_unfocused = true`, and `idle_inhibit = "always"` so Catppuccin Mocha's
       `inactive_opacity = 0.92` never bleeds desktop wallpaper through unfocused slides.
     - Moves Audience window silently (`follow = false` => `silent = true` in `ConfigActions.cpp:314`,
       unfullscreening `0,0` before move and restoring `2,2` after so geometry adapts cleanly without
       stealing keyboard focus or warping the cursor off the laptop Console!).
  2. Legacy `.conf` Fallback (`0.53–0.55`):
     - Uses `hyprctl keyword windowrule ...` and `movetoworkspacesilent` + Wayland `fullscreen_on_monitor`
       (never calling legacy `fullscreenstate`, which acted on focused window rather than `,title:...`).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import threading
import gi

gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, GLib  # noqa: E402

AUDIENCE_WIN_TITLE = "HyprBeamer Audience"
CONSOLE_WIN_TITLE = "HyprBeamer Presenter Console"


@dataclass
class MonitorInfo:
    index: int
    connector: str
    description: str
    width: int
    height: int
    scale: float
    is_internal: bool
    gdk_monitor: Gdk.Monitor


def _lua_quote(val: str) -> str:
    escaped = val.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'


def ensure_wayland_hyprland_env() -> dict[str, str]:
    """Populate WAYLAND_DISPLAY / HYPRLAND_INSTANCE_SIGNATURE and strip X11 GDK_SCALE overrides."""
    info: dict[str, str] = {}
    gdk_backend = os.environ.get("GDK_BACKEND", "").strip().lower()

    if gdk_backend not in ("x11", "broadway"):
        if "GDK_SCALE" in os.environ:
            os.environ.pop("GDK_SCALE", None)
            info["cleared_GDK_SCALE"] = "1"
        if "GDK_DPI_SCALE" in os.environ:
            os.environ.pop("GDK_DPI_SCALE", None)

    uid = os.getuid()
    run_dir = Path(f"/run/user/{uid}")
    if not run_dir.is_dir():
        return info

    if gdk_backend not in ("broadway", "x11"):
        if not os.environ.get("WAYLAND_DISPLAY"):
            sockets = sorted(run_dir.glob("wayland-*"), key=lambda p: p.stat().st_mtime, reverse=True)
            sockets = [s for s in sockets if not s.name.endswith(".lock") and s.is_socket()]
            if sockets:
                os.environ["WAYLAND_DISPLAY"] = sockets[0].name
                info["WAYLAND_DISPLAY"] = sockets[0].name
        if os.environ.get("WAYLAND_DISPLAY") and not gdk_backend:
            os.environ["GDK_BACKEND"] = "wayland"

    hypr_dir = run_dir / "hypr"
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE") and hypr_dir.is_dir():
        instances = [d for d in hypr_dir.iterdir() if d.is_dir()]
        instances.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        for inst in instances:
            if (inst / ".socket.sock").exists():
                os.environ["HYPRLAND_INSTANCE_SIGNATURE"] = inst.name
                info["HYPRLAND_INSTANCE_SIGNATURE"] = inst.name
                break
        else:
            if instances:
                os.environ["HYPRLAND_INSTANCE_SIGNATURE"] = instances[0].name
                info["HYPRLAND_INSTANCE_SIGNATURE"] = instances[0].name
    return info


def is_internal_connector(connector: str) -> bool:
    c = (connector or "").upper()
    return c.startswith(("EDP", "LVDS", "DSI"))


def list_gdk_monitors(display: Gdk.Display | None = None) -> list[MonitorInfo]:
    disp = display or Gdk.Display.get_default()
    if disp is None:
        return []
    model = disp.get_monitors()
    result: list[MonitorInfo] = []
    for i in range(model.get_n_items()):
        mon = model.get_item(i)
        if not isinstance(mon, Gdk.Monitor):
            continue
        if hasattr(mon, "is_valid") and not mon.is_valid():
            continue
        conn = mon.get_connector() or f"Monitor-{i + 1}"
        geom = mon.get_geometry()
        desc_parts = [p for p in (mon.get_manufacturer(), mon.get_model()) if p]
        desc = " ".join(desc_parts) if desc_parts else conn
        scale = float(mon.get_scale()) if hasattr(mon, "get_scale") else float(mon.get_scale_factor() or 1)
        if scale <= 0.1:
            scale = 1.0
        result.append(
            MonitorInfo(
                index=i,
                connector=conn,
                description=desc,
                width=geom.width,
                height=geom.height,
                scale=scale,
                is_internal=is_internal_connector(conn),
                gdk_monitor=mon,
            )
        )
    return result


def _find_connector(monitors: list[MonitorInfo], connector: str | None) -> MonitorInfo | None:
    """Case-insensitive connector lookup (`hdmi-a-1` matches `HDMI-A-1`)."""
    if not connector:
        return None
    want = connector.strip().upper()
    for m in monitors:
        if (m.connector or "").upper() == want:
            return m
    return None


def choose_monitor_pair(
    monitors: list[MonitorInfo],
    prefer_audience: str | None = None,
    prefer_speaker: str | None = None,
) -> tuple[MonitorInfo | None, MonitorInfo | None]:
    """
    Return `(speaker_monitor, audience_monitor)`.

    Default: internal laptop panel -> speaker, first external -> audience.
    `prefer_audience` / `prefer_speaker` (connector names, e.g. `HDMI-A-1`, `eDP-1`) override the
    automatic pick when that connector is present, which matters when the laptop is docked with two
    externals or a capture box is attached. Unknown connectors fall back to the automatic pick.
    """
    if not monitors:
        return None, None
    if len(monitors) == 1:
        return monitors[0], monitors[0]

    aud = _find_connector(monitors, prefer_audience)
    spk = _find_connector(monitors, prefer_speaker)
    if aud is not None and spk is not None and aud is not spk:
        return spk, aud

    internals = [m for m in monitors if m.is_internal]
    externals = [m for m in monitors if not m.is_internal]

    if aud is not None:
        others = [m for m in monitors if m is not aud]
        spk = next((m for m in others if m.is_internal), others[0])
        return spk, aud
    if spk is not None:
        others = [m for m in monitors if m is not spk]
        aud = next((m for m in others if not m.is_internal), others[0])
        return spk, aud

    if internals and externals:
        return internals[0], externals[0]
    return monitors[0], monitors[1]


# Backward-compatible alias (older `app.py` imports the camel-cased name).
choose_Monitor_pair = choose_monitor_pair


_LUA_DISABLE_PRIOR_RULES = (
    "if _G._hyprbeamer_rules then "
    "for _, r in ipairs(_G._hyprbeamer_rules) do "
    "pcall(function() r:set_enabled(false) end) "
    "end "
    "end; "
    "_G._hyprbeamer_rules = nil"
)


def build_lua_remove_rules() -> str:
    """Lua chunk that disables and forgets every rule handle stored in `_G._hyprbeamer_rules`."""
    return _LUA_DISABLE_PRIOR_RULES


def build_lua_presentation_rules(
    audience_connector: str | None,
    speaker_connector: str | None,
) -> str:
    """
    Build the Hyprland 0.55–0.57+ Lua rule block (`LuaBindingsInternal.hpp:49–110`).

    Idempotent: first disables every handle in any prior `_G._hyprbeamer_rules` (`r:set_enabled(false)`)
    and clears the table, then stores the fresh handles in `_G._hyprbeamer_rules`. Re-applying after a
    monitor swap/hotplug therefore never stacks conflicting `monitor` effects, and
    `HyprlandController.remove_presentation_rules()` can tear everything down on shutdown.
    Rule errors are deliberately NOT wrapped in `pcall`, so a bad field surfaces in the `eval` reply.
    """
    aud_regex = f"^({AUDIENCE_WIN_TITLE})$"
    spk_regex = f"^({CONSOLE_WIN_TITLE})$"

    aud_fields = [
        f"match = {{ title = {_lua_quote(aud_regex)} }}",
        "float = true",
        "border_size = 0",
        "rounding = 0",
        "no_anim = true",
        "no_blur = true",
        "no_shadow = true",
        "no_dim = true",
        "opaque = true",
        "render_unfocused = true",
        'idle_inhibit = "always"',
        # Audience is presented last; keep keyboard focus on the Console (field verified on Hyprland 0.57).
        "no_initial_focus = true",
    ]
    if audience_connector:
        aud_fields.append(f"monitor = {_lua_quote(audience_connector)}")
        aud_fields.append("fullscreen = true")

    spk_fields = [
        f"match = {{ title = {_lua_quote(spk_regex)} }}",
        "no_dim = true",
        "opaque = true",
        'idle_inhibit = "always"',
    ]
    if speaker_connector and speaker_connector != audience_connector:
        spk_fields.append(f"monitor = {_lua_quote(speaker_connector)}")

    return (
        f"{_LUA_DISABLE_PRIOR_RULES}; "
        "local hb_rules = {}; "
        f"hb_rules[#hb_rules + 1] = hl.window_rule({{ {', '.join(aud_fields)} }}); "
        f"hb_rules[#hb_rules + 1] = hl.window_rule({{ {', '.join(spk_fields)} }}); "
        "_G._hyprbeamer_rules = hb_rules"
    )


def build_lua_move_audience(connector: str, fullscreen: bool = True) -> str:
    """
    Build C++-verified silent monitor move + fullscreen Lua sequence (`LuaBindingsDispatchers.cpp:749–843`).
    Unfullscreens `(0, 0)` first so `ConfigActions.cpp:316` never carries over stale resolution geometry,
    moves silently (`follow = false` => `silent = true`), then applies fullscreen `(2, 2)` without stealing focus!
    """
    win_sel = f"title:^({AUDIENCE_WIN_TITLE})$"
    stmts = [
        f'hl.dispatch(hl.dsp.window.fullscreen_state({{ internal = 0, client = 0, action = "set", window = {_lua_quote(win_sel)} }}))',
        f"hl.dispatch(hl.dsp.window.move({{ monitor = {_lua_quote(connector)}, follow = false, window = {_lua_quote(win_sel)} }}))",
    ]
    if fullscreen:
        stmts.append(
            f'hl.dispatch(hl.dsp.window.fullscreen_state({{ internal = 2, client = 2, action = "set", window = {_lua_quote(win_sel)} }}))'
        )
    return "; ".join(stmts)


def build_legacy_presentation_rules(
    audience_connector: str | None,
    speaker_connector: str | None,
) -> list[str]:
    """Build Hyprland 0.53–0.55 `windowrule` strings for legacy `.conf` ConfigManager."""
    aud_match = f"match:title ^({AUDIENCE_WIN_TITLE})$"
    spk_match = f"match:title ^({CONSOLE_WIN_TITLE})$"
    rules = [
        f"{aud_match}, float on",
        f"{aud_match}, border_size 0",
        f"{aud_match}, rounding 0",
        f"{aud_match}, no_anim on",
        f"{aud_match}, no_blur on",
        f"{aud_match}, no_shadow on",
        f"{aud_match}, no_dim on",
        f"{aud_match}, opaque on",
        f"{aud_match}, render_unfocused on",
        f"{aud_match}, idle_inhibit always",
        f"{spk_match}, no_dim on",
        f"{spk_match}, opaque on",
        f"{spk_match}, idle_inhibit always",
    ]
    if audience_connector:
        rules.append(f"{aud_match}, monitor {audience_connector}")
        rules.append(f"{aud_match}, fullscreen on")
    if speaker_connector and speaker_connector != audience_connector:
        rules.append(f"{spk_match}, monitor {speaker_connector}")
    return rules


def build_legacy_batch(commands: list[str]) -> str:
    """Join hyprctl request strings into one `hyprctl --batch` payload (`cmd1 ; cmd2 ; ...`)."""
    return " ; ".join(c.strip() for c in commands if c and c.strip())


# Hyprland event-socket (`.socket2.sock`) events that should trigger a reconcile / rule re-apply.
HYPR_EVENTS_OF_INTEREST: tuple[str, ...] = ("monitoradded", "monitorremoved", "configreloaded")

# Default `hyprctl` timeout: short enough that a busy compositor (mid-modeset) never freezes GTK for seconds.
HYPRCTL_TIMEOUT_S = 0.8


class HyprlandController:
    """Dual-mode (`CONFIG_LUA` + `CONFIG_LEGACY`) runtime controller around `hyprctl`."""

    _ERROR_MARKERS = ("unknown request", "can't work with non-legacy", "error", "invalid")

    def __init__(self) -> None:
        self.hyprctl = shutil.which("hyprctl")
        self.active = bool(
            self.hyprctl
            and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
            and os.environ.get("GDK_BACKEND", "").strip().lower() not in ("broadway", "x11")
        )
        self.lua_mode: bool = False
        # Last result of `apply_presentation_rules()` (None = never applied); useful for a status label.
        self.last_rules_ok: bool | None = None
        # Legacy rules cannot be removed without `hyprctl reload`, so only re-send them when the
        # connector pair changes (or after `configreloaded` wiped them).
        self._legacy_rules_key: tuple[str | None, str | None] | None = None
        self._rules_lock = threading.Lock()
        self._listener_thread: threading.Thread | None = None
        self._listener_stop = threading.Event()
        self._listener_sock: socket.socket | None = None
        if self.active:
            self.lua_mode = self._detect_lua_mode()

    # ------------------------------------------------------------------ low-level hyprctl
    @property
    def mode_name(self) -> str:
        """`lua`, `legacy`, or `inactive` (outside Hyprland / Broadway / X11)."""
        if not self.active:
            return "inactive"
        return "lua" if self.lua_mode else "legacy"

    def _run(self, args: list[str], timeout: float = HYPRCTL_TIMEOUT_S) -> subprocess.CompletedProcess | None:
        if not self.active or not self.hyprctl:
            return None
        try:
            return subprocess.run(
                [self.hyprctl, *args],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except Exception:
            return None

    def run_async(
        self,
        args: list[str],
        on_done: Callable[[subprocess.CompletedProcess | None], None] | None = None,
        timeout: float = HYPRCTL_TIMEOUT_S,
    ) -> bool:
        """
        Run `hyprctl <args>` on a daemon thread; `on_done(result)` is delivered on the GTK main loop
        via `GLib.idle_add`. Returns False (and never calls back) when Hyprland is inactive.
        """
        if not self.active or not self.hyprctl:
            return False
        self._spawn(lambda: self._run(args, timeout=timeout), on_done)
        return True

    @staticmethod
    def _spawn(work: Callable[[], object], on_done: Callable[[object], None] | None) -> None:
        def _worker() -> None:
            try:
                result = work()
            except Exception:
                result = None
            if on_done is not None:
                GLib.idle_add(lambda: (on_done(result), False)[1])

        threading.Thread(target=_worker, name="hyprbeamer-hyprctl", daemon=True).start()

    @classmethod
    def _is_ok_reply(cls, res: subprocess.CompletedProcess | None) -> bool:
        if res is None or res.returncode != 0:
            return False
        out = (res.stdout or "").strip().lower()
        if any(err in out for err in cls._ERROR_MARKERS):
            return False
        return out in ("ok", "")

    @classmethod
    def _is_ok_batch_reply(cls, res: subprocess.CompletedProcess | None) -> bool:
        """`hyprctl --batch` concatenates one reply per command (`ok`, `okok`, `ok\\n\\nok`, ...)."""
        if res is None or res.returncode != 0:
            return False
        out = (res.stdout or "").strip().lower()
        if any(err in out for err in cls._ERROR_MARKERS):
            return False
        return re.sub(r"ok|\s+", "", out) == ""

    def _run_batch(self, commands: list[str]) -> bool:
        """Send all legacy requests in ONE `hyprctl --batch` round-trip (instead of 13–15 forks)."""
        payload = build_legacy_batch(commands)
        if not payload:
            return True
        return self._is_ok_batch_reply(self._run(["--batch", payload]))

    def _detect_lua_mode(self) -> bool:
        res = self._run(["eval", "return hl.version()"], timeout=1.5)
        if res is None or res.returncode != 0:
            return False
        out = (res.stdout or "").strip().lower()
        return bool(out) and "only supported with the lua config manager" not in out and "unknown request" not in out

    def eval_lua(self, code: str) -> bool:
        return self._is_ok_reply(self._run(["eval", code]))

    # ------------------------------------------------------------------ monitors
    def query_monitors(self, include_all: bool = False) -> list[dict]:
        cmd = ["monitors", "all", "-j"] if include_all else ["monitors", "-j"]
        res = self._run(cmd)
        if res and res.returncode == 0 and res.stdout.strip():
            try:
                data = json.loads(res.stdout)
                return data if isinstance(data, list) else []
            except Exception:
                return []
        return []

    def detect_mirrored_monitors(self) -> list[str]:
        """Return names of outputs currently mirroring another display (`mirrorOf != 'none'`)."""
        mirrored: list[str] = []
        for m in self.query_monitors(include_all=True):
            mirror_of = str(m.get("mirrorOf") or "none").strip()
            name = str(m.get("name") or "").strip()
            if name and mirror_of.lower() not in ("none", "", "null"):
                mirrored.append(name)
        return mirrored

    def detect_mirrored_monitors_async(self, on_done: Callable[[list[str]], None]) -> bool:
        """Non-blocking `detect_mirrored_monitors()`; `on_done(names)` runs on the GTK main loop."""
        if not self.active:
            return False
        self._spawn(self.detect_mirrored_monitors, lambda r: on_done(r if isinstance(r, list) else []))
        return True

    # ------------------------------------------------------------------ window rules
    def invalidate_rule_cache(self) -> None:
        """Forget the legacy dedupe key (call after `hyprctl reload`, which wipes runtime rules)."""
        with self._rules_lock:
            self._legacy_rules_key = None

    def apply_presentation_rules(
        self,
        audience_connector: str | None = None,
        speaker_connector: str | None = None,
        force: bool = False,
    ) -> bool:
        """
        Install runtime Hyprland window rules + idle/opacity protection in Lua or Legacy mode.

        Lua: one idempotent `eval` (prior `_G._hyprbeamer_rules` handles are disabled first).
        Legacy: one `hyprctl --batch` call, skipped when the same connector pair was already applied
        (legacy runtime rules cannot be removed, so re-sending would only stack duplicates).
        """
        if not self.active:
            return False

        if self.lua_mode:
            ok = self.eval_lua(build_lua_presentation_rules(audience_connector, speaker_connector))
            self.last_rules_ok = ok
            return ok

        key = (audience_connector, speaker_connector)
        with self._rules_lock:
            if not force and key == self._legacy_rules_key and self.last_rules_ok:
                return True
        cmds = [
            f"keyword windowrule {r}" for r in build_legacy_presentation_rules(audience_connector, speaker_connector)
        ]
        ok = self._run_batch(cmds)
        with self._rules_lock:
            self._legacy_rules_key = key if ok else None
        self.last_rules_ok = ok
        return ok

    def apply_presentation_rules_async(
        self,
        audience_connector: str | None = None,
        speaker_connector: str | None = None,
        on_done: Callable[[bool], None] | None = None,
        force: bool = False,
    ) -> bool:
        """Non-blocking `apply_presentation_rules()`; `on_done(ok)` runs on the GTK main loop."""
        if not self.active:
            return False
        self._spawn(
            lambda: self.apply_presentation_rules(audience_connector, speaker_connector, force=force),
            (lambda r: on_done(bool(r))) if on_done else None,
        )
        return True

    def remove_presentation_rules(self) -> bool:
        """
        Tear down runtime rules on shutdown.

        Lua: disables every handle in `_G._hyprbeamer_rules` and clears the table (returns the eval result).
        Legacy: runtime `keyword windowrule` entries cannot be removed without `hyprctl reload` (which would
        also reset the user's monitor layout), so only the dedupe cache is cleared and False is returned.
        """
        with self._rules_lock:
            self._legacy_rules_key = None
        self.last_rules_ok = None
        if not self.active or not self.lua_mode:
            return False
        return self.eval_lua(build_lua_remove_rules())

    def move_audience_to_monitor(self, connector: str, fullscreen: bool = True) -> bool:
        """Silently move Audience window onto `connector` without stealing focus or warping cursor."""
        if not self.active or not connector:
            return False

        if self.lua_mode:
            return self.eval_lua(build_lua_move_audience(connector, fullscreen=fullscreen))

        # Legacy `.conf` mode: `movetoworkspacesilent` supports `,title:...` safely without focus theft
        # (never call legacy `fullscreenstate`, which ignores `,title:` and acts on focused Console!).
        win_sel = f"title:^({AUDIENCE_WIN_TITLE})$"
        for m in self.query_monitors():
            if m.get("name") == connector:
                ws = m.get("activeWorkspace") or {}
                if isinstance(ws.get("id"), int):
                    return self._is_ok_reply(
                        self._run(["dispatch", "movetoworkspacesilent", f"{int(ws['id'])},{win_sel}"])
                    )
        return False

    def ensure_extended_projector(self) -> bool:
        """
        Un-mirror mirrored EXTERNAL outputs into 1.0x extended desktop mode.

        Only emits explicit per-connector rules for the external outputs reported by
        `detect_mirrored_monitors()`. Never touches the catch-all `output = ""` / `,preferred,auto,1`
        rule, which the laptop panel may rely on for its 1.6x HiDPI scale. Returns True when there was
        nothing to un-mirror.
        """
        if not self.active:
            return False
        targets = [c for c in self.detect_mirrored_monitors() if c and not is_internal_connector(c)]
        if not targets:
            return True
        if self.lua_mode:
            stmts = [
                f'hl.monitor({{ output = {_lua_quote(conn)}, mode = "preferred", position = "auto", scale = 1 }})'
                for conn in targets
            ]
            return self.eval_lua("; ".join(stmts))
        return self._run_batch([f"keyword monitor {conn},preferred,auto,1" for conn in targets])

    def reset_color_temperature(self) -> bool:
        """Reset `hyprsunset` night-light tint to identity (6500K / 100% gamma) for accurate slide colors."""
        if not self.active:
            return False
        # `hyprctl hyprsunset identity` exits 0 with error text when hyprsunset is not running.
        return self._is_ok_reply(self._run(["hyprsunset", "identity"]))

    # ------------------------------------------------------------------ event socket (.socket2.sock)
    @staticmethod
    def event_socket_path() -> Path | None:
        """Path of Hyprland's event socket, or None outside Hyprland."""
        sig = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "").strip()
        if not sig:
            return None
        bases = []
        xdg = os.environ.get("XDG_RUNTIME_DIR", "").strip()
        if xdg:
            bases.append(Path(xdg) / "hypr")
        bases.append(Path(f"/run/user/{os.getuid()}") / "hypr")
        bases.append(Path("/tmp/hypr"))  # Hyprland < 0.40
        for base in bases:
            p = base / sig / ".socket2.sock"
            if p.exists():
                return p
        return None

    def start_event_listener(self, on_event: Callable[[str, str], None]) -> bool:
        """
        Listen on `.socket2.sock` in a daemon thread and deliver `on_event(event, data)` on the GTK main loop
        (`GLib.idle_add`) for `monitoradded*`, `monitorremoved*` and `configreloaded*` events.

        On `configreloaded` the legacy dedupe cache is invalidated before the callback, because
        `hyprctl reload` wipes runtime `eval`/`keyword` rules; the callback should re-apply them.
        Returns False (no thread started) outside Hyprland or when the socket is missing.
        Idempotent: a second call while running returns True without starting another thread.
        """
        if not self.active:
            return False
        if self._listener_thread is not None and self._listener_thread.is_alive():
            return True
        path = self.event_socket_path()
        if path is None:
            return False
        self._listener_stop.clear()
        self._listener_thread = threading.Thread(
            target=self._event_loop,
            args=(path, on_event),
            name="hyprbeamer-socket2",
            daemon=True,
        )
        self._listener_thread.start()
        return True

    def stop_event_listener(self) -> None:
        """Stop the `.socket2.sock` listener thread (safe to call when it was never started)."""
        self._listener_stop.set()
        sock = self._listener_sock
        if sock is not None:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass
        thr = self._listener_thread
        if thr is not None and thr is not threading.current_thread():
            thr.join(timeout=1.0)
        self._listener_thread = None
        self._listener_sock = None

    def _event_loop(self, path: Path, on_event: Callable[[str, str], None]) -> None:
        backoff = 0.5
        while not self._listener_stop.is_set():
            sock: socket.socket | None = None
            try:
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.settimeout(1.0)
                sock.connect(str(path))
                self._listener_sock = sock
                backoff = 0.5
                buf = b""
                while not self._listener_stop.is_set():
                    try:
                        chunk = sock.recv(4096)
                    except socket.timeout:
                        continue
                    if not chunk:
                        break  # compositor closed the socket
                    buf += chunk
                    while b"\n" in buf:
                        raw, buf = buf.split(b"\n", 1)
                        self._handle_event_line(raw.decode("utf-8", "replace"), on_event)
            except OSError:
                pass
            finally:
                self._listener_sock = None
                if sock is not None:
                    try:
                        sock.close()
                    except OSError:
                        pass
            if self._listener_stop.wait(backoff):
                break
            backoff = min(backoff * 2.0, 5.0)
            new_path = self.event_socket_path()
            if new_path is not None:
                path = new_path

    def _handle_event_line(self, line: str, on_event: Callable[[str, str], None]) -> None:
        event, sep, data = line.strip().partition(">>")
        if not sep or not event.startswith(HYPR_EVENTS_OF_INTEREST):
            return
        if event.startswith("configreloaded"):
            self.invalidate_rule_cache()

        def _dispatch() -> bool:
            if not self._listener_stop.is_set():
                try:
                    on_event(event, data)
                except Exception:
                    pass
            return False

        GLib.idle_add(_dispatch)
