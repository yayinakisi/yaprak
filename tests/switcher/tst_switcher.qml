// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtTest

TestCase {
    name: "WindowSwitcher"
    when: windowShown

    function test_reopen() {
        const component = Qt.createComponent("../../dist/share/kwin/tabbox/yaprak/contents/ui/main.qml")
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
