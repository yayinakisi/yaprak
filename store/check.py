#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the Store artifacts. --plasma also installs them under disposable XDG directories."""
import argparse
import configparser
import hashlib
import json
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

from build import OUTPUT, PREFIX, VERSION

TYPES = {
    "Plasma/LookAndFeel": ("plasma/look-and-feel", "contents/colors"),
    "Plasma/Theme": ("plasma/desktoptheme", "colors"),
    "Plasma/Applet": ("plasma/plasmoids", "contents/ui/main.qml"),
    "KWin/Effect": ("kwin/effects", "contents/code/main.js"),
    "KWin/WindowSwitcher": ("kwin/tabbox", "contents/ui/main.qml"),
}


def config(file):
    cfg = configparser.ConfigParser(strict=False, interpolation=None)
    with file.open() as f:
        cfg.read_file(f)
    return cfg


def session(home):
    env = dict(HOME=str(home), XDG_DATA_HOME=str(home / "share"), XDG_CONFIG_HOME=str(home / "config"),
               XDG_CACHE_HOME=str(home / "cache"), XDG_RUNTIME_DIR=str(home), QT_QPA_PLATFORM="offscreen",
               LANG="C.UTF-8", PATH="/usr/bin:/bin", DBUS_SESSION_BUS_ADDRESS="unix:path=" + str(home / "no-session"))

    def run(*cmd):
        p = subprocess.run(cmd, env=env, cwd=home, capture_output=True, text=True, timeout=30)
        if p.returncode:
            raise RuntimeError(f"{cmd}: {p.stdout} {p.stderr}")
        return p.stdout
    return run


def test_install(file, kind, ident):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        run = session(home)
        tool = ["kpackagetool6", "-t", kind]
        run(*tool, "-i", file)
        path = home / "share" / TYPES[kind][0] / ident
        assert str(path) + "/" in run(*tool, "-s", ident), file
        if kind == "Plasma/LookAndFeel":
            run("plasma-apply-lookandfeel", "--apply", ident)
            defaults = home / "config/kdedefaults"
            actual = config(home / "config/kdeglobals")
            expected = config(path / "contents/colors")
            assert actual["KDE"]["LookAndFeelPackage"] == ident
            assert config(defaults / "kdeglobals")["General"]["ColorScheme"] == expected["General"]["ColorScheme"]
            for section, key in [("Colors:Window", "BackgroundNormal"), ("Colors:View", "ForegroundNormal"),
                                 ("Colors:Selection", "BackgroundNormal")]:
                assert actual[section][key] == expected[section][key], (file, section, key)
            assert config(defaults / "kwinrc")["TabBox"]["LayoutName"] == ident
            assert config(defaults / "ksplashrc")["KSplash"]["Theme"] == ident
            run("plasma-apply-lookandfeel", "--apply", "org.kde.breeze.desktop")
        if kind == "Plasma/Theme":
            assert ident in run("plasma-apply-desktoptheme", "--list-themes")
        run(*tool, "-r", ident)
        assert not path.exists(), file


def test_extras(files, plasma):
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        share = home / "share"
        for file in files:
            target = next(p for word, p in [
                ("Wallpaper-", share / "wallpapers"), ("Cursor-", home / ".icons"),
                ("Colors-", share / "color-schemes"), ("Frames-", share / "aurorae/themes"),
                ("Icons-", share / "icons")] if word in file.name)
            with tarfile.open(file) as tar:
                assert all(m.isfile() or m.isdir() for m in tar), file
                tar.extractall(target, filter="data")
        assert len(list(share.glob("wallpapers/*/contents/images*/3840x2160.jpg"))) == 20
        assert len(list(share.glob("aurorae/themes/*/*rc"))) == 20
        assert len(list(share.glob("color-schemes/YaprakStore*.colors"))) == 20
        if plasma:
            run = session(home)
            assert run("plasma-apply-colorscheme", "-l").count("YaprakStore") == 20
            assert run("plasma-apply-cursortheme", "--list-themes").count("[Yaprak-Store") == 2
            deco = Path("/usr/libexec/kwin-applywindowdecoration")
            if deco.is_file():
                assert run(deco, "--list-themes").count("__aurorae__svg__yaprak-store-") == 20
            (home / "config").mkdir(exist_ok=True)
            for name in ["yaprak-store", "yaprak-store-gece"]:
                (home / "config/kdeglobals").write_text(f"[Icons]\nTheme={name}\n")
                assert f"/icons/{name}/" in run("kiconfinder6", "folder")


def check(plasma):
    ids = json.loads((OUTPUT / "store-ids.json").read_text())
    if plasma and ids:
        raise ValueError("Run --plasma on the standalone build to avoid fetching external dependencies.")
    manifest = (OUTPUT / "SHA256SUMS").read_text().splitlines()
    for line in manifest:
        expected, name = line.split("  ", 1)
        assert hashlib.sha256((OUTPUT / name).read_bytes()).hexdigest() == expected, name
    seen = set()
    for folder, count in [("global-themes", 20), ("plasma-styles", 10), ("widgets", 5), ("kwin", 2)]:
        files = sorted((OUTPUT / folder).glob("*"))
        assert len(files) == count, folder
        for file in files:
            with zipfile.ZipFile(file) as z:
                assert z.testzip() is None
                meta = json.loads(z.read("metadata.json"))
                ident, kind = meta["KPlugin"]["Id"], meta["KPackageStructure"]
                assert ident not in seen and meta["KPlugin"]["Version"] == VERSION
                seen.add(ident)
                assert TYPES[kind][1] in z.namelist() and "LICENSE" in z.namelist()
                assert not any(n.endswith((".so", ".sh", ".vsix", ".asil")) for n in z.namelist())
                if kind == "Plasma/LookAndFeel":
                    defaults = z.read("contents/defaults").decode()
                    assert (OUTPUT / "previews" / (file.name.removesuffix(f"-{VERSION}.zip") + ".png")).is_file()
                    assert z.read("contents/windowswitcher/WindowSwitcher.qml")
                    assert z.read("contents/splash/Splash.qml")
                    assert ident.startswith(PREFIX) and "Union" not in defaults and "Hanken" not in defaults
                    if not ids:
                        assert "X-KPackage-Dependencies" not in meta
                        assert "yaprak-" not in defaults and "Wallpaper" not in defaults
                if kind == "Plasma/Applet":
                    assert "contents/ui/Leaf.qml" in z.namelist()
                    assert all(n.endswith(ident + ".mo") for n in z.namelist() if n.endswith(".mo"))
            if plasma:
                test_install(file, kind, ident)
        print(folder, count, "OK", flush=True)
    extras = sorted((OUTPUT / "extras").glob("*.tar.gz"))
    assert len(extras) == 15
    test_extras(extras, plasma)
    print("extras", len(extras), "OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plasma", action="store_true")
    check(parser.parse_args().plasma)
