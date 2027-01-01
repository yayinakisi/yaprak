# Building and contributing

The repository contains only sources. `dist/` and `release/` are generated and not committed.

```bash
./build.sh            # release/yaprak-<version>.tar.gz
./build.sh --no-kcm   # without compiling the settings page and the icon tiles tool
```

The packages needed on Fedora are listed at the top of `build.sh`.

## Testing the window switcher

After either build, run the following with `qt6-qtdeclarative-devel` and
`libplasma` installed on Fedora. The test reopens one Plasma dialog with
different window counts and checks that it grows and shrinks.

```bash
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software qmltestrunner-qt6 -import tests/switcher -input tests/switcher
```

## KDE Store

After either build, run `python3 store/build.py` and `python3 store/check.py`.
The preview renderer uses DejaVu Sans. The separate `yaprak-kde-store` CI artifact
contains the individual downloads. These are never attached to the installer release.
See [Store packaging and local testing](store/README.md).

## Source layout

| Folder | |
|---|---|
| `theme/palette.py` | every color. `python3 palette.py` checks the contrast of all pairs |
| `theme/svg.py`, `glyphs.py` | the leaf shape and the icon drawings |
| `theme/gen_*.py` | one generator per part |
| `theme/own.py` | makes a color family from one color. It runs on the user's computer, so it and what it imports may use only Python's standard library |
| `theme/gen_css.py`, `union-yaprak/` | application style; `union-base/` is KDE's own and should not be edited |
| `bin/yaprak`, `shell/` | command-line tool and the panel scripts Plasma runs |
| `plasmoids/` | the launcher and the widgets (QML); `shared/` is copied into each of them |
| `editor/` | the extension for VS Code and its relatives; `theme/gen_editor.py` makes its color themes |
| `kcm/` | System Settings page (C++ and QML) |
| `tiles/` | `yaprak-tiles`, which seats the icons of installed applications on a leaf (C++) |

**A new color:** add a line to `FAMILY` in `theme/palette.py` and the id to `COLORS`, `color_name` and `word` in `bin/yaprak` and to the list in `install.sh`.

**A new language for the settings page:** copy `kcm/po/tr.po` to `kcm/po/<language>.po` and translate the `msgstr` lines. The launcher and the widgets have theirs in `plasmoids/po/<language>/`.

Theme ids, configuration keys and state files keep their Turkish names, because they are stored on users' computers: `gunduz` is day, `gece` is night, `sol/sag/alt/ust` are left/right/bottom/top.

When reporting a problem, please include your distribution, the Plasma version (`plasmashell --version`), the output of `yaprak` and a screenshot.
