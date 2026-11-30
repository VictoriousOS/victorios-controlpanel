#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""VictoriOS Control Panel — a Windows 7 style Control Panel for KDE Plasma.

Windows 7's "View by: Category / Large icons / Small icons", category pages with a
navigation pane and task links, instant search, breadcrumbs with Back/Forward (each arrow
lists what is below it), and a native "System" page. Every link opens a native dialog, a
KDE settings module on its own (kcmshell6) or the right program; see catalog.py.

Usage: victorios-control [page]
       victorios-control --applet <id>[#tab]
       victorios-control --kcm <kde module> [--args ...]   (used by the systemsettings router)
       page   = home | large | small | sysinfo | devices | admintools | backup | sharing
                | <category id>: system network hardware programs users appearance clock access
       applet = an ID from applets/, e.g. windowcolor | power | mouse | display
"""
import os
import platform
import shlex
import shutil
import socket
import subprocess
import sys

from PyQt6.QtCore import QEvent, QSettings, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QKeySequence, QPalette, QShortcut
from PyQt6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel, QMenu,
                             QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
                             QScrollArea, QSizePolicy, QToolButton, QVBoxLayout, QWidget)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C  # noqa: E402

APP_NAME = "Control Panel"
import style  # noqa: E402
from style import ICON, SIZE, SPACE  # noqa: E402
import distro
RECENT_MAX = 6
VIEWS = {"category": "Category", "large": "Large icons", "small": "Small icons"}
ALL_ITEMS = "All Control Panel Items"
HOME_TITLE = "Adjust your computer’s settings"


# ----------------------------------------------------------------------------- environment
class Env:
    """Resolves catalog actions to commands, hiding what isn't installed."""

    def __init__(self):
        self.x11 = os.environ.get("XDG_SESSION_TYPE") == "x11"
        try:
            out = subprocess.run(["kcmshell6", "--list"], capture_output=True, text=True,
                                 timeout=15).stdout
        except (OSError, subprocess.SubprocessError):
            out = ""                # no kcmshell6 (not KDE): every kcm: action is hidden
        # "--list" prints a header line, then "<module>  - <description>" per line
        self.kcms = set()
        for line in out.splitlines():
            line = line.strip()
            if line and not line.startswith("The following"):
                self.kcms.add(line.split()[0])
        self._cache = {}

    def resolve(self, action):
        """-> ("run", argv) | ("page", id) | ("native", (id, tab)) | None.
        "a|b" tries a, then b."""
        if action in self._cache:
            return self._cache[action]
        if "|" in action:
            res = None
            for alt in action.split("|"):
                res = self.resolve(alt)
                if res:
                    break
            self._cache[action] = res
            return res
        kind, _, arg = action.partition(":")
        res = None
        if kind == "native":
            aid, _, tab = arg.partition("#")
            if applets.available(aid):
                res = ("native", (aid, tab or None))
        elif kind == "kcm":
            name = arg
            if self.x11 and name + "_x11" in self.kcms:
                name += "_x11"
            if name in self.kcms:
                res = ("run", ["kcmshell6", name])
        elif kind == "settings":
            if arg in self.kcms:
                res = ("run", ["systemsettings", arg])
        elif kind == "app":
            try:
                argv = shlex.split(arg)
            except ValueError:      # unbalanced quotes (e.g. in an extension's entry)
                argv = []
            if argv and shutil.which(argv[0]):
                res = ("run", argv)
        elif kind == "page":
            res = ("page", arg)
        self._cache[action] = res
        return res

    def available(self, action):
        return self.resolve(action) is not None


# Shared Vista widgets
from ui import (Link, TaskPane, clear_layout, form_grid, gap, hbox, hrule, icon_label, section,  # noqa: E402
                task_row, text_label, vbox)
import applets  # noqa: E402

C.merge_extensions(applets.EXTENSIONS)


# ----------------------------------------------------------------------------- main window
class Page(QWidget):
    """A content page for the scroll area. Its minimum height is measured at the width it
    actually has: Qt would otherwise measure the wrapped text at the narrowest width and
    show a scroll bar on pages that fit."""

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        return QSize(hint.width(), 0)


class ControlPanel(QMainWindow):
    """The Control Panel window. Pages are ids ("home", "classic", "sysinfo", a category
    or PAGES id, "search:<text>"), rebuilt on every visit and kept in a Back/Forward history."""

    def __init__(self, start_page="home"):
        super().__init__()
        self.env = Env()
        self.settings = QSettings(distro.APP_ID, "ControlPanel")
        self.cats = {c.id: c for c in C.CATEGORIES}
        self.applets = [a for a in C.APPLETS if self.env.available(a.action)]
        self.history, self.pos = [], -1
        self.view = self.settings.value("view", "category")
        if self.view not in VIEWS:
            self.view = "category"

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon.fromTheme("preferences-system"))
        self.resize(*SIZE["control_panel"])

        root = QWidget()
        root.setObjectName("root")
        v = vbox(root, "none")
        v.setSpacing(0)
        v.addWidget(self._build_navbar())
        body = hbox(margin="none")
        body.setSpacing(0)
        self.taskpane = TaskPane()
        body.addWidget(self.taskpane)
        self.scroll = QScrollArea()
        self.scroll.setObjectName("content")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body.addWidget(self.scroll, 1)
        v.addLayout(body, 1)
        self.setCentralWidget(root)
        self.setStyleSheet(style.stylesheet())
        self.ensurePolished()
        self._size_navbar()
        self._scheme_key = self._system_scheme_key()
        self._scheme_timer = QTimer(self, singleShot=True, interval=100)
        self._scheme_timer.timeout.connect(self._follow_system_scheme)

        self._search_timer = QTimer(self, singleShot=True, interval=200)
        self._search_timer.timeout.connect(self._run_search)
        for seq, fn in ((QKeySequence.StandardKey.Back, self.back),
                        (QKeySequence.StandardKey.Forward, self.forward),
                        (QKeySequence.StandardKey.Find, self.search.setFocus),
                        ("F3", self.search.setFocus),
                        ("Alt+Up", lambda: self.navigate("home")),
                        ("F5", self.refresh)):
            QShortcut(QKeySequence(seq), self, activated=fn)
        QShortcut(QKeySequence("Esc"), self.search, activated=lambda: self.search.clear())

        self.navigate(start_page if self._page_exists(start_page) else "home")

    # ------------------------------------------------------------------ chrome
    def _build_navbar(self):
        bar = QFrame()
        bar.setObjectName("navbar")
        h = hbox(bar, "navbar", "link_gap")
        self.btn_back = QToolButton(icon=QIcon.fromTheme("go-previous"), autoRaise=True,
                                    toolTip="Back (Alt+Left)")
        self.btn_fwd = QToolButton(icon=QIcon.fromTheme("go-next"), autoRaise=True,
                                   toolTip="Forward (Alt+Right)")
        for b in (self.btn_back, self.btn_fwd):
            b.setIconSize(QSize(ICON["toolbar"], ICON["toolbar"]))
        self.btn_back.clicked.connect(self.back)
        self.btn_fwd.clicked.connect(self.forward)
        h.addWidget(self.btn_back)
        h.addWidget(self.btn_fwd)

        self.address = QFrame()
        self.address.setObjectName("address")
        outer = hbox(self.address, "address")
        outer.setSpacing(0)
        self.address_layout = hbox(margin="none")
        self.address_layout.setSpacing(0)
        outer.addLayout(self.address_layout, 1)
        # Vista: a drop-down arrow at the right end of the address bar lists recent places
        self.btn_recent = QToolButton(autoRaise=True, toolTip="Recent pages")
        self.btn_recent.setObjectName("addressdrop")
        self.btn_recent.setArrowType(Qt.ArrowType.DownArrow)
        self.btn_recent.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.btn_recent.setMenu(QMenu(self.btn_recent))
        self.btn_recent.menu().aboutToShow.connect(self._fill_recent_menu)
        outer.addWidget(self.btn_recent)
        h.addWidget(self.address, 1)
        self.btn_refresh = QToolButton(icon=QIcon.fromTheme("view-refresh"), autoRaise=True, toolTip="Refresh (F5)")
        self.btn_refresh.clicked.connect(self.refresh)
        h.addWidget(self.btn_refresh)

        self.search = QLineEdit()
        self.search.setObjectName("search")
        self.search.setPlaceholderText("Search Control Panel")
        self.search.setClearButtonEnabled(True)
        # Vista: the magnifier sits at the right end of the search box
        self.search.addAction(QIcon.fromTheme("system-search"), QLineEdit.ActionPosition.TrailingPosition)
        self.search.setFixedWidth(SIZE["search_width"])
        self.search.textChanged.connect(lambda _: self._search_timer.start())
        # Vista's grey italic "Search"; what you type is upright
        def italic_when_empty(text):
            f = self.search.font()
            f.setItalic(not text)
            self.search.setFont(f)
        self.search.textChanged.connect(italic_when_empty)
        italic_when_empty("")
        h.addWidget(self.search)
        return bar

    def _fill_recent_menu(self):
        menu = self.btn_recent.menu()
        menu.clear()
        seen = []
        for page in reversed(self.history):
            if page in seen or page.startswith("search:"):
                continue
            seen.append(page)
            title = {"home": APP_NAME, "sysinfo": "System"}.get(page)
            if not title:
                title = self.cats[page].name if page in self.cats else C.PAGES.get(page, (page,))[0]
            menu.addAction(title, lambda p=page: self.navigate(p))
            if len(seen) == 8:
                break

    def _size_navbar(self):
        """Address bar and search box share one height, measured after styling: the
        field's own size hint, never less than the text line plus breathing room."""
        fm = self.search.fontMetrics()
        self._bar_height = max(self.search.sizeHint().height(), fm.height() + 2 * SPACE["link_gap"] + 4)
        self.search.setFixedHeight(self._bar_height)
        self.address.setFixedHeight(self._bar_height)
        self.btn_recent.setFixedSize(self._bar_height - 4, self._bar_height - 4)

    def _set_breadcrumbs(self, crumbs):
        """Windows 7's breadcrumb: icon, then "Name ▸" for every level. Each ▸ opens a
        menu of what is below the name before it (the categories below "Control Panel", a
        category's items below the category), as in Explorer."""
        clear_layout(self.address_layout)
        icon = icon_label("preferences-system", "small")
        icon.setContentsMargins(SPACE["link_gap"], 0, 0, 0)
        self.address_layout.addWidget(icon)

        def arrow(page):
            entries = self._crumb_children(page)
            if not entries:
                lab = QLabel("▸")
                lab.setContentsMargins(SPACE["link_gap"] + 1, 0, 1, 0)
                lab.setStyleSheet(f"color: {style.color('crumb_sep')}; background: transparent;")
                self.address_layout.addWidget(lab)
                return
            b = QToolButton(text="▸", autoRaise=True)
            b.setObjectName("crumbarrow")
            b.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            b.setMaximumHeight(self._bar_height - 2)
            menu = QMenu(b)
            for title, icon_name, fn in entries:
                menu.addAction(QIcon.fromTheme(icon_name, QIcon.fromTheme("preferences-other")), title, fn)
            b.setMenu(menu)
            self.address_layout.addWidget(b)

        arrow(None)
        for i, (title, page) in enumerate(crumbs):
            b = QToolButton(text=title, autoRaise=True)
            b.setObjectName("crumb")
            b.setMaximumHeight(self._bar_height - 2)
            if page and i < len(crumbs) - 1:
                b.clicked.connect(lambda _=False, p=page: self.navigate(p))
            self.address_layout.addWidget(b)
            arrow(page or self._current_page())
        self.address_layout.addStretch(1)

    def _current_page(self):
        return self.history[self.pos] if self.pos >= 0 else "home"

    def _crumb_children(self, page):
        """[(title, icon, callback)] listed under a breadcrumb arrow."""
        if page is None:
            return [(APP_NAME, "preferences-system", lambda: self.navigate("category"))]
        if page in ("home", "category"):
            out = [(ALL_ITEMS, "preferences-system", lambda: self.navigate("large"))]
            for c in self._home_categories():
                out.append((c.name, c.icon, lambda c=c: self.navigate(c.id)))
            return out
        if page in self.cats:
            return [(a.name, a.icon, lambda a=a: self.run(a.action, a.name))
                    for a in self._category_applets(page)]
        return []

    def _clear_taskpane(self):
        self.taskpane.clear()

    def _pane_link(self, text, page=None, action=None, current=False, label=None):
        link = Link(text, "pane_current" if current else "pane_link")
        if page:
            link.clicked.connect(lambda: self.navigate(page))
        elif action:
            link.clicked.connect(lambda: self.run(action, label or text))
        return self.taskpane.add_link(link, current)

    def _pane_heading(self, text):
        self.taskpane.add_heading(text)

    def _fill_taskpane(self, page):
        """Windows 7: no pane on the home page (any view) or search results; elsewhere
        "Control Panel Home", the categories (the current one in bold) or the page's tasks,
        and "See also" at the bottom."""
        show = page != "home" and not page.startswith("search:")
        self.taskpane.setVisible(show)
        self._clear_taskpane()
        if not show:
            return
        self._pane_link("Control Panel Home", page="category")
        if page == "sysinfo":
            for t in (C.Task("Device Manager", "app:kinfocenter"),
                      C.Task("Remote settings", "kcm:kcm_krdpserver"),
                      C.Task("System protection", "native:sysprops#protection|app:timeshift-launcher"),
                      C.Task("Advanced system settings", "native:sysprops#advanced|app:systemsettings")):
                if self.env.available(t.action):
                    self._pane_link(t.label, action=t.action)
        elif page == "personalize":
            for t in (C.Task("Change desktop icons", "native:desktopicons"),
                      C.Task("Change mouse pointers", "native:mouse#pointers|kcm:kcm_cursortheme"),
                      C.Task("Change your account picture", "native:useraccounts#picture|kcm:kcm_users")):
                if self.env.available(t.action):
                    self._pane_link(t.label, action=t.action)
        else:
            if page in self.cats:
                current = self.cats[page].parent or page
            else:
                current = self._parent_of(page)
            for c in self._home_categories():
                self._pane_link(c.name, page=c.id, current=(c.id == current))
        self.taskpane.add_stretch()
        see_also = {
            "sysinfo": [C.Task(f"{distro.NAME} Update", C.UPDATE),
                        C.Task("Performance Information and Tools", "app:plasma-systemmonitor")],
            "personalize": [C.Task("Display", "native:display|kcm:kcm_kscreen"),
                            C.Task("Taskbar and Start Menu", C.START_MENU_SETTINGS + "|kcm:kcm_workspace"),
                            C.Task("Ease of Access Center", "kcm:kcm_access")],
            "system": [C.Task("All KDE Settings", "app:systemsettings")],
        }.get(page, [])
        shown = [t for t in see_also if self.env.available(t.action)]
        if shown:
            self._pane_heading("See also")
            for t in shown:
                self._pane_link(t.label, action=t.action)

    def _parent_of(self, page):
        """The category a task page (devices, backup, sharing ...) is reached from."""
        return next((a.category for a in C.APPLETS if a.action == f"page:{page}"), None)

    # ------------------------------------------------------------------ navigation
    def _page_exists(self, page):
        return (page in ("home", "sysinfo", "classic", "all") or page in VIEWS
                or page in self.cats or page in C.PAGES or page.startswith("search:"))

    def set_view(self, view):
        """View by: "category", "large" or "small" (remembered, as in Windows 7)."""
        self.view = view
        self.settings.setValue("view", view)

    def navigate(self, page, push=True):
        """Show a page; push=False moves within the history (Back/Forward). "category",
        "large" and "small" switch the home page's view ("classic" and "all", the upstream
        names, mean the icons view)."""
        if page in ("classic", "all"):
            page = "large" if self.view == "category" else self.view
        if page in VIEWS:
            self.set_view(page)
            page = "home"
        if not self._page_exists(page):
            return
        if push:
            if page.startswith("search:") and self.pos >= 0 and self.history[self.pos].startswith("search:"):
                self.history[self.pos] = page          # typing refines the same search
            else:
                del self.history[self.pos + 1:]
                self.history.append(page)
                self.pos = len(self.history) - 1
        if not page.startswith("search:") and self.search.text():
            self.search.clear()
            self._search_timer.stop()          # clearing the box must not start a new search
        self._render(page)
        self.btn_back.setEnabled(self.pos > 0)
        self.btn_fwd.setEnabled(self.pos < len(self.history) - 1)

    def back(self):
        if self.pos > 0:
            self.pos -= 1
            self.navigate(self.history[self.pos], push=False)

    def forward(self):
        if self.pos < len(self.history) - 1:
            self.pos += 1
            self.navigate(self.history[self.pos], push=False)

    # ---- dark mode: follow the system color scheme while open
    @staticmethod
    def _system_scheme_key():
        pal = QApplication.palette()
        return tuple(pal.color(r).name() for r in (QPalette.ColorRole.Window, QPalette.ColorRole.Base,
                                                   QPalette.ColorRole.Text))

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange)                 and style.follows_system():
            self._scheme_timer.start()          # one rebuild for a burst of change events

    def _follow_system_scheme(self):
        key = self._system_scheme_key()
        if key == self._scheme_key:
            return
        self._scheme_key = key
        style.apply_scheme("auto")
        self.setStyleSheet(style.stylesheet())
        self.taskpane.update()
        if self.history:
            self._render(self.history[self.pos])

    def refresh(self):
        self.env = Env()
        self.applets = [a for a in C.APPLETS if self.env.available(a.action)]
        if self.history:
            self._render(self.history[self.pos])

    def _run_search(self):
        """Debounced search: results replace each other; an emptied box leaves the results."""
        q = self.search.text().strip()
        if q:
            self.navigate("search:" + q)
        elif self.pos >= 0 and self.history[self.pos].startswith("search:"):
            self.back() if self.pos > 0 else self.navigate("home")

    # ------------------------------------------------------------------ actions
    def run(self, action, label):
        """Open a catalog action; `label` is what Recent Tasks shows for it."""
        res = self.env.resolve(action)
        if not res:
            return
        kind, arg = res
        if kind == "page":
            self.navigate(arg)
            return
        if kind == "native":
            dlg = applets.open_applet(*arg)
            # keep open dialogs referenced (they are top-level windows without a parent)
            self._dialogs = [d for d in getattr(self, "_dialogs", []) if d.isVisible()] + [dlg]
            self._add_recent(label, action)
            return
        from PyQt6.QtCore import QProcess
        QProcess.startDetached(arg[0], arg[1:])
        self._add_recent(label, action)

    def _recent(self):
        """Recent Tasks as [(label, action)], stored as "label<TAB>action" strings."""
        raw = self.settings.value("recent", [], type=list) or []
        out = []
        for entry in raw:
            if isinstance(entry, str) and "\t" in entry:
                out.append(tuple(entry.split("\t", 1)))
        return out

    def _add_recent(self, label, action):
        if action.startswith("page:"):
            return
        items = [r for r in self._recent() if r[1] != action]
        items.insert(0, (label, action))
        self.settings.setValue("recent", [f"{l}\t{a}" for l, a in items[:RECENT_MAX]])

    # ------------------------------------------------------------------ pages
    def _category_applets(self, cat_id):
        return [a for a in self.applets if a.category == cat_id]

    def _render(self, page):
        if page == "home" and self.view == "category":
            title, crumbs, w = APP_NAME, [(APP_NAME, None)], self._page_home()
        elif page == "home":
            title, crumbs, w = ALL_ITEMS, [(APP_NAME, "home"), (ALL_ITEMS, None)], self._page_icons()
        elif page == "sysinfo":
            title = "System"
            crumbs = [(APP_NAME, "home"), (self.cats["system"].name, "system"), ("System", None)]
            w = self._page_system()
        elif page.startswith("search:"):
            q = page.split(":", 1)[1]
            title, crumbs, w = f"Search results for “{q}”", [(APP_NAME, "home"), ("Search Results", None)], self._page_search(q)
        elif page in C.PAGES:
            name = C.PAGES[page][0]
            parent = self._parent_of(page)
            crumbs = [(APP_NAME, "home")]
            if parent and parent in self.cats:
                crumbs.append((self.cats[parent].name, parent))
            crumbs.append((name, None))
            title, w = name, self._page_tasks(page)
        else:
            c = self.cats[page]
            crumbs = [(APP_NAME, "home")]
            if c.parent in self.cats:   # Administrative Tools / Personalization live under a category
                crumbs.append((self.cats[c.parent].name, c.parent))
            crumbs.append((c.name, None))
            title, w = c.name, self._page_category(page)
        self.setWindowTitle(title)
        self._set_breadcrumbs(crumbs)
        self._fill_taskpane(page)
        self.scroll.setWidget(w)

    def _page_frame(self):
        w = Page()
        w.setObjectName("page")
        return w, vbox(w, "cp_page", "unrelated")

    def _page_header(self, v, icon, title, subtitle=None):
        """Big icon + main instruction (+ optional explanation), then a rule."""
        h = hbox(spacing="icon_gap")
        h.addWidget(icon_label(icon, "large"), 0, Qt.AlignmentFlag.AlignTop)
        tv = vbox(spacing="related")
        tv.addWidget(text_label(title, "instruction"))
        if subtitle:
            tv.addWidget(text_label(subtitle, "secondary"))
        tv.addStretch(1)
        h.addLayout(tv, 1)
        v.addLayout(h)
        v.addWidget(hrule())

    def _links(self, tasks):
        """Link widgets for the available tasks."""
        out = []
        for t in tasks:
            if not self.env.available(t.action):
                continue
            link = Link(t.label, "link")
            link.clicked.connect(lambda t=t: self.run(t.action, t.label))
            out.append(link)
        return out

    def _task_links(self, tasks, layout):
        links = self._links(tasks)
        for link in links:
            layout.addWidget(link)
        return len(links)

    def _icon_block(self, icon, title_link, body_widgets=(), tasks=(), inline=False):
        """The Control Panel's repeating unit: large icon, green title link, then an
        optional description and blue task links, all top-aligned. inline=True puts the
        task links in one wrapping row with "|" between them (Windows 7 category pages);
        otherwise one per line (the home page)."""
        box = hbox(spacing="icon_gap")
        box.addWidget(icon_label(icon, "large"), 0, Qt.AlignmentFlag.AlignTop)
        col = vbox(spacing="link_gap")
        col.addWidget(title_link)
        for w in body_widgets:
            col.addWidget(w)
        if inline:
            row = task_row(self._links(tasks))
            if row:
                col.addWidget(row)
        else:
            self._task_links(tasks, col)
        col.addStretch(1)
        box.addLayout(col, 1)
        return box

    def _applet_block(self, a, show_desc=False):
        title = Link(a.name, "link_title")
        title.clicked.connect(lambda a=a: self.run(a.action, a.name))
        title.setToolTip(a.description)
        body = []
        if (show_desc or not a.tasks) and a.description:
            body.append(text_label(a.description, "body"))
        return self._icon_block(a.icon, title, body, a.tasks, inline=True)

    def _home_categories(self):
        return [c for c in C.CATEGORIES if not c.hidden and self._category_applets(c.id)]

    def _home_header(self, v):
        """ "Adjust your computer's settings" on the left, "View by: Category ▾" on the right."""
        h = hbox(spacing="related")
        h.addWidget(text_label(HOME_TITLE, "instruction", wrap=False))
        h.addStretch(1)
        h.addWidget(text_label("View by:", "body", wrap=False, selectable=False))
        b = QToolButton(text=VIEWS[self.view] + " ▾")
        b.setObjectName("viewby")
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(b)
        for key, label in VIEWS.items():
            act = menu.addAction(label, lambda k=key: self.navigate(k))
            act.setCheckable(True)
            act.setChecked(key == self.view)
        b.setMenu(menu)
        h.addWidget(b)
        v.addLayout(h)

    def _page_home(self):
        """Category view: Windows 7's eight categories in two columns, each with its first
        task links."""
        w, v = self._page_frame()
        self._home_header(v)
        gap(v, "section")
        grid = form_grid()
        grid.setHorizontalSpacing(SPACE["home_col"])
        grid.setVerticalSpacing(SPACE["home_row"])
        cats = self._home_categories()
        half = (len(cats) + 1) // 2
        for i, c in enumerate(cats):
            title = Link(c.name, "link_title")
            title.clicked.connect(lambda c=c: self.navigate(c.id))
            cell = QWidget()
            cell.setLayout(self._icon_block(c.icon, title, (), c.tasks))
            grid.addWidget(cell, i % half, i // half, Qt.AlignmentFlag.AlignTop)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        v.addLayout(grid)
        v.addStretch(1)
        return w

    def _page_icons(self):
        """Large icons / Small icons: every item once, by name, icon left of its name, in
        rows that fill the window; a single click opens it (Windows 7)."""
        from PyQt6.QtWidgets import QListView
        w = QWidget()
        w.setObjectName("page")
        v = vbox(w, "cp_page", "unrelated")
        self._home_header(v)
        large = self.view == "large"
        size = ICON["medium" if large else "small"]
        lst = QListWidget()
        lst.setObjectName("iconlist")
        lst.setViewMode(QListView.ViewMode.ListMode)
        lst.setFlow(QListView.Flow.LeftToRight)
        lst.setWrapping(True)
        lst.setResizeMode(QListView.ResizeMode.Adjust)
        lst.setMovement(QListView.Movement.Static)
        lst.setUniformItemSizes(True)
        lst.setIconSize(QSize(size, size))
        lst.setGridSize(QSize(*SIZE["icons_large" if large else "icons_small"]))
        lst.setFrameShape(QFrame.Shape.NoFrame)
        lst.setMouseTracking(True)
        lst.setCursor(Qt.CursorShape.PointingHandCursor)
        seen = set()
        for a in sorted(self.applets, key=lambda a: a.name.lower()):
            if a.id in C.ICONS_EXCLUDE or a.name in seen:
                continue
            seen.add(a.name)
            it = QListWidgetItem(QIcon.fromTheme(a.icon, QIcon.fromTheme("preferences-other")), a.name)
            it.setToolTip(a.description or a.name)
            it.setData(Qt.ItemDataRole.UserRole, (a.action, a.name))
            lst.addItem(it)
        lst.itemClicked.connect(lambda it: self.run(*it.data(Qt.ItemDataRole.UserRole)))
        lst.itemActivated.connect(lambda it: self.run(*it.data(Qt.ItemDataRole.UserRole)))
        v.addWidget(lst, 1)
        return w

    def _page_category(self, cat_id):
        # Vista: a category page is just its items; the pane's bullet and the address bar
        # say where you are
        c = self.cats[cat_id]
        w, v = self._page_frame()
        if c.subtitle:      # a hub such as Personalization has Vista's main instruction
            v.addWidget(text_label(c.subtitle, "instruction"))
        for a in self._category_applets(cat_id):
            v.addLayout(self._applet_block(a, show_desc=c.describe))
        v.addStretch(1)
        return w

    def _page_tasks(self, page):
        name, icon, text, tasks = C.PAGES[page]
        w, v = self._page_frame()
        self._page_header(v, icon, name, text)
        col = vbox(spacing="link_gap")
        if not self._task_links(tasks, col):
            col.addWidget(text_label("The tools for this aren\u2019t installed.", "secondary"))
        v.addLayout(col)
        v.addStretch(1)
        return w

    def _page_search(self, q):
        words = q.lower().split()
        w, v = self._page_frame()
        hits = []
        for a in self.applets:
            hay = " ".join([a.name, a.description, a.keywords] + [t.label for t in a.tasks]).lower()
            if all(word in hay for word in words):
                score = (0 if q.lower() in a.name.lower() else 1, a.name.lower())
                hits.append((score, a))
        names = set()
        found = 0
        for _, a in sorted(hits, key=lambda h: h[0]):
            if a.name in names:
                continue
            names.add(a.name)
            v.addLayout(self._applet_block(a, show_desc=True))
            found += 1
        if not found:
            v.addWidget(text_label(f"No results for \u201c{q}\u201d.", "subinstruction"))
            more = Link("Search all settings", "link")
            more.clicked.connect(lambda: self.run("app:systemsettings", "All Settings"))
            v.addWidget(more)
        v.addStretch(1)
        return w

    def _page_system(self):
        w, v = self._page_frame()
        v.setSpacing(SPACE["related"])
        v.addWidget(text_label("View basic information about your computer", "instruction"))
        gap(v)
        info = system_info()

        def rows(pairs):
            g = form_grid(label_column=True)
            for r, (k, val) in enumerate(pairs):
                g.addWidget(text_label(k + ":", "secondary"), r, 0, Qt.AlignmentFlag.AlignTop)
                g.addWidget(text_label(val, "value"), r, 1)
            g.setColumnStretch(1, 1)
            v.addLayout(g)

        top = hbox(spacing="section")
        ed = vbox(spacing="related")
        section(ed, "Edition")
        ed.addWidget(text_label(info["edition"], "emphasis"))
        for line in info["edition_lines"]:
            ed.addWidget(text_label(line, "secondary"))
        ed.addStretch(1)
        top.addLayout(ed, 1)
        top.addWidget(icon_label(info["logo"], "hero"), 0, Qt.AlignmentFlag.AlignTop)
        v.addLayout(top)
        section(v, "System")
        rows([("Processor", info["cpu"]), ("Installed memory (RAM)", info["ram"]),
              ("System type", info["type"]), ("Graphics", info["gpu"])])
        section(v, "Computer name")
        rows([("Computer name", info["host"]), ("Kernel", info["kernel"])])
        if self.env.available("native:sysprops"):
            change = Link("Change settings", "link")
            change.clicked.connect(lambda: self.run("native:sysprops", "System Properties"))
            v.addWidget(change, 0, Qt.AlignmentFlag.AlignRight)
        section(v, "See also")
        links = vbox(spacing="link_gap")
        self._task_links([C.Task("Device Manager", "app:kinfocenter"),
                          C.Task("Performance Information and Tools", "app:plasma-systemmonitor"),
                          C.Task(f"{distro.NAME} Update", "app:plasma-discover --mode Update")], links)
        v.addLayout(links)
        v.addStretch(1)
        return w


# ----------------------------------------------------------------------------- system info
def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _os_release():
    """/etc/os-release as a dict (the System page shows the installed OS, not VCP_OS_NAME)."""
    d = {}
    for line in _read("/etc/os-release").splitlines():
        k, _, val = line.partition("=")
        if k:
            d[k] = val.strip().strip('"')
    return d


def system_logo():
    """The system's logo for the System page: VCP_LOGO (icon name or picture file), the
    os-release LOGO icon, else a computer. Note: the Vista icon theme draws the generic
    "distributor-logo" as a Windows flag; distros that want their own logo set LOGO."""
    want = os.environ.get("VCP_LOGO")
    if want and (os.path.isabs(want) and os.path.exists(want) or not QIcon.fromTheme(want).isNull()):
        return want
    for name in (distro.logo_icon(), "distributor-logo"):
        if not QIcon.fromTheme(name).isNull():
            return name
    return "computer"


def system_info():
    """Everything the System page shows, as display strings."""
    osr = _os_release()
    edition = osr.get("PRETTY_NAME") or osr.get("NAME", "Linux")
    lines = []
    if os.environ.get("VCP_OS_NAME") and os.environ["VCP_OS_NAME"] != osr.get("NAME"):
        # a desktop that brands itself differently from the installed OS (e.g. a themed
        # session on stock Ubuntu): show its name, and what it runs on
        lines.append(f"Based on {edition}")
        edition = os.environ["VCP_OS_NAME"]
    if osr.get("ID") != "ubuntu" and "ubuntu" in osr.get("ID_LIKE", ""):
        base = _read("/etc/upstream-release/lsb-release")
        desc = next((l.split("=", 1)[1].strip('"') for l in base.splitlines()
                     if l.startswith("DISTRIB_DESCRIPTION=")), "")
        if desc:
            lines.append(f"Based on {desc}")
    try:
        plasma = subprocess.run(["plasmashell", "--version"], capture_output=True, text=True,
                                timeout=5).stdout.split()[-1]
        lines.append(f"KDE Plasma {plasma}")
    except (OSError, subprocess.SubprocessError, IndexError):
        pass

    cpuinfo = _read("/proc/cpuinfo")
    model = next((l.split(":", 1)[1].strip() for l in cpuinfo.splitlines()
                  if l.startswith("model name")), platform.processor() or "Unknown")
    cores = sum(1 for l in cpuinfo.splitlines() if l.startswith("processor"))
    cpu = f"{model}  ({cores} threads)" if cores else model

    mem_kb = next((int(l.split()[1]) for l in _read("/proc/meminfo").splitlines()
                   if l.startswith("MemTotal:")), 0)
    ram = f"{mem_kb / 1024 / 1024:.1f} GB usable" if mem_kb else "Unknown"

    bits = "64-bit" if sys.maxsize > 2 ** 32 else "32-bit"
    gpu = "Unknown"
    try:
        out = subprocess.run(["lspci"], capture_output=True, text=True, timeout=5).stdout
        gpus = [l.split(": ", 1)[1] for l in out.splitlines()
                if any(k in l for k in ("VGA compatible", "3D controller", "Display controller"))]
        if gpus:
            gpu = "\n".join(gpus)
    except (OSError, subprocess.SubprocessError):
        pass

    logo = system_logo()
    return {
        "edition": edition, "edition_lines": lines, "logo": logo,
        "cpu": cpu, "ram": ram, "type": f"{bits} Operating System ({platform.machine()})",
        "gpu": gpu, "host": socket.gethostname(), "kernel": f"Linux {platform.release()}",
    }


def ensure_icon_theme():
    """Without a platform theme (e.g. a bare X/Wayland session) Qt has no real icon theme
    (an empty name, or just the "hicolor" base); use the user's KDE icon theme so icons
    still show."""
    # Without a platform theme Qt may also search only its own resources (":/icons"):
    # add the XDG icon folders, as a desktop session would.
    paths = QIcon.themeSearchPaths()
    data_dirs = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    for d in [os.path.join(distro.data_home(), "icons")] + [os.path.join(d, "icons") for d in data_dirs if d]:
        if d not in paths and os.path.isdir(d):
            paths.append(d)
    QIcon.setThemeSearchPaths(paths)
    if QIcon.themeName() in ("", "hicolor"):
        from ui import kread
        QIcon.setThemeName(kread("kdeglobals", "Icons", "Theme", "breeze") or "breeze")
        QIcon.setFallbackThemeName("breeze")


CRASH_LOG = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
                         "victorios-control", "errors.log")


