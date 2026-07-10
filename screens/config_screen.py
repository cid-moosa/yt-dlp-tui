# -*- coding: utf-8 -*-
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Header, Footer, Input, Button, Label, Select

from cfg import G
from widgets import ToggleButton
from utils.yt_dlp_wrapper import DOWNLOADS_DIR
from screens.download_screen import DownloadScreen

class ConfigScreen(Screen):
    """Screen for configuring URL, resolution, and playlist options."""

    BINDINGS = [
        Binding("ctrl+q", "app.quit", "Quit"),
        Binding("escape", "pop",      "Back"),
    ]

    def compose(self) -> ComposeResult:
        mode = "Audio (MP3)" if G.audio_only else "Video (MP4)"
        yield Header(show_clock=True)

        with VerticalScroll():
            with Vertical():
                # ── URL Input ────────────────────────────────────────────
                yield Label("  URL", classes="lbl")
                yield Input(
                    value=G.url,
                    placeholder="https://www.youtube.com/watch?v=...",
                    id="url-input"
                )
                yield Label("⚠  Playlist detected — configure below", id="pl-warn")

                # ── Format Selection ─────────────────────────────────────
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

                # ── Playlist Box (dynamically shown) ─────────────────────
                with Vertical(id="pl-box"):
                    yield Label("  Playlist Options", classes="lbl")
                    with Horizontal(classes="row"):
                        yield Label("Download full playlist", classes="flab")
                        yield ToggleButton(id="sw-playlist", value=G.yes_playlist)
                    yield Label("  Specific items (e.g. 1-5,8)", classes="lbl")
                    yield Input(
                        value=G.pl_items,
                        placeholder="Leave empty for all",
                        id="pl-items"
                    )

                yield Label(f"  Mode: {mode}  ·  → {DOWNLOADS_DIR}", classes="sub")

                # ── Action Buttons ───────────────────────────────────────
                with Horizontal(classes="row"):
                    yield Button("← Back",          id="btn-back")
                    yield Button(" Start Download", id="btn-start")

        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#url-input", Input).focus()
        if "list=" in G.url.lower():
            self._show_playlist(True)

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

        # Persist values to singleton
        G.url          = url
        G.yes_playlist = self.query_one("#sw-playlist", ToggleButton).value
        G.pl_items     = self.query_one("#pl-items", Input).value.strip()
        if not G.audio_only:
            G.quality = str(self.query_one("#sel-quality", Select).value)
            G.codec   = str(self.query_one("#sel-codec",   Select).value)
        else:
            G.audio_kbps = str(self.query_one("#sel-audio", Select).value)

        self.app.push_screen(DownloadScreen())
