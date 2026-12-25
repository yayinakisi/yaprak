// Panel layouts of the Yaprak theme for KDE Plasma.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
//
// `yaprak panel …` puts its options in front of this script and hands it to Plasma:
//   var A = { duzen, yuzen, gizle, kalinlik, tasi };   (layout, floating, hiding, thickness, move)
// It builds the new panels and prints, line by line, where the old panels' widgets should go.
// Moving them and deleting the old panels is done by `yaprak` in the config file, so widgets keep
// their ids and with them the launcher favourites, pinned apps and tray settings.
var LAYOUTS = {
    "sol":     [{ edge: "left",   role: "all" }],
    "sag":     [{ edge: "right",  role: "all" }],
    "alt":     [{ edge: "bottom", role: "all", thick: 2.7 }],
    "ust":     [{ edge: "top",    role: "all", thick: 2.5 }],
    "ust-alt": [{ edge: "bottom", role: "apps", align: "center", thick: 3.0 }, { edge: "top", role: "status", thick: 1.8 }],
    "ust-sol": [{ edge: "left",   role: "apps", align: "center" }, { edge: "top", role: "status", thick: 1.8 }],
    "adalar":  [{ edge: "bottom", role: "apps", align: "left", thick: 2.8 }, { edge: "bottom", role: "status", align: "right", thick: 2.8 }]
};
// Yaprak's own arrangement. "|" is a flexible spacer that separates the two ends
var ARRANGEMENT = {
    "all": ["kickoff", "pager", "icontasks", "marginsseparator", "systemtray", "digitalclock", "showdesktop"],
    "apps": ["kickoff", "icontasks"],
    "status": ["digitalclock", "|", "pager", "|", "systemtray", "showdesktop"],
    "island": ["pager", "systemtray", "digitalclock", "showdesktop"]
};
var P = "org.kde.plasma.";
function isAppWidget(t) { return /kickoff|kicker|launch|menu|taskmanager|icontasks|windowlist|trash|\.icon$/i.test(t) && !/appmenu/.test(t); }
function isTasks(t) { return /icontasks|taskmanager/.test(t); }
function isLauncher(t) { return /kickoff|kicker|launch|simplemenu/i.test(t); }

function widgetsInOrder(panel) { // the panel's widgets in the order they appear
    var w = panel.widgets(), m = {}, s = [], i;
    for (i = 0; i < w.length; i++) m[w[i].id] = w[i];
    panel.currentConfigGroup = ["General"];
    var o = String(panel.readConfig("AppletOrder", "")).split(";");
    for (i = 0; i < o.length; i++) if (m[o[i]]) { s.push(m[o[i]]); delete m[o[i]]; }
    for (i = 0; i < w.length; i++) if (m[w[i].id]) s.push(w[i]);
    return s.map(function (x) {
        x.currentConfigGroup = ["General"];
        return { w: x, id: x.id, type: x.type, panel: panel.id, ours: String(x.readConfig("yaprak", "")) === "1" };
    });
}

// Only the panels on the screen that holds the task manager change; other screens are left alone
var all = panels(), screen_ = 0, found = false, i, j;
for (i = 0; i < all.length && !found; i++) {
    var ww = all[i].widgets();
    for (j = 0; j < ww.length; j++) if (isTasks(ww[j].type)) { screen_ = all[i].screen; found = true; }
}
var oldPanels = all.filter(function (p) { return p.screen === screen_; }), stock = [];
oldPanels.sort(function (a, b) { // the panel with launcher and tasks first
    var f = function (p) { return p.widgets().some(function (w) { return isLauncher(w.type) || isTasks(w.type); }) ? 0 : 1; };
    return f(a) - f(b) || a.id - b.id;
});
oldPanels.forEach(function (p) { stock = stock.concat(widgetsInOrder(p)); });
stock = stock.filter(function (a) { return !a.ours; });

var factor = { ince: 0.82, normal: 1, kalin: 1.22 }[A.kalinlik] || 1;
var built = [];
try {
LAYOUTS[A.duzen].forEach(function (d) {
    var p = new Panel, order = [];
    built.push(p);
    if (p.screen !== screen_) p.screen = screen_;
    p.location = d.edge;
    p.height = 2 * Math.ceil(gridUnit * (d.thick || 3.2) * factor / 2);
    if (d.align) { p.alignment = d.align; p.lengthMode = "fit"; } else p.lengthMode = "fill";
    p.floating = A.yuzen;
    // with two panels only the one with the apps hides; clock and notifications stay visible
    p.hiding = d.role === "status" ? "none" : A.gizle;
    function add(t) { var w = p.addWidget(P + t); order.push(w.id); return w; }
    function spacer() { var w = add("panelspacer"); w.currentConfigGroup = ["General"]; w.writeConfig("yaprak", "1"); }
    function take(a) { order.push(a.id); a.gone = true; print("MOVE " + a.id + " " + a.panel + " " + p.id + "\n"); }
    if (A.tasi && stock.length) {
        var moved = stock.filter(function (a) { return !a.gone && (d.role === "all" || (d.role === "apps") === isAppWidget(a.type)); });
        if (d.role === "status" && !d.align && !moved.some(function (a) { return /panelspacer/.test(a.type); })) spacer();
        moved.forEach(take);
        if (d.role === "apps" && !order.length) { add("kickoff"); add("icontasks"); }
        if (d.role === "status" && !moved.length) { add("systemtray"); add("digitalclock"); }
    } else {
        ARRANGEMENT[d.role === "status" && d.align ? "island" : d.role].forEach(function (t) {
            if (t === "|") return spacer();
            var a = stock.filter(function (x) {
                return !x.gone && (x.type === P + t || (t === "icontasks" && isTasks(x.type)) || (t === "kickoff" && isLauncher(x.type)));
            })[0];
            var w = a ? a.w : null;
            if (a) take(a); else w = add(t);
            if (t === "digitalclock") { // thin top bar: date beside the time; elsewhere let the clock decide
                w.currentConfigGroup = ["Appearance"];
                w.writeConfig("dateDisplayFormat", d.role === "status" && !d.align ? 1 : 0);
            }
        });
    }
    print("ORDER " + p.id + " " + order.join(";") + "\n");
});
oldPanels.forEach(function (p) { print("OLD " + p.id + "\n"); });
} catch (e) { // do not leave half-built panels behind
    built.forEach(function (p) { p.remove(); });
    print("ERROR " + e + "\n");
}
