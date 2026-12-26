# Yaprak

KDE Plasma 6.8 ve üstü için bir tema ailesi: 10 renk, her birinin gündüz ve gece hali, Sistem Ayarları'nda da kendi sayfası var.

[English](README.md)

![Yaprak Kobalt Gece](docs/night.jpg)

**Fikir:** Dokunduğun her şey bir yaprak; çapraz iki köşesi yuvarlak, diğer ikisi keskin. Bir şey basılınca, işaretlenince ya da seçilince yaprak döner ve yuvarlak köşeler öteki çapraza geçer. Yani durum yalnızca renkten değil, biçimden de okunur. Yazı yazdığın yerler ise düz sayfa kalır.

![20 temanın hepsi](docs/colors.jpg)

Turkuaz, Mercan, Vişne, Yosun, Kobalt, Menekşe, Kiremit, Buz, Gül, Grafit.

## Kurulum

[Releases sayfasından](../../releases) `yaprak-1.3.tar.gz` dosyasını indir, sonra:

```bash
tar xzf yaprak-1.3.tar.gz
cd yaprak-1.3
./install.sh
```

Betik rengi, gündüz ya da gece halini ve panel düzenini sorar. Seçim yapmazsan paneline dokunmaz. Bitince oturumu bir kez kapatıp aç. Yeni sürümü eskisinin üstüne kurarsan seçimlerin korunur.

**Gerekenler:** Plasma 6.8 ya da üstü, `plasma-union` ve `aurorae`. Fedora'da eksikse kurulum betiği ekler. Hazır ayar sayfası x86_64 işlemciler içindir; aynı işlerin hepsi `yaprak` komutuyla da yapılır.

## Ayarlar

