# -*- coding: utf-8 -*-
from textual.message import Message
from textual.reactive import reactive
from textual.widgets import Static
from textual.binding import Binding
from rich.text import Text

class ToggleButton(Static, can_focus=True):
    """
    Sliding-pill toggle. OFF → [  ■  OFF  ]  ON → [  ON   ■  ].
    Smoothly animates its background color state transition.
    """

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
        self.styles.background = "#0d2010" if self.value else "#28080e"
        self._render_pill()

    def _render_pill(self) -> None:
        if self.value:
            self.update(Text.assemble(("  ON   ■  ", "bold #39ff14")))
        else:
            self.update(Text.assemble(("  ■  OFF  ", "bold #ff2d78")))

    def watch_value(self, value: bool) -> None:
        self._render_pill()
        # Smoothly morph background color from dark-red to dark-green
        target_bg = "#0d2010" if value else "#28080e"
        self.animate("styles.background", target_bg, duration=0.2)
        self.post_message(self.Changed(self, self.value))

    def action_toggle_value(self) -> None:
        self.value = not self.value

    def on_click(self) -> None:
        self.value = not self.value
