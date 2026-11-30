# SPDX-License-Identifier: GPL-3.0-or-later
"""VictoriOS Control Panel design schema.

Every size, spacing, font and color the Control Panel and its applets use comes from
here, so all screens look like one product. Based on the Windows Vista / Windows 7 UX
guidelines (Segoe UI 9 pt body, 12 pt "main instruction" in blue, ~11 px dialog margins,
~7 px between related and ~11 px between unrelated controls), rounded to a 4 px grid.
Text #003399 / #0066CC / #3399FF are the guideline values (unchanged in Windows 7).

The navigation pane is Windows 7's: a pale blue gradient with a hairline on its right,
dark blue links, the current page in bold black, no bullets. (The fork's upstream, Vista
Control Panel, drew Vista's blue-to-green pane here.)

Dark mode: COLOR holds the light palette and DARK overrides it. apply_scheme() picks one:
by default the system's (a dark KDE color scheme gives the dark palette, with the page and
text colors taken from the scheme itself), and the Control Panel follows later changes of
the system scheme. So code must look colors up when it builds or paints something
(color(key) / COLOR[key]), never copy them into module constants.

Fonts are *ratios* of the system UI font, so a larger system font scales everything
consistently. Use the roles below; don't set point sizes or colors directly."""
from dataclasses import dataclass

from PyQt6.QtGui import QFont

# ----------------------------------------------------------------------------- colors
COLOR = {
    "text": "#000000",          # normal text, values (Vista: black)
    "secondary": "#5b5b5b",     # descriptions, explanations, column captions
    "instruction": "#003399",   # main instruction / page headings (Vista MainInstruction)
    "section": "#003399",       # section headings (Vista group headers)
    "heading": "#1e7b1e",       # category and applet names (the Control Panel green)
    "link": "#0066cc",          # Vista HyperLinkText
    "link_hover": "#3399ff",    # Vista Hot
    "pane_link": "#1e3287",     # navigation pane links (Windows 7: dark blue)
    "pane_hover": "#3399ff",
    "pane_current": "#000000",  # the page you are on: bold black
    "pane_heading": "#5b5b5b",  # "See also", "Tasks"
    "pane_g0": "#f5f9fd",       # navigation pane gradient, top ... bottom
    "pane_g1": "#eef4fb",
    "pane_g2": "#e6eef8",
    "pane_g3": "#dfe9f5",
    "pane_edge": "#c5d5e8",     # hairline between the pane and the page
    "task_sep": "#a0a0a0",      # the "|" between task links on a category page
    "item_hover": "#e5f3fb",    # Large / Small icons: hovered item (Windows 7 Explorer)
    "item_hover_border": "#70c0e7",
    "error": "#b00020",
    "rule": "#d5dfe9",          # horizontal separator lines
    "command_area": "#f0f0f0",  # Vista: the grey strip with the buttons under a page
    "command_line": "#dfdfdf",
    "page": "#ffffff",          # content background
    "pane_top": "#dce8f6",      # task pane gradient
    "pane_bottom": "#eef4fb",
    "pane_border": "#b9cbe2",
    "field_border": "#8ea6c4",  # address bar
    "crumb_sep": "#6b7d93",
    "select": "#2a7ad8",        # selected swatch/tile border
    "select_hover": "#6fb0f0",
    "swatch_border": "#8a9bb0",
    "clock_rim": "#7d93ad",     # analog clock (Date and Time)
    "clock_face": "#ffffff",
    "clock_tick": "#3a4a5c",
    "clock_tick_minor": "#a9b6c6",
    "clock_hand": "#1f2f44",
    "clock_second": "#c0392b",
    "canvas": "#f3f6fa",        # monitor arrangement background (Display Settings)
    "monitor": "#5b7fae",
    "monitor_disabled": "#a9b6c6",
    "monitor_selected": "#2a7ad8",
    "monitor_text": "#ffffff",
    "identify_bg": "#1e3287",   # "Identify Monitors" number overlay
    "identify_text": "#ffffff",
    "bezel_top": "#4a4f57",     # monitor illustration (Screen Saver preview)
    "bezel_bottom": "#1d2025",
    "bezel_edge": "#15171a",
    "stand": "#2b2f35",
    "status_on": "#2e9b3a",     # "On" indicator (Sharing and Discovery)
    "on_error": "#ffffff",      # mark drawn on an error-colored badge (network map)
    "navbar_g0": "#f4f7fc",     # address row gradient, top ... bottom, and its bottom line
    "navbar_g1": "#d4dbed",
    "navbar_g2": "#e1e6f6",
    "navbar_edge": "#8b9db5",
    "details_g0": "#f6faf9",    # Explorer details pane (Programs and Features), left ... right
    "details_g1": "#edfaff",
    "details_g2": "#e8f7fc",
    "details_g3": "#d5ebf8",
    "details_g4": "#c7ddf2",
    "details_g5": "#c0dbf0",
    "details_shade": "#9fbcd2",  # shading under its top line
    "details_line": "#a7b1ba",
    "details_key": "#5a6779",   # "Publisher:", "Size:" ...
    "list_border": "#8e9fb6",   # frame around the program list
    "box_rule": "#d0d0d0",      # Network and Sharing Center: box and row rules (measured)
    "row_bg": "#f3f4f8",        # Sharing and Discovery row background (measured)
    "button_g0": "#ffffff",     # round expand button: gradient, hover, edge and chevron
    "button_g1": "#eef2f7",
    "button_g2": "#d9e1ea",
    "button_hover_g1": "#e3f1fb",
    "button_hover_g2": "#c4e2f7",
    "button_edge": "#7d8fa5",
    "button_edge_hover": "#3c7fb1",
    "button_glyph": "#2b3c52",
    "link_ok": "#86c15e",       # network map: a working connection (green double line)
    "link_ok2": "#5c9f37",
    "badge_ok": "#3d9a3b",      # green check badge on the default sound device
}

