#!/bin/bash
# Builds everything from source: dist/ holds the generated files, release/ the installable archive.
# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
#
#   ./build.sh            theme + System Settings page + archive
#   ./build.sh --no-kcm   without compiling the System Settings page and the icon tiles tool
#
# Fedora: sudo dnf install python3-numpy python3-opencv python3-pillow python3-cairocffi python3-cairosvg \
#                          python3-fonttools xcursorgen vorbis-tools gettext cmake gcc-c++ extra-cmake-modules \
#                          kf6-kcmutils-devel kf6-kcoreaddons-devel kf6-kconfig-devel kf6-ki18n-devel
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
VERSION="$(cat VERSION)"; OUT="release/yaprak-$VERSION"
rm -rf dist "${OUT:?}"; mkdir -p dist/share release

echo "== theme"
( cd theme
  python3 gen_css.py; python3 build.py; python3 gen_icons.py; python3 gen_cursors.py; python3 gen_wall.py; python3 gen_lnf.py; python3 gen_kcm.py; python3 gen_gtk.py; python3 gen_editor.py; python3 gen_sound.py )
echo "== widgets"
plasmoids/assemble.sh dist/share/plasma/plasmoids
rm -rf cursors-tmp
mkdir -p dist/share/fonts/yaprak dist/share/yaprak dist/share/applications dist/share/icons/hicolor/scalable/apps
cp theme/fonts/* dist/share/fonts/yaprak/
cp shell/panel.js shell/panel-options.js shell/panel-tidy.js shell/widgets.js dist/share/yaprak/
# the part of the generator that draws your own color on your computer
( cd theme; cp own.py palette.py schemes.py scene.py svg.py gen_deco.py gen_lnf.py gen_editor.py ../dist/share/yaprak/uret/ )
cp tiles/yaprak-tiles.path tiles/yaprak-tiles.service dist/share/yaprak/
printf '%s\n' "$VERSION" > dist/share/yaprak/surum
cp shell/yaprak-ayarlari.desktop dist/share/applications/
cp dist/share/icons/yaprak/preferences/yaprak-ayarlari.svg dist/share/icons/hicolor/scalable/apps/

if [ "${1:-}" != --no-kcm ]; then
    echo "== System Settings page"
    B="$(mktemp -d)"
    cmake -S kcm -B "$B" -DCMAKE_BUILD_TYPE=Release > "$B/log" 2>&1 || { cat "$B/log"; exit 1; }
    cmake --build "$B"
    install -Dm755 -s "$(find "$B" -name kcm_yaprak.so | head -1)" "dist/plugin/$(uname -m)/kcm_yaprak.so"
    rm -rf "${B:?}"
    echo "== icon tiles tool"
    B="$(mktemp -d)"
    cmake -S tiles -B "$B" -DCMAKE_BUILD_TYPE=Release > "$B/log" 2>&1 || { cat "$B/log"; exit 1; }
    cmake --build "$B"
    install -Dm755 -s "$B/yaprak-tiles" "dist/plugin/$(uname -m)/yaprak-tiles"
    rm -rf "${B:?}"
fi
for po in kcm/po/*.po; do
    l="$(basename "$po" .po)"; mkdir -p "dist/share/locale/$l/LC_MESSAGES"; msgfmt --check -o "dist/share/locale/$l/LC_MESSAGES/kcm_yaprak.mo" "$po"
done

echo "== archive"
SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(date +%s)}"
mkdir -p "$OUT/bin"; cp -a dist/. "$OUT/"; cp bin/yaprak "$OUT/bin/"; cp -r install.sh README.md README.tr.md CHANGELOG.md LICENSING.md LICENSES docs "$OUT/"
chmod 755 "$OUT/install.sh" "$OUT/bin/yaprak"
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$SOURCE_DATE_EPOCH" -C release -czf "release/yaprak-$VERSION.tar.gz" "yaprak-$VERSION"
( cd release && sha256sum "yaprak-$VERSION.tar.gz" | tee "yaprak-$VERSION.tar.gz.sha256" )
