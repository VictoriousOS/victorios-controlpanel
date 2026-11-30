# SPDX-License-Identifier: GPL-3.0-or-later
"""Open every Control Panel page and every available native applet offscreen and save a
screenshot of each; exit non-zero if any of them raises, or if the catalog is inconsistent.

  QT_QPA_PLATFORM=offscreen python3 tests/render.py <libdir> <outdir>

VICTORIOS_CONTROL_THEME=dark renders the dark palette. With the default ("auto", follow the
system) it also checks that an open Control Panel turns dark when the system scheme does.
"""
import os
import sys
import traceback

LIBDIR, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, LIBDIR)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.makedirs(OUT, exist_ok=True)

from PyQt6.QtCore import QThread  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

import controlpanel as cp  # noqa: E402
import style  # noqa: E402

app = QApplication(sys.argv)
cp.ensure_icon_theme()
DARK = style.apply_scheme()
print("palette:", "dark" if DARK else "light", "(follows the system)" if style.follows_system() else "")
failures = []


def check(what, fn):
    try:
        fn()
        print("ok  ", what)
    except Exception:
        failures.append(what)
        print("FAIL", what)
        traceback.print_exc()


# ---- catalog consistency
C = cp.C
cat_ids = {c.id for c in C.CATEGORIES}
ids = [a.id for a in C.APPLETS]
dupes = {i for i in ids if ids.count(i) > 1}
if dupes:
    failures.append(f"duplicate applet ids {sorted(dupes)}")
for a in C.APPLETS:
    if a.category not in cat_ids:
        failures.append(f"applet {a.id}: unknown category {a.category}")
    for action in [a.action] + [t.action for t in a.tasks]:
        for alt in action.split("|"):
            kind, _, arg = alt.partition(":")
            if kind not in ("kcm", "settings", "app", "page", "native"):
                failures.append(f"applet {a.id}: bad action {alt!r}")
            if kind == "native" and arg.partition("#")[0] not in cp.applets.REGISTRY:
                failures.append(f"applet {a.id}: no native applet {arg!r}")
for name, tb in cp.applets.ERRORS:
    failures.append(f"applet module {name} failed to import")
    print(tb)

# ---- pages
win = cp.ControlPanel("home")
win.resize(*cp.SIZE["control_panel"])
win.show()
pages = getattr(cp, "TEST_PAGES", None) or (
    ["category", "large", "small", "classic", "sysinfo"] + [c.id for c in C.CATEGORIES] + list(C.PAGES)
    + ["search:mouse", "category"])
for p in pages:
    def show(p=p):
        win.navigate(p)
        app.processEvents()
        win.grab().save(os.path.join(OUT, "page-" + p.replace(":", "_") + ".png"))
    check(f"page {p}", show)

def mean_lightness(pixmap):
    """Average lightness (0-255) of a screenshot, sampled on a grid."""
    img = pixmap.toImage()
    vals = [img.pixelColor(x, y).lightness()
            for x in range(0, img.width(), max(1, img.width() // 40))
            for y in range(0, img.height(), max(1, img.height() // 40))]
    return sum(vals) / len(vals)


# ---- native applets (Qt's own widgets, drawn by the widget style: in dark mode they must
# come out dark, whatever the style; Kvantum, for one, keeps its theme's colors)
for aid in sorted(cp.applets.REGISTRY):
    if not cp.applets.available(aid):
        print("skip", aid, "(its backend isn't installed here)")
        continue
    def show(aid=aid):
        dlg = cp.applets.open_applet(aid, None)
        app.processEvents()
        shot = dlg.grab()
        shot.save(os.path.join(OUT, f"applet-{aid}.png"))
        dlg.close()
        light = mean_lightness(shot)
        assert (light < 128) == style.is_dark(), \
            f"{'dark' if style.is_dark() else 'light'} mode, but the window's mean lightness is {light:.0f}"
    check(f"applet {aid}", show)

# ---- following the system color scheme while open
if style.follows_system() and not DARK:
    def follow():
        win.navigate("home")
        light_page = style.color("page")
        app.setPalette(style._palette(True))          # the desktop switches to a dark scheme
        for _ in range(50):
            app.processEvents()
            if style.is_dark():
                break
            QThread.msleep(20)
        assert style.is_dark(), "the Control Panel didn't follow the system to dark"
        assert style.color("page") != light_page
        app.processEvents()
        win.grab().save(os.path.join(OUT, "page-home-followed-dark.png"))
    check("follows the system scheme", follow)

# ---- readable text: light on dark in dark mode, dark on light otherwise
def readable():
    from PyQt6.QtGui import QPalette
    from PyQt6.QtWidgets import QLabel
    win.navigate("home")
    app.processEvents()
    labels = [w for w in win.findChildren(QLabel) if w.isVisible() and w.text().strip()]
    assert labels, "no labels on the home page"
    for w in labels:
        text = w.palette().color(QPalette.ColorRole.WindowText).lightness()
        assert (text >= 128) == style.is_dark(), \
            f"{'dark' if style.is_dark() else 'light'} mode, text lightness {text}: {w.text()[:40]!r}"
    page = QApplication.palette().color(QPalette.ColorRole.Base).lightness()
    assert (page < 128) == style.is_dark(), f"field background lightness {page}"
check("readable text", readable)

# ---- clicking links with the mouse: a link that moves to another page is deleted while its
# click is still being handled ("wrapped C/C++ object of type Link has been deleted")
def click_links():
    from PyQt6.QtCore import QPoint
    from PyQt6.QtTest import QTest
    import ui
    errors = []
    old = sys.excepthook
    sys.excepthook = lambda *exc: errors.append("".join(traceback.format_exception(*exc)))
    try:
        for i in range(3):
            win.navigate("category")
            app.processEvents()
            # the green category names: each moves to that category's page
            links = [w for w in win.findChildren(ui.Link) if w.isVisible() and w._role == "link_title"]
            assert links, "no category links"
            before = win.history[win.pos]
            QTest.mouseClick(links[i], Qt.MouseButton.LeftButton, pos=QPoint(2, 2))
            for _ in range(50):
                app.processEvents()
                if win.history[win.pos] != before:
                    break
                QThread.msleep(10)
            assert win.history[win.pos] != before, "the click didn't move to the category"
    finally:
        sys.excepthook = old
    assert not errors, errors[0]
from PyQt6.QtCore import Qt  # noqa: E402
check("clicking links", click_links)

if failures:
    print("\nFAILURES:\n  " + "\n  ".join(failures))
    sys.exit(1)
print("\nALL OK")