# Windows 7 had no dark mode. This is the same design in the colors Windows 10 / 11 use for
# dark apps: near-black pages, light text, lighter blues and greens. Keys not listed here
# (the monitor illustration, the Vista command bar, ...) are dark enough already.
DARK = {
    "text": "#e6e6e6",
    "secondary": "#a9adb3",
    "instruction": "#82b4ff",
    "section": "#82b4ff",
    "heading": "#6cc76c",
    "link": "#5eaaff",
    "link_hover": "#99caff",
    "pane_link": "#a8c2f0",
    "pane_hover": "#99caff",
    "pane_current": "#ffffff",
    "pane_heading": "#a0a6ad",
    "pane_g0": "#222b36",
    "pane_g1": "#1f2731",
    "pane_g2": "#1c232c",
    "pane_g3": "#192028",
    "pane_edge": "#35414f",
    "task_sep": "#6b7078",
    "item_hover": "#1f3a52",
    "item_hover_border": "#3d7fb0",
    "error": "#ff6b6b",
    "rule": "#3a4048",
    "command_area": "#25282c",
    "command_line": "#3a3e44",
    "page": "#191a1c",
    "pane_top": "#222b36",
    "pane_bottom": "#1c232c",
    "pane_border": "#35465a",
    "field_border": "#4d6580",
    "crumb_sep": "#8f9db0",
    "select": "#4a9af0",
    "swatch_border": "#5f6c7c",
    "clock_rim": "#5f7590",
    "clock_face": "#23272c",
    "clock_tick": "#c8d2de",
    "clock_tick_minor": "#5b6675",
    "clock_hand": "#e4ecf5",
    "clock_second": "#ff6b5b",
    "canvas": "#1e2227",
    "monitor": "#3f6596",
    "monitor_disabled": "#4a5260",
    "monitor_selected": "#4a9af0",
    "status_on": "#4cc35a",
    "navbar_g0": "#30353c",
    "navbar_g1": "#262a30",
    "navbar_g2": "#22262b",
    "navbar_edge": "#0f1114",
    "details_g0": "#1d2227",
    "details_g1": "#1c242b",
    "details_g2": "#1b252e",
    "details_g3": "#1a2733",
    "details_g4": "#1a2838",
    "details_g5": "#1a293b",
    "details_shade": "#000000",
    "details_line": "#3a4048",
    "details_key": "#9aa6b5",
    "list_border": "#4d6580",
    "box_rule": "#3a3e44",
    "row_bg": "#202326",
    "button_g0": "#4a5059",
    "button_g1": "#383d44",
    "button_g2": "#2c3036",
    "button_hover_g1": "#2c4a66",
    "button_hover_g2": "#24405a",
    "button_edge": "#5f6c7c",
    "button_edge_hover": "#3d7fb0",
    "button_glyph": "#dfe6ee",
}
LIGHT = dict(COLOR)
SCHEMES = ("auto", "light", "dark")
_scheme = {"mode": "auto", "dark": False}

