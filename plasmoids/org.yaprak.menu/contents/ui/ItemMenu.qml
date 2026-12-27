// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.plasma.extras as PlasmaExtras

// Right-click menu of an application, file or search result. The entries come from the desktop itself.
Item {
    id: root
    required property Item menu
    property var actions: null
    property var target: null    // { model, row }
    visible: false

    function open(item, model, row, entry, x, y) {
        const fav = menu.rootModel.favoritesModel
        let list = entry.hasActionList === true ? Array.from(entry.actionList ?? []) : []
        const id = entry.favoriteId ?? ""
        if (id && fav.enabled) {
            const mine = fav.isFavorite(id), own = [{ text: mine ? i18n("Remove from Favorites") : i18n("Add to Favorites"), icon: mine ? "bookmark-remove" : "bookmark-new", run: () => mine ? fav.removeFavorite(id) : fav.addFavorite(id) }]
            if (mine && model === fav && row > 0) own.push({ text: i18n("Make This the Big Leaf"), icon: "go-top", run: () => fav.moveRow(row, 0) })
            list = list.length ? own.concat([{ type: "separator" }], list) : own
        }
        if (!list.length) return
        actions = null
        target = { model: model, row: row }
        popup.visualParent = item
        actions = list
        popup.open(x, y)
    }

    PlasmaExtras.Menu { id: popup; placement: PlasmaExtras.Menu.BottomPosedLeftAlignedPopup }
    Component { id: subMenu; PlasmaExtras.Menu {} }
    Instantiator {
        active: root.actions !== null
        model: root.actions
        delegate: entry
        onObjectAdded: (index, object) => popup.addMenuItem(object)
        onObjectRemoved: (index, object) => popup.removeMenuItem(object)
    }
    Component {
        id: entry
        PlasmaExtras.MenuItem {
            id: line
            required property var modelData
            readonly property PlasmaExtras.Menu sub: modelData.subActions ? subMenu.createObject(this, { visualParent: action }) : null
            text: modelData.text ?? ""
            enabled: modelData.type !== "title" && (modelData.enabled ?? true)
            separator: modelData.type === "separator"
            section: modelData.type === "title"
            icon: modelData.icon ?? null
            checkable: modelData.checkable ?? false
            checked: modelData.checked ?? false
            readonly property Instantiator more: Instantiator {
                active: line.sub !== null
                model: line.modelData.subActions
                delegate: entry
                onObjectAdded: (index, object) => line.sub.addMenuItem(object)
                onObjectRemoved: (index, object) => line.sub.removeMenuItem(object)
            }
            onClicked: {
                if (modelData.run) modelData.run()
                else if (root.target.model.trigger(root.target.row, modelData.actionId, modelData.actionArgument)) root.menu.expanded = false
            }
        }
    }
}
