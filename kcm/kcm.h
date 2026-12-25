// SPDX-FileCopyrightText: 2026 Muse
// SPDX-License-Identifier: GPL-2.0-or-later
// Settings page for Yaprak. It writes no setting itself: every click runs the `yaprak` command,
// and when that is done the current state is read from the config files again.
#pragma once
#include <KQuickConfigModule>
#include <QProcess>
#include <QVariantMap>

class KCMYaprak : public KQuickConfigModule
{
    Q_OBJECT
    Q_PROPERTY(QVariantMap durum READ durum NOTIFY durumDegisti)
    Q_PROPERTY(bool mesgul READ mesgul NOTIFY mesgulDegisti)
    Q_PROPERTY(QString hata READ hata NOTIFY hataDegisti)
    Q_PROPERTY(bool kurulu READ kurulu NOTIFY durumDegisti)
public:
    KCMYaprak(QObject *parent, const KPluginMetaData &data);
    QVariantMap durum() const { return m_durum; }
    bool mesgul() const { return m_islem.state() != QProcess::NotRunning; }
    QString hata() const { return m_hata; }
    bool kurulu() const { return !m_komut.isEmpty(); }
    Q_INVOKABLE void calistir(const QStringList &secenekler);
public Q_SLOTS:
    void load() override;
Q_SIGNALS:
    void durumDegisti();
    void mesgulDegisti();
    void hataDegisti();
    void bitti(const QStringList &secenekler, bool oldu);
private:
    QProcess m_islem;
    QStringList m_secenekler;
    QVariantMap m_durum;
    QString m_komut, m_hata;
};