# ----------------------------------------------------------------------------- spacing
# Vista's spacing (UX guidelines, relative pixels): 11 margins, 7 related, 11 unrelated,
# 5 label-to-control, 16 to the first control of a group box. Use the semantic names in code.
XS, S, M, L, XL, XXL = 4, 7, 11, 16, 23, 32   # Vista: 7 related, 11 unrelated / margins, 23 page edge

SPACE = {
    "none": 0,            # lines that read as one item (a choice and its "using ..." line)
    "link_gap": XS,       # between stacked links (task lists, pane links)
    "related": S,         # between related controls (label/field, radio/description)
    "unrelated": M,       # between separate blocks or groups
    "section": L,         # space before a new section heading
    "icon_gap": M,        # icon to its text
    "grid_h": L,          # label/value columns
    "grid_v": S,          # rows in a label/value grid
    "home_col": XXL,      # Control Panel home: between the two category columns
    "home_row": XL,       # Control Panel home: between categories
    "tile": S,            # between swatches / tiles in a row
}

MARGIN = {                # (left, top, right, bottom)
    "dialog": (M, M, M, M),            # outer dialog edge (around tabs and buttons)
    "dialog_page": (M, M, M, M),       # inside a tab / the single page of a dialog
    "cp_page": (23, 20, 23, XL),       # Control Panel content (Vista: heading 23 px from the pane)
    "taskpane": (16, 16, 8, 16),       # Windows 7: links 16 px from the pane's edge
    "pane_row": (0, 0, 0, 0),
    "navbar": (S, S - 2, S, S - 2),
    "address": (XS, 1, XS, 1),
    "choice": (S, S - 2, M, S - 2),    # a clickable choice row (AutoPlay actions)
    "none": (0, 0, 0, 0),
}

ICON = {"small": 16, "toolbar": 24, "medium": 32, "large": 48, "hero": 128}

SIZE = {                  # default window sizes (w, h)
    "control_panel": (980, 700),
    "dialog": (460, 500),            # standard property sheet
    "dialog_wide": (620, 540),       # pages with two columns of controls
    "taskpane_width": 200,           # navigation pane
    "pane_pitch": 22,                # one pane link per 22 px
    "pane_bullet": 0,                # Windows 7 marks the current page in bold, without a bullet
    "dialog_pane_width": 208,        # task pane inside an applet window (as wide as Vista's)
    "search_width": 220,
    "label_column": 180,             # first column of label/value grids
    "swatch": (60, 52),              # color swatches (Window Color)
    "clock": 150,                    # analog clock (Date and Time)
    "classic_tile": (75, 98),        # (upstream's Classic View grid cell; unused)
    "classic_columns": (75, 100),
    "icons_large": (250, 44),        # "Large icons" view: 32 px icon, name to its right
    "icons_small": (220, 24),        # "Small icons" view: 16 px icon
    "button_min_width": 80,          # OK / Cancel / Apply (Windows: 50 DLU)
    "monitor_canvas_height": 170,    # Display Settings arrangement area
    "identify": (220, 220),          # Identify Monitors overlay
    "monitor_preview": (240, 200),   # Screen Saver preview monitor
    "thumbnail": (160, 100),         # Desktop Background pictures
}


# ----------------------------------------------------------------------------- type
@dataclass(frozen=True)
class Role:
    """A type role: size relative to the system font, weight, and a COLOR key."""
    scale: float = 1.0
    bold: bool = False
    color: str = "text"


