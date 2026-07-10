# -*- coding: utf-8 -*-
import os
from pathlib import Path
from typing import Any, Dict

import yt_dlp
from yt_dlp.utils import DownloadError

from textual import work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import reactive
from textual.screen import Screen
from textual.widgets import Header, Footer, Label, ProgressBar, RichLog

from cfg import G, Cfg
from utils.yt_dlp_wrapper import build_opts

# ─── yt-dlp logger wrapper ───────────────────────────────────────────────────
class YdlLog:
    """Thread-safe logger wrapper for yt-dlp output logging."""
    def __init__(self, screen: "DownloadScreen") -> None:
        self._s = screen

    def debug(self, m: str) -> None:
        if "[debug]" not in m.lower():
            self._s.app.call_from_thread(self._s.append_log, m, "dim")

    def warning(self, m: str) -> None:
        self._s.app.call_from_thread(self._s.append_log, m, "yellow")

    def error(self, m: str) -> None:
        self._s.app.call_from_thread(self._s.append_log, m, "red")

# ─── Download monitor screen ─────────────────────────────────────────────────
class DownloadScreen(Screen):
    """Screen for monitoring download progress, speed, and stdout logs."""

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
        self._spin_timer = self.set_interval(0.1, self._spin_tick)

    def _spin_tick(self) -> None:
        if not self._active:
            return
        self._spin_idx = (self._spin_idx + 1) % len(self._BRAILLE)
        self.query_one("#lbl-spin", Label).update(
            f"[bold cyan]{self._BRAILLE[self._spin_idx]}[/]"
        )

    def watch__pct(self, v: float) -> None:
        """Update progress bar whenever the animated reactive percent property changes."""
        self.query_one("#progress-bar", ProgressBar).progress = v
        if v > 0:
            self.query_one("#lbl-pct", Label).update(f"{v:5.1f}%")

    # ── Thread-Safe Worker ─────────────────────────────────────────────────
    @work(thread=True)
    def _run(self, cfg: Cfg) -> None:

        def hook(d: dict) -> None:
            st = d.get("status", "")
            if st == "downloading":
                # Calculate percentages
                dl  = d.get("downloaded_bytes", 0) or 0
                tot = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                file_frac = (dl / tot) if tot else 0.0

                pl_idx   = d.get("playlist_index")    or 1
                pl_count = d.get("playlist_count")    or 1
                overall_pct = ((pl_idx - 1) + file_frac) / pl_count * 100

                spd = d.get("_speed_str", "—").strip()
                eta = d.get("_eta_str",   "—").strip()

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

                self.app.call_from_thread(
                    self._tick, overall_pct, spd, eta, track_str
                )

            elif st == "finished":
                fname = d.get("filename", "")
                self.app.call_from_thread(
                    self.append_log, f"Finished: {Path(fname).name}", "green"
                )
            elif st == "error":
                self.app.call_from_thread(self.append_log, "Hook error.", "red")

        opts = build_opts(cfg, hook, YdlLog(self))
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
        # Animate value changes smoothly
        self.animate("_pct", pct, duration=0.2, easing="out_cubic")
        self.query_one("#lbl-status", Label).update(f" ETA {eta}")
        if track_str:
            self.query_one("#lbl-track", Label).update(track_str)

    def _done(self, ok: bool) -> None:
        self._active = False
        # Stop background ticker to save CPU
        if hasattr(self, "_spin_timer"):
            self._spin_timer.stop()

        self.query_one("#lbl-spin", Label).update("")
        if ok:
            # Animate completion percentage
            self.animate("_pct", 100.0, duration=0.1)
            self.query_one("#lbl-done", Label).update(
                "[bold #39ff14]✔  Complete! Files saved to Downloads.[/]"
            )
            self.query_one("#lbl-status", Label).update("Done.")
            self.query_one("#lbl-pct",    Label).update("[bold green]100%[/]")
        else:
            self.query_one("#lbl-done", Label).update(
                "[bold #ff2d78]✖  Failed — see log above.[/]"
            )

    def append_log(self, msg: str, style: str = "dim") -> None:
        self.query_one("#log-panel", RichLog).write(
            Text.from_markup(f"[{style}]{msg.strip()}[/]")
        )
