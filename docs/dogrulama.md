# Doğrulama: test ortamı, açık doğrulamalar ve araç karşılaştırması

Bu belge #7 (test ortamı ve açık doğrulamalar) ile #14 (karşılaştırma
matrisi, yanlış alarm ve başarısızlık testleri) sonuçlarını toplar.
"Doğrulanmış bulgular" tablosu, sapmalar belgesi yazıldığında oraya
taşınmak üzere hazırlandı.

Durum: 3 Aralık 2026 (ikinci kurulumla yeniden ölçüldü). 28 Kasım'daki kaynak koddan çıkarımlar, 1
Aralık'ta gerçek UEFI firmware'i olan sanal makinelerde ve sanal
makineye Pardus'un kendi kurucusuyla yapılan bir kurulumda ölçüldü.
Her sonucun yanında nasıl elde edildiği yazılıdır:

- **ölçüldü**: dosya ya da sistem üzerinde komut çalıştırılarak görüldü.
- **VM'de ölçüldü**: aşağıdaki sanal makinelerde, açılış sırasında ya
  da açılmış Pardus 25.2 içinde görüldü.
- **kaynaktan**: Pardus paketlerinin kaynak kodu ya da yapılandırması
  okunarak çıkarıldı; kurulu sistemde ayrıca görülmesi gerekiyor.
- **açık**: henüz yapılamadı.

## Ortamlar

| Ortam | Ne sağlıyor | Ne sağlamıyor |
|---|---|---|
| Pardus 25.2 kapsayıcısı: resmî `pardus/yirmibes:2` imajı (`VERSION_ID="25.2"`), root olmadan `udocker` (proot kipi) ile | Pardus depolarından paket kurma, paketlerdeki EFI dosyaları ve çekirdek, `sbverify`, `pesign`, `mokutil` | Kendi çekirdeği, EFI değişkenleri, `/boot/efi`, açılış. Kapsayıcı hiçbir zaman EFI sistemi gibi davranamaz. |
| Pardus 25.2 XFCE ISO'su (`.disk/info`: "Binary 20260717-01:32") | ISO'daki EFI dosyaları, canlı çekirdek, paket havuzu. Dosyalar ISO indirilmeden HTTP aralık istekleriyle okundu; paket ve dosya listeleri ISO'nun yanında yayımlanan `.packages` ve `.contents` dosyalarından | Kurulum sonrası durum |
| Laboratuvar makinesi: gerçek UEFI donanım, Debian 13, Secure Boot kapalı | Gerçek `efivars`, `mokutil` karşılaştırması, root olmadan ESP erişimi, `pkexec` reddi | Pardus değil. shim paketi (`1.51~1+deb13u1+16.1-2~deb13u1`) ve çekirdek (`6.12.118-1`) Pardus'takiyle aynı sürüm; çekirdek dosyası bayt bayt aynı (aşağıda). |
| QEMU + OVMF sanal makineleri (KVM ile), Pardus 25.2 XFCE ISO'su (MD5 doğrulandı) | Gerçek UEFI firmware'i ve EFI değişkenleri: Secure Boot açık (Microsoft anahtarları), kapalı (anahtarlar kayıtlı), Setup Mode, Secure Boot desteği olmayan firmware, Legacy BIOS (SeaBIOS). Canlı oturumda ve kurulu sistemde modülün kendisi çalıştırıldı. Betikler: `tests/vm/` | Gerçek donanım firmware'i değil; OVMF, Pardus'un hedeflediği çoğu bilgisayardaki firmware ile aynı UEFI kurallarını uygular. |
| Sanal makineye kurulu Pardus 25.2 | `pardus-installer` 4.0.1'in kurulum motoru, GUI'nin "otomatik kurulum" değerleriyle (tüm disk, ext4, Türkçe klavye) çalıştırıldı; ardından kurulu sistem açıldı | Debian kurucusu ("Graphical Installer") yolu denenmedi |
| İkinci kurulum: Ubuntu 22.04 ana makinesi, kapsayıcısız QEMU 6.2 + OVMF (`PARDUS_VM_NATIVE=1`), 3 Aralık 2026 | Aynı ISO ve aynı kurucu değerleriyle bağımsız bir kurulum; bulgu 4–7'deki ölçümler yeniden yapıldı, sonuçlar `tests/vm/results/` altında | – |

Kapsayıcıyı yeniden kurmak için:

