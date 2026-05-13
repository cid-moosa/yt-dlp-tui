# -*- coding: utf-8 -*-
"""
yt-dlp Neon Dashboard  ·  v5.0  (Compact Multi-Screen)
Install: pip install textual yt-dlp rich
Run:     python app.py
"""
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yt_dlp
from yt_dlp.utils import DownloadError

from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll, Container
from textual.message import Message
from textual.reactive import reactive
from textual.screen import Screen
from textual.widgets import (
    Header, Footer, Input, Button, Label,
    ProgressBar, RichLog, Select, Static,
)
from rich.text import Text

DOWNLOADS_DIR = os.path.expanduser("~/Downloads")

# ─── Shared state ────────────────────────────────────────────────────────────
@dataclass
class Cfg:
    url:          str  = ""
    audio_only:   bool = False
    quality:      str  = "1080"
    codec:        str  = "any"
    audio_kbps:   str  = "0"
    yes_playlist: bool = False
    pl_items:     str  = ""
    sponsorblock: bool = False
    embed_subs:   bool = False
    embed_meta:   bool = False
    embed_thumb:  bool = False
    rate_limit:   str  = ""

G = Cfg()   # global singleton

# ─── yt-dlp logger ───────────────────────────────────────────────────────────
class YdlLog:
    def __init__(self, screen: "DownloadScreen"):
        self._s = screen
    def debug(self, m):
        if "[debug]" not in m.lower():
            self._s.app.call_from_thread(self._s.append_log, m, "dim")
    def warning(self, m):
        self._s.app.call_from_thread(self._s.append_log, m, "yellow")
    def error(self, m):
        self._s.app.call_from_thread(self._s.append_log, m, "red")

