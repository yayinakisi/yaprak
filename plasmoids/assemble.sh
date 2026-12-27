#!/bin/bash
# Puts the widgets together: each gets its own copy of the shared parts and its translations.
# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
#   plasmoids/assemble.sh TARGET_DIR
set -euo pipefail
T="$(realpath -m "${1:?target folder}")"; cd "$(dirname "$(readlink -f "$0")")"; mkdir -p "$T"
for d in org.yaprak.*; do
    rm -rf "${T:?}/$d"; cp -r "$d" "$T/$d"; cp shared/*.qml "$T/$d/contents/ui/"
    for po in po/*/"$d.po"; do
        [ -f "$po" ] || continue
        l="$(basename "$(dirname "$po")")"; mkdir -p "$T/$d/contents/locale/$l/LC_MESSAGES"
        msgfmt --check-format -o "$T/$d/contents/locale/$l/LC_MESSAGES/plasma_applet_$d.mo" "$po"
    done
done
