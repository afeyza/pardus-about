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

<!--
Doğrulanmayı bekleyenler (4 Aralık):
- Sena: sayfa açılınca parolasız kontrol kendiliğinden mi çalışacak;
  "EFI bölümünü incele" düğmesi ve parola akışı Şema 2'deki gibi mi;
  messages.py variant/subject alanlarını kullanacak mı; boot_health.json
  rapor üretilirken root yetkisiyle mi yazılacak (karar 3).
- Kıvanç: yardımcı aracın yalnızca üç sabit dosyayı okuduğu ve her zaman
  0 ile çıktığı (koddan doğrulandı, onay bekleniyor).
-->

Modül, pardus-about'a eklenen bağımsız bir alt pakettir
(`src/util/boothealth/`). Mevcut koda dokunduğu yerler sınırlıdır:
arayüze eklenen sayfa, sistem raporuna eklenen bir dosya ve yeni bir
polkit eylemi. Ayrıntılı şema ve kararlar `docs/mimari.md`'dedir.

### 5.1 Bileşenler ve yetki sınırı

```mermaid
flowchart LR
    subgraph U["Normal kullanıcı"]
        EV["efivars.py<br/>EFI değişkenleri"]
        PE1["pe.py<br/>PE ayrıştırıcı"]
        CO["collect.py<br/>yetkisiz toplama"]
        RU["rules.py<br/>kural motoru"]
        CH["check.py<br/>giriş noktaları"]
        MS["messages.py<br/>bulgu → metin"]
        UI["GTK sayfası"]
        EV --> CO
        PE1 -->|/boot/vmlinuz| CO
        CO -->|durum nesnesi, esp = null| CH
        CH --> RU
        RU -->|bulgular| MS --> UI
    end
    subgraph R["root (pkexec, yalnızca kullanıcı isterse)"]
        HE["BootHealthHelper.py<br/>EFI bölümü: shim, GRUB, yedek"]
        PE2["pe.py"]
        PE2 --> HE
    end
    UI -.->|EFI bölümünü incele| CH
    CH -.->|pkexec| HE
    HE -.->|JSON: esp alanı| CH
```

*Şema 1. Bileşenler ve yetki sınırı. Kesikli oklar yalnızca kullanıcı
EFI bölümünün incelenmesini istediğinde çalışır.*

| Bileşen | Görevi | Yetki |
|---|---|---|
| `pe.py` | EFI dosyalarında imza tablosu, Authenticode özeti, `.sbat` | çağıranın yetkisi |
| `efivars.py` | SecureBoot, SetupMode, MOK ve SBAT değişkenleri | normal kullanıcı |
| `collect.py` | değişkenler, çalışan çekirdek, paket durumu → durum nesnesi | normal kullanıcı |
| `BootHealthHelper.py` | EFI bölümündeki dosyalar → durum nesnesinin `esp` alanı | root (`pkexec`) |
| `rules.py` | durum nesnesi → bulgu listesi | — |
| `check.py` | arayüze adım adım giriş noktaları, komut satırı | normal kullanıcı |
| `messages.py`, sayfa | bulgu kimliği → Türkçe metin ve görünüm | normal kullanıcı |

### 5.2 Veri akışı

```mermaid
sequenceDiagram
    actor K as Kullanıcı
    participant S as Önyükleme Sağlığı sayfası
    participant C as check.py
    participant H as BootHealthHelper.py (root)
    K->>S: sayfayı açar
    S->>C: collect_state() + evaluate()
    C-->>S: bulgular (esp_not_checked dahil)
    S-->>K: sonuç hemen görünür
    K->>S: "EFI bölümünü incele"
    S->>C: read_esp() (arka plan iş parçacığında)
    C->>H: pkexec
    H-->>K: parola penceresi
    alt parola girildi
        H-->>C: esp JSON
        C-->>S: evaluate(add_esp(...))
        S-->>K: tam sonuç
    else iptal / yetki yok
        C-->>S: esp_not_checked (cancelled / denied)
        S-->>K: kısmi sonuç ve nedeni
    end
```

*Şema 2. Kullanıcının yaşadığı akış.*

Akış iki aşamalıdır. Önce root gerektirmeyen her şey toplanır ve sonuç
hemen gösterilir. EFI bölümü ancak kullanıcı isterse ve parolasını
girerse incelenir. Yetki verilmezse modül kısmi bir sonuç üretir ve neyin
incelenmediğini bildirir (`esp_not_checked`). Parola beklenirken arayüz
donmasın diye yalnızca bu adım arka plan iş parçacığında çalışır.

### 5.3 Durum nesnesi ve bulgular

Bileşenler arasında tek bir JSON nesnesi taşınır: firmware, shim,
çekirdek, paketler ve EFI bölümü. Tasarımın temel ilkesi **"null =
bilinmiyor"**: her mantıksal alan `true`, `false` ya da `null` olabilir.
Okunamayan bir değer hiçbir zaman uyarıya dönüşmez; kural motoru onun
yerine "kontrol edilemedi" (`check_unavailable`) bildirir. Dosyaların
durumu da ayrı tutulur (`ok`, `missing`, `unreadable`, `malformed`);
böylece "dosya yok" ile "dosya okunamadı" birbirine karışmaz.

Kural motoru her bulgu için bir kimlik, bir seviye (`ok`, `info`,
`warning`) ve bir kanıt türü üretir. Kanıt türü, mesajın kurabileceği en
güçlü iddiayı sınırlar: örneğin `signature_present` "imza bulundu" demeye
izin verir, "geçerli imza" demeye izin vermez. Kural motoru metin
üretmez; metinler `messages.py`'de çevrilebilir biçimde durur. Bulgu
kimliklerinin tam listesi ve her biri için önerilen tek adım
`docs/mimari.md`, "Bulgu kimlikleri" bölümündedir.

### 5.4 Mimari kararlar

| # | Karar | Kısa gerekçe |
|---|---|---|
| 1 | Modül ayrı bir alt pakettir | iş bölümü dosya sınırlarıyla örtüşür; GTK olmadan test edilebilir |
| 2 | İmzanın yalnızca varlığına bakılır | standart kütüphanede ASN.1 ayrıştırıcı yok; root altında saldırı yüzeyi büyümesin |
| 3 | Rapor özeti `boot_health.json` olarak eklenir | rapor zaten root yetkisiyle üretiliyor; ikinci parola gerekmez |
| 4 | Yardımcı araç ayrı dosya ve ayrı polkit eylemidir | parametre almaz, kullanıcı onayıyla çalışır |
| 5 | Her bulguya tek ve geri alınabilir bir adım önerilir | yanlış seçimin bedeli sistemin açılmaması olabilir |
| 6 | Modül arayüze ayrı adımlarla açılır | parolanın ne zaman sorulacağına kullanıcı karar verir; sistem iki kez toplanmaz |
| 7 | Komut satırı girişi | arayüz olmadan uçtan uca test ve demo |

Gerekçelerin tamamı ve değerlendirilen alternatifler: `docs/mimari.md`,
"Kararlar ve gerekçeleri".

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
