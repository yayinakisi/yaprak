#!/bin/bash
# Installs or updates the Yaprak theme for the current user.
# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
#
#   ./install.sh                                    asks; updates if Yaprak is already installed
#   ./install.sh cherry night --panel=top-bottom    asks nothing
#   ./install.sh turquoise day --no-panel           leaves the panel alone
#
# Writes only below ~/.local and ~/.config. sudo is used for one thing only: installing
# plasma-union and aurorae from Fedora's own repository when they are missing.
set -u
cd "$(dirname "$(readlink -f "$0")")" || exit 1
DATA="${XDG_DATA_HOME:-${HOME:?}/.local/share}"; CONF="${XDG_CONFIG_HOME:-${HOME:?}/.config}"; STATE="$DATA/yaprak"
TR=""; for v in "${LC_ALL:-}" "${LANGUAGE:-}" "${LC_MESSAGES:-}" "${LANG:-}"; do [ -n "$v" ] && { case "$v" in tr*) TR=1;; esac; break; }; done
say() { if [ -n "$TR" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }   # English, Turkish
fail() { say "ERROR: $1" "HATA: $2" >&2; exit 1; }

[ "$(id -u)" = 0 ] && fail "Do not run this with sudo; run it as your own user." "Bunu sudo ile çalıştırma; kendi kullanıcınla çalıştır."
[ -d share/plasma ] || fail "The share folder is missing. This looks like the source tree: run ./build.sh first, or download a release archive." "share klasörü yok. Bu kaynak klasörüne benziyor: önce ./build.sh çalıştır ya da hazır sürüm arşivini indir."
command -v plasma-apply-lookandfeel >/dev/null && command -v kwriteconfig6 >/dev/null || fail "KDE Plasma 6 was not found." "KDE Plasma 6 bulunamadı."
V="$(QT_QPA_PLATFORM=offscreen plasmashell --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)*' | head -1)"
case "$V" in 6.[0-7]|6.[0-7].*|5.*) fail "Plasma $V found. Yaprak needs Plasma 6.8 or newer; please update your system first." "Plasma $V bulundu. Yaprak, Plasma 6.8 ve üstü için; önce sistemini güncelle.";; esac

plugin() { local d; for d in /usr/lib64 /usr/lib /usr/lib/*-linux-gnu; do compgen -G "$d/qt6/plugins/$1" >/dev/null && return 0; done; return 1; }
MISSING=()
plugin 'styles/*[Uu]nion*' || MISSING+=(plasma-union)
plugin 'org.kde.kdecoration3/org.kde.kwin.aurorae.v2.so' || MISSING+=(aurorae)
if [ ${#MISSING[@]} -gt 0 ]; then
    if command -v dnf >/dev/null; then
        say "Missing package: ${MISSING[*]} (available in Fedora's own repository)." "Eksik paket: ${MISSING[*]} (Fedora'nın kendi deposunda var)."
        sudo dnf install -y "${MISSING[@]}" || fail "The packages could not be installed. Try: sudo dnf install ${MISSING[*]}" "Paketler kurulamadı. Elle dene: sudo dnf install ${MISSING[*]}"
    else
        fail "Please install these KDE components with your package manager first: ${MISSING[*]}" "Önce şu KDE bileşenlerini paket yöneticinle kur: ${MISSING[*]}"
    fi
fi

ARG=(); PANEL=""; MOVE=""
for a in "$@"; do case "$a" in --panel=*) PANEL="${a#*=}";; --panel) PANEL=left;; --no-panel|--panelsiz) PANEL=none;; --move|--tasi|--taşı) MOVE=--move;; --fresh|--yeni) MOVE=--fresh;; -h|--help) sed -n '5,8s/^# *//p' "$0"; exit 0;; *) ARG+=("$a");; esac; done
UPDATE=""; [ -f "$STATE/dosyalar" ] && case "$(kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)" in org.yaprak.*) UPDATE=1;; esac
if [ -n "$UPDATE" ]; then
    say "Yaprak is already installed and will be updated. Your color and panel stay as they are." "Yaprak zaten kurulu, güncelleniyor. Rengin ve panelin aynı kalır."
    : "${PANEL:=none}"
fi
if [ ${#ARG[@]} -eq 0 ] && [ -z "$UPDATE" ] && [ -t 0 ]; then
    L=(turkuaz mercan visne yosun kobalt menekse kiremit buz gul grafit)
    say "Colors: 1 Turquoise  2 Coral  3 Cherry  4 Moss  5 Cobalt  6 Violet  7 Brick  8 Ice  9 Rose  10 Graphite" "Renkler: 1 Turkuaz  2 Mercan  3 Vişne  4 Yosun  5 Kobalt  6 Menekşe  7 Kiremit  8 Buz  9 Gül  10 Grafit"
    read -rp "$(say "Which one? [1] " "Hangisi? [1] ")" n
    case "$n" in [1-9]|10) ARG+=("${L[$((n - 1))]}");; *) ARG+=(turkuaz);; esac
    read -rp "$(say "Day or night? [day] " "Gündüz mü, gece mi? [gündüz] ")" n
    case "$n" in n|night|Night|gece|Gece) ARG+=(night);; *) ARG+=(day);; esac