# ═══════════════════════════════════════════════════════════════════════════
# CSS — compact, vivid, dark
# ═══════════════════════════════════════════════════════════════════════════
CSS = """
/* ─ Tokens ─────────────────────────────────────────────────────────────── */
$bg0:  #0f0f14;
$bg1:  #14141c;
$bg2:  #1c1c28;
$bg3:  #252535;
$cy:   #00ffe5;
$pk:   #ff2d78;
$gr:   #39ff14;
$pu:   #bf5af2;
$am:   #ffb700;
$fg:   #e4ecf4;
$mu:   #606878;
$dim:  #2a2a3d;

/* ─ Screen ──────────────────────────────────────────────────────────────── */
Screen { background: $bg0; color: $fg; }

/* ─ Header / Footer ─────────────────────────────────────────────────────── */
Header { background: $bg1; color: $cy; text-style: bold; height: 2; }
Footer { background: $bg1; color: $mu; height: 1; }
Footer .footer--key { background: $bg3; color: $cy; text-style: bold; }

/* ─ Scrollable body ─────────────────────────────────────────────────────── */
VerticalScroll        { background: $bg0; height: 1fr; }
VerticalScroll > Vertical { padding: 0 2; }

/* ─ Labels ──────────────────────────────────────────────────────────────── */
.lbl     { color: $cy;  text-style: bold; height: 1; margin-top: 1; }
.sub     { color: $mu;  height: 1; }
.hint    { color: $am;  height: 1; text-style: italic; }

/* ─ Playlist warning — hidden until URL contains "list=" ────────────────── */
#pl-warn {
    color: $am; text-style: bold;
    height: 1; display: none;
}
#pl-warn.show { display: block; }

/* ─ Playlist container — hidden until detected ──────────────────────────── */
#pl-box { display: none; margin-top: 0; }
#pl-box.show { display: block; }

/* ─ Form rows ───────────────────────────────────────────────────────────── */
.row   { height: auto; align: left middle; margin-bottom: 1; }
.flab  { color: $mu; width: 28; height: 1; content-align: left middle; }

/* ─ Inputs ──────────────────────────────────────────────────────────────── */
Input {
    height: 3; background: $bg3; color: $fg;
    border: round $dim; padding: 0 1;
    transition: border 180ms in_out_cubic;
}
Input:focus { border: round $cy; }
Input.-invalid { border: round $pk; }

/* ─ Select — compact with visible selection ─────────────────────────────── */
Select {
    height: 3; background: $bg3; border: round $dim;
    color: $fg; width: 1fr;
    transition: border 180ms;
}
Select:focus { border: round $cy; }
/* Dropdown overlay — max-height prevents it blowing out the layout */
SelectOverlay {
    background: $bg3;
    border: round $dim;
    max-height: 10;
}
SelectOverlay > .option-list--option {
    color: $mu;
    padding: 0 1;
}
SelectOverlay > .option-list--option-highlighted {
    background: $bg1; color: $cy; text-style: bold;
}
SelectOverlay > .option-list--option-selected {
    color: $gr; text-style: bold;
}
/* The currently chosen value shown in the collapsed Select */
Select > SelectCurrent        { color: $gr; text-style: bold; }
Select > SelectCurrent Static { color: $gr; text-style: bold; }
SelectCurrent                 { color: $gr; text-style: bold; }

/* ─ ToggleButton — modern sliding pill ──────────────────────────────────── */
ToggleButton {
    width: 12;
    height: 1;
    background: transparent;
    border: none;
    padding: 0;
    content-align: left middle;
}
ToggleButton:focus { border: tall $cy; }

/* ─ Buttons — only bg/color change; no size flicker ───────────────────── */
Button {
    background: $bg3; color: $fg; border: none;
    text-style: bold;
    transition: background 140ms, color 140ms;
}
Button:hover    { background: $cy;  color: $bg0; }
Button:focus    { background: $pu;  color: $bg0; border: none; }
Button:disabled { background: $bg3; color: $mu; }

/* ─ Hero buttons (MainFormatScreen) ─────────────────────────────────────── */
#btn-video {
    background: $cy; color: $bg0; width: 1fr; height: 6; text-style: bold;
}
#btn-video:hover { background: $pu; color: $bg0; }

#btn-audio {
    background: $pk; color: $bg0; width: 1fr; height: 6; text-style: bold;
}
#btn-audio:hover { background: $am; color: $bg0; }

/* ─ Settings gear ───────────────────────────────────────────────────────── */
#btn-cfg { background: $bg2; color: $mu; width: 14; height: 2; border: none; }
#btn-cfg:hover { background: $bg3; color: $cy; }

/* ─ Action buttons ───────────────────────────────────────────────────────── */
#btn-start {
    background: $cy; color: $bg0; width: 1fr; height: 3;
    text-style: bold; border: none; margin-top: 1;
}
#btn-start:hover { background: $pk; color: $bg0; }

#btn-back { background: $bg3; color: $mu; width: 12; height: 3; border: none; margin-top: 1; }
#btn-back:hover { background: $bg2; color: $fg; }

#btn-save { background: $gr; color: $bg0; width: 12; height: 3; border: none;
            text-style: bold; margin-top: 1; }
#btn-save:hover { background: $cy; color: $bg0; }

/* ─ Download screen ─────────────────────────────────────────────────────── */
#dl-body { padding: 0 2; height: 1fr; }
ProgressBar > .bar--bar      { color: $cy; background: $bg3; }
ProgressBar > .bar--complete { color: $gr; }

#status-row { height: 1; align: left middle; margin: 1 0; }
#lbl-spin   { color: $cy; width: 2; text-style: bold; }
#lbl-status { color: $mu; text-style: italic; width: 1fr; }
#lbl-pct    { color: $cy; text-style: bold; width: 8; text-align: right; }
#lbl-done   { height: 1; margin-top: 0; }
/* Per-file tracking label — playlist info line */
#lbl-track  { color: $am; text-style: bold; height: 1; margin-bottom: 1; }

#log-box {
    height: 1fr; background: $bg1;
    border: round $dim; padding: 0 1; margin-top: 1;
}
#log-box:focus-within { border: round $pu; }
#log-panel { width: 1fr; height: 1fr; background: transparent; }

/* ─ Main screen layout ───────────────────────────────────────────────────── */
#hero-row   { height: 8; align: center middle; margin: 1 2; }
#hero-row > Button { margin: 0 1; }
#tagline    { color: $mu; text-align: center; height: 1; margin: 0 0 1 0; }
#cfg-row    { height: 2; align: right middle; margin: 0 2; }
"""