def _keep_running_on_errors():
    """PyQt6 aborts the whole program on an exception in a slot. Instead: log it to
    CRASH_LOG, show it, and carry on. Hard crashes (in Qt or KDE code) go to the log too."""
    import faulthandler
    import traceback
    try:
        os.makedirs(os.path.dirname(CRASH_LOG), exist_ok=True)
        faulthandler.enable(open(CRASH_LOG, "a"))       # kept open for faulthandler
    except OSError:
        pass
    showing = []

    def hook(kind, value, tb):
        text = "".join(traceback.format_exception(kind, value, tb))
        sys.stderr.write(text)
        try:
            with open(CRASH_LOG, "a") as f:
                f.write(text + "\n")
        except OSError:
            pass
        if showing or QApplication.instance() is None:
            return
        from PyQt6.QtWidgets import QMessageBox
        showing.append(1)
        try:
            box = QMessageBox(QMessageBox.Icon.Warning, APP_NAME,
                              f"Something went wrong: {value}\n\nThe details are in {CRASH_LOG}.")
            box.setDetailedText(text)
            box.exec()
        finally:
            showing.clear()
    sys.excepthook = hook


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):      # before QApplication: works without a display
        print(__doc__)
        return 0
    _keep_running_on_errors()
    app = QApplication(sys.argv)
    ensure_icon_theme()
    style.apply_scheme()
    app.setApplicationName(distro.APP_ID)
    app.setApplicationDisplayName(APP_NAME)
    app.setDesktopFileName(distro.APP_ID)
    if len(args) >= 2 and args[0] == "--kcm":
        # from the systemsettings router: "Open settings" in tray popups, widgets, ...
        kcm, rest = args[1], args[2:]
        target = applets.applet_for_kcm(kcm)
        if target is None:
            try:
                os.execvp("kcmshell6", ["kcmshell6", kcm] + rest)      # KDE module, own window
            except OSError as e:
                print(f"Cannot open {kcm}: {e}", file=sys.stderr)
                return 1
        dlg = applets.open_applet(*target)
        dlg.finished.connect(app.quit)
        return app.exec()
    if len(args) >= 2 and args[0] == "--applet":
        aid, _, tab = args[1].partition("#")
        if aid in applets.REGISTRY and applets.available(aid):
            dlg = applets.open_applet(aid, tab or None)
            dlg.finished.connect(app.quit)
            return app.exec()
        args = []          # not available here: fall back to the Control Panel itself
    start = args[0] if args and not args[0].startswith("-") else "home"
    win = ControlPanel(start)
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
