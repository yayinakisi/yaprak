// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// The last few files and applications that were opened.
Column {
    id: root
    required property Item view
    required property Item menu
    readonly property var model: menu.recentModel
    readonly property int count: Math.min(3, rows.count)
    function step(dx, dy) {
        if (dx > 0) return view.appsZone.enter()
        const i = view.index + dy
        if (i < 0) return view.select("favorites", Math.max(0, view.favoritesZone.count - 1))
        view.select("recent", Math.min(i, count - 1))
    }
    function run(i) { menu.activate(model, i) }
    function context(i) { const o = rows.itemAt(i); if (o) o.area.context(Qt.point(o.width / 2, o.height / 2)) }
    Repeater {
        id: rows
        model: root.model
        delegate: EntryRow {
            width: root.width
            visible: index < 3
            height: visible ? implicitHeight : 0
            menu: root.menu; view: root.view; source: root.model; zone: "recent"
            note: model.description ?? ""
        }
    }
}
