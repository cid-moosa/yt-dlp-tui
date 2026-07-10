# -*- coding: utf-8 -*-
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Header, Footer, Button, Label

from cfg import G
from screens.config_screen import ConfigScreen
from screens.settings_screen import SettingsScreen

class MainScreen(Screen):
    """TUI Main Menu screen."""

    BINDINGS = [Binding("ctrl+q", "app.quit", "Quit")]

    _current_color_idx = 0
    _COLORS = ["#00ffe5", "#ff2d78", "#bf5af2", "#39ff14"]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Label("  Select a download mode to begin", id="tagline")
        with Horizontal(id="hero-row"):
            yield Button("🎬  Video\n\n   MP4 · best quality", id="btn-video")
            yield Button("🎵  Audio\n\n   MP3 · best quality", id="btn-audio")
        with Horizontal(id="cfg-row"):
            yield Button("⚙  Settings", id="btn-cfg")
        yield Footer()

    def on_mount(self) -> None:
        # Initialize neon pulse transition cycle
        self.set_interval(2.0, self._pulse_tick)

    def _pulse_tick(self) -> None:
        """Interpolate tagline text color through a spectrum of vivid neon colors."""
        try:
            tagline = self.query_one("#tagline", Label)
            self._current_color_idx = (self._current_color_idx + 1) % len(self._COLORS)
            target_color = self._COLORS[self._current_color_idx]
            self.animate(tagline.styles, "color", target_color, duration=1.5)
        except Exception:
            # Safe fallback if widget is unmounted
            pass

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
