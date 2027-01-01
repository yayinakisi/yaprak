# Yaprak

KDE Plasma 6.8 ve üstü için bir tema ailesi: 10 renk, her birinin gündüz ve gece hali, Sistem Ayarları'nda da kendi sayfası var.

[English](README.md) · [KDE Store](https://store.kde.org/p/2385743/)

![Yaprak Kobalt Gece](docs/night.jpg)

**Fikir:** Dokunduğun her şey bir yaprak; çapraz iki köşesi yuvarlak, diğer ikisi keskin. Bir şey basılınca, işaretlenince ya da seçilince yaprak döner ve yuvarlak köşeler öteki çapraza geçer. Yani durum yalnızca renkten değil, biçimden de okunur. Yazı yazdığın yerler ise düz sayfa kalır.

![20 temanın hepsi](docs/colors.jpg)

Turkuaz, Mercan, Vişne, Yosun, Kobalt, Menekşe, Kiremit, Buz, Gül, Grafit. Aradığın renk bunlarda yoksa istediğin rengi seç ya da duvar kâğıdından aldır; Yaprak bütün temayı o renge göre çizer.

![Başlat menüsü ve masaüstü parçaları](docs/menu.jpg)

Tek bir renkten üretilmiş dört tema:

![Dört ayrı kendi rengin](docs/own-color.jpg)

## Kurulum

### KDE Store’dan tek tema

[Yaprak - Day and Night](https://store.kde.org/p/2385743/) sayfasında **Files** sekmesini aç. İstediğin rengin gündüz (Day) veya gece (Night) ZIP dosyasını seç. Her ZIP renk paletini, açılış ekranını, Alt+Tab pencere seçicisini ve isteğe bağlı sol paneli içerir. Mevcut panellerini korumak için yalnızca görünüm ayarlarını uygula.

### GitHub’dan tam sürüm

Sistem Ayarları’ndaki Yaprak sayfası, otomatik geçiş, özel renkler ve yukarıdaki görsellerde yer alan simgeler, duvar kâğıtları ve araçlar için tam sürümü kur.

[Releases sayfasından](../../releases) `yaprak-1.6.tar.gz` dosyasını indir, sonra:

```bash
tar xzf yaprak-1.6.tar.gz
cd yaprak-1.6
./install.sh
```

Betik rengi, gündüz ya da gece halini ve panel düzenini sorar. Seçim yapmazsan paneline dokunmaz. Bitince oturumu bir kez kapatıp aç. Yeni sürümü eskisinin üstüne kurarsan seçimlerin korunur. Paneldeki menüyü değiştirmeden, masaüstüne parça koymadan ve kod editörüne tema kurmadan önce de sorar.

**Gerekenler:** Plasma 6.8 ya da üstü, `plasma-union` ve `aurorae`. Fedora'da eksikse kurulum betiği ekler. Hazır ayar sayfası x86_64 işlemciler içindir; aynı işlerin hepsi `yaprak` komutuyla da yapılır.

## Ayarlar

![Sistem Ayarları'ndaki Yaprak sayfası](docs/settings.png)

**Sistem Ayarları > Görünüş ve Biçem > Yaprak**

- renk: on renkten biri, kendi rengin ya da duvar kâğıdından alınan renk
- gündüz, gece ya da otomatik (gün batınca geçer)
- yedi panel düzeni: sol, sağ, alt, üst, üst ve alt, üst ve sol, adalar
- panelin yüzmesi, gizlenmesi ve kalınlığı
- simgeler, diğer uygulamaların simgeleri, GTK biçimleri, imleç, yazı tipi, duvar kâğıdı, pencere hareketi, sesler, başlat menüsü, masaüstü parçaları ve editör temaları ayrı ayrı açılıp kapatılabilir
- son panel değişikliğini geri al, Yaprak'tan önceki paneline dön ya da her şeyi kaldır

![Panel düzenlerinden dördü](docs/panels.jpg)

Düzen değiştirirken panelindeki araçların aynı sırayla taşınıp taşınmayacağını sorar. Her iki durumda da sabitlediğin uygulamalar, menüdeki sık kullanılanlar ve tepsi ayarların korunur. Yalnızca görev çubuğunun durduğu ekran değişir; öteki monitörlerin panellerine dokunulmaz.

Aynı işler komutla:

```bash
yaprak                        # şu anki durum ve bütün seçenekler
yaprak kobalt gece
yaprak otomatik aç
yaprak renk "#3A7BD5"           # kendi renginden tema; "duvar" ya da bir resim dosyası da olur
yaprak panel üst-alt          # sol sağ alt üst üst-alt üst-sol adalar
yaprak panel --yüzen --gizle=çekil --ince
yaprak panel geri-al
yaprak simge kapat            # simge karo gtk imleç yazı duvar hareket ses menü parçalar editör
yaprak telegram               # geçerli rengin Telegram temasını İndirilenler'e koyar
yaprak rapor                  # sorun bildirirken eklenecek bilgiler
yaprak kaldır                 # temayı siler, eski ayarları geri getirir
```

## Neleri kapsıyor

| Yer | |
|---|---|
| Panel, bildirimler, ipuçları, masaüstü araçları | tamamı |
| Başlat menüsü | Yaprak'ın kendi menüsü; tek anahtarla KDE'ninkine dönülür |
| Saat, takvim, hava durumu, müzik | masaüstü ve panel için parçalar |
| Bildirim ve sistem sesleri | tamamı |
| VS Code, VSCodium, Cursor, Windsurf | masaüstünü izleyen renk teması |
| Telegram Desktop | tema dosyası; uygulamayı Telegram'da sen yaparsın |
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
- İnternete yalnızca hava durumu parçası bağlanır, o da sen bir şehir yazdıktan sonra. [Open-Meteo](https://open-meteo.com) servisine yazdığın adı, sonra da şehrin koordinatlarını gönderir; başka bir şey göndermez. Hava verisi CC BY 4.0 lisanslıdır.
- Editör teması, editörün kendi komutuyla kurulan bir uzantıdır. Masaüstü temasının adını okur ve `workbench.colorTheme` ayarını değiştirir; kapatınca önceki teman geri gelir. Kaynağı [`editor/`](editor) klasöründe.
- Kendi rengini, `~/.local/share/yaprak/uret` içindeki Python betikleri senin bilgisayarında çizer; on rengi üreten betiklerin aynısıdır. Python 3 dışında bir şey gerekmez.
- GTK uygulamaları için `~/.config/gtk-3.0` ve `gtk-4.0` içindeki `gtk.css` dosyasına tek bir satır eklenir. Oradaki kendi kuralların kalır. `yaprak gtk kapat` o satırı geri alır.
- Arşivin tamamı bu depodan `./build.sh` ile üretilebilir.

**Bir şey ters giderse:** `Ctrl+Alt+F3` ile metin ekranına geç, giriş yap, `~/.local/bin/yaprak kaldır` yaz. Sonra `Ctrl+Alt+F1` ya da `F2` ile dönüp oturumu yeniden aç.

## Bilinen sınırlar

- Yalnızca AppImage olarak duran bir editörün uzantı kurma komutu yoktur. Editörde *VSIX'ten Yükle*'yi seçip `~/.local/share/yaprak/editor/yaprak.vsix` dosyasını aç.
- Kendi rengini değiştirdikten sonra editörler onu pencere yenilenince gösterir.
- Menü kaydında simgesini tam dosya yoluyla belirten uygulamalar (bazı AppImage'ler) kendi simgesiyle kalır.
- Fedora 45 ve Plasma 6.8.4 ile denendi. Başka dağıtımlarda henüz denenmedi.
- Union henüz genç. Bir uygulama garip görünürse Sistem Ayarları > Uygulama Biçemi'nden Breeze'i seç; renkler ve geri kalan her şey aynı kalır.
- Flatpak ile kurulan KDE uygulamaları Union'u içermeyebilir; onlar Breeze biçimiyle ama Yaprak renkleriyle görünür.
- Bazı kusurlar Union'un kendisinden gelir, Breeze biçiminde de vardır: Renkler sayfasındaki küçük önizlemeler açık temanın rengini kullanır, bazı listelerde onay kutusu yanındaki simgeye değer, bazı ilerleme çubuklarında yazı çubukla kesişir.
- Otomatik geçişte Konsole, `yaprak` yeniden çalışana kadar renklerini korur.

## Lisans

Çoğu GPL-2.0-or-later, bazı parçalar başka özgür lisanslarla. Ayrıntılar: [LICENSING.md](LICENSING.md). Sürüm notları: [CHANGELOG.md](CHANGELOG.md).
