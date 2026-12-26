// Seats the icons of other applications on Yaprak's leaf tile.
// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
//
//   yaprak-tiles THEME_DIR LIST_FILE [--all]
//
// Reads the icons of the applications installed on this computer and writes tiles to THEME_DIR/tiles/<size>/<name>.png.
// Icons that Yaprak draws itself are skipped. LIST_FILE remembers what was made from which file: unchanged icons are not
// drawn again, and tiles of removed applications are deleted. Nothing leaves the computer and no original file is changed.
#include <QDir>
#include <QDirIterator>
#include <QFileInfo>
#include <QGuiApplication>
#include <QIcon>
#include <QImage>
#include <QPainter>
#include <QPainterPath>
#include <QSaveFile>
#include <QSet>
#include <QStandardPaths>
#include <QTextStream>
#include <cmath>

static const char *VERSION_TAG = "1"; // raise when the drawing changes, so that every tile is made again
static const QList<int> SIZES = {22, 32, 48, 64, 96, 128, 256};

// ---- color (OKLCH, like the rest of the theme) --------------------------------
struct Lab { double L, a, b; };
static double toLinear(double c) { return c <= 0.04045 ? c / 12.92 : std::pow((c + 0.055) / 1.055, 2.4); }
static double toGamma(double c) { return c <= 0.0031308 ? 12.92 * c : 1.055 * std::pow(c, 1 / 2.4) - 0.055; }
static Lab toLab(QRgb p)
{
    const double r = toLinear(qRed(p) / 255.), g = toLinear(qGreen(p) / 255.), b = toLinear(qBlue(p) / 255.);
    const double l = std::cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = std::cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = std::cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
    return {.2104542553 * l + .7936177850 * m - .0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .8086757660 * s};
}
static QColor fromLab(Lab c)
{
    const double l = std::pow(c.L + .3963377774 * c.a + .2158037573 * c.b, 3), m = std::pow(c.L - .1055613458 * c.a - .0638541728 * c.b, 3), s = std::pow(c.L - .0894841775 * c.a - 1.2914855480 * c.b, 3);
    auto f = [](double v) { return std::clamp(toGamma(std::clamp(v, 0., 1.)), 0., 1.); };
    return QColor::fromRgbF(f(4.0767416621 * l - 3.3077115913 * m + .2309699292 * s), f(-1.2684380046 * l + 2.6097574011 * m - .3413193965 * s), f(-.0041960863 * l - .7034186147 * m + 1.7076147010 * s));
}
static double distance(Lab x, Lab y) { return std::sqrt(std::pow(x.L - y.L, 2) + std::pow(x.a - y.a, 2) + std::pow(x.b - y.b, 2)); }

// ---- the leaf: the same path as in theme/gen_icons.py, on a 64 grid -----------
static QPainterPath leaf(double inset = 0)
{
    const double x = 3 + inset, w = 58 - 2 * inset, R = 25 - inset, r = std::max(0., 5 - inset), e = x + w;
    QPainterPath p;
    p.moveTo(x + R, x); p.lineTo(e - r, x); p.arcTo(e - 2 * r, x, 2 * r, 2 * r, 90, -90);
    p.lineTo(e, e - R); p.arcTo(e - 2 * R, e - 2 * R, 2 * R, 2 * R, 0, -90);
    p.lineTo(x + r, e); p.arcTo(x, e - 2 * r, 2 * r, 2 * r, 270, -90);
    p.lineTo(x, x + R); p.arcTo(x, x, 2 * R, 2 * R, 180, -90); p.closeSubpath();
    return p;
}

