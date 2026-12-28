# AVUL 5A · 40 turun karar defteri

[5A özeti](README.md) · [Final raporu](SONUC.md) · [Toplu ölçümler](olcumler.json) · [CPU tekrarı](TEKRAR.md)

**Nasıl okunur?** Tur numarası deneyi, “korunan” sütunu o turdan sonraki başlangıç modelini gösterir. T00 kurulumu sayılmaz. Her turdaki yüzdeler aynı koşuldaki kollar arasında karşılaştırılır. Ajanın su aldığı adımların oranı başarı ölçüsüdür. Farklar yuvarlama öncesi oranlardan hesaplanan yüzde puanlardır.

**8/8** sekiz farklı başlangıçta aynı bulgunun görüldüğünü anlatır. T26’dan itibaren eğik çizgiyle ayrılan iki puan sırasıyla ana ve ayrı sınamaya aittir. Bunlar aynı sekiz öğrencinin farklı örnekler üzerindeki sonuçlarıdır. Ek denetimler başka koşulları sınar.

## Hızlı dizin

Kalın tur numaraları kabul edilen sürümleri gösterir. Her numara o turun açıklamasına gider.

| Konu | Turlar | Korunan |
|---|---|---|
| Kurulum ve ilk işaret | [T00](#t00) · **[T01](#t01)** · **[T02](#t02)** · **[T03](#t03)** | T03 |
| Değişim ve keşif | [T04](#t04) · [T05](#t05) · **[T06](#t06)** · **[T07](#t07)** · **[T08](#t08)** · [T09](#t09) | T08 |
| Kalıcı işaretler | [T10](#t10) · **[T11](#t11)** · **[T12](#t12)** | T12 |
| Görüntü ve hareket | [T13](#t13) · **[T14](#t14)** · **[T15](#t15)** · **[T16](#t16)** · [T17](#t17) · [T18](#t18) · **[T19](#t19)** · [T20](#t20) | T19 |
| Güven ve yeni hücreler | [T21](#t21) · [T22](#t22) · [T23](#t23) · [T24](#t24) · [T25](#t25) | T19 |
| İpucu çiftleri | **[T26](#t26)** · [T27](#t27) · **[T28](#t28)** | T28 |
| Eski beceriyi koruma | [T29](#t29) · [T30](#t30) · [T31](#t31) · [T32](#t32) · [T33](#t33) · [T34](#t34) | T28 |
| Bağlantıyı uyutma ve geri çağırma | [T35](#t35) · [T36](#t36) · [T37](#t37) · [T38](#t38) · [T39](#t39) · [T40](#t40) | T28 |

T29–T40’ta güçlü rakibe karşı iki yol vardı. Aday ya 2 puan ve en az 7/8 üstünlük sağlayacak ya da üç şartı birlikte karşılayacaktı. İkinci yolda ortalama kayıp en fazla 0,5 puan, en az 7/8 öğrencide kayıp en fazla 1 puan ve bağlantı sayacı rakibin en fazla %70’i olmalıydı. Tura özgü diğer koşullar da geçerliydi. Bağlantı sayacının kapsamı yönteme göre değişir. Özellikle T29 ve T30’da ortak altı katsayı adayın sayacına eklenmezken yoğun rakibin tüm katsayıları sayıldı. Bu ölçü toplam ağ boyutunu veya işlem süresini vermez.

## Kurulum ve ilk işaret

### T00

**Kurulum** · İlk ağ bir kaynağı seçmeyi öğreniyor mu?

Dinamik ağ %65,33, sabit ağ %63,45, basit TITAN %77,69 aldı. Sekiz öğrencideki 64 birim toplam 19’a indi. Sabite göre +1,88 puan ve 6/8 üstünlük, +2 ve 7/8 hedefine yetmedi. Sağ ve sol yer değiştirince kararların yön yanlılığı ortaya çıktı.

[Plan](PLAN_T00.md) · [Kod](nursery.py) · [Dizine dön](#hızlı-dizin)

### T01

**Kabul · Korunan T01** · Sağ ile solu aynı kuralla okursak ne olur?

Yön yanlılığı azaltılınca su oranı %65,59’dan %75,24’e yükseldi. Aynı süre ek eğitim alan eski yöntem %70,82 aldı. Aday iki kıyasta da 7/8 öne geçti. Yapısı sabit eş kopya da %75,13 aldığı için kazancın ne kadarının büyümeden geldiği açık kaldı.

[Plan](T01/PLAN.md) · [Kod](t01.py) · [Dizine dön](#hızlı-dizin)

### T02

**Kabul · Korunan T02** · Yeni bir işareti okumayı öğrenebilir mi?

Su oranı %54,50’den %60,03’e çıktı. Sekiz öğrenci de gelişti. Seçilmeyen sonuçlar değiştirildiğinde 24.576 seçim aynı kaldı. Basit işaret okuyucusu %60,02 aldı. Gürültüyle eğitilen sekiz kopyanın beşinde gereksiz büyüme görüldü.

[Plan](T02/PLAN.md) · [Kod](t02.py) · [Dizine dön](#hızlı-dizin)

### T03

**Kabul · Korunan T03** · Aynı işi yapan hücreler birleştirilebilir mi?

Sekiz kopyadaki 23 duyu hücresi 9’a indi. Önceki ve sıkıştırılmış ağ %59,63 aldı. Hedef en az sekiz hücre azaltmaktı. Bir kopyadaki başarısız birleştirme geri alındı. Ayrı sınamada 24.576 kararın ikisi değişti.

[Plan](T03/PLAN.md) · [Kod](t03.py) · [Dizine dön](#hızlı-dizin)

## Değişim ve keşif

### T04

**Ret · Korunan T03** · İşaretin anlamı ters dönünce yeni hücre yeterli mi?

Sekiz kopyadan yalnız biri yararlı ortamda büyüdü. Aday %51,84, T03 %51,82 ve basit yön kuralı %55,72 aldı. Beklenen iki puanlık kazanç yoktu. Ajanın sık seçtiği taraftan daha çok örnek alması ilişkiyi olduğundan güçlü gösterebiliyordu.

[Plan](T04/PLAN.md) · [Kod](t04.py) · [Dizine dön](#hızlı-dizin)

### T05

**Ret · Korunan T03** · Önce eğitip sonra doğrulamak kararı düzeltir mi?

Yeni hücre 8/8 doğrulandı. Tahmin hatası azalırken iki seçenek arasındaki sıralama çoğu zaman korunuyordu. Su oranı +0,87 puan ve 5/8 ile sınırlı kaldı. Eski görevde 6,23 puan kaybedildi. Tohum çakışması giderildikten sonra üç gürültü kontrolünde de yeni hücre onayı 0/8 oldu.

[Plan](T05/PLAN.md) · [Kod](t05.py) · [Dizine dön](#hızlı-dizin)

### T06

**Kabul · Korunan T06** · İki kaynak birlikte değişirse ortak geçmiş işe yarar mı?

Su oranı %51,67’den %57,13’e çıktı. Kazanç +5,46 puan ve 8/8 oldu. Eski görevdeki 0,44 puanlık kayıp sınır içindeydi. Her öğrenci üç bağlantıyı da seçti. Sabit ve büyüyen kopyaların kayıtları birebir aynıydı. Kaynaklar birbirine ters işaret verdiğinde yarar kayboldu.

[Plan](T06/PLAN.md) · [Kod](t06.py) · [Dizine dön](#hızlı-dizin)

### T07

**Kabul · Korunan T07** · İki kaynak birbiriyle çelişirse ne yapmalı?

Kaynakların geçmişlerini ayrı izlemek, ters yönlü veya tek taraflı değişimde %54,08’den %57,86’ya çıkardı. Yuvarlanmamış fark +3,77 puan, üstünlük 8/8. Her zaman ayrı kayıt tutan basit yöntem %57,67 aldı. İki geçmişi öğrenerek karıştırmanın ek yararı küçük kaldı.

[Plan](T07/PLAN.md) · [Kod](t07.py) · [Dizine dön](#hızlı-dizin)

### T08

**Kabul · Korunan T08** · Farklı bir seçeneği ne zaman denemeli?

Her 16 seçimde bir deneme hakkının zamanını ayarlayan aday %57,69 aldı. T07 %57,03, rastgele zaman %57,11 aldı. İki kıyasta da 7/8 öndeydi. Zorunlu deneme yapmadan hep en iyi tahminini seçen kural %58,02’ye ulaştı.

[Plan](T08/PLAN.md) · [Kod](t08.py) · [Dizine dön](#hızlı-dizin)

### T09

**Ret · Korunan T08** · Kısa yanıltmayı uzun değişimden iki farklı hafıza süresi ayırır mı?

İlk 32 adımda oran %51,66’dan %51,22’ye indi. Aday 2/8 öne geçti. Hedef +1 puan ve 6/8 idi. İlk sekiz adım iki durumda da aynı kanıtı sunduğundan erken karar vermek zordu.

[Plan](T09/PLAN.md) · [Kod](t09.py) · [Dizine dön](#hızlı-dizin)

## Kalıcı işaretler

### T10

**Ret · Korunan T08** · Geçici geçmiş silinince kaynak işareti hatırlanıyor mu?

Her kaynağa özgü bir işaretle oran %56,04’ten %57,97’ye çıktı. Sekiz öğrenci de gelişti ama +1,929 puan, +2 eşiğini geçmedi. İki basit sıklık hesabı %58,40 aldı. Sekiz adımlık yanıltmada aday yaklaşık 6 puan kaybetti.

[Plan](T10/PLAN.md) · [Kod](t10.py) · [Dizine dön](#hızlı-dizin)

### T11

**Kabul · Korunan T11** · Kaynak başına tek bir katsayı yeterli mi?

Temiz sınamada %56,75’ten %59,32’ye çıkıldı. Fark +2,57 puan ve 8/8. Yanıltmalı bölümün toplamı iyileşse de bozuk sekiz adımın içinde 10,13 puan kaybedildi. Sekiz adresin tamamı kullanıldığından sabit ve büyüyen sürümlerin kayıtları aynıydı.

[Plan](T11/PLAN.md) · [Kod](t11.py) · [Dizine dön](#hızlı-dizin)

### T12

**Kabul · Korunan T12** · Eski yönü silmeden geçici düzeltme yapılabilir mi?

Uzun tersliğin son 16 adımında +12,77 puan ve 8/8, kısa yanıltmada +6,47 puan kazandı. Temizde 1,52, işaret normale dönünce 2,61 puan kayıp planın sınırları içindeydi. Basit çoğunluk kuralı uzun terslikte daha başarılıydı.

[Plan](T12/PLAN.md) · [Kod](t12.py) · [Dizine dön](#hızlı-dizin)

## Görüntü ve hareket

### T13

**Ret · Korunan T12** · Bozulmuş görüntüden kaynak tanınabilir mi?

Kaynağın 16 bitlik görüntüsünde %6 bozulma varken +2,54 puan ve 8/8 görüldü. Hedef +4 puandı. Görüntü bütünüyle rastgele olunca aday %50,99’da kaldı. Önceki sürüm kalan işaretlerle %58,08 aldı.

[Plan](T13/PLAN.md) · [Kod](t13.py) · [Dizine dön](#hızlı-dizin)

### T14

**Kabul · Korunan T14** · Yeni gözlemlerde faydası doğrulanan hücreler tutulabilir mi?

67 adaydan 58’i kaldı. %6 bozulmada +1,73 puan ve 8/8, anlamsız görüntüde yalnız 0,20 puan kayıp görüldü. Karıştırılmış kayıtlarda hiçbir hücre kalmadı. Tam hücre havuzu geri yüklenebildi. Sabit ve budamasız yöntemler az farkla öndeydi.

[Plan](T14/PLAN.md) · [Kod](t14.py) · [Dizine dön](#hızlı-dizin)

### T15

**Kabul · Korunan T15** · Benzer görünen ama ters davranan kaynağa daha az güvenmeli mi?

Yakın görünümlü ters örneklerde +18,25, karışık örneklerde +4,40 puan kazandı. Temiz kayıp 1,16 puanla sınır içindeydi. Ek kontrolde görüntü aynı ölçüde değişip doğru yön korunduğunda oran %59,50’den %49,44’e düştü. Ajan görüntü farkını terslik işareti gibi kullanabiliyordu.

[Plan](T15/PLAN.md) · [Kod](t15.py) · [Dizine dön](#hızlı-dizin)

### T16

**Kabul · Korunan T16** · Kaynağın yeri değişirse güveni nereye bağlamalı?

Hareketli tek ters durumda görüntüye bağlı geçmiş %57,50, sağ ve sola bağlı geçmiş %53,52 aldı. Fark +3,98 puan ve 8/8. Yakın ama doğru örnekte T15’e göre +8,89 puan kazandı. İki ters işarette 3,58 puan kayıp izin verilen 5 puanın içinde kaldı.

[Plan](T16/PLAN.md) · [Kod](t16.py) · [Denetim](T16/audit.py) · [Dizine dön](#hızlı-dizin)

### T17

**Ret · Korunan T16** · İkinci bir kaynak ailesi öğrenilebilir mi?

128 adaydan 9 birleşme ve eleme sonrasında 62 ek hücre kaldı. Kazanç +0,952 puan ve 5/8 oldu. Hedef +1 ve 7/8 idi. Ayrı bir kontroldeki 94 birleşmenin ikisi zıt yönleri birleştirdi. Bu kontrol ana dokuz birleşmeden ayrı yapıldı. İlk özetteki +0,96 değeri, ölçüm satırlarından iki ondalığa yuvarlandığında +0,95 oluyor. Karar değişmedi.

[Plan](T17/PLAN.md) · [Kod](t17.py) · [Dizine dön](#hızlı-dizin)

### T18

**Ret · Korunan T16** · Yeni eşleşmeye hemen güvenip sonra düzeltmek yeterli mi?

Sabit yönde +1,76 puan ve 8/8 kazanç vardı. İki işaret birden terslenince 3,92 puan kaybedildi. Sınır 3 puandı ve ilk öğrenci de geriledi.

[Plan](T18/PLAN.md) · [Kod](t18.py) · [Dizine dön](#hızlı-dizin)

### T19

**Kabul · Korunan T19** · Hareket eden yeni kaynakların geçmişleri ayrı tutulabilir mi?

Üç koşulun ortalaması %53,03’ten %55,99’a yükseldi. +2,96 puan ve 8/8. Sekiz öğrencide 128 öneriden 12 birleşme ve 54 eleme sonunda 62 yeni hücre kaldı. Sabit yapıya fark +0,39 puandı. Aynı yeni hücrelerle basit yerel okuma %56,51 aldı. Rastgele sonuç kontrolünde bir gereksiz hücre kaldı.

[Plan](T19/PLAN.md) · [Kod](t19.py) · [Denetim](T19/audit.py) · [Dizine dön](#hızlı-dizin)

### T20

**Ret · Korunan T19** · Diğer kaynakların bilgisini de hesaba katmak işe yarar mı?

T19 %56,38, aday %56,59 aldı. +0,21 puan ve 4/8, gereken +1 ve 7/8’e yetmedi. İlk öğrenci de geriledi. Ek hız sınavında T19, iki adımda bir harekette T16’yı 3,61 puan geçti. Hareketsiz durumda 1,01 puan gerideydi.

[Plan](T20/PLAN.md) · [Kod](t20.py) · [Denetim](T20/audit.py) · [Dizine dön](#hızlı-dizin)

## Güven ve yeni hücreler

### T21

**Ret · Korunan T19** · İlk birkaç sonuca ne kadar güvenmeli?

Aday yerel ve ortak geçmişin ağırlığını öğrendi. Üç yeni durumda %56,972, T19 %56,340 ve yerel Bayes yöntemi %56,893 aldı. Aday T19’u 8/8 geçti ama +0,632 puan ve ilk sekiz adımda +0,206 puan hedeflenen +2’nin altında kaldı. Ayrı sınamada aynı üç koşulda aday %57,624, T19 %57,233 aldı.

[Plan](T21/PLAN.md) · [Kod](t21.py) · [Denetim](T21/audit.py) · [Dizine dön](#hızlı-dizin)

### T22

**Ret · Korunan T19** · Eski bilgi ne hızla unutulmalı?

Hızlı ve yavaş unutmayı karıştıran aday %55,688, T19 %55,377, tek hız kullanan yöntem %55,530 aldı. Kesintisiz akışta T19’a +2,31 puan kazandırdı. Dört koşulda +0,311 puan ve 6/8 yetersizdi. İlk denemedeki sayısal taşma giderildi ve sonuç okunmadan yeni sınama tohumları belirlendi.

[Plan](T22/PLAN.md) · [Kod](t22.py) · [Denetim](T22/audit.py) · [Dizine dön](#hızlı-dizin)

### T23

**Ret · Korunan T19** · Gerçek değişim fark edilince geçici bir tahmin açılmalı mı?

Değişen üç durumda aday %55,553, T19 %54,452, yakın geçmişi öne çıkaran basit yöntem %55,783 aldı. İlk sekiz adımda +2,487 puana karşılık sabit düzende 1,497 ve kısa yanıltmada 0,586 puan kaybedildi. Her iki kayıp da 0,5 puan sınırını aştı.

[Plan](T23/PLAN.md) · [Kod](t23.py) · [Denetim](T23/audit.py) · [Dizine dön](#hızlı-dizin)

### T24

**Ret · Korunan T19** · Hangi anda keşif yapılmalı?

Her yönteme 1.536 adımda 96 deneme hakkı verildi. Aday %55,587, aynı okumayla eski takvim %55,575, belirsiz seçeneğe pay veren UCB %55,679 aldı. Zamanlamanın katkısı +0,012 puan ve 4/8. Ayrı sınamada aday %55,776 ile UCB’nin %55,617 sonucunu geçti. Ana ölçüt sağlanmadı.

[Plan](T24/PLAN.md) · [Kod](t24.py) · [Denetim](T24/audit.py) · [Dizine dön](#hızlı-dizin)

### T25

**Ret · Korunan T19** · Yeni nöron eklemek seçimi iyileştiriyor mu?

Üç ek işaret tanıtıldı. Sekiz öğrencide toplam 26 yeni sinir birimi giriş ve çıkış ağırlıklarını öğrendi. Aday %62,419, T19 %55,196, yeni birimler çıkarılınca %55,536 aldı. Baştan aynı sayıda birimle kurulan rakip %62,691 ile 8/8 öne geçti. Yeni birimlerin katkısı var. Onları sonradan eklemenin avantajı gösterilemedi.

[Plan](T25/PLAN.md) · [Kod](t25.py) · [Denetim](T25/audit.py) · [Dizine dön](#hızlı-dizin)

## İpucu çiftleri

### T26

**Kabul · Korunan T26** · Hangi iki işaret birlikte işe yarıyor?

Altı olası çift arasından yararlı olanı 8/8 buldu. Aday %62,924 / %62,271, önceki sürüm %55,127 / %55,444 aldı. Öğrenilen çifti çıkarmak 7,828 / 7,065 puan kaybettirdi. Tam polinoma +0,150 / +0,027 puanla yakındı ve yeni bölümde 13 yerine 7 katsayı kullandı. Bu ikinci kabul koşulunu sağladı. Ayrı budama kontrolünde hata sınırı 5/8’de korundu. İpuçlarının yerleri kayınca başarı %63,37’den %50,89’a düştü.

[Plan](T26/PLAN.md) · [Kod](t26.py) · [Ek plan](T26/red_plan.md) · [Denetim](T26/red26.py) · [Dizine dön](#hızlı-dizin)

### T27

**Ret · Korunan T26** · İpucu değişince yeni kural ekleyip eskisine dönebilir mi?

T26’ya göre +2,069 / +2,081 puan kazandı. Altı çifti hazır tutan sabit rakibin 1,642 / 1,782 puan gerisinde kaldı. Rastgele sonuçlarla eğitimde 5/8 başlangıçta toplam altı gereksiz kalıcı bağ eklendi. İzin verilen en fazla bir başlangıçtı.

[Plan](T27/PLAN.md) · [Kod](t27.py) · [Ek plan](T27/red_plan.md) · [Denetim](T27/red27.py) · [Dizine dön](#hızlı-dizin)

### T28

**Kabul · Korunan T28** · Az sayıda yeni bağla değişime ayak uydurabilir mi?

Ortak altı katsayıyı korudu. Her öğrenci T26’dan gelen çifte bir kalıcı çift ekledi. Aday %61,670 / %61,420, T26 %57,758 / %57,849 aldı. İki sınamada da 8/8 öne geçti. En güçlü sabit rakip %61,462 / %61,230 aldı. Rakibin altı çiftine karşı etkin ve geçici çift ortalaması 2,391 / 2,377 oldu. Böylece daha az bağlantıyla yakın başarı koşulu geçti. 24 kontrol akışında gereksiz kalıcı bağlantı görülmedi. Rastgele ödülde geçici çift ortalama 339/2.048 adımda kullanıldı.

**Yöntem notu.** Ters işaretli ikincil sınama planda 1.024, uygulamada 2.048 adımdı. Ana değişim sınaması ikisinde de 2.048 adımdı. T27 eski ilişkiye dönüşü sonuçtan sonra, T28 karar öncesinde ölçtü. T28’in 8/8 eski ilişkiye dönüş ölçümü ilk 64 adımı dışarıda bırakır.

[Plan](T28/PLAN.md) · [Kod](t28.py) · [Ek plan](T28/red_plan.md) · [Denetim](T28/red28.py) · [Dizine dön](#hızlı-dizin)

## Eski beceriyi koruma

### T29

**Ret · Korunan T28** · Tek bir ipucu yeterliyse bunu anlayabilir mi?

Tek işaretli sınamada T28’e göre +11,194 / +10,510 puan kazandı. Karma sınamada +3,284 / +3,918 puan kazandı. Ana sınamada en güçlü rakibin en fazla bir puan gerisinde kalan veya onu geçen öğrenci sayısı 6/8 oldu. En az 7/8 gerekiyordu.

[Plan](T29/PLAN.md) · [Kod](t29.py) · [Ek plan](T29/red_plan.md) · [Denetim](T29/red29.py) · [Dizine dön](#hızlı-dizin)

### T30

**Ret · Korunan T28** · Yeni tahmine yarım pay vermek eski kuralı koruyor mu?

Karma görevde T28’e göre +4,022 / +3,900 puan kazandı. İki sınamada güçlü rakibe yakınlık koşulunu geçti. Eski görevde ayrı sınamada %60,596 aldı. T28’in %61,755 sonucuna göre 1,160 puan kaybetti. Tek resmî ret nedeni bir puanlık kayıp sınırının aşılmasıydı. Ek denetimde tek ipucunun yeterli olduğu durumda 6/8 gereksiz bağ görüldü.

[Plan](T30/PLAN.md) · [Kod](t30.py) · [Plan eki](T30/PLAN_EK.md) · [Ek plan](T30/RED_BAGIMSIZ_PLAN.md) · [Denetim](T30/red30_independent.py) · [Dizine dön](#hızlı-dizin)

### T31

**Ret · Korunan T28** · Tek ipucuyla ipucu çiftini ayıran bir seçim yöntemi yeterli mi?

Karma görevde T28’e +3,430 / +3,113 puan kazandırdı. Güçlü rakibe ortalama fark yalnız −0,403 / −0,488 puan oldu. Yine de bir puanlık yakınlık koşulunu 6/8 ve 5/8 öğrenci sağladı. Ana sınamada kullanılan bağlantı sayısı da yeterince azalmadı.

[Plan](T31/PLAN.md) · [Kod](t31.py) · [Ek plan](T31/RED_BAGIMSIZ_PLAN.md) · [Denetim](T31/red31_independent.py) · [Dizine dön](#hızlı-dizin)

### T32

**Ret · Korunan T28** · Bulunduğu koşulu kendi seçimlerinden öğrenebilir mi?

Koşulu okuyan sürüm, bu bilgiyi kullanmayan eşine karşı ilgili görevde +6,165 / +6,506 puan kazandı. Karma görevde güçlü rakibe iki sınamada da yalnız 5/8 öğrenci yeterince yaklaştı. Ek sınamada işaretin anlamı hızla değişince 3/8 gereksiz bağ görüldü.

[Plan](T32/PLAN.md) · [Kod](t32.py) · [Plan eki](T32/PLAN_EK_DEV.md) · [Ek plan](T32/RED_BAGIMSIZ_PLAN.md) · [Denetim](T32/red32_independent.py) · [Dizine dön](#hızlı-dizin)

### T33

**Ret · Korunan T28** · İşaretin anlamı mı değişti, yeni bir ilişki mi doğdu?

Güçlü ek ilişkiyi 8/8 buldu. 40 ilgisiz akışta gereksiz kalıcı bağ gözlenmedi. Karma görevde T28’e +4,071 / +4,150 puan kazandırdı. Ana sınamanın tüm koşulları geçti. Ayrı sınamada güçlü rakibe yakınlık 6/8’de kaldı. Zayıf bağı bulamama sonucu 0/8, ayrı bir ek kontrolden geldi.

[Plan](T33/PLAN.md) · [Kod](t33.py) · [Ek plan](T33/RED_BAGIMSIZ_PLAN.md) · [Denetim](T33/red33_independent.py) · [Dizine dön](#hızlı-dizin)

### T34

**Ret · Korunan T28** · Zayıf bir ilişki için daha uzun kanıt toplamak işe yarar mı?

İlk 96 gözlemle sınırlı yöntem zayıf bağı 0/8, 192 ve gerekirse 384 gözleme kadar bekleyen yöntem 7/8 buldu. Ana sınamada eski bağlam 1,282 puan geriledi. Karma görevde güçlü rakibe fark −1,666 / −0,812 puandı. Her ikisi de yarım puan sınırını aştı.

[Plan](T34/PLAN.md) · [Kod](t34.py) · [Ek plan](T34/RED_BAGIMSIZ_PLAN.md) · [Denetim](T34/red34_independent.py) · [Dizine dön](#hızlı-dizin)

## Bağlantıyı uyutma ve geri çağırma

### T35

**Ret · Korunan T28** · Kullanılmayan bir yolu kaldırıp gerektiğinde geri açabilir mi?

Sekiz başlangıcın üçünde yol kapandı. Ana deneyde geri dönüş 0/8 oldu. Her biri için en az 4/8 gerekiyordu. Aynı ilişki başka bir yoldan hâlâ karara karışabiliyordu. Ayrı kısa kontrolde tam dönüş 1/8 oldu. İki karma sınamada güçlü rakip koşulu da kaçtı.

[Plan](T35/PLAN.md) · [Kod](t35.py) · [Plan eki](T35/PLAN_EK.md) · [Ek plan](T35/AUDIT_PLAN.md) · [Denetim](T35/AUDIT_run.py) · [Hesap](T35/AUDIT_summary.py) · [Denetim eki](T35/AUDIT_PLAN_EK.md) · [Dizine dön](#hızlı-dizin)

### T36

**Ret · Korunan T28** · Aynı ilişkiyi tek grupta toplamak yeterli mi?

Yinelenen yollar kaldırıldı. Ana deneyin 8.192 adımında uyuma ve uyanma 0/8 kaldı. Ayrı ikili kontrolde 2/8 tam dönüş vardı. Ana ölçümde eski seçime dönüş 4/8, ayrı ölçümde eski bağlam kaybı 1,538 puandı. İki karma sınamada da güçlü rakip koşulu geçilmedi.

[Plan](T36/PLAN.md) · [Kod](t36.py) · [Plan eki](T36/PLAN_EK.md) · [Ek plan](T36/AUDIT_PLAN.md) · [Denetim](T36/AUDIT_run.py) · [Hesap](T36/AUDIT_summary.py) · [Denetim eki](T36/AUDIT_PLAN_EK.md) · [Dizine dön](#hızlı-dizin)

### T37

**Ret · Korunan T28** · Bağın yokluğunun etkisini ölçerek onu güvenle uyutabilir mi?

İlişkinin katkısı çıkarıldığında tahminin ne kadar bozulacağı ölçüldü. Yeterli kanıtla bütün grup kapatıldı. Aynı kimlik, yol ve ağırlıkla geri dönüş 8/8 oldu. Dönüş ortancası 168 adım. Eski bağlam kaybı 1,086 / 1,782 puandı. Güçlü rakibe fark −1,367 / −1,917 puan oldu. İki ölçüt de iki sınamada kaçtı. Kararda yeni ilişki işlemleri %16,32 azalırken süreç CPU süresi %40,4 arttı.

[Plan](T37/PLAN.md) · [Kod](t37.py) · [Plan eki](T37/PLAN_EK.md) · [Ek plan](T37/AUDIT_PLAN.md) · [Denetim](T37/AUDIT_run.py) · [Hesap](T37/AUDIT_summary.py) · [Dizine dön](#hızlı-dizin)

### T38

**Ret · Korunan T28** · Kalıcı dönüşten önce geçici erişim vermek yararlı mı?

Bağ 8/8 uyudu. Bir öğrencide dönüşten hemen önce geçici erişim açıktı. Bu yüzden tam döngü 7/8 oldu. Ayrı uzun tek ilişki sınamasında ilk erişim ortancası T37’de 68,5 adımdan T38’de 23,5 adıma indi. İki sınamada da eski bağlam, karma görevde güçlü rakip ve güçlü yeni ilişkide yoğun model koşulları geçilmedi.

[Plan](T38/PLAN.md) · [Kod](t38.py) · [Plan eki](T38/PLAN_EK.md) · [Ek plan](T38/AUDIT_PLAN.md) · [Denetim](T38/AUDIT_run.py) · [Hesap](T38/AUDIT_summary.py) · [Dizine dön](#hızlı-dizin)

### T39

**Ret · Korunan T28** · Aynı bağı yerel ve ortak tahminde tek kimlikle kullanabilir mi?

Güçlü ve zayıf ilişki ayrı eğitimlerde 8/8 bulundu. 40 ilgisiz akışta yanlış kalıcı ekleme görülmedi. Tam dönüş 7/8. Ayrı resmî sınama geçti. Ana sınamada bağlantı sayısı sınır içinde kaldı ama rakibe ortalama fark −0,800 puan, yakınlık 4/8 oldu. Ek uzun denetimde tek ilişkide 3/8 ve ikilide 7/8 tam dönüş görüldü. İkilide ödül kaybı da 1,239 puandı.

[Plan](T39/PLAN.md) · [Kod](t39.py) · [Plan eki](T39/PLAN_EK.md) · [Ek plan](T39/AUDIT_PLAN.md) · [Denetim](T39/AUDIT_run.py) · [Hesap](T39/AUDIT_summary.py) · [Dizine dön](#hızlı-dizin)

### T40

**Ret · Korunan T28** · Ayarları sabit tutup yeni örneklerle sınayınca sonuç korunuyor mu?

T28’den başlayıp T39 yöntemini yeniden eğittik. Karma görevde T28’e +3,619 / +3,491 puan kazandırdı. Ana sınamada eski bağlamdaki 1,465 puan kayıp sınırı aştı. Ayrı sınamada güçlü rakibe fark −0,897 puan, yakınlık 4/8 kaldı. Tam geri dönüş 7/8. Bu son tekrar tek başına önceki reddi geri çeviremiyordu. Sayısal koşullar da geçilmedi.

[Plan](T40/PLAN.md) · [Kod](t40.py) · [Ek plan](T40/AUDIT_PLAN.md) · [Denetim](T40/AUDIT_run.py) · [Hesap](T40/AUDIT_summary.py) · [T28 doğrudan sınama](SONUC.md#t28) · [Ek tablolar](T40/AUDIT_TABLOLAR.md) · [Dizine dön](#hızlı-dizin)
