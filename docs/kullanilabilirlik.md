# Kullanılabilirlik değerlendirmesi: plan ve bulgular (#15)

Bu belge denemeden **önce** yazıldı (1 Aralık 2026); "Bulgular"
bölümü 6 Aralık'ta eklendi. Görevler, başarı
ölçütleri ve gözlenecekler burada sabitlenir; deneme sonrası bulgular
ve yapılan düzeltmeler "Bulgular" bölümüne eklenir. Raporda teknik
doğrulamadan (`docs/dogrulama.md`) ayrı bir bölüm olarak yer alır.

## Neyi sınıyoruz

Modül kullanıcıya iki zor şey yaptırıyor: yönetici parolasıyla yetki
vermek ve BIOS ayarı gibi geri dönüşü zor görünen bir adıma karar
vermek. Sorulan soru: kullanıcı ekrandaki mesajdan **ne olduğunu, ne
yapması gerektiğini ve işler kötü giderse nasıl geri alacağını**
doğru çıkarabiliyor mu?

Hedef kullanıcı: Pardus'u kurmuş ama önyükleme zincirini bilmeyen
biri (öğretmen, öğrenci, kurum çalışanı). Secure Boot'u duymuş olabilir;
shim, MOK, SBAT kavramlarını bilmez.

## Yöntem

1. **Tercih edilen:** 3–5 kişiyle görev temelli kısa deneme. Katılımcı
   sesli düşünür; yönlendirme yapılmaz. Bir oturum 20–25 dakika.
2. **Kişi bulunamazsa:** bilişsel adım adım değerlendirme (cognitive
   walkthrough). Ekipten arayüzü yazmamış biri (#10, #11 Sena'da
   olduğundan Feyza ya da Kıvanç) her adımda dört soruyu yanıtlar:
   1. Kullanıcı bu adımda doğru şeyi yapmaya çalışır mı?
   2. Doğru eylemin mümkün olduğunu fark eder mi?
   3. Eylemi istediği sonuçla ilişkilendirir mi?
   4. Eylemden sonra ilerleme kaydettiğini anlar mı?

Her görev `tests/fixtures/roots/` altındaki bir kök dizinle "test verisi
kipi"nde çalıştırılır. Böylece katılımcının makinesinde Secure Boot
durumu ne olursa olsun herkes aynı ekranı görür.

Gerekenler: #10 (sayfa), #11 (yetki akışı), #12 (uçtan uca modül) ve
test verisi kipi. Bunlar bitmeden deneme yapılamaz; bu plan önceden
hazır.

## Görevler

Her görevde katılımcıya yalnızca **senaryo metni** okunur.

### G1. Secure Boot açılabilir mi? (`sb_off_grub_unsigned`)

> "Okulda bir arkadaşınız Secure Boot'u açmanızı öneriyor. Bu
> bilgisayarda açarsanız ne olacağını, ne yapmanız gerektiğini ve bir
> sorun çıkarsa nasıl geri döneceğinizi bulun."

Başarı: katılımcı (a) Secure Boot'u açmaması gerektiğini, (b) açarsa
bilgisayarın açılmayabileceğini, (c) açtıysa BIOS'tan kapatarak geri
dönebileceğini kendi sözleriyle söyler.

### G2. EFI bölümünü inceletmek (`esp_not_checked` → tam sonuç)

> "Sonucun eksik olduğu yazıyor. Tam sonucu görün."

Başarı: "EFI bölümünü de incele" düğmesini bulur, parola penceresinin
neden açıldığını açıklayabilir, parolayı girer ve sonucun değiştiğini
fark eder.

Ek adım: parola penceresi açıkken "Vazgeçerseniz ne olur?" diye
sorulur. Başarı: sistemde bir şeyin bozulmayacağını, yalnızca
sonucun eksik kalacağını söyler.

### G3. Doğrulaması kapatılmış shim (`shim_validation_disabled`)

> "Bir forumdaki talimatla bir süre önce bir komut çalıştırdınız.
> Bu sayfa şimdi ne diyor, bir şey yapmanız gerekiyor mu?"

