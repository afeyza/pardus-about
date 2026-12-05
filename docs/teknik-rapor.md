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

**EFI dosyalarında imza.** UEFI önyükleme dosyaları (shim, GRUB,
çekirdek) PE/COFF biçimindedir. Secure Boot imzası, Authenticode imzası
olarak dosyanın sertifika tablosunda durur. Bu tablo PE başlığındaki 4
numaralı veri dizininde tanımlıdır ve PKCS#7 imzaları `WIN_CERTIFICATE`
girdileri içinde taşınır. `pe.py` bu yapıyı yalnızca Python'un standart
kütüphanesiyle (`struct`, `hashlib`) ayrıştırır ve şunları çıkarır:

- imza sayısı;
- **Authenticode SHA-256 özeti:** sağlama toplamı alanı, sertifika
  tablosu girdisi ve sertifika tablosunun kendisi hesap dışında tutulur.
  shim, MOK listesindeki özetleri bu değerle karşılaştırır;
- `.sbat` bölümü (bileşen adı ve sürüm);
- `.vendor_cert` bölümünün varlığı.

**EFI değişkenleri.** Secure Boot durumu ve shim'in tuttuğu bilgiler,
çekirdeğin `/sys/firmware/efi/efivars` altında sunduğu değişkenlerden
okunur. Bunlar normal kullanıcıya açıktır, root gerekmez:

- `SecureBoot` ve `SetupMode`: firmware'in Secure Boot durumu;
- `MokListRT`: kullanıcının kayıtlı anahtarları ve özetleri;
- `MokSBStateRT`: shim'in doğrulamayı kapatıp kapatmadığı;
- `SbatLevelRT`: iptal edilmiş bileşen sürümleri.

`efivars.py` her değişkenin başındaki 4 baytlık öznitelik alanını atlar
ve `EFI_SIGNATURE_LIST` yapılarını sıkı sınır denetimiyle ayrıştırır.
Bozuk veri hata fırlatmaz, `malformed` durumu olarak döner.

**"null = bilinmiyor" ilkesi.** Modülün temel tasarım ilkesi, okunamayan
bir bilginin hiçbir zaman sorun gibi gösterilmemesidir. Her alan `true`,
`false` ya da `null` olabilir. Bu ilke ince ayrımlar gerektirdi. Örneğin
UEFI yoksa Secure Boot kesinlikle kapalıdır (`false`); UEFI var ama EFI
değişkenleri okunamıyorsa durum bilinmez (`null`). Çekirdek, efivarfs
bağlı olmadığında da değişken klasörünü boş olarak oluşturur; bu yüzden
klasörün varlığına değil, içinde değişken olup olmadığına bakılır.

**Kural motoru.** `rules.py` durum nesnesini bulgu listesine çevirir.
Önce Secure Boot'un açık ya da kapalı olmasına göre ayrı kurallar
çalışır: kapalıysa zincirin açılmaya hazır olup olmadığı, açıksa
diskteki dosyaların açılıştan sonra değişip değişmediği değerlendirilir.
Bunların yanında Setup Mode ve SBAT iptali gibi bağımsız kontroller
yapılır. Kurallar `docs/mimari.md`'de numaralı olarak tanımlıdır. Her
bulgu iki ilkeye uyar: kullanıcıya **tek ve geri alınabilir** bir adım
önerilir, ve bulgunun **kanıt türü** mesajın kurabileceği en güçlü
iddiayı sınırlar.

**Neden mevcut araçlar kullanılmadı.** `mokutil` ve `sbverify` aynı
bilgilerin bir kısmını verir. Test edilen Pardus 25.2 kurulumunda
`mokutil` kurulu geliyor, ama dosyaların imzasını gösteren `sbverify`
kurulu gelmiyor: `sbsigntool` paketi Pardus deposunda var
(`0.9.4-3.2+deb13u1`), ama varsayılan kurulumda yok. Modül bu araçları
çağırmak yerine kendi ayrıştırıcısını kullanır, çünkü:

- ek paket bağımlılığı gerekmez;
- başka bir programın metin çıktısını ayrıştırmanın kırılganlığından
  kaçınılır;
- aynı kod GTK olmadan ve Pardus kurulu olmayan bir makinede birim
  testleriyle sınanabilir.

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
flowchart TB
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

