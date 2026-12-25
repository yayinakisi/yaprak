#!/bin/bash
# Compiles the System Settings page on your own computer and installs it for your user.
# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu
cd "$(dirname "$(readlink -f "$0")")"
command -v dnf >/dev/null && sudo dnf install -y kf6-kcmutils-devel kf6-kcoreaddons-devel kf6-kconfig-devel kf6-ki18n-devel extra-cmake-modules cmake gcc-c++
D="$(mktemp -d)"
cmake -S . -B "$D" -DCMAKE_BUILD_TYPE=Release
cmake --build "$D"
install -Dm755 "$(find "$D" -name kcm_yaprak.so | head -1)" "$HOME/.local/lib/yaprak/qt6/plugins/plasma/kcms/systemsettings/kcm_yaprak.so"
rm -rf "${D:?}"
echo "Installed. Close System Settings and open it again."
