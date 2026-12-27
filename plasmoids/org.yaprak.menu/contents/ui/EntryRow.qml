// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

// One line: icon, name and, if there is room, a quiet second text.
Item {
    id: root
    required property int index
    required property var model
    property Item menu
    property Item view
    property var source              // the model
    property string zone
    property bool large: false
    property string note: ""
    property real gutter: 0          // room for the letter in front of the first application of each letter
    property string letter: ""
    signal letterClicked()
    readonly property bool current: view.zone === zone && view.index === index
    readonly property alias area: area
    implicitHeight: Kirigami.Units.gridUnit * (large ? 4.6 : 1.9)
    Accessible.role: Accessible.ListItem
    Accessible.name: model.display ?? ""
    Accessible.onPressAction: menu.activate(source, index)
    Leaf {
        anchors.fill: parent
        anchors.leftMargin: root.gutter
        round: Kirigami.Units.gridUnit * (root.large ? 1.7 : 0.75)
        turned: root.current
        color: root.current ? Qt.alpha(Kirigami.Theme.highlightColor, area.pressed ? 0.42 : 0.26) : root.large ? Qt.alpha(Kirigami.Theme.textColor, 0.05) : "transparent"
    }
    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: root.gutter + Kirigami.Units.gridUnit * (root.large ? 0.9 : 0.45)
        anchors.rightMargin: Kirigami.Units.gridUnit * 0.7
        spacing: Kirigami.Units.gridUnit * (root.large ? 0.9 : 0.55)
        Kirigami.Icon {
            id: picture
            Layout.preferredWidth: Kirigami.Units.gridUnit * (root.large ? 3.1 : 1.3); Layout.preferredHeight: Layout.preferredWidth
            source: root.model.decoration
            roundToIconSize: false
            animated: false
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            PC.Label {
                Layout.fillWidth: true
                text: root.model.display ?? ""
                textFormat: Text.PlainText
                elide: Text.ElideMiddle
                font.pointSize: Kirigami.Theme.defaultFont.pointSize * (root.large ? 1.35 : 1)
                font.weight: root.large ? 600 : 400
            }
            PC.Label {
                Layout.fillWidth: true
                visible: root.large && text !== ""
                text: root.model.description ?? ""
                textFormat: Text.PlainText
                elide: Text.ElideRight
                opacity: 0.66
            }
        }
        PC.Label {
            visible: text !== "" && !root.large
            Layout.maximumWidth: root.width * 0.45
            text: root.note
            textFormat: Text.PlainText
            elide: Text.ElideMiddle
            opacity: 0.55
            font: Kirigami.Theme.smallFont
        }
        PC.Label { visible: root.large && root.current; text: "↵"; opacity: 0.6; font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.4 }
    }
    EntryArea { id: area; menu: root.menu; view: root.view; model: root.source; row: root.index; entry: root.model; picture: picture; onHovered: root.view.select(root.zone, root.index); anchors.leftMargin: root.gutter }
    MouseArea {
        id: jump
        visible: root.letter !== ""
        width: Kirigami.Units.gridUnit * 1.5; height: width
        anchors.verticalCenter: parent.verticalCenter
        hoverEnabled: true
        onClicked: root.letterClicked()
        Accessible.role: Accessible.Button
        Accessible.name: root.letter
        Leaf {
            anchors.fill: parent
            turned: jump.containsMouse
            color: Qt.alpha(Kirigami.Theme.highlightColor, jump.containsMouse ? 0.45 : 0.22)
            PC.Label { anchors.centerIn: parent; text: root.letter.toLocaleUpperCase(Qt.locale().name); font.weight: 700; font.pointSize: Kirigami.Theme.smallFont.pointSize; textFormat: Text.PlainText }
        }
    }
}
