# Demo kılavuzu

Video (#20) ve sözlü sunum için kısa senaryo (#18): her adımda ne
yapılacağı ve ekranda ne görünmesi gerektiği. Ekrandaki metinler
`po/tr.po`'daki çevirilerdir.

## Ortam

- `docs/pardus-dogrulama.md`'deki Pardus 25.2 sanal makinesi
  (VirtualBox, EFI, Secure Boot kapalı); pardus-about'un orijinal
  `1.2.7` sürümü kurulu.
- Paket önceden derlenir (README, "`.deb` paketiyle"); kurulum demoda
  gösterilir.
- Secure Boot denemesi için VirtualBox'ta Ayarlar → Sistem → Anakart:
  "Güvenli Önyüklemeyi Etkinleştir" ve "Güvenli Önyükleme Anahtarlarını
  Sıfırla". Anahtarlar kaydedilmezse makine Setup Mode'da açılır ve
  imzasız GRUB yine çalışır.

## Adımlar

| # | Yapılan | Beklenen |
|---|---|---|
| 1 | Orijinal pardus-about'u aç | Önyükleme Sağlığı sekmesi yok |
| 2 | `sudo apt install ../pardus-about_1.2.7+onyukleme1_all.deb` | Paket kurulur |
| 3 | Uygulamayı aç → **Önyükleme Sağlığı** | Parola sorulmadan sonuç: "Aşağıdaki notlara bakın", bulgu "EFI bölümü incelenmedi" |
| 4 | **EFI bölümünü de incele** → parola penceresini kapat | "Parola penceresi kapatıldığı için EFI bölümü incelenmedi."; kısmi sonuç kalır |
| 5 | **EFI bölümünü de incele** → parolayı gir | Polkit mesajı: "EFI bölümündeki önyükleme dosyalarını okumak için yetkilendirme gerekiyor". Sonuç "Bir adım öneriliyor": "Secure Boot kapalı; GRUB imzasız" (uyarı), "Secure Boot kapalı; EFI bölümünde shim yok" (bilgi); önerilen adım "Secure Boot'u açmayın.", geri alma "Açtıysanız BIOS'tan yeniden kapatın." |
| 6 | **Teknik ayrıntılar** | Komut satırıyla aynı JSON (`state`, `result`) |
| 7 | "Sistem Raporu Çıkart..." | Arşivde `boot_health.json`; EFI bölümü ikinci parola sorulmadan okunmuş |
| 8 | Sahte kök dizinlerle Secure Boot açık senaryolar (README, "Test verisi kipi"): `sb_on_chain_ok`, `sb_on_grub_changed`, `setup_mode` | Sırasıyla "Sorun bulunmadı"; "Diskteki GRUB, sistem açıldıktan sonra değişmiş"; "Secure Boot anahtarları kayıtlı değil (Setup Mode)" |
| 9 | Secure Boot'u aç (anahtarlar kayıtlı), yeniden başlat | Firmware GRUB'u reddeder ("Access Denied"), sistem açılmaz |
| 10 | Secure Boot'u kapat | Sistem yeniden açılır |
| 11 | `docs/kanit/` | `pardus-installer` kurulumunda "Access Denied", ISO'da "Security Violation" (#35) |

## Yedek plan

- **Parola penceresi açılmıyor:** `dpkg -l pardus-about`
  `1.2.7+onyukleme1` göstermeli; uygulamayı kapatıp yeniden aç.
- **9. adımda sistem açılıyor:** anahtarlar kaydedilmemiş (Setup Mode);
  "Güvenli Önyükleme Anahtarlarını Sıfırla". Olmazsa adım atlanır; aynı
  davranış `pardus-installer` kurulumunda ölçüldü (rapor 7.2).
- **Canlı makine yoksa:** aynı sonuç komut satırından:
  `cd src && python3 -m util.boothealth` (parolasız) ve
  `python3 -m util.boothealth --esp` (EFI bölümüyle).
