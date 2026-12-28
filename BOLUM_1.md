> **Tarihsel kayıt · Bölüm 1** · Bu sayfa T40 sonunda kaydedilen README metnini korur. [Güncel durum](README.md) · [Deney dizini](arsiv/README.md)

# Dibekgöz 0.1 · AVUL
**Deneyimden öğrenen, ihtiyacına göre karar veren küçük bir yapay zekâ**  
Mustafa Akbaş · 28 Aralık 2026 · Araştırma prototipi · CPU ve T4

**Araştırma sorusu.** Bir ajan, dili öğrenmeden önce bir olayı hatırlamayı, değişen bilgiyi güncellemeyi ve yalnız gereken sinir yollarını çalıştırmayı öğrenebilir mi? Üç boyutlu yerel bağlantılar bu işi hangi koşullarda kolaylaştırır?

## AVUL 5A · 40 tur tamamlandı

**Son kabul edilen sürüm T28.** T40, T39 yöntemini yeni örneklerle yeniden sınadı. 40 turun 14’ü kabul edildi, 26’sında önceki sürüm korundu. T00 başlangıç kurulumu bu sayılara dahil değil.

[**Her turda ne oldu?**](deneyler/5A/TURLAR.md) · [5A nasıl çalışıyor?](deneyler/5A/README.md) · [Final ve ret gerekçeleri](deneyler/5A/SONUC.md) · [CPU’da tekrarla](deneyler/5A/TEKRAR.md) · [Ölçümler](deneyler/5A/olcumler.json)

[![40 turun kararları. Onay işaretli 14 tur kabul edildi. Son kabul T28.](deneyler/5A/turlar.svg)](deneyler/5A/TURLAR.md)

Ajan iki kaynaktan birini seçiyor. Yalnızca seçtiği kaynaktan su gelip gelmediğini görüyor. Bir kaynak yer değiştirirse onu görüntüsünden tanımaya çalışıyor. İki ipucu birlikte işe yarıyorsa aralarında yeni bir bağlantı kurabiliyor.

