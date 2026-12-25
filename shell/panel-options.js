// Changes only how the existing panels look and behave.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
// A = { yuzen, gizle, oran }   (floating, hiding, thickness factor)
panels().forEach(function (p) {
    var apps = p.widgets().some(function (w) { return /kickoff|kicker|launch|icontasks|taskmanager/i.test(w.type); });
    p.floating = A.yuzen;
    if (apps) p.hiding = A.gizle;
    if (A.oran !== 1) p.height = 2 * Math.round(p.height * A.oran / 2);
});
print("DONE\n");
