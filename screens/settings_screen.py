# -*- coding: utf-8 -*-
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Header, Footer, Input, Button, Label

from cfg import G
from widgets import ToggleButton

class SettingsScreen(Screen):
    """Global configuration settings screen."""

    BINDINGS = [
        Binding("ctrl+q", "app.quit", "Quit"),
        Binding("escape", "pop",      "Back"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with VerticalScroll():
            with Vertical():
                yield Label("  Global Settings", classes="lbl")
                yield Label("  Applied to all downloads. Requires FFmpeg for some features.", classes="sub")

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
