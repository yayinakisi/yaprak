// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtTest
import Qt.labs.folderlistmodel

TestCase {
    name: "WindowSwitcher"
    when: windowShown

    // the folder's name changes with the switcher, see theme/gen_lnf.py
    FolderListModel {
        id: found
        folder: Qt.resolvedUrl("../../dist/share/kwin/tabbox")
        nameFilters: ["yaprak-*"]
        showFiles: false
    }

    function test_reopen() {
        tryCompare(found, "count", 1)
        const component = Qt.createComponent(found.get(0, "fileUrl") + "/contents/ui/main.qml")
        compare(component.status, Component.Ready, component.errorString())
        const box = createTemporaryObject(component, this)
        verify(box)
        const dialog = box.dialog

        // KWin repopulates the model between uses of the same switcher.
        function show(count) {
            box.visible = false
            box.model.clear()
            for (let i = 0; i < count; ++i) {
                box.model.append({ windowId: i, caption: String(i), icon: "" })
            }
            box.visible = true
            tryCompare(dialog, "visible", true)
            verify(waitForRendering(dialog.mainItem))
        }

        show(3)
        const initial = Qt.size(dialog.width, dialog.height)
        show(5)
        verify(dialog.width > initial.width, "Five previews should fit in a wider dialog")
        show(12)
        verify(dialog.height > initial.height, "Another row should increase the height")
        show(2)
        verify(dialog.width < initial.width, "Closing windows should shrink the dialog")
        compare(dialog.height, initial.height)
        box.visible = false
    }
}
