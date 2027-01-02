# Changelog

## 1.7

- The Alt+Tab switcher from 1.6 now works as soon as you update. KWin keeps the switcher it has already loaded until you log out, so after updating to 1.6 the old one stayed on screen and kept its size ([#1](https://github.com/yayinakisi/yaprak/issues/1)). KDE Store themes still need one logout after an update.
- Updating no longer leaves empty folders of the previous version behind.

## 1.6

- The Alt+Tab switcher now resizes when you open or close windows. It adds rows on narrow screens and shrinks again when fewer windows are open. This fixes [#1](https://github.com/yayinakisi/yaprak/issues/1) in the full installer and all 20 KDE Store themes.

## 1.5

- Your custom accent now keeps the exact RGB color you picked in both Day and Night, including the panel and folder icons. Text colors adapt for readability.
- Canceling the color picker leaves your saved color ready for the next time you open it.
- Two-line file and folder names in Dolphin and on the desktop have consistent spacing, including names with a dot, dash or underscore.
- The Yaprak settings page reports an error if Plasma fails to apply a theme.

These fixes ship in the full installer. The standalone KDE Store themes keep their existing palettes.

## 1.4

- A launcher of its own: type and it searches, one favorite is the big leaf, the letters jump through the list. It uses the same favorites as KDE's launcher, so nothing has to be set up again. `yaprak menu off` brings your old launcher back.
- Desktop widgets: clock, calendar, weather and music. They also work in a panel and move to the right place when the panel layout changes.
- Your own color: pick any color, or let Yaprak take one from your wallpaper, and it draws the whole theme for it, day and night, in a few seconds.
- Themes for VS Code, VSCodium, Cursor and Windsurf that follow the color and the mode of the desktop, and a theme file for Telegram.
- Notification and system sounds.
- Removing Yaprak keeps a wallpaper you have chosen yourself in the meantime.

## 1.3

- The two panels of "Islands" and "Top and left" can no longer touch or overlap. A flexible spacer that moved along stretched one of them across the screen, and many pinned apps pushed the left panel into the top one. Now each panel has its own share and the task manager shrinks its entries when it runs out of room. Updating repairs panels made with an earlier version.
- Icons of other applications (Chrome, GIMP, VS Code…) sit on a leaf like the rest. They are made on your computer from the icons you have installed, and new applications follow by themselves.
- GTK applications such as GIMP and Inkscape get leaf shapes, not only the colors.
- Switches on a selected row: on is filled, off is an outline, and they no longer stick to the edge of the row in System Settings.
- The clock in the thin top bar has a calmer size.
- `yaprak report` prints the details that help in a bug report.

## 1.2

First public release.

- The settings page, the `yaprak` command and the installer speak English and Turkish. The page can be translated with a normal `.po` file.
- Everything can be built from source with one command.
- The installer checks the Plasma version and the needed components without relying on RPM, and leaves the panel alone unless you choose a layout.
- Sour Cherry is now called Cherry.

## 1.1

- Selected folders stay visible in Dolphin: folders have a thin rim and selected files have their own tone. Checkboxes, switches, sliders and progress bars on selected rows were fixed too.
- New Yaprak page in System Settings.
- Seven panel layouts, with moving your widgets along, undo, and going back to your old panel.
- Icons, cursor, font, wallpaper and motion can be switched off separately.
- Removing the theme keeps the widgets on your desktop.

## 1.0

- 10 colors with day and night versions: Plasma style, application style, window frames, icons, cursors, wallpapers, splash screen, window switcher, window motion, Konsole and Kate colors.