TYPE = {
    "body": Role(),                                    # normal text
    "strong": Role(bold=True),                         # bold body text (e.g. option names)
    "value": Role(),                                   # a value next to a label
    "secondary": Role(color="secondary"),              # descriptions, help text
    "caption": Role(color="secondary"),                # column captions, small notes
    "section": Role(bold=True, color="section"),       # section / group heading
    "instruction": Role(12 / 9, color="instruction"),  # main instruction: page/dialog heading
    "subinstruction": Role(11 / 9, color="instruction"),   # a second heading on the same page
    "emphasis": Role(11 / 9),                          # a prominent value (edition, clock)
    "choice": Role(color="instruction"),               # an action you click (AutoPlay "View pictures")
    "link": Role(color="link"),
    "pane_link": Role(color="pane_link"),
    "pane_current": Role(bold=True, color="pane_current"),  # the page you're on
    "pane_heading": Role(color="pane_heading"),
    "task_sep": Role(color="task_sep"),
    "link_title": Role(11 / 9, color="heading"),       # applet / category name links
    "error": Role(color="error"),
    "monitor_number": Role(18 / 9, bold=True, color="monitor_text"),   # number on a monitor tile
    "identify": Role(96 / 9, bold=True, color="identify_text"),        # Identify Monitors overlay
}


def font(role, base=None):
    """QFont for a type role, derived from the application's UI font."""
    from PyQt6.QtWidgets import QApplication
    r = TYPE[role]
    f = QFont(base if base is not None else QApplication.font())
    if r.scale != 1.0:
        f.setPointSizeF(f.pointSizeF() * r.scale)
    f.setBold(r.bold)
    return f


def color(role_or_key):
    """Hex color for a type role or a COLOR key."""
    if role_or_key in TYPE:
        return COLOR[TYPE[role_or_key].color]
    return COLOR[role_or_key]


def system_is_dark(app=None):
    """Whether the desktop's color scheme is dark (KDE sets the application palette from it)."""
    from PyQt6.QtGui import QPalette
    from PyQt6.QtWidgets import QApplication
    app = app or QApplication.instance()
    return app.palette().color(QPalette.ColorRole.Window).lightness() < 128


def _palette(dark):
    """A light or dark QPalette in our colors, for when the chosen scheme isn't the system's."""
    from PyQt6.QtGui import QColor, QPalette
    R, c = QPalette.ColorRole, {**LIGHT, **(DARK if dark else {})}
    pal = QPalette()
    roles = {R.Window: c["command_area"], R.Base: c["page"], R.AlternateBase: c["row_bg"],
             R.Text: c["text"], R.WindowText: c["text"], R.ButtonText: c["text"],
             R.ToolTipBase: c["page"], R.ToolTipText: c["text"], R.PlaceholderText: c["secondary"],
             R.Link: c["link"], R.HighlightedText: "#ffffff", R.BrightText: "#ffffff",
             R.Highlight: "#3a7bd5" if dark else "#3399ff",
             R.Button: "#33373d" if dark else "#efefef",
             R.Light: "#4a4f57" if dark else "#ffffff",
             R.Midlight: "#3a3e44" if dark else "#e3e3e3",
             R.Mid: "#2c3036" if dark else "#a0a0a0",
             R.Dark: "#15171a" if dark else "#a0a0a0",
             R.Shadow: "#000000" if dark else "#696969"}
    for role, value in roles.items():
        pal.setColor(role, QColor(value))
    for role in (R.Text, R.WindowText, R.ButtonText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, QColor("#6b7078" if dark else "#a0a0a0"))
    return pal


def _match_icon_theme(dark):
    """Breeze <-> Breeze Dark with a forced scheme, so monochrome icons stay visible. (When
    following the system, Plasma already recolors its icons for the scheme.)"""
    import os
    from PyQt6.QtGui import QIcon
    pairs = {"breeze": "breeze-dark", "breeze-dark": "breeze"}
    name = QIcon.themeName()
    want = pairs.get(name)
    if want and (want == "breeze-dark") == dark and any(
            os.path.isfile(os.path.join(d, want, "index.theme")) for d in QIcon.themeSearchPaths()):
        QIcon.setThemeName(want)


