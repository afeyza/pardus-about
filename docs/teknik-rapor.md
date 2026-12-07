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

**Problem.** UEFI Secure Boot'ta açılış bir zincir hâlinde ilerler:
firmware shim'i, shim GRUB'u, GRUB da çekirdeği yüklemeden önce imzasını
denetler. Zincirdeki bir halka imzasızsa ya da imzası iptal edilmişse
(SBAT), sistem açılmaz. Kullanıcı ekranda yalnızca "Security Violation"
gibi kısa bir hata ya da MOK yönetim ekranı görür. Hatanın hangi
dosyadan kaynaklandığını ve ne yapılması gerektiğini söyleyen yerel bir
araç yoktur. `mokutil`, `sbverify`, `efibootmgr` gibi araçlar bilginin
parçalarını verir, ama çıktıları teknik ve dağınıktır; bazıları Pardus'ta
varsayılan olarak kurulu da gelmez (bkz. 3. bölüm).

**Gerçek örnekler.** Proje önerisi yazılırken Secure Boot açık bir
bilgisayarda Pardus 25.2 canlı USB'si açılmadı. shim yüklendi, sonraki
aşama reddedildi ve MOK yönetim ekranı çıktı. ISO'daki `grubx64.efi`
dosyasında imza tablosu yoktu (`docs/BIL461_Proje_Onerisi.pdf`, 2.
bölüm). Dönem içinde aynı durum kurulu bir sistemde de görüldü. Test
edilen Pardus 25.2 kurulumunda EFI bölümünde shim yok ve GRUB imzasız;
nedeni Pardus deposundaki boş `grub-efi-amd64-signed` paketi. Bu
kurulumda Secure Boot açılınca sistem açılmıyor (firmware "Access
Denied" diyor; iki kurulum yönteminde ölçüldü), ama ne kurulum sırasında
ne de kurulu sistemde bunu bildiren bir uyarı var
(`docs/pardus-dogrulama.md`, "Sonuçlar"). Pardus Destek Ekibi, Secure
Boot'un Pardus'ta bilinçli olarak kapalı tutulduğunu doğruladı
(`docs/pardus_bildirimi.md`).

**Amaç.** pardus-about'a, önyükleme zincirini inceleyip sonucu Türkçe ve
anlaşılır bir özet olarak gösteren, sisteme hiçbir şey yazmayan bir
"Önyükleme Sağlığı" modülü eklemek. Modül her sorunu bir bulgu olarak
bildirir ve her bulgu için tek, geri alınabilir bir adım önerir; örneğin
imzasız bir GRUB varken "Secure Boot'u açmayın", açıldıysa "BIOS'tan
kapatın". Temel kontrol parola istemez; EFI bölümünü incelemek için
yönetici parolası yalnızca kullanıcı isterse sorulur.

**Hedef kullanıcı ve sınır.** Tipik kullanıcı, Pardus'u Secure Boot
kapalıyken kurmuş ve örneğin Windows ile çift önyükleme için Secure
Boot'u açmayı düşünen kişidir. Modül bu kişiye Secure Boot'u açmadan
önce sistemin açılıp açılmayacağını söyler. Pardus'u hiç açamayan
kullanıcı uygulamayı çalıştıramaz; bu sınırlılık öneride de belirtildi.

## 3. Kapsam ve katkı, mevcut çözümlerden farkı

Sorumlu: Kıvanç

Modül salt okunur bir teşhis aracıdır: EFI değişkenlerini, çekirdek
dosyasını, paket veritabanını ve kullanıcı izin verirse EFI bölümündeki
üç önyükleme dosyasını okur, sonucu Türkçe bulgulara çevirir. Sisteme
hiçbir şey yazmaz, Secure Boot'u açıp kapatmaz, anahtar ya da özet
kaydetmez; önerdiği adımları kullanıcı kendisi uygular (`docs/mimari.md`,
karar 5). İmzanın varlığına bakar, kriptografik doğrulama yapmaz (karar
2, `docs/bilinen-kisitlar.md`).

Mevcut araçlar bu bilginin parçalarını verir, ama yorumlamaz:

| Araç | Ne verir | Pardus 25.2'de (varsayılan kurulum, VM'de ölçüldü) | Modülün farkı |
|---|---|---|---|
| `mokutil --sb-state`, `--list-enrolled` | Secure Boot, Setup Mode, MOK listesi | Varsayılan olarak kurulu değil (kurulu sistemde de, canlı ISO'da da) | Aynı değişkenleri kendisi okur; ek paket gerekmez |
| `sbverify --list` (sbsigntools) | Bir EFI dosyasındaki imzalar | Varsayılan olarak kurulu değil | Shim, GRUB ve çekirdeği birlikte inceler, sonucu Secure Boot durumuyla birleştirir |
| `efibootmgr`, `bootctl` | Önyükleme girdileri, ham liste | `efibootmgr` kurulu, `bootctl` yok (`systemd-boot` paketi kurulu değil) | Girdiyi değil, girdinin gösterdiği dosyaları inceler |
| `fwupdmgr security` | Platformun HSI güvenlik düzeyi | Varsayılan olarak kurulu değil; sanal makinede çalışmıyor | Önyükleme zincirine özgü; sanal makinede ve canlı USB'de de çalışır |
| pardus-about sistem raporu | Önyükleme türü gibi ham veriler | Kurulu | Rapora `boot_health.json` eklenir (karar 3) |

Modülün okuduğu değerler bu araçlarla karşılaştırıldı (7.3): EFI
değişkenlerinde `mokutil` ile, EFI dosyalarında `sbverify`, `pesign` ve
LIEF ile uyumsuzluk bulunmadı. Katkımız bu parçaları birleştirip "ne
oluyor, ne yapmalısın, nasıl geri alırsın" sorularına tek bir sayfada
Türkçe cevap vermek ve bunu Pardus'un kendi kurulumunda ölçülmüş
durumlara (shim'siz, imzasız GRUB'lu zincir) göre yapmaktır.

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
bilgilerin bir kısmını verir, ama Pardus 25.2'de kurulu gelmeleri
kuruluma bağlıdır. `mokutil`, Debian kurucusuyla yapılan test
kurulumunda `shim-signed`'ın bağımlılığı olarak gelmiş, `pardus-installer`
ile yapılan kurulumlarda yok (`docs/pardus-dogrulama.md`, "Kurulum
yöntemi"). Dosyaların imzasını gösteren `sbverify` iki kurulumda da yok:
`sbsigntool` paketi Pardus deposunda var (`0.9.4-3.2+deb13u1`), ama
kurulu gelmiyor. Modül bu araçları
çağırmak yerine kendi ayrıştırıcısını kullanır, çünkü:

- ek paket bağımlılığı gerekmez;
- başka bir programın metin çıktısını ayrıştırmanın kırılganlığından
  kaçınılır;
- aynı kod GTK olmadan ve Pardus kurulu olmayan bir makinede birim
  testleriyle sınanabilir.

### 4.2 Yetkili yardımcı araç ve polkit (Kıvanç)

EFI değişkenleri, çekirdek ve paket bilgisi normal kullanıcıyla
okunabilir; EFI bölümündeki shim ve GRUB dosyaları her sistemde
okunamaz. Debian kurucusu EFI bölümünü `umask=0077` ile bağlar ve normal
kullanıcı `/boot/efi/EFI`'ye giremez. Pardus'un kendi kurucusu
(`pardus-installer`) `fmask=0022` kullandığı için orada dosyalar herkese
açık (`docs/dogrulama.md`, bulgu 7); modül iki durumda da aynı sonucu
vermeli, bu yüzden EFI bölümü ayrı ve yetkili bir yardımcı araçla okunur.

`src/BootHealthHelper.py` arayüzden `pkexec` ile, yeni bir polkit eylemi
(`tr.org.pardus.pkexec.pardus-about.boot-health`, `auth_admin_keep`)
altında çalışır. Uygulamadaki mevcut `Actions.py` eylemi parametre
alıyor ve etkin oturumda parola sormuyor; bu yüzden ayrı bir dosya ve
ayrı bir eylem tanımlandı (`docs/mimari.md`, karar 4). Yardımcı araç:

- **Parametre almaz.** `sys.argv` okunmaz; okunan üç yol koda yazılıdır
  (`EFI/pardus/shimx64.efi`, `EFI/pardus/grubx64.efi`,
  `EFI/BOOT/BOOTX64.EFI`).
- **Diske yazmaz.** Dosyalar yalnızca okunur, root olarak çalışan
  Python'un `__pycache__` yazması kapatılır; testlerde gösterilir.
- **EFI bölümü bağlı değilse dosyalara bakmaz** (`esp_not_mounted`),
  çünkü boş bağlama noktasındaki eski dosyalar yanıltıcı olur.
- **Normalde her zaman 0 ile çıkar.** Böylece 126 (pencere kapatıldı) ve
  127 (yetki yok) yalnızca `pkexec`'ten gelir; beklenmedik bir hatada
  Python'un 1 kodu `check.py`'de "başarısız" sayılır. Üç durumda da
  `esp` boş kalır ve kullanıcı `esp_not_checked` görür.

### 4.3 Arayüz, yetki akışı ve mesajlar (Sena)

**Sayfa.** "Önyükleme Sağlığı", pardus-about ana penceresindeki
`GtkStack`'e ikinci sayfa olarak eklendi. Başlık çubuğundaki bir
`GtkStackSwitcher` iki sayfa arasında geçişi sağlar ("Pardus Hakkında" ve
"Önyükleme Sağlığı"). Sayfanın üstünde genel durum (simge ve başlık),
ortada bulgu listesi, altta "EFI bölümünü de incele" düğmesi bulunur.
Her bulgu satırında seviye simgesi, ne bulunduğu, neden önemli olduğu,
önerilen adım ve varsa geri alma adımı yer alır. "Teknik ayrıntılar"
bölümü, komut satırının verdiği JSON'un aynısını seçilebilir metin olarak
gösterir.

**Yetki isteme akışı.** Sayfa modülü `check.py`'deki adımlarla kullanır
(karar 6, Şema 2):

1. Sayfa ilk açıldığında `collect_state()` ve `evaluate()` arka plan
   iş parçacığında çalışır ve sonuç parola sorulmadan gösterilir. Bu
   sonuçta `esp_not_checked` bulgusu vardır ve kullanıcıya düğmeyi
   gösterir.
2. Kullanıcı düğmeye basınca `read_esp()` yine arka plan iş
   parçacığında (`Gio.Task`) çalışır; `pkexec` parola penceresini açar
   ve arayüz bu sırada donmaz.
3. Parola girilirse aynı durum nesnesine yalnızca `esp` eklenir ve
   kurallar yeniden değerlendirilir; sistem baştan toplanmaz.
4. Pencere kapatılır ya da yetki verilmezse kısmi sonuç ekranda kalır,
   düğmenin yanında nedeni yazar ("Parola penceresi kapatıldığı için EFI
   bölümü incelenmedi") ve kullanıcı yeniden deneyebilir.

**Mesajlar ve çeviri.** Kural motoru metin üretmez; `messages.py` bulgu
kimliğini dört parçalı bir metne çevirir: başlık, açıklama, önerilen tek
adım ve geri alma. Metinler İngilizce yazıldı ve `_()` ile işaretlendi;
depodaki `update-translations.sh` xgettext'i varsayılan anahtar
sözcükleriyle çalıştırdığı için başka bir işaret kullanılmadı. Metinler
gösterilirken uygulamanın gettext alanıyla (`pardus-about`) çevrilir;
Türkçesi `po/tr.po`'dadır. Bu, depodaki diğer metinlerin izlediği
yoldur. Metinler bulgunun kanıt türüne uyar: `signature_present` olan
bir bulgu için "imza bulundu, doğrulanmadı" denir, "geçerli imza"
denmez. İki bulgu ek alana göre değişir. `check_unavailable` için her
konunun (`SecureBoot`, `grub_sbat` vb.) kendi başlığı ve açıklaması
vardır. `shim_validation_disabled` için öneriyi kural motorunun seçtiği
`variant` belirler; değer bilinmiyorsa temkinli öneri ("olduğu gibi
bırakın") gösterilir. Canlı oturumda her bulgunun altına "Bu bir canlı
oturum, kurulu sistem değil" notu eklenir.

## 5. Sistem mimarisi

Sorumlu: Feyza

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

**Yardımcı araç ve polkit eylemi** (#6, PR #25). Yardımcı araç 75
satırlık tek bir dosyadır; ayrıştırmayı `pe.py`'ye bırakır ve 4.2'deki
kuralları uygular. Polkit eylemi `polkit/` altında, `meson.build` ile
`/usr/share/polkit-1/actions/` altına kurulur; açıklaması Türkçe'dir.
`tests/test_helper.py`'deki 30 test parametrelerin yok sayıldığını, diske
hiçbir şey yazılmadığını, çıktının şemadaki `esp` alanına uyduğunu ve
bağlı olmayan EFI bölümünü sınar.

Yardımcı araç gerçek bir Pardus 25.2 XFCE oturumunda da denendi (7.3):
parola penceresi Türkçe açılıyor, kapatılınca `pkexec` 126 dönüyor,
doğru parolayla şemaya uyan JSON geliyor.

Sapmalar:

- **Yedek önyükleyici de okunuyor.** Öneride yalnızca shim ve GRUB
  vardı; `EFI/BOOT/BOOTX64.EFI` eklendi. Pardus kurulumunda bu dosya yok
  ve önyükleme girdisi silinirse sistem açılmıyor (`docs/dogrulama.md`,
  bulgu 15); bilginin toplanması bu yüzden yararlı. Kurallar bu dosyaya
  henüz bakmıyor.
- **`auth_admin_keep` çağıran sürece bağlı.** Parola aynı süreçten
  gelen ikinci çağrıda sorulmuyor, yeni bir süreçte yeniden soruluyor
  (polkit davranışı, VM'de ölçüldü). Arayüz yardımcı aracı hep aynı
  süreçten çağırdığı için kullanıcıya bir oturumda bir kez sorulur.

**Teslim paketi** (#26). `scripts/teslim.py` Aşama 2 §3'teki zip
yapısını (`source_code/`, `README.md`, `technical_report.pdf`,
`VIDEO_LINK.txt`) tek komutla üretir. Kaynak kod `git archive` ile
alındığı için yalnızca commit'lenmiş dosyalar girer; `.git`,
`__pycache__` ve derleme çıktıları girmez. Zaman damgaları commit'ten
alınır, aynı commit her zaman bayt bayt aynı zip'i verir. Kullanılan
üçüncü taraf bileşenler `docs/ucuncu_taraf.md`'de.

Paket, bütün PR'lar birleştikten sonra `onyukleme-sagligi` dalının son
commit'inden üretilir; rapor PDF'i ve `VIDEO_LINK.txt` yanına eklenir
(`python3 scripts/teslim.py`). 6 Aralık'taki taslak paket (296 kaynak
dosya, 2,8 MB) başka bir makinede `unzip` ile açıldı ve 249 testin hepsi
oradan geçti. Python'un `zipfile` modülüyle açıldığında dosya izinleri
korunmuyor; yardımcı aracın çalıştırılabilir olmasını sınayan test o
zaman başarısız oluyor. Bu yüzden README zip'in `unzip` ya da dosya
yöneticisiyle açılmasını söylüyor. Zip'i UZAK'a Feyza yükler (#26).

### 6.3 Arayüz, mesajlar, sistem raporu ve paket (Sena)

#### 6.3.1 Dosyalar

| Dosya | Satır | Test | Görevi |
|---|---|---|---|
| `src/util/boothealth/messages.py` | 350 | 14 (`test_messages`) | bulgu kimliği → çevrilebilir metin |
| `src/widget/BootHealthPage.py` | 297 | – | Önyükleme Sağlığı sayfası ve yetki akışı |
| `src/util/boothealth/report.py` | 44 | 3 (`test_report`) | sistem raporuna `boot_health.json` |
| `src/MainWindow.py` | +26 | – | sayfanın ana pencereye eklenmesi |
| `src/util/SystemReportManager.py` | +21 | – | raporda `report.py`'nin çağrılması |
| `po/tr.po` | +86 metin | (`test_messages`) | Türkçe çeviriler |

Sayılar 7 Aralık 2026'daki `onyukleme-sagligi` dalına göredir
(`569969f`); bu dalda toplam 249 test geçiyor.

#### 6.3.2 Gerçekleştirim ayrıntıları

- **Sayfa kodda kuruldu.** pardus-about'un arayüzü
  `ui/MainWindow.glade` dosyasındadır. Önyükleme Sağlığı sayfası ise
  ayrı bir Python sınıfı (`BootHealthPage`, bir `Gtk.Box`) olarak yazıldı
  ve `MainWindow` tarafından yığına eklenir. Böylece mevcut Glade
  dosyasına dokunulmadı ve sayfa tek bir dosyada incelenebilir hâle
  geldi. Bileşen adları Pardus kurallarına uyar
  (`ui_boot_health_esp_button` vb.).
- **Kontrol sayfa ilk açılınca çalışır**, uygulama açılırken değil.
  Önyükleme Sağlığı sayfasına hiç girmeyen kullanıcı için ek iş yapılmaz.
- **İş parçacıkları.** Hem parolasız toplama hem `read_esp()`
  pardus-about'taki diğer arka plan işleri gibi `Gio.Task` ile çalışır.
  Modülde beklenmeyen bir hata olursa sayfa "Önyükleme zinciri kontrol
  edilemedi" der; uygulama kapanmaz.
- **Çeviri testleri.** `test_messages.py`, `messages.py` ve sayfa
  dosyasındaki her işaretli metnin `po/tr.po`'da boş olmayan bir
  çevirisi olduğunu, her bulgu kimliğinin ve her `check_unavailable`
  konusunun metni olduğunu ve imza bulunan bulgularda "doğrulanmadı"
  ifadesinin geçtiğini denetler. Böylece kural motoruna eklenen yeni bir
  bulgu metinsiz kalırsa test başarısız olur.
- **`boot_health.json`.** Sistem raporu zaten `pkexec` ile root olarak
  üretiliyor. `SystemReportManager._generate_report()` sonunda
  `report.write()` çağrılır; EFI bölümü yardımcı aracın
  `collect_esp()` işleviyle doğrudan okunur, ikinci bir parola sorulmaz
  (karar 3). Dosya komut satırı çıktısıyla aynı biçimdedir
  (`state`, `result`, `esp_error`). Modülde bir hata olursa rapor yine
  üretilir ve hata dosyaya yazılır.
- **`.deb` paketi (#16).** Modül, sayfa ve yardımcı araç `src/` altında
  olduğu için mevcut `install_subdir('src', ...)` kuralıyla pakete
  giriyor; polkit eylemi #25'te `polkit/meson.build`'e eklendi; yeni bir
  paket bağımlılığı yok. Tek değişiklik `debian/changelog`'daki
  `1.2.7+onyukleme1` sürümü. Paket 5 Aralık'ta yeni kurulmuş bir Pardus
  25.2 sanal makinesinde `dpkg-buildpackage -us -uc -b` ile derlendi ve
  ISO'daki `pardus-about 1.2.4`'ün üzerine kuruldu. Menüden açılan
  uygulamada sekme ve bütün metinler Türkçe; parola penceresi yardımcı
  aracın kendi polkit eylemini gösteriyor ("EFI bölümündeki önyükleme
  dosyalarını okumak için yetkilendirme gerekiyor"); "Sistem Raporu
  Çıkart..." ile üretilen arşivde `boot_health.json` bulunuyor ve EFI
  bölümü ikinci parola sorulmadan okunmuş.

#### 6.3.3 Öneriden sapmalar ve nedenleri

| Sapma | Neden |
|---|---|
| Sayfa Glade yerine Python koduyla kuruldu | Mevcut Glade dosyasında çakışma çıkmasın ve sayfa tek dosyada incelensin. |
| Önerideki "Sağlıklı / Uyarı / Bilgi" mesajları her bulgu için dört parçaya (başlık, açıklama, önerilen adım, geri alma) ayrıldı | Karar 5: her bulguya tek ve geri alınabilir bir adım. |
| "Secure Boot açılabilir" mesajı "imza bulundu ama doğrulanmadı; açılış garanti edilemez" oldu | İmza yalnızca var/yok olarak kontrol ediliyor (karar 2). |
| Kopyalanabilir pano çıktısı (isteğe bağlı, #22) yapılmadı | Süre; kapsamdan çıkarıldı. Yerine "Teknik ayrıntılar" bölümündeki JSON seçilip kopyalanabiliyor. |
| Sistem raporu "satırı" ayrı bir `boot_health.json` dosyası oldu | Karar 3: arşivdeki diğer dosyaların biçimi değişmesin. |
| Arayüz takvimde 4. haftadaydı, 5 Aralık'ta tamamlandı | Bkz. 8. bölüm. |

#### 6.3.4 Gerçekleştirim sırasında bulunan ve düzeltilen hatalar

| Hata | Nasıl bulundu | Düzeltme |
|---|---|---|
| EFI bölümü bağlı değilken (`esp_not_mounted`) sayfa yine "EFI bölümü incelendi" diyordu | sahte GTK ile sayfanın senaryolarla çalıştırılması | Hata varsa düğmenin yanında "EFI bölümü /boot/efi konumuna bağlı olmadığı için dosyaları okunamadı" yazıyor |

5 Aralık'ta yeni kurulmuş bir Pardus 25.2 XFCE sanal makinesinde
(VirtualBox, EFI) sayfa hem kaynak koddan hem kurulu paketten denendi;
yeni bir hata bulunmadı. Sonuç `docs/pardus-dogrulama.md`'deki kurulumla
aynı çıktı (GRUB imzasız, beklenen yolda shim yok); bu makinede ayrıca
`setup_mode` bulgusu üretildi, çünkü VirtualBox Secure Boot anahtarlarını
kaydetmemişti. Bu, `setup_mode` kuralının gerçek bir sistemde ilk kez
tetiklenmesidir. 800×600 gibi küçük ekranlarda pardus-about penceresi
büyütülmeden ekrana sığmıyor; bu uygulamanın genel boyutundan
kaynaklanıyor, pencere büyütülünce sayfa düzgün görünüyor.

## 7. Test ve değerlendirme

Sorumlu: Kıvanç (Feyza 7.1'i yazar)

Kullanılabilirlik bulguları teknik testlerden ayrı verilir.

### 7.1 Birim testleri (Feyza)

Teşhis modülünün testleri `tests/` altında, yalnızca `unittest` ile
yazıldı. Pardus kurulu olmayan bir makinede de çalışırlar ve her PR'da
CI'da koşarlar. 6 Aralık 2026 itibarıyla modülün 195 testi var (`pe` 38,
`efivars` 42, `collect` 38, `rules` 61, `check` 16); yardımcı araç (30),
mesajlar (14), sistem raporu (3) ve sahte kök dizinler (7) testleriyle
birlikte depoda 249 test var. Testler dört şeyi güvenceye alır:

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

Modül dört tür ortamda denendi. Ayrıntılar, komutlar ve ham çıktılar
`docs/pardus-dogrulama.md`, `docs/dogrulama.md` ve `tests/vm/`
altındadır.

| Ortam | Neyi sağladı |
|---|---|
| Pardus 25.2 kapsayıcısı (`pardus/yirmibes:2`) | Pardus depolarındaki paketler ve EFI dosyaları |
| Pardus 25.2 XFCE ISO'su (MD5 doğrulandı) | Canlı ortamdaki shim, GRUB ve çekirdek |
| Laboratuvar makinesi (gerçek UEFI, Debian 13) | Gerçek EFI değişkenleri ve `mokutil` karşılaştırması |
| QEMU + OVMF sanal makineleri | Gerçek UEFI firmware'i: Secure Boot açık, kapalı, Setup Mode, Secure Boot desteksiz firmware ve Legacy BIOS |
| Sanal makineye kurulu Pardus 25.2 | Pardus'un kendi kurucusuyla (`pardus-installer` 4.0.1) yapılan kurulum; iki farklı ana makinede iki bağımsız kurulum |

Sanal makineler betiklerle yönetilir: Pardus'un kurucusu otomatik
çalıştırılır, kurulu sistem açılır ve modül seri konsoldan normal
kullanıcı ve root olarak çalıştırılır; kurulu diske hiçbir şey yazılmaz.

Kurulu sistemde ölçülen başlıca durumlar (`docs/dogrulama.md`, bulgu 4–7
ve 12–15):

- EFI bölümünde yalnızca imzasız `EFI/pardus/grubx64.efi` var; shim ve
  yedek önyükleyici yok, firmware girdisi doğrudan GRUB'u gösteriyor.
- Bu GRUB bir paketten gelmiyor: kurulumda `grub-install` tarafından
  üretiliyor (`/boot/grub/x86_64-efi/core.efi` ile aynı), çünkü Pardus'un
  imzalı GRUB paketi boş. İki bağımsız kurulum bayt bayt aynı dosyayı
  üretti.
- Secure Boot açılınca kurulu sistem açılmıyor ("Access Denied"); ISO da
  açılmıyor ("Security Violation").
- EFI bölümü `fmask=0022` ile bağlanıyor; çekirdek dosyası herkese
  okunabilir ve imzalı.

**Sahte kök dizinler (#8).** Her bulgu kimliği için `tests/fixtures/roots/`
altında bir dizin var (13 dizin). EFI değişkenleri laboratuvar
makinesinden, paket kayıtları Pardus kapsayıcısından, `.sbat` bölümleri
gerçek dosyalardan alındı; hangi değerin nereden geldiği her dizinin
`README.md`'sinde yazılı. `collect.py` her dizinde `expected.json`'daki
durumu üretiyor. Kurulu Pardus'u temsil eden `sb_off_grub_unsigned`
dizini sanal makinedeki gerçek kurulumun durum nesnesiyle karşılaştırıldı;
yalnızca sentetik dosyaların özetleri ve çekirdek sürümü farklı.

### 7.3 Karşılaştırma, yanlış alarm ve başarısızlık testleri (Kıvanç)

**Bağımsız araçlarla karşılaştırma.** Modülün okuduğu her değer başka
bir araçla karşılaştırıldı (`tests/compare_tools.py`):

| Karşılaştırma | Ortamlar | Sonuç |
|---|---|---|
| `pe.py` ↔ `sbverify` (imza sayısı), `pesign` ve LIEF (Authenticode özeti) | ISO'dan, Pardus ve Debian paketlerinden 12 gerçek dosya (shim, GRUB, MOK yöneticisi, çekirdek) | 12/12 uyumlu |
| `efivars.py` ↔ `mokutil` (Secure Boot, Setup Mode, doğrulama, MOK, SBAT) | Laboratuvar makinesi; VM'de canlı ISO (Secure Boot kapalı, Setup Mode, desteksiz firmware, Legacy) ve kurulu sistem | Tüm ortamlarda 0 uyumsuzluk |
| `fwupdmgr security` | Kurulu sistemin geçici kopyası | Ölçülemedi: `fwupd` Pardus'ta kurulu gelmiyor, kurulunca sanal makinede "HSI unavailable" diyor |

**Başarısızlık senaryoları.** Yetki reddi, kapatılan parola penceresi
(`pkexec` 126), okunamayan ve kısa EFI değişkenleri, bozuk MOK listesi,
bağlı olmayan EFI bölümü ve beş farklı biçimde bozulmuş EFI dosyası
denendi. Modül hiçbirinde çökmedi ve hiçbirinde uyarı üretmedi; okuyamadığı
değeri `null` (bilinmiyor) bıraktı. Bozuk dosyalarda `pe.py`,
`sbverify`'dan daha katı davranıyor: bozuk dosyaya "imzasız" demiyor.
Bilinen sınır: imza bloğu bozulmuş bir dosya hâlâ "imzalı" sayılıyor,
çünkü imza kriptografik olarak doğrulanmıyor (karar 2).

**Yanlış alarm.** Kural motoru yazılmadan önce dokuz olası yanlış ya da
eksik alarm belirlenmişti. Kural motoru gerçek kurulu sistemin ve canlı
ISO'nun durumlarıyla, bozuk durumlar da gerçek durumun tek bir alanı
değiştirilerek denendi:

- Kurulu Pardus'ta sonuç beklendiği gibi: GRUB imzasız uyarısı ve "zincirde
  shim yok" bilgisi; normal kullanıcı ve root aynı sonucu alıyor.
- Dokuz maddeden beşi kural motorunda giderilmiş durumda (ör. Pardus'ta
  shim olmaması artık "kontrol yapılamadı" değil, ayrı bir bilgi).
- İki madde sürüyor. EFI bölümündeki GRUB bozuksa uyarı verilmiyor,
  yalnızca "kontrol yapılamadı" bilgisi çıkıyor; bu,
  `docs/bilinen-kisitlar.md`'de 10. bilinen hata olarak yazıldı ve teslim
  süresi nedeniyle kod değiştirilmedi. GRUB dosyası hiç yoksa bilgi
  düzeyinde kalması bilinçli (aynı madde). Canlı oturumda EFI bölümü bağlı
  olmadığı hâlde kullanıcıdan parola isteniyor; bu, kullanılabilirlik
  değerlendirmesinin de bulgusu (7.4).

**Test ortamıyla ilgili bir not.** Ubuntu'nun "Secure Boot desteksiz"
OVMF dosyası aslında Secure Boot destekli derlenmiş; bu dosyayla yapılan
deneme fark edilmeden Setup Mode denemesine dönüşüyordu. Pardus'un da
kullandığı Debian OVMF'si ile tekrarlandı. Modül bu durumu doğru
bildirmişti (`mokutil` ile aynı).

### 7.4 Kullanılabilirlik değerlendirmesi (Kıvanç)

Bu bölüm teknik doğrulamadan ayrıdır: modülün doğru sonucu bulup
bulmadığını değil, kullanıcının ekrandaki mesajdan ne olduğunu, ne
yapması gerektiğini ve nasıl geri alacağını çıkarıp çıkaramadığını sınar.
Ayrıntılar ve ekran görüntüleri `docs/kullanilabilirlik.md`'de.

**Yöntem.** Altı görev ve başarı ölçütleri denemeden önce yazıldı
(1 Aralık). Değerlendirme iki parçadan oluşur:

- **Bilişsel adım adım değerlendirme (Claude Code ile).** Sayfa kurulu
  Pardus 25.2 sanal makinesinde, kodu değiştirilmeden, 13 sahte kök
  dizinin her biriyle açıldı (`tests/vm/ui_fixture.py`); parola penceresi
  gerçek `pkexec` penceresiydi. Alınan ekran görüntüleri üzerinden her
  adımda "kullanıcı doğru şeyi yapmaya çalışır mı, doğru eylemi fark
  eder mi, eylemi sonuçla ilişkilendirir mi, ilerlediğini anlar mı?"
  soruları Claude Code ile yanıtlandı; bulguları ben okuyup onayladım
  (10.2).
- **Ekibin canlı denemesi.** Ekip arayüzü kendisi de gerçek bir Pardus
  oturumunda baştan sona denedi: sayfa açılıyor, parolasız sonuç
  geliyor, "EFI bölümünü de incele" ile parola penceresi açılıyor,
  pencere kapatılınca kısmi sonuç kalıyor, parola girilince tam sonuç
  geliyor. Arayüz beklendiği gibi çalışıyor.

Gerçek, ekip dışından kullanıcılarla görev temelli deneme yapılamadı;
bu yüzden süre ve tereddüt ölçülemedi.

**Sonuç.** Adım adım değerlendirmede altı görevin dördü başarılı, biri
yardımla (canlı USB), biri kısmen (yardım istemek; kopyalanabilir özet,
#22, yapılmadı). Önerilen adım ve geri alma satırları jargonsuz ve
görevlerin çoğu yalnızca bu iki satırla çözülebiliyor: imzasız GRUB'da
"Secure Boot'u açmayın", "Açtıysanız BIOS'tan yeniden kapatın". Parola
penceresi amacını Türkçe söylüyor; kapatılınca kısmi sonuç ve nedeni
sayfada kalıyor.

**Bulgular** (önem: ciddi = yanlış sonuca varır ama kalıcı zarar yok;
küçük = tereddüt):

| Bulgu | Önem |
|---|---|
| Canlı oturumda ve Legacy kipte "EFI bölümünü de incele" öneriliyor ve parola isteniyor; sonuç değişmiyor | ciddi |
| Parolasız ilk ekran Secure Boot hakkında bir şey söylemiyor; düğmeye basmayan kullanıcı uyarıyı görmez | ciddi |
| Bozuk GRUB için "İşlem gerekmiyor" deniyor (bilinen hata 10) | ciddi |
| "Sorun bulunmadı" simgesi Pardus'un temasında yok, bozuk görünüyor | küçük |
| Bazı "Önerilen adım" satırları eylem değil ("Olduğu gibi bırakın", "bunu bilin") ama başlık "Bir adım öneriliyor" | küçük |
| Parolanın yalnızca okumak için istendiği önceden söylenmiyor | küçük |
| "BIOS'tan kapatın" adımı BIOS'a nasıl girileceğini söylemiyor; bulgu metinlerinde shim, MOK, SBAT gibi terimler var | küçük |

Kritik bulgu (kullanıcının sistemini açılmaz bırakması) yok: Secure Boot
açılırsa sistem açılmıyor, ama her uyarıda geri alma adımı yazılı.
Teslim süresi nedeniyle bulgular için kod değiştirilmedi; 9.4'teki
gelecek çalışmanın bir parçası.

## 8. Grup çalışması

Sorumlu: Sena

**Görev dağılımı.** İş bölümü öneride belirlendi ve dönem boyunca
büyük ölçüde korundu:

| Üye | Sorumluluk |
|---|---|
| Alime Feyza Şahin | yetkisiz okuma kodu, PE ayrıştırıcı, kural motoru, birim testleri, entegrasyon |
| Sena Çoban | GTK arayüzü, yetki akışı, mesajlar ve çeviri, sistem raporu satırı, `.deb` paketi, Pardus deposuna PR |
| Kıvanç Taş | yetkili yardımcı araç ve polkit, test ortamı, doğrulama ve karşılaştırma testleri, teslim paketi |

JSON şeması, Pardus'a durum bildirimi (#19), rapor ve video (#20) ortak
işlerdir.

**İş takibi.** Her iş bir GitHub issue'su olarak açıldı; issue'da
sorumlu, bağımlılık ve tamamlanma ölçütü yazılı. Durum bir proje
panosunda (Todo / In Progress / Done) izlendi. Bağımlılıklar kritik yolu
belirledi: arayüz sayfası (#10) bitmeden yetki akışı (#11), uçtan uca
entegrasyon (#12), paket (#16) ve kullanılabilirlik testi (#15)
başlayamıyordu.

**Dal ve PR düzeni.** `master` Pardus'un özgün kodu olarak bırakıldı;
bitmiş iş `onyukleme-sagligi` dalında toplandı. Her iş kendi dalında
yapıldı ve açıklamasında `Closes #N` yazan bir pull request ile ortak
dala birleştirildi. Her PR'da birim testleri ve PEP 8 denetimi GitHub
Actions üzerinde çalıştı.

**Kod incelemesi.** 5 Aralık'a kadar inceleme döngüseldi: Feyza'nın
PR'larını Kıvanç, Kıvanç'ınkileri Sena, Sena'nınkileri Feyza inceledi.
Teslime az kaldığı için 5 Aralık'ta grup kararıyla bu sıra kaldırıldı;
o tarihten sonra bir PR'ı, açan kişi dışında o an müsait olan üye
inceledi (`docs/README.md`). Uygulamada döngüsel düzen her zaman
işlemedi. Feyza'nın PR'larının hepsi (#24, #28–#33 ve #36–#41) ile
Kıvanç'ın #34 ve #35 numaralı PR'ları son haftada süre nedeniyle
incelemesiz birleştirildi; bunlara birleşmiş hâlleriyle göz atılıp sorun
bulunursa yeni PR'la düzeltilmesi kararlaştırıldı. Kod incelemesinde
bulunan sorunlar mimari belgeye numaralı kural olarak işlendi; örneğin
kural 13–15 28 Kasım akşamki incelemeden sonra eklendi
(`docs/mimari.md`).

**Takvim ve görev değişiklikleri.**

- Öneride arayüz prototipi 4. haftaya (9–15 Kasım) planlanmıştı.
  Diğer derslerin ara sınav ve ödev yükü nedeniyle arayüz çalışmasına geç
  başlandı. Teşhis modülü arayüzden bağımsız tasarlandığı için bu gecikme
  modülün ilerleyişini durdurmadı, ama arayüze bağlı işleri sona itti.
  Arayüz, mesajlar ve sistem raporu çıktısı 5 Aralık'ta tamamlandı; bu yüzden
  kullanılabilirlik testi (#15) ve paket denemesi (#16) son iki güne
  sıkıştı.
- Teşhis modülünün arayüzden bağımsız uçtan uca çalışması (#12) arayüzü
  beklemeden Feyza tarafından yapıldı; komut satırı girişi
  (`python3 -m util.boothealth`) bu sayede eklendi ve gerçek Pardus
  doğrulaması arayüz olmadan yapılabildi.
- 3 Aralık'ta grup kararıyla üç isteğe bağlı işlev (#21, #22, #23) süre
  nedeniyle kapsamdan çıkarıldı (9.3).
- Anlatımlı videoda (#20) iş bölümü şöyleydi: 18 sahnenin ekran
  kaydını Sena aldı; sahneleri üç üye kendi bölümlerine göre
  paylaşarak seslendirdi; sesleri videoyla Kıvanç birleştirdi; son ses
  ve süre düzeltmelerini Feyza yaptı. Ders sorumlusu iş bölümünün
  raporda belirtilmesi kaydıyla serbest bıraktı.

**İletişim.** Günlük haberleşme ve hızlı sorular için bir WhatsApp grubu
kullanıldı. İşle ilgili tartışmalar ve kod incelemeleri GitHub'da, ilgili
issue ya da PR'ın yorumlarında yapıldı; böylece her kararın gerekçesi işle
birlikte kayıt altında kaldı. Önemli kararlar ayrıca `docs/mimari.md`'ye
tarihiyle işlendi.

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

Modül pardus-about'a "Önyükleme Sağlığı" sayfası olarak eklendi (#42),
sonucu sistem raporuna `boot_health.json` olarak yazılıyor (#43) ve
`1.2.7+onyukleme1` paketiyle kuruluyor (#45). Sayfa, parola akışı ve
rapor yeni kurulmuş bir Pardus 25.2 sanal makinesinde hem kaynak koddan
hem kurulu paketten denendi (6.3.4); sonuç ilk test kurulumundakiyle aynı
çıktı: shim yok, GRUB imzasız. Modül ayrıca gerçek bir bilgisayarda
(ASUS VivoBook X415EA) canlı USB ile çalıştırıldı; firmware'in Setup
Mode'da olduğunu buldu ve okuduğu değerler `mokutil` ile aynı çıktı
(`docs/pardus-dogrulama.md`).

**Öneri belgesindeki başarı ölçütleri:**

| Ölçüt | Durum | Kanıt |
|---|---|---|
| Sekiz senaryonun her biri için birim testi; ISO'daki gerçek dosyalarla sınama | Karşılandı | 7.1: 249 test; ISO'dan çıkarılmış imzasız GRUB ve imzalı shim |
| Temel okumaların root olmadan çalışması; tek yetki isteği; yetki verilmezse kısıtlı sonuç | Karşılandı | Karar 4 ve 6; parola penceresi kapatılınca kısmi sonuç kalıyor (6.3) |
| Sanal makinelerde ve test cihazında (Legacy, UEFI, Secure Boot açık) doğru tespit ve arayüzde Türkçe mesaj | Büyük ölçüde | UEFI'li kurulu sistem iki kurucuyla, arayüz dahil denendi; Legacy BIOS ve Setup Mode gerçek UEFI firmware'iyle (OVMF) sınandı (7.2, 7.3); gerçek bir bilgisayarda canlı USB ile firmware değerleri `mokutil` ile aynı çıktı. Secure Boot açıkken kurulu Pardus açılmadığı ("Access Denied") için modül o durumda çalıştırılamadı; bu, modülün verdiği uyarının kendisidir. Secure Boot açık durumlar birim testleri ve sahte kök dizinlerle sınandı. Gerçek donanıma kurulu Pardus denenmedi. |
| Arayüzde yeni sekme; özetin sistem raporuna eklenmesi | Karşılandı | #42, #43; sanal makinede kurulu paketle denendi (6.3.4) |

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
| Kurulu Pardus yalnızca sanal makinelerde (iki kurulum yöntemi) denendi; gerçek donanımda yalnızca canlı USB. Secure Boot açık ve sağlıklı durum gerçek sistemde oluşmuyor | Sonuçlar test edilen kurulumlara göre ifade edildi |
| Bilinen hata: EFI bölümündeki GRUB bozuksa yalnızca bilgi düzeyinde "kontrol edilemedi" çıkar | Bozuk önyükleyici uyarı olarak gösterilmez |

### 9.3 İsteğe bağlı işlevlerin akıbeti

| İşlev | Durum | Nedeni |
|---|---|---|
| GRUB ve çekirdek imzasının kriptografik doğrulanması (#21) | yapılmadı | süre; `db` anahtarlarına kadar X.509 zincirini ayrıştırmak ayrı bir iş ve root altında saldırı yüzeyini büyütür |
| Forum için kopyalanabilir özet (#22) | yapılmadı | süre |
| Firmware ve aygıt teşhis katmanı (#23) | yapılmadı | süre |

Üçü de 3 Aralık 2026'da grup kararıyla kapsamdan çıkarıldı.

### 9.4 Gelecek çalışma

- Kullanılabilirlik bulgularının giderilmesi ve gerçek kullanıcılarla
  görev temelli deneme (7.4, `docs/kullanilabilirlik.md`).
- Kriptografik imza doğrulaması (#21).
- Firmware'in gerçekten açtığı dosyanın (`BootCurrent`) okunması; böylece
  sabit yollara bağımlılık kalkar.
- Pardus ile iş birliği: durum 6 Aralık 2026'da Pardus forumunda
  bildirildi (#19, `docs/pardus_bildirimi.md`). Pardus Destek Ekibi
  7 Aralık'ta Secure Boot'un bilinçli olarak kapalı tutulduğunu, Pardus
  27'de de kapalı kalacağını ve yazılmakta olan yeni `pardus-installer`
  için önerilene benzer bir özellik düşünüldüğünü bildirdi. Modül de
  Pardus'un deposuna önerildi (pardus/pardus-about#36); yeni kurucu
  çıktığında modülün kurallarının onunla birlikte sınanması gerekir.

## 10. Kaynaklar ve yapay zeka kullanımı

### 10.1 Kaynaklar

Sorumlu: Kıvanç (herkes kendi kullandığı kaynağı ekler)

- UEFI Forum, *UEFI Specification 2.10*: Secure Boot, `SecureBoot`,
  `SetupMode` değişkenleri. https://uefi.org/specifications
- Microsoft, *PE Format* ve *Windows Authenticode Portable Executable
  Signature Format*: PE yapısı, sertifika tablosu, Authenticode özeti.
  https://learn.microsoft.com/en-us/windows/win32/debug/pe-format
- shim ve SBAT belgesi (`SBAT.md`): MOK, `MokSBStateRT`, SBAT iptal
  mekanizması. https://github.com/rhboot/shim
- Linux çekirdeği, *efivarfs* belgesi: EFI değişkenlerinin dosya biçimi.
  https://docs.kernel.org/filesystems/efivarfs.html
- polkit ve `pkexec(1)` belgeleri: eylem tanımları, `auth_admin_keep`,
  çıkış kodları. https://www.freedesktop.org/software/polkit/docs/latest/
- Debian `grub2` paketi, `debian/patches/install-signed.patch`:
  `grub-install`'ın imzalı GRUB'u ne zaman kullandığı.
  https://salsa.debian.org/grub-team/grub
- `mokutil`, `sbsigntools` (`sbverify`), `pesign`, LIEF, `fwupd`:
  karşılaştırmada kullanılan araçlar.
- TianoCore EDK II (OVMF) ve QEMU: test sanal makineleri.
  https://github.com/tianocore/edk2, https://www.qemu.org/docs/master/
- Pardus 25.2 XFCE ISO'su ve Pardus depoları.
  https://indir.pardus.org.tr/ISO/Pardus25/

### 10.2 Yapay zeka kullanımı

Her üye kendi beyanını kendisi yazar.

#### Alime Feyza Şahin

Sorumlu olduğum işlerde (teşhis modülü, birim testleri, Pardus
doğrulaması, belgeler) ve rapordaki bölümlerimde (4.1, 5, 6.1, 7.1, 9)
Anthropic'in Claude modelini kullandım. Claude'a öneri belgesini, ders
yönergelerini (Aşama 1 ve 2) ve görev listesini verdim. Claude, başka bir
makinede çalışan bir oturumda depoyu inceleyerek şunların ilk sürümünü
yazdı:

- teşhis modülü (`pe.py`, `efivars.py`, `collect.py`, `rules.py`,
  `check.py`, komut satırı girişi `__main__.py`) ve birim testleri;
- `docs/mimari.md`, `docs/pardus-dogrulama.md`,
  `docs/bilinen-kisitlar.md`, `docs/pardus_bildirimi.md`,
  `docs/demo.md` ve README'deki ilgili bölümler;
- bu raporun 4.1, 5, 6.1, 7.1 ve 9. bölümlerinin taslağı;
- PR açıklamaları, takım arkadaşlarımın PR'ları için inceleme
  yorumlarının taslağı ve Pardus forumuna gönderilen bildirimin metni;
- anlatımlı videonun sahne metinleri.

Anlatımlı videoda kesilen cümle sonlarının düzeltilmesini, bir ses
bozukluğunun kesilmesini ve bekleme anlarının hızlandırılmasını da benim
verdiğim ses kayıtları ve talimatlarla Claude yaptı.

Claude'un çalıştığı ortamda Pardus yoktu; bu yüzden bütün ölçümleri ben
yaptım. Pardus 25.2 sanal makinesini kurdum, Claude'un hazırladığı
komutları çalıştırıp çıktıları ona verdim, Secure Boot açıkken sistemin
açılmadığını gördüm ve kurulum yöntemini kayıtlardan belirledim. Gerçek
donanımda (ASUS VivoBook) canlı USB ile modülü çalıştırdım. Çıktıların
yorumunu Claude ile birlikte yaptık; sonuçları belgelere ben onayladıktan
sonra işledik. Bildirimi foruma kendi hesabımla ben gönderdim.

Tasarım kararlarını, kapsamı ve hangi önerilerin uygulanacağını ben
belirledim. Kodu ikinci bir görüş için OpenAI'ın ChatGPT modeline de
incelettim; hangi yorumların uygulanacağına ben karar verdim. Claude'a
GitHub hesabımı vermedim. Yaptığı değişiklikleri git bundle olarak kendi
makineme aldım, okuyup kendim gönderdim; PR'ları ben açtım ve
birleştirdim, takım arkadaşlarımın PR'larını ben inceleyip onayladım.
Teslim edilen kodun ve metinlerin sorumluluğu bana aittir.

#### Sena Çoban

Sorumlu olduğum işlerde (arayüz, yetki akışı, mesajlar ve çeviri, sistem
raporu çıktısı, `.deb` paketi) ve rapordaki bölümlerimde Anthropic'in
Claude modelini kullandım. Claude'a projenin belgelerini (öneri,
`docs/mimari.md`, `docs/pardus-dogrulama.md`, `docs/bilinen-kisitlar.md`,
bu raporun taslağı) ve görev listesini verdim. Claude depodaki kodu
inceleyerek şunların ilk sürümünü yazdı:

- `messages.py`, `BootHealthPage.py`, `report.py`, `MainWindow.py`'deki
  bağlantı ve ilgili testler (`test_messages.py`, `test_report.py`);
- `po/tr.po`'ya eklenen Türkçe çeviriler;
- bu raporun 2, 4.3, 6.3 ve 8. bölümlerinin taslağı ve README'deki
  kullanım ve paket adımları;
- PR açıklamaları ve #25 için inceleme yorumunun taslağı.

Claude'un çalıştığı ortamda GTK ve paket derleme araçları yoktu; bu yüzden
arayüzü ve paketi gerçek sistemde ben denedim. Pardus 25.2 sanal
makinesini kurdum, yamaları uygulayıp testleri çalıştırdım, sayfayı kaynak
koddan ve kurulu paketten açtım, parola akışını ve sonuçları kontrol
ettim, `.deb` paketini derleyip kurdum ve sistem raporundaki
`boot_health.json` dosyasını doğruladım. Sanal makinede ilk kurulumun EFI
yerine BIOS kipinde yapıldığını, pencerenin küçük ekrana sığmadığını ve
çeviri betiğinin `N_()` işaretini toplamadığını bu süreçte birlikte
fark edip düzelttik. PR'ları kendi hesabımdan açtım; #25'i sanal
makinede çalıştığını gördükten sonra onayladım. Gecikme nedeni ve
iletişim kanalı gibi bilgileri ben verdim. Teslim edilen metinlerin ve
kodun sorumluluğu bana aittir.

#### Kıvanç Taş

Sorumlu olduğum işlerde (yardımcı araç ve polkit eylemi, test verisi,
test ortamı ve doğrulama, kullanılabilirlik değerlendirmesi, teslim
paketi) ve rapordaki bölümlerimde (3, 4.2, 6.2, 7.2, 7.3, 7.4, 10.1)
Anthropic'in Claude modelini Claude Code aracılığıyla kullandım.

Claude, başka bir makinede çalışan bir oturumda depoyu klonlayıp şunları
yaptı: QEMU ve OVMF ile test sanal makinelerini kurdu ve Pardus 25.2'yi
Pardus'un kendi kurucu motoruyla gözetimsiz kurdu; `tests/vm/` altındaki
ölçüm betiklerini yazıp çalıştırdı; `docs/dogrulama.md`'ye eklenen
ölçümleri ve Pardus'a bildirimin taslağını yazdı; #8'deki `.gitignore`
sorununu buldu; dalları güncel `onyukleme-sagligi` üzerine taşıdı;
rapordaki bölümlerimin taslağını yazdı. Kullanılabilirlik
değerlendirmesinde (7.4) bilişsel adım adım değerlendirmeyi, arayüzün
sanal makinede alınan ekran görüntüleri üzerinden Claude yaptı. 

Claude'a GitHub hesabımı vermedim. Yaptığı değişiklikleri git bundle
olarak kendi makineme aldım, okuyup kendim gönderdim; PR'ları
ben açtım ve birleştirdim, takım arkadaşlarımın PR'larını (#47, #48) ben
inceledim. Teslim edilen kodun ve metinlerin sorumluluğu bana aittir.
