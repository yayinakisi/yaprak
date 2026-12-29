// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.private.kicker as Kicker

PlasmoidItem {
    id: applet
    hideOnWindowDeactivate: true
    preferredRepresentation: compactRepresentation
    Plasmoid.icon: Plasmoid.configuration.icon
    Component.onCompleted: Plasmoid.activationTogglesExpanded = true

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    property Item dragged: null   // the favorite or application that is being dragged

    readonly property Kicker.RootModel rootModel: Kicker.RootModel {
        autoPopulate: false
        appletInterface: applet
        appNameFormat: 0
        flat: true
        sorted: true
        showSeparators: false
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: true
        Component.onCompleted: {
            // the same store as KDE's own launcher in this place: changing the launcher keeps the favorites
            favoritesModel.initForClient("org.kde.plasma.kickoff.favorites.instance-" + Plasmoid.id)
            if (!Plasmoid.configuration.favoritesPortedToKAstats) {
                if (favoritesModel.count < 1) favoritesModel.portOldFavorites(Plasmoid.configuration.favorites)
                Plasmoid.configuration.favoritesPortedToKAstats = true
            }
        }
    }
    readonly property Kicker.RunnerModel runnerModel: Kicker.RunnerModel {
        appletInterface: applet
        mergeResults: true
        favoritesModel: applet.rootModel.favoritesModel
        onRequestUpdateQuery: query => applet.queryRequested(query)
    }
    signal queryRequested(string query)
    readonly property Kicker.RecentUsageModel recentModel: Kicker.RecentUsageModel { favoritesModel: applet.rootModel.favoritesModel }
    // SystemModel owns its favorites. RootModel can return null until its first refresh.
    readonly property Kicker.SystemModel systemModel: Kicker.SystemModel {}
    readonly property Item dragSource: Item {
        Drag.dragType: Drag.Automatic
        Drag.supportedActions: Qt.CopyAction | Qt.LinkAction | Qt.MoveAction
    }
    readonly property Kicker.ProcessRunner processRunner: Kicker.ProcessRunner {}

    // run an entry and close the menu if it asks for that
    function activate(model, row) {
        if (!model || row < 0 || !model.trigger) return
        if (model.trigger(row, "", null)) applet.expanded = false
    }

    compactRepresentation: MouseArea {
        id: button
        property bool wasExpanded
        implicitWidth: Kirigami.Units.iconSizes.large
        implicitHeight: Kirigami.Units.iconSizes.large
        Layout.minimumWidth: applet.vertical ? -1 : height
        Layout.minimumHeight: applet.vertical ? width : -1
        hoverEnabled: true
        activeFocusOnTab: true
        Accessible.name: Plasmoid.title
        Accessible.role: Accessible.Button
        Accessible.onPressAction: applet.expanded = !applet.expanded
        Keys.onPressed: event => { if ([Qt.Key_Space, Qt.Key_Enter, Qt.Key_Return, Qt.Key_Select].includes(event.key)) { applet.expanded = !applet.expanded; event.accepted = true } }
        onPressed: wasExpanded = applet.expanded
        onClicked: applet.expanded = !wasExpanded
        Kirigami.Icon {
            anchors.fill: parent
            source: Plasmoid.icon
            active: button.containsMouse
            // the leaf turns a quarter while the menu is open
            rotation: applet.expanded ? 90 : 0
            Behavior on rotation { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        }
        DropArea {
            anchors.fill: parent
            onEntered: drag => { if (drag.hasUrls) openTimer.start() }
            onExited: openTimer.stop()
            Timer { id: openTimer; interval: 250; onTriggered: applet.expanded = true }
        }
    }
    fullRepresentation: MenuView { menu: applet }

    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Edit Applications…")
            icon.name: "kmenuedit"
            visible: Plasmoid.immutability !== PlasmaCore.Types.SystemImmutable
            onTriggered: applet.processRunner.runMenuEditor()
        }
    ]
}
