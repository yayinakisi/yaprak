// Places Yaprak's desktop widgets, or takes them away again.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
//
// `yaprak` puts `var DO = "...";` in front:
//   on    add the widgets that are missing          off   remove ours from the desktop and nothing else
//   gone  also remove them from the panels          home  are they all where we put them?
//   take  remove them but print their settings      put   add those in KEEP again
// The last three are for a new panel layout: Plasma keeps the distance to the left edge and cuts off what no longer fits.
var MINE = ["org.yaprak.weather", "org.yaprak.clock", "org.yaprak.media", "org.yaprak.calendar"];
var all = desktops(), panel = panels(), i, j, w, n = 0;
if (DO !== "off" && DO !== "gone") {
    var s = 0; // the screen with the task manager
    for (i = 0; i < panel.length; i++) { w = panel[i].widgets(); for (j = 0; j < w.length; j++) if (/icontasks|taskmanager/.test(w[j].type)) s = panel[i].screen; }
    var d = all.filter(function (x) { return x.screen === s && x.type !== "org.kde.plasma.desktopcontainment_"; })[0] || all[0];
    // what the panels leave free on that screen
    var g = screenGeometry(s), left = 0, top_ = 0, right = 0, bottom = 0, u = gridUnit;
    panel.forEach(function (p) {
        if (p.screen !== s) return;
        var t = p.height + (p.floating ? u : 0);
        if (p.location === "left") left = Math.max(left, t); else if (p.location === "right") right = Math.max(right, t);
        else if (p.location === "top") top_ = Math.max(top_, t); else bottom = Math.max(bottom, t);
    });
    // The desktop aligns widgets to a grid of 16, so all sizes and gaps are multiples of it. Positions count from the corner
    // of the free area, but `geometry` answers with positions on the screen.
    // Two rows in the upper right corner: weather and clock, music and calendar
    var W = g.width - left - right, H = g.height - top_ - bottom, c = 16, k = Math.min(u / 18, W / 720, H / 640);
    function cells(v) { return Math.max(1, Math.round(v * k / c)) * c; }
    var b = 2 * Math.round(cells(224) / 2 / c) * c, a = 2 * Math.round(cells(352) / 2 / c) * c, gap = c, q = (a + b) / 2;
    var x = Math.floor((W - a - b - gap - 2 * c) / c) * c, y = 2 * c;
    var spots = { "org.yaprak.weather": [x, y, a, b], "org.yaprak.clock": [x + a + gap, y, b, b], "org.yaprak.media": [x, y + b + gap, q, q], "org.yaprak.calendar": [x + q + gap, y + b + gap, q, q] };
    var have = {}, keep = {}; all.forEach(function (x) { x.widgets().forEach(function (w) { have[w.type] = w; }); });
    if (DO === "home") MINE.forEach(function (t) {
        if (!have[t]) return; var r = spots[t], o = have[t].geometry;
        if (Math.abs(o.x - left - r[0]) <= 2 * c && Math.abs(o.y - top_ - r[1]) <= 2 * c && Math.abs(o.width - r[2]) <= c && Math.abs(o.height - r[3]) <= c) n++; else n = -9;
    });
    else if (DO === "take") {
        MINE.forEach(function (t) { var w = have[t]; if (!w) return; w.currentConfigGroup = ["General"]; keep[t] = {}; w.configKeys.forEach(function (key) { keep[t][key] = w.readConfig(key); }); w.remove(); });
        print("KEEP " + JSON.stringify(keep));
    } else MINE.forEach(function (t) {
        if (have[t] || DO === "put" && !KEEP[t]) return;
        var r = spots[t], w = d.addWidget(t, r[0], r[1], r[2], r[3]); if (!w) return; n++;
        if (DO === "put") { w.currentConfigGroup = ["General"]; for (var key in KEEP[t]) w.writeConfig(key, KEEP[t][key]); w.reloadConfig(); }
    });
} else (DO === "gone" ? all.concat(panel) : all).forEach(function (x) { x.widgets().forEach(function (w) { if (MINE.indexOf(w.type) >= 0) { w.remove(); n++; } }); });
print("COUNT " + n);
