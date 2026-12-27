// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick

// Lines that follow the outline of a leaf inwards, as in the wallpaper.
Item {
    id: root
    property real round: 20
    property real crisp: 2
    property bool turned: false
    property color ink: "white"
    property int most: 40            // how many lines at most, counted from the outside
    readonly property real step: Math.max(8, Math.min(width, height) * 0.066)
    Repeater {
        model: Math.min(root.most, Math.max(0, Math.floor(Math.min(root.width, root.height) / 2 / root.step) - 1))
        delegate: Leaf {
            required property int index
            readonly property real inset: (index + 1) * root.step
            anchors.fill: parent
            anchors.margins: inset
            round: Math.max(4, root.round - inset)
            crisp: root.crisp
            turned: root.turned
            color: "transparent"
            border.width: 1
            border.color: root.ink
        }
    }
}
