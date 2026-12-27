// Yaprak for VS Code, Cursor and VSCodium: the editor follows the color and the day/night mode of the desktop.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: MIT
//
// Reads one line of ~/.config/kdeglobals (the name of the global theme) and sets `workbench.colorTheme`. No network, no
// other files. If you choose a theme that is not Yaprak, the extension leaves it alone until you choose Yaprak again.
const vscode = require('vscode'), fs = require('fs'), os = require('os'), path = require('path');
const NAMES = require('./names.json');   // "mercan.gece" -> "Yaprak Coral Night"
const conf = path.join(os.homedir(), '.config'), state = path.join(os.homedir(), '.local/share/yaprak');

function desktopTheme() {
    let text; try { text = fs.readFileSync(path.join(conf, 'kdeglobals'), 'utf8'); } catch { return null; }
    let inKde = false;
    for (const line of text.split('\n')) {
        if (line.startsWith('[')) inKde = line.trim() === '[KDE]';
        else if (inKde) { const m = /^LookAndFeelPackage=org\.yaprak\.([a-z]+\.[a-z]+)\s*$/.exec(line); if (m) return NAMES[m[1]] || null; }
    }
    return null;
}
function activate(context) {
    const theme = () => vscode.workspace.getConfiguration('workbench').get('colorTheme');
    const mine = name => typeof name === 'string' && name.startsWith('Yaprak ');
    // `yaprak editors on` leaves a new number here, so switching it off and on again starts from the beginning
    const start = () => { try { return fs.readFileSync(path.join(state, 'editor/baslangic'), 'utf8').trim(); } catch { return 'by hand'; } };
    let last = 0, timer;
    async function follow() {
        if (!vscode.workspace.getConfiguration('yaprak').get('followDesktop')) return;
        const want = desktopTheme(), now = theme(), from = start(), first = context.globalState.get('started') !== from;
        if (!want || (!first && !mine(now))) return;
        if (first) {   // remember what was there, for `yaprak editor off`
            await context.globalState.update('started', from);
            if (!mine(now)) try { fs.mkdirSync(path.join(state, 'editor'), { recursive: true });
                const own = vscode.workspace.getConfiguration('workbench').inspect('colorTheme').globalValue ?? '';
                fs.writeFileSync(path.join(state, 'editor', 'onceki-' + vscode.env.appName.replace(/[^A-Za-z0-9]+/g, '-')), own + '\n'); } catch { /* only a convenience */ }
        }
        if (now !== want) await vscode.workspace.getConfiguration('workbench').update('colorTheme', want, vscode.ConfigurationTarget.Global);
    }
    const soon = () => { clearTimeout(timer); timer = setTimeout(follow, 500); };
    // KDE replaces the file instead of writing into it, so the folder is watched
    try { const w = fs.watch(conf, (_, file) => { if (file === 'kdeglobals') soon(); }); w.on('error', () => {}); context.subscriptions.push({ dispose: () => w.close() }); } catch { /* no folder, no KDE */ }
    // new own color: the editor reads theme files only once per window
    const own = path.join(state, 'ozel.json');
    try { last = fs.statSync(own).mtimeMs; } catch { /* no own color yet */ }
    fs.watchFile(own, { interval: 4000 }, s => {
        if (!s.mtimeMs || s.mtimeMs === last) return; last = s.mtimeMs;
        if (!/Your Color/.test(desktopTheme() || '')) return;
        const tr = vscode.env.language.startsWith('tr'), go = tr ? 'Pencereyi Yenile' : 'Reload Window';
        vscode.window.showInformationMessage(tr ? 'Kendi rengin değişti. Editörde görmek için pencereyi yenile.' : 'Your own color has changed. Reload the window to see it here.', go).then(x => { if (x === go) vscode.commands.executeCommand('workbench.action.reloadWindow'); });
    });
    context.subscriptions.push({ dispose: () => fs.unwatchFile(own) }, vscode.workspace.onDidChangeConfiguration(e => { if (e.affectsConfiguration('yaprak.followDesktop')) soon(); }));
    follow();
}
module.exports = { activate, deactivate() {} };
