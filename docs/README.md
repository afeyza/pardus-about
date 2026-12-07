# Önyükleme Sağlığı (BİL461 dönem projesi)

Bu depo, [pardus/pardus-about](https://github.com/pardus/pardus-about)
uygulamasının bir fork'udur. TOBB ETÜ BİL461 İşletim Sistemleri dersi
kapsamında, uygulamaya salt okunur bir **Önyükleme Sağlığı** modülü
eklenmektedir.

Bu dosya teslim paketinde kök `README.md` olarak yer alır
(`scripts/teslim.py`). Kaynak koddaki kök `README.md` ise Pardus'un
özgün dosyasıdır ve değiştirilmez; projeye ait her belge `docs/`
klasöründedir.

## Ne yapıyor

Secure Boot açıkken Pardus'un başlatılamaması (örneğin "Security
Violation" hatası) kullanıcıların kendi başına yorumlayamadığı bir
durumdur. Modül, UEFI önyükleme zincirini (shim, GRUB, çekirdek) ve
Secure Boot, MOK, SBAT durumunu inceleyip sonucu Türkçe, anlaşılır bir
özet olarak pardus-about içinde gösterir. Sisteme hiçbir şey yazmaz.

Her bulgu için kullanıcıya tek ve geri alınabilir bir adım önerilir;
örneğin imzasız bir GRUB varken "Secure Boot'u açmayın", açıldıysa
"BIOS'tan kapatın".

## Hedef sürüm ve sistem gereksinimleri

| | |
|---|---|
| Dağıtım | Pardus 25.2 (Debian 13 tabanlı) |
| Mimari | amd64 (x86_64) |
| Firmware | UEFI. Legacy BIOS ile açılmış sistemde modül yalnızca "bu kipte Secure Boot kullanılamaz" bilgisini verir. |
| Yetki | Temel kontrol için root gerekmez. EFI bölümünü incelemek için yönetici parolası istenir (`pkexec`). |
| Python | Python 3; Pardus 25.2'deki 3.13.5 ve CI'daki 3.13 ile denendi |

Doğrulama Pardus 25.2 XFCE kurulumunda yapıldı; sınırları için
[bilinen-kisitlar.md](bilinen-kisitlar.md).

## Gerekli yazılım ve kütüphaneler

- **Modülün kendisi** (`src/util/boothealth/`) ve **testler** yalnızca
  Python standart kütüphanesini kullanır. `mokutil`, `sbverify` ya da
  başka bir ek paket gerekmez.
- **Uygulama** pardus-about'un kendi bağımlılıklarını kullanır
  (`debian/control`):

  ```bash
  sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-glib-2.0 \
      gir1.2-soup-2.4 gir1.2-gudev-1.0 python3-requests python3-cairosvg \
      python3-cups lsb-release mesa-utils pciutils hwdata dconf-cli pkexec
  ```

- **İsteğe bağlı:** `lief` Python kütüphanesi. Yalnızca Authenticode
  özetini bağımsız bir kütüphaneyle karşılaştıran testte kullanılır;
  kurulu değilse o test atlanır.

## Kurulum

### Kaynak koddan

```bash
git clone https://github.com/afeyza/pardus-about.git ~/pardus-about
cd ~/pardus-about
git switch onyukleme-sagligi
```

Kaynak koddan çalıştırırken polkit eylemi kurulu olmadığı için EFI
bölümü incelemesinde genel yönetici parolası penceresi açılır; işlev
aynıdır.

### `.deb` paketiyle

Bu adımlar 5 Aralık 2026'da yeni kurulmuş bir Pardus 25.2'de denendi.

Paket, depo kökünde Debian araçlarıyla oluşturulur:

```bash
sudo apt install devscripts debhelper meson
cd ~/pardus-about
git switch onyukleme-sagligi
dpkg-buildpackage -us -uc -b
```

Sürüm girdisi `debian/changelog`'da hazırdır (#45); `dch` gerekmez.
`1.2.7+onyukleme1` sürümü Pardus'taki
`1.2.7`'den büyük, bir sonraki resmî sürümden küçüktür; Pardus yeni bir
sürüm yayınlarsa resmî paket bunun yerine geçer.

Kurulum ve kontrol:

```bash
sudo apt install ../pardus-about_1.2.7+onyukleme1_all.deb
ls -l /usr/share/pardus/pardus-about/src/BootHealthHelper.py   # -rwxr-xr-x
ls /usr/share/polkit-1/actions/ | grep boot-health
pardus-about
```

Kurulu pakette parola penceresi yardımcı aracın kendi polkit eylemini
gösterir ("EFI bölümündeki önyükleme dosyalarını okumak için
yetkilendirme gerekiyor").

## Çalıştırma komutları

Uygulama (depo kökünden):

```bash
python3 src/Main.py
```

Modül, arayüz olmadan (`src/` klasöründen; çıktı JSON):

```bash
cd src
python3 -m util.boothealth           # parolasız kontrol
python3 -m util.boothealth --esp     # EFI bölümüyle (parola sorar)
python3 -m util.boothealth --help
```

Testler (depo kökünden):

```bash
python3 -m unittest discover -s tests -v
```

## Temel işlevlerin kullanımı

### Uygulamada

1. pardus-about'u açın ve başlık çubuğunda **Önyükleme Sağlığı**'na
   geçin. Kontrol sayfa ilk açıldığında parola sorulmadan çalışır; genel
   durum en üstte, bulgular altında listelenir.
2. Her bulguda ne bulunduğu, neden önemli olduğu, **önerilen adım** ve
   varsa **geri alma** adımı yazar.
3. İlk sonuçta "EFI bölümü incelenmedi" bulgusu görünür. Tam sonuç için
   alttaki **EFI bölümünü de incele** düğmesine basın ve yönetici
   parolanızı girin. shim ve GRUB incelenir, sonuç yenilenir.
4. Parola penceresini kapatırsanız ya da yetki verilmezse kısmi sonuç
   ekranda kalır ve düğmenin yanında nedeni yazar; düğmeye yeniden
   basabilirsiniz.
5. **Teknik ayrıntılar** bölümü, komut satırı çıktısının aynısını (JSON)
   seçilebilir metin olarak gösterir; destek isterken kopyalanabilir.

Menüdeki "Sistem Raporu Çıkart..." ile üretilen arşivde
`boot_health.json` da bulunur. Rapor zaten yönetici yetkisiyle
üretildiği için EFI bölümü ayrıca parola sorulmadan incelenir.

### Sonucun anlamı

Modül her sorunu bir **bulgu** olarak bildirir. Her bulgunun bir seviyesi
vardır:

| Seviye | Anlamı |
|---|---|
| `ok` | Sorun yok |
| `info` | Bilgi; ya bir işlem gerekmiyor ya da bir şey kontrol edilemedi |
| `warning` | Uyarı; önerilen adım uygulanmalı |

Okunamayan bir bilgi hiçbir zaman uyarı üretmez; "kontrol edilemedi"
(`check_unavailable`) olarak bildirilir. Bulgu kimliklerinin tam listesi
ve her biri için önerilen adım: [mimari.md](mimari.md), "Bulgu
kimlikleri".

### Komut satırı çıktısı

`python3 -m util.boothealth` üç alan basar:

- `state`: sistemden okunanlar (firmware, shim, çekirdek, paketler, EFI
  bölümü). Okunamayan alanlar `null`'dır.
- `result`: `overall` (en ciddi seviye) ve `findings` (bulgular).
- `esp_error`: `--esp` ile parola penceresi kapatıldıysa `cancelled`,
  yetki verilmediyse `denied`, başka bir sorunda `failed`. Bu durumlarda
  zincir incelenmez ve `esp_not_checked` bulgusu çıkar.

## Örnek test senaryosu

### Varsayılan Pardus 25.2 kurulumu

Test edilen Pardus 25.2 kurulumunda (Secure Boot kapalı) EFI bölümünde
shim yok ve GRUB imzasız ([pardus-dogrulama.md](pardus-dogrulama.md)).

```bash
cd ~/pardus-about/src
python3 -m util.boothealth --esp
```

Beklenen `result` (sanal makinede alınan gerçek çıktı):

```json
{
 "live_session": false,
 "overall": "warning",
 "findings": [
  { "id": "sb_off_grub_unsigned", "level": "warning", "evidence": "signature_absent" },
  { "id": "sb_off_no_shim", "level": "info", "evidence": "state" }
 ]
}
```

Anlamı: GRUB imzasız ve beklenen yolda shim yok; Secure Boot açılırsa
sistem açılmaz (sanal makinede ölçüldü: firmware "Access Denied" diyor). Önerilen adım: "Secure Boot'u açmayın."

Parola penceresi kapatılırsa (`esp_error: "cancelled"`) yalnızca
`esp_not_checked` bulgusu çıkar.

### Test verisi kipi

Her bulgu senaryosu için `tests/fixtures/roots/` altında hazırlanmış bir
sahte kök dizin var (#8); liste ve her senaryonun beklenen bulguları
`tests/fixtures/roots/README.md`'de. Modül bu dizinlerle, gerçek sisteme
dokunmadan çalıştırılabilir. Örneğin Secure Boot açık ve sağlıklı bir
sistem (`src/` klasöründen):

```bash
R=../tests/fixtures/roots/sb_on_chain_ok
python3 -c "import json; print(json.dumps(json.load(open('$R/expected.json'))['state']['esp']))" > /tmp/esp.json
python3 -m util.boothealth --root $R/root --esp-json /tmp/esp.json --kernel-release 6.12.118+deb13-amd64
```

Beklenen sonuç: `"overall": "ok"`, bulgu `sb_on_chain_ok`. `R`'yi başka
bir dizinle değiştirerek (ör. `setup_mode`, `sb_on_grub_changed`) diğer
senaryolar denenebilir. EFI bölümü `--esp-json` ile verilir, çünkü
`--esp` her zaman gerçek `/boot/efi`'yi okur (karar 7).

### Birim testleri

```bash
python3 -m unittest discover -s tests -v
```

Beklenen: bütün testler geçer (`OK`); `lief` kurulu değilse bir test
atlanır (`skipped=1`).

---

# Ekip ve çalışma düzeni

## Ekip

| Üye | Sorumluluk |
|---|---|
| Alime Feyza Şahin | Yetkisiz okuma kodu, PE ayrıştırıcı, kural motoru, birim testleri, entegrasyon |
| Sena Çoban | GTK arayüzü, yetki akışı, mesajlar ve çeviri, sistem raporu satırı, `.deb` paketi, Pardus deposuna pull request (#17) |
| Kıvanç Taş | Yetkili yardımcı araç ve polkit, test ortamı, doğrulama ve karşılaştırma testleri, teslim paketi |

Kod incelemesi: pull request'i, açan kişi dışındaki herhangi bir üye
inceleyebilir; o an müsait olan inceler. (5 Aralık 2026'ya kadar
inceleme döngüseldi: Feyza'nın PR'larını Kıvanç, Kıvanç'ınkileri Sena,
Sena'nınkileri Feyza inceliyordu. Teslime az kaldığı için grup kararıyla
değiştirildi.)

## İş takibi

- [Issue listesi](https://github.com/afeyza/pardus-about/issues): her iş
  için sorumlu, bağımlılık ve tamamlanma ölçütü
- [Proje panosu](https://github.com/users/afeyza/projects/1): Todo /
  In Progress / Done

İş kendi dalında yapılır; dalın sahibi pull request açar ve açıklamasına
`Closes #N` yazar; inceleyici onaylar; birleşince issue kendiliğinden
kapanır. O issue'yu bekleyen biri varsa açıklamada etiketlenir
(örneğin `@ghkivanc #8'e başlayabilirsin`).

## Belgeler

| Belge | İçerik |
|---|---|
| [BIL461_Proje_Onerisi.pdf](BIL461_Proje_Onerisi.pdf) | Onaylanan proje önerisi: problem, mevcut araçlar, çözüm yaklaşımı, başarı ölçütleri, riskler, görev dağılımı |
| [mimari.md](mimari.md) | Dosya yapısı, bileşenler arası JSON şeması, mimari kararlar ve gerekçeleri |
| [pardus-dogrulama.md](pardus-dogrulama.md) | Pardus 25.2 kurulumunda yapılan kontroller, komut çıktıları ve sonuçları (#7) |
| [bilinen-kisitlar.md](bilinen-kisitlar.md) | Bilinen hatalar, eksikler ve kısıtlar; her birinin etkisi ve geçici çözümü (#27) |
| [kullanilabilirlik.md](kullanilabilirlik.md) | Kullanılabilirlik değerlendirmesi (#15): denemeden önce yazılan görevler, bilişsel adım adım değerlendirmenin bulguları ve ekran görüntüleri |
| [teknik-rapor.md](teknik-rapor.md) | Teslim edilecek teknik raporun kaynağı; on başlık ve her başlığın sorumlusu (#20). Öğrenci numaraları yalnızca PDF'te. |
| [ucuncu_taraf.md](ucuncu_taraf.md) | Kullanılan üçüncü taraf bileşenler ve lisansları |
| [dogrulama.md](dogrulama.md) | Test ortamı, kurulu sistem doğrulamaları (#7), araç karşılaştırması ve başarısızlık testleri (#14) |
| [pardus_bildirimi.md](pardus_bildirimi.md) | Pardus'a durum bildirimi (#19) ve Pardus Destek Ekibi'nin yanıtı (7 Aralık) |
| [demo.md](demo.md) | Video ve sözlü sunum için demo kılavuzu: sahneler, beklenen ekran çıktısı ve yedek plan (#18) |

## Dallar

| Dal | Amaç |
|---|---|
| `master` | Pardus'un özgün kodu; değiştirilmez |
| `onyukleme-sagligi` | Ortak çalışma dalı; bitmiş kod burada toplanır |
| kişisel dallar | Her iş kendi dalında yapılır ve pull request ile ortak dala birleştirilir |

## Kod kuralları

Pardus'un kodlama kurallarına uyulur (kök `README.md` sonundaki bölüm):

- Python kodu PEP 8 uyumlu olur (`pycodestyle` ile denetlenir).
- Değişken adları alt çizgili ve açık yazılır: `package_size`, `pkg_sz` değil.
- GTK bileşen kimlikleri `ui_<ad>_<tür>` biçimindedir, örneğin
  `ui_boot_health_box`.
- Mümkünse standart kütüphane tercih edilir.

## Lisans

Özgün proje gibi GPL-3.0 (kök dizindeki `LICENSE`).

## Teslim paketi

```bash
python3 scripts/teslim.py            # dist/OnyuklemeSagligi.zip
python3 scripts/teslim.py --draft    # rapor ya da video bağlantısı henüz yoksa
```

Paket `HEAD`'deki commit'lenmiş dosyalardan üretilir (`source_code/`);
`README.md`, `technical_report.pdf` ve `VIDEO_LINK.txt` yanına eklenir.
Zip'i `unzip` ya da dosya yöneticisiyle açın: Python'un `zipfile`
modülü dosya izinlerini korumaz ve `src/BootHealthHelper.py`
çalıştırılabilir olmaz.
Ayrıntılar: `python3 scripts/teslim.py --help`.
