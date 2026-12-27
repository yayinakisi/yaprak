// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : null
    readonly property Mpris.Mpris2Model players: Mpris.Mpris2Model {}
    readonly property var player: players.currentPlayer
    readonly property bool playing: player?.playbackStatus === Mpris.PlaybackStatus.Playing
    readonly property string title: player?.track ?? ""
    readonly property string artist: player?.artist ?? ""
    readonly property string cover: player?.artUrl ?? ""
    readonly property real length: player?.length ?? 0
    property real position: 0
    toolTipMainText: title || i18n("Nothing is playing")
    toolTipSubText: artist
    Plasmoid.status: playing ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.PassiveStatus
    onPlayerChanged: position = player?.position ?? 0
    Connections { target: root.player; function onPositionChanged() { if (!seek.pressed) root.position = root.player.position } }
    // players rarely report their position, so ask while something is playing and the widget is visible
    Timer { running: root.playing && root.length > 0; repeat: true; interval: 1000; triggeredOnStart: true; onTriggered: root.player.updatePosition() }
    property alias seek: seekHolder
    QtObject { id: seekHolder; property bool pressed: false }

    fullRepresentation: Item {
        id: face
        Layout.minimumWidth: Kirigami.Units.gridUnit * 9
        Layout.minimumHeight: Kirigami.Units.gridUnit * 5
        Layout.preferredWidth: Kirigami.Units.gridUnit * 16
        Layout.preferredHeight: Kirigami.Units.gridUnit * 16
        readonly property bool wide: width > height * 1.7
        readonly property real u: Math.min(width, height * (wide ? 2.2 : 1)) / 100
        Sheet { id: sheet; bare: Plasmoid.formFactor !== PlasmaCore.Types.Planar; anchors.fill: parent }

        GridLayout {
            anchors.fill: parent
            anchors.margins: face.u * 6
            columns: face.wide ? 2 : 1
            columnSpacing: face.u * 5
            rowSpacing: face.u * 3.5
            Item { // the cover on a leaf
                id: art
                Layout.fillHeight: true
                Layout.fillWidth: !face.wide
                Layout.preferredWidth: face.wide ? height : -1
                Leaf { id: empty; anchors.fill: parent; round: Math.min(width, height) * 0.34; color: Qt.alpha(Kirigami.Theme.highlightColor, 0.22)
                    Contours { anchors.fill: parent; visible: picture.status !== Image.Ready; round: empty.round; turned: empty.turned; ink: Qt.alpha(Kirigami.Theme.highlightColor, 0.5) } }
                Image { id: picture; anchors.fill: parent; source: root.cover; visible: false; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(512, 512) }
                Item { id: shape; anchors.fill: parent; visible: false; layer.enabled: true; layer.smooth: true; Leaf { anchors.fill: parent; round: empty.round; turned: empty.turned; color: "black" } }
                MultiEffect { anchors.fill: parent; visible: picture.status === Image.Ready; source: picture; maskEnabled: true; maskSource: shape; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
                TapHandler { enabled: root.player?.canRaise ?? false; onTapped: root.player.Raise() }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: face.wide
                spacing: face.u * 1.2
                Item { visible: face.wide; Layout.fillHeight: true }
                PC.Label {
                    Layout.fillWidth: true
                    text: root.title || i18n("Nothing is playing")
                    textFormat: Text.PlainText
                    elide: Text.ElideRight
                    font.pixelSize: face.u * 7.4; font.weight: 700
                    renderType: Text.QtRendering
                    color: root.title ? sheet.ink : sheet.quiet
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: face.u * 2
                    PC.Label { Layout.fillWidth: true; visible: root.player !== null; text: root.artist; textFormat: Text.PlainText; elide: Text.ElideRight; color: sheet.quiet; font.pixelSize: face.u * 5.4; renderType: Text.QtRendering }
                    component Knob: LeafButton { implicitWidth: face.u * 12; iconSize: face.u * 6.5; visible: root.player !== null }
                    Knob { text: i18n("Previous"); icon.name: "media-skip-backward"; enabled: root.player?.canGoPrevious ?? false; opacity: enabled ? 1 : 0.4; onClicked: root.player.Previous() }
                    Knob { text: root.playing ? i18n("Pause") : i18n("Play"); icon.name: root.playing ? "media-playback-pause" : "media-playback-start"; ink: Kirigami.Theme.highlightedTextColor; fill: Kirigami.Theme.highlightColor; fillHover: Qt.lighter(Kirigami.Theme.highlightColor, 1.12); onClicked: root.player.PlayPause() }
                    Knob { text: i18n("Next"); icon.name: "media-skip-forward"; enabled: root.player?.canGoNext ?? false; opacity: enabled ? 1 : 0.4; onClicked: root.player.Next() }
                }
                MouseArea { // position
                    id: bar
                    Layout.fillWidth: true
                    Layout.preferredHeight: face.u * 5
                    visible: root.length > 0
                    enabled: root.player?.canSeek ?? false
                    Accessible.role: Accessible.Slider
                    Accessible.name: i18n("Position")
                    onPressedChanged: root.seek.pressed = pressed
                    onPositionChanged: m => root.position = Math.max(0, Math.min(1, m.x / width)) * root.length
                    onClicked: m => root.position = Math.max(0, Math.min(1, m.x / width)) * root.length
                    onReleased: root.player.position = root.position
                    Leaf { anchors.verticalCenter: parent.verticalCenter; width: parent.width; height: Math.max(3, face.u * 1.6); round: height * 0.9; crisp: 0; color: Qt.alpha(sheet.ink, 0.16)
                        Leaf { width: parent.width * Math.min(1, root.position / Math.max(1, root.length)); height: parent.height; round: height * 0.9; crisp: 0; color: Kirigami.Theme.highlightColor } }
                }
                Item { visible: face.wide; Layout.fillHeight: true }
            }
        }
    }
}