// ---- looking at an icon -------------------------------------------------------
struct Look {
    QRect box;             // the visible part
    bool plate = false;    // the icon already brings its own background: a square, circle or squircle of one color
    Lab top{}, bottom{};   // color of that background at its upper and lower end
    bool dark = false;     // otherwise: does it need the dark tile?
    double hue = 0, chroma = 0;
};
static Look study(const QImage &im)
{
    Look k; const int W = im.width(), H = im.height();
    QList<int> l(H, -1), r(H, -1), t(W, -1), b(W, -1); qint64 area = 0;
    for (int y = 0; y < H; ++y) {
        const QRgb *q = reinterpret_cast<const QRgb *>(im.constScanLine(y));
        for (int x = 0; x < W; ++x) if (qAlpha(q[x]) > 110) { ++area; if (l[y] < 0) l[y] = x; r[y] = x; if (t[x] < 0) t[x] = y; b[x] = y; }
    }
    int x0 = W, x1 = -1, y0 = -1, y1 = -1; qint64 rows = 0, cols = 0;
    for (int y = 0; y < H; ++y) if (l[y] >= 0) { if (y0 < 0) y0 = y; y1 = y; x0 = std::min(x0, l[y]); x1 = std::max(x1, r[y]); rows += r[y] - l[y] + 1; }
    for (int x = 0; x < W; ++x) if (t[x] >= 0) cols += b[x] - t[x] + 1;
    if (x1 < 0) return k;
    k.box = QRect(QPoint(x0, y0), QPoint(x1, y1));
    const double w = k.box.width(), h = k.box.height(), aspect = w / h;

    // colors along a line a little inside the outline
    struct At { double y; Lab c; }; QList<At> edge; const int in = std::max(2, int(std::lround(w * .055)));
    auto see = [&](int x, int y) { const QRgb p = im.pixel(x, y); if (qAlpha(p) > 200) edge.append({(y - y0) / h, toLab(p)}); };
    for (int y = y0 + in; y <= y1 - in; ++y) if (r[y] - l[y] > 3 * in) { see(l[y] + in, y); see(r[y] - in, y); }
    for (int x = x0 + in; x <= x1 - in; ++x) if (b[x] - t[x] > 3 * in) { see(x, t[x] + in); see(x, b[x] - in); }

    const bool solid = area > .955 * rows && area > .955 * cols, full = area > .74 * w * h, square = aspect > .9 && aspect < 1.12;
    if (solid && full && square && edge.size() > 20) { // is it one color, or one even gradient from top to bottom?
        double n = edge.size(), sy = 0, syy = 0; Lab s{}, sc{};
        for (const At &e : edge) { sy += e.y; syy += e.y * e.y; s.L += e.c.L; s.a += e.c.a; s.b += e.c.b; sc.L += e.y * e.c.L; sc.a += e.y * e.c.a; sc.b += e.y * e.c.b; }
        const double d = n * syy - sy * sy; auto line = [&](double v, double vy, double y) { const double m = (n * vy - sy * v) / d; return (v - m * sy) / n + m * y; };
        auto at = [&](double y) { return Lab{line(s.L, sc.L, y), line(s.a, sc.a, y), line(s.b, sc.b, y)}; };
        int off = 0; for (const At &e : edge) if (distance(e.c, at(e.y)) > .075) ++off;
        if (off < .12 * n) { k.plate = true; k.top = at(0); k.bottom = at(1); return k; }
    }
    // no background of its own: find its main hue and how it stands out against a light tile
    double a = 0, c = 0, light = 0, total = 0, C = 0;
    for (int y = y0; y <= y1; y += 2) for (int x = x0; x <= x1; x += 2) {
        const QRgb p = im.pixel(x, y); if (qAlpha(p) < 110) continue;
        const Lab v = toLab(p); const double q = std::hypot(v.a, v.b); a += v.a * q; c += v.b * q; C += q; total += 1; if (v.L > .80) light += 1;
    }
    double pale = 0, m = 0; for (const At &e : edge) { ++m; if (e.c.L > .80) ++pale; }
    k.hue = std::atan2(c, a); k.chroma = total > 0 ? C / total : 0;
    k.dark = light > .55 * total || (m > 0 && pale > .6 * m);
    return k;
}

