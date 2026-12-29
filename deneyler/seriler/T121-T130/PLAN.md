# AVUL × Bağlarca • T121–T130 • 29 Aralık 2026

İlk planın yayıma uyarlanmış sürümü. T120 ölçümleri önceden biliniyordu. İkinci bölüm T129 sonuçları ölçülmeden önce ayrıntılandırılan seçim ve denetim kurallarını içerir. Sonuçlar [ayrı sayfada](SONUC.md) verildi.

| Tur | Görev | Ana denetim |
|---|---|---|
| T121 | Eski kaydı ve üç açık sonucu doğrula | Önceki 48 içerik özeti, 4.000 karar ve T120 yargısı aynı |
| T122 | Bir gözlemi defalarca görmenin etkisi | Aynı olayın kopyası sayılmaz. Aynı yanıltıcı kanıtla farklı gerçeklikler ayrılabilir mi? |
| T123 | Eski bağı güvenceye al | On anahtarda geri alınabilir, en fazla beş denemeli yazma. Kalıcı kayıt yeniden açılmalı |
| T124 | Kör bellek deneyi | Yanlış öneri ve gerçek değişim. Eski kayıp en fazla %5, gerçek değişimde öğrenme en az %70. Ortak yanlılık dahil |
| T125 | Görüntü erişim sınırı | Aynı sesin iki zıt çiftte tekrar edilmesinin etkisi ve ayrı kontrol |
| T126 | Seyrek görsel karar | T112 hedefleri. Önizleme yok. Her önekte en fazla dörtte bir. Eski doğru kaybı en fazla 5 puan, yanlış çiftler en az yarıya inmeli, yeni kabul %5 altı |
| T127 | Yeni ses | Katılımcı dışarıda bırakma. Her kişide %70. Tanıdığı kaydı bulma ayrıca |
| T128 | Yeni şekiller | Yeni el yazısı ve yeni çizim ailesinde ayrı ayrı %70. Sınıf tahmini ile birebir eski kabulü ayrı say |
| T129 | Kendi gözlemine itiraz | Dört bağlamlı ağ gerçek yanıtı veya aday sözcüğü almayacak. Beklenen eylem sonucundan sapmayı bulup kendi adayını çıkaracak |
| T130 | Dondurulmuş ortak denetim | Yeni tohumlarda aynı sorular. Bütün koşulları birlikte incele. İlk örnek ve son öğrenci değişmeden kalsın |

## T129 ve T130 koşulları

Kayıtlı T119 galerisini kullan. Dört bağlam için yeni, rastgele dengeli ikili kural öğret. Dört sonuç on sözcüğe tekil kod garantilemez. Birden fazla aday ayırt edilemiyorsa kalıcı yazma. Etiketi veya hata rejimini sorgulayıcıya aktarma. Her senaryoda başlangıçta doğru bellek ve gerçekte değişmiş hedef eşit sayıda. 8 geliştirme kökü 12900–12907, 16 ayrılmış kök 13000–13015. Kök başına 10 adres ve adres başına 10 ayrı alternatif olay. Başlangıç her olayda aynı. Bu sayılar ayrı insan veya yeni algı kaydı sayısı değildir.

- Dondurulmuş ve tek başına yeni ölçüme göre yazan kollarla kıyasla.
- Anlık ödülden eylemin sonucunu tahmin et. Eski beklentiyle karşılaştır. Her iki sözcüğü ayıran deneyleri kendi seç. Başka iki ya da üç tanıdık kaydın sonuçlarıyla ters dönmüş ödül işaretini sınamak ek maliyet getirir. Dört tanıma sorgusu ve en fazla üç referans sorgusu, ardından en çok beş yeni eylem. En çok 12 sorgu. Eylem sonucu gözlemden bağımsız olarak ölçülebiliyorsa ayrı kolda karşılaştır.
- Temiz, %10 bağımsız ödül hatası, tüm kanalda ters ödül, yalnız hedefte ısrarlı yalancı sonuç ve gecikmeli kanala da yayılan ortak hata. Son iki durumda hedefe ait anlık ödül aslında başka bir sözcüğü destekler. Hata kanıtını güvenilir etiket gibi doğrudan vermek yok. Ayrı, gecikmeli sonucun güvenilir olması kontrollü deney varsayımıdır.
- Gerçek değişime itiraz, sağlam anıya yanlış alarm, kalıcı düzeltme, zararlı değişim, yanlışken başka yanlışa geçiş, yoklama sayısı ve eskiye geri dönüş ayrı. Sonuç ölçütü her ortamda eski kayıp en fazla %5, gerçek değişimlerin en az %70'i düzelmiş, karar için en çok 12 ölçüm ve ana durum en fazla 8.192 bayt. Hedefe ait tüm geri bildirim yanlışsa gerçek değişimin kanıtı da eksiktir. Bu koşul kayıp olsa bile tablodan çıkarılmaz.
- Ek karşılaştırma olarak aynı girdi dizisi bir dünyada gerçek değişim, diğerinde ortak hata. Her kararı dondur, iki gerçeğe göre tekrar say. Bu deneyde ikisini birden kusursuz ayırdığını söylemek veri sızıntısı işaretidir.
- Yeni sürüme geçmek için üç eski sorun da çözülmüş olmalı. Bir sorun bile çözülmezse aday araştırma aşamasında kalır. T131 bu seriye dahil değildir.

