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
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : null
    property date today: new Date()
    property int shift: 0        // months away from the current one
    readonly property date shown: new Date(today.getFullYear(), today.getMonth() + shift, 1)
    readonly property int firstDay: Qt.locale().firstDayOfWeek % 7
    toolTipMainText: today.toLocaleDateString(Qt.locale(), Locale.LongFormat)
    Timer { running: true; repeat: true; interval: 30000; onTriggered: { const n = new Date(); if (n.getDate() !== root.today.getDate()) { root.today = n; root.shift = 0 } } }

    fullRepresentation: Item {
        id: face
        Layout.minimumWidth: Kirigami.Units.gridUnit * 11
        Layout.minimumHeight: Kirigami.Units.gridUnit * 11
        Layout.preferredWidth: Kirigami.Units.gridUnit * 16
        Layout.preferredHeight: Kirigami.Units.gridUnit * 16
        readonly property real u: Math.min(width, height) / 100
        readonly property int days: new Date(root.shown.getFullYear(), root.shown.getMonth() + 1, 0).getDate()
        readonly property int lead: (root.shown.getDay() - root.firstDay + 7) % 7
        readonly property real cell: Math.min((width - u * 14) / 7, (height - u * 32) / 6)
        Sheet { id: sheet; bare: Plasmoid.formFactor !== PlasmaCore.Types.Planar; anchors.fill: parent; turned: true }
        WheelHandler { acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad; property real sum: 0; onWheel: e => { sum += e.angleDelta.y; if (Math.abs(sum) >= 120) { root.shift += sum > 0 ? -1 : 1; sum = 0 } } }
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: face.u * 7
            spacing: face.u * 1.5
            RowLayout {
                Layout.fillWidth: true
                spacing: face.u * 1.5
                PC.Label {
                    Layout.fillWidth: true
                    leftPadding: face.cell * 0.22
                    text: root.shown.toLocaleDateString(Qt.locale(), root.shown.getFullYear() === root.today.getFullYear() ? "MMMM" : "MMMM yyyy")
                    font.pixelSize: face.u * 9.4; font.weight: 700
                    elide: Text.ElideRight
                    renderType: Text.QtRendering
                    MouseArea { anchors.fill: parent; onClicked: root.shift = 0; Accessible.role: Accessible.Button; Accessible.name: i18n("Back to today") }
                }
                LeafButton { implicitWidth: face.u * 10; iconSize: face.u * 5.5; text: i18n("Previous month"); icon.name: "go-previous"; onClicked: root.shift-- }
                LeafButton { implicitWidth: face.u * 10; iconSize: face.u * 5.5; text: i18n("Next month"); icon.name: "go-next"; onClicked: root.shift++ }
            }
            Grid {
                Layout.alignment: Qt.AlignHCenter
                Layout.fillHeight: true
                columns: 7
                Repeater {
                    model: 7
                    PC.Label {
                        required property int index
                        width: face.cell; height: face.u * 8
                        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                        text: Qt.locale().dayName((index + root.firstDay) % 7, Locale.ShortFormat).slice(0, 2)
                        color: sheet.quiet
                        font.pixelSize: face.u * 4.6; font.weight: 600
                        renderType: Text.QtRendering
                    }
                }
                Repeater {
                    model: 42
                    Item {
                        id: day
                        required property int index
                        readonly property int number: index - face.lead + 1
                        readonly property bool real: number >= 1 && number <= face.days
                        readonly property bool isToday: real && root.shift === 0 && number === root.today.getDate()
                        readonly property int weekday: (index + root.firstDay) % 7
                        width: face.cell; height: face.cell
                        Leaf {
                            anchors.fill: parent; anchors.margins: face.cell * 0.07
                            visible: day.isToday
                            color: Kirigami.Theme.highlightColor
                        }
                        PC.Label {
                            anchors.centerIn: parent
                            visible: day.real
                            text: day.number
                            color: day.isToday ? Kirigami.Theme.highlightedTextColor : sheet.ink
                            opacity: day.isToday || !Qt.locale().weekDays.length || Qt.locale().weekDays.includes(day.weekday) ? 1 : 0.55
                            font.pixelSize: face.u * 5.6; font.weight: day.isToday ? 700 : 500
                            font.features: { "tnum": 1 }
                            renderType: Text.QtRendering
                        }
                    }
                }
            }
        }
    }
}
