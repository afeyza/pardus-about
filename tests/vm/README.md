# Pardus 25.2 test sanal makineleri (#7, #14)

Gerçek UEFI firmware'i (OVMF) ile çalışan QEMU sanal makineleri. Pardus'u
gerçek bir makineye kurmadan Secure Boot açık/kapalı, Setup Mode,
Secure Boot desteği olmayan firmware ve gerçek bir Pardus kurulumu
üzerinde modülü çalıştırmak için. Sonuçlar `docs/dogrulama.md` içinde.

QEMU, Pardus 25.2 kapsayıcısının içinde (root olmadan, `udocker`)
çalışır; ana makinede yalnızca KVM erişimi (`/dev/kvm`, `kvm` grubu)
gerekir. KVM olmadan da çalışır ama çok yavaştır (`-accel kvm`
satırını `-accel tcg` yapın).

## Hazırlık

```bash
export PARDUS_VM_DIR=~/pardus-vm          # disk, ISO, ekran görüntüleri
export PARDUS_CONTAINER=pardus252         # Pardus 25.2 kapsayıcısı
# kapsayıcıda: apt-get install qemu-system-x86 qemu-utils ovmf mokutil sbsigntool
pip install virt-firmware pillow
tests/vm/prepare_share.sh                 # modülü ve araçları paylaşıma koyar
# ISO: https://indir.pardus.org.tr/ISO/Pardus25/Pardus-25.2-XFCE-amd64.iso
#      (MD5 95c9f25548c4c8ecc4d4febca5decb97) -> $PARDUS_VM_DIR/
```

### Kapsayıcısız (yerel QEMU)

Ana makinede `qemu-system-x86`, `qemu-utils` ve `ovmf` kuruluysa
kapsayıcı gerekmez; `PARDUS_VM_NATIVE=1` ile tüm betikler ana makinedeki
QEMU'yu doğrudan çalıştırır (Ubuntu 22.04, QEMU 6.2 ile denendi):

```bash
export PARDUS_VM_NATIVE=1 PARDUS_VM_DIR=~/pardus-vm
tests/vm/prepare_share.sh                 # mokutil/sbverify ana makinede varsa kopyalanır
qemu-img create -f qcow2 $PARDUS_VM_DIR/pardus_17g.qcow2 32G
tests/vm/install_17g_run.py sb_off_keys   # kurulum
tests/vm/installed_check.py sb_off_keys pardus_17g.qcow2 17g
```

QEMU 7.1'den eski sürümlerde ekran görüntüsü PPM olarak alınıp PNG'ye
çevrilir (`pillow` gerekir). Sanal makineyi görmek için
`VM_DISPLAY=vnc=127.0.0.1:1` (VNC, 5901 portu) ya da `VM_DISPLAY=gtk`.

## Firmware kipleri (`run_vm.sh MODE`)

| Kip | Firmware | Değişken deposu |
|---|---|---|
| `sb_on` | OVMF, Secure Boot destekli | Microsoft anahtarları kayıtlı, Secure Boot açık |
| `sb_off_keys` | aynı | aynı anahtarlar, `SecureBootEnable` kapalı |
| `setup_mode` | aynı | boş (anahtar yok) → Setup Mode |
| `no_sb` | Secure Boot desteği olmayan OVMF | boş |
| `legacy` | SeaBIOS | – |

## Betikler

| Betik | Ne yapar |
|---|---|
| `live_check.py MODE` | ISO'yu canlı açar (GRUB'da seri konsol ekler), `check.sh`'i root olarak çalıştırır → `results_live_MODE.txt` |
| `install_17g_run.py [MODE]` | Canlı oturumda Pardus'un kendi kurucu motorunu (`pardus-installer` 4.0.1) GUI'nin "otomatik kurulum" değerleriyle çalıştırır (`install_17g.py`): tüm disk, ext4, Türkçe klavye, kullanıcı `pardus`/`pardus` |
| `installed_check.py MODE DISK TAG` | Kurulu diski açar, tty2'den giriş yapıp yalnızca bu açılış için seri konsol başlatır, `check.sh`'i kullanıcı ve root olarak çalıştırır |
| `check.sh` | Konukta çalışır: EFI değişkenleri, `mokutil`, `/boot/efi`, paketler, `collect.py`, yardımcı araç, `compare_tools.py efivars` |
| `vmctl.py` | QMP ve seri port: ekran görüntüsü, tuş gönderme, komut çalıştırma |

Kurulu sistemde hiçbir dosya değiştirilmez: seri konsol `systemctl
start` ile yalnızca o açılış için başlatılır.
