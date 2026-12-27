// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.plasmoid

FocusScope {
    id: main
    required property Item menu
    readonly property real gu: Kirigami.Units.gridUnit
    readonly property bool searching: search.text.trim() !== ""
    readonly property alias itemMenu: itemMenu
    // one selection for keyboard and mouse
    property string zone: "favorites"
    property int index: 0
    property point lastMouse: Qt.point(-1, -1)
    property bool runWhenReady: false

    Layout.minimumWidth: gu * 32
    Layout.minimumHeight: gu * 24
    Layout.preferredWidth: gu * 39
    Layout.preferredHeight: gu * 32
    Layout.maximumWidth: gu * 60
    Layout.maximumHeight: gu * 60
    focus: true

    function select(z, i) { zone = z; index = i }
    function mouseMoved(p) {
        const first = lastMouse.x < 0, moved = Math.abs(p.x - lastMouse.x) + Math.abs(p.y - lastMouse.y) > 2
        if (first || moved) lastMouse = p
        return moved && !first
    }
    function part() { return zone === "results" ? results : zone === "apps" ? apps : zone === "recent" ? recent : favorites }
    function reset() {
        search.text = ""; runWhenReady = false; lastMouse = Qt.point(-1, -1)
        select(favorites.count > 0 ? "favorites" : "apps", 0)
        apps.reset(); favorites.reset(); search.forceActiveFocus()
    }
    onSearchingChanged: searching ? select("results", 0) : select(favorites.count > 0 ? "favorites" : "apps", 0)
    Connections { target: main.menu; function onExpandedChanged() { if (main.menu.expanded) search.forceActiveFocus(); else { main.menu.dragged = null; main.reset() } }
                  function onQueryRequested(query) { search.text = query } }
    Connections { target: main.menu.runnerModel; function onQueryFinished() { if (main.runWhenReady) { main.runWhenReady = false; results.run(0) } } }
    Component.onCompleted: { menu.rootModel.refresh(); reset() }

    function key(event) {
        const p = part(); let used = true
        switch (event.key) {
        case Qt.Key_Escape: if (search.text !== "") search.text = ""; else menu.expanded = false; break
        case Qt.Key_Return: case Qt.Key_Enter:
            if (searching && results.count === 0) runWhenReady = true; else p.run(index); break
        case Qt.Key_Down: p.step(0, 1); break
        case Qt.Key_Up: p.step(0, -1); break
        case Qt.Key_PageDown: p.step(0, 8); break
        case Qt.Key_PageUp: p.step(0, -8); break
        case Qt.Key_Left: if (search.text !== "") used = false; else p.step(Application.layoutDirection === Qt.RightToLeft ? 1 : -1, 0); break
        case Qt.Key_Right: if (search.text !== "") used = false; else p.step(Application.layoutDirection === Qt.RightToLeft ? -1 : 1, 0); break
        case Qt.Key_Menu: p.context(index); break
        case Qt.Key_F10: if (event.modifiers & Qt.ShiftModifier) p.context(index); else used = false; break
        default: used = false
        }
        event.accepted = used
    }

    ItemMenu { id: itemMenu; menu: main.menu }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: main.gu * 0.5
        spacing: main.gu * 0.8

        // ---- search ----
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: main.gu * 0.3
            spacing: main.gu * 0.8
            Leaf {
                Layout.preferredWidth: main.gu * 2.2; Layout.preferredHeight: main.gu * 2.2
                color: Kirigami.Theme.highlightColor
                turned: main.searching
                Kirigami.Icon { anchors.centerIn: parent; width: main.gu * 1.4; height: width; source: "search"; isMask: true; color: Kirigami.Theme.highlightedTextColor }
            }
            TextInput {
                id: search
                Layout.fillWidth: true
                focus: true
                activeFocusOnTab: true
                clip: true
                color: Kirigami.Theme.textColor
                selectionColor: Kirigami.Theme.highlightColor
                selectedTextColor: Kirigami.Theme.highlightedTextColor
                font.family: Kirigami.Theme.defaultFont.family
                font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.7
                font.weight: 500
                selectByMouse: true
                Accessible.role: Accessible.EditableText
                Accessible.searchEdit: true
                Accessible.name: hint.text
                onTextChanged: { main.runWhenReady = false; main.menu.runnerModel.query = text; if (text.trim() !== "") main.select("results", 0) }
                Keys.onPressed: event => main.key(event)
                cursorDelegate: Leaf {
                    round: 4; crisp: 0; width: 5
                    color: Kirigami.Theme.highlightColor
                    visible: search.cursorVisible && search.activeFocus
                }
                PC.Label {
                    id: hint
                    anchors.verticalCenter: parent.verticalCenter
                    x: main.gu * 0.5
                    visible: search.text === "" && search.preeditText === ""
                    text: i18n("Type to search")
                    font: search.font
                    opacity: 0.42
                }
            }
            LeafButton {
                visible: main.searching
                text: i18n("Clear"); icon.name: "edit-clear"
                onClicked: { search.text = ""; search.forceActiveFocus() }
            }
        }

        // ---- middle ----
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            RowLayout {
                id: home
                anchors.fill: parent
                spacing: main.gu * 0.8
                opacity: main.searching ? 0 : 1
                visible: opacity > 0
                Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                ColumnLayout {
                    Layout.preferredWidth: main.gu * 22
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: main.gu * 0.6
                    Favorites { id: favorites; view: main; menu: main.menu; Layout.fillWidth: true; Layout.fillHeight: true }
                    Recent { id: recent; view: main; menu: main.menu; Layout.fillWidth: true; visible: count > 0 && Plasmoid.configuration.showRecent }
                }
                Leaf {
                    Layout.preferredWidth: main.gu * 15
                    Layout.fillHeight: true
                    round: main.gu * 1.6
                    color: Qt.alpha(Kirigami.Theme.textColor, 0.045)
                    AppList { id: apps; anchors.fill: parent; view: main; menu: main.menu }
                }
            }
            Results {
                id: results
                anchors.fill: parent
                view: main; menu: main.menu
                opacity: main.searching ? 1 : 0
                visible: opacity > 0
                Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
            }
        }

        FooterBar { Layout.fillWidth: true; menu: main.menu; view: main }
    }
    // zones for step()
    readonly property Item appsZone: apps
    readonly property Item favoritesZone: favorites
    readonly property Item recentZone: recent
}
