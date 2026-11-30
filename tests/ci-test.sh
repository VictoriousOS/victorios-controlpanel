#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Build the package, install it in a clean Ubuntu 26.04 container and render every page and
# native applet offscreen (screenshots in shots/):
#   docker run --rm -v "$PWD:/src" -w /src ubuntu:26.04 sh tests/ci-test.sh
set -eu
export DEBIAN_FRONTEND=noninteractive
step() { printf '\n== %s\n' "$*"; }
fail() { echo "FAIL: $*" >&2; exit 1; }

step "build"
apt-get update -qq >/dev/null
apt-get install -y -qq dpkg-dev python3 >/dev/null
sh build-deb.sh
DEB=$(ls dist/victorios-controlpanel_*_all.deb | tail -1)

step "install"
# Recommends left out on purpose: the Control Panel must start with only its Depends, and
# hide whatever isn't installed. breeze icons and fonts are only for readable screenshots.
apt-get install -y -qq --no-install-recommends "./$DEB" breeze-icon-theme qt6-svg-plugins fonts-noto-core \
    desktop-file-utils >/tmp/apt.log 2>&1 || { tail -40 /tmp/apt.log; fail "apt install"; }
[ -x /usr/bin/victorios-control ] || fail "launcher missing"
desktop-file-validate /usr/share/applications/victorios-control.desktop || fail "desktop file"
desktop-file-validate /etc/xdg/autostart/victorios-autoplay.desktop || fail "autoplay desktop file"
[ "$(stat -c %a /usr/lib/victorios-control/helpers/set-computer-name)" = 755 ] || fail "helper mode"
victorios-control --help | grep -q "Usage" || fail "--help"

step "render (only the package's dependencies)"
rm -rf shots
QT_QPA_PLATFORM=offscreen python3 -I tests/render.py /usr/lib/victorios-control shots/bare

step "render (as on Kubuntu 26.04: every KDE settings module it ships)"
# A stand-in kcmshell6 whose --list prints the modules of a full Kubuntu install, so every
# kcm: link resolves as it would there (the modules themselves are never opened here).
fake=$(mktemp -d)
{
    echo '#!/bin/sh'
    echo '[ "${1:-}" = --list ] || exit 1'
    echo 'echo "The following modules are available:"'
    grep -v '^#' tests/kcms-ubuntu-26.04.txt | awk '{ printf "echo \"%s - %s\"\n", $1, $2 }'
} > "$fake/kcmshell6"
chmod +x "$fake/kcmshell6"
PATH="$fake:$PATH" QT_QPA_PLATFORM=offscreen python3 -I tests/render.py /usr/lib/victorios-control shots/kubuntu

step "render (dark mode)"
PATH="$fake:$PATH" VICTORIOS_CONTROL_THEME=dark QT_QPA_PLATFORM=offscreen \
    python3 -I tests/render.py /usr/lib/victorios-control shots/kubuntu-dark

step "remove"
apt-get remove -y -qq victorios-controlpanel >/dev/null
[ ! -e /usr/bin/victorios-control ] || fail "launcher left behind"
printf '\nALL OK\n'
