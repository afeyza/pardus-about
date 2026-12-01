# Kullanılabilirlik değerlendirmesi: plan (#15)

Bu belge denemeden **önce** yazıldı (1 Aralık 2026). Görevler, başarı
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

Deneme yapıldıktan sonra doldurulacak: katılımcı ya da değerlendirici,
görev, gözlem, önem, yapılan düzeltme (commit / issue bağlantısı).