fi
[ ${#ARG[@]} -eq 0 ] && [ -z "$UPDATE" ] && ARG=(turquoise day)
if [ -z "$PANEL" ]; then
    PANEL=none
    if [ -t 0 ]; then
        D=(none left right bottom top top-bottom top-left islands)
        say "Panel layout (you can change it later in System Settings, and get your old panel back):" "Panel düzeni (sonra Sistem Ayarları'ndan da değişir, eski panelin geri gelebilir):"
        say "  0 Keep my panel   1 Left   2 Right   3 Bottom   4 Top   5 Top and bottom   6 Top and left   7 Islands" "  0 Panelime dokunma   1 Sol   2 Sağ   3 Alt   4 Üst   5 Üst ve alt   6 Üst ve sol   7 Adalar"
        read -rp "$(say "Which one? [0] " "Hangisi? [0] ")" n; case "$n" in [0-7]) PANEL="${D[$n]}";; esac
    fi
fi
if [ "$PANEL" != none ] && [ -z "$MOVE" ] && [ -t 0 ]; then
    read -rp "$(say "Move the widgets on your panel to the new layout, in the same order? [Y/n] " "Panelindeki araçlar ve sıraları aynen yeni düzene taşınsın mı? [E/h] ")" n; case "$n" in n*|N*|h*|H*) MOVE=--fresh;; *) MOVE=--move;; esac
fi

