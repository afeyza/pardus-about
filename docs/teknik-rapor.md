# Önyükleme Sağlığı: Teknik Rapor

<!--
Bu dosya teslim edilecek technical_report.pdf'in kaynağıdır (#20).
Başlıklar Aşama 2 §2.3'teki sıradır; sırası ve adları değiştirilmez.

Nasıl çalışılır:
- Herkes yalnızca "Sorumlu" satırında adı geçen bölümleri ya da kendi
  adını taşıyan alt başlığı yazar. Ortak başlıklarda (4, 6, 7) herkesin
  kendi alt başlığı var; aynı paragrafta çalışılmadığı için çakışma olmaz.
- Her iş kendi dalında yapılır, PR ile onyukleme-sagligi'ye birleştirilir.
- "> Yazılacak:" ile başlayan notlar yönergedir; bölüm yazılınca silinir.
- Kaynak belgelerden alıntı yapılırken kopyalamak yerine özetlenir ve
  belgeye bağlantı verilir (docs/mimari.md, docs/pardus-dogrulama.md,
  docs/bilinen-kisitlar.md).

Öğrenci numaraları bu dosyaya YAZILMAZ: depo herkese açık. Numaralar
yalnızca PDF üretilirken eklenir; numaralı PDF depoya eklenmez.
-->

## 1. Başlık ve üyeler

Sorumlu: Sena

**Pardus Hakkında uygulaması için Önyükleme Sağlığı modülü**
TOBB ETÜ BİL461 İşletim Sistemleri, 2026-2027 Güz dönem projesi

| Ad Soyad | Öğrenci no |
|---|---|
| Alime Feyza Şahin | `[PDF'te eklenecek]` |
| Sena Çoban | `[PDF'te eklenecek]` |
| Kıvanç Taş | `[PDF'te eklenecek]` |

Depo: https://github.com/afeyza/pardus-about (dal: `onyukleme-sagligi`)

## 2. Problem ve amaç

Sorumlu: Sena

