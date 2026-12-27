// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import org.kde.coreaddons as KCoreAddons
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

// Who is signed in, and the ways to leave.
RowLayout {
    id: root
    required property Item menu
    required property Item view
    spacing: Kirigami.Units.gridUnit * 0.4
    KCoreAddons.KUser { id: user }

    MouseArea {
        id: me
        Layout.preferredHeight: Kirigami.Units.gridUnit * 2.2
        Layout.preferredWidth: who.implicitWidth + Kirigami.Units.gridUnit
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: i18n("User settings")
        Accessible.onPressAction: clicked(null)
        Keys.onReturnPressed: clicked(null)
        onClicked: { root.menu.expanded = false; KCM.KCMLauncher.openSystemSettings("kcm_users") }
        Leaf { anchors.fill: parent; round: Kirigami.Units.gridUnit * 0.9; turned: me.containsMouse; color: Qt.alpha(Kirigami.Theme.textColor, me.containsMouse || me.activeFocus ? 0.12 : 0) }
        RowLayout {
            id: who
            anchors.verticalCenter: parent.verticalCenter
            x: Kirigami.Units.gridUnit * 0.2
            spacing: Kirigami.Units.gridUnit * 0.6
            Leaf {
                id: face
                Layout.preferredWidth: Kirigami.Units.gridUnit * 1.8; Layout.preferredHeight: Layout.preferredWidth
                color: Kirigami.Theme.highlightColor
                PC.Label { anchors.centerIn: parent; visible: photo.status !== Image.Ready; text: (user.fullName || user.loginName).charAt(0).toLocaleUpperCase(Qt.locale().name); font.weight: 700; color: Kirigami.Theme.highlightedTextColor }
                Image { id: photo; anchors.fill: parent; source: user.faceIconUrl; visible: false; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(128, 128); asynchronous: true }
                Item { id: shape; anchors.fill: parent; visible: false; layer.enabled: true; layer.smooth: true; Leaf { anchors.fill: parent; color: "black" } }
                MultiEffect { anchors.fill: parent; visible: photo.status === Image.Ready; source: photo; maskEnabled: true; maskSource: shape; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
            }
            PC.Label { text: user.fullName || user.loginName; textFormat: Text.PlainText; font.weight: 500 }
        }
    }
    Item { Layout.fillWidth: true }
    Repeater {
        model: root.menu.systemModel
        delegate: LeafButton {
            required property int index
            required property var model
            visible: ["lock-screen", "suspend", "logout", "reboot", "shutdown"].includes(model.favoriteId)
            text: model.display
            icon.name: ({ "lock-screen": "object-locked", "suspend": "system-suspend", "logout": "system-log-out", "reboot": "system-reboot", "shutdown": "system-shutdown" })[model.favoriteId] ?? model.decoration
            onClicked: { root.menu.expanded = false; root.menu.systemModel.trigger(index, "", null) }
        }
    }
}
