// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// The leaf: two round corners on one diagonal, two crisp ones on the other. "turned" flips it.
Rectangle {
    property bool turned: false
    property real round: Math.min(width, height) * 0.4
    property real crisp: Math.max(1.5, round * 0.14)
    property int turnTime: Kirigami.Units.shortDuration * 1.6
    topLeftRadius: turned ? crisp : round
    bottomRightRadius: turned ? crisp : round
    topRightRadius: turned ? round : crisp
    bottomLeftRadius: turned ? round : crisp
    antialiasing: true
    Behavior on topLeftRadius { NumberAnimation { duration: turnTime; easing.type: Easing.OutCubic } }
    Behavior on bottomRightRadius { NumberAnimation { duration: turnTime; easing.type: Easing.OutCubic } }
    Behavior on topRightRadius { NumberAnimation { duration: turnTime; easing.type: Easing.OutCubic } }
    Behavior on bottomLeftRadius { NumberAnimation { duration: turnTime; easing.type: Easing.OutCubic } }
}