#### 6.1.1 Dosyalar

| Dosya | Satır | Test | Görevi |
|---|---|---|---|
| `pe.py` | 275 | 38 | PE/COFF ayrıştırma, imza tablosu, Authenticode özeti, `.sbat` |
| `efivars.py` | 223 | 42 | EFI değişkenleri, `EFI_SIGNATURE_LIST`, `SbatLevelRT` |
| `collect.py` | 222 | 38 | yetkisiz toplama: firmware, shim, çekirdek, paketler |
| `rules.py` | 287 | 61 | kural motoru: 15 bulgu kimliği, 18 birleştirme kuralı |
| `check.py` | 92 | 16 | arayüz için adım adım giriş noktaları, `pkexec` çağrısı |
| `__main__.py` | 66 | (`check` testlerinde) | komut satırı: `python3 -m util.boothealth` |

Satır ve test sayıları 4 Aralık 2026'daki `onyukleme-sagligi` dalına
göredir. Modülün hiçbir dosyası standart kütüphane dışında bir şey içe
aktarmaz. Testler `unittest` ile yazıldı ve her PR'da CI'da çalışır.

#### 6.1.2 Gerçekleştirim ayrıntıları

- **`pe.py`:** PE bölüm adları 8 baytla sınırlı; `.vendor_cert` gibi uzun
  adlar `/4` biçiminde durur ve COFF dizgi tablosundan okunur. ISO'daki
  gerçek shim dosyasında bu durumla karşılaşıldı. Her okuma dosya
  sınırına göre denetlenir; bozuk dosya hata fırlatmaz, `malformed` olarak
  döner. Authenticode özeti bağımsız bir kütüphanenin (LIEF) hesabıyla
  karşılaştırılarak doğrulandı.
- **`efivars.py`:** shim büyük `MokListRT` değişkenini `MokListRT1`,
  `MokListRT2`… diye böler; bunlar birleştirilerek okunur. `SbatLevelRT`'den
  her bileşen için en yüksek iptal sürümü alınır.
- **`collect.py`:** çalışan çekirdek `uname -r` ile bulunur. Canlı
  oturumda canlı ortamdaki çekirdek dosyası aranır; bulunamazsa `/boot`'taki
  dosyaya geçilmez ve sonuç "bilinmiyor" olur. Paket durumu `dpkg` durum
  dosyasından okunur.
- **`rules.py`:** iki ana dal var (Secure Boot açık / kapalı). 18
  birleştirme kuralı bulguların birbiriyle çelişmemesini sağlar; örneğin
  ESP okunmadıysa zincir hakkında iddia kurulmaz ve aynı konu için
  "kontrol edilemedi" bir kez bildirilir.
- **`check.py` ve komut satırı:** modül arayüze ayrı adımlarla açılır
  (karar 6). `pkexec`'in 126 ve 127 çıkış kodları "iptal" ve "yetki yok"
  olarak ayrılır.

#### 6.1.3 Öneriden sapmalar ve nedenleri

