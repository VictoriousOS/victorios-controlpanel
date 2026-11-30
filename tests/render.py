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

# ---- native applets
for aid in sorted(cp.applets.REGISTRY):
    if not cp.applets.available(aid):
        print("skip", aid, "(its backend isn't installed here)")
        continue
    def show(aid=aid):
        dlg = cp.applets.open_applet(aid, None)
        app.processEvents()
        dlg.grab().save(os.path.join(OUT, f"applet-{aid}.png"))
        dlg.close()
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

if failures:
    print("\nFAILURES:\n  " + "\n  ".join(failures))
    sys.exit(1)
print("\nALL OK")