## T129–T130 • Karar protokolü

Bu ek bölüm, T129 sonuçları hesaplanmadan yazıldı. Önce T120'deki dört bağlamlı ağ sınanacak. Dört ikili sonucun birden çok sözcükte aynı olabileceğini bildiğimiz için sekiz farklı bağlam üzerinde eğitilip her olayda en fazla dördünü seçen bir aday da baştan sınanacak. Bu amaçla T120'deki Ag sınıfı, sekiz yuva ve her yuvada ham 128 bit girdiyle kullanılacak. Dört bağlama karşı iki kat eğitim örneği alır. Sekizli ağın sabit ilk dört bağlamı ayrıca ölçülür. Artan eğitimin ve etkin seçimin etkileri ayrı tutulur.

1. Deneyde tanıdık bir ses izi veya onun el yazısı, kamera, internet simgesi ya da sözcük karşılığı sunulur. Duyu kararları ilk örneğin kaydından elde edilir. Deney ortamı bu tanıdık anahtara bağlı anlamın değişip değişmediğini saklar. Denetçi yeni anlamı veya bir aday etiketi vermez. Her olay başlangıç durumunun kopyasından yürür.
2. Dört veya sekiz farklı ortamda hangi eylemin ödül getireceğini ağ 32 tur deneyerek öğrenir. Eski anıyı eleştiren yordam, ağın eylem tahminlerine göre kalan adayları en dengeli ayıran bağlamı seçer. Seçilen eylemin yalnızca 0/1 sonucu görülür. Eski anıyla çelişen en az bir sonuç varsa şüphe sayılır. Tek bir yeni aday bulunmazsa eski değer korunur. Seçim ve durma kuralları elle yazıldı.
3. Denetimli kollarda önce üç tanıdık referans ayrı ayrı denenir. En az ikisi beklenmedik sonuç verirse anlık ödülün yönü ters kabul edilir. Bu, üç referansın kendi görevlerinin hâlâ doğru olduğu varsayımıdır. Başka bir ölçüm kaynağına güvenmek ayrıca sınanır. Yalnız o anda seçilen soru için sonuca erişilebilir.
4. Yeni aday varsa eski ve önerilen sözcüğün farklı eylem öngördüğü bağlamlar sırayla denenir. En çok beş sonuç, üçüncü onayda yazma, üçüncü olumsuz sonuçta ret. Yazma doğrudan model çıktısıyla yapılmaz. Sonuçların farklı olay numaraları olması bağımsızlık garantilemez.
5. Gürültü her çağrıda %10 hata, genel terslik tüm anlık ödüllerde ters işaret, hedefte sapma ise yalnız bu olaydaki anlamları takas eden yanıltıcı sonuçtur. Hedefte sapma değişmemiş anıyı yanlış yeniliğe, değişmiş anıyı eski anlama yöneltir. Ortak sapma gecikmeli sonuca da ulaşır. Ayrı kaynak temiz olduğu zaman bu ölçümün maliyeti ayrıca sayılır.
6. Ana aday sekizli ağ, en çok dört seçilmiş soru, üç referans ve ayrı gecikmeli doğrulamadır. Gecikmeli yanıtın baştan da alınabildiği daha pahalı kol ayrı tutulur. Her yöntem aynı gizli durumda, aynı bağlam ve deneme sırasında aynı hata örneğini alır. Aynı cevaplara bir başvuru tablosuyla erişilen kontrol, tahminler birebir aynıysa sinir ağına özgü üstünlük çıkarılamayacağını gösterir.
7. Kör tohumlarda aynı işlemleri tekrarla. Sonradan eşik düzeltmesi yapılmaz. Yarım kalan anı yazımını kaydet, yeniden başlat, sonucun eşitliğini denetle. Olay numarası ve kayıt bütünlüğü denetimleri tanıma bilgisi sağlamaz.
