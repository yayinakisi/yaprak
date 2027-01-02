# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Global themes, splash, window switcher, open/close animation."""
import hashlib,os,json,shutil
from palette import *
SPLASH='''/*
    SPDX-License-Identifier: GPL-2.0-or-later
    The leaf turns once per start-up stage: round corners move to the other diagonal.
*/
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    property int stage
    readonly property bool turned: stage % 2 === 1
    readonly property int turn: Math.max(1, Kirigami.Units.veryLongDuration)
    color: "@BG@"

    onStageChanged: if (stage === 1) intro.start()

    component Leaf: Rectangle {
        property bool turned: root.turned
        property real big: width * 0.46
        property real small: width * 0.05
        topLeftRadius: turned ? small : big
        bottomRightRadius: turned ? small : big
        topRightRadius: turned ? big : small
        bottomLeftRadius: turned ? big : small
        Behavior on topLeftRadius { NumberAnimation { duration: root.turn; easing.type: Easing.InOutCubic } }
        Behavior on bottomRightRadius { NumberAnimation { duration: root.turn; easing.type: Easing.InOutCubic } }
        Behavior on topRightRadius { NumberAnimation { duration: root.turn; easing.type: Easing.InOutCubic } }
        Behavior on bottomLeftRadius { NumberAnimation { duration: root.turn; easing.type: Easing.InOutCubic } }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Leaf {
            anchors.centerIn: mark
            width: Math.round(mark.width * 2.1); height: width
            color: "@SOFT@"
            turned: !root.turned
        }
        Leaf {
            id: mark
            anchors.centerIn: parent
            width: Kirigami.Units.gridUnit * 7; height: width
            color: "@ACC@"
            Leaf {
                anchors.centerIn: parent
                width: Math.round(parent.width * 0.56); height: width
                color: "@SOFT@"
            }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: mark.y + mark.height * 1.95
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: 6
                Leaf {
                    required property int index
                    width: Kirigami.Units.gridUnit * 0.62; height: width
                    turned: index < root.stage
                    color: index < root.stage ? "@ACC@" : "@LINE@"
                    Behavior on color { ColorAnimation { duration: root.turn } }
                }
            }
        }
    }
    OpacityAnimator { id: intro; target: content; from: 0; to: 1; duration: root.turn; easing.type: Easing.OutCubic }
}
'''
LAYOUT='''// Yaprak: one panel, on the left edge, like the spine of a book.
var panel = new Panel;
panel.location = "left";
panel.height = 2 * Math.ceil(gridUnit * 3.2 / 2);
panel.lengthMode = "fill";
panel.floating = false;
panel.hiding = "none";

var menu = panel.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "start-here-kde");

panel.addWidget("org.kde.plasma.pager");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("iconSpacing", 1);

panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");
var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "d MMM");
panel.addWidget("org.kde.plasma.showdesktop");

var all = desktopsForActivity(currentActivity());
for (var i = 0; i < all.length; i++) {
    all[i].wallpaperPlugin = "org.kde.image";
}
'''
SWITCH='''/*
    SPDX-License-Identifier: GPL-2.0-or-later
    Yaprak window switcher: every window is a leaf, the chosen one has turned.
*/
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami
import org.kde.kwin as KWin

KWin.TabBoxSwitcher {
    id: tabBox
    currentIndex: view.currentIndex

    PlasmaCore.Dialog {
        id: dialog
        location: PlasmaCore.Types.Floating
        visible: tabBox.visible
        flags: Qt.Popup | Qt.X11BypassWindowManagerHint
        x: tabBox.screenGeometry.x + Math.round((tabBox.screenGeometry.width - width) / 2)
        y: tabBox.screenGeometry.y + Math.round((tabBox.screenGeometry.height - height) / 2)

        mainItem: ColumnLayout {
            id: column
            // KWin reuses this dialog. Keep its actual size in sync with the grid.
            width: implicitWidth
            height: implicitHeight
            readonly property int tileW: Kirigami.Units.gridUnit * 12
            readonly property int tileH: Math.round(tileW * 0.62)
            readonly property int gap: Kirigami.Units.largeSpacing
            readonly property int columns: Math.max(1, Math.min(view.count, Math.floor(tabBox.screenGeometry.width * 0.86 / (tileW + gap))))
            readonly property int rows: Math.max(1, Math.ceil(view.count / columns))
            spacing: Kirigami.Units.largeSpacing

            GridView {
                id: view
                Layout.alignment: Qt.AlignHCenter
                Layout.margins: Kirigami.Units.largeSpacing
                Layout.bottomMargin: 0
                Layout.preferredWidth: Math.max(1, column.columns) * cellWidth
                Layout.preferredHeight: Math.min(column.rows * cellHeight, tabBox.screenGeometry.height * 0.72)
                cellWidth: column.tileW + column.gap
                cellHeight: column.tileH + column.gap
                clip: true
                focus: true
                keyNavigationWraps: true
                model: tabBox.model
                currentIndex: tabBox.currentIndex
                Connections {
                    target: tabBox
                    function onCurrentIndexChanged() {
                        view.currentIndex = tabBox.currentIndex;
                        view.positionViewAtIndex(view.currentIndex, GridView.Contain);
                    }
                }

                delegate: Item {
                    id: tile
                    required property int index
                    required property var windowId
                    required property string caption
                    required property var icon
                    readonly property bool current: GridView.isCurrentItem
                    width: view.cellWidth
                    height: view.cellHeight
                    Accessible.name: caption
                    Accessible.role: Accessible.ListItem

                    TapHandler {
                        onTapped: tabBox.noModifierGrab ? tabBox.model.activate(tile.index) : (view.currentIndex = tile.index)
                    }

                    Rectangle {
                        id: leaf
                        readonly property real big: Kirigami.Units.gridUnit
                        readonly property real small: 3
                        anchors.fill: parent
                        anchors.margins: column.gap / 2
                        color: tile.current ? Kirigami.Theme.highlightColor : Qt.alpha(Kirigami.Theme.textColor, 0.08)
                        topLeftRadius: tile.current ? small : big
                        bottomRightRadius: tile.current ? small : big
                        topRightRadius: tile.current ? big : small
                        bottomLeftRadius: tile.current ? big : small
                        Behavior on topLeftRadius { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                        Behavior on bottomRightRadius { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                        Behavior on topRightRadius { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                        Behavior on bottomLeftRadius { NumberAnimation { duration: Kirigami.Units.shortDuration } }

                        KWin.WindowThumbnail {
                            anchors.fill: parent
                            anchors.margins: Kirigami.Units.largeSpacing + 2
                            anchors.bottomMargin: Kirigami.Units.gridUnit * 1.6
                            wId: tile.windowId
                        }
                        Kirigami.Icon {
                            anchors.left: parent.left
                            anchors.bottom: parent.bottom
                            anchors.margins: Kirigami.Units.largeSpacing
                            width: Kirigami.Units.iconSizes.medium
                            height: width
                            source: tile.icon
                        }
                        PlasmaComponents.Label {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom
                            anchors.leftMargin: Kirigami.Units.iconSizes.medium + Kirigami.Units.largeSpacing * 2
                            anchors.rightMargin: Kirigami.Units.largeSpacing
                            anchors.bottomMargin: Kirigami.Units.smallSpacing + 1
                            text: tile.caption
                            elide: Text.ElideRight
                            maximumLineCount: 1
                            textFormat: Text.PlainText
                            font.weight: tile.current ? Font.DemiBold : Font.Normal
                            color: tile.current ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor
                        }
                    }
                }
            }
            PlasmaComponents.Label {
                Layout.alignment: Qt.AlignHCenter
                Layout.margins: Kirigami.Units.gridUnit
                visible: view.count === 0
                text: i18nd("kwin", "No open windows")
            }
            Item { Layout.preferredHeight: 1; Layout.fillWidth: true }
        }

        onSceneGraphError: () => { /* a graphics reset must not take the switcher down */ }
    }
}
'''
# KWin keeps a switcher it has loaded until the session ends. A name made from its text lets an update work at once.
SWITCHER='yaprak-'+hashlib.sha1(SWITCH.encode()).hexdigest()[:6]
EFFECT='''/*
    SPDX-FileCopyrightText: 2018, 2021 Vlad Zahorodnii <vlad.zahorodnii@kde.org>
    SPDX-License-Identifier: GPL-2.0-or-later

    Yaprak open/close: derived from KWin's Scale effect. A window unfolds from
    its accent corner (top left) and folds back into it.
*/
"use strict";

const blacklist = {
    "ksmserver ksmserver": [],
    "ksmserver-logout-greeter ksmserver-logout-greeter": [],
    "ksplashqml ksplashqml": [],
    "spectacle org.kde.spectacle": ["region-editor"],
};

class YaprakEffect {
    constructor() {
        effect.configChanged.connect(this.loadConfig.bind(this));
        effect.animationEnded.connect(this.cleanup.bind(this));
        effects.windowAdded.connect(this.added.bind(this));
        effects.windowClosed.connect(this.closed.bind(this));
        effects.windowDataChanged.connect(this.dataChanged.bind(this));
        this.loadConfig();
    }
    loadConfig() { this.openTime = animationTime(210); this.closeTime = animationTime(150); }
    static wanted(w) {
        if (w.windowClass == "plasmashell plasmashell" || w.windowClass == "plasmashell org.kde.plasmashell") return w.hasDecoration;
        const tags = blacklist[w.windowClass];
        if (tags && (tags.length === 0 || tags.includes(w.tag))) return false;
        if (w.hasDecoration) return true;
        if (w.popupWindow || w.lockScreen || w.outline || !w.managed) return false;
        return w.normalWindow || w.dialog;
    }
    roles(w) { w.setData(Effect.WindowForceBackgroundContrastRole, true); w.setData(Effect.WindowForceBlurRole, true); }
    cleanup(w) { w.setData(Effect.WindowForceBackgroundContrastRole, null); w.setData(Effect.WindowForceBlurRole, null); }
    // scaling is centred, so shift by the lost half to keep the top-left corner still
    static shift(w, s) { return { value1: -w.width * (1 - s) / 2, value2: -w.height * (1 - s) / 2 }; }
    added(w) {
        if (effects.hasActiveFullScreenEffect || !YaprakEffect.wanted(w) || !w.visible || effect.isGrabbed(w, Effect.WindowAddedGrabRole)) return;
        this.roles(w);
        w.yaprakIn = animate({ window: w, curve: QEasingCurve.OutCubic, duration: this.openTime, animations: [
            { type: Effect.Scale, from: 0.9 }, { type: Effect.Translation, from: YaprakEffect.shift(w, 0.9), to: { value1: 0, value2: 0 } }, { type: Effect.Opacity, from: 0 } ] });
    }
    closed(w) {
        if (effects.hasActiveFullScreenEffect || !YaprakEffect.wanted(w) || !w.visible || w.skipsCloseAnimation || effect.isGrabbed(w, Effect.WindowClosedGrabRole)) return;
        if (w.yaprakIn) { cancel(w.yaprakIn); delete w.yaprakIn; }
        this.roles(w);
        w.yaprakOut = animate({ window: w, curve: QEasingCurve.InCubic, duration: this.closeTime, animations: [
            { type: Effect.Scale, to: 0.92 }, { type: Effect.Translation, from: { value1: 0, value2: 0 }, to: YaprakEffect.shift(w, 0.92) }, { type: Effect.Opacity, to: 0 } ] });
    }
    dataChanged(w, role) {
        if (role == Effect.WindowAddedGrabRole && w.yaprakIn && effect.isGrabbed(w, role)) { cancel(w.yaprakIn); delete w.yaprakIn; this.cleanup(w); }
        else if (role == Effect.WindowClosedGrabRole && w.yaprakOut && effect.isGrabbed(w, role)) { cancel(w.yaprakOut); delete w.yaprakOut; this.cleanup(w); }
    }
}
new YaprakEffect();
'''
FONT=lambda pt,w=400:f'Hanken Grotesk,{pt},-1,5,{w},0,0,0,0,0,0,0,0,0,0,1'
def ids(fid,dk): return f"org.yaprak.{fid}.{'gece' if dk else 'gunduz'}"
def J(o,f): json.dump(o,open(f,'w'),ensure_ascii=False,indent=1)
def write(out,previews=None,shared=True):
    for (fid,dk),p in ALL.items():
        r=f'{out}/plasma/look-and-feel/{ids(fid,dk)}'; shutil.rmtree(r,ignore_errors=True); c=f'{r}/contents'
        for d in ('splash','layouts','previews'): os.makedirs(f'{c}/{d}')
        d=ALL[(fid,True)]; s=SPLASH
        for k,v in dict(BG=d['view'],SOFT=mix(d['view'],d['accent'],.14),ACC=d['accent'],LINE=mix(d['view'],d['ink'],.24)).items(): s=s.replace(f'@{k}@',v)
        open(f'{c}/splash/Splash.qml','w').write(s); open(f'{c}/layouts/org.kde.plasma.desktop-layout.js','w').write(LAYOUT)
        cs=f"Yaprak{fid.capitalize()}{'Gece' if dk else 'Gunduz'}"
        DEF=(f'''[kdeglobals][KDE]
widgetStyle=Union
unionStyle=yaprak

[kdeglobals][General]
ColorScheme={cs}
font={FONT(10)}
menuFont={FONT(10)}
toolBarFont={FONT(10)}
smallestReadableFont={FONT(8)}

[kdeglobals][WM]
activeFont={FONT(10,600)}

[kdeglobals][Icons]
Theme={'yaprak-gece' if dk else 'yaprak'}

[plasmarc][Theme]
name=yaprak-{fid}

[Wallpaper]
Image=Yaprak-{fid}-{'gece' if dk else 'gunduz'}

[kcminputrc][Mouse]
cursorTheme=Yaprak

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae.v2
theme=__aurorae__svg__yaprak-{fid}-{'gece' if dk else 'gunduz'}
ButtonsOnLeft=M
ButtonsOnRight=IAX
BorderSize=Normal

[kwinrc][WindowSwitcher]
LayoutName={SWITCHER}

[ksplashrc][KSplash]
Theme={ids(fid,dk)}
''')
        for x in ('defaults','defaults.asil'): open(f'{c}/{x}','w').write(DEF)   # .asil = pristine copy; `yaprak` derives the live file from it when parts are switched off
        en=f"Yaprak {p['en']} {'Night' if dk else 'Day'}"; tr=f"Yaprak {p['tr']} {'Gece' if dk else 'Gündüz'}"
        J({'KPackageStructure':'Plasma/LookAndFeel','KPlugin':{'Authors':[{'Name':'Muse'}],'Category':'','Description':'Leaves that turn when they are on','Description[tr]':'Etkinleşince dönen yapraklar','Id':ids(fid,dk),'License':'GPL-2.0-or-later','Name':en,'Name[tr]':tr,'Version':'1.0.0'},'X-KDE-fallbackPackage':'org.kde.breeze.desktop'},f'{r}/metadata.json')
        if previews:
            for f in ('preview.png','fullscreenpreview.jpg','splash.png'):
                q=f'{previews}/{fid}-{"gece" if dk else "gunduz"}/{f}'
                if os.path.exists(q): shutil.copy(q,f'{c}/previews/{f}')
    if not shared: return
    r=f'{out}/kwin/tabbox/{SWITCHER}'; shutil.rmtree(r,ignore_errors=True); os.makedirs(f'{r}/contents/ui'); open(f'{r}/contents/ui/main.qml','w').write(SWITCH)
    J({'KPackageStructure':'KWin/WindowSwitcher','KPlugin':{'Authors':[{'Name':'Muse'}],'Description':'Windows as leaves; the chosen one turns','Description[tr]':'Pencereler birer yaprak; seçilen döner','Id':SWITCHER,'License':'GPL-2.0-or-later','Name':'Yaprak','Version':'1.0.0'}},f'{r}/metadata.json')
    r=f'{out}/kwin/effects/yaprak'; shutil.rmtree(r,ignore_errors=True); os.makedirs(f'{r}/contents/code'); open(f'{r}/contents/code/main.js','w').write(EFFECT)
    J({'KPackageStructure':'KWin/Effect','KPlugin':{'Authors':[{'Name':'Muse'},{'Name':'Vlad Zahorodnii'}],'Category':'Window Open/Close Animation','Description':'Windows unfold from their accent corner','Description[tr]':'Pencereler renkli köşesinden açılır','EnabledByDefault':False,'Icon':'preferences-system-windows','Id':'yaprak','License':'GPL','Name':'Yaprak','Version':'1.0.0'},'X-KDE-Ordering':61,'X-KWin-Exclusive-Category':'toplevel-open-close-animation','X-Plasma-API':'javascript'},f'{r}/metadata.json')
if __name__=='__main__': write(os.path.abspath('../dist/share'),os.path.abspath('previews'))
