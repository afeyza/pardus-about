# Pardus'a durum bildirimi (#19)

Durum: **gönderildi ve yanıtlandı.** Aşağıdaki metin 6 Aralık 2026'da
Pardus forumunda (Genel → Geri Bildirim) yeni konu olarak gönderildi,
7 Aralık sabahı moderatör onayıyla yayımlandı:
https://forum.pardus.org.tr/t/pardus-25-2-grub-efi-amd64-signed-paketi-imzali-grub-icermiyor-secure-boot-acikken-onyukleme-durumu/33897

**Pardus'un yanıtı (7 Aralık 2026, Pardus Destek Ekibi, forum
yöneticisi):** Secure Boot Pardus'ta bilinçli olarak kapalı tutuluyor ve
Pardus 27'de de kapalı olacak. Yeni bir `pardus-installer` yazılıyor ve
bildirimde önerilene benzer bir özellik düşünülüyor.

Bu yanıt, aşağıdaki ilk sorunun ("bilinçli bir tercih mi?") cevabıdır;
`docs/pardus-dogrulama.md`'de çıkarım olarak yazılan gerekçe böylece
Pardus tarafından doğrulandı.

Dil, 19 Ekim kararına göre "hata" değil "tespit edilen durum"dur.

---

**Başlık:** Pardus 25.2: `grub-efi-amd64-signed` paketi imzalı GRUB
içermiyor; Secure Boot açıkken önyükleme durumu

Merhaba,

TOBB ETÜ BİL461 dersi kapsamında pardus-about'a salt okunur bir
"Önyükleme Sağlığı" modülü geliştirirken Pardus 25.2'nin UEFI Secure
Boot zincirinde aşağıdaki durumu tespit ettik. Bilginize sunar,
değerlendirmenizi rica ederiz.

### Tespit edilen durum

