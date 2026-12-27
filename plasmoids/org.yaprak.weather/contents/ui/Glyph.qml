// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// Weather drawn with leaves. kind: clear, partly, cloud, fog, drizzle, rain, snow, storm
Item {
    id: g
    property string kind: "clear"
    property bool night: false
    property color ink: Kirigami.Theme.textColor
    property color warm: Kirigami.Theme.highlightColor
    implicitWidth: 48; implicitHeight: 48
    readonly property real u: Math.min(width, height) / 100
    readonly property bool cloudy: !["clear", "fog"].includes(kind)
    readonly property bool wet: ["drizzle", "rain", "snow", "storm"].includes(kind)
    Item {
        anchors.centerIn: parent
        width: g.u * 100; height: g.u * 100
        Leaf { // sun or moon
            visible: g.kind === "clear" || g.kind === "partly"
            readonly property bool small: g.kind === "partly"
            width: g.u * (small ? 50 : 72); height: width
            x: small ? g.u * 46 : (parent.width - width) / 2; y: small ? g.u * 8 : (parent.height - height) / 2
            round: width * 0.5; crisp: width * 0.14
            turned: g.night
            color: g.night ? Qt.alpha(g.ink, small ? 0.7 : 0.9) : g.warm
        }
        Item { // cloud: two leaves
            visible: g.cloudy
            y: g.wet ? -g.u * 6 : g.u * 2
            Leaf { x: g.u * 22; y: g.u * 22; width: g.u * 44; height: g.u * 46; round: g.u * 22; crisp: g.u * 5; color: g.ink }
            Leaf { x: g.u * 6; y: g.u * 42; width: g.u * 84; height: g.u * 38; round: g.u * 19; crisp: g.u * 5; color: g.ink }
        }
        Repeater { // drops and flakes
            model: g.kind === "drizzle" ? 2 : g.kind === "rain" || g.kind === "snow" ? 3 : 0
            Leaf {
                required property int index
                readonly property bool snow: g.kind === "snow"
                x: g.u * (g.kind === "drizzle" ? 32 + index * 24 : 21 + index * 23); y: g.u * (80 + (index % 2) * 4)
                width: g.u * (snow ? 11 : 10); height: g.u * (snow ? 11 : 17)
                round: snow ? g.u * 2 : g.u * 5; crisp: g.u
                rotation: snow ? 45 : 0
                color: g.warm
            }
        }
        Leaf { visible: g.kind === "storm"; x: g.u * 42; y: g.u * 66; width: g.u * 17; height: g.u * 34; round: g.u * 12; crisp: 0; rotation: 14; color: g.warm }
        Repeater { // fog
            model: g.kind === "fog" ? 4 : 0
            Leaf { required property int index; x: g.u * [16, 6, 20, 10][index]; y: g.u * (20 + index * 17); width: g.u * [58, 80, 70, 60][index]; height: g.u * 9; round: g.u * 5; crisp: g.u; color: index === 1 ? g.warm : Qt.alpha(g.ink, 0.85) }
        }
    }
}
