// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick

// Only the host is simulated. The test uses Plasma's real dialog and layout.
QtObject {
    default property QtObject dialog
    property bool visible: false
    property int currentIndex
    property rect screenGeometry: Qt.rect(0, 0, 1920, 1080)
    property ListModel model: ListModel {}
    function i18nd(domain, text) { return text }
}