> Yazılacak: Secure Boot açıkken sistemin açılmaması ("Security
> Violation") ve kullanıcının bunu yorumlayamaması; modülün amacı.
> Kaynak: `docs/BIL461_Proje_Onerisi.pdf`, problem bölümü. Test edilen
> Pardus 25.2 kurulumundaki bulgu (`docs/pardus-dogrulama.md`, Sonuçlar)
> problemin gerçek bir örneği olarak anılabilir.

## 3. Kapsam ve katkı, mevcut çözümlerden farkı

Sorumlu: Kıvanç

> Yazılacak: modülün kapsamı (salt okunur teşhis, sisteme yazmaz);
> mevcut araçlarla (`mokutil`, `sbverify`, `fwupd` vb.) karşılaştırma ve
> farkımız. Kaynak: öneri belgesindeki mevcut araçlar bölümü ve
> `dogrulama` dalındaki araç karşılaştırması.

## 4. Teknik yaklaşım

Sorumlu: herkes kendi bileşenini yazar.

### 4.1 Teşhis modülü: PE ayrıştırma, EFI değişkenleri, kural motoru (Feyza)

> Yazılacak: imza varlığının PE sertifika tablosundan okunması ve
> Authenticode özeti; EFI değişkenleri (SecureBoot, MokListRT, SbatLevelRT
> vb.); "null = bilinmiyor" ilkesi; kural motorunun bulgu üretmesi ve tek,
> geri alınabilir öneri ilkesi.

### 4.2 Yetkili yardımcı araç ve polkit (Kıvanç)

> Yazılacak: EFI bölümünün neden root gerektirdiği, `pkexec` ve polkit
> eylemi, yardımcı aracın parametre almaması ve diske yazmaması.

### 4.3 Arayüz, yetki akışı ve mesajlar (Sena)

> Yazılacak: GTK sayfası, yetki isteme akışı, bulgu kimliklerinden Türkçe
> metne çeviri (`messages.py`, `po/tr.po`).

## 5. Sistem mimarisi

Sorumlu: Feyza

> Yazılacak: bileşen şeması ve veri akışı (collect → yardımcı araç →
> rules → messages → arayüz); durum nesnesi ve bulgu nesnesi; mimari
> kararlar ve gerekçeleri. Kaynak: `docs/mimari.md`. Arayüz ve yardımcı
> araç kutularını Sena ve Kıvanç doğrular.

## 6. Gerçekleştirim

Sorumlu: herkes kendi bileşenini, kendi sapmalarıyla birlikte yazar.

### 6.1 Teşhis modülü ve entegrasyon (Feyza)

> Yazılacak: `pe.py`, `efivars.py`, `collect.py`, `rules.py`, `check.py`
> ve komut satırı girişi; öneriden sapmalar ve nedenleri. Kaynak:
> `docs/mimari.md`, "Sapmalar" ve birleştirme kuralları 13-18.

### 6.2 Yardımcı araç, polkit ve teslim paketi (Kıvanç)

> Yazılacak: `BootHealthHelper.py`, polkit eylemi, `scripts/teslim.py`;
> sapmalar ve nedenleri.

### 6.3 Arayüz, mesajlar, sistem raporu ve paket (Sena)

> Yazılacak: Önyükleme Sağlığı sayfası, yetki akışı, `messages.py`,
> `boot_health.json`, `.deb` paketi; sapmalar ve nedenleri.

## 7. Test ve değerlendirme

Sorumlu: Kıvanç (Feyza 7.1'i yazar)

Kullanılabilirlik bulguları teknik testlerden ayrı verilir.

### 7.1 Birim testleri (Feyza)

> Yazılacak: modül testleri (sentetik PE dosyaları, ISO'dan çıkarılan
> gerçek EFI dosyaları, her bulgu kimliği, null alanlarda yanlış alarm
> olmaması); test sayısı nihai commit ile birlikte.

### 7.2 Test ortamı ve gerçek sistem doğrulaması (Kıvanç)

> Yazılacak: test ortamları ve yapılan doğrulamalar; sahte kök dizinler
> (#8). Kaynak: `docs/pardus-dogrulama.md` ve `dogrulama` dalı.

### 7.3 Karşılaştırma, yanlış alarm ve başarısızlık testleri (Kıvanç)

> Yazılacak: #14'ün sonuçları.

### 7.4 Kullanılabilirlik değerlendirmesi (Kıvanç)

> Yazılacak: #15'in bulguları (teknik testlerden ayrı).

## 8. Grup çalışması

Sorumlu: Sena

> Yazılacak: görev dağılımı, iş takibi (issue'lar, pano), dal ve PR
> düzeni, döngüsel kod incelemesi ve uygulamada nasıl işlediği (süre
> nedeniyle incelemesiz birleştirilen PR'lar dahil), dönem içindeki görev
> değişiklikleri. Kaynak: `docs/README.md`, issue ve PR geçmişi.

## 9. Sonuç ve kısıtlar

Sorumlu: Feyza

> Yazılacak: ulaşılan sonuç; bilinen hatalar, eksikler ve kısıtlar;
> isteğe bağlı işlevlerin akıbeti (#21, #22, #23 yapılmadı, nedenleri).
> Kaynak: `docs/bilinen-kisitlar.md`.

## 10. Kaynaklar ve yapay zeka kullanımı

### 10.1 Kaynaklar

Sorumlu: Kıvanç (herkes kendi kullandığı kaynağı ekler)

> Yazılacak: UEFI, shim, SBAT, polkit belgeleri ve diğer kaynaklar.

### 10.2 Yapay zeka kullanımı

Her üye kendi beyanını kendisi yazar.

#### Alime Feyza Şahin

> Yazılacak.

#### Sena Çoban

> Yazılacak.

#### Kıvanç Taş

> Yazılacak.
