// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    preferredRepresentation: vertical || Plasmoid.formFactor === PlasmaCore.Types.Horizontal ? compactRepresentation : fullRepresentation
    property date now: new Date()
    readonly property bool half: Qt.locale().timeFormat(Locale.ShortFormat).toLowerCase().includes("ap")   // 12-hour clock
    readonly property int hour: half ? (now.getHours() + 11) % 12 + 1 : now.getHours()
    readonly property string hourText: half ? String(hour) : String(hour).padStart(2, "0")
    readonly property string minuteText: String(now.getMinutes()).padStart(2, "0")
    toolTipMainText: now.toLocaleTimeString(Qt.locale(), Locale.ShortFormat)
    toolTipSubText: now.toLocaleDateString(Qt.locale(), Locale.LongFormat)
    Timer { // wakes up once a minute, just after it has changed
        id: tick
        running: true
        interval: 60050 - (root.now.getSeconds() * 1000 + root.now.getMilliseconds())
        onTriggered: { root.now = new Date(); restart() }
    }
    Connections { target: Application; function onStateChanged() { root.now = new Date(); tick.restart() } }

    compactRepresentation: MouseArea { // in a panel: one small leaf, "20:15" or the two numbers above each other
        id: small
        readonly property real t: root.vertical ? Math.min(width, Kirigami.Units.gridUnit * 3) * 0.36 : Math.min(height, Kirigami.Units.gridUnit * 2.4) * 0.48
        Layout.minimumWidth: root.vertical ? -1 : digits.implicitWidth + t * 1.7
        Layout.maximumWidth: Layout.minimumWidth
        Layout.minimumHeight: root.vertical ? digits.implicitHeight + t * 0.9 : -1
        Layout.maximumHeight: Layout.minimumHeight
        onClicked: root.expanded = !root.expanded
        Accessible.role: Accessible.Clock
        Accessible.name: root.toolTipMainText + ", " + root.toolTipSubText
        Leaf {
            anchors.centerIn: parent
            width: root.vertical ? Math.min(parent.width - 2, digits.implicitWidth + small.t * 1.4) : parent.width
            height: root.vertical ? parent.height : Math.min(parent.height - 2, small.t * 1.9)
            round: Math.min(width, height) * 0.44
            turned: root.now.getHours() % 2 === 1
            color: Kirigami.Theme.highlightColor
        }
        PC.Label {
            id: digits
            anchors.centerIn: parent
            text: root.hourText + (root.vertical ? "\n" : ":") + root.minuteText
            horizontalAlignment: Text.AlignHCenter
            color: Kirigami.Theme.highlightedTextColor
            font.pixelSize: small.t
            font.weight: 700
            font.features: { "tnum": 1 }
            lineHeight: root.vertical ? 0.9 : 1
        }
    }

    fullRepresentation: Item {
        id: face
        Layout.minimumWidth: Kirigami.Units.gridUnit * 6
        Layout.minimumHeight: Kirigami.Units.gridUnit * 6
        Layout.preferredWidth: Kirigami.Units.gridUnit * 12
        Layout.preferredHeight: Kirigami.Units.gridUnit * 12
        readonly property real u: Math.min(width, height) / 100
        Accessible.role: Accessible.Clock
        Accessible.name: root.toolTipMainText + ", " + root.toolTipSubText
        Sheet {
            id: sheet
            anchors.fill: parent
            accent: true
            round: face.u * 42
            turned: root.now.getHours() % 2 === 1     // the leaf turns on the hour
            turnTime: Kirigami.Units.veryLongDuration * 2
            Contours { anchors.fill: parent; most: 1; round: sheet.round; crisp: sheet.crisp; turned: sheet.turned; ink: Qt.alpha(sheet.ink, 0.16) }
        }
        Column {
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -face.u
            spacing: -face.u * 14
            component Digits: PC.Label {
                property string value
                anchors.horizontalCenter: parent.horizontalCenter
                text: value
                color: sheet.ink
                font.pixelSize: face.u * 36
                font.weight: 700
                font.features: { "tnum": 1 }
                font.letterSpacing: -face.u * 1.2
                renderType: Text.QtRendering
            }
            Digits { value: root.hourText }
            Digits { value: root.minuteText; opacity: 0.72 }
            PC.Label {
                anchors.horizontalCenter: parent.horizontalCenter
                topPadding: face.u * 12
                text: root.half ? root.now.toLocaleDateString(Qt.locale(), "ddd, MMM d") + "  ·  " + root.now.toLocaleTimeString(Qt.locale(), "AP") : root.now.toLocaleDateString(Qt.locale(), "d MMMM, ddd")
                color: sheet.ink
                font.pixelSize: Math.max(9, face.u * 7.6)
                font.weight: 600
                renderType: Text.QtRendering
            }
        }
    }
}