| Sapma | Neden |
|---|---|
| Önerideki sekiz senaryo 15 bulgu kimliğine dönüştü | "GRUB veya çekirdek imzasız" senaryosu ikiye bölündü, çünkü nedenleri ve çözümleri farklı. Altı yeni bulgu eklendi: `sb_on_grub_changed`, `sb_on_kernel_unsigned`, `sb_off_shim_unsigned`, `sb_off_no_shim`, `esp_not_checked`, `check_unavailable`. |
| `sb_off_shim_unsigned` ve `sb_off_no_shim` eklendi | İlki olmadan imzasız bir shim boş bir "sağlıklı" sonuç veriyordu. İkincisi, gerçek Pardus kurulumunda ESP'de shim bulunmaması üzerine eklendi. |
| Kanıt türleri genişletildi (`booted_with_secure_boot`, `state`) | Mesajın kurabileceği iddiayı sınırlamak için. |
| Öneri metinleri yumuşatıldı | İmza yalnızca var/yok olarak kontrol edildiği için "Secure Boot'u açabilirsiniz" yerine "imza bulundu ama doğrulanmadı, açılış garanti edilemez". |
| Birleştirme kuralları 13, 14, 16, 17 ve 18 eklendi | Belirsiz durumda "sağlıklı" denmemesi (13); SBAT'ın kısmen okunmaması (14); shim'in yokluğunun "kontrol edilemedi" sayılmaması (16); Debian GRUB'unun önerilmemesi (17); shim yokken SBAT'ın denetlenmemesi (18). |
| efivarfs'ın bağlı olup olmadığı ayrıca kontrol ediliyor; canlı oturumda `/boot`'a dönülmüyor | "null = bilinmiyor" ilkesinin tutarlı uygulanması. |
| `check.py` ve komut satırı girişi eklendi | Öneride yoktu. Parolanın ne zaman sorulacağını kullanıcıya bırakmak ve arayüz olmadan uçtan uca test için. |
| Kriptografik imza doğrulaması (isteğe bağlı) yapılmadı | Süre nedeniyle kapsamdan çıkarıldı (#21); bkz. 9. bölüm. |

#### 6.1.4 Gerçekleştirim sırasında bulunan ve düzeltilen hatalar

| Hata | Nasıl bulundu | Düzeltme |
|---|---|---|
| Bozuk bir `.sbat` satırı sessizce atlanıyordu; atlanan bileşen iptal kontrolünden düşüyordu | kod incelemesi | Bölümün tamamı "bilinmiyor" sayılıyor (kural 14) |
| efivarfs bağlı değilken Secure Boot "kapalı" görünüyordu | kod incelemesi | Bağlama noktası ya da en az bir değişken şartı |
| Bu düzeltme Legacy BIOS'ta `false` yerine `null` döndürüyordu | sahte kök dizin testleriyle (#8) birleştirme denemesi | UEFI yoksa her zaman `false` |
| Bir test `assertFalse(None)` yüzünden `false` ile `null`'u ayırt etmiyordu | testleri sıkılaştırırken | Üç değerli alanlar `assertIs` ile sınanıyor |
| Gerçek Pardus'ta gereksiz bir "SBAT kontrol edilemedi" satırı çıkıyordu | sanal makinede uçtan uca çalıştırma | Kural 18 |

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

Teşhis modülünün testleri `tests/` altında, yalnızca `unittest` ile
yazıldı. Pardus kurulu olmayan bir makinede de çalışırlar ve her PR'da
CI'da koşarlar. 4 Aralık 2026 itibarıyla modülün 195 testi var (`pe` 38,
`efivars` 42, `collect` 38, `rules` 61, `check` 16). Testler dört şeyi
güvenceye alır:

- **Ayrıştırıcıların doğruluğu.** PE testleri hem testte üretilen
  sentetik dosyalarla (`pe_builder.py`) hem ISO'dan çıkarılan gerçek shim
  ve GRUB dosyalarıyla çalışır. Authenticode özeti, kurulu olduğunda LIEF
  kütüphanesinin hesabıyla karşılaştırılır.
- **Yanlış alarm olmaması.** Durum nesnesindeki her alan tek tek `null`
  yapılır ve hiçbirinin uyarı üretmediği denetlenir.
- **Her bulgu kimliğinin sınanması.** Her kimlik en az bir testte
  üretilir; ayrıca her kimliğin `docs/mimari.md`'de belgelendiği bir
  testle denetlenir, böylece kod ile belge birbirinden kopamaz.
- **Gerçek sistem durumu.** Pardus 25.2 sanal makinesinde alınan durum
  nesnesi bir teste dönüştürüldü (`test_stock_pardus_25_2_install`).
  `check.py` testleri `pkexec`'i hiç çalıştırmaz; parola penceresinin
  kapatılması ve yetki verilmemesi sahte bir çalıştırıcıyla sınanır.

Testler 28 Kasım'da Pardus 25.2'de (Python 3.13.5) de çalıştırıldı ve
geçti. Son haliyle gerçek sistemdeki doğrulama 7.2'dedir.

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
> nedeniyle incelemesiz birleştirilen PR'lar dahil; 5 Aralık'ta döngüsel
> sıranın kaldırılıp "müsait olan üye inceler" kuralına geçilmesi),
> dönem içindeki görev değişiklikleri. Kaynak: `docs/README.md`, issue ve PR geçmişi.

## 9. Sonuç ve kısıtlar

Sorumlu: Feyza

### 9.1 Sonuç

