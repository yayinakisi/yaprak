// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtQuick.Dialogs as Pencereler
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import "Renkler.js" as Renkler

KCM.SimpleKCM {
    id: sayfa
    readonly property var d: kcm.durum
    readonly property bool kendi: String(d.renk).startsWith("ozel")
    readonly property var renk: Renkler.liste.find(r => r.id === d.renk) ?? (kendi && d.ozel ? d.ozel : Renkler.liste[0])
    readonly property var tonlar: renk[d.mod === "gece" ? "gece" : "gunduz"]
    readonly property bool bos: !kcm.mesgul && kcm.kurulu
    property string bekleyen: ""   // the layout the move question is about

    function uygula(...s) { kcm.calistir(s) }

    Connections {
        target: kcm
        function onBitti(secenekler, oldu) {
            if (oldu && secenekler[0] === "kaldir") kaldirildi.acik = true
        }
    }

    leftPadding: Kirigami.Units.gridUnit
    rightPadding: Kirigami.Units.gridUnit
    topPadding: Kirigami.Units.gridUnit

    QQC2.ProgressBar { // on the page's top edge, without pushing the layout
        parent: sayfa; z: 100; anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: sayfa.header.visible ? sayfa.header.height : 0 }
        indeterminate: true; visible: kcm.mesgul; Accessible.name: i18n("Applying")
    }
    header: ColumnLayout {
        spacing: 0
        visible: kcm.hata.length > 0 || kaldirildi.acik || !kcm.kurulu || (!sayfa.d.acik && !kcm.mesgul)
        Kirigami.InlineMessage { Layout.fillWidth: true; Layout.margins: visible ? Kirigami.Units.smallSpacing : 0; visible: kcm.hata.length > 0; type: Kirigami.MessageType.Error; text: kcm.hata }
        Kirigami.InlineMessage { id: kaldirildi; property bool acik: false; Layout.fillWidth: true; Layout.margins: visible ? Kirigami.Units.smallSpacing : 0; visible: acik; type: Kirigami.MessageType.Positive; text: i18n("Yaprak was removed and your old settings are back. Log out and back in once so that everything settles.") }
        Kirigami.InlineMessage { Layout.fillWidth: true; Layout.margins: visible ? Kirigami.Units.smallSpacing : 0; visible: !kcm.kurulu && !kaldirildi.acik; type: Kirigami.MessageType.Warning; text: i18n("The “yaprak” command was not found. Run install.sh from the installation folder again.") }
        Kirigami.InlineMessage { Layout.fillWidth: true; Layout.margins: visible ? Kirigami.Units.smallSpacing : 0; visible: kcm.kurulu && !sayfa.d.acik && !kcm.mesgul; type: Kirigami.MessageType.Information; text: i18n("Another theme is active right now. Click a color to switch to Yaprak.") }
    }

    component Baslik: ColumnLayout {
        property alias text: b.text
        property alias aciklama: a.text
        Layout.fillWidth: true
        Layout.topMargin: Kirigami.Units.largeSpacing
        spacing: 0
        Kirigami.Heading { id: b; level: 2; Layout.fillWidth: true; Accessible.role: Accessible.Heading }
        QQC2.Label { id: a; visible: text.length > 0; Layout.fillWidth: true; wrapMode: Text.WordWrap; opacity: 0.75 }
    }

    ColumnLayout {
        spacing: Kirigami.Units.largeSpacing
        enabled: sayfa.bos

        // ---- color ----
        Baslik { text: i18n("Color"); Layout.topMargin: 0 }
        Flow {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: Renkler.liste
                Kart {
                    id: rk
                    required property var modelData
                    readonly property var ton: modelData[sayfa.d.mod === "gece" ? "gece" : "gunduz"]
                    text: i18n(modelData.ad); secili: sayfa.d.renk === modelData.id
                    cizimEni: Kirigami.Units.gridUnit * 5; cizimBoyu: Kirigami.Units.gridUnit * 3
                    onClicked: if (!secili) sayfa.uygula(modelData.id)
                    Yaprak { anchors.fill: parent; buyuk: 17; kucuk: 3; ters: rk.secili; color: rk.ton.vurgu }
                    Yaprak {
                        width: parent.width * .42; height: parent.height * .56; anchors { right: parent.right; bottom: parent.bottom }
                        buyuk: 11; kucuk: 2; ters: rk.secili; color: rk.ton.baslik
                    }
                    Kirigami.Icon { visible: rk.secili; source: "checkmark"; isMask: true; color: rk.ton.ustu; x: 8; y: 7; width: Kirigami.Units.iconSizes.small; height: width }
                }
            }
            Kart { // the family made from the user's own color, once there is one
                id: ok
                visible: !!sayfa.d.ozel
                readonly property var ton: sayfa.d.ozel?.[sayfa.d.mod === "gece" ? "gece" : "gunduz"] ?? ({ vurgu: "gray", baslik: "gray", ustu: "white" })
                text: i18n("Your Color"); secili: sayfa.kendi
                cizimEni: Kirigami.Units.gridUnit * 5; cizimBoyu: Kirigami.Units.gridUnit * 3
                onClicked: if (!secili) sayfa.uygula("ozel")
                Yaprak { anchors.fill: parent; buyuk: 17; kucuk: 3; ters: ok.secili; color: ok.ton.vurgu }
                Yaprak { width: parent.width * .42; height: parent.height * .56; anchors { right: parent.right; bottom: parent.bottom } buyuk: 11; kucuk: 2; ters: ok.secili; color: ok.ton.baslik }
                Kirigami.Icon { visible: ok.secili; source: "checkmark"; isMask: true; color: ok.ton.ustu; x: 8; y: 7; width: Kirigami.Units.iconSizes.small; height: width }
            }
        }
        Flow {
            Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
            QQC2.Button {
                text: i18n("Choose Your Own Color…")
                icon.name: "color-picker"
                onClicked: {
                    // The native dialog updates selectedColor even when the user cancels.
                    secici.selectedColor = sayfa.d.ozel?.renk ?? sayfa.tonlar.vurgu
                    secici.open()
                }
            }
            QQC2.Button { text: i18n("Take It from My Wallpaper"); icon.name: "preferences-desktop-wallpaper"; onClicked: sayfa.uygula("renk", "duvar") }
        }

        // ---- day and night ----
        Baslik { text: i18n("Day and night") }
        Flow {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing
            Kart {
                text: i18n("Day"); secili: sayfa.d.acik && !sayfa.d.otomatik && sayfa.d.mod === "gunduz"
                onClicked: if (!secili) sayfa.uygula("gunduz")
                Pencere { anchors.fill: parent; renk: sayfa.renk.gunduz }
            }
            Kart {
                text: i18n("Night"); secili: sayfa.d.acik && !sayfa.d.otomatik && sayfa.d.mod === "gece"
                onClicked: if (!secili) sayfa.uygula("gece")
                Pencere { anchors.fill: parent; renk: sayfa.renk.gece }
            }
            Kart {
                text: i18n("Automatic"); aciklama: i18n("Switches to night at sunset"); secili: sayfa.d.acik && sayfa.d.otomatik
                onClicked: if (!secili) sayfa.uygula("otomatik", "ac")
                Pencere { anchors.fill: parent; renk: sayfa.renk.gunduz }
                Item { x: parent.width / 2; width: parent.width / 2; height: parent.height; clip: true
                    Pencere { x: -parent.width; width: parent.width * 2; height: parent.height; renk: sayfa.renk.gece } }
            }
        }

        // ---- panel ----
        Baslik { text: i18n("Panel layout"); aciklama: i18n("When the layout changes, the panel disappears for a few seconds and comes back in its new place. Your open windows are not affected.") }
        Flow {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: [
                    { id: "sol", ad: i18n("Left"), not: "" }, { id: "sag", ad: i18n("Right"), not: "" }, { id: "alt", ad: i18n("Bottom"), not: "" }, { id: "ust", ad: i18n("Top"), not: "" },
                    { id: "ust-alt", ad: i18n("Top and bottom"), not: i18n("Notifications on top, apps at the bottom") },
                    { id: "ust-sol", ad: i18n("Top and left"), not: i18n("Notifications on top, apps on the left") },
                    { id: "adalar", ad: i18n("Islands"), not: i18n("Two small separate panels at the bottom") }
                ]
                Kart {
                    required property var modelData
                    text: modelData.ad; aciklama: modelData.not; secili: sayfa.d.duzen === modelData.id
                    onClicked: { sayfa.bekleyen = modelData.id; tasiSorusu.open() }
                    Ekran { anchors.fill: parent; duzen: modelData.id; renk: sayfa.tonlar }
                }
            }
        }
        GridLayout {
            columns: 2; columnSpacing: Kirigami.Units.largeSpacing; rowSpacing: Kirigami.Units.smallSpacing
            QQC2.Label { text: i18n("Detached from the edge:"); Layout.alignment: Qt.AlignRight }
            QQC2.Switch { id: yuzen; checked: sayfa.d.yuzen; text: checked ? i18n("Panel floats") : i18n("Panel sits on the edge"); onToggled: sayfa.uygula("panel", checked ? "--yuzen" : "--bitisik") }
            QQC2.Label { text: i18n("Hiding:"); Layout.alignment: Qt.AlignRight }
            QQC2.ComboBox {
                Layout.preferredWidth: Kirigami.Units.gridUnit * 15; textRole: "ad"; valueRole: "id"
                model: [{ id: "none", ad: i18n("Always visible"), s: "hayir" }, { id: "dodgewindows", ad: i18n("Dodges windows"), s: "cekil" }, { id: "autohide", ad: i18n("Hidden until you reach the edge"), s: "gizlen" }]
                currentIndex: Math.max(0, model.findIndex(x => x.id === sayfa.d.gizle))
                onActivated: i => sayfa.uygula("panel", "--gizle=" + model[i].s)
            }
            QQC2.Label { text: i18n("Thickness:"); Layout.alignment: Qt.AlignRight }
            QQC2.ComboBox {
                Layout.preferredWidth: Kirigami.Units.gridUnit * 15; textRole: "ad"; valueRole: "id"
                model: [{ id: "ince", ad: i18n("Thin") }, { id: "normal", ad: i18n("Normal") }, { id: "kalin", ad: i18n("Thick") }]
                currentIndex: Math.max(0, model.findIndex(x => x.id === sayfa.d.kalinlik))
                onActivated: i => sayfa.uygula("panel", "--" + model[i].id)
            }
        }
        Flow {
            Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
            QQC2.Button { text: i18n("Undo last panel change"); icon.name: "edit-undo"; enabled: sayfa.d.geriAl; onClicked: sayfa.uygula("panel", "geri-al") }
            QQC2.Button { text: i18n("Go back to my panel from before Yaprak"); icon.name: "document-revert"; enabled: sayfa.d.eskiPanel; onClicked: eskiPanelSorusu.open() }
        }

        // ---- parts ----
        Baslik { text: i18n("What should be Yaprak?"); aciklama: i18n("A part you turn off goes back to how it was before Yaprak.") }
        GridLayout {
            columns: 1; rowSpacing: 0
            Repeater {
                model: [{ id: "simge", ad: i18n("Icons") }, { id: "karo", ad: i18n("Icons of other applications: seat them on a leaf") }, { id: "gtk", ad: i18n("Shapes in GTK applications such as GIMP and Inkscape") }, { id: "imlec", ad: i18n("Mouse cursor") }, { id: "yazi", ad: i18n("Font") }, { id: "duvar", ad: i18n("Wallpaper and lock screen picture") }, { id: "hareket", ad: i18n("Window open and close motion") }, { id: "ses", ad: i18n("Notification and system sounds") }, { id: "menu", ad: i18n("Launcher; your favorites stay the same") }, { id: "parca", ad: i18n("Clock, calendar, weather and music on the desktop") }, { id: "editor", ad: i18n("VS Code, Cursor, VSCodium and Windsurf") }]
                QQC2.Switch { required property var modelData; text: modelData.ad; checked: sayfa.d[modelData.id] ?? false; enabled: modelData.id !== "karo" || (sayfa.d.simge ?? true); onToggled: sayfa.uygula(modelData.id, checked ? "ac" : "kapat") }
            }
        }

        // ---- going back ----
        Baslik { text: i18n("Going back"); aciklama: i18n("Removes Yaprak from your computer. Your old theme, panel, wallpaper and fonts come back.") }
        QQC2.Button { text: i18n("Remove Yaprak and Restore My Settings…"); icon.name: "edit-delete"; onClicked: kaldirSorusu.open() }
        Item { Layout.preferredHeight: Kirigami.Units.largeSpacing }
    }

    Pencereler.ColorDialog {
        id: secici
        title: i18n("Choose Your Own Color")
        onAccepted: sayfa.uygula("renk", String(selectedColor).slice(-6))
    }
    Kirigami.PromptDialog {
        id: tasiSorusu
        preferredWidth: Kirigami.Units.gridUnit * 26
        title: i18n("Move the widgets on your panel?")
        subtitle: i18n("Should the widgets on your panel move to the new layout in the same order? If you choose “No”, Yaprak's own arrangement is used; your pinned apps and tray settings are kept either way.")
        standardButtons: Kirigami.Dialog.NoButton
        customFooterActions: [
            Kirigami.Action { text: i18n("Yes, Move Them"); icon.name: "dialog-ok-apply"; onTriggered: { tasiSorusu.close(); sayfa.uygula("panel", sayfa.bekleyen, "--tasi") } },
            Kirigami.Action { text: i18n("No, Use the New Arrangement"); icon.name: "view-refresh"; onTriggered: { tasiSorusu.close(); sayfa.uygula("panel", sayfa.bekleyen, "--yeni") } },
            Kirigami.Action { text: i18n("Cancel"); icon.name: "dialog-cancel"; onTriggered: tasiSorusu.close() }
        ]
    }
    Kirigami.PromptDialog {
        id: eskiPanelSorusu
        preferredWidth: Kirigami.Units.gridUnit * 26
        title: i18n("Go back to your old panel")
        subtitle: i18n("The current panel is replaced by the one you had before installing Yaprak. Colors and icons stay Yaprak. If you change your mind, use “Undo last panel change”.")
        standardButtons: Kirigami.Dialog.NoButton
        customFooterActions: [Kirigami.Action { text: i18n("Restore My Old Panel"); icon.name: "document-revert"; onTriggered: { eskiPanelSorusu.close(); sayfa.uygula("panel", "eski") } }, Kirigami.Action { text: i18n("Cancel"); icon.name: "dialog-cancel"; onTriggered: eskiPanelSorusu.close() }]
    }
    Kirigami.PromptDialog {
        id: kaldirSorusu
        preferredWidth: Kirigami.Units.gridUnit * 26
        title: i18n("Remove Yaprak?")
        subtitle: i18n("All Yaprak files are deleted and your settings from before the installation come back. To use it again you will need to run install.sh again.")
        dialogType: Kirigami.PromptDialog.Warning
        standardButtons: Kirigami.Dialog.NoButton
        customFooterActions: [Kirigami.Action { text: i18n("Remove and Restore"); icon.name: "edit-delete"; onTriggered: { kaldirSorusu.close(); sayfa.uygula("kaldir") } }, Kirigami.Action { text: i18n("Cancel"); icon.name: "dialog-cancel"; onTriggered: kaldirSorusu.close() }]
    }
}
