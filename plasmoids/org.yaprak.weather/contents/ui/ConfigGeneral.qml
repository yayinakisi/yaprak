// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami
KCM.SimpleKCM {
    property string cfg_place
    property double cfg_latitude
    property double cfg_longitude
    property alias cfg_unit: unit.currentIndex
    Kirigami.FormLayout {
        QQC.Label { Kirigami.FormData.label: i18n("Place:"); text: cfg_place || i18n("Not chosen; type it into the widget") ; textFormat: Text.PlainText }
        QQC.Button { visible: cfg_place !== ""; text: i18n("Choose Another Place"); icon.name: "edit-clear"; onClicked: { cfg_place = ""; cfg_latitude = 0; cfg_longitude = 0 } }
        QQC.ComboBox { id: unit; Kirigami.FormData.label: i18n("Temperature:"); model: [i18n("As in your region"), "°C", "°F"] }
        QQC.Label { Kirigami.FormData.label: i18n("Source:"); text: "<a href='https://open-meteo.com/'>Open-Meteo.com</a> (CC BY 4.0)"; onLinkActivated: l => Qt.openUrlExternally(l) }
        QQC.Label { text: i18n("Only the coordinates of the chosen place are sent there."); wrapMode: Text.Wrap; opacity: 0.7 }
    }
}