1. `yirmibes` deposundaki `grub-efi-amd64-signed 2.12-9+deb13u4pardus1`
   paketi (ISO'da `2.12-9+deb13u2pardus1`) "Dummy package."
   açıklamalı ve içinde EFI dosyası yok; yalnızca
   `grub-efi-amd64-bin`'e bağımlı. Debian'ın imzalı paketi
   (`1+2.12+9+deb13u4`) `yirmibes-deb` deposunda duruyor, ancak sürüm
   karşılaştırmasında Pardus paketi önde olduğu için kurulmuyor.
2. Pardus 25.2 XFCE ISO'sundaki (`.disk/info`: 20260717-01:32)
   `EFI/boot/grubx64.efi` imza tablosu içermiyor. Dosya, Pardus'un
   `grub-efi-amd64-unsigned 2.12-9+deb13u2pardus1` paketindeki
   `/usr/lib/grub/x86_64-efi/monolithic/gcdx64.efi` ile bayt bayt aynı.
   `EFI/boot/bootx64.efi` ise Microsoft imzalı shim 16.1.
3. Debian'ın `grub-install` yaması imzalı GRUB dosyası
   (`/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed`) bulunmadığında
   Secure Boot kipini kapatıyor; bu yüzden kurulu sistemde de
   `EFI/pardus/grubx64.efi` imzasız olur ve shim kopyalanmaz. Kurulu
   sistemde bu dizin gerçekten yok; `EFI/pardus/grubx64.efi`,
   `grub-install`'ın ürettiği `/boot/grub/x86_64-efi/core.efi` ile bayt
   bayt aynı ve hiçbir paketteki EFI dosyasıyla aynı değil. İki ayrı
   kurulumda aynı dosya üretildi (SHA-256 `349f0e4e…7d9a`).
4. Pardus GRUB'unun `.sbat` bölümü `grub,5` bildiriyor
   (`debian/sbat.pardus.csv.in`); Debian'ın aynı kaynaktan ürettiği
   GRUB `grub,7` bildiriyor. shim 16.1'in gömülü SBAT seviyesi bugün
   `grub,5` istediği için bu bir iptal durumu oluşturmuyor.
5. Secure Boot açık bir UEFI sistemde (QEMU + OVMF, Microsoft anahtarları
   kayıtlı) Pardus 25.2 XFCE ISO'su açılmıyor: shim
   "Verification failed: (0x1A) Security Violation" hatası veriyor.
6. `pardus-installer` (4.0.1) ile yapılan bir kurulumda EFI bölümünde
   yalnızca imzasız `EFI/pardus/grubx64.efi` bulunuyor; shim ve
   `EFI/BOOT/BOOTX64.EFI` yok, firmware girdisi doğrudan GRUB'u
   gösteriyor. Bu sistemde Secure Boot açıldığında firmware GRUB'u
   "Access Denied" ile reddediyor ve sistem açılmıyor; firmware'in
   önyükleme girdileri silinirse (yedek önyükleyici olmadığı için)
   Secure Boot kapalıyken de açılmıyor.
7. Aynı kurulumda `/boot/efi` `/etc/fstab`'a `vfat,rw defaults` olarak
   yazılıyor ve `fmask=0022,dmask=0022` ile bağlanıyor; EFI bölümü
   tüm kullanıcılara okunabilir (Debian kurucusu `umask=0077` kullanır).
8. ISO'nun açılış menüsündeki "Grafik Arayüz ile Kur" seçeneğiyle (Debian
   kurucusu) yapılan bir kurulumda da sonuç aynı: kurucu `shim-signed`
   paketini kuruyor, ama shim EFI bölümüne kopyalanmıyor ve firmware
   girdisi doğrudan imzasız `EFI/pardus/grubx64.efi`'yi gösteriyor.
   Secure Boot açılıp anahtarlar kaydedildiğinde firmware diskteki
   önyükleyiciyi "Access Denied" ile reddediyor ve sistem açılmıyor. Bu
   kurulumda EFI bölümü `umask=0077` ile bağlanıyor ve
   `grub2/force_efi_extra_removable` seçili olduğu için
   `EFI/BOOT/BOOTX64.EFI` (GRUB'un kopyası) bulunuyor. Yani durum
   kurulum yönteminden bağımsız.

### Kanıtlar

```text
$ apt-cache show grub-efi-amd64-signed=2.12-9+deb13u4pardus1 | grep -E '^(Version|Depends|Description)'
Version: 2.12-9+deb13u4pardus1
Depends: grub-efi-amd64-bin
Description: Dummy package.

$ apt-cache madison grub-efi-amd64-signed
grub-efi-amd64-signed | 2.12-9+deb13u4pardus1 | http://depo.pardus.org.tr/pardus yirmibes/main amd64 Packages
grub-efi-amd64-signed | 1+2.12+9+deb13u4      | http://depo.pardus.org.tr/pardus yirmibes-deb/main amd64 Packages

$ sbverify --list EFI/boot/grubx64.efi        # ISO
No signature table present

$ sha256sum EFI/boot/grubx64.efi .../2.12-9+deb13u2pardus1/.../monolithic/gcdx64.efi
0259ef21f4c4f715347b1c3b10fb3f6100d89dbecf796ee26fefaee98b02e935  EFI/boot/grubx64.efi
0259ef21f4c4f715347b1c3b10fb3f6100d89dbecf796ee26fefaee98b02e935  .../gcdx64.efi
```

`debian/patches/install-signed.patch` (grub2 2.12-9+deb13u4pardus1):

```c
if (!efi_signed || !grub_util_is_regular (efi_signed))
    uefi_secure_boot = 0;
```

Ekran görüntüleri: `docs/kanit/sb_on_iso_security_violation.png`,
`docs/kanit/sb_on_iso_mok_management.png`,
`docs/kanit/sb_on_installed_access_denied.png` (`pardus-installer`),
`docs/kanit/sb_on_debian_installer_access_denied.png` (Debian kurucusu).

Kurulu sistemden (`pardus-installer` 4.0.1, Secure Boot kapalı):

```text
$ findmnt -no FSTYPE,OPTIONS /boot/efi
vfat rw,relatime,fmask=0022,dmask=0022,codepage=437,iocharset=ascii,shortname=mixed,utf8,errors=remount-ro

$ ls -l /boot/efi/EFI/pardus/
-rwxr-xr-x 1 root root 147456 Ara  1 15:05 grubx64.efi

$ sbverify --list /boot/efi/EFI/pardus/grubx64.efi
No signature table present

$ efibootmgr -v | grep pardus
Boot0003* pardus  HD(1,GPT,…)/File(\EFI\pardus\grubx64.efi)

$ ls /usr/lib/grub/x86_64-efi-signed
ls: '/usr/lib/grub/x86_64-efi-signed' ögesine erişilemedi: Böyle bir dosya ya da dizin yok

$ sha256sum /boot/efi/EFI/pardus/grubx64.efi /boot/grub/x86_64-efi/core.efi \
            /usr/lib/grub/x86_64-efi/monolithic/grubx64.efi
349f0e4e433f7432f31ef973511ab12cd4f779b5044c49a6c9891da6effc7d9a  /boot/efi/EFI/pardus/grubx64.efi
349f0e4e433f7432f31ef973511ab12cd4f779b5044c49a6c9891da6effc7d9a  /boot/grub/x86_64-efi/core.efi
ef02b99e18268251f173c7bcff5302f0fa1eec1e099f28355c4b969b1ee866a3  /usr/lib/grub/x86_64-efi/monolithic/grubx64.efi
```

Debian kurucusuyla yapılan kurulumdan (Secure Boot kapalı):

```text
$ dpkg -l shim-signed grub-efi-amd64-signed
un  grub-efi-amd64-signed <yok>
ii  shim-signed:amd64     1.51~1+deb13u1+16.1-2~deb13u1

$ sudo ls -lR /boot/efi/EFI
/boot/efi/EFI/BOOT:
-rwx------ 1 root root 147456 Kas 28 21:47 BOOTX64.EFI
/boot/efi/EFI/pardus:
-rwx------ 1 root root 147456 Kas 28 21:47 grubx64.efi

$ efibootmgr -v
Boot0003* pardus  HD(1,GPT,…)/File(\EFI\pardus\grubx64.efi)

$ sudo debconf-show grub-efi-amd64 | grep removable
* grub2/force_efi_extra_removable: true
```

Tüm ölçümler, yöntem ve yeniden üretme betikleri:
https://github.com/afeyza/pardus-about/tree/onyukleme-sagligi/docs
(`dogrulama.md`: `pardus-installer` kurulumu ve ISO;
`pardus-dogrulama.md`: Debian kurucusuyla kurulum; `tests/vm/`:
betikler).

Bu çalışmanın pardus-about'a önerdiğimiz kodu:
https://github.com/pardus/pardus-about/pull/36

### Sorularımız

- İmzalı GRUB paketinin boş bir paketle değiştirilmesi bilinçli bir
  tercih mi (ör. Pardus'a özel yamalar nedeniyle)? Öyleyse Secure Boot
  açık sistemler için önerilen yol nedir?
- Kullanıcılara Secure Boot'u kapatmaları mı önerilmeli? Kurulu
  sistemde shim zincirde olmadığı için GRUB özetini
  `mokutil --import-hash` ile kaydetmek tek başına yetmiyor.
- `pardus-installer`'ın `/boot/efi` için `umask=0077` ve
  `grub-install --removable` ile yedek önyükleyici yazması
  düşünülebilir mi?

Teşekkürler.
Alime Feyza Şahin, Sena Çoban, Kıvanç Taş