| Dönüm noktası | Ne öğrendik? |
|---|---|
| [T01–T12](deneyler/5A/TURLAR.md#t01) · Güven | İki kaynağın işaretleri çeliştiğinde her biri için ayrı geçmiş tutmak T07’de 3,77 puan kazandırdı. |
| [T13–T20](deneyler/5A/TURLAR.md#t13) · Tanıma | T19, sık yer değiştiren kaynağı daha iyi izledi. Kaynak sabitken önceki sürüm daha başarılıydı. |
| [T21–T28](deneyler/5A/TURLAR.md#t21) · Yeni bağ | T26 yararlı ipucu çiftini buldu. T28 yeni bir çift daha öğrendi. Altı çift kullanan sabit yöntemle benzer başarıyı ortalama 2,39 çiftle elde etti. |
| [T29–T34](deneyler/5A/TURLAR.md#t29) · Değişim | Yeni ipucunu öğrenmede gelişme oldu. Eski beceriyi koruma veya güçlü rakibe yeterince yaklaşma koşulu en az bir sınamada kaçtı. |
| [T35–T40](deneyler/5A/TURLAR.md#t35) · Hatırlama | T37, sekiz denemenin sekizinde bir bağı tüm karar yollarından çıkarıp aynı ağırlıkla geri getirdi. Bu sırada eski görevde kayıp izin verilen sınırı aştı. |

### T28 gerçekten yeni bir şey öğreniyor mu?

T40’ta aynı T28’in iki kopyasını karşılaştırdık. İkisi de eski bağlantılarından hangisine güveneceğini seçebiliyordu. Yalnız birine yeni bağ kurma izni verdik. Aşağıdaki oranlar su kazanılan seçimlerin yüzdesidir.

| Ana sınama | Yeni bağ kapalı | Yeni bağ açık | Kazanç |
|---|---:|---:|---:|
| Güçlü yeni ilişki | %51,92 | **%62,54** | +10,62 puan |
| Zayıf yeni ilişki | %52,66 | %54,17 | +1,51 puan |
| Karma görev | %57,83 | %57,82 | −0,01 puan |

**Nerede takıldık?** T28’den sonraki adaylar karma görevde T28’i geçtiler. Bazıları eski görevde kaybetti, bazıları basit bir rakiple yarışabilecek kadar tutarlı sonuç veremedi. T40’ta geri çağırmayı deneyen adayın ilk 128 seçimdeki kaybı 4,98 puandı. Daha az bağlantı kullanmak da CPU süresini kısaltmadı.

**Devam edecek kişi için** [T28’i](deneyler/5A/TURLAR.md#t28) başlangıç alın. [T37’nin hafıza bulgusunu](deneyler/5A/TURLAR.md#t37) ve [T40’ın ayrı kontrollerini](deneyler/5A/SONUC.md#hafıza) birlikte okuyun. Açık soru, eski bilgi yeniden işe yaradığında onu daha erken kullanıp yanlış hatırlamayı ve ek hesap yükünü nasıl sınırlayacağımız.

5A iki seçenekli bir bilgisayar deneyidir. Hazır dil modeli kullanılmadı. Konuşma, gerçek dünyada hayatta kalma, üç boyutlu mimari üstünlüğü ve enerji kazancı gösterilmedi.

## Önceki çalışma · S04-D · CPU

**Bir ağ, aynı gözlemlerden iki bağlantıyı hangi sırayla kullanacağını öğrenebilir mi?** Sentetik dünyalarda bunu iki farklı yöntemle sınadık. Eğitimde iki hareketin yalnız son sonucunu değiştirdiğimizde ağın kullandığı sıra da tersine döndü. Ara durumu başka bir dünyadan aktardığımızda ilk bağlantının etkisini son cevaba kadar izledik.

[**S04-D deney raporu**](deneyler/S04_D/) · [Sabit pilot planı](deneyler/S04_D/PLAN.md) · [Ara durum deneyi](deneyler/S04_D/aktarim.py) · [279 parametreli ağ](deneyler/S04_D/birliktelik.py) · [Eşli sınav sonuçları](deneyler/S04_D/cesitlilik.json)

| Bulgu | Altı cevabın tümü doğru olan gruplar |
|---|---:|
| İlk ana aday, 3.858 parametre | %63,48 · planın 6/8 başlangıç şartını 5/8 ile kaçırdı |
| 2.952 parametreli doğrusal merkez, yeni nesneler ve bilinen hareketler | %100 · ayrı tekrarda da 4.096/4.096 |
| 279 parametre, tüm adlar yeni, 8 nesne, birleşen yollar | Bire bir eğitim %51,83 · birleşmeye izin veren eğitim %88,45 |
| Aynı küçük ağ, gözlemlerin dörtte biri silindiğinde | Gereken bağlar görünürken %88,74 · en az biri eksikken %6,43 |

**S04-D sonunda açık kalan soru** CPU’da gecikmeli hatırlama ve eksik bilginin fark edilmesiydi. S04-D’de gözlem akışı sınav sırasında okunabiliyor. Türkçe anlam kazanımı, kalıcı belleğe aktarım ve üç boyutlu yerleşim avantajı hâlâ açık. T4 eğitimi başlatılmadı.

## S03 REV2 · Türkçe sözlük ve ilişki takibi

**Amaç** — Bir sözcüğün tanımındaki kelimelerle aynı vektör havuzunu kullanan küçük bir ağın, sözlük kaldırıldığında neyi hatırlayabildiğini ve ilişkileri izleyip izleyemediğini ölçüyoruz.

[**S03 REV2 sonuçları**](deneyler/S03_REV2/README.md) · [Ağ](deneyler/S03_REV2/avul_s03/model.py) · [Tekrar kılavuzu](deneyler/S03_REV2/REPRODUCE.md) · [18 kolun ölçümleri](deneyler/S03_REV2/olcum.json)

| Deney | İlk yanıt veya tam grup | Yorum |
|---|---:|---|
| Eğitimde görülen tanımlar | %76,51 | 512 tanım, dört başlangıç |
| Bilinen başlığa yeni tanım | %1,08 | Basit havuzlama %2,93 |
| İki bağlantılı grup | 0/256 | Tam kapsamlı alt kümede de 0/76 |

S03, 27 bölgeli bir ağla Türkçe sözlük üzerinde eğitildi. 3B yerleşimin üstünlüğü gösterilemedi. Dört bağlantılı görevde bilinmeyen sözcük nedeniyle hiçbir soru puan alamıyordu. Bu görevden kapasite sonucu çıkarmıyoruz. Bu bulgu üzerine S04-D’de ilişki seçimini bağımsız bir sentetik görevde inceledik. İki sınavın puanları doğrudan karşılaştırılamaz.

## Önceki deneyler

[**006’yı Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/006/AVUL_006.ipynb) · [Deney planı ve 14 ölçüt](deneyler/006/README.md) · [Kod](deneyler/006/avul006.py) · [Yazılım testleri](deneyler/006/test_006.py)

**006 deney planı.** 006-D’de öğrenci kendi seçtiği 12 sorunun ardından bağlantıları değiştiriyor. Öneriyi dört yeni soruyla denetliyor. Eski cevabın yanlış olduğu yeni girdilerde beş hedefi de bulursa düzeltme başarılı sayılıyor. İlk denetimde reddedilen değişiklikler için ikinci bir deneme var. Aynı sayıda rastgele soru soran öğrenciyle karşılaştırarak seçimin ne kazandırdığını ölçüyoruz.

[**005 sonuçları**](deneyler/005/SONUC.md) · [Toplu ölçümler](deneyler/005/sonuc.json) · [Bağımsız denetim](deneyler/005/denetim.py) · [Ek deneyler](deneyler/005/ek_kontrol.py)

[005’i Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/005/AVUL_005.ipynb) · [Deney planı ve 14 pilot ölçütü](deneyler/005/README.md) · [005 kodu](deneyler/005/avul005.py) · [Yazılım testleri](deneyler/005/test_005.py)

**005 bulgusu.** Ağ, sekiz gürültülü örnekten 128 gizli sıranın 103’ünü bulup kabul etti. Üç adımda 30/32 olan başarı dört adımda 9/32’ye düştü. Kendi sorularıyla sekiz hatalı kabulü geri çekti. Eski kuralın yanlış cevap verdiği 249 ayırt edici soruda hiç tam isabet sağlayamadı. 005’te bağlantıları değiştirme yetkisi yoktu.

[**004 sonuçları**](deneyler/004/SONUC.md) · [Toplu ölçümler](deneyler/004/sonuc.json) · [Doğrulama kodu](deneyler/004/denetim.py) · [004 Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/004/AVUL_004.ipynb)

**004.** Öğrenci daha önce birlikte görmediği üç işlemi 4.608 sorunun 4.113’ünde eksiksiz uyguladı. Adları saklanan işlemleri dört gürültülü gösterimden tanırken 96 işaretten 92’sini doğru sırayla kabul etti. 96 ilgisiz işarette yanlış kabul gözlenmedi. 30 olası sırayı tarama yöntemi hazır verildi. 005’te hazır sıralar ana öğrenciden kaldırıldı.

**003.** Ortamdaki bağların %10’u değiştiğinde grup belleği ilk eksik ipucunda 17,53 F1 puanı kazandırdı. %25 değişimde kazanç 5,99 puana indi. %50 değişimde 1,82 puan kaybettirdi. Birlikte görülen bağları gruplamak yararlıydı. Basit adres listesi, çok boyutlu vektörle benzer başarıyı 4,57 kat daha küçük arşivle sağladı.

[**003 sonuçları**](deneyler/003/SONUC.md) · [Ölçümler](deneyler/003/sonuc.json) · [Sıra deneyi](deneyler/003/ek_olcumler.json) · [Tekrar kodu](deneyler/003/denetim.py) · [003 Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/003/AVUL_003.ipynb)

[**002 sonuçlarını oku**](deneyler/002/SONUC.md) · [Kimliksiz ölçümler](deneyler/002/sonuc.json) · [Bağımsız denetim](deneyler/002/denetim.py)

[**002’yi Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/002/AVUL_002.ipynb) · [002 deney planı](deneyler/002/README.md)

[001’i Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/001/AVUL_001.ipynb) · [001 raporu](deneyler/001/SONUC.md) · [Ölçümler](deneyler/001/sonuc.json) · [Kod](deneyler/001/secici.py) · [Akademik arka plan](belgeler/ARASTIRMA.md)

## Bir bakışta araştırma programı

| Aşama | Soru | Kanıt ve karar |
|---|---|---|
| [000 · İlk seçim](deneyler/000/SONUC.md) | İhtiyaç değişince aynı anıdan farklı yön seçilebilir mi? | 6.111 / 6.144 doğru. İz silinince %25. Tüm küpe göre süre %33,9 kısaldı. Düz model daha hızlıydı. |
| [001 A · Seçici hafıza](deneyler/001/SONUC.md) | Yeni görüntüye ne zaman güvenmeli? | Yanıltıcı görüntüde %91,31 koruma, gerçek taşınmada %89,84 güncelleme. Bellek eşiği geçti. 3B üstünlük eşiği geçmedi. |
| [001 B · Bağlantılar](deneyler/001/SONUC.md#yayilim) | Hangi ağ yerel yayılımı öngörüyor? | Bir kaynak ve bir adımda kısmen bozulmuş 3B dünyada küp, 2B dünyada düzlem önde. Burada öğrenme yok. |
| [002 A · Bağlantı gelişimi](deneyler/002/SONUC.md) | Ağ hangi bağlantıları koruyor? | 11 kol, 16 başlangıç. Tek bağ belleğinde budamasız kola göre %49,88 daha az etkin bağ kullanımı. Hız kazancı belirsiz. |
| [002 B · Grup belleği](deneyler/002/SONUC.md) | Tanıdık ortam ne kadar hızlı geri geliyor? | Dönüşün ilk beş turunda altı grup 0,837 F1, basit kural 0,652 F1. Tek tek adresleri geri açmak 0,595 F1 verdi. |
| [002 C · Çok boyutlu bellek](deneyler/002/SONUC.md) | Tek vektörde 16 ilişkinin tümü doğru okunuyor mu? | Ek denetimde 512 boyutta 316/512, 1.024 boyutta 508/512 hatasız paket. Doğrudan adres listesi daha az yer tutuyor. |
| [003 · Birleşik bellek](deneyler/003/SONUC.md) | Hangi bağlar birlikte hatırlanmalı? | %10 ve %25 değişim ortalamasında grupları karıştırmak 11,84 puan kaybettirdi. Küçülme sonrasında eski grubu koruma ölçütü geçmedi. |
| [004 A–C · Kalıcı bağlantılar](deneyler/004/SONUC.md) | Geçici örnekler silinince ne kalır? | Öğrenilen harita ve yönler 146 bayt tuttu. Seçici basit uyumu tutarlı geçemedi. Üç merkez doğrudan tablodan 12,67 F1 puanı geride kaldı. |
| [004 D · Yeni duruma aktarım](deneyler/004/SONUC.md) | Yeni diziler ve gizli işaretler çözülebilir mi? | Yeni ikili F1 0,9833 ve üçlü F1 0,9754. D’de 5/5, tüm deneyde 8/11 ölçüt geçti. |
| [005 A–B · Bellek ve ağ](deneyler/005/SONUC.md) | Ajan hangi kayıtları tutmalı, hangi bağları silmeli? | Yazma oranı %32,03. Ayrı ağda bağ × tur maliyeti %39,84 azaldı. İlk altı dönüş turunda 7,11 F1 puanı kaybedildi. |
| [005 C · Ortak kural](deneyler/005/SONUC.md) | Hareketlerin etkisi değişse de sıra taşınabilir mi? | Hedef dünyada 100/128 doğru kabul. Aynı sayıda örneği tek dünyadan almaya göre fark yeterli bulunmadı. |
| [005 D · Gizli sıra](deneyler/005/SONUC.md) | İşlem adları, uzunluk ve ara adımlar gizliyken yol bulunabilir mi? | 103/128 doğru yol ve 2.306/3.072 eksiksiz çıktı. Kendi soru seçiminin tutarlı üstünlüğü gösterilemedi. Doğrulamada genel sonuç 8/14. |
| [006 A–B · Yerel düzeltme](deneyler/006/README.md) | Neresi değişti ve eski beceri saklanabilir mi? | Hatanın yerini, sağlam bağları ve eski bağlamdaki isabeti ayrı sınayacak. |
| [006 C · Uzun yol](deneyler/006/README.md) | Sık karşılaşılan ikililer 4–6 adımlı yolları bulmayı kolaylaştırıyor mu? | Eşit aday sayısıyla öğrenilen çiftler, rastgele çiftler ve tek hareketler karşılaştırılacak. |
| [006 D · Seçerek öğrenme](deneyler/006/README.md) | Ağ kendi sorularıyla yanlışını düzeltebilir mi? | Önce ilk düzeltme ölçülecek. Geçici yanıltma, eski doğruyu bozma ve ikinci denemenin katkısı ayrıca izlenecek. |
| [S03 REV2 · Sözlük ve iki bağ](deneyler/S03_REV2/) | Aynı vektörlerle öğrenilen tanımlar yeni ilişkilere aktarılıyor mu? | Hatırlama %76,51. Yeni tanım %1,08. İki bağlantılı grupların hiçbiri çözülmedi. |
| [S04-D · İki bağlantının sırası](deneyler/S04_D/) | Aynı gözlemlerden farklı sıralar öğrenilebilir mi? | Evet, yapılandırılmış dünyalarda. Birleşen yollarla eğitilen 279 parametreli ağ 8 nesnede %88,45 tam grup elde etti. |
| [5A · Dil öncesi yapısal öğrenme](deneyler/5A/) | Kaynak güveni ve ihtiyaca göre hücre gelişimi öğrenilebilir mi? | 40 tur, 14 kabul, 26 ret. T28 yeni çift kurabiliyor. Tam geri çağırma T37’de gösterildi. T40 sonunda T28 korundu. |
| Uzun vadeli hedef | Anı ve davranış nasıl dile bağlanır? | Kalıcı öğrenme, geri alınabilir büyüme ve budama, ortak görevler, nesne ve eylemlere bağlı Türkçe sözcükler, karşılıklı konuşma. |

**Kapsam.** 000 ve 001’de ajan dört yönden birini seçti. 002’de ayrı bir ağ, tek bir kaynaktan hangi noktalara sinyal yayılacağını öğrendi. 003’te öğrenci, ipucunu gördükten sonra eksik ilişkileri tamamlıyor. 004’te ayrı bir yapay dünyada yeni konum eşlemeleri öğreniyor. 005’te sıra ve tekrarlar son gözlemden öğrenilmeye çalışılıyor. Bire bir dönüşüm ailesi, ardışık hesaplama düzeni ve adım üst sınırı önceden tanımlı. 000–006 hattı Transformer, Qwen, hazır ağırlık ve metin eğitimi kullanmaz. S03 sözlük çalışması ayrı bir aşamadır. 5A ise kamuya açık donmuş Dibekgoz çekirdeğini kullanır; hazır dil modeli veya metin eğitimi içermez. AVUL henüz konuşmaz. İhtiyaçlar ve bağlantı kuralları araştırmacı tarafından tanımlanır. 5A’da her tam tekrar başlangıçtan kurulur. Tekrar içinde her tur son kabul edilmiş durumdan ilerler.

## 005 · Gizli işlem sırası ve yanlış kabul

![005-D, yol uzunluğu ve soru seçiminden sonra değişen kararlar](belgeler/005_kesif.svg)

[Ek kontrollerde](deneyler/005/ek_kontrol.py) temel adresler kusursuz verildiğinde bile 24 yol kaçtı. Aynı ek sorulara gelen yanıtların gürültüsü 1.000 kez yeniden üretildiğinde kendi seçtiği sorularla 8,505, rastgele sorularla 8,698 yanlış kabul geri çekildi. Bu sonuçlar eski kuralı sorgulamanın ve onu gerçekten düzeltmenin ayrı ölçülmesi gerektiğini gösteriyor.

## 004 · Önceden öğrenilen hareketleri birleştirme

![Yeni ikili ve üçlü işlem dizileri ile gizli işaretlerde doğrulama](belgeler/004_aktarim.svg)

İşlemleri tek tek öğrenmek, onları daha önce görülmeyen bir sırada kullanmaya yardımcı oldu. Bir gösterimle ilgisiz işaretlerin 47/96’sı yanlış kabul edildi. Dört gösterimde bu sayı 0/96 oldu. [Ek kontrolde](deneyler/004/ek_kontrol.py) hiç deneyim kazanmayan rastgele eşlemeler yaklaşık 0,21 F1 verdi. 146 bayt yalnızca öğrenilmiş adreslerin ve iki yönün boyutudur. Bu sonuçlar [sentetik bir aktarım sınamasıyla](deneyler/004/SONUC.md) sınırlıdır.

## 003 · Değişim, düzeltme ve unutma

![Bağların değişme oranına göre ilk F1 ve ilk üç ipucunda yanlış geri çağırma](belgeler/003_donus.svg)

%10 değişimde geçersiz 512 eski bağdan 420’si ilk tahmine girdi. Üçüncü ipucunda bu sayı 22’ye indi. Ağ, yakın gözlemlerde destek bulmayan bağları araştırmacının belirlediği kuralla geri çekti.

Uzun süre tek örüntü görülünce kaynak başına ortalama grup sayısı 4,05’ten 1,05’e düştü. İlk ortama dönüşte F1 de 0,925’ten 0,670’e indi. [Ek sıra sınamasında](deneyler/003/SONUC.md) aynı dört örüntüden hangisinin en son tekrarlandığı, ilk grubun korunup korunmayacağını belirledi. 004’te geçici örnekleri silip öğrenilen ortak ilişkiyi yeni durumlara taşımayı sınadık.

## 002 · Değişen çevrede bellek

Her kaynak hücre önce tahmin yapar, sonra eksik ve gürültülü bir gözlem alır. Öğrenciye ortamın adı, değişme anı ve doğru bağlantı haritası verilmez. 64 hücre sabit kalır. Bağlantılar eklenir ve kaldırılır.

![Tek bağ belleği ve budamasız kontrolün karşılaştırması](belgeler/002_baglar.svg)

İlk ortama dönüşte altı grup saklayan ağın F1 puanı bir tur gözlemden sonra 0,077’den 0,994’e çıktı. Aynı akışın ek denetiminde, o anki gözlemde bulunmayan 228 bağlantı geri açıldı. 226’sı doğruydu. İlk ortam bu deneyde aynen geri geldi. 003’te değişim oranını da sınadık.

![Altı grup, basit kural, tek bağ ve pasif arşiv için dönüşün ilk beş turu](belgeler/002_donus.svg)

## 000 ve 001 · Mimari ve öğrenilen kısım

![27 hücre, 54 bağlantı, turkuaz algı girişleri ve turuncu merkez](belgeler/ag.svg)

Dört yönden sekizer sayı gelir. 3 × 3 × 3 küpte sabit ağırlıklı hücreler dört tur komşularıyla bilgi alışverişi yapar. Merkezdeki 32 sayılık izden her eylemin açlığa ve susuzluğa etkisini tahmin eden 264 katsayı öğrenilir. Denge merkezi bu iki etkiyi mevcut ihtiyaçlarla ağırlıklandırır. Küpsüz kontrol aynı 32 giriş sayısını doğrudan okur.

001’de her iki görüntü de işlenir. Altı ek katsayı, gürültülü bir işaretten hangi görüntüye güvenileceğini öğrenir. **Bellek seçimi öğrenilir. Hücrelerin hesaplanıp hesaplanmayacağını belirleyen kural sabittir.** Gövde dondurulduğu için eski görevin korunması kendiliğinden unutmayı önleme kanıtı sayılmaz.

![Su kararlarında öğrenilmiş seçim ve dört kontrol](belgeler/hafiza.svg)

## 001 · Üç boyutun katkısı

Aşağıdaki panel farklı bir deneydir. Her ağda 64 hücre, hücre başına altı komşu ve 192 bağlantı vardır. Soru, bir olayın hangi noktalara yayılacağını tahmin etmektir. F1, kaçırılan ve yanlış seçilen noktaları birlikte değerlendirir.

![Kısmen bozulan bir dünyada kendi komşuluğuna uygun ağın F1 puanı daha yüksek](belgeler/komsuluk.svg)

Sekiz kaynak ve iki adımda 3B ağırlıklı dünyada hedef noktaların %99,19’una ulaşıldı. Her yeri seçen basit kontrol bile 0,996 F1 aldı. Yoğun koşuldaki yüksek puan, geometrinin yararını göstermiyor. Elektrik tüketimi ölçülmedi.

## Araştırmayı devralacak kişi veya model için

**Güncel aşama · 5A** — [Tur defteri](deneyler/5A/TURLAR.md) her kararın gerekçesini, [final raporu](deneyler/5A/SONUC.md) T28 ile T40’ta sınanan adayın ayrı ölçümlerini verir. [CPU kılavuzu](deneyler/5A/TEKRAR.md) aynı deneyleri yeni bir klasörde üretir. 5A’da son kabul edilen sürüm T28’dir. Önceki S hattı için [S04-D](deneyler/S04_D/) içindeki ana ölçütü, sonradan eklenen kontrolleri ve [S03 REV2](deneyler/S03_REV2/) sözlük sonucunu okuyun. S serisi sözlük ve ilişki öğrenme hattıdır. Numaralı deneylerin puanları farklı görevlerden gelir.

**Önceki 006 planı** — 006-D’de ana karar `D_main.local.recovery` ölçümüdür. Önce ilk denetimden sonra düzeltilen ve doğruyken bozulan cevapları incele. Sonra `D_retry` ile `D_retry_random` kollarını karşılaştır. C’de temel haritalar verilir. A, B ve D’de geçmişten öğrenilir. 005 ile 006 farklı sınavlar kullandığından puanları doğrudan gelişim oranına çevirme.

1. Önce [005 sonuçlarını](deneyler/005/SONUC.md), [005 planını](deneyler/005/README.md), [kodu](deneyler/005/avul005.py) ve [testleri](deneyler/005/test_005.py) oku. D’nin ana sonucu sekiz gürültülü gösterimden sonraki ilk karardır. Dört ek sorunun etkisini ayrı tut. Her işaret için doğru yol, tam çıktı ve yanlış kabul farklı ölçümlerdir.
2. [003 bulgularını](deneyler/003/SONUC.md), [deney tasarımını](deneyler/003/README.md) ve [ek denetimi](deneyler/003/denetim.py) birlikte oku. 003’te grup ve vektör aynı kararda kullanıldı. Vektörün kendi katkısını ayırmak için kayıpsız kontroller gerekli.
3. [004 planını](deneyler/004/README.md), [sonuçları](deneyler/004/SONUC.md) ve [uygulamayı](deneyler/004/avul004.py) incele. Ana karşılaştırma hareket başına 24 blokta, yeni işaret sınaması dört gösterimdedir. Tarama ve doğrulama gruplarını ayrı tut.
4. İlk doğru yön seçimini, tüm hedefleri bulmayı ve ilgisiz bir işareti yanlış kabul etmeyi ayrı raporla. Yakın örnek, basit duyusal uyum ve doğrudan tablo kontrollerini koru. Arşiv boyutu toplam RAM tüketimini göstermez.
5. Her deneyi ayrı dizinde tut. Olumsuz sonuçları da kaydet. Özel arşivlerden yalnız kimliksiz ölçümleri yayımla. Üstteki tabloya son doğrulanmış kararı ve sıradaki soruyu yaz.

## Ders 000 · Başlangıç deneyi

[Colab 000](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/000/AVUL_000.ipynb) · [Rapor](deneyler/000/SONUC.md)

Ajan dört yöndeki nesneleri kısa bir an görür. Keşif sırasında rastgele bir yöne uzanır ve yalnızca o seçimin bedeninde yaptığı değişimi hisseder. Nesnelerin adlarını ya da doğru yönü kimse söylemez. Sınavda görüntü kapandıktan sonra önce açlık, sonra aynı görüntü iziyle susuzluk sinyali verilir.

**Kendin dene.** Defterde sahne numarasını 7, keşif sayısını 96 olarak seç. İlk çalıştırmada ajan açken güneye, susamışken batıya yöneldi. Belleği sil ve aynı sahneye yeniden bak. Ardından keşif sayısını 0'dan 768'e çıkar.

| Deneme sayısı | 0 | 24 | 96 | 288 | 768 |
|---|---:|---:|---:|---:|---:|
| Doğru yön | %25,00 | %57,49 | %87,52 | %97,98 | %99,46 |

26 Aralık 2026 · Ders 000 · 8 bağımsız başlangıç, 3.072 sınav sahnesi ve 6.144 eşleştirilmiş karar. Aynı sahnede **iki ihtiyacı da** doğru karşılayan sahne sayısı 3.039. Görüntü izi silinince doğruluk %25’e, ihtiyaçlar eşitlenince %49,89’a indi.

## Küpler bize ne kazandırdı?

Üç eksende 27 hücre, birbirine 54 komşuluk bağıyla bağlı. Dört girişten merkeze ulaşabilecek yolları hesaplamak yeterli. Devre dışı kalan hücrelerin matris çarpımlarını atlıyoruz. Seçimi bu aşamada kod yapıyor. Ajan yalnızca eylemlerin bedensel etkisini tahmin etmeyi öğreniyor.

| Aynı sınav | Doğru karar | Hücre güncellemesi / sahne | Süre / karar |
|---|---:|---:|---:|
| Tüm küp | %99,46 | 108,00 | 72,84 µs |
| Girdiye göre seçilen yollar | %99,46 | 39,52 | 48,16 µs |
| Önceden belirlenen yollar | %99,46 | 45,00 | 42,62 µs |
| Küpsüz doğrusal model | %100,00 | 0 | 6,52 µs |

**Kararımız.** Gereksiz hesapları atlamak işe yaradı. Ancak sabit yollar daha hızlıydı. En iyi sonuç bu basit dünyada küpsüz modelden geldi. Üç boyutun üstünlüğü açık bir araştırma sorusu. Süreler tek CPU ortamında ölçüldü. Elektrik tüketimi ölçülmedi. [Altı karşılaştırma, bellek bedeli ve sınırlar](deneyler/000/SONUC.md)

## Ders 000’ı bilgisayarda çalıştır

Python 3.10 veya üzeri ve NumPy yeterli. Aşağıdaki komutları deponun ana klasöründe çalıştır. Birinci komut yalnızca NumPy eksikse gerekir.

```bash
python3 -m pip install numpy
cd deneyler/000
python3 -m unittest -v
python3 avul.py --quick
python3 avul.py --out kendi_kosum.json
```

Son komut sekiz başlangıcı çalıştırır ve yeni dosyaya yazar. Mevcut bir dosyanın üzerine yazmaz. [Colab defteri](deneyler/000/AVUL_000.ipynb) çizim için Matplotlib de kullanır. Hesap anahtarı ve Drive bağlantısı gerekmez.

## Ortak çalışma kitabı · Bölüm 1 tamamlandı

[Dibekgöz](https://github.com/ceceli33/Dibekgoz), [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ve **AVUL** aynı çalışmanın üç parçası. Dibekgöz’de ihtiyaç ve davranışı, QHM’de bellek ve bağlantı seçimini, AVUL’da ise seçimin sonucundan öğrenmeyi araştırıyoruz. Deney kayıtları ve kabul edilen öğrenciler ayrı tutuluyor.

### QHM 101–110 · T40 ortamında ek CPU sınaması

Öğrenci iki kaynaktan birini seçer ve yalnızca seçtiği kaynaktan su gelip gelmediğini görür. T28’in geçici kopyalarına bağladığımız beş girişli nöron, son 80 seçimi 16’şar adımlık beş grupta değerlendirir. Bir ipucu yeterli ve tutarlı destek bulursa yardımcı iki kaynağın puanlarını yeniden hesaplar.

| Karma görev | T28 | T28 + QHM | Oylamasız yardımcı |
|---|---:|---:|---:|
| Yeni dünyalar A | %57,32 | %61,07 | %61,11 |
| Yeni dünyalar B | %58,48 | %62,18 | %62,15 |

Her iki kümede aynı sekiz öğrencinin tamamı T28’e göre ilerledi. Yardımcının C durum alanı 128 bayt, karma görevdeki ek CPU süresi yaklaşık %1,6 oldu. QHM 100’ün uyku ve yedek bellek mekanizmaları bu pilotta kullanılmadı.

**T40’ın kabul kararı değişmedi.** Oylamasız yardımcı da benzer kazanç sağladı. İki kaynağın da %80 olasılıkla su verdiği ortamda yardımcının puanlara müdahalesi %10 sınırını aştı. T28 son kabul edilen sürüm olarak kaldı. [Özgün T40 karşılaştırması](deneyler/5A/SONUC.md) ile buradaki ek sınama farklı dünya örnekleri kullanır.

[Çalışma kitabı · Bölüm 1](https://github.com/ceceli33/Qwen-H3-Memory-/blob/ee27e6b202656534ce92cb0937e4c4335ab0528e/BOLUM_1.md) · [01–110 sabit arşivi](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma) · [AVUL pilotunun ölçümleri](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md)
