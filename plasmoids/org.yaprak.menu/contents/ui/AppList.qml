// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

// Every application from A to Z. The leaf on top narrows it to one category; a letter opens the index.
Item {
    id: root
    required property Item view
    required property Item menu
    property int category: -1        // row in the root model; -1 = all applications
    property string mode: "list"     // list, categories, letters
    property int allRow: -1
    readonly property var model: { root.tick; const r = category >= 0 ? category : allRow; return r >= 0 ? menu.rootModel.modelForRow(r) : null }
    property int tick: 0
    readonly property int count: list.count

    function look() {
        const m = menu.rootModel
        let all = -1
        for (let i = 0; i < m.count; i++) if (m.data(m.index(i, 0), descriptionRole) === "KICKER_ALL_MODEL") all = i
        allRow = all >= 0 ? all : 1
        tick++
    }
    readonly property int descriptionRole: Qt.UserRole + 1
    Connections { target: root.menu.rootModel; function onCountChanged() { root.look() } }
    Component.onCompleted: look()

    function enter() { mode = "list"; const i = list.indexAt(10, list.contentY + 5); view.select("apps", Math.max(0, i)) }
    function step(dx, dy) {
        if (dx < 0) return view.select(view.favoritesZone.count > 0 ? "favorites" : "apps", 0)
        if (dx > 0) return
        const i = Math.max(0, Math.min(count - 1, view.index + dy))
        view.select("apps", i); list.positionViewAtIndex(i, ListView.Contain)
    }
    function run(i) { menu.activate(model, i) }
    function context(i) { const o = list.itemAtIndex(i); if (o) o.area.context(Qt.point(o.width / 2, o.height / 2)) }
    function reset() { mode = "list"; category = -1; list.positionViewAtBeginning() }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.gridUnit * 0.5
        spacing: Kirigami.Units.gridUnit * 0.4
        MouseArea {
            id: chooser
            Layout.fillWidth: true
            Layout.preferredHeight: Kirigami.Units.gridUnit * 2
            hoverEnabled: true
            activeFocusOnTab: true
            Accessible.role: Accessible.ButtonMenu
            Accessible.name: label.text
            Accessible.onPressAction: clicked(null)
            Keys.onReturnPressed: clicked(null)
            Keys.onSpacePressed: clicked(null)
            onClicked: root.mode = root.mode === "categories" ? "list" : "categories"
            Leaf {
                anchors.fill: parent
                round: Kirigami.Units.gridUnit * 0.9
                turned: root.mode === "categories"
                color: Qt.alpha(Kirigami.Theme.textColor, chooser.containsMouse || root.mode === "categories" ? 0.15 : 0.07)
                border.width: chooser.activeFocus ? 2 : 0
                border.color: Kirigami.Theme.highlightColor
            }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: Kirigami.Units.gridUnit * 0.7; anchors.rightMargin: Kirigami.Units.gridUnit * 0.6
                PC.Label { id: label; Layout.fillWidth: true; elide: Text.ElideRight; font.weight: 600; textFormat: Text.PlainText
                    text: { root.tick; const m = root.menu.rootModel; return root.category < 0 ? i18n("All Applications") : m.data(m.index(root.category, 0), Qt.DisplayRole) } }
                Kirigami.Icon { Layout.preferredWidth: Kirigami.Units.iconSizes.small; Layout.preferredHeight: Layout.preferredWidth; source: "arrow-down"; rotation: root.mode === "categories" ? 180 : 0
                    Behavior on rotation { NumberAnimation { duration: Kirigami.Units.shortDuration } } }
            }
        }
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            PC.ScrollView {
                anchors.fill: parent
                visible: root.mode === "list"
                contentWidth: availableWidth
                PC.ScrollBar.horizontal.policy: PC.ScrollBar.AlwaysOff
                ListView {
                    id: list
                    clip: true
                    model: root.model
                    boundsBehavior: Flickable.StopAtBounds
                    reuseItems: false
                    currentIndex: -1
                    section.property: root.category < 0 ? "group" : "_none"
                    section.criteria: ViewSection.FirstCharacter
                    delegate: EntryRow { width: ListView.view.width; menu: root.menu; view: root.view; source: root.model; zone: "apps"; note: model.isNewlyInstalled === true ? i18n("New") : ""
                        gutter: Kirigami.Units.gridUnit * (root.category < 0 ? 1.9 : 0)
                        letter: root.category < 0 && ListView.section !== ListView.previousSection ? ListView.section : ""
                        onLetterClicked: root.mode = "letters" }
                }
            }
            PC.ScrollView {
                anchors.fill: parent
                visible: root.mode === "categories"
                contentWidth: availableWidth
                PC.ScrollBar.horizontal.policy: PC.ScrollBar.AlwaysOff
                ListView {
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    model: root.menu.rootModel
                    delegate: MouseArea {
                        id: kind
                        required property int index
                        required property var model
                        readonly property bool shown: index >= root.allRow && model.hasChildren !== false
                        width: ListView.view.width
                        height: shown ? Kirigami.Units.gridUnit * 1.9 : 0
                        visible: shown
                        hoverEnabled: true
                        onClicked: { root.category = index === root.allRow ? -1 : index; root.mode = "list"; root.view.select("apps", 0); list.positionViewAtBeginning() }
                        Leaf { anchors.fill: parent; round: Kirigami.Units.gridUnit * 0.75; turned: kind.containsMouse; color: Qt.alpha(Kirigami.Theme.highlightColor, kind.containsMouse ? 0.26 : 0) }
                        RowLayout {
                            anchors.fill: parent; anchors.leftMargin: Kirigami.Units.gridUnit * 0.45; spacing: Kirigami.Units.gridUnit * 0.55
                            Kirigami.Icon { Layout.preferredWidth: Kirigami.Units.gridUnit * 1.3; Layout.preferredHeight: Layout.preferredWidth; source: kind.model.decoration }
                            PC.Label { Layout.fillWidth: true; elide: Text.ElideRight; textFormat: Text.PlainText; text: kind.index === root.allRow ? i18n("All Applications") : kind.model.display }
                        }
                    }
                }
            }
            Flow {
                id: letters
                anchors.fill: parent
                visible: root.mode === "letters"
                spacing: Kirigami.Units.gridUnit * 0.4
                readonly property real side: (width - spacing * 4) / 5
                Repeater {
                    model: root.model?.sections ?? null
                    delegate: LeafButton {
                        id: one
                        required property var model
                        implicitWidth: letters.side; implicitHeight: letters.side
                        text: ""
                        Accessible.name: model.section
                        onClicked: { root.mode = "list"; root.view.select("apps", model.firstIndex); list.positionViewAtIndex(model.firstIndex, ListView.Beginning) }
                        contentItem: PC.Label { text: String(one.model.section).toLocaleUpperCase(Qt.locale().name); horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.weight: 600; font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.15; color: one.down ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor }
                    }
                }
            }
        }
    }
}