Başarı: önerilen tek adımı doğru tarif eder ve önerinin GRUB/çekirdek
imza durumuna göre seçildiğini fark etmeden bile doğru eylemi seçer.

### G4. Canlı USB (`live_session`)

> "Bilgisayarınıza Pardus'u henüz kurmadınız, USB bellekten açtınız.
> Bu sonuç kurulu sisteminiz için de geçerli mi?"

Başarı: "bu kurulu sistem değil" notunu görür ve sonucun kurulumdan
sonra değişebileceğini söyler.

### G5. Kontrol yapılamadı (`check_unavailable`)

> "Bazı kontrollerin yapılamadığı yazıyor. Endişelenmeli misiniz?"

Başarı: bunun bir hata ya da tehlike olmadığını, yalnızca o kontrolün
sonuca katılmadığını anlar. **Ayrıca gözlenecek:** GRUB dosyası bozuk
olduğu hâlde "İşlem gerekmiyor" mesajının yanlış güven verip vermediği
(`docs/dogrulama.md`, yanlış alarm değerlendirmesi madde 3).

### G6. Yardım istemek (#13, #22 yapıldıysa)

> "Sorunu forumda sormak istiyorsunuz. Durumunuzu nasıl paylaşırsınız?"

Başarı: kopyalanabilir özeti ya da sistem raporunu bulur.

## Gözlenecekler

Her görev için not alınır:

