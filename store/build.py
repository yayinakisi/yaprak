#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build individual, installer-free KDE Store downloads from Yaprak assets."""
import argparse
import configparser
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

import cairosvg

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
SITE = "https://github.com/yayinakisi/yaprak"
PREFIX = "io.github.yayinakisi.yaprak"
GPL = "GPL-2.0-or-later"
LGPL = "LGPL-3.0-or-later"
CC = "CC-BY-SA-4.0"
LICENSES = ROOT / "LICENSES"
OUTPUT = ROOT / "release" / f"kde-store-{VERSION}"


def metadata(path):
    return json.loads((path / "metadata.json").read_text())


def save_meta(path, meta, ident):
    meta["KPlugin"].update(Id=ident, Version=VERSION, Website=SITE, BugReportUrl=SITE + "/issues")
    (path / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")


def package(path, output, ident, kind=None, dependencies=()):
    meta = metadata(path)
    meta["KPackageStructure"] = kind or meta["KPackageStructure"]
    meta["KPlugin"]["License"] = GPL
    if dependencies:
        meta["X-KPackage-Dependencies"] = dependencies
    save_meta(path, meta, ident)
    shutil.copyfile(LICENSES / (GPL + ".txt"), path / "LICENSE")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        for f in sorted(path.rglob("*")):
            if f.is_symlink():
                raise ValueError(f"Unexpected link in {path}: {f}")
            if f.is_file():
                entry = zipfile.ZipInfo(f.relative_to(path).as_posix())
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, f.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


def bundle(output, paths, licenses=()):
    """Use the archive layout expected by each non-KPackage .knsrc installer."""
    def normalize(info):
        info.uid = info.gid = info.mtime = 0
        info.uname = info.gname = ""
        info.mode = 0o755 if info.isdir() else 0o644
        return info

    with output.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", dereference=True, format=tarfile.GNU_FORMAT) as tar:
            for path in paths:
                tar.add(path, path.name, filter=normalize)
                for license_id in licenses:
                    file = LICENSES / (license_id + ".txt")
                    tar.add(file, f"{path.name}/LICENSES/{file.name}", filter=normalize)


def preview(colors, name, target):
    """Draw a palette specimen using the actual embedded KDE color roles."""
    cfg = configparser.ConfigParser()
    cfg.read(colors)
    def rgb(group, role="BackgroundNormal"):
        return "rgb(" + cfg["Colors:" + group][role] + ")"

    bg, text = rgb("View"), rgb("View", "ForegroundNormal")
    accent, active = rgb("Selection"), rgb("Selection", "ForegroundNormal")
    sub = rgb("Window", "ForegroundInactive")
    swatches = "".join(
        f'<rect x="{54 + 56*i}" y="290" width="48" height="26" rx="5" fill="{color}"/>'
        for i, color in enumerate([accent, rgb("View", "ForegroundPositive"),
                                   rgb("View", "ForegroundNeutral"), rgb("View", "ForegroundNegative"), text]))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 375" font-family="DejaVu Sans">
      <rect width="600" height="375" fill="{bg}"/>
      <path fill="{rgb('Header')}" d="M600 0V375H380V220Q380 90 510 90H600Z"/>
      <path fill="{accent}" d="M442 0H600V158Q600 232 526 232H442Z"/>
      <path fill="{active}" d="M486 80Q486 50 516 50H558V92Q558 122 528 122H486Z"/>
      <path fill="{accent}" d="M500 81Q500 64 517 64H544V91Q544 108 527 108H500Z"/>
      <text x="51" y="90" font-size="16" font-weight="bold" fill="{sub}" letter-spacing="4">PLASMA 6</text>
      <text x="48" y="171" font-size="68" font-weight="bold" fill="{text}" letter-spacing="-3">Yaprak</text>
      <text x="53" y="222" font-size="32" fill="{accent}">{name}</text>
      {swatches}</svg>"""
    cairosvg.svg2png(bytestring=svg.encode(), output_width=1200, output_height=750, write_to=str(target))


def dependency_options(fid, mode):
    night = mode == "gece"
    return {
        f"style-{fid}": ("plasma-themes", f"[plasmarc][Theme]\nname=yaprak-store-{fid}"),
        "icons": ("icons", "[kdeglobals][Icons]\nTheme=yaprak-store" + ("-gece" if night else "")),
        "cursor": ("xcursor", "[kcminputrc][Mouse]\ncursorTheme=Yaprak-Store"),
        "frames": ("window-decorations", "[kwinrc][org.kde.kdecoration2]\n"
                   "library=org.kde.kwin.aurorae.v2\n"
                   f"theme=__aurorae__svg__yaprak-store-{fid}-{mode}"),
        f"wallpaper-{fid}": ("wallpaper", f"[Wallpaper]\nImage=Yaprak-Store-{fid}"),
    }


def switcher_source(share):
    path, = (share / "kwin/tabbox").glob("yaprak-*")
    return path


def global_theme(share, source, work, out, ids):
    meta = metadata(source)
    _, _, fid, mode = meta["KPlugin"]["Id"].split(".")
    ident = f"{PREFIX}.{fid}.{mode}"
    path = work / ident
    contents = path / "contents"
    title = meta["KPlugin"]["Name"]
    slug = title.replace(" ", "-")
    original = source / "contents"
    # Explicit allowlist. The full installer's defaults refer to optional system software.
    for sub in ("splash", "layouts"):
        shutil.copytree(original / sub, contents / sub)
    switcher = contents / "windowswitcher"
    switcher.mkdir()
    shutil.copyfile(switcher_source(share) / "contents/ui/main.qml", switcher / "WindowSwitcher.qml")
    scheme = "Yaprak" + fid.capitalize() + mode.capitalize()
    store_scheme = scheme.replace("Yaprak", "YaprakStore", 1)
    palette = (share / "color-schemes" / (scheme + ".colors")).read_text()
    (contents / "colors").write_text(palette.replace("ColorScheme=" + scheme, "ColorScheme=" + store_scheme))
    defaults = [f"[kdeglobals][General]\nColorScheme={store_scheme}",
                f"[ksplashrc][KSplash]\nTheme={ident}",
                f"[kwinrc][WindowSwitcher]\nLayoutName={ident}"]
    dependencies = []
    for key, (provider, section) in dependency_options(fid, mode).items():
        if key in ids:
            dependencies.append(f"kns://{provider}.knsrc/api.kde-look.org/{ids[key]}")
            defaults.append(section)
    (contents / "defaults").write_text("\n\n".join(defaults) + "\n")
    previews = contents / "previews"
    previews.mkdir()
    preview(contents / "colors", title.removeprefix("Yaprak "), previews / "preview.png")
    shutil.copyfile(original / "previews/splash.png", previews / "splash.png")
    shutil.copyfile(previews / "preview.png", out / "previews" / (slug + ".png"))
    plugin = meta["KPlugin"]
    plugin["Name"] += " (Store)"
    plugin["Name[tr]"] += " (Mağaza)"
    plugin["Description"] = "Color palette, leaf splash screen, Alt+Tab switcher and optional left panel"
    plugin["Description[tr]"] = "Renk paleti, yaprak açılış ekranı, Alt+Tab seçicisi ve isteğe bağlı sol panel"
    save_meta(path, meta, ident)
    package(path, out / "global-themes" / f"{slug}-{VERSION}.zip", ident, dependencies=dependencies)


def components(share, work, out):
    # Always reassemble from this checkout, including translations and the shared QML.
    widgets = work / "widgets"
    subprocess.run([ROOT / "plasmoids/assemble.sh", widgets], check=True)
    for path in sorted(widgets.iterdir()):
        ident = PREFIX + "." + path.name.split(".")[-1]
        for mo in path.rglob("*.mo"):
            mo.rename(mo.with_name(mo.name.replace(path.name, ident)))
        name = metadata(path)["KPlugin"]["Name"].replace(" ", "-")
        package(path, out / "widgets" / f"{name}-{VERSION}.plasmoid", ident)
    for source in sorted((share / "plasma/desktoptheme").glob("yaprak-*")):
        path = shutil.copytree(source, work / source.name)
        name = metadata(path)["KPlugin"]["Name"].replace(" ", "-")
        ident = source.name.replace("yaprak-", "yaprak-store-", 1)
        package(path, out / "plasma-styles" / f"{name}-Style-{VERSION}.zip", ident, "Plasma/Theme")
    for source, name in [(share / "kwin/effects/yaprak", "Effect"), (switcher_source(share), "Switcher")]:
        path = shutil.copytree(source, work / name)
        package(path, out / "kwin" / f"Yaprak-{name}-{VERSION}.zip", PREFIX + "." + name.lower())


def extras(share, work, out):
    target = out / "extras"
    target.mkdir()
    colors = work / "colors"
    colors.mkdir()
    for source in sorted((share / "color-schemes").glob("Yaprak*.colors")):
        dest = colors / source.name.replace("Yaprak", "YaprakStore", 1)
        dest.write_text(source.read_text().replace("ColorScheme=Yaprak", "ColorScheme=YaprakStore"))
    bundle(target / f"Yaprak-Colors-{VERSION}.tar.gz", sorted(colors.iterdir()))
    frames = []
    for source in sorted((share / "aurorae/themes").glob("yaprak-*")):
        name = source.name.replace("yaprak-", "yaprak-store-", 1)
        dest = shutil.copytree(source, work / name)
        (dest / (source.name + "rc")).rename(dest / (name + "rc"))
        meta = dest / "metadata.desktop"
        meta.write_text(meta.read_text().replace(source.name, name).replace("Version=1.0.0", "Version=" + VERSION))
        frames.append(dest)
    bundle(target / f"Yaprak-Frames-{VERSION}.tar.gz", frames, [GPL])
    for source in sorted((share / "wallpapers").glob("Yaprak-*")):
        if source.name.count("-") != 1:
            continue
        ident = source.name.replace("Yaprak-", "Yaprak-Store-", 1)
        dest = shutil.copytree(source, work / ident)
        save_meta(dest, metadata(source), ident)
        name = metadata(source)["KPlugin"]["Name"].split(" (")[0].replace(" ", "-")
        bundle(target / f"{name}-Wallpaper-{VERSION}.tar.gz", [dest], [CC])
    # Copy only the generated icon trees. Never include tiles made from local applications.
    names = {"yaprak": "yaprak-store", "yaprak-gece": "yaprak-store-gece",
             "Yaprak": "Yaprak-Store", "Yaprak-Acik": "Yaprak-Store-Acik"}
    for name, store_name in names.items():
        source = share / "icons" / name
        for item in source.rglob("*"):
            if item.is_symlink() and item != source / "tiles" and not item.resolve(strict=True).is_relative_to(source):
                raise ValueError(f"Unexpected external link: {item}")
        dest = work / store_name
        shutil.copytree(source, dest, ignore=shutil.ignore_patterns("tiles"), symlinks=True)
        if name[0].islower():
            for size in ("22", "32", "48", "64", "96", "128", "256"):
                (dest / "tiles" / size).mkdir(parents=True)
        else:
            variant = "Dark" if name == "Yaprak" else "Light"
            bundle(target / f"Yaprak-Cursor-{variant}-{VERSION}.tar.gz", [dest], [LGPL, "GPL-3.0-or-later"])
    bundle(target / f"Yaprak-Icons-{VERSION}.tar.gz",
           [work / "yaprak-store", work / "yaprak-store-gece"], [LGPL, "GPL-3.0-or-later"])


def build(share, ids, work, out):
    if (share / "yaprak/surum").read_text().strip() != VERSION:
        raise ValueError("Use a clean build of Yaprak " + VERSION)
    themes = sorted((share / "plasma/look-and-feel").glob("org.yaprak.*"))
    valid = {key for d in themes for key in dependency_options(*d.name.split(".")[2:])}
    if not themes or not isinstance(ids, dict) or any(
            k not in valid or not re.fullmatch("[1-9][0-9]*", str(v)) for k, v in ids.items()):
        raise ValueError("Expected known component keys and positive KDE Store product IDs")
    (out / "previews").mkdir(parents=True)
    for source in themes:
        global_theme(share, source, work, out, ids)
    components(share, work, out)
    extras(share, work, out)
    for name in ("LISTING.md", "README.md"):
        shutil.copyfile(ROOT / "store" / name, out / name)
    (out / "store-ids.json").write_text(json.dumps(ids, sort_keys=True, indent=2) + "\n")
    with (out / "SHA256SUMS").open("w") as sums:
        for file in sorted(out.glob("*/*")):
            sums.write(f"{hashlib.sha256(file.read_bytes()).hexdigest()}  {file.relative_to(out)}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--share", type=Path, default=ROOT / "dist/share", help="Clean release share/ directory")
    parser.add_argument("--ids", type=Path, help="Optional KDE Store product IDs in JSON")
    args = parser.parse_args()
    if not (args.share / "yaprak/surum").is_file():
        parser.error("Run ./build.sh --no-kcm first or use --share with an unpacked release.")
    ids = json.loads(args.ids.read_text()) if args.ids else {}
    OUTPUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        stage = Path(tmp) / "output"
        build(args.share.resolve(), ids, Path(tmp), stage)
        # Only replace files generated by the packager. Leave the user's notes alone.
        for file in sorted(stage.rglob("*")):
            if file.is_file():
                dest = OUTPUT / file.relative_to(stage)
                dest.parent.mkdir(parents=True, exist_ok=True)
                file.replace(dest)
    print("KDE Store packages:", OUTPUT)
