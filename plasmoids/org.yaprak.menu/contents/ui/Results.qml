// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

// Search results: the best match is a big leaf, the rest are lines below it.
Item {
    id: root
    required property Item view
    required property Item menu
    readonly property var model: menu.runnerModel.count ? menu.runnerModel.modelForRow(0) : null
    readonly property int count: list.count
    function step(dx, dy) { if (!dy || !count) return; const i = Math.max(0, Math.min(count - 1, view.index + dy)); view.select("results", i); if (i === 0) list.positionViewAtBeginning(); else list.positionViewAtIndex(i, ListView.Contain) }
    function run(i) { menu.activate(model, i) }
    function context(i) { const o = list.itemAtIndex(i); if (o) o.area.context(Qt.point(o.width / 2, o.height / 2)) }
    PC.ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        PC.ScrollBar.horizontal.policy: PC.ScrollBar.AlwaysOff
        ListView {
            id: list
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            model: root.model
            currentIndex: -1
            section.property: "group"
            section.delegate: PC.Label {
                required property string section
                width: ListView.view.width
                height: Kirigami.Units.gridUnit * 1.9
                leftPadding: Kirigami.Units.gridUnit * 0.5
                bottomPadding: Kirigami.Units.gridUnit * 0.2
                verticalAlignment: Text.AlignBottom
                text: section; textFormat: Text.PlainText
                font.weight: 600; font.pointSize: Kirigami.Theme.smallFont.pointSize
                opacity: 0.6
            }
            delegate: EntryRow { width: ListView.view.width; large: index === 0; menu: root.menu; view: root.view; source: root.model; zone: "results"; note: model.description ?? "" }
        }
    }
    PC.Label {
        id: none
        anchors.centerIn: parent
        text: i18n("Nothing found")
        font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.3
        opacity: 0
        visible: root.count === 0
        Connections { target: root.menu.runnerModel; function onQueryFinished() { none.opacity = 0.6 } function onQueryChanged() { none.opacity = 0 } }
    }
}