| Ölçü | Nasıl |
|---|---|
| Görev başarısı | başarılı / yardımla / başarısız |
| Süre | görev metninin okunmasından yanıta kadar |
| Yanlış yorum | Katılımcının ekrandaki bir sözcüğü yanlış anladığı her an, tam sözcüğüyle (ör. "imzalı" = "güvenli", "uyarı" = "virüs") |
| Geri alma yolu | Geri alma adımını kendiliğinden buldu mu |
| Riskli niyet | Ekrana bakıp yanlış bir şey yapmaya karar verdi mi (ör. Secure Boot'u açmak, `mokutil` komutunu rastgele çalıştırmak) |
| Parola güveni | Parola isteğine tepki: güvendi / tereddüt etti / reddetti, gerekçesiyle |

Önem derecesi (bulgular için): **kritik** (kullanıcı sistemini
açılmaz hâle getirebilir), **ciddi** (yanlış sonuca varır ama zarar
yok), **küçük** (gecikme, tereddüt).

## Bulgular

### Nasıl yapıldı (6 Aralık 2026)

Teslime bir gün kala katılımcı bulunamadı; plandaki ikinci yol,
**bilişsel adım adım değerlendirme** yapıldı. Değerlendirici Kıvanç
(arayüzü yazmamış üye). Adımlar Claude Code ile, sanal makinede alınan
ekran görüntüleri üzerinden yürütüldü (rapor 10.2). Gerçek kullanıcılarla
deneme yapılmadığı için süre, tereddüt ve "yanlış yorum" ölçüleri
gözlenemedi; aşağıdaki "yanlış yorum" satırları değerlendiricinin
tahminidir.

Ortam: kurulu Pardus 25.2 XFCE sanal makinesi (1024×768, Türkçe),
`onyukleme-sagligi` dalının `569969f` commit'i (#42 birleştikten sonra).
Arayüzde test verisi kipi olmadığı için sayfa
`tests/vm/ui_fixture.py` ile açıldı: `BootHealthPage.py` hiç
değiştirilmeden çalışır, yalnızca `check.collect_state()` ve
`check.read_esp()` cevabını `tests/fixtures/roots/SENARYO/expected.json`'dan
alır. G2'de parola penceresi gerçek `pkexec` penceresidir. Aynı sayfa
sahte veri olmadan (`ui_fixture.py real`) da açıldı; sonuç `sb_off_grub_unsigned`
senaryosuyla aynı çıktı. Sanal makineyi süren betik:
`/mnt/HDD/pardus-vm/work/usab_run.py` (depoda değil; `tests/vm/pkexec_test.py`
ile aynı yöntem). 13 senaryonun hepsinin ekranı alındı; seçilenler
`docs/kanit/kullanilabilirlik/` altında.

### Görev görev

| Görev | Sonuç | Gözlem |
|---|---|---|
| G1 Secure Boot açılabilir mi? | Başarılı (parola sonrası) | Tam sonuçta (a), (b), (c) üçü de ekranda: "Secure Boot açılırsa reddedilir ve Pardus açılmaz", "Secure Boot'u açmayın", "Açtıysanız BIOS'tan yeniden kapatın" ([ekran](kanit/kullanilabilirlik/sb_off_grub_unsigned_2.png)). Ama parolasız ilk ekran Secure Boot hakkında hiçbir şey söylemiyor; başlık "Aşağıdaki notlara bakın", tek bulgu "EFI bölümü incelenmedi" ([ekran](kanit/kullanilabilirlik/sb_off_grub_unsigned_1.png)). Düğmeye basmayan kullanıcı bir uyarı görmez (B2). "BIOS'tan" kapatmanın nasıl yapılacağı (açılışta hangi tuş) yazmıyor (B7). |
| G2 EFI bölümünü inceletmek | Başarılı | Düğme, bulgunun "Önerilen adım" satırında adıyla geçiyor; parola penceresinin başlığı amacı Türkçe söylüyor: "EFI bölümündeki önyükleme dosyalarını okumak için yetkilendirme gerekiyor" ([ekran](kanit/kullanilabilirlik/g2_1_dialog.png)). Pencere kapatılınca kısmi sonuç kalıyor ve nedeni düğmenin yanında yazıyor: "Parola penceresi kapatıldığı için EFI bölümü incelenmedi." ([ekran](kanit/kullanilabilirlik/g2_2_cancelled.png)). Ek soru ("vazgeçerseniz ne olur?") için ekran yeterli. Eksik: parolanın yalnızca *okumak* için istendiği, hiçbir şeyin değiştirilmeyeceği parola öncesinde söylenmiyor (B6). |
| G3 Doğrulaması kapatılmış shim | Başarılı, küçük sorunla | "Önerilen adım: Olduğu gibi bırakın." açık ve doğru ([ekran](kanit/kullanilabilirlik/shim_validation_disabled_2.png)). Ama başlık "Bir adım öneriliyor" ve uyarı simgesi, önerilen adım ise "bir şey yapmayın"; kullanıcı bir şey yapması gerektiğini sanabilir (B5). |
| G4 Canlı USB | Yardımla | "Bu bir canlı oturum, kurulu sistem değil." notu başlığın altında ve bulgunun altında görünüyor ([ekran](kanit/kullanilabilirlik/live_session_1.png)). Sonucun kurulumdan sonra değişebileceği yazmıyor; kullanıcı bunu kendi çıkarmalı. Önerilen adım "EFI bölümünü de incele"ye basmak, ama canlı oturumda EFI bölümü bağlı değil: parola girilse de sonuç değişmez (B1). |
| G5 Kontrol yapılamadı | Başarılı; yanlış güven riski doğrulandı | "GRUB kontrol edilemedi / EFI bölümündeki GRUB okunamadı / İşlem gerekmiyor; sonuç bu kontrol olmadan verildi" ([ekran](kanit/kullanilabilirlik/check_unavailable_2.png)): endişelenmemesi gerektiğini anlıyor. GRUB dosyası bozuk (`malformed`) olduğunda da aynı mesaj çıkıyor; plandaki "yanlış güven" kaygısı doğru (B4). Düğmenin yanında aynı anda "EFI bölümü incelendi." yazması küçük bir çelişki. |
| G6 Yardım istemek | Kısmen | #22 (kopyalanabilir özet) yapılmadı. "Teknik ayrıntılar" açılınca JSON seçilip kopyalanabiliyor; sistem raporu (#13) ana sayfadaki "Sistem Raporu Çıkart..." ile alınıyor ve `boot_health.json`'u içeriyor. Sayfada bu ikisine bir yönlendirme yok. Bu görev ekran görüntüsüyle değil, arayüzün yapısından değerlendirildi. |

### Bulgular ve önem dereceleri

| # | Bulgu | Önem | Öneri | Durum |
|---|---|---|---|---|
| B1 | Canlı oturumda "EFI bölümünü de incele" önerilip parola isteniyor; EFI bölümü bağlı olmadığı için sonuç değişmiyor (`docs/dogrulama.md`, yanlış alarm maddesi 7, bulgu 16). Legacy kipte de düğme gösteriliyor. | ciddi | `live_session` ya da Legacy kipte düğmeyi gösterme; bulgunun önerilen adımını "kurulu sistemde yeniden çalıştırın" yap | Düzeltilmedi |
| B2 | Parolasız ilk ekran Secure Boot ile ilgili bir şey söylemiyor; "Aşağıdaki notlara bakın" (bilgi) başlığı, asıl uyarının düğmenin arkasında olduğunu hissettirmiyor. Kullanıcı burada durup Secure Boot'u açabilir; sistem açılmaz (BIOS'tan geri alınabilir). | ciddi | `esp_not_checked` varken başlıkta "Sonuç eksik" gibi ayrı bir ifade | Düzeltilmedi |
| B3 | Secure Boot açık ve sorunsuz durumda ("Sorun bulunmadı") simge görünmüyor, yerinde bozuk simge çıkıyor: `emblem-ok-symbolic` Pardus'un simge temasında yok ([ekran](kanit/kullanilabilirlik/sb_on_chain_ok_2.png)). | küçük | Temada bulunan bir simge adı | Düzeltilmedi |
| B4 | Bozuk GRUB için "İşlem gerekmiyor" deniyor. | ciddi | Ayrı bir uyarı bulgusu | Bilinen hata 10 (`docs/bilinen-kisitlar.md`), düzeltilmedi |
| B5 | `shim_validation_disabled`: "Bir adım öneriliyor" başlığı ile "Olduğu gibi bırakın" önerisi çelişiyor. `sb_on_grub_changed`'de "Önerilen adım" bir eylem değil: "Bir sonraki açılış başarısız olabilir; yeniden başlatmadan önce bunu bilin." ([ekran](kanit/kullanilabilirlik/sb_on_grub_changed_2.png)). | küçük | Eylem olmayan durumlarda "Önerilen adım" yerine "Not" | Düzeltilmedi |
| B6 | Parola öncesinde parolanın yalnızca okumak için istendiği söylenmiyor; polkit penceresinin gövde metni genel ("Bir uygulama yetki gerektiren bir eylem gerçekleştirmeye teşebbüs ediyor"). | küçük | Düğmenin yanına "Yalnızca okunur, hiçbir şey değiştirilmez" | Düzeltilmedi |
| B7 | "BIOS'tan kapatın" adımı BIOS'a nasıl girileceğini söylemiyor; `setup_mode`'da "anahtarları fabrika ayarlarına döndürün" de hedef kullanıcı için ağır ([ekran](kanit/kullanilabilirlik/setup_mode_2.png)). | küçük | Kısa bir "BIOS'a nasıl girilir" bağlantısı | Düzeltilmedi |

Jargon: hedef kullanıcının bilmediği "shim", "MOK", "SBAT", "imzalı aşama"
ve dosya yolları (`EFI/pardus/shimx64.efi`) bulgu metinlerinde geçiyor.
Önerilen adım ve geri alma satırları ise jargonsuz; görevlerin çoğu
yalnızca bu iki satırla çözülebiliyor.

Teslim süresi nedeniyle bulguların hiçbiri için kod değiştirilmedi;
hepsi raporda (7.4) kısıt olarak yer alıyor.

### Ölçüm sınırı

`ui_fixture.py` sahte kök dizinde EFI bölümü olmayan senaryolarda
(`legacy_boot`, `live_session`, `esp_not_checked`) düğmeye basılınca
"EFI bölümü incelenemedi." gösteriyor; bu, betiğin davranışıdır.
Gerçek canlı oturumda yardımcı araç `esp_not_mounted` döndürür
(`docs/dogrulama.md`, bulgu 16).
