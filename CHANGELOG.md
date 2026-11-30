# Changelog

## 1.1.0 — VictoriOS Control Panel

Forked from Vista Control Panel 1.0.0 and reorganized as Windows 7's Control Panel.

- Windows 7's eight categories (System and Security, Network and Internet, Hardware and
  Sound, Programs, User Accounts and Family Safety, Appearance and Personalization, Clock,
  Language, and Region, Ease of Access); Vista's Security and Additional Options are folded in.
- "View by: Category / Large icons / Small icons" (remembered) replaces Classic View.
- Home page: "Adjust your computer's settings", no task pane. Category pages: Windows 7's
  light navigation pane, task links in one row with "|" between them.
- Breadcrumb arrows open menus of what is below them (categories, a category's items).
- New: Devices and Printers page, User Account Control (VictoriOS UAC), Taskbar and Start
  Menu opens the VictoriOS Start Menu settings, Programs and Features can hand Change/Repair
  to VictoriOS Setup.
- Dark mode: a dark palette that follows the system color scheme, live, while the window is
  open (or forced with `theme=light|dark` in the settings, or `VICTORIOS_CONTROL_THEME`).
  Colors that were hard-coded in widgets and applets are now design tokens in style.py.
- Icons now show in sessions without a platform theme; `--help` works without a display.
- Debian package (build-deb.sh) and an install + offscreen render test (tests/ci-test.sh).

## 1.0.0 — 2026-11-24

First public release, split out of the BOONE distribution.

- Vista Control Panel: Category View with task links, category pages, Classic View, search,
  System page, Personalization hub.
- 19 native settings dialogs: AutoPlay, Desktop Background, Date and Time, Default Programs,
  Desktop Icon Settings, Display Settings, Folder Options, Keyboard, Mouse, Network and
  Sharing Center, Notification Area Icons, Power Options, Programs and Features, Regional
  and Language Options, Screen Saver, Sound, System Properties, User Accounts, Window Color
  and Appearance. Everything else opens the matching KDE settings module.
- Vista AutoPlay agent (opt-in), optional "Open settings" router for KDE.
- Distro-neutral: the system's name and logo come from /etc/os-release.
