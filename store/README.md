# KDE Store dağıtımı

**Global Themes (Plasma 6)** kategorisindeki [Yaprak - Day and Night](https://store.kde.org/p/2385743/) ilanını güncelle. [İlan metni](LISTING.md) iki dilde hazır. İlk dosya olarak `global-themes/Yaprak-Cobalt-Night-1.6.zip` seçilebilir. Karşılık gelen görsel `previews/Yaprak-Cobalt-Night.png`. Diğer renkleri ve gündüz sürümlerini açıklayıcı dosya adlarıyla ayrı indirmeler olarak ekle. Her ZIP tek tema içerir.

KDE Store başlıkta uzun çizgi ve `&` kabul etmiyor. En fazla beş etiket ve beş galeri görseli seçilebiliyor. Logo için depodaki `editor/icon.png` dosyasını kullan. Galeriye sırasıyla iki Cobalt paletini (Night, Day), `theme/previews/kobalt-gece/splash.png`, `docs/night.jpg` ve `docs/colors.jpg` dosyalarını ekle. Son iki görselde GitHub tam sürümünün ek bileşenleri de göründüğü için açıklamadaki ayrımı koru.

**Yalnızca ilgili alt klasördeki paketi yükle.** GitHub Actions’ın toplu çıktı ZIP’i ve tam sürümün `yaprak-1.6.tar.gz` dosyası KDE genel tema kurucusuna uygun değildir. Tam sürümün `install.sh` betiği, yerel ikili dosyaları ve Sistem Ayarları modülü GitHub dağıtımında kalır.

## Paketler

| Konum | KDE’deki kullanım | Lisans |
|---|---|---|
| `global-themes/*.zip` | 20 bağımsız genel tema. Renkler, açılış ekranı, Alt+Tab seçicisi, isteğe bağlı sol panel | GPL-2.0-or-later |
| `plasma-styles/*.zip` | Plasma stilleri. Her renk için ayrı paket | GPL-2.0-or-later |
| `widgets/*.plasmoid` | Plasma 6 araçları. Menü, takvim, saat, müzik ve hava durumu | GPL-2.0-or-later |
| `kwin/*-Effect-*.zip` | KWin Effects Plasma 6 | GPL-2.0-or-later |
| `kwin/*-Switcher-*.zip` | KWin Switching Layouts Plasma 6 | GPL-2.0-or-later |
| `extras/*-Frames-*.tar.gz` | Plasma 6 pencere çerçeveleri. Aurorae gerekir | GPL-2.0-or-later |
| `extras/*-Colors-*.tar.gz` | 20 KDE renk şeması | GPL-2.0-or-later |
| `extras/*-Icons-*.tar.gz` | Gündüz ve gece simgeleri | LGPL-3.0-or-later |
| `extras/*-Cursor-*.tar.gz` | Açık veya koyu imleçler | LGPL-3.0-or-later |
| `extras/*-Wallpaper-*.tar.gz` | Her renk için açık ve koyu 4K duvar kâğıdı çifti | CC-BY-SA-4.0 |

Araç ilanlarında hedef sürümü Plasma 6.8 ve üstü olarak belirt. Hava durumu aracında kullanıcının girdiği şehir ve seçilen koordinatlar [Open-Meteo](https://open-meteo.com/) hizmetine gönderilir. Veriler CC BY 4.0 kapsamındadır. [Bileşen lisansları](https://github.com/yayinakisi/yaprak/blob/main/LICENSING.md)

## Üretim ve test

Depo kökünden temiz bir derleme yap. Önizlemeler için DejaVu Sans yazı tipini kur. Tam sürümü de derlemek istersen ilk komutta `--no-kcm` seçeneğini çıkar.

```bash
./build.sh --no-kcm
python3 store/build.py
python3 store/check.py
python3 store/check.py --plasma
```

Hazır bir sürüm arşivinin açılmış kopyası varsa ilk iki komut yerine aşağıdaki komut kullanılabilir. Araçların QML dosyaları ve çevirileri her seferinde bu depodan alınır. Diğer varlıklar için aynı sürümün temiz `share` dizini gerekir. Kişisel kurulum dizinini kullanma.

```bash
python3 store/build.py --share release/original/yaprak-1.6/share
```

Çıktılar `release/kde-store-<sürüm>/` altındadır. `SHA256SUMS` dosyasını bu dizinde `sha256sum -c SHA256SUMS` ile denetle. GitHub Actions bunları `yaprak-kde-store` çıktısı olarak saklar. Betikler KDE Store’a yükleme yapmaz.

`--plasma` geçici kullanıcı dizinlerinde KPackage kurulumunu, kimliğini ve kaldırmayı sınar. Genel temaları tek tek uygular, renklerin gerçekten yazıldığını denetler. Diğer arşivleri hedef dizinlerine açar. Gerçek oturuma bağlanmaz. Canlı mağazadan güncelleme, Alt+Tab görünümü, panel düzeni, ağ ve kullanıcı etkileşimleri ayrıca sınanmalıdır.

## İsteğe bağlı mağaza bağımlılıkları

Varsayılan pakette tüm renk değerleri `contents/colors` içinde ve seçici `contents/windowswitcher/WindowSwitcher.qml` altında yer alır. Temalar ayrı ürünler yüklenmeden kurulabilir. Ek bir ürün otomatik indirilecekse onu önce kendi kategorisinde yayımla. Ürün kimliğini kaynak dizinin dışındaki bir JSON dosyasına sayısal değer olarak yaz. Yalnızca yayımlanmış ürünlerin anahtarlarını ekle.

| Anahtar | Ürün |
|---|---|
| `style-kobalt`, `style-turkuaz` vb. | İlgili rengin Plasma stili |
| `wallpaper-kobalt`, `wallpaper-turkuaz` vb. | İlgili duvar kâğıdı çifti |
| `icons` | İki simge temasını içeren ürün |
| `cursor` | Koyu imleç |
| `frames` | Aurorae çerçeveleri. Yalnızca Aurorae kurulu sistemlerde kullan |

Renk kimlikleri `turkuaz`, `mercan`, `visne`, `yosun`, `kobalt`, `menekse`, `kiremit`, `buz`, `gul` ve `grafit`. Boş JSON nesnesi `{}` tüm bağımlılıkları kapatır.

```bash
python3 store/build.py --ids /path/to/products.json
python3 store/check.py
```

Bu seçenek ilgili genel temaların `X-KPackage-Dependencies` alanına KDE indirme adreslerini, `contents/defaults` içine karşılık gelen seçimleri ekler. Bağımlı paketler aynı çıktı dizininde bağımsız sürümlerin yerini alır. İlan açıklamasında hangi eklerin otomatik kurulacağını güncelle. Yayımlamadan önce indirmeyi temiz bir profil üzerinden dene. `--plasma` ağdan kurulum başlatmamak için yalnızca bağımsız sürümle çalışır.

[KDE tema yapısı](https://develop.kde.org/docs/plasma/theme/theme-porting-to-plasma6/) · [Plasma araçları](https://develop.kde.org/docs/plasma/widget/setup/) · [KDE 6.8.4 genel tema dosyaları](https://github.com/KDE/plasma-workspace/blob/v6.8.4/shell/packageplugins/lookandfeel/lookandfeel.cpp)
