// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
// The leaf: two round corners on one diagonal, two crisp ones on the other. "ters" flips it.
Rectangle {
    property bool ters: false
    property real buyuk: Math.min(width, height) * 0.36
    property real kucuk: 2
    topLeftRadius: ters ? kucuk : buyuk
    bottomRightRadius: ters ? kucuk : buyuk
    topRightRadius: ters ? buyuk : kucuk
    bottomLeftRadius: ters ? buyuk : kucuk
    antialiasing: true
    Behavior on topLeftRadius { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
    Behavior on bottomRightRadius { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
    Behavior on topRightRadius { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
    Behavior on bottomLeftRadius { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
}
