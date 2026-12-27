// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: Plasmoid.formFactor === PlasmaCore.Types.Planar ? fullRepresentation : null
    readonly property string place: Plasmoid.configuration.place
    readonly property bool fahrenheit: Plasmoid.configuration.unit === 2 || (Plasmoid.configuration.unit === 0 && Qt.locale().measurementSystem === Locale.ImperialUSSystem)
    property var data_: null         // last answer
    property bool failed: false
    property double fetched: 0
    readonly property string forecastServer: "https://api.open-meteo.com"
    readonly property string searchServer: "https://geocoding-api.open-meteo.com"
    toolTipMainText: place || i18n("Weather")
    toolTipSubText: data_ ? words(data_.current.weather_code) + ", " + degrees(data_.current.temperature_2m) + "\n" + "Open-Meteo.com" : ""

    function degrees(v) { return Math.round(v) + "°" }
    function kind(code) {
        if (code <= 1) return "clear"; if (code === 2) return "partly"; if (code === 3) return "cloud"; if (code <= 48) return "fog"; if (code <= 57) return "drizzle"
        if (code <= 67 || (code >= 80 && code <= 82)) return "rain"; if (code <= 77 || code === 85 || code === 86) return "snow"; return "storm"
    }
    function words(code) {
        switch (code) {
        case 0: return i18n("Clear"); case 1: return i18n("Mostly clear"); case 2: return i18n("Partly cloudy"); case 3: return i18n("Overcast"); case 45: case 48: return i18n("Fog")
        case 51: case 53: case 55: return i18n("Drizzle"); case 56: case 57: case 66: case 67: return i18n("Freezing rain"); case 61: return i18n("Light rain"); case 63: return i18n("Rain"); case 65: return i18n("Heavy rain")
        case 71: return i18n("Light snow"); case 73: case 77: return i18n("Snow"); case 75: return i18n("Heavy snow"); case 80: case 81: return i18n("Showers"); case 82: return i18n("Heavy showers"); case 85: case 86: return i18n("Snow showers")
        case 95: return i18n("Thunderstorm"); case 96: case 99: return i18n("Thunderstorm with hail")
        }
        return ""
    }
    function get(url, done, wrong) {
        const r = new XMLHttpRequest()
        r.timeout = 20000
        r.onreadystatechange = () => {
            if (r.readyState !== XMLHttpRequest.DONE) return
            let o = null
            if (r.status === 200) try { o = JSON.parse(r.responseText) } catch (e) {}
            o ? done(o) : wrong()
        }
        r.open("GET", url); r.send()
    }
    function refresh() {
        if (!place) { data_ = null; return }
        const at = place, c = Plasmoid.configuration
        get(forecastServer + "/v1/forecast?latitude=" + c.latitude.toFixed(3) + "&longitude=" + c.longitude.toFixed(3) + "&current=temperature_2m,apparent_temperature,is_day,weather_code"
            + "&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=5" + (fahrenheit ? "&temperature_unit=fahrenheit" : ""),
            o => { if (at !== root.place || !o.current || !o.daily) return; root.data_ = o; root.failed = false; root.fetched = Date.now(); again.interval = 30 * 60000; again.restart() },
            () => { again.interval = root.failed ? Math.min(again.interval * 2, 15 * 60000) : 2 * 60000; root.failed = true; again.restart() })
    }
    onPlaceChanged: { data_ = null; Qt.callLater(refresh) }
    onFahrenheitChanged: Qt.callLater(refresh)
    Component.onCompleted: Qt.callLater(refresh)
    Timer { id: again; interval: 30 * 60000; running: true; onTriggered: root.refresh() }
    // after the computer has slept, the half hour may be long over
    Timer { interval: 60000; running: root.place !== ""; repeat: true; onTriggered: if (Date.now() - root.fetched > 40 * 60000 && !root.failed) root.refresh() }

    compactRepresentation: MouseArea {
        Layout.minimumWidth: Plasmoid.formFactor === PlasmaCore.Types.Horizontal ? row.implicitWidth + Kirigami.Units.smallSpacing * 2 : -1
        id: small
        readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        Layout.minimumHeight: vertical ? row.implicitHeight + Kirigami.Units.smallSpacing : -1
        onClicked: root.expanded = !root.expanded
        GridLayout {
            id: row
            anchors.centerIn: parent
            flow: small.vertical ? GridLayout.TopToBottom : GridLayout.LeftToRight
            rows: small.vertical ? 2 : 1; rowSpacing: 0; columnSpacing: Kirigami.Units.smallSpacing
            Glyph { Layout.preferredWidth: Math.min(Kirigami.Units.iconSizes.medium, small.vertical ? small.width * 0.7 : small.height * 0.7); Layout.preferredHeight: Layout.preferredWidth; kind: root.data_ ? root.kind(root.data_.current.weather_code) : "partly"; night: root.data_ ? !root.data_.current.is_day : false }
            PC.Label { visible: root.data_ !== null; Layout.alignment: Qt.AlignCenter; text: root.data_ ? root.degrees(root.data_.current.temperature_2m) : "" }
        }
    }

    fullRepresentation: Item {
        id: face
        Layout.minimumWidth: Kirigami.Units.gridUnit * 13
        Layout.minimumHeight: Kirigami.Units.gridUnit * 8
        Layout.preferredWidth: Kirigami.Units.gridUnit * 19
        Layout.preferredHeight: Kirigami.Units.gridUnit * 12
        readonly property real u: Math.min(width / 166, height / 100)
        component Txt: PC.Label { textFormat: Text.PlainText; renderType: Text.QtRendering; elide: Text.ElideRight; color: sheet.ink }
        Sheet { id: sheet; bare: Plasmoid.formFactor !== PlasmaCore.Types.Planar; anchors.fill: parent; round: face.u * 26 }

        // ---- a place is known ----
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: face.u * 8
            visible: root.place !== ""
            spacing: face.u * 3
            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: face.u * 4
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0
                    Txt { Layout.fillWidth: true; leftPadding: face.u * 4; text: root.place; font.pixelSize: face.u * 7.4; font.weight: 600 }
                    Txt { leftPadding: face.u * 3; topPadding: -face.u * 3; text: root.data_ ? root.degrees(root.data_.current.temperature_2m) : "–"; font.pixelSize: face.u * 31; font.weight: 700; font.letterSpacing: -face.u }
                    Txt { Layout.fillWidth: true; leftPadding: face.u * 4; topPadding: -face.u * 3
                        text: root.data_ ? root.words(root.data_.current.weather_code) + "  ·  " + i18n("feels like %1", root.degrees(root.data_.current.apparent_temperature)) : root.failed ? i18n("No connection; trying again soon") : i18n("Asking for the weather…")
                        color: sheet.quiet; font.pixelSize: face.u * 6.4 }
                }
                Glyph { Layout.preferredWidth: face.u * 44; Layout.preferredHeight: face.u * 44; Layout.alignment: Qt.AlignVCenter; visible: root.data_ !== null; kind: root.data_ ? root.kind(root.data_.current.weather_code) : "clear"; night: root.data_ ? !root.data_.current.is_day : false }
            }
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: face.u * 32
                visible: root.data_ !== null
                spacing: face.u * 2.4
                Repeater {
                    model: root.data_ ? root.data_.daily.time.length : 0
                    Leaf {
                        id: day
                        required property int index
                        readonly property var d: root.data_.daily
                        Layout.fillWidth: true; Layout.fillHeight: true
                        Layout.preferredWidth: 1
                        round: face.u * 9
                        turned: index % 2 === 1
                        color: Qt.alpha(sheet.ink, index === 0 ? 0.13 : 0.06)
                        Column {
                            anchors.centerIn: parent
                            spacing: face.u * 1.2
                            Txt { anchors.horizontalCenter: parent.horizontalCenter; text: { const p = day.d.time[day.index].split("-"); return new Date(p[0], p[1] - 1, p[2]).toLocaleDateString(Qt.locale(), "ddd") } font.pixelSize: face.u * 5.6; font.weight: 600; color: sheet.quiet }
                            Glyph { anchors.horizontalCenter: parent.horizontalCenter; width: face.u * 11; height: width; kind: root.kind(day.d.weather_code[day.index]) }
                            Row { anchors.horizontalCenter: parent.horizontalCenter; spacing: face.u * 1.6
                                Txt { text: root.degrees(day.d.temperature_2m_max[day.index]); font.pixelSize: face.u * 5.8; font.weight: 700 }
                                Txt { text: root.degrees(day.d.temperature_2m_min[day.index]); font.pixelSize: face.u * 5.8; color: sheet.quiet } }
                        }
                    }
                }
            }
        }

        // ---- no place yet: ask for it here ----
        ColumnLayout {
            id: ask
            anchors.fill: parent
            anchors.margins: face.u * 11
            visible: root.place === ""
            spacing: face.u * 4
            property var found: []
            property string state_: ""
            function search() {
                const q = town.text.trim(); if (q.length < 2) return
                state_ = i18n("Searching…"); found = []
                root.get(root.searchServer + "/v1/search?count=4&format=json&language=" + Qt.locale().name.slice(0, 2) + "&name=" + encodeURIComponent(q),
                    o => { ask.found = o.results ?? []; ask.state_ = ask.found.length ? "" : i18n("No such place found") }, () => ask.state_ = i18n("No connection"))
            }
            Txt { text: i18n("Which town?"); font.pixelSize: face.u * 11; font.weight: 700 }
            PC.TextField {
                id: town
                Layout.fillWidth: true
                placeholderText: i18n("Type a name and press Enter")
                onAccepted: ask.search()
                onActiveFocusChanged: Plasmoid.status = activeFocus ? PlasmaCore.Types.AcceptingInputStatus : PlasmaCore.Types.ActiveStatus
            }
            Txt { Layout.fillWidth: true; visible: text !== ""; text: ask.state_; color: sheet.quiet; font.pixelSize: face.u * 6.4 }
            Repeater {
                model: ask.found.slice(0, 3)
                MouseArea {
                    id: hit
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.preferredHeight: face.u * 13
                    hoverEnabled: true
                    Accessible.role: Accessible.Button
                    Accessible.name: line.text
                    onClicked: { const c = Plasmoid.configuration; c.latitude = modelData.latitude; c.longitude = modelData.longitude; town.text = ""; c.place = modelData.name; ask.found = [] }
                    Leaf { anchors.fill: parent; round: face.u * 6; turned: hit.containsMouse; color: hit.containsMouse ? Qt.alpha(Kirigami.Theme.highlightColor, 0.3) : Qt.alpha(sheet.ink, 0.07) }
                    Txt { id: line; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: face.u * 5 } text: [hit.modelData.name, hit.modelData.admin1, hit.modelData.country].filter(x => x).join(", "); font.pixelSize: face.u * 6.4 }
                }
            }
            Item { Layout.fillHeight: true }
            Txt { visible: ask.found.length === 0; text: i18n("Weather data: Open-Meteo.com"); color: sheet.quiet; font.pixelSize: face.u * 5.2 }
        }
    }
}