![Sistem Ayarları'ndaki Yaprak sayfası](docs/settings.png)

**Sistem Ayarları > Görünüş ve Biçem > Yaprak**

- renk; gündüz, gece ya da otomatik (gün batınca geçer)
- yedi panel düzeni: sol, sağ, alt, üst, üst ve alt, üst ve sol, adalar
- panelin yüzmesi, gizlenmesi ve kalınlığı
- simgeler, diğer uygulamaların simgeleri, GTK biçimleri, imleç, yazı tipi, duvar kâğıdı ve pencere hareketi ayrı ayrı kapatılabilir
- son panel değişikliğini geri al, Yaprak'tan önceki paneline dön ya da her şeyi kaldır

![Panel düzenlerinden dördü](docs/panels.jpg)

Düzen değiştirirken panelindeki araçların aynı sırayla taşınıp taşınmayacağını sorar. Her iki durumda da sabitlediğin uygulamalar, menüdeki sık kullanılanlar ve tepsi ayarların korunur. Yalnızca görev çubuğunun durduğu ekran değişir; öteki monitörlerin panellerine dokunulmaz.

Aynı işler komutla:

```bash
yaprak                        # şu anki durum ve bütün seçenekler
yaprak kobalt gece
yaprak otomatik aç
yaprak panel üst-alt          # sol sağ alt üst üst-alt üst-sol adalar
yaprak panel --yüzen --gizle=çekil --ince
yaprak panel geri-al
yaprak simge kapat            # simge karo gtk imleç yazı duvar hareket
yaprak rapor                  # sorun bildirirken eklenecek bilgiler
yaprak kaldır                 # temayı siler, eski ayarları geri getirir
```

## Neleri kapsıyor

| Yer | |
|---|---|
| Panel, başlat menüsü, bildirimler, ipuçları, masaüstü araçları | tamamı |
| Uygulama denetimleri (Qt Widgets ve Qt Quick, KDE'nin Union motoruyla) | tamamı |
| Pencere çerçevesi, Alt+Tab, pencere açılıp kapanma hareketi | tamamı |
| Simgeler | klasörler, KDE uygulamaları, ayarlar, dosya türleri, tepsi ve sık kullanılan komutlar; diğer komut simgeleri Breeze'den gelir |
| Diğer uygulamaların simgeleri (Chrome, GIMP, VS Code, Telegram…) | yaprağa oturur; kendi bilgisayarında, kurulu simgelerinden üretilir. Yeni kurduğun uygulama birkaç saniyede eklenir |
| İmleç, duvar kâğıdı, açılış ekranı, Konsole, Kate, yazı tipi | tamamı |
| Kilit ve oturumu kapatma ekranları | renk, simge ve duvar kâğıdı; yerleşim Plasma'nın |
| GTK uygulamaları (GIMP, Inkscape, GNOME uygulamaları) | renkler; düğme, sekme, anahtar, onay kutusu ve menülerde yaprak biçimi |
| Kendi arayüzünü çizenler (Firefox, Chrome, Discord…) | kendi başlık çubuğunu çizmiyorsa yalnızca pencere çerçevesi |
| Giriş ekranı | değişmez |

## Kurması güvenli mi?

Plasma temaları kod çalıştırabilir; kurmadan önce bakmakta haklısın. Yaprak şunları yapar:

- Yalnızca `~/.local` ve `~/.config` altına yazar. `sudo` tek bir iş içindir: eksikse `plasma-union` ve `aurorae` paketlerini Fedora deposundan kurmak.
- Hiçbir şey değişmeden önce eski ayarların `~/.local/share/yaprak/yedek` klasörüne kopyalanır. `yaprak kaldır` onları geri getirir ve yalnızca kurulumun koyduğu dosyaları siler.
- Düzen değişikliği yarıda kesilirse eski panel ayarları geri konur ve panel yeniden açılır.
- Derlenmiş iki parça var, ikisinin de kaynağı burada. Sistem Ayarları sayfası (`kcm_yaprak.so`, [`kcm/`](kcm)) yalnızca o sayfa açılınca yüklenir. `yaprak-tiles` ([`tiles/`](tiles)) kurulu uygulamalarının simgelerini okur ve yapraklı hallerini tema klasörüne yazar; asıllarını değiştirmez, internete bağlanmaz. İkisini de `kcm/build-local.sh` ile kendin derleyebilirsin.
- Yeni kurulan uygulamaları, kullanıcına ait küçük bir systemd birimi (`yaprak-tiles.path`) fark eder. `yaprak karo kapat` onu ve üretilen simgeleri kaldırır.
- GTK uygulamaları için `~/.config/gtk-3.0` ve `gtk-4.0` içindeki `gtk.css` dosyasına tek bir satır eklenir. Oradaki kendi kuralların kalır. `yaprak gtk kapat` o satırı geri alır.
- Arşivin tamamı bu depodan `./build.sh` ile üretilebilir.

**Bir şey ters giderse:** `Ctrl+Alt+F3` ile metin ekranına geç, giriş yap, `~/.local/bin/yaprak kaldır` yaz. Sonra `Ctrl+Alt+F1` ya da `F2` ile dönüp oturumu yeniden aç.

## Bilinen sınırlar

- Menü kaydında simgesini tam dosya yoluyla belirten uygulamalar (bazı AppImage'ler) kendi simgesiyle kalır.
- Fedora 45 ve Plasma 6.8.4 ile denendi. Başka dağıtımlarda henüz denenmedi.
- Union henüz genç. Bir uygulama garip görünürse Sistem Ayarları > Uygulama Biçemi'nden Breeze'i seç; renkler ve geri kalan her şey aynı kalır.
- Flatpak ile kurulan KDE uygulamaları Union'u içermeyebilir; onlar Breeze biçimiyle ama Yaprak renkleriyle görünür.
- Bazı kusurlar Union'un kendisinden gelir, Breeze biçiminde de vardır: Renkler sayfasındaki küçük önizlemeler açık temanın rengini kullanır, bazı listelerde onay kutusu yanındaki simgeye değer, bazı ilerleme çubuklarında yazı çubukla kesişir.
- Otomatik geçişte Konsole, `yaprak` yeniden çalışana kadar renklerini korur.

## Lisans

Çoğu GPL-2.0-or-later, bazı parçalar başka özgür lisanslarla. Ayrıntılar: [LICENSING.md](LICENSING.md). Sürüm notları: [CHANGELOG.md](CHANGELOG.md).
