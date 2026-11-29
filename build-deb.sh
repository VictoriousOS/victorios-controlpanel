#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Build dist/victorios-controlpanel_<version>_all.deb with install.sh and dpkg-deb.
#   sh build-deb.sh
#   docker run --rm -v "$PWD:/src" -w /src ubuntu:26.04 sh build-deb.sh
set -eu
cd "$(dirname "$0")"
VERSION=${VICTORIOS_VERSION:-$(cat VERSION)}
case "$VERSION" in
    [0-9]*) ;;
    *) echo "Invalid version '$VERSION' (must start with a digit)" >&2; exit 1 ;;
esac
PKG=victorios-controlpanel
STAGE=$PWD/build/${PKG}_${VERSION}_all
rm -rf "$STAGE"
mkdir -p dist

DESTDIR=$STAGE PREFIX=/usr sh install.sh >/dev/null
install -D -m 0644 README.md "$STAGE/usr/share/doc/$PKG/README.md"
install -D -m 0644 debian/copyright "$STAGE/usr/share/doc/$PKG/copyright"

# Normalise line endings in case the tree was checked out on Windows (text files only).
find "$STAGE" -type f \( -name '*.py' -o -name '*.desktop' -o -name '*.md' \) -exec sed -i 's/\r$//' {} +
for x in "$STAGE"/usr/bin/* "$STAGE"/usr/lib/victorios-control/helpers/* "$STAGE"/usr/lib/victorios-control/router/*; do
    sed -i 's/\r$//' "$x"
done

install -d "$STAGE/DEBIAN"
SIZE=$(du -sk "$STAGE" | cut -f1)
sed -e "s/@VERSION@/$VERSION/" -e "s/@SIZE@/$SIZE/" debian/control > "$STAGE/DEBIAN/control"
install -m 0644 debian/conffiles "$STAGE/DEBIAN/conffiles"

dpkg-deb --root-owner-group -Zxz --build "$STAGE" "dist/${PKG}_${VERSION}_all.deb"
echo "Built dist/${PKG}_${VERSION}_all.deb"
