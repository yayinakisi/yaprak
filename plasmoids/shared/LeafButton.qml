// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

// A button that is a leaf: it turns while it is pressed.
T.AbstractButton {
    id: root
    property color ink: Kirigami.Theme.textColor
    property color fill: Qt.alpha(ink, 0.08)
    property color fillHover: Qt.alpha(ink, 0.18)
    property real iconSize: Kirigami.Units.iconSizes.small
    implicitWidth: Kirigami.Units.gridUnit * 1.9
    implicitHeight: implicitWidth
    hoverEnabled: true
    activeFocusOnTab: true
    Accessible.name: text
    Keys.onReturnPressed: clicked()
    Keys.onEnterPressed: clicked()
    background: Leaf {
        turned: root.down || root.checked
        color: root.checked || root.down ? Kirigami.Theme.highlightColor : root.hovered || root.visualFocus ? root.fillHover : root.fill
        border.width: root.visualFocus ? 2 : 0
        border.color: Kirigami.Theme.highlightColor
        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
    }
    contentItem: Item {
        Kirigami.Icon {
            anchors.centerIn: parent
            width: root.iconSize; height: width
            source: root.icon.name
            isMask: true
            color: root.checked || root.down ? Kirigami.Theme.highlightedTextColor : root.ink
        }
    }
    PC.ToolTip.text: text
    PC.ToolTip.visible: hovered && text !== ""
    PC.ToolTip.delay: Kirigami.Units.toolTipDelay
}
