// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Controls as QQC
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami
KCM.SimpleKCM {
    property alias cfg_bigLeaf: big.checked
    property alias cfg_showRecent: recent.checked
    Kirigami.FormLayout {
        QQC.CheckBox { id: big; Kirigami.FormData.label: i18n("Favorites:"); text: i18n("Show the first one as a big leaf") }
        QQC.CheckBox { id: recent; Kirigami.FormData.label: i18n("Below them:"); text: i18n("Recently used files and applications") }
    }
}