# ═══════════════════════════════════════════════════════════════════════════
# ToggleButton — modern sliding pill (replaces built-in Switch)
# ═══════════════════════════════════════════════════════════════════════════
class ToggleButton(Static, can_focus=True):
    """Sliding-pill toggle. OFF → [  ■  OFF  ]  ON → [  ON   ■  ]. Drop-in for Switch."""

    BINDINGS = [Binding("enter,space", "toggle_value", "Toggle", show=False)]

    class Changed(Message):
        """Posted when the toggle changes state."""
        def __init__(self, button: "ToggleButton", value: bool) -> None:
            super().__init__()
            self.button = button
            self.value  = value

    value: reactive[bool] = reactive(False)

    def __init__(self, value: bool = False, **kwargs) -> None:
        super().__init__(**kwargs)
        self._init_val = value

    def on_mount(self) -> None:
        self.value = self._init_val
        self._render_pill()

    def _render_pill(self) -> None:
        if self.value:
            self.update(Text.assemble(("  ON   ■  ", "bold #39ff14 on #0d2010")))
        else:
            self.update(Text.assemble(("  ■  OFF  ", "bold #ff2d78 on #28080e")))

    def watch_value(self, _: bool) -> None:
        self._render_pill()
        self.post_message(self.Changed(self, self.value))

    def action_toggle_value(self) -> None:
        self.value = not self.value

    def on_click(self) -> None:
        self.value = not self.value

