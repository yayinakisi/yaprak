// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// Mouse, touch and drag for one entry. Hovering selects it, so keyboard and mouse always share one selection.
Item {
    id: root
    required property Item menu
    required property Item view        // MenuView
    required property var model        // the model the entry belongs to
    required property int row
    required property var entry        // roles of the entry
    property Item picture: null        // what is shown under the pointer while dragging
    readonly property bool pressed: tap.pressed
    signal hovered()
    anchors.fill: parent

    HoverHandler {
        id: hover
        // the list moving under a resting pointer must not change the selection
        property point last: Qt.point(-1, -1)
        onPointChanged: {
            const p = point.scenePosition
            if (hovered && root.view.mouseMoved(p) ) root.hovered()
        }
    }
    TapHandler { id: tap; acceptedButtons: Qt.LeftButton; onTapped: root.menu.activate(root.model, root.row); onLongPressed: root.context(point.position) }
    TapHandler { acceptedButtons: Qt.RightButton; onTapped: p => { root.hovered(); root.context(p.position) } }
    function context(p) { root.view.itemMenu.open(root, root.model, root.row, root.entry, p.x, p.y) }

    DragHandler {
        id: drag
        target: null
        enabled: root.picture !== null && !!root.entry.url
        dragThreshold: Kirigami.Units.gridUnit
        onActiveChanged: {
            const d = root.menu.dragSource
            if (!active) { d.Drag.active = false; root.menu.dragged = null; return }
            root.picture.grabToImage(result => {
                if (!drag.active) return
                root.menu.dragged = root
                d.Drag.imageSource = result.url
                d.Drag.mimeData = { "text/uri-list": [root.entry.url] }
                d.Drag.active = true
            })
        }
    }
}
