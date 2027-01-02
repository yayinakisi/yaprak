# Yaprak

A theme family for KDE Plasma 6.8 and newer: 10 colors, each with a day and a night version, plus its own page in System Settings. *Yaprak* (yah-PRAHK) is Turkish for *leaf*.

[Türkçe](README.tr.md) · [KDE Store](https://store.kde.org/p/2385743/)

![Yaprak Cobalt Night](docs/night.jpg)

**The idea:** everything you can act on is a leaf, with two round corners on one diagonal and two crisp ones on the other. When something is pressed, checked or selected, the leaf turns and the round corners move to the other diagonal. So you can read the state from the shape, not only from the color. Places you write in stay plain, crisp sheets.

![All 20 themes](docs/colors.jpg)

Turquoise, Coral, Cherry, Moss, Cobalt, Violet, Brick, Ice, Rose, Graphite. If yours is not among them, pick any color or take one from your wallpaper, and Yaprak draws the whole theme for it.

![Launcher and desktop widgets](docs/menu.jpg)

Four themes made from a single color each:

![Four own colors](docs/own-color.jpg)

## Install

### One theme from the KDE Store

Open [Yaprak - Day and Night](https://store.kde.org/p/2385743/) and choose a color and a Day or Night ZIP under **Files**. Each ZIP includes the color palette, splash screen, Alt+Tab switcher and an optional left panel. Apply only the appearance settings to keep your existing panels.

### Full version from GitHub

For the Yaprak page in System Settings, automatic switching, custom colors and the matching icons, wallpapers and widgets shown above, use the full installer.

Download `yaprak-1.7.tar.gz` from the [Releases page](../../releases), then:

```bash
tar xzf yaprak-1.7.tar.gz
cd yaprak-1.7
./install.sh
```

The installer asks for a color, day or night, and a panel layout. The default is to leave your panel alone. Log out and back in once when it is done. Running a newer `install.sh` over an old version updates it and keeps your choices. The installer also asks before it changes the launcher in your panel, puts widgets on the desktop or a theme into your code editor.

**Requirements:** Plasma 6.8 or newer with `plasma-union` and `aurorae`. On Fedora the installer adds them if they are missing. The ready-made settings page is for x86_64; everything it does is also available with the `yaprak` command.

## Settings

![The Yaprak page in System Settings](docs/settings.png)

**System Settings > Appearance & Style > Yaprak**

- color: one of the ten, your own, or one from your wallpaper
- day, night or automatic (switches at sunset)
- seven panel layouts: left, right, bottom, top, top and bottom, top and left, islands
- floating, hiding and thickness of the panel
- icons, icons of other applications, GTK shapes, cursor, font, wallpaper, window motion, sounds, launcher, desktop widgets and editor themes can each be switched on and off
- undo the last panel change, go back to the panel you had before Yaprak, or remove everything

![Four of the panel layouts](docs/panels.jpg)

When you change the layout you are asked whether the widgets on your panel should move along in the same order. Either way your pinned apps, launcher favorites and tray settings are kept. Only the screen that holds the task manager changes; panels on other monitors are left alone.

The same from a terminal:

```bash
yaprak                        # current state and all options
yaprak cobalt night
yaprak auto on
yaprak color "#3A7BD5"          # a theme from your own color; also: wallpaper, or a picture file
yaprak panel top-bottom       # left right bottom top top-bottom top-left islands
yaprak panel --floating --hide=dodge --thin
yaprak panel undo
yaprak icons off              # icons tiles gtk cursor font wallpaper motion sounds menu widgets editors
yaprak telegram               # put the Telegram theme for the current color into Downloads
yaprak report                 # details for a bug report
yaprak remove                 # remove the theme and restore your old settings
```

## What it covers

| Where | |
|---|---|
| Panel, notifications, tooltips, desktop widgets | complete |
| Launcher | its own; KDE's launcher comes back with one switch |
| Clock, calendar, weather, music | widgets for the desktop and the panel |
| Notification and system sounds | complete |
| VS Code, VSCodium, Cursor, Windsurf | color theme that follows the desktop |
| Telegram Desktop | theme file; you apply it in Telegram |
| Application controls (Qt Widgets and Qt Quick, through KDE's Union) | complete |
| Window frames, Alt+Tab, window open and close motion | complete |
| Icons | folders, KDE applications, settings, file types, tray and common actions; other actions come from Breeze |
| Icons of other applications (Chrome, GIMP, VS Code, Telegram…) | seated on a leaf, made on your computer from the icons you have installed; new applications follow within seconds |
| Cursor, wallpaper, splash screen, Konsole, Kate, font | complete |
| Lock and logout screens | colors, icons and wallpaper; the layout is Plasma's |
| GTK applications (GIMP, Inkscape, GNOME applications) | colors, and leaf shapes for buttons, tabs, switches, check boxes and menus |
| Applications that draw their own interface (Firefox, Chrome, Discord…) | window frame only, where they do not draw their own title bar |
| Login screen | not changed |

## Is it safe to install?

Plasma themes can run code, so you should look before you install one. This is what Yaprak does:

- It writes only below `~/.local` and `~/.config`. `sudo` is used for one thing: installing `plasma-union` and `aurorae` from Fedora's repository when they are missing.
- Your old settings are copied to `~/.local/share/yaprak/yedek` before anything changes. `yaprak remove` restores them and deletes only files that the installer put there.
- If a layout change is interrupted, the previous panel configuration is put back and the panel is started again.
- There are two compiled parts, and the source of both is here. The System Settings page (`kcm_yaprak.so`, [`kcm/`](kcm)) is loaded only when you open that page. `yaprak-tiles` ([`tiles/`](tiles)) reads the icons of your installed applications and writes leaf versions into the theme folder; it does not change the originals and does not use the network. You can compile both yourself with `kcm/build-local.sh`.
- A small systemd unit of your user (`yaprak-tiles.path`) notices newly installed applications. `yaprak tiles off` removes it together with the tiles.
- The weather widget is the only part that uses the network, and only after you have typed a town. It sends the name you type and then the coordinates of the town to [Open-Meteo](https://open-meteo.com), nothing else. The weather data is licensed under CC BY 4.0.
- The editor theme is an extension installed with the editor's own command. It reads the name of the desktop theme and sets `workbench.colorTheme`; the previous theme comes back when you switch it off. Its source is in [`editor/`](editor).
- Your own color is drawn on your computer by the Python scripts in `~/.local/share/yaprak/uret`, the same ones that build the ten colors. They need Python 3 and nothing else.
- For GTK applications one import line is added to `gtk.css` in `~/.config/gtk-3.0` and `gtk-4.0`. Your own rules there stay. `yaprak gtk off` takes it out again.
- The whole archive can be built from this repository with `./build.sh`.

**If something goes wrong:** press `Ctrl+Alt+F3`, log in, run `~/.local/bin/yaprak remove`, go back with `Ctrl+Alt+F1` or `F2` and log in again.

## Known limits

- An editor that is only there as an AppImage has no command to install extensions with. Choose *Install from VSIX* in the editor and open `~/.local/share/yaprak/editor/yaprak.vsix`.
- After you change your own color, editors show it when their window is reloaded.
- An application whose menu entry names its icon by a full file path (some AppImages do) keeps its own icon.
- Tested on Fedora 45 with Plasma 6.8.4. Other distributions have not been tested yet.
- Union is young. If an application looks wrong, choose Breeze in System Settings > Application Style; colors and everything else stay.
- KDE applications from Flatpak may not contain Union. They use the Breeze style with Yaprak's colors.
- Some things come from Union itself and also happen with its Breeze style: the small previews on the Colors page use the active theme's color, checkboxes in some lists touch the icon next to them, and the text on some progress bars crosses the bar.
- In automatic mode, Konsole keeps its colors until `yaprak` runs again.

## Building and contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

Mostly GPL-2.0-or-later, with some parts under other free licenses. See [LICENSING.md](LICENSING.md).
