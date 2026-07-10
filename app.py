# -*- coding: utf-8 -*-
"""
yt-dlp Neon Dashboard  ·  v5.0  (Modularized)
Run:     python app.py
"""
from textual.app import App
from textual.binding import Binding

from screens.main_screen import MainScreen

# ─── Global Neon Theme Stylesheet ────────────────────────────────────────────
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

/* ─ Playlist warning ────────────────────────────────────────────────────── */
#pl-warn {
    color: $am; text-style: bold;
    height: 1; display: none;
}
#pl-warn.show { display: block; }

/* ─ Playlist container ──────────────────────────────────────────────────── */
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

/* ─ Select ──────────────────────────────────────────────────────────────── */
Select {
    height: 3; background: $bg3; border: round $dim;
    color: $fg; width: 1fr;
    transition: border 180ms;
}
Select:focus { border: round $cy; }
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
Select > SelectCurrent        { color: $gr; text-style: bold; }
Select > SelectCurrent Static { color: $gr; text-style: bold; }
SelectCurrent                 { color: $gr; text-style: bold; }

/* ─ ToggleButton ────────────────────────────────────────────────────────── */
ToggleButton {
    width: 12;
    height: 1;
    background: transparent;
    border: none;
    padding: 0;
    content-align: left middle;
}
ToggleButton:focus { border: tall $cy; }

/* ─ Buttons ─────────────────────────────────────────────────────────────── */
Button {
    background: $bg3; color: $fg; border: none;
    text-style: bold;
    transition: background 140ms, color 140ms;
}
Button:hover    { background: $cy;  color: $bg0; }
Button:focus    { background: $pu;  color: $bg0; border: none; }
Button:disabled { background: $bg3; color: $mu; }

/* ─ Hero buttons ────────────────────────────────────────────────────────── */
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

/* ─ Action buttons ──────────────────────────────────────────────────────── */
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

/* ─ Download monitor ────────────────────────────────────────────────────── */
#dl-body { padding: 0 2; height: 1fr; }
ProgressBar > .bar--bar      { color: $cy; background: $bg3; }
ProgressBar > .bar--complete { color: $gr; }

#status-row { height: 1; align: left middle; margin: 1 0; }
#lbl-spin   { color: $cy; width: 2; text-style: bold; }
#lbl-status { color: $mu; text-style: italic; width: 1fr; }
#lbl-pct    { color: $cy; text-style: bold; width: 8; text-align: right; }
#lbl-done   { height: 1; margin-top: 0; }
#lbl-track  { color: $am; text-style: bold; height: 1; margin-bottom: 1; }

#log-box {
    height: 1fr; background: $bg1;
    border: round $dim; padding: 0 1; margin-top: 1;
}
#log-box:focus-within { border: round $pu; }
#log-panel { width: 1fr; height: 1fr; background: transparent; }

/* ─ Layout positions ────────────────────────────────────────────────────── */
#hero-row   { height: 8; align: center middle; margin: 1 2; }
#hero-row > Button { margin: 0 1; }
#tagline    { color: $mu; text-align: center; height: 1; margin: 0 0 1 0; }
#cfg-row    { height: 2; align: right middle; margin: 0 2; }
"""

class YtDlpApp(App):
    """Main Textual TUI Application instance."""
    TITLE    = "  yt-dlp  Neon"
    CSS      = CSS
    BINDINGS = [Binding("ctrl+q", "quit", "Quit", show=True)]

    def on_mount(self) -> None:
        self.push_screen(MainScreen())

if __name__ == "__main__":
    YtDlpApp().run()
