// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
// A small window drawn with one palette
Item {
    id: p
    required property var renk
    property real olcek: 1
    clip: true
    Yaprak { anchors.fill: parent; buyuk: 15; kucuk: 3; color: p.renk.zemin; border.width: 1; border.color: p.renk.cizgi }
    Rectangle { x: 1; y: 1; width: parent.width - 2; height: 15; topLeftRadius: 14; topRightRadius: 2; color: p.renk.baslik }
    Yaprak { width: 22; height: 15; buyuk: 14; kucuk: 0; topRightRadius: 0; bottomLeftRadius: 0; bottomRightRadius: 7; color: p.renk.vurgu }
    Column {
        x: 11; y: 23; spacing: 5
        Repeater { model: [0.62, 0.44, 0.54]; Rectangle { required property real modelData; width: (p.width - 22) * modelData; height: 4; radius: 1; color: Qt.alpha(p.renk.yazi, 0.55) } }
    }
    Yaprak { anchors { right: parent.right; bottom: parent.bottom; margins: 9 } width: 26; height: 14; buyuk: 6; kucuk: 1; color: p.renk.vurgu }
}
