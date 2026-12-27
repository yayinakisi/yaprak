// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.plasmoid

// Favorites: the first one is a big leaf of two by two cells, the others sit around it.
Item {
    id: root
    required property Item view
    required property Item menu
    readonly property var model: menu.rootModel.favoritesModel
    readonly property int count: repeater.count
    readonly property int columns: Math.max(4, Math.floor(width / (Kirigami.Units.gridUnit * 6.2)))
    readonly property real cell: width / columns
    readonly property real cellHeight: Math.min(cell, Kirigami.Units.gridUnit * 5.4)
    readonly property bool big: Plasmoid.configuration.bigLeaf && count > 0

    function place(i) { // column, row, span
        if (!big) return [i % columns, Math.floor(i / columns), 1]
        if (i === 0) return [0, 0, 2]
        const side = columns - 2, k = i - 1
        if (k < side * 2) return [2 + k % side, Math.floor(k / side), 1]
        return [(k - side * 2) % columns, 2 + Math.floor((k - side * 2) / columns), 1]
    }
    function at(x, y) { for (let i = 0; i < count; i++) { const o = repeater.itemAt(i); if (o && x >= o.x && x < o.x + o.width && y >= o.y && y < o.y + o.height) return i } return -1 }
    function step(dx, dy) {
        const [c, r, s] = place(view.index); let best = -1, cost = 1e9
        for (let i = 0; i < count; i++) {
            if (i === view.index) continue
            const [c2, r2, s2] = place(i)
            const ax = c + (s - 1) / 2, ay = r + (s - 1) / 2, bx = c2 + (s2 - 1) / 2, by = r2 + (s2 - 1) / 2
            const along = dx ? (dx > 0 ? c2 - (c + s - 1) : c - (c2 + s2 - 1)) : (dy > 0 ? r2 - (r + s - 1) : r - (r2 + s2 - 1))
            if (along < 1) continue
            const off = dx ? Math.abs(by - ay) : Math.abs(bx - ax), v = along * 2 + off * 3
            if (v < cost) { cost = v; best = i }
        }
        if (best >= 0) { view.select("favorites", best); reveal(best) }
        else if (dx > 0) view.appsZone.enter()
        else if (dy > 0 && view.recentZone.visible) view.select("recent", 0)
    }
    function reveal(i) { const o = repeater.itemAt(i); if (!o) return; if (o.y < flick.contentY) flick.contentY = o.y; else if (o.y + o.height > flick.contentY + flick.height) flick.contentY = o.y + o.height - flick.height }
    function run(i) { menu.activate(model, i) }
    function context(i) { const o = repeater.itemAt(i); if (o) o.area.context(Qt.point(o.width / 2, o.height / 2)) }
    function reset() { flick.contentY = 0 }

    PC.ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        PC.ScrollBar.horizontal.policy: PC.ScrollBar.AlwaysOff
        Flickable {
            id: flick
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            contentHeight: board.height
            Item {
                id: board
                width: root.width
                height: { let h = 0; for (let i = 0; i < root.count; i++) { const p = root.place(i); h = Math.max(h, (p[1] + p[2]) * root.cellHeight) } return h }
                Repeater {
                    id: repeater
                    model: root.model
                    delegate: Item {
                        id: tile
                        required property int index
                        required property var model
                        readonly property var spot: root.place(index)
                        readonly property bool large: spot[2] === 2
                        readonly property bool current: root.view.zone === "favorites" && root.view.index === index && !root.view.searching
                        readonly property alias area: area
                        x: spot[0] * root.cell; y: spot[1] * root.cellHeight
                        width: spot[2] * root.cell; height: spot[2] * root.cellHeight
                        opacity: root.menu.dragged === area ? 0.35 : 1
                        Behavior on x { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
                        Behavior on y { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
                        Accessible.role: Accessible.Button
                        Accessible.name: model.display ?? ""
                        Accessible.onPressAction: root.run(index)
                        Leaf {
                            anchors.fill: parent; anchors.margins: 2
                            round: Kirigami.Units.gridUnit * (tile.large ? 2.6 : 1.5)
                            turned: true
                            color: Qt.alpha(Kirigami.Theme.highlightColor, area.pressed ? 0.42 : 0.26)
                            opacity: tile.current ? 1 : 0
                            Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                        }
                        Kirigami.Icon {
                            id: picture
                            readonly property real room: tile.height - name.height - Kirigami.Units.gridUnit * (tile.large ? 1.3 : 0.9)
                            width: Math.min(tile.width - Kirigami.Units.gridUnit, room, tile.large ? 256 : Kirigami.Units.gridUnit * 3); height: width
                            x: (tile.width - width) / 2
                            y: (tile.height - name.height - height) / 2 + Kirigami.Units.gridUnit * 0.1
                            source: tile.model.decoration
                            roundToIconSize: false
                            scale: area.pressed ? 0.95 : 1
                            Behavior on scale { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                        }
                        PC.Label {
                            id: name
                            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: Kirigami.Units.gridUnit * 0.35 }
                            horizontalAlignment: Text.AlignHCenter
                            elide: Text.ElideRight
                            text: tile.model.display ?? ""
                            textFormat: Text.PlainText
                            font.pointSize: tile.large ? Kirigami.Theme.defaultFont.pointSize * 1.15 : Kirigami.Theme.smallFont.pointSize
                            font.weight: tile.large ? 600 : 400
                        }
                        EntryArea { id: area; menu: root.menu; view: root.view; model: root.model; row: tile.index; entry: tile.model; picture: picture; onHovered: root.view.select("favorites", tile.index) }
                    }
                }
            }
        }
    }
    DropArea {
        anchors.fill: parent
        onPositionChanged: drag => {
            const d = root.menu.dragged
            if (!d || d.model !== root.model || settle.running) return
            const i = root.at(drag.x, drag.y + flick.contentY)
            if (i >= 0 && i !== d.row) { root.model.moveRow(d.row, i); settle.restart() }
        }
        onDropped: drop => {
            const d = root.menu.dragged
            if (d && d.model === root.model) { drop.accept(Qt.MoveAction); return }
            if (!drop.hasUrls) return
            let i = root.at(drop.x, drop.y + flick.contentY)
            for (const url of drop.urls) { if (i >= 0) root.model.addFavoriteTo(url, ":current", i++); else root.model.addFavoriteTo(url, ":current") }
            drop.accept(Qt.LinkAction)
        }
        Timer { id: settle; interval: 260 }
    }
    PC.Label {
        anchors.centerIn: parent
        width: parent.width * 0.7
        visible: root.count === 0
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.Wrap
        opacity: 0.6
        text: i18n("Drag an application here, or right-click it and choose “Add to Favorites”.")
    }
}