static QImage draw(const QImage &im, const Look &k, int size)
{
    const int over = size < 100 ? 4 : 2, S = size * over; const double u = S / 64.;
    QImage out(S, S, QImage::Format_ARGB32_Premultiplied); out.fill(Qt::transparent);
    QPainter p(&out); p.setRenderHints(QPainter::Antialiasing | QPainter::SmoothPixmapTransform);
    p.scale(u, u); p.setPen(Qt::NoPen);
    const QImage part = im.copy(k.box);
    if (k.plate) {
        QLinearGradient g(0, 3, 0, 61); g.setColorAt(0, fromLab(k.top)); g.setColorAt(1, fromLab(k.bottom));
        p.fillPath(leaf(), g); p.setClipPath(leaf());
        // its own outline, shadow or rounded corners disappear: only the inner part is laid on the same color
        const int e = std::max(1, int(std::lround(part.width() * .035)));
        QImage inner = part.convertToFormat(QImage::Format_ARGB32_Premultiplied), mask(part.size(), QImage::Format_ARGB32_Premultiplied); mask.fill(Qt::transparent);
        { // shrink the silhouette by e pixels
            QImage a = inner; QPainter q(&a); q.setCompositionMode(QPainter::CompositionMode_DestinationIn);
            for (int i = 0; i < 16; ++i) q.drawImage(QPointF(std::cos(i * M_PI / 8) * e, std::sin(i * M_PI / 8) * e), inner);
            q.end(); inner = a;
        }
        p.drawImage(QRectF(3, 3, 58, 58), inner.scaled(QSize(58 * u, 58 * u), Qt::IgnoreAspectRatio, Qt::SmoothTransformation));
        p.setClipping(false);
    } else {
        const double c = std::min(.035, k.chroma * .30);
        p.fillPath(leaf(), k.dark ? fromLab({.36, .02 * std::cos(4.54), .02 * std::sin(4.54)}) : fromLab({.945, c * std::cos(k.hue), c * std::sin(k.hue)}));
        const double room = 43, f = room / std::max(part.width(), part.height()); const QSizeF z(part.width() * f, part.height() * f);
        p.drawImage(QRectF(32 - z.width() / 2, 32 - z.height() / 2, z.width(), z.height()), part.scaled((z * u).toSize(), Qt::IgnoreAspectRatio, Qt::SmoothTransformation));
    }
    QPainterPath rim = leaf(); rim.addPath(leaf(1.2)); p.fillPath(rim, QColor(0, 0, 0, 46));
    p.end();
    return out.scaled(size, size, Qt::IgnoreAspectRatio, Qt::SmoothTransformation).convertToFormat(QImage::Format_ARGB32);
}

// ---- finding the icons ----------------------------------------------------------
static QStringList iconDirs()
{
    QStringList d{QDir::homePath() + QStringLiteral("/.icons")};
    for (const QString &x : QStandardPaths::standardLocations(QStandardPaths::GenericDataLocation)) d << x + QStringLiteral("/icons");
    return d;
}
static QSet<QString> installedIcons()
{
    QSet<QString> names;
    for (const QString &d : QStandardPaths::standardLocations(QStandardPaths::ApplicationsLocation)) {
        QDirIterator it(d, {QStringLiteral("*.desktop")}, QDir::Files, QDirIterator::Subdirectories | QDirIterator::FollowSymlinks);
        while (it.hasNext()) {
            QFile f(it.next()); if (!f.open(QIODevice::ReadOnly)) continue;
            QTextStream s(&f); QString line, icon; bool in = false, app = true;
            while (s.readLineInto(&line)) {
                if (line.startsWith(QLatin1Char('['))) { if (in) break; in = line.trimmed() == QLatin1String("[Desktop Entry]"); }
                else if (in && line.startsWith(QLatin1String("Icon="))) icon = line.mid(5).trimmed();
                else if (in && line.startsWith(QLatin1String("Type="))) app = line.mid(5).trimmed() == QLatin1String("Application");
            }
            // a full path cannot be replaced through an icon theme
            if (app && !icon.isEmpty() && !icon.contains(QLatin1Char('/')) && !icon.endsWith(QLatin1String("-symbolic"))) names.insert(icon);
        }
    }
    return names;
}
// The best file for a name: the application's own icon first, then what Breeze has. The largest one wins.
static QString find(const QString &name)
{
    static const QStringList sizes = {QStringLiteral("scalable"), QStringLiteral("512x512"), QStringLiteral("256x256"), QStringLiteral("192x192"), QStringLiteral("128x128"), QStringLiteral("1024x1024"), QStringLiteral("96x96"), QStringLiteral("72x72"), QStringLiteral("64x64"), QStringLiteral("48x48")};
    for (const QString &z : sizes) for (const QString &d : iconDirs()) for (const char *e : {".svg", ".png", ".svgz"}) {
        const QString f = d + QStringLiteral("/hicolor/") + z + QStringLiteral("/apps/") + name + QLatin1String(e); if (QFileInfo(f).isFile()) return f; }
    for (const char *z : {"apps/64/", "apps/48/"}) for (const QString &d : iconDirs()) {
        const QString f = d + QStringLiteral("/breeze/") + QLatin1String(z) + name + QStringLiteral(".svg"); if (QFileInfo(f).isFile()) return f; }
    for (const char *e : {".svg", ".png", ".xpm"}) {
        const QString f = QStringLiteral("/usr/share/pixmaps/") + name + QLatin1String(e); if (QFileInfo(f).isFile()) return f; }
    return {};
}

