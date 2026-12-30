# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the bundled fonts with KDE's invisible filename break opportunity."""
from pathlib import Path
import shutil

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


def write(target):
    source = Path(__file__).parent / "fonts"
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source / "OFL.txt", target / "OFL.txt")
    for path in sorted(source.glob("*.ttf")):
        with TTFont(path, recalcTimestamp=False) as font:
            # Dolphin and Folder View insert U+200B after separators. Falling
            # back for it can raise the line height of the entire label.
            if 0x200B not in font.getBestCmap():
                name = "uni200B"
                font["glyf"][name] = TTGlyphPen(None).glyph()
                font["hmtx"].metrics[name] = (0, 0)
                for table in font["cmap"].tables:
                    if table.isUnicode() and table.format in (4, 12):
                        table.cmap[0x200B] = name
            font.save(target / path.name)


if __name__ == "__main__":
    write(Path(__file__).resolve().parents[1] / "dist/share/fonts/yaprak")
