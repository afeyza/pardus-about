# Doğrulama: test ortamı, açık doğrulamalar ve araç karşılaştırması

Bu belge #7 (test ortamı ve açık doğrulamalar) ile #14 (karşılaştırma
matrisi, yanlış alarm ve başarısızlık testleri) sonuçlarını toplar.
"Doğrulanmış bulgular" tablosu, sapmalar belgesi yazıldığında oraya
taşınmak üzere hazırlandı.

Durum: 28 Kasım 2026. Kurulu bir Pardus 25.2 EFI sistemi henüz yok
(aşağıdaki "Ortamlar"a bakınız). Her sonucun yanında nasıl elde
edildiği yazılıdır:

- **ölçüldü**: dosya ya da sistem üzerinde komut çalıştırılarak görüldü.
- **kaynaktan**: Pardus paketlerinin kaynak kodu ya da yapılandırması
  okunarak çıkarıldı; kurulu sistemde ayrıca görülmesi gerekiyor.
- **açık**: henüz yapılamadı.

## Ortamlar

| Ortam | Ne sağlıyor | Ne sağlamıyor |
|---|---|---|
| Pardus 25.2 kapsayıcısı: resmî `pardus/yirmibes:2` imajı (`VERSION_ID="25.2"`), root olmadan `udocker` (proot kipi) ile | Pardus depolarından paket kurma, paketlerdeki EFI dosyaları ve çekirdek, `sbverify`, `pesign`, `mokutil` | Kendi çekirdeği, EFI değişkenleri, `/boot/efi`, açılış. Kapsayıcı hiçbir zaman EFI sistemi gibi davranamaz. |
| Pardus 25.2 XFCE ISO'su (`.disk/info`: "Binary 20260717-01:32") | ISO'daki EFI dosyaları, canlı çekirdek, paket havuzu. Dosyalar ISO indirilmeden HTTP aralık istekleriyle okundu; paket ve dosya listeleri ISO'nun yanında yayımlanan `.packages` ve `.contents` dosyalarından | Kurulum sonrası durum |
| Laboratuvar makinesi: gerçek UEFI donanım, Debian 13, Secure Boot kapalı | Gerçek `efivars`, `mokutil` karşılaştırması, root olmadan ESP erişimi, `pkexec` reddi | Pardus değil. shim paketi (`1.51~1+deb13u1+16.1-2~deb13u1`) ve çekirdek (`6.12.118-1`) Pardus'takiyle aynı sürüm; çekirdek dosyası bayt bayt aynı (aşağıda). |
| Kurulu Pardus 25.2 EFI sanal makinesi | – | **Yok.** Laboratuvar makinesinde KVM yok (`/dev/kvm` yok); QEMU yalnızca yazılım öykünmesiyle (TCG) çalışır. Kurulum için kendi bilgisayarda VirtualBox ya da QEMU + OVMF gerekiyor. |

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
| 4 | Kurulu `grubx64.efi` imzalı mı, özeti paketteki dosyayla aynı mı? | Kurulu dosya bir paketten kopyalanmıyor, kurulumda `grub-install` tarafından üretiliyor. Debian'ın `grub-install` yaması, `/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed` yoksa Secure Boot kipini kapatıyor (`uefi_secure_boot = 0`) ve imzasız, o makineye özel bir GRUB yazıyor. Pardus'ta bu dosya yok (bulgu 1). Yani kurulu GRUB imzasız ve özeti makineden makineye değişebilir; paketteki bir dosyayla karşılaştırılamaz. | kaynaktan: `grub2_2.12-9+deb13u4pardus1`, `debian/patches/install-signed.patch` |
| 5 | Kurulu sistemde shim EFI bölümüne kopyalanıyor mu? | Büyük olasılıkla hayır. Aynı yama, imzalı GRUB yoksa shim'i de kopyalamıyor. Ayrıca `pardus-installer` (ISO'da 4.0.1) hedefe yalnızca `grub-efi-amd64`, `-bin` ve `-unsigned` paketlerini kuruyor; canlı sistemin paket listesinde `shim-signed` yok. Sonuç: yardımcı araç kurulu bir Pardus'ta `shim` için `missing` bildirecek. | kaynaktan: `scripts/fetch-pkg-debian.sh`, ISO `.packages` |
| 6 | EFI bölümündeki dizin adı `EFI/pardus` mu? | Evet. `pardus-installer` `grub-install --bootloader-id=pardus` çalıştırıyor (`configs/config.yaml`: `distro_codename: pardus`); başarısız olursa `--removable` ile `EFI/BOOT/BOOTX64.EFI`'ye yazıyor. Debian kurucusu yolunda da `GRUB_DISTRIBUTOR` "Pardus GNU/Linux" olduğundan dizin `pardus` oluyor. Yardımcı aracın yolları doğru. | kaynaktan; kapsayıcıda `/etc/default/grub` ölçüldü |
| 7 | `/boot/efi` izinleri ve bağlama seçenekleri | `pardus-installer` `/etc/fstab`'a `/boot/efi` için `umask`/`fmask` olmadan `defaults` yazıyor. FAT dosya sistemi bu durumda bağlayan sürecin umask'ını (genellikle `0022`) kullanır, yani **EFI bölümü normal kullanıcıya okunabilir** olur. Debian kurucusu (ISO'da `install/` altında, ayrı bir seçenek) `umask=0077` yazar; bu laboratuvar makinesinde de `fmask=0077,dmask=0077` görüldü ve normal kullanıcı `/boot/efi/EFI`'ye giremedi. | kaynaktan (`installer.py`, `write_fstab`); Debian tarafı ölçüldü. Kurulu Pardus'ta `findmnt /boot/efi` ile görülmeli: **açık** |
| 8 | `/boot/vmlinuz-*` izinleri ve imzası | Paket içinde `-rw-r--r-- root/root` (normal kullanıcı okuyabilir). Çekirdek `linux-signed-amd64` kaynak paketinden, "Debian Secure Boot Signer 2022 - linux" ile imzalı. Pardus'un `6.12.118-1` çekirdeği Debian 13'ünkiyle bayt bayt aynı (SHA-256 `f080f76a…0b2d`). | ölçüldü |
| 9 | Canlı USB'de çekirdeğin adı | ISO'da hem `/live/vmlinuz` hem `/live/vmlinuz-6.12.95+deb13-amd64` var (canlı sistemde `/run/live/medium/live/`). `collect.py` önce `vmlinuz`'u seçiyor; bu doğru. Canlı çekirdek de Debian imzalı. | ölçüldü (ISO) |
| 10 | `efivars.py` sonucu `mokutil` ile aynı mı? | Evet, gerçek donanımda dört değerde de aynı (aşağıdaki tablo). `MokListRT` tek bir X.509 içeriyor (Debian Secure Boot CA, shim'in gömülü sertifikası). `SbatLevelRT` yalnızca `sbat,1,2021030218` başlığından ibaret, yani `sbat_level` `{}` oluyor; `mokutil --list-sbat-revocations` de aynı satırı veriyor. | ölçüldü (Debian 13, aynı shim) |
| 11 | GRUB'un SBAT sürümü | Pardus GRUB'unun `.sbat` bölümü `grub,5` diyor; Debian'ın aynı kaynaktan ürettiği GRUB `grub,7` diyor (Pardus `debian/sbat.pardus.csv.in` dosyasını kullanıyor). shim 16.1'in gömülü SBAT seviyesi (`previous` ve `latest`) `grub,5` istiyor; yani Pardus GRUB'u bugün **iptal edilmiş sayılmıyor**, ancak tam sınırda. | ölçüldü (`.sbat`, `.sbatlevel` bölümleri); kaynaktan |

### Açık kalanlar

Kurulu bir Pardus 25.2 EFI sisteminde yapılması gerekenler:

- `findmnt -o OPTIONS /boot/efi` ve `ls -l /boot/efi/EFI/pardus` (bulgu 7).
- `ls /boot/efi/EFI/pardus/` içinde shim var mı; `sbverify --list` ile
  GRUB imzası (bulgu 4 ve 5).
- `dpkg -l | grep -E 'shim|signed'` (bulgu 1 ve 5).
- Secure Boot açıkken `mokutil --sb-state`, `--list-enrolled`,
  `--list-sbat-revocations` ile `efivars.py` karşılaştırması
  (`python3 tests/compare_tools.py efivars`).
- Hangi kurucunun (canlı `pardus-installer` mı, Debian kurucusu mu)
  varsayılan olduğu ve iki yolun sonucunun farkı.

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

### EFI değişkenleri: `efivars.py` ve `mokutil`

Laboratuvar makinesinde (gerçek UEFI, Secure Boot kapalı, shim ile
açılmış), `python3 tests/compare_tools.py efivars`:

| Değer | efivars.py | mokutil | Uyumlu |
|---|---|---|---|
| SecureBoot | `False` | `False` | evet |
| MokSBStateRT (doğrulama kapalı) | `False` | `False` | evet |
| MokListRT X.509 sayısı | `1` | `1` | evet |
| SbatLevelRT bileşenleri | `{}` | `{}` | evet |

### Ortamlara göre kapsam

| Ortam | Dosyalar | Değişkenler | Durum |
|---|---|---|---|
| UEFI (gerçek donanım, Debian 13) | çekirdek | dört değer de uyumlu | yapıldı |
| Pardus 25.2 paketleri ve ISO'su | 11 dosya uyumlu | – | yapıldı |
| Test verisi (`tests/fixtures/roots/`, #8) | sahte dosyalar | sahte değişkenler | #8 ile birlikte birim testinde |
| Legacy (BIOS) | – | – | **açık**: sanal makine gerekiyor |
| Secure Boot açık sanal makine | – | – | **açık**: sanal makine gerekiyor (OVMF + Microsoft anahtarları) |
| `fwupdmgr security` | – | – | **açık**: çalışan `fwupd` hizmeti ve gerçek donanım gerekiyor; kapsayıcıda olmuyor |

## Başarısızlık senaryoları (#14)

| Senaryo | Nasıl denendi | Modülün davranışı | Değerlendirme |
|---|---|---|---|
| Yetki reddi | Laboratuvar makinesinde etkin bir parola penceresi olmadan `pkexec` | `pkexec` 127 ile çıkıyor ("No authentication agent found"). Yardımcı araç hiç çalışmıyor; sözleşmeye göre arayüz `esp`'yi `null` bırakır → `esp_not_checked`. | beklenen. 126 (pencere kapatıldı) masaüstü oturumunda denenmeli. |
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

Kural motoru (#5) ve birleştirme (#12) henüz yazılmadığı için bulgu
düzeyinde test yapılamadı; aşağıdakiler durum nesnesinden ve
`mimari.md`'deki koşullardan çıkarıldı. #12 bitince yeniden
denenmeli. Her biri için ayrı issue açılması önerilir.

1. **`packages.grub-efi-amd64-signed` yanıltıcı.** Pardus'ta paket kurulu
   olsa bile imzalı GRUB anlamına gelmiyor (bulgu 1). Bu alan bir kural
   ya da mesajda "imzalı GRUB paketi kurulu" diye kullanılmamalı.
2. **Kurulu Pardus'ta shim yok, bu "kontrol yapılamadı" değil.** Bulgu 5
   doğruysa yardımcı araç her standart kurulumda `shim` için `missing`
   döner ve birleştirme kuralı 2 gereği her seferinde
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
5. **ESP normal kullanıcıya açık olabilir.** Bulgu 7 kurulu sistemde
   doğrulanırsa `pardus-installer` ile kurulmuş sistemlerde EFI bölümü
   root olmadan da okunabiliyor. Bu bir yanlış alarm değil, ama raporda
   yardımcı aracın gerekçesi yazılırken iki kurucu ayrımı belirtilmeli.

6. **Doğrulama kapalıyken `sb_on_grub_changed` yanlış alarm verir.**
   `MokSBStateRT` = 1 iken shim GRUB'u denetlemez; imzasız Pardus
   GRUB'u bu yüzden açılır ve özetinin `MokListRT`'de olmaması
   beklenen bir durumdur. Ama `mimari.md`'deki koşul ("Secure Boot
   açık, GRUB imzasız ve özeti `MokListRT`'de yok") sağlandığı için
   "açılıştan sonra diskteki GRUB değişmiş olmalı" uyarısı çıkar.
   Öneri: `shim_validation_disabled` varken `sb_on_*` bulguları
   üretilmesin. Bu durum #8'deki `shim_validation_disabled` kök
   dizinine not edildi.

Bulunan durumlardan 1, 2 ve 11 Pardus'a yapılacak durum bildiriminde
(#19) kanıt olarak kullanılabilir.