def apply_scheme(mode=None, app=None):
    """Choose the light or dark palette and fill COLOR with it; returns True if dark.

    mode: "auto" (follow the system), "light" or "dark". None: $VICTORIOS_CONTROL_THEME,
    else the "theme" setting (~/.config/victorios-control/ControlPanel.conf), else
    "auto". A choice that differs from the system's also sets the application palette, so
    Qt's own widgets (check boxes, lists, fields) agree with the pages."""
    import os
    from PyQt6.QtCore import QSettings
    from PyQt6.QtGui import QPalette
    from PyQt6.QtWidgets import QApplication
    app = app or QApplication.instance()
    if mode is None:
        mode = os.environ.get("VICTORIOS_CONTROL_THEME") or \
            QSettings("victorios-control", "ControlPanel").value("theme", "auto")
    mode = mode if mode in SCHEMES else "auto"
    system_dark = system_is_dark(app)
    dark = system_dark if mode == "auto" else mode == "dark"
    COLOR.clear()
    COLOR.update(LIGHT)
    if dark:
        COLOR.update(DARK)
    if mode == "auto" and dark:
        # the user's own scheme for the page and its text, when it really is light-on-dark
        # (a widget style such as Kvantum can leave dark text in a dark scheme's palette)
        pal = app.palette()
        base, text = pal.color(QPalette.ColorRole.Base), pal.color(QPalette.ColorRole.Text)
        window = pal.color(QPalette.ColorRole.Window)
        if base.lightness() < 128 and text.lightness() >= 128:
            COLOR["page"], COLOR["text"] = base.name(), text.name()
            if window.lightness() < 128:
                COLOR["command_area"] = window.name()
        else:                               # unreadable: our own dark palette, Qt's style
            _use_own_palette(app, True)
    elif dark != system_dark:
        _use_own_palette(app, dark)
    _scheme.update(mode=mode, dark=dark)
    return dark


def _use_own_palette(app, dark):
    """Our light or dark palette for Qt's widgets. Kvantum (VictoriOS's widget style) paints
    with its theme's own colors and ignores the application palette, so this also switches
    to Qt's own style."""
    style = app.style()
    if style is not None and style.objectName().lower() == "kvantum":
        app.setStyle("Fusion")
    app.setPalette(_palette(dark))
    _match_icon_theme(dark)


def is_dark():
    return _scheme["dark"]


def follows_system():
    return _scheme["mode"] == "auto"


def margins(layout, kind):
    """Set a layout's contents margins from MARGIN[kind]; returns the layout."""
    layout.setContentsMargins(*MARGIN[kind])
    return layout


def stylesheet():
    """Application-level stylesheet for the Control Panel window."""
    c = COLOR
    return f"""
#navbar {{
    /* the same light glass-like band as Dolphin's address row (Kvantum toolbar) */
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {c['navbar_g0']}, stop:0.04 {c['navbar_g1']},
                                stop:1 {c['navbar_g2']});
    border-bottom: 1px solid {c['navbar_edge']};
}}
#content, #page, #classic {{ background: {c['page']}; }}
QToolButton#addressdrop {{ border: none; background: transparent; }}
QToolButton#addressdrop::menu-indicator {{ image: none; }}
#address {{ background: {c['page']}; border: 1px solid {c['field_border']}; border-radius: 2px; }}
QToolButton#crumb {{ padding: 1px 2px; color: {c['text']}; }}
QListWidget#classiclist {{ background: {c['page']}; padding: 2px 4px; }}
QListWidget#classiclist::item {{ color: {c['text']}; }}
QListWidget#iconlist {{ background: {c['page']}; border: none; outline: none; }}
QListWidget#iconlist::item {{ color: {c['text']}; border: 1px solid transparent; border-radius: 3px; padding: 2px; }}
QListWidget#iconlist::item:hover, QListWidget#iconlist::item:selected {{
    background: {c['item_hover']}; border: 1px solid {c['item_hover_border']}; color: {c['text']}; }}
QToolButton#viewby {{ border: none; background: transparent; color: {c['link']}; padding: 0 2px; }}
QToolButton#viewby:hover {{ color: {c['link_hover']}; text-decoration: underline; }}
QToolButton#viewby::menu-indicator {{ image: none; }}
QToolButton#crumbarrow {{ border: none; background: transparent; color: {c['crumb_sep']}; padding: 0 2px; }}
QToolButton#crumbarrow:hover {{ background: {c['item_hover']}; }}
QToolButton#crumbarrow::menu-indicator {{ image: none; }}
"""