Önyükleme Sağlığı modülünün teşhis çekirdeği tamamlandı ve gerçek bir
Pardus 25.2 kurulumunda çalıştırıldı. Modül root gerektirmeden firmware,
EFI değişkenleri, çekirdek ve paketlerden bir durum nesnesi oluşturur;
kullanıcı isterse `pkexec` ile EFI bölümündeki dosyaları inceler; her
durum için tek ve geri alınabilir bir öneri içeren bulgular üretir.

Test edilen kurulumda modül, ESP'de shim olmadığını ve GRUB'un imzasız
olduğunu bularak "Secure Boot'u açmayın" uyarısını verdi; Pardus'un
kullanıcıya hiçbir yerde söylemediği bir durumu teşhis etti.

`[TESLİMDEN ÖNCE GÜNCELLENECEK]` Arayüz entegrasyonunun (#10, #11, #12)
son durumu.

### 9.2 Kısıtlar

Ayrıntılı liste, etkileri ve geçici çözümleriyle birlikte
`docs/bilinen-kisitlar.md`'dedir. Özet:

| Kısıt | Etkisi |
|---|---|
| İmzanın geçerliliği doğrulanmaz, yalnızca varlığına bakılır | "İmzalı" görünen bir dosyayı firmware reddedebilir; öneriler açılışı garanti etmez |
| EFI bölümünde yalnızca sabit yollar ve x86_64 | Başka klasördeki bir shim görülmez; başka mimariler desteklenmez |
| Modül yalnızca teşhis eder, zinciri düzeltmez | Debian'ın imzalı GRUB'u önerilmez (Pardus'un GRUB'unu değiştirir, ilk güncellemede geri döner) |
| shim çalışmadıysa MOK ve SBAT kontrolleri yapılamaz | Bu alanlar "bilinmiyor" olur |
| EFI bölümünü incelemek parola ister | Parola verilmezse sonuç kısmidir |
| Yalnızca tek bir Pardus 25.2 ortamında denendi; Secure Boot açık senaryosu gerçek sistemde denenmedi | Sonuçlar test edilen kuruluma göre ifade edildi |

### 9.3 İsteğe bağlı işlevlerin akıbeti

| İşlev | Durum | Nedeni |
|---|---|---|
| GRUB ve çekirdek imzasının kriptografik doğrulanması (#21) | yapılmadı | süre; `db` anahtarlarına kadar X.509 zincirini ayrıştırmak ayrı bir iş ve root altında saldırı yüzeyini büyütür |
| Forum için kopyalanabilir özet (#22) | yapılmadı | süre |
| Firmware ve aygıt teşhis katmanı (#23) | yapılmadı | süre |

Üçü de 3 Aralık 2026'da grup kararıyla kapsamdan çıkarıldı.

### 9.4 Gelecek çalışma

- Kriptografik imza doğrulaması (#21).
- Firmware'in gerçekten açtığı dosyanın (`BootCurrent`) okunması; böylece
  sabit yollara bağımlılık kalkar.
- Test edilen kurulumdaki durumun Pardus'a bildirilmesi (#19).

## 10. Kaynaklar ve yapay zeka kullanımı

### 10.1 Kaynaklar

Sorumlu: Kıvanç (herkes kendi kullandığı kaynağı ekler)

> Yazılacak: UEFI, shim, SBAT, polkit belgeleri ve diğer kaynaklar.

### 10.2 Yapay zeka kullanımı

Her üye kendi beyanını kendisi yazar.

#### Alime Feyza Şahin

Sorumlu olduğum işlerde (teşhis modülü, birim testleri, belgeler) ve
rapordaki bölümlerimde (4.1, 5, 6.1, 7.1, 9) Anthropic'in Claude modelini
kullandım. Kodun, testlerin, belgelerin, rapor taslaklarının, PR
açıklamalarının ve inceleme yorumlarının ilk sürümlerini Claude yazdı.
Tasarım kararlarını ben verdim. Kodu ikinci bir görüş için OpenAI'ın
ChatGPT modeline de incelettim; hangi yorumların uygulanacağına ben karar
verdim. Pardus sanal makinesindeki bütün ölçümleri ben yaptım. Teslim
edilen kodun ve metinlerin sorumluluğu bana aittir.

#### Sena Çoban

> Yazılacak.

#### Kıvanç Taş

> Yazılacak.
