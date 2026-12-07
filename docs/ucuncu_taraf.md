# Üçüncü taraf bileşenler

Teslim paketinde (#26) ve projede kullanılan, ekibin yazmadığı her şey.
Önyükleme Sağlığı modülü yalnızca Python standart kütüphanesini
kullanır; çalışma zamanında yeni bir paket bağımlılığı eklemez.

## Üzerine kurduğumuz uygulama

| Bileşen | Lisans | Nerede |
|---|---|---|
| [pardus-about](https://github.com/pardus/pardus-about) (Pardus / TÜBİTAK ULAKBİM) | GPL-3.0+ | Depodaki modül dışındaki her şey; modül de aynı lisansla dağıtılır |

pardus-about'un kendi çalışma zamanı bağımlılıkları (`debian/control`):
Python 3, PyGObject (`python3-gi`), GTK 3, GLib, libsoup 2.4, GUdev,
`python3-requests`, `python3-cairosvg`, `python3-cups`, `pkexec`
(polkit), `mesa-utils`, `pciutils`, `hwdata`, `lsb-release`,
`dconf-cli`. Modül bunlardan yalnızca `pkexec` ve polkit'i kullanır.

## Test verisi olarak depoda duran dosyalar

| Dosya | Kaynak | Lisans |
|---|---|---|
| `tests/fixtures/efi/bootx64.efi` | Pardus 25.2 XFCE ISO'su, `EFI/boot/bootx64.efi` (Debian `shim-signed` paketindeki `shimx64.efi.signed`) | shim: BSD-2-Clause; Microsoft imzası |
| `tests/fixtures/efi/grubx64.efi` | Aynı ISO, `EFI/boot/grubx64.efi` (Pardus `grub-efi-amd64-unsigned 2.12-9+deb13u2pardus1`) | GRUB: GPL-3.0+; kaynak kodu Pardus deposunda (`grub2` kaynak paketi) |
| `tests/fixtures/real/` (#8) | Gerçek EFI değişkenleri, Pardus paket kayıtları, `.sbat` metinleri | Ölçüm verisi; Debian Secure Boot CA sertifikası herkese açık |

## Yalnızca geliştirme ve doğrulamada kullanılanlar

Bunlar teslim edilen yazılımın parçası değildir; testlerde ve
doğrulamada (#7, #14) kullanıldı.

| Bileşen | Lisans | Ne için |
|---|---|---|
| [pycodestyle](https://github.com/PyCQA/pycodestyle) | MIT | PEP 8 denetimi (CI) |
| [LIEF](https://github.com/lief-project/LIEF) | Apache-2.0 | Authenticode özetini bağımsız bir uygulamayla karşılaştırma (isteğe bağlı test) |
| sbsigntool (`sbverify`) | GPL-3.0 | İmza tablosu karşılaştırması |
| pesign | GPL-2.0 | Authenticode özeti karşılaştırması |
| mokutil | GPL-3.0 | EFI değişkenleri karşılaştırması |
| [pycdlib](https://github.com/clalancette/pycdlib) | LGPL-2.1 | ISO'dan dosya çıkarma (`tests/iso_extract.py`) |
| [udocker](https://github.com/indigo-dc/udocker) | Apache-2.0 | Pardus 25.2 kapsayıcısını root olmadan çalıştırma |
| QEMU | GPL-2.0 | Test sanal makineleri |
| OVMF (EDK II) | BSD-2-Clause-Patent | Sanal makinede UEFI firmware'i |
| [virt-firmware](https://gitlab.com/kraxel/virt-firmware) | GPL-2.0 | OVMF değişken deposunu düzenleme (Secure Boot kapalı, anahtarlar kayıtlı) |
| Resmî Pardus 25.2 Docker imajı `pardus/yirmibes` | Pardus paketlerinin lisansları | Test ortamı |
