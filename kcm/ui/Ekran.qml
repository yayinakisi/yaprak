// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
// A small screen showing one panel layout
Item {
    id: e
    required property string duzen
    property var renk
    property color panelRengi: "#12161A"
    clip: true
    // x, y, width, height (0-1), vertical?, contents: u apps, d status, s status island, h all
    readonly property var paneller: ({
        "sol": [[0, 0, .12, 1, true, "h"]],
        "sag": [[.88, 0, .12, 1, true, "h"]],
        "alt": [[0, .86, 1, .14, false, "h"]],
        "ust": [[0, 0, 1, .14, false, "h"]],
        "ust-alt": [[.27, .84, .46, .14, false, "u"], [0, 0, 1, .1, false, "d"]],
        "ust-sol": [[0, .24, .12, .6, true, "u"], [0, 0, 1, .1, false, "d"]],
        "adalar": [[.02, .83, .42, .14, false, "u"], [.66, .83, .32, .14, false, "s"]],
        "eski": [[0, .86, 1, .14, false, "h"]]
    })[duzen] || []
    Rectangle { anchors.fill: parent; radius: 3; color: Qt.tint(e.renk.pencere, Qt.alpha(e.renk.vurgu, 0.24)); border.width: 1; border.color: e.renk.cizgi }
    Yaprak { x: parent.width * .42; y: parent.height * .34; width: parent.width * .62; height: parent.height * .8; buyuk: 26; kucuk: 3; color: Qt.alpha(e.renk.vurgu, 0.42) }
    Repeater {
        model: e.paneller
        Yaprak {
            id: pn
            required property var modelData
            readonly property bool dikey: modelData[4]
            readonly property string icerik: modelData[5]
            readonly property real ince: dikey ? width : height
            readonly property real uzun: dikey ? height : width
            x: Math.round(e.width * modelData[0]); y: Math.round(e.height * modelData[1])
            width: Math.round(e.width * modelData[2]); height: Math.round(e.height * modelData[3])
            readonly property bool tam: modelData[dikey ? 3 : 2] === 1
            buyuk: tam ? 0 : 6; kucuk: tam ? 0 : 1; color: e.panelRengi
            Repeater { // apps
                model: pn.icerik === "d" || pn.icerik === "s" ? 0 : 4
                Yaprak {
                    required property int index
                    readonly property real b: Math.max(4, pn.ince * .52)
                    width: b; height: b; buyuk: b * .42; kucuk: .5
                    color: index === 0 ? e.renk.vurgu : Qt.alpha("#ffffff", 0.62)
                    readonly property real k: (pn.icerik === "u" ? (pn.uzun - (b * 4 + b * .7 * 3)) / 2 : b * .5) + index * b * 1.7
                    x: pn.dikey ? (pn.width - b) / 2 : k; y: pn.dikey ? k : (pn.height - b) / 2
                }
            }
            Repeater { // clock and notifications
                model: pn.icerik === "u" ? 0 : 3
                Rectangle {
                    required property int index
                    readonly property real b: Math.max(2.5, pn.ince * .24)
                    readonly property bool saat: index === 0
                    color: Qt.alpha("#ffffff", saat ? 0.9 : 0.55); radius: 1
                    width: pn.dikey ? (saat ? pn.width * .6 : b) : (saat ? b * 4 : b); height: b
                    readonly property real son: pn.uzun - b * 2.2
                    x: pn.dikey ? (pn.width - width) / 2 : (saat ? (pn.icerik === "d" ? b * 2 : son - width) : son - b * (pn.icerik === "d" ? 0 : 5) - index * b * 2)
                    y: pn.dikey ? son - index * b * 2 : (pn.height - height) / 2
                }
            }
        }
    }
}