```bash
python3 -m venv venv && venv/bin/pip install udocker
venv/bin/udocker install
venv/bin/udocker pull pardus/yirmibes:2
venv/bin/udocker create --name=pardus252 pardus/yirmibes:2
venv/bin/udocker setup --execmode=P1 pardus252
# İmajda ca-certificates yok, Pardus aynaları HTTPS'ye yönlendiriyor:
# bir kez ana makinenin CA dosyası kapsayıcının /etc/ssl/certs/ altına
# kopyalanır ve apt'ye gösterilir (Acquire::https::CaInfo).
venv/bin/udocker run -v "$PWD:/src" pardus252 /bin/bash
apt-get install -y --no-install-recommends ca-certificates shim-signed \
    grub-efi-amd64-signed grub-efi-amd64-bin sbsigntool pesign mokutil python3
```

`linux-image-amd64` kapsayıcıda kurulamıyor (udocker ana makinenin
`/lib/modules` dizinini bağlıyor, paketin kurulum betiği oraya
yazamıyor). Çekirdek dosyası paket açılarak alındı:
`dpkg-deb --fsys-tarfile linux-image-*.deb | tar -x ./boot`.

## Doğrulanmış bulgular (#7)

| # | Soru | Sonuç | Nasıl |
|---|---|---|---|
| 1 | Paket adları Pardus 25.2'de `shim-signed` ve `grub-efi-amd64-signed` mi? | İki paket de bu adla var. **Ancak Pardus'un `grub-efi-amd64-signed` paketi (`2.12-9+deb13u4pardus1`, ISO'da `2.12-9+deb13u2pardus1`) içi boş bir pakettir**: açıklaması "Dummy package.", içinde hiçbir EFI dosyası yok, yalnızca `grub-efi-amd64-bin`'e bağımlı. Debian'ın gerçek imzalı paketi (`1+2.12+9+deb13u4`) `yirmibes-deb` deposunda duruyor, ama sürüm karşılaştırmasında Pardus paketi önde olduğu için (`2.12-…` > `1+2.12…`) kurulmuyor. | ölçüldü: `apt-cache madison`, `dpkg -L`, `dpkg-deb -c` |
| 2 | ISO'daki `grubx64.efi` imzalı mı? | Hayır, imza tablosu yok (`pe.py`, `sbverify`, `pesign` aynı sonucu veriyor). Dosya, Pardus'un `grub-efi-amd64-unsigned 2.12-9+deb13u2pardus1` paketindeki `/usr/lib/grub/x86_64-efi/monolithic/gcdx64.efi` ile bayt bayt aynı (SHA-256 `0259ef21…e935`). Debian'da aynı dosyanın imzalı sürümü (`gcdx64.efi.signed`) var. | ölçüldü |
| 3 | ISO'daki `bootx64.efi` ne? | `shim-signed 1.51~1+deb13u1+16.1-2~deb13u1` paketindeki `shimx64.efi.signed` ile aynı (SHA-256 `e103c5d0…397b`). İki imza var: Microsoft UEFI CA 2011 ve Microsoft UEFI CA 2023. `mmx64.efi` Debian imzalı. Depodaki `tests/fixtures/efi/` dosyaları ISO'dakilerle aynı. | ölçüldü |
| 4 | Kurulu `grubx64.efi` imzalı mı, özeti paketteki dosyayla aynı mı? | **İmzasız** (`sbverify`: "No signature table present"). Dosya bir paketten kopyalanmıyor; kurulumda `grub-install` tarafından üretiliyor (147 456 bayt, SHA-256 `349f0e4e…7d9a`). Kurulu sistemde `grub-install`'ın ürettiği `/boot/grub/x86_64-efi/core.efi` ile bayt bayt aynı; paketlerdeki dört EFI görüntüsünün (`grub-efi-amd64-unsigned`: `monolithic/grubx64.efi` `ef02b99e…`, `gcdx64.efi` `0259ef21…`, `grubnetx64.efi`, `grubnetx64-installer.efi`) hiçbiriyle aynı değil; `core.efi` hiçbir pakete ait değil. Neden: Debian'ın `grub-install` yaması `/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed` yoksa Secure Boot kipini kapatıyor (`uefi_secure_boot = 0`); kurulu sistemde `/usr/lib/grub/x86_64-efi-signed/` dizini yok (bulgu 1). İkinci, bağımsız bir kurulum (başka ana makine, kapsayıcısız QEMU 6.2) aynı özeti verdi: aynı ISO ve aynı kurucu değerleriyle üretilen GRUB tekrarlanabilir. | VM'de ölçüldü (`sha256sum`, `dpkg -S`, iki ayrı kurulum); neden kaynaktan (`debian/patches/install-signed.patch`), dizinin yokluğu VM'de ölçüldü |
| 5 | Kurulu sistemde shim EFI bölümüne kopyalanıyor mu? | **Hayır.** EFI bölümünde yalnızca `EFI/pardus/grubx64.efi` var; `shimx64.efi`, `mmx64.efi` ve `EFI/BOOT/BOOTX64.EFI` yok. `shim-signed` ve `grub-efi-amd64-signed` kurulu değil. Firmware'deki `pardus` önyükleme girdisi doğrudan `\EFI\pardus\grubx64.efi`'yi gösteriyor; shim zincirde hiç yok, bu yüzden `MokListRT` ve `SbatLevelRT` değişkenleri de yok. Yardımcı araç `shim` ve `fallback` için `missing` bildiriyor. | VM'de ölçüldü (`efibootmgr -v`, `ls /boot/efi`, `dpkg -l`) |
| 6 | EFI bölümündeki dizin adı `EFI/pardus` mu? | Evet. Kurucu günlüğü: `grub-install --bootloader-id=pardus --force /dev/vda` ("Installation finished. No error reported."). Yardımcı aracın yolları doğru. | VM'de ölçüldü (`/var/log/pardus-installer.log`) |
| 7 | `/boot/efi` izinleri ve bağlama seçenekleri | `/etc/fstab`: `UUID=… /boot/efi  vfat,rw defaults 0 1`. Bağlama: `fmask=0022,dmask=0022`, dosyalar `-rwxr-xr-x`. **EFI bölümü normal kullanıcıya okunabilir**: yardımcı araç normal kullanıcıyla çalıştırıldığında root ile aynı sonucu verdi. Debian kurucusu `umask=0077` yazar (laboratuvar makinesinde `fmask=0077,dmask=0077`, normal kullanıcı `/boot/efi/EFI`'ye giremedi). | VM'de ölçüldü (`findmnt`, `ls -l`; iki ayrı kurulumda aynı); Debian tarafı ölçüldü |
| 8 | `/boot/vmlinuz-*` izinleri ve imzası | Paket içinde `-rw-r--r-- root/root` (normal kullanıcı okuyabilir). Çekirdek `linux-signed-amd64` kaynak paketinden, "Debian Secure Boot Signer 2022 - linux" ile imzalı. Pardus'un `6.12.118-1` çekirdeği Debian 13'ünkiyle bayt bayt aynı (SHA-256 `f080f76a…0b2d`). | ölçüldü |
| 9 | Canlı USB'de çekirdeğin adı | ISO'da hem `/live/vmlinuz` hem `/live/vmlinuz-6.12.95+deb13-amd64` var (canlı sistemde `/run/live/medium/live/`). `collect.py` önce `vmlinuz`'u seçiyor; bu doğru. Canlı çekirdek de Debian imzalı. | ölçüldü (ISO) |
| 10 | `efivars.py` sonucu `mokutil` ile aynı mı? | Evet, gerçek donanımda dört değerde de aynı (aşağıdaki tablo). `MokListRT` tek bir X.509 içeriyor (Debian Secure Boot CA, shim'in gömülü sertifikası). `SbatLevelRT` yalnızca `sbat,1,2021030218` başlığından ibaret, yani `sbat_level` `{}` oluyor; `mokutil --list-sbat-revocations` de aynı satırı veriyor. | ölçüldü (Debian 13, aynı shim) |
| 11 | GRUB'un SBAT sürümü | Pardus GRUB'unun `.sbat` bölümü `grub,5` diyor; Debian'ın aynı kaynaktan ürettiği GRUB `grub,7` diyor (Pardus `debian/sbat.pardus.csv.in` dosyasını kullanıyor). shim 16.1'in gömülü SBAT seviyesi (`previous` ve `latest`) `grub,5` istiyor; yani Pardus GRUB'u bugün **iptal edilmiş sayılmıyor**, ancak tam sınırda. | ölçüldü (`.sbat`, `.sbatlevel` bölümleri); kaynaktan |
| 12 | Secure Boot açıkken ISO açılıyor mu? | **Hayır.** shim imzasız GRUB'u reddediyor: "Verification failed: (0x1A) Security Violation". OK'e basınca shim MOK yönetimini (`mmx64.efi`) açıyor, süre dolunca aynı hata tekrar geliyor. Kullanıcı Secure Boot açık bir bilgisayarda Pardus 25.2 kurucusunu başlatamıyor. Ekran görüntüleri: `docs/kanit/sb_on_iso_security_violation.png`, `docs/kanit/sb_on_iso_mok_management.png`. | VM'de ölçüldü (`sb_on`) |
| 13 | Kurulu sistemde Secure Boot açılırsa ne olur? | **Sistem açılmıyor.** Firmware `\EFI\pardus\grubx64.efi`'yi "Access Denied" ile reddediyor, başka önyükleme girdisi olmadığı için "No bootable option or device was found." diyor. shim zincirde olmadığı için MOK'a özet kaydetme yolu da yok. Secure Boot kapatılınca sistem yeniden açılıyor. Ekran görüntüsü: `docs/kanit/sb_on_installed_access_denied.png`. | VM'de ölçüldü |
| 14 | Kurulu GRUB'da `.sbat` bölümü var mı? | **Yok** (`pe.sbat: null`). `grub-install`'ın kurulumda ürettiği görüntüye SBAT eklenmiyor; ISO'daki hazır GRUB'da var (`grub,5`). Kurulu sistemde `grub_sbat_revoked` kuralı değerlendirilemez. | VM'de ölçüldü |
| 15 | Önyükleme girdisi silinirse sistem açılır mı? | **Hayır.** `EFI/BOOT/BOOTX64.EFI` (yedek önyükleyici) olmadığı için firmware'in önyükleme girdileri silindiğinde (ör. CMOS sıfırlama, bazı firmware güncellemeleri) kurulu sistem açılmıyor; VM'de değişken deposu sıfırlanınca firmware kendi menüsüne düştü. | VM'de ölçüldü |
| 16 | Canlı USB'de modül neyi görüyor? | `collect.py` canlı oturumu ve `/run/live/medium/live/vmlinuz`'u (imzalı) doğru buluyor. Yardımcı araç `esp_not_mounted` bildiriyor; oysa açılışta kullanılan dosyalar `/run/live/medium/EFI/boot/` altında ve ISO'dakilerle aynı. Canlı oturumda modül önyükleme zincirini hiç göremiyor. | VM'de ölçüldü |

### Açık kalanlar

- **Debian kurucusu yolu.** ISO'daki "Graphical Installer" `umask=0077`
  yazar ve `shim-signed` kurar; ama imzalı GRUB olmadığı için
  `grub-install` shim'i yine kopyalamaz (bulgu 4). VM'de
  denenmedi; hangi kurucunun varsayılan olduğu (masaüstündeki "Install
  Pardus" kısayolu `pardus-installer`'ı açıyor) raporda belirtilmeli.
- **shim'in zincirde olduğu, Secure Boot açık kurulu sistem.** Pardus'un
  iki kurucusu da bu durumu üretmiyor; `sb_on_*` bulguları ancak elle
  shim kurulmuş sistemlerde ortaya çıkar. Elle kurulum yapılıp
  denenebilir.
- **Gerçek donanım.** OVMF dışındaki firmware'lerde (ör. Lenovo, HP)
  Secure Boot ve Setup Mode davranışı.
- **`fwupdmgr security`** gerçek donanımda (sanal makinede çalışmıyor,
  aşağıda).

## Karşılaştırma matrisi (#14)

### EFI dosyaları: `pe.py` ve bağımsız araçlar

Komut (Pardus 25.2 kapsayıcısında, LIEF `pip` ile kuruldu):

```bash
python3 tests/compare_tools.py files <dosyalar>
```

`pe.py` özeti Authenticode SHA-256'dır; ilk 12 karakter gösteriliyor.
`iso-` ISO'dan, `pkg-` Pardus paketlerinden, `debian-` Debian
deposundan, `host-` laboratuvar makinesinden alınan dosyalardır.

| Dosya | pe.py durum | pe.py imza | sbverify imza | pe.py özet | pesign özet | LIEF özet | SBAT | Uyumlu |
|---|---|---|---|---|---|---|---|---|
| `debian-1+2.12+9+deb13u4-grubx64.efi.signed` | ok | 1 | 1 | 4723da70afd5 | 4723da70afd5 | 4723da70afd5 | sbat 1, grub 7, grub.debian 5, grub.debian13 1, grub.peimage 2 | evet |
| `host-debian13-vmlinuz-6.12.118` | ok | 1 | 1 | 798246871df7 | 798246871df7 | 798246871df7 | – | evet |
| `iso-EFI-boot-bootx64.efi` | ok | 2 | 2 | f4166948f7ad | f4166948f7ad | f4166948f7ad | sbat 1, shim 4, shim.debian 1 | evet |
| `iso-EFI-boot-grubx64.efi` | ok | 0 | 0 | 3972b98e31fc | 3972b98e31fc | 3972b98e31fc | sbat 1, grub 5, grub.debian 5, grub.pardus 5, grub.debian13 1, grub.pardus25 1, grub.peimage 2 | evet |
| `iso-EFI-boot-mmx64.efi` | ok | 1 | 1 | 5cb9650a3f51 | 5cb9650a3f51 | 5cb9650a3f51 | sbat 1, shim 4, shim.debian 1 | evet |
| `iso-live-vmlinuz-6.12.95` | ok | 1 | 1 | b2557b04fba1 | b2557b04fba1 | b2557b04fba1 | – | evet |
| `pkg-fbx64.efi.signed` | ok | 1 | 1 | 7a9f55ea20a2 | 7a9f55ea20a2 | 7a9f55ea20a2 | sbat 1, shim 4, shim.debian 1 | evet |
| `pkg-mmx64.efi.signed` | ok | 1 | 1 | 5cb9650a3f51 | 5cb9650a3f51 | 5cb9650a3f51 | sbat 1, shim 4, shim.debian 1 | evet |
| `pkg-pardus-deb13u2pardus1-gcdx64.efi` | ok | 0 | 0 | 3972b98e31fc | 3972b98e31fc | 3972b98e31fc | sbat 1, grub 5, grub.debian 5, grub.pardus 5, grub.debian13 1, grub.pardus25 1, grub.peimage 2 | evet |
| `pkg-pardus-deb13u4pardus1-grubx64.efi` | ok | 0 | 0 | 48d74b1880c0 | 48d74b1880c0 | 48d74b1880c0 | sbat 1, grub 5, grub.debian 5, grub.pardus 5, grub.debian13 1, grub.pardus25 1, grub.peimage 2 | evet |
| `pkg-shimx64.efi.signed` | ok | 2 | 2 | f4166948f7ad | f4166948f7ad | f4166948f7ad | sbat 1, shim 4, shim.debian 1 | evet |
| `pkg-vmlinuz-6.12.118` | ok | 1 | 1 | 798246871df7 | 798246871df7 | 798246871df7 | – | evet |

Sonuç: 12 gerçek dosyanın hepsinde imza sayısı `sbverify` ile,
Authenticode özeti hem `pesign` hem LIEF ile aynı. `.vendor_cert` gibi
uzun bölüm adları ve SBAT bölümleri gerçek shim ve GRUB dosyalarında
doğru okunuyor (mimari.md'deki "gerçek dosyalarla sınanmadı" notu
bununla kapanabilir).

### EFI değişkenleri: modül ve `mokutil`

`python3 tests/compare_tools.py efivars`, modülün vardığı sonucu
(`collect.py`) `mokutil` ile karşılaştırır. "değişken yok": değişken
mevcut değil (shim sistemi açmadı); modül "bilinmiyor" (`null`),
`mokutil` boş liste der. "mokutil bildirmiyor": `mokutil` Secure Boot
desteği olmayan firmware'de anahtar listelemeyi reddediyor.

| Ortam | Secure Boot | Setup Mode | doğrulama kapalı | MokListRT X.509 | SbatLevelRT | Sonuç |
|---|---|---|---|---|---|---|
| Laboratuvar makinesi (gerçek UEFI, Debian 13, shim ile) | kapalı | hayır | hayır | 1 | `{}` | 5/5 uyumlu |
| VM, canlı ISO, Secure Boot kapalı (anahtarlar kayıtlı) | kapalı | hayır | hayır | 1 | `{}` | 5/5 uyumlu |
| VM, canlı ISO, Setup Mode | kapalı | **evet** | hayır | 1 | `{}` | 5/5 uyumlu |
| VM, canlı ISO, Secure Boot desteği olmayan firmware | kapalı | hayır | hayır | 1 | `{}` | 3/3 uyumlu, 2 "mokutil bildirmiyor" |
| VM, canlı ISO, Legacy BIOS | – (`uefi: false`) | – | – | – | – | 3/3 uyumlu, 2 "değişken yok" |
| VM, kurulu Pardus 25.2, Secure Boot kapalı | kapalı | hayır | hayır | – | – | 3/3 uyumlu, 2 "değişken yok" |
| VM, Secure Boot açık | – | – | – | – | – | ISO ve kurulu sistem açılmıyor (bulgu 12, 13); ölçüm yapılamaz |

Kurulu sistemde modül normal kullanıcıyla ve root ile çalıştırıldı;
`collect.py` ve yardımcı aracın çıktısı ikisinde de aynı.

İkinci ortamda (kapsayıcısız QEMU 6.2, 4 Aralık) kurulu sistem ve
canlı ISO `sb_off_keys`, `setup_mode`, `no_sb` kiplerinde yeniden
ölçüldü; sonuçlar yukarıdakiyle aynı (`tests/vm/results/`). Dikkat:
Ubuntu'nun `OVMF_CODE_4M.fd` dosyası Secure Boot destekli derlenmiş
(paketin `README.Debian`'ı: "technically supports Secure Boot"); bu
dosyayla `no_sb` kipi aslında `setup_mode` olur (`mokutil`: "Platform is
in Setup Mode", modül `setup_mode` uyarısı veriyor, iki araç uyumlu).
Secure Boot desteği olmayan firmware için Debian 13'ün (Pardus 25.2 ile
aynı) `ovmf 2025.02-8+deb13u1` paketi kullanıldı (`OVMF_DIR`,
`tests/vm/README.md`); bu firmware ile `mokutil` "This system doesn't
support Secure Boot" diyor ve sonuç yukarıdaki satırla aynı.

### Ortamlara göre kapsam

| Ortam | Dosyalar | Değişkenler | Durum |
|---|---|---|---|
| UEFI (gerçek donanım, Debian 13) | çekirdek | uyumlu | yapıldı |
| Pardus 25.2 paketleri ve ISO'su | 11 dosya uyumlu | – | yapıldı |
| UEFI VM: Secure Boot kapalı, Setup Mode, desteksiz firmware (canlı) | ISO'daki dosyaların özetleri aynı | uyumlu | yapıldı |
| UEFI VM: kurulu Pardus 25.2 | kurulu GRUB `sbverify` ile aynı sonuç (imzasız) | uyumlu | yapıldı |
| Legacy (BIOS) VM | – | `uefi: false` → `legacy_boot` | yapıldı |
| Secure Boot açık VM | – | – | açılış reddediliyor (bulgu 12, 13) |
| Test verisi (`tests/fixtures/roots/`, #8) | sahte dosyalar | sahte değişkenler | birim testinde |
| `fwupdmgr security` | – | – | **sanal makinede ölçülemiyor.** `fwupd` Pardus 25.2 XFCE'de varsayılan olarak kurulu değil; kurulu sistemin geçici bir kopyasına kurulduğunda (`2.0.20-1~deb13u1`) `fwupdmgr security` "HSI unavailable for unprivileged hypervisor" diyor. Gerçek donanımda yapılmalı. |

## Başarısızlık senaryoları (#14)

| Senaryo | Nasıl denendi | Modülün davranışı | Değerlendirme |
|---|---|---|---|
| Yetki reddi | Laboratuvar makinesinde etkin bir parola penceresi olmadan `pkexec` | `pkexec` 127 ile çıkıyor ("No authentication agent found"). Yardımcı araç hiç çalışmıyor; sözleşmeye göre arayüz `esp`'yi `null` bırakır → `esp_not_checked`. | beklenen |
| Parola penceresi kapatıldı | Kurulu Pardus 25.2'nin geçici bir kopyasında yardımcı araç ve polkit eylemi kuruldu; XFCE oturumundan `pkexec` (`tests/vm/pkexec_test.py`) | Türkçe parola penceresi açılıyor (`docs/kanit/pkexec_dialog.png`). "Vazgeç"/Esc: `pkexec` **126** ile çıkıyor ("Request dismissed"), yardımcı araç çalışmıyor → arayüz `esp`'yi `null` bırakır → `esp_not_checked`. Doğru parola: 0 ve şemaya uyan `esp` JSON'u. | beklenen |
| Parola tekrar sorulur mu (`auth_admin_keep`) | Aynı oturumda art arda `pkexec` | Aynı süreçten ikinci çağrı parola sormadan 0 dönüyor; **yeni bir süreçten** çağrı yeniden soruyor (polkit izni çağıran sürece bağlı tutuyor). | beklenen; arayüz yardımcı aracı hep aynı süreçten çağırdığı için kullanıcıya bir kez sorulur (#11) |
| ESP okunamıyor | Normal kullanıcı olarak `umask=0077` ile bağlı `/boot/efi` | `pe.inspect_file` → `unreadable`; yardımcı aracın `collect_esp` işlevi üç dosya için de `unreadable` | beklenen; yardımcı aracın neden root gerektirdiğini gösteriyor |
| ESP bağlı değil | `collect_esp` bağlama noktası olmayan bir dizinde | `errors: ["esp_not_mounted"]`, üç dosya `unreadable`, dosyalara bakılmıyor | beklenen |
| Okunamayan değişken | Gerçek değişkenlerin kopyası, `SecureBoot` izni `000` | `SecureBoot` → `unreadable` → `secure_boot: null` | beklenen |
| Kısa değişken | `SetupMode` yalnızca 4 baytlık öznitelik alanı | `malformed` → `setup_mode: null` | beklenen |
| Bozuk MOK listesi | `MokListRT` liste boyu alanı bozuldu | `malformed` → `mok_hashes: null`, `validation_disabled: null` (shim'in açtığı artık bilinmiyor) | beklenen, temkinli |
| Bozuk EFI dosyası: boş, 100 bayt, PE imzası bozuk | `tests/compare_tools.py` | `malformed`; diğer araçlar da dosyayı açamıyor | beklenen |
| Bozuk EFI dosyası: GRUB yarıda kesilmiş | aynı | `malformed`. `sbverify` "imza yok" diyor, LIEF özet hesaplıyor | `pe.py` daha katı: bozuk dosyaya "imzasız" demiyor |
| Bozuk EFI dosyası: sertifika tablosu dosya sonunu aşıyor | aynı | `malformed`. `sbverify` 3 imza sayıyor, `pesign` ve LIEF farklı özetler veriyor | `pe.py` daha katı |
| İmza bloğu bozuk | shim'in son 200 baytı (imza verisi) bozuldu | `signed: true`, 2 imza; diğer araçlar da aynı | **ölçüm sınırı**: imza kriptografik olarak doğrulanmıyor (mimari karar 2, #21). `evidence: signature_present` bu yüzden doğru güç düzeyi. |
| Dosya yok | var olmayan yol | `missing` | beklenen |

## Yanlış alarm ve eksik alarm değerlendirmesi

Aşağıdaki dokuz madde kural motoru (#5) yazılmadan önce durum
nesnesinden ve `mimari.md`'deki koşullardan çıkarılmıştı. 4 Aralık'ta
`rules.py` ile yeniden denendi: `check.sh` artık durum nesnesini
(`collect.py` + yardımcı aracın `esp` alanı, bir de `esp: null`) kural
motoruna veriyor; kurulu sistem ve canlı ISO'daki gerçek durumlar
kullanıldı, bozuk durumlar gerçek durumun tek alanı değiştirilerek
üretildi. Birleştirme (#12) bitince arayüzden de denenmeli.

Gerçek durumlarda kural motorunun sonucu:

| Ortam | `esp` okundu | `esp: null` |
|---|---|---|
| Kurulu Pardus 25.2, Secure Boot kapalı (kullanıcı ve root aynı) | uyarı: `sb_off_grub_unsigned`; bilgi: `sb_off_no_shim` | bilgi: `esp_not_checked` |
| Canlı ISO, Secure Boot kapalı | bilgi: `check_unavailable` (shim), `check_unavailable` (grub) | bilgi: `esp_not_checked` |
| Canlı ISO, Setup Mode | uyarı: `setup_mode`; bilgi: `check_unavailable` ×2 | uyarı: `setup_mode`; bilgi: `esp_not_checked` |
| Canlı ISO, Secure Boot desteği olmayan firmware (Debian OVMF) | bilgi: `check_unavailable` ×2 | bilgi: `esp_not_checked` |

Maddelerin bugünkü durumu:

| # | Madde | Durum (4 Aralık, `rules.py`) |
|---|---|---|
| 1 | `packages.grub-efi-amd64-signed` yanıltıcı | **Giderildi** (kurallar `packages` alanını kullanmıyor). Mesajlar (#9) da kullanmamalı. |
| 2 | Kurulu Pardus'ta shim yok → `check_unavailable` | **Giderildi.** Gerçek kurulu sistemde `sb_off_no_shim` (bilgi) çıkıyor, `check_unavailable` yok. |
| 3 | Bozuk GRUB için eksik alarm | **Sürüyor.** ESP'deki GRUB `malformed` ya da `missing` iken yalnızca bilgi düzeyinde `check_unavailable` (grub) çıkıyor; genel sonuç "bilgi". Issue açılmalı (#5'in devamı). |
| 4 | Bozuk imza "imzalı" görünüyor | **Ölçüm sınırı, değişmedi** (karar 2, #21). Pardus'un kendi kurulumunda shim olmadığı için `sb_off_chain_signed` zaten çıkmıyor. |
| 5 | ESP normal kullanıcıya açık | Kural sorunu değil; iki kurulumda yeniden ölçüldü, kullanıcı ve root sonuçları aynı. |
| 6 | Doğrulama kapalıyken `sb_on_grub_changed` | **Giderildi.** `MokSBStateRT` = 1 iken yalnızca `shim_validation_disabled` çıkıyor; doğrulama açıkken aynı durum `sb_on_grub_changed` veriyor (doğru alarm). |
| 7 | Canlı USB'de EFI incelemesi anlamsız | **Sürüyor**, gerçek canlı oturumda ölçüldü: yardımcı araç `esp_not_mounted` dönüyor, kurallar shim ve GRUB için iki `check_unavailable` üretiyor. Uyarı değil ama kullanıcıdan boşuna parola isteniyor. Arayüz (#10, #11) ve #12'de ele alınmalı. |
| 8 | Kurulu GRUB'da SBAT yok → `check_unavailable` | **Giderildi** (shim yokken SBAT kontrolü atlanıyor, birleştirme kuralı 18). |
| 9 | Yedek önyükleyicinin olmaması | **Giderildi** (kurallar `fallback`'e bakmıyor). |

Ayrıntılar aşağıda (ilk değerlendirme, 1 Aralık):

1. **`packages.grub-efi-amd64-signed` yanıltıcı.** Pardus'ta paket kurulu
   olsa bile imzalı GRUB anlamına gelmiyor (bulgu 1). Bu alan bir kural
   ya da mesajda "imzalı GRUB paketi kurulu" diye kullanılmamalı.
2. **Kurulu Pardus'ta shim yok, bu "kontrol yapılamadı" değil.** Kurulu
   VM'de ölçüldü (bulgu 5): yardımcı araç her standart kurulumda `shim`
   ve `fallback` için `missing` döner ve birleştirme kuralı 2 gereği her seferinde
   `check_unavailable` (shim) çıkar. Bu, her kullanıcıda görülen
   gereksiz bir bilgi satırı olur. Öneri: ESP'de shim'in olmaması bilinen
   bir durum olarak ele alınsın (zincirde shim yok), `check_unavailable`
   yalnızca `unreadable` ve `malformed` için kullanılsın.
3. **Bozuk GRUB için eksik alarm.** EFI bölümündeki GRUB `malformed` ise
   şu an `check_unavailable` çıkıyor ve önerilen adım "İşlem
   gerekmiyor". Oysa bozuk bir önyükleyici gerçek bir sorun. Öneri:
   ESP'deki dosya `malformed` ise ayrı bir uyarı.
4. **Bozuk imza "imzalı" görünüyor.** İmza bloğu bozuk bir dosya için
   `sb_off_chain_signed` ("Secure Boot'u açabilirsiniz") çıkabilir. Geri
   alma adımı ("Açılmazsa BIOS'tan kapatın") bunu karşılıyor; mesajın
   "imzalı" demesi, "geçerli imzalı" dememesi (karar 2) burada önemli.
5. **ESP normal kullanıcıya açık.** Kurulu VM'de ölçüldü (bulgu 7):
   `pardus-installer` ile kurulmuş sistemde EFI bölümü root olmadan
   okunabiliyor ve yardımcı araç normal kullanıcıyla aynı sonucu
   veriyor. Bu bir yanlış alarm değil, ama raporda yardımcı aracın
   gerekçesi yazılırken iki kurucu ayrımı belirtilmeli.
6. **Doğrulama kapalıyken `sb_on_grub_changed` yanlış alarm verir.**
   `MokSBStateRT` = 1 iken shim GRUB'u denetlemez; imzasız Pardus
   GRUB'u bu yüzden açılır ve özetinin `MokListRT`'de olmaması
   beklenen bir durumdur. Ama `mimari.md`'deki koşul ("Secure Boot
   açık, GRUB imzasız ve özeti `MokListRT`'de yok") sağlandığı için
   "açılıştan sonra diskteki GRUB değişmiş olmalı" uyarısı çıkar.
   Öneri: `shim_validation_disabled` varken `sb_on_*` bulguları
   üretilmesin. Bu durum #8'deki `shim_validation_disabled` kök
   dizinine not edildi.
7. **Canlı USB'de EFI incelemesi anlamsız.** Canlı oturumda `/boot/efi`
   yok; yardımcı araç her zaman `esp_not_mounted` döner (bulgu 16).
   Kullanıcıdan parola istemek bir şey kazandırmıyor. Öneri: canlı
   oturumda "EFI bölümünü de incele" düğmesi gösterilmesin ya da
   `/run/live/medium/EFI/boot/` okunsun.
8. **Kurulu GRUB'da SBAT yok.** Bulgu 14: `grub_sbat_revoked` kurulu
   sistemde hiçbir zaman değerlendirilemez. Bu her seferinde
   `check_unavailable` (GRUB SBAT) üretirse gereksiz bir satır olur;
   Secure Boot kapalıyken bu kontrol atlanabilir.
9. **Yedek önyükleyicinin olmaması bir durum, hata değil.** Bulgu 15:
   `fallback` için `missing`, kurulu Pardus'ta beklenen durumdur; bir
   uyarı ya da `check_unavailable` üretmemeli. İstenirse "önyükleme
   girdisi silinirse sistem açılmaz" bilgisi ayrı bir bilgi notu olabilir.

Bulunan durumlardan 1, 2, 4, 5, 11, 12, 13 ve 15 Pardus'a yapılacak
durum bildiriminde (#19) kanıt olarak kullanılabilir.