# ═══════════════════════════════════════════════════════════════════════════
# Screen 1 — Main Menu
# ═══════════════════════════════════════════════════════════════════════════
class MainScreen(Screen):
    BINDINGS = [Binding("ctrl+q", "app.quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Label("  Select a download mode to begin", id="tagline")
        with Horizontal(id="hero-row"):
            yield Button("🎬  Video\n\n   MP4 · best quality", id="btn-video")
            yield Button("🎵  Audio\n\n   MP3 · best quality", id="btn-audio")
        with Horizontal(id="cfg-row"):
            yield Button("⚙  Settings", id="btn-cfg")
        yield Footer()

    @on(Button.Pressed, "#btn-video")
    def go_video(self) -> None:
        G.audio_only = False
        self.app.push_screen(ConfigScreen())

    @on(Button.Pressed, "#btn-audio")
    def go_audio(self) -> None:
        G.audio_only = True
        self.app.push_screen(ConfigScreen())

    @on(Button.Pressed, "#btn-cfg")
    def go_settings(self) -> None:
        self.app.push_screen(SettingsScreen())

# ═══════════════════════════════════════════════════════════════════════════
# Screen 2 — URL & Format Config
# ═══════════════════════════════════════════════════════════════════════════
class ConfigScreen(Screen):
    BINDINGS = [
        Binding("ctrl+q", "app.quit", "Quit"),
        Binding("escape", "pop",      "Back"),
    ]

    def compose(self) -> ComposeResult:
        mode = "Audio (MP3)" if G.audio_only else "Video (MP4)"
        yield Header(show_clock=True)

        with VerticalScroll():
            with Vertical():
                # ── URL ──────────────────────────────────────────────────
                yield Label("  URL", classes="lbl")
                yield Input(value=G.url,
                            placeholder="https://www.youtube.com/watch?v=...",
                            id="url-input")
                # Playlist warning — hidden by default
                yield Label("⚠  Playlist detected — configure below",
                            id="pl-warn")

                # ── Format-specific options ───────────────────────────────
                if not G.audio_only:
                    yield Label("  Resolution", classes="lbl")
                    yield Select(
                        options=[
                            ("▶ Best Available", "best"),
                            ("4K · 2160p",       "2160"),
                            ("2K · 1440p",       "1440"),
                            ("FHD · 1080p",      "1080"),
                            ("HD · 720p",         "720"),
                            ("SD · 480p",         "480"),
                            ("360p",              "360"),
                        ],
                        value=G.quality,
                        id="sel-quality",
                    )
                    yield Label("  Video Codec", classes="lbl")
                    yield Select(
                        options=[
                            ("▶ Any (auto)",  "any"),
                            ("H.264 / AVC", "h264"),
                            ("VP9",          "vp9"),
                            ("AV1",          "av1"),
                        ],
                        value=G.codec,
                        id="sel-codec",
                    )
                else:
                    yield Label("  Audio Bitrate", classes="lbl")
                    yield Select(
                        options=[
                            ("▶ Best",      "0"),
                            ("320 kbps", "320"),
                            ("192 kbps", "192"),
                            ("128 kbps", "128"),
                        ],
                        value=G.audio_kbps,
                        id="sel-audio",
                    )

                # ── Playlist box — hidden until detected ──────────────────
                with Vertical(id="pl-box"):
                    yield Label("  Playlist Options", classes="lbl")
                    with Horizontal(classes="row"):
                        yield Label("Download full playlist", classes="flab")
                        yield ToggleButton(id="sw-playlist", value=G.yes_playlist)
                    yield Label("  Specific items (e.g. 1-5,8)", classes="lbl")
                    yield Input(value=G.pl_items,
                                placeholder="Leave empty for all",
                                id="pl-items")

                yield Label(f"  Mode: {mode}  ·  → {DOWNLOADS_DIR}", classes="sub")

                # ── Action buttons ────────────────────────────────────────
                with Horizontal(classes="row"):
                    yield Button("← Back",          id="btn-back")
                    yield Button(" Start Download", id="btn-start")

        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#url-input", Input).focus()
        # Restore playlist box if URL already has a playlist
        if "list=" in G.url.lower():
            self._show_playlist(True)

    # ── Reactive playlist detection ───────────────────────────────────────
    @on(Input.Changed, "#url-input")
    def _check_url(self, event: Input.Changed) -> None:
        is_pl = "list=" in event.value.lower()
        self._show_playlist(is_pl)

    def _show_playlist(self, show: bool) -> None:
        warn = self.query_one("#pl-warn")
        box  = self.query_one("#pl-box")
        if show:
            warn.add_class("show")
            box.add_class("show")
        else:
            warn.remove_class("show")
            box.remove_class("show")

    # ── Navigation ────────────────────────────────────────────────────────
    def action_pop(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-back")
    def go_back(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-start")
    def start(self) -> None:
        url = self.query_one("#url-input", Input).value.strip()
        if not url:
            inp = self.query_one("#url-input", Input)
            inp.add_class("-invalid")
            return

        # Persist state
        G.url          = url
        G.yes_playlist = self.query_one("#sw-playlist", ToggleButton).value
        G.pl_items     = self.query_one("#pl-items", Input).value.strip()
        if not G.audio_only:
            G.quality = str(self.query_one("#sel-quality", Select).value)
            G.codec   = str(self.query_one("#sel-codec",   Select).value)
        else:
            G.audio_kbps = str(self.query_one("#sel-audio", Select).value)

        self.app.push_screen(DownloadScreen())

# ═══════════════════════════════════════════════════════════════════════════
# Screen 3 — Download Monitor
# ═══════════════════════════════════════════════════════════════════════════
class DownloadScreen(Screen):
    BINDINGS = [Binding("ctrl+q", "app.quit", "Quit")]

    _BRAILLE  = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    _pct:      reactive[float] = reactive(0.0)
    _spin_idx: int  = 0
    _active:   bool = False

    def compose(self) -> ComposeResult:
        mode = "Audio (MP3)" if G.audio_only else f"Video {G.quality}p · {G.codec}"
        yield Header(show_clock=True)
        with Vertical(id="dl-body"):
            yield Label(f"  {mode}", classes="lbl")
            yield Label(f"  {G.url[:80]}{'…' if len(G.url) > 80 else ''}", classes="sub")
            yield ProgressBar(total=100, show_eta=False, id="progress-bar")
            yield Label("", id="lbl-track")
            with Horizontal(id="status-row"):
                yield Label("",              id="lbl-spin")
                yield Label("Initialising…", id="lbl-status")
                yield Label("",              id="lbl-pct")
            yield Label("", id="lbl-done")
            yield Label("  Live Output", classes="lbl")
            with Container(id="log-box"):
                yield RichLog(id="log-panel", highlight=True, markup=True, wrap=True)
        yield Footer()

    def on_mount(self) -> None:
        self._run(G)
        self.set_interval(0.1, self._spin_tick)

    def _spin_tick(self) -> None:
        if not self._active:
            return
        self._spin_idx = (self._spin_idx + 1) % len(self._BRAILLE)
        self.query_one("#lbl-spin", Label).update(
            f"[bold cyan]{self._BRAILLE[self._spin_idx]}[/]")

    def watch__pct(self, v: float) -> None:
        self.query_one("#progress-bar", ProgressBar).progress = v
        if v > 0:
            self.query_one("#lbl-pct", Label).update(f"{v:5.1f}%")

    # ── Worker ─────────────────────────────────────────────────────────────
    @work(thread=True)
    def _run(self, cfg: Cfg) -> None:

        def hook(d: dict) -> None:
            """
            Thread-safe progress hook.  All UI mutations go through
            call_from_thread() — the only safe path from a worker thread.

            Aggregate playlist math:
              file_fraction  = downloaded_bytes / total_bytes   (0.0 – 1.0)
              overall_%      = ((index - 1) + file_fraction) / count * 100
            This makes the bar advance continuously across every file in a
            playlist instead of resetting per track.
            """
            st = d.get("status", "")
            if st == "downloading":
                # ── Per-file byte progress ────────────────────────────────
                dl  = d.get("downloaded_bytes", 0) or 0
                tot = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                file_frac = (dl / tot) if tot else 0.0   # 0.0 – 1.0

                # ── Playlist position ────────────────────────────────────
                pl_idx   = d.get("playlist_index")    or 1
                pl_count = d.get("playlist_count")    or 1

                # ── Aggregate percentage across all files ─────────────────
                # Formula: completed files + current fraction, scaled to 100
                overall_pct = ((pl_idx - 1) + file_frac) / pl_count * 100

                spd = d.get("_speed_str", "—").strip()
                eta = d.get("_eta_str",   "—").strip()

                # Build a rich track-info string (smooth 2-dp percentage)
                file_pct = file_frac * 100
                if pl_count > 1:
                    track_str = (
                        f"File {pl_idx} of {pl_count}  "
                        f"│  File: {file_pct:6.2f}%  "
                        f"│  Overall: {overall_pct:6.2f}%  "
                        f"│  {spd}"
                    )
                else:
                    track_str = f"{file_pct:6.2f}%  │  {spd}  │  ETA {eta}"

                # All three dispatches are thread-safe via call_from_thread
                self.app.call_from_thread(
                    self._tick, overall_pct, spd, eta, track_str)

            elif st == "finished":
                fname = d.get("filename", "")
                self.app.call_from_thread(
                    self.append_log, f"Finished: {Path(fname).name}", "green")
            elif st == "error":
                self.app.call_from_thread(self.append_log, "Hook error.", "red")

        opts = _build_opts(cfg, hook, YdlLog(self))
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([cfg.url])
        except DownloadError as e:
            self.app.call_from_thread(self.append_log, f"Failed: {e}", "red")
            self.app.call_from_thread(self._done, False)
        except Exception as e:
            self.app.call_from_thread(self.append_log, f"Error: {e}", "red")
            self.app.call_from_thread(self._done, False)
        else:
            self.app.call_from_thread(self._done, True)

    def _tick(self, pct: float, spd: str, eta: str, track_str: str = "") -> None:
        self._active = True
        self._pct = pct
        self.query_one("#lbl-status", Label).update(f" ETA {eta}")
        if track_str:
            self.query_one("#lbl-track", Label).update(track_str)

    def _done(self, ok: bool) -> None:
        self._active = False
        self.query_one("#lbl-spin", Label).update("")
        if ok:
            self._pct = 100.0
            self.query_one("#lbl-done", Label).update(
                "[bold #39ff14]✔  Complete! Files saved to Downloads.[/]")
            self.query_one("#lbl-status", Label).update("Done.")
            self.query_one("#lbl-pct",    Label).update("[bold green]100%[/]")
        else:
            self.query_one("#lbl-done", Label).update(
                "[bold #ff2d78]✖  Failed — see log above.[/]")

    def append_log(self, msg: str, style: str = "dim") -> None:
        self.query_one("#log-panel", RichLog).write(
            Text.from_markup(f"[{style}]{msg.strip()}[/]"))

# ═══════════════════════════════════════════════════════════════════════════
# Screen 4 — Settings
# ═══════════════════════════════════════════════════════════════════════════
class SettingsScreen(Screen):
    BINDINGS = [
        Binding("ctrl+q", "app.quit", "Quit"),
        Binding("escape", "pop",      "Back"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            with Vertical():
                yield Label("  Global Settings", classes="lbl")
                yield Label("  Applied to all downloads.  Requires ffmpeg for some options.", classes="sub")

                for sw_id, label, val in [
                    ("sw-sb",    "SponsorBlock (auto-remove sponsors)", G.sponsorblock),
                    ("sw-subs",  "Embed Subtitles",                     G.embed_subs),
                    ("sw-meta",  "Embed Metadata",                      G.embed_meta),
                    ("sw-thumb", "Embed Thumbnail",                     G.embed_thumb),
                ]:
                    with Horizontal(classes="row"):
                        yield Label(label, classes="flab")
                        yield ToggleButton(id=sw_id, value=val)

                yield Label("  Rate Limit  (e.g. 2M · 500K · leave blank = unlimited)", classes="lbl")
                yield Input(value=G.rate_limit, placeholder="e.g. 2M", id="inp-rate")

                with Horizontal(classes="row"):
                    yield Button("← Back",  id="btn-back")
                    yield Button("✔  Save", id="btn-save")

        yield Footer()

    def action_pop(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-back")
    def go_back(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-save")
    def save(self) -> None:
        G.sponsorblock = self.query_one("#sw-sb",    ToggleButton).value
        G.embed_subs   = self.query_one("#sw-subs",  ToggleButton).value
        G.embed_meta   = self.query_one("#sw-meta",  ToggleButton).value
        G.embed_thumb  = self.query_one("#sw-thumb", ToggleButton).value
        G.rate_limit   = self.query_one("#inp-rate", Input).value.strip()
        self.app.pop_screen()

# ═══════════════════════════════════════════════════════════════════════════
# yt-dlp options builder (pure function — no UI deps)
# ═══════════════════════════════════════════════════════════════════════════
def _build_opts(cfg: Cfg, hook, logger) -> dict:
    codec_map = {
        "h264": "[vcodec^=avc1]", "vp9": "[vcodec^=vp9]",
        "av1":  "[vcodec^=av01]", "any": "",
    }
    c = codec_map.get(cfg.codec, "")

    if cfg.audio_only:
        fmt = "bestaudio/best"
    elif cfg.quality == "best":
        fmt = f"bestvideo{c}[ext=mp4]+bestaudio[ext=m4a]/bestvideo{c}+bestaudio/best"
    else:
        h = cfg.quality
        fmt = (f"bestvideo[height<={h}]{c}[ext=mp4]+bestaudio[ext=m4a]"
               f"/bestvideo[height<={h}]{c}+bestaudio/best")

    opts: dict = {
        "format":         fmt,
        "outtmpl":        os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s"),
        "progress_hooks": [hook],
        "logger":         logger,
        "quiet":          True,
        "no_warnings":    True,
    }

    if not cfg.audio_only:
        opts["merge_output_format"] = "mp4"

    # Playlist
    if cfg.yes_playlist:
        opts["yes_playlist"] = True
        if cfg.pl_items:
            opts["playlist_items"] = cfg.pl_items
    else:
        opts["no_playlist"] = True

    # Post-processors
    pp = []
    if cfg.audio_only:
        pp.append({"key": "FFmpegExtractAudio",
                   "preferredcodec": "mp3",
                   "preferredquality": cfg.audio_kbps})
    if cfg.embed_subs:
        opts.update({"writesubtitles": True, "writeautomaticsub": True})
        pp.append({"key": "FFmpegEmbedSubtitle"})
    if cfg.embed_meta:
        pp.append({"key": "FFmpegMetadata", "add_metadata": True})
    if cfg.embed_thumb:
        opts["writethumbnail"] = True
        pp.append({"key": "EmbedThumbnail"})
    if cfg.sponsorblock:
        opts["sponsorblock_remove"] = ["sponsor", "intro", "outro"]
    if cfg.rate_limit:
        opts["ratelimit"] = cfg.rate_limit
    if pp:
        opts["postprocessors"] = pp

    return opts

# ═══════════════════════════════════════════════════════════════════════════
# App
# ═══════════════════════════════════════════════════════════════════════════
class YtDlpApp(App):
    TITLE   = "  yt-dlp  Neon"
    CSS     = CSS
    BINDINGS= [Binding("ctrl+q", "quit", "Quit", show=True)]

    def on_mount(self) -> None:
        self.push_screen(MainScreen())

if __name__ == "__main__":
    YtDlpApp().run()
