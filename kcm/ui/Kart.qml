// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
// Selectable card: a small drawing with its name below
T.AbstractButton {
    id: kart
    property bool secili: false
    property string aciklama: ""
    property real cizimEni: Kirigami.Units.gridUnit * 7
    property real cizimBoyu: Kirigami.Units.gridUnit * 4.4
    default property alias cizim: sahne.data
    readonly property real pay: 5
    implicitWidth: cizimEni + pay * 2
    implicitHeight: cizimBoyu + pay * 2 + yazilar.implicitHeight + Kirigami.Units.smallSpacing
    hoverEnabled: true
    activeFocusOnTab: true
    Accessible.role: Accessible.RadioButton
    Accessible.name: text
    Accessible.description: aciklama
    Accessible.checked: secili
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()

    Yaprak {
        id: cerceve
        width: kart.width; height: kart.cizimBoyu + kart.pay * 2
        buyuk: 20; kucuk: 4; ters: kart.secili
        color: kart.hovered && !kart.secili ? Qt.alpha(Kirigami.Theme.textColor, 0.09) : "transparent"
        border.width: kart.secili || kart.visualFocus ? 2 : 0
        border.color: Kirigami.Theme.highlightColor
        Item { id: sahne; anchors { fill: parent; margins: kart.pay } }
    }
    ColumnLayout {
        id: yazilar
        anchors { top: cerceve.bottom; topMargin: Kirigami.Units.smallSpacing; left: parent.left; right: parent.right }
        spacing: 0
        QQC2.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; text: kart.text; font.bold: kart.secili; elide: Text.ElideRight }
        QQC2.Label { Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter; visible: text.length > 0; text: kart.aciklama; font: Kirigami.Theme.smallFont; opacity: 0.75; wrapMode: Text.WordWrap }
    }
}
