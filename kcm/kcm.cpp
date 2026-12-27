// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
#include "kcm.h"
#include <KConfigGroup>
#include <KLocalizedString>
#include <KPluginFactory>
#include <KSharedConfig>
#include <QDir>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>
#include <QStandardPaths>

K_PLUGIN_CLASS_WITH_JSON(KCMYaprak, "kcm_yaprak.json")

KCMYaprak::KCMYaprak(QObject *parent, const KPluginMetaData &data)
    : KQuickConfigModule(parent, data)
{
    setButtons(NoAdditionalButton);
    m_islem.setProcessChannelMode(QProcess::MergedChannels);
    m_islem.setStandardInputFile(QProcess::nullDevice()); // the command must not ask questions, the page does that
    connect(&m_islem, &QProcess::stateChanged, this, &KCMYaprak::mesgulDegisti);
    connect(&m_islem, &QProcess::errorOccurred, this, [this](QProcess::ProcessError e) {
        if (e != QProcess::FailedToStart) return;
        m_hata = i18n("The “yaprak” command could not be started: %1", m_islem.errorString());
        Q_EMIT hataDegisti();
        Q_EMIT bitti(m_secenekler, false);
    });
    connect(&m_islem, &QProcess::finished, this, [this](int kod, QProcess::ExitStatus durum) {
        const QString cikti = QString::fromUtf8(m_islem.readAll()).trimmed();
        const bool oldu = kod == 0 && durum == QProcess::NormalExit;
        m_hata = oldu ? QString() : (cikti.isEmpty() ? i18n("The command could not be completed.") : cikti.section(QLatin1Char('\n'), -1));
        Q_EMIT hataDegisti();
        load();
        Q_EMIT bitti(m_secenekler, oldu);
    });
    load();
}

void KCMYaprak::load()
{
    m_komut = QDir::homePath() + QStringLiteral("/.local/bin/yaprak");
    if (!QFileInfo(m_komut).isExecutable()) m_komut = QStandardPaths::findExecutable(QStringLiteral("yaprak"));
    const auto genel = KSharedConfig::openConfig(QStringLiteral("kdeglobals"));
    const auto bizim = KSharedConfig::openConfig(QStringLiteral("yaprakrc"));
    genel->reparseConfiguration();
    bizim->reparseConfiguration();
    const KConfigGroup kde(genel, QStringLiteral("KDE")), panel(bizim, QStringLiteral("Panel")), parca(bizim, QStringLiteral("Parcalar"));
    const QStringList ad = kde.readEntry("LookAndFeelPackage", QString()).split(QLatin1Char('.')); // org.yaprak.<color>.<mode>
    const bool acik = ad.size() == 4 && ad.at(1) == QLatin1String("yaprak");
    const QString ev = QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation) + QStringLiteral("/yaprak/");
    const QString dosya = QStringLiteral("/plasma-org.kde.plasma.desktop-appletsrc");
    m_durum = {
        {QStringLiteral("acik"), acik},
        {QStringLiteral("renk"), acik ? ad.at(2) : QString()},
        {QStringLiteral("mod"), acik ? ad.at(3) : QString()},
        {QStringLiteral("otomatik"), kde.readEntry("AutomaticLookAndFeel", false)},
        {QStringLiteral("duzen"), panel.readEntry("Duzen", QString())},
        {QStringLiteral("yuzen"), panel.readEntry("Yuzen", false)},
        {QStringLiteral("gizle"), panel.readEntry("Gizle", QStringLiteral("none"))},
        {QStringLiteral("kalinlik"), panel.readEntry("Kalinlik", QStringLiteral("normal"))},
        {QStringLiteral("geriAl"), QFileInfo::exists(ev + QStringLiteral("son-panel") + dosya)},
        {QStringLiteral("eskiPanel"), QFileInfo::exists(ev + QStringLiteral("yedek") + dosya)},
    };
    for (const auto *p : {"simge", "karo", "gtk", "imlec", "yazi", "duvar", "hareket", "ses", "menu"}) m_durum.insert(QLatin1String(p), parca.readEntry(p, true));
    for (const auto *p : {"parca", "editor"}) m_durum.insert(QLatin1String(p), parca.readEntry(p, false));
    // the color family the user made; written by theme/own.py
    QFile ozel(ev + QStringLiteral("ozel.json"));
    if (ozel.open(QIODevice::ReadOnly)) m_durum.insert(QStringLiteral("ozel"), QJsonDocument::fromJson(ozel.readAll()).object().toVariantMap());
    Q_EMIT durumDegisti();
}

void KCMYaprak::calistir(const QStringList &secenekler)
{
    if (mesgul() || !kurulu()) return;
    m_secenekler = secenekler;
    m_hata.clear();
    Q_EMIT hataDegisti();
    m_islem.start(m_komut, secenekler);
}

#include "kcm.moc"
