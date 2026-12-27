// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// The sheet a desktop widget sits on: a leaf in the color of the panel, or in the accent color.
Leaf {
    id: sheet
    property bool accent: false
    property bool bare: false         // in a pop-up, which has a frame of its own
    property bool contours: false     // the lines that also run through the wallpaper
    readonly property color ink: accent ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
    readonly property color quiet: Qt.alpha(ink, accent ? 0.78 : 0.64)
    round: Math.min(width, height) * 0.24
    crisp: Math.max(3, round * 0.1)
    color: bare ? "transparent" : accent ? Kirigami.Theme.highlightColor : Kirigami.Theme.backgroundColor
    border.width: 1
    border.color: Qt.alpha(ink, accent || bare ? 0 : 0.14)
    Contours { anchors.fill: parent; visible: sheet.contours; round: sheet.round; crisp: sheet.crisp; turned: sheet.turned; ink: Qt.alpha(sheet.ink, 0.13) }
}