int main(int argc, char **argv)
{
    qputenv("QT_QPA_PLATFORM", "offscreen"); qunsetenv("QT_QPA_PLATFORMTHEME"); qunsetenv("QT_STYLE_OVERRIDE");
    QGuiApplication app(argc, argv);
    const QStringList arg = app.arguments();
    if (arg.size() < 3) { QTextStream(stderr) << "yaprak-tiles THEME_DIR LIST_FILE [--all]\n"; return 2; }
    const QDir theme(arg[1]); const bool all = arg.contains(QStringLiteral("--all"));
    if (!theme.exists(QStringLiteral("index.theme"))) { QTextStream(stderr) << "not an icon theme: " << arg[1] << "\n"; return 2; }

    QSet<QString> ours; // names this theme draws itself, in any folder
    for (const QString &d : theme.entryList(QDir::Dirs | QDir::NoDotAndDotDot | QDir::NoSymLinks)) if (d != QLatin1String("tiles"))
        for (const QString &f : QDir(theme.filePath(d)).entryList({QStringLiteral("*.svg")}, QDir::Files)) ours.insert(f.chopped(4));

    QHash<QString, QString> before; // name -> "version|mtime|source"
    { QFile f(arg[2]); if (f.open(QIODevice::ReadOnly)) { QTextStream s(&f); QString line; while (s.readLineInto(&line)) { const int i = line.indexOf(QLatin1Char('\t')); if (i > 0) before.insert(line.left(i), line.mid(i + 1)); } } }
    auto file = [&](int size, const QString &name) { return theme.filePath(QStringLiteral("tiles/%1/%2.png").arg(size).arg(name)); };

    QMap<QString, QString> now; int made = 0;
    for (const QString &name : installedIcons()) {
        if (ours.contains(name) || name.startsWith(QLatin1Char('.'))) continue;
        const QString src = find(name); if (src.isEmpty()) continue;
        const QString key = QStringLiteral("%1|%2|%3").arg(QLatin1String(VERSION_TAG)).arg(QFileInfo(src).lastModified().toSecsSinceEpoch()).arg(src);
        if (!all && before.value(name) == key && QFileInfo::exists(file(256, name))) { now.insert(name, key); continue; }
        const QImage im = QIcon(src).pixmap(QSize(256, 256), 1.0).toImage().convertToFormat(QImage::Format_ARGB32);
        if (im.isNull() || im.width() < 24) continue;
        const Look k = study(im); if (k.box.width() < 12 || k.box.height() < 6) continue;
        bool ok = true;
        for (int z : SIZES) { theme.mkpath(QStringLiteral("tiles/%1").arg(z)); QSaveFile f(file(z, name)); ok = f.open(QIODevice::WriteOnly) && draw(im, k, z).save(&f, "PNG") && f.commit() && ok; }
        if (ok) { now.insert(name, key); ++made; }
    }
    int gone = 0;
    for (auto it = before.cbegin(); it != before.cend(); ++it) if (!now.contains(it.key()) && !it.key().contains(QLatin1Char('/'))) { ++gone; for (int z : SIZES) QFile::remove(file(z, it.key())); }
    QSaveFile f(arg[2]); if (!f.open(QIODevice::WriteOnly)) return 1;
    { QTextStream s(&f); for (auto it = now.cbegin(); it != now.cend(); ++it) s << it.key() << '\t' << it.value() << '\n'; }
    if (!f.commit()) return 1;
    QTextStream(stdout) << now.size() << ' ' << made << ' ' << gone << '\n'; // tiles in total, newly drawn, removed
    return 0;
}