# What reaches beyond the theme itself is asked once: things on the desktop, and other programs
part_known() { [ -n "$(kreadconfig6 --file yaprakrc --group Parcalar --key "$1")" ]; }
WIDGETS=""; EDITOR_=""; MENU_=""
if [ -t 0 ]; then
    if ! part_known menu; then
        read -rp "$(say "Use Yaprak's own launcher in your panel? Your favorites stay the same. [Y/n] " "Paneline Yaprak'ın kendi başlat menüsü konsun mu? Sık kullanılanların aynı kalır. [E/h] ")" n; case "$n" in n*|N*|h*|H*) MENU_=false;; *) MENU_=true;; esac
    fi
    if ! part_known parca; then
        read -rp "$(say "Put a clock, a calendar, the weather and a music widget on the desktop? [Y/n] " "Masaüstüne saat, takvim, hava durumu ve müzik parçaları konsun mu? [E/h] ")" n; case "$n" in n*|N*|h*|H*) WIDGETS=off;; *) WIDGETS=on;; esac
    fi
    E=""; for c in code code-insiders codium code-oss cursor windsurf; do command -v "$c" >/dev/null && E="$E, $c"; done
    command -v flatpak >/dev/null && for c in com.visualstudio.code com.vscodium.codium; do flatpak info "$c" >/dev/null 2>&1 && E="$E, $c"; done
    if [ -n "$E" ] && ! part_known editor; then
        read -rp "$(say "Should your editors (${E#, }) follow the theme too? [Y/n] " "Editörlerin (${E#, }) de temaya uysun mu? [E/h] ")" n; case "$n" in n*|N*|h*|H*) EDITOR_=off;; *) EDITOR_=on;; esac
    fi
elif [ -z "$UPDATE" ] && [ "$PANEL" = none ] && ! part_known menu; then MENU_=false; fi   # nobody to ask, and the panel is to be left alone

mkdir -p "$STATE/yedek" "$HOME/.local/bin"
if [ ! -f "$STATE/onceki-tema" ]; then   # first installation only: a copy of the old settings
    kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage > "$STATE/onceki-tema"
    for f in kdeglobals kwinrc plasmarc kcminputrc ksplashrc konsolerc kscreenlockerrc plasmashellrc plasma-org.kde.plasma.desktop-appletsrc; do
        [ -f "$CONF/$f" ] && cp -p "$CONF/$f" "$STATE/yedek/$f"
    done
    [ -d "$CONF/kdedefaults" ] && cp -rp "$CONF/kdedefaults" "$STATE/yedek/"
    say "Backup of your old settings: $STATE/yedek" "Eski ayarların yedeği: $STATE/yedek"
fi

say "Copying files…" "Dosyalar kopyalanıyor…"
BEFORE="$(mktemp)"; [ -f "$STATE/dosyalar" ] && cp "$STATE/dosyalar" "$BEFORE"
( cd share && find . \( -type f -o -type l \) -printf '%P\n' ) > "$STATE/dosyalar"     # list of installed files, used by `yaprak remove`
( cd share && find . -mindepth 1 -type d -printf '%P\n' ) > "$STATE/klasorler"
cp -a --no-preserve=ownership --remove-destination share/. "$DATA/" || fail "Copying failed." "Kopyalama başarısız."
# files of the previous version that no longer exist (only paths that contain "yaprak")
grep -Fxv -f "$STATE/dosyalar" "$BEFORE" | while IFS= read -r f; do
    case "$f" in ""|/*|*..*) continue;; esac
    case "$f" in *aprak*) unlink "${DATA:?}/${f:?}" 2>/dev/null;; *) continue;; esac
    d="${f%/*}"; while [[ "$d" == *aprak* ]] && rmdir "${DATA:?}/${d:?}" 2>/dev/null; do d="${d%/*}"; done   # rmdir stops at a folder that is not empty
done
unlink "$BEFORE"
install -m 755 bin/yaprak "$HOME/.local/bin/yaprak"

# The tool that seats other applications' icons on a leaf
if [ -f "plugin/$(uname -m)/yaprak-tiles" ] && ! ldd "plugin/$(uname -m)/yaprak-tiles" 2>&1 | grep -q "not found"; then install -Dm 755 "plugin/$(uname -m)/yaprak-tiles" "$HOME/.local/lib/yaprak/yaprak-tiles"; fi

# The System Settings page is a small plugin. It is loaded only when that page is opened, never while you log in.
PAGE=""; SO="plugin/$(uname -m)/kcm_yaprak.so"
if [ -f "$SO" ]; then
    install -Dm 755 "$SO" "$HOME/.local/lib/yaprak/qt6/plugins/plasma/kcms/systemsettings/kcm_yaprak.so"
    mkdir -p "$CONF/plasma-workspace/env"
    # shellcheck disable=SC2016
    printf '%s\n' '# Lets System Settings find the Yaprak page' 'export QT_PLUGIN_PATH="$HOME/.local/lib/yaprak/qt6/plugins${QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}"' > "$CONF/plasma-workspace/env/yaprak.sh"
    PAGE=1
    ldd "$SO" 2>&1 | grep -q "not found" && PAGE=""
fi
[ -z "$PAGE" ] && say "Note: the ready-made settings page does not fit this system. The yaprak command does everything too; to compile the page yourself, see kcm/build-local.sh in the source." "Not: Hazır ayar sayfası bu sisteme uymuyor. Her şey yaprak komutuyla da yapılır; sayfayı kendin derlemek için kaynaktaki kcm/build-local.sh dosyasına bak."
[ -n "$UPDATE" ] && [ -f "$STATE/panel-degisti" ] && [ -z "$(kreadconfig6 --file yaprakrc --group Panel --key Duzen)" ] && kwriteconfig6 --file yaprakrc --group Panel --key Duzen sol
fc-cache -f >/dev/null 2>&1
touch "$DATA/icons"; kbuildsycoca6 >/dev/null 2>&1

if [ -z "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then
    say "There is no graphical session. After logging in to Plasma, run: yaprak ${ARG[*]}" "Grafik oturumu yok. Plasma'ya girince şunu çalıştır: yaprak ${ARG[*]}"; exit 0
fi
Y="$HOME/.local/bin/yaprak"
if [ ${#ARG[@]} -eq 0 ]; then ARG=(--refresh); fi
[ -n "$MENU_" ] && kwriteconfig6 --file yaprakrc --group Parcalar --key menu --type bool "$MENU_"
"$Y" --extras "$([ "$PANEL" != none ] && echo later)"
"$Y" "${ARG[@]}" || fail "The theme could not be applied." "Tema uygulanamadı."
if [ "$PANEL" != none ]; then "$Y" panel "$PANEL" "${MOVE:---move}" </dev/null || say "The panel was not changed; you can try again later in System Settings." "Panel düzeni değişmedi; sonra Sistem Ayarları'ndan deneyebilirsin."
elif [ -n "$UPDATE" ]; then "$Y" panel --fix </dev/null; fi   # layouts of earlier versions could overlap
[ -n "$WIDGETS" ] && "$Y" widgets "$WIDGETS" </dev/null
[ -n "$EDITOR_" ] && "$Y" editors "$EDITOR_" </dev/null
echo
say "Done. Log out and back in once so that running applications change too." "Kurulum bitti. Açık uygulamalar da değişsin diye oturumu bir kez kapatıp aç."
[ -n "$PAGE" ] && say "All settings: System Settings > Appearance & Style > Yaprak (\"Yaprak Settings\" in the launcher)" "Bütün ayarlar: Sistem Ayarları > Görünüş ve Biçem > Yaprak (menüde \"Yaprak Ayarları\")"
say "To undo everything: the button on that page, or  yaprak remove" "Geri almak için: aynı sayfadaki düğme ya da  yaprak kaldır"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) say "(If the yaprak command is not found: ~/.local/bin/yaprak)" "(yaprak komutu bulunamazsa: ~/.local/bin/yaprak)";; esac
exit 0
