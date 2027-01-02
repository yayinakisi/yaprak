# SPDX-License-Identifier: GPL-2.0-or-later
"""Regression checks for the files shipped by build.sh."""
import configparser
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SHARE = ROOT / "dist/share"
sys.path.insert(0, str(SHARE / "yaprak/uret"))
import palette


class ReleaseTests(unittest.TestCase):
    def test_own_color(self):
        base = "plasma/desktoptheme/yaprak-turkuaz"
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            shutil.copytree(SHARE / base, data / base)
            state = data / "yaprak"
            script = SHARE / "yaprak/uret/own.py"
            colors = ["#0000ff", "#ff0000", "#00ff00", "#3a7bd5", "#000000", "#808080", "#ffffff", "#757575"]
            for i, rgb in enumerate(colors):
                ident = ("ozel", "ozelb")[i % 2]
                with self.subTest(rgb=rgb):
                    subprocess.run([sys.executable, "-I", script, rgb, data, state, ident, "-"], check=True)
                    card = json.loads((state / "ozel.json").read_text())
                    self.assertEqual(card["id"], ident)
                    self.assertEqual(card["renk"], rgb.upper())
                    self.check_scheme(data / f"plasma/desktoptheme/yaprak-{ident}/colors", rgb)
                    for mode in ("gunduz", "gece"):
                        self.assertEqual(card[mode]["vurgu"], rgb.upper())
                        scheme = f"Yaprak{ident.capitalize()}{mode.capitalize()}"
                        self.check_scheme(data / f"color-schemes/{scheme}.colors", rgb)

    def check_scheme(self, path, rgb):
        cfg = configparser.ConfigParser()
        cfg.read(path)
        selection = cfg["Colors:Selection"]
        self.assertEqual(selection["BackgroundNormal"], palette.csv(rgb))
        def color(value):
            return "#%02X%02X%02X" % tuple(map(int, value.split(",")))
        on = color(selection["ForegroundNormal"])
        for bg in ("BackgroundNormal", "BackgroundAlternate"):
            self.assertGreaterEqual(palette.cr(on, color(selection[bg])), 4.5)
        for group in ("Window", "Button", "View", "Header"):
            roles = cfg["Colors:" + group]
            self.assertGreaterEqual(palette.cr(color(roles["ForegroundActive"]), color(roles["BackgroundNormal"])), 4.5)

    def test_switcher_name(self):
        """KWin loads a changed switcher only under a new name, and every theme has to ask for that name."""
        path, = (SHARE / "kwin/tabbox").iterdir()
        digest = hashlib.sha1((path / "contents/ui/main.qml").read_bytes()).hexdigest()[:6]
        self.assertEqual(path.name, "yaprak-" + digest)
        self.assertEqual(json.loads((path / "metadata.json").read_text())["KPlugin"]["Id"], path.name)
        defaults = sorted((SHARE / "plasma/look-and-feel").glob("*/contents/defaults*"))
        self.assertTrue(defaults)
        for file in defaults:
            self.assertIn(f"[kwinrc][WindowSwitcher]\nLayoutName={path.name}\n", file.read_text(), file)

    def test_filename_breaks(self):
        fonts = sorted((ROOT / "theme/fonts").glob("*.ttf"))
        self.assertTrue(fonts)
        for source in fonts:
            with self.subTest(font=source.name), TTFont(SHARE / "fonts/yaprak" / source.name) as font:
                glyph = font.getBestCmap()[0x200B]
                self.assertEqual(font["hmtx"][glyph][0], 0)
                self.assertEqual(font["glyf"][glyph].numberOfContours, 0)


if __name__ == "__main__":
    unittest.main()
