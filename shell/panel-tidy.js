// Keeps the two panels of a layout apart.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
//
// `yaprak` puts `var LAYOUT = "adalar" | "ust-sol" | "ust-alt";` in front of this script and runs it until the printed
// number (length of the status panel) no longer changes. It can run at any time: when a layout is new, after an update,
// and after the thickness changed. Panels that were set to full length by hand are left alone.
var u = gridUnit, apps = null, status_ = null, all = panels(), i;
function has(p, re) { return p.widgets().some(function (w) { return re.test(w.type); }); }
for (i = 0; i < all.length; i++) if (!apps && has(all[i], /icontasks|taskmanager/)) apps = all[i];
var edge = LAYOUT === "adalar" ? "bottom" : "top";
for (i = 0; apps && i < all.length; i++) if (all[i].id !== apps.id && all[i].screen === apps.screen && all[i].location === edge) status_ = all[i];
if (apps && status_ && apps.lengthMode !== "fill") {
    var g = screenGeometry(apps.screen), side = apps.location === "left" || apps.location === "right";
    // a flexible spacer stretches a fitting panel across the whole screen: park it at zero width
    [apps, status_].forEach(function (p) {
        if (p.lengthMode === "fill") return;
        p.widgets().forEach(function (w) {
            if (!/panelspacer/.test(w.type)) return;
            w.currentConfigGroup = ["General"];
            if (String(w.readConfig("expanding", true)) === "false") return;
            w.writeConfig("expanding", false); w.writeConfig("length", 0); w.writeConfig("yaprakPark", "1"); w.reloadConfig();
        });
    });
    function limit(p, most) {
        if (p.lengthMode !== "custom") { p.minimumLength = p.height; p.maximumLength = most; p.lengthMode = "custom"; }
        if (p.maximumLength !== most) p.maximumLength = most;
    }
    if (side) limit(apps, g.height - status_.height - (status_.floating ? 3 : 2) * u);
    else if (LAYOUT === "ust-alt") limit(apps, g.width);
    else if (status_.lengthMode !== "fill") {
        limit(status_, Math.floor(g.width * 0.4));
        limit(apps, Math.max(Math.floor(g.width / 3), g.width - Math.min(status_.length, status_.maximumLength) - 5 * u));
    }
    print(status_.length);
} else print("none");
