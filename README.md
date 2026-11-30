# VictoriOS Control Panel

A Windows 7 style Control Panel for KDE Plasma, made for [VictoriOS](../victorios) and working on any Plasma 6 desktop.

It has Windows 7's **View by: Category / Large icons / Small icons**, the eight categories with their task links, category pages with the navigation pane, instant search, and breadcrumbs with Back/Forward, where each ▸ lists what is below it. It also has Windows-style settings dialogs with OK / Cancel / Apply. These dialogs change the real KDE and system settings, so KDE's own System Settings always agrees with them.

![Control Panel, Category view](docs/screenshots/home.png)

| Hardware and Sound | Small icons | Dark mode |
|---|---|---|
| ![Hardware and Sound](docs/screenshots/hardware.png) | ![Small icons](docs/screenshots/icons.png) | ![Dark mode](docs/screenshots/home-dark.png) |

## Based on Vista Control Panel

This is a fork of **[Vista Control Panel](https://github.com/ChivanCOM/vista-control-panel)** by ChivanCOM, which contributed the native dialogs, the catalog design and most of the code. It is GPL-3.0-or-later, like the original. Fixes that aren't specific to VictoriOS should go back upstream; the original is the `upstream` remote.

What this fork changes:
- It reorganizes the Control Panel as Windows 7's, in place of Vista's.
- It adds the VictoriOS tools:
  - **User Account Control** opens the VictoriOS UAC settings.
  - **Taskbar and Start Menu** opens the VictoriOS Start Menu settings.
  - **Programs and Features** hands *Change or repair a program* to VictoriOS Setup.
- It is packaged as a `.deb`.

See [CHANGELOG.md](CHANGELOG.md).

## What's in it

- **Categories:**
  - System and Security
  - Network and Internet
  - Hardware and Sound
  - Programs
  - User Accounts and Family Safety
  - Appearance and Personalization
  - Clock, Language, and Region
  - Ease of Access
- **Pages:**
  - System
  - Devices and Printers
  - Personalization
  - Administrative Tools
  - Backup and Restore
  - File Sharing
- **Native dialogs:**
  - AutoPlay
  - Date and Time
  - Default Programs
  - Desktop Background
  - Desktop Icon Settings
  - Display
  - Folder Options
  - Keyboard
  - Mouse
  - Network and Sharing Center
  - Notification Area Icons
  - Power Options
  - Programs and Features
  - Region and Language
  - Screen Saver
  - Sound
  - System Properties
  - User Accounts
  - Window Color and Appearance
- **Everything else** opens the matching KDE settings module in its own window. Items whose module or program isn't installed are hidden.
- **Dark mode** follows the system: pick a dark color scheme (e.g. Breeze Dark) and the Control Panel turns dark, even while it is open. Windows 7 had no dark mode, so this is the same design in the colors Windows 10 and 11 use for dark apps. To force one, set `theme=light` or `theme=dark` under `[General]` in `~/.config/victorios-control/ControlPanel.conf`, or set `VICTORIOS_CONTROL_THEME`.
- **AutoPlay** asks what to do when you plug in a USB stick, camera or disc. It is off until you turn it on.
- **Extensions:** Python modules in `/etc/victorios-control/extensions/` or `~/.local/share/victorios-control/extensions/` can add pages, items and dialogs. See [`src/extensions/README.md`](src/extensions/README.md).

## Install

Install `victorios-controlpanel_<version>_all.deb`. It is built by `build-deb.sh` and preinstalled on VictoriOS. Then open **Control Panel** from the menu, or run:

```text
victorios-control [page]              home | large | small | sysinfo | devices | <category>, e.g. hardware
victorios-control --applet <id>[#tab] one dialog, e.g. --applet mouse or --applet power#buttons
```

The category ids are `system`, `network`, `hardware`, `programs`, `users`, `appearance`, `clock` and `access`.

To try it from a checkout without installing: `python3 src/controlpanel.py`.

Requirements:
- **Needed:** Python 3.10+, PyQt6, KDE Plasma 6 (`kcmshell6`, `kreadconfig6`/`kwriteconfig6`) and systemd.
- **Optional:** `nmcli`, `pactl`, `powerprofilesctl`, `pkexec` and AccountsService, depending on the page. The package's Recommends list them.

## Building and testing

```sh
sh build-deb.sh                                               # dist/victorios-controlpanel_<v>_all.deb
docker run --rm -v "$PWD:/src" -w /src ubuntu:26.04 sh tests/ci-test.sh
```

`tests/ci-test.sh` builds and installs the package in a clean Ubuntu 26.04 container and checks the catalog. It then opens every page and every native dialog offscreen and saves screenshots twice:
- `shots/bare/`, with only the package's dependencies
- `shots/kubuntu/`, as on a full Kubuntu 26.04 install. A stand-in `kcmshell6` reports every KDE settings module that Kubuntu ships, from `tests/kcms-ubuntu-26.04.txt`. This run also checks that an open window turns dark when the system scheme does.
- `shots/kubuntu-dark/`, the same in dark mode.

## Status

- The package installs and every page and native dialog opens in Ubuntu 26.04 containers.
- **It hasn't yet been used in a real Plasma session**, so none of the dialogs have actually changed settings yet. Try it in a VM first.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).

Windows is a trademark of Microsoft Corporation. This project is not affiliated with or endorsed by Microsoft.
