# M16-C deneyinin yöntemi ve sınırları

M16-C deneyi, dört gruplu bir bellekte bağlantıları daha seyrek hesaplamanın doğruluk ve işlem süresi üzerindeki etkisini inceler. Araştırma sorusu, özellikle doğrusal B ailesinde G4 doğruluğuna ulaşırken 64 sorguluk bir paketi M14-C kadar kısa sürede işleyebilmekti. `KABUL.md` bu iki hedefi ve diğer kabul koşullarını tanımlar.

## Görev ve hücre

Her sorguda ağ, aynı işlevden sekiz gözlem $(s,x,y,z)$ ve yanıtı bilinmeyen bir $(s,x,y)$ üçlüsü alır. Koordinatlar 5’e, gözlenen sonuçlar 12’ye bölünür. Beşinci giriş bileşeni gözlem satırlarını sorgudan ayırır. Sorgu satırında son iki bileşen sıfırdır. Aile, işlev katsayıları, görev kimliği ve sorgunun doğru yanıtı ağ girdisinde yer almaz. Ağ her sorguya yeni bir iç durumla başlar. Son turdaki çıktıyı 12 ile çarpıp en yakın tam sayıya bir kez yuvarlarız. Tam yarıda çift sayıyı seçeriz.

`kod/cell16.py` içindeki 17.366 parametreli hücre, aynı ağırlıklarla 12 tur çalışır. Her satırın 40 bileşenli bir durumu vardır. Her turda sekiz gözlemden dört grup için dörder bileşenli iletiler üretilir. Bir grupta, $t$ turundaki okuma şu çarpımla gösterilebilir.

$$
Y_t = R_{r(t)} V_t,\qquad r(t)=1+6\lfloor(t-1)/6\rfloor,\qquad 1\le t\le 12.
$$

Burada $V_t$ güncel iletileri, $R_{r(t)}$ ise dokuz satırı sekiz gözleme bağlayan ağırlık matrisini gösterir. Hücre, 1. ve 7. turlarda koordinat izdüşümleriyle güncel iletilerden geçici bir bellek kurar. Bellekteki ortalama kare değerlerini kullanarak her grubun koordinat ölçeklerini öğrenilmiş katsayılarla ayarlar ve bağlantı matrisini yeniden hesaplar. Dört grubun okumalarını birleştirir ve bunlardan ürettiği güncellemeyi mevcut duruma ekler.

G4, her turda iki aşamalı okuma yapar ve son bellek matrisini sonraki tura taşır. M16-C her yenilemede ilk koordinat izdüşümünden başlar. Yenileme zamanları sabittir. Bu farkı incelemek için aynı başlangıç ağırlıklarından iki kontrol ayrıca eğitildi. `once16` ilk matrisi 12 tur korur. `always16` matrisi her tur M16-C yöntemiyle yeniden kurar.

## Veri bölünmesi ve eğitim

`kod/uret.py` üç koordinatın da −5 ile 5 arasında tam sayı olduğu 1.331 noktalı ızgarayı kullanır. Başlangıçtaki 480 işlev, her ailenin beşte biri geliştirmeye ayrılarak bölündü. Eğitimde A, B, C ve D ailelerinden sırasıyla 80, 176, 112 ve 16 işlev kaldı. Her pakete her aileden 16 örnek girdi. Her örnekte %25 olasılıkla bir gözlem değerine, mutlak değeri 3 ile 15 arasında olan işaretli bir tam sayı eklendi.

Yedi model, 111, 222 ve 333 tohumlarıyla iki ayrı bütçede değerlendirildi. İlkinde Adam ile 4.000 güncelleme yapıldı. Dört karşılaştırıcının önceki koşulardan gelen 12 ağırlık takımı, kod ve eğitim akışı özetleri eşleştikten sonra yeniden kullanıldı. İkinci deneyde tüm modeller sıfırdan eğitildi. Her modele dönüşümlü birer saniyelik dilimlerle 30 CPU saniyesi verildi. Bu bütçede modeller farklı sayıda güncelleme yaptı.

## Sınav ve belirsizlik

42 ağırlık takımı sabitlendikten sonra 16017239 tohumu ile A, B, C, D, U ve O ailelerinden 36’şar işlev seçildi. B ailesindeki $z=as+bx+cy+h$ işlevlerinde üç eğim katsayısı da sıfırdan farklıdır. En büyük mutlak eğim katsayısı 3, sabit terim ±4’tür. Her işlevde iki ayrık sekizli gözlem kümesi aynı 64 sorguyla sınandı. Sorgu ve gözlem noktaları ayrıdır. Her temiz sekizlide bankadaki diğer işlevler doğru işlevden en az üç yanıtta ayrılır. Bozuk koşulda bir gözleme ±10 eklendi. Çeldirici koşulunda aynı gözlemin değeri, aynı ailedeki diğer seçili işlevlerin o noktada ürettiği en yakın farklı değerle değiştirildi. Çeldirici yalnızca sabit adım deneyinde kullanıldı.

`sonuc/sayim.csv` sorgu doğruluğunu ve 64 yanıtın tamamının doğru olduğu görevleri ayrı verir. Her model ve koşul için 82.944 yanıt, 1.296 görev değerlendirmesine karşılık gelir. Doğruluk farkları M16-C eksi karşılaştırıcı olarak yüzde puanla hesaplandı. Aile içinde 20.000 eşli yeniden örneklemede her işlevin iki gözlem kümesi, tüm sorguları ve üç tohumu birlikte tutuldu. O ailesinde işlem sırasını değiştiren işlev çiftleri tek blok sayıldı. %95 yüzdelik aralıklar bu üç eğitim tohumuna koşulludur.

## Yorum sınırları

216 sınav işlevinin hiçbiri önceki 7.486 işlevle tam eşleşmedi. Ancak her işlevden orijindeki değeri çıkarıldığında 216’sı da önceki bankayla, 47’si eğitimle eşleşti. Eğitimle örtüşenlerin 15’i A, 32’si C ailesindedir. Yeni doğrusal yönleri inceleyen ek deneyde en büyük mutlak eğim katsayısı 3’ten 4’e çıktı. Bu 36 işlevde temiz doğruluk M16-C için %11,75, G4 için %15,82 oldu. Katsayı büyüklüğü de değiştiğinden yönün etkisi tek başına belirlenemez.

Hız ölçümünde tek çekirdek ve tek iş parçacığı kullanıldı. 12 ısınma turundan sonra aynı girdilerle 120 dönüşümlü ölçüm yapıldı. Süre, adres kurulumunu içeren ileri geçişi kapsar. 64 sorguda medyan M16-C için 7,4318 ms, M14-C için 7,4341 ms idi. Kullanılmayan etkinleştirme türevlerinin hesaplanmadığı ek kontrolde sıralama tersine döndü. Medyanlar sırasıyla 6,572 ve 5,586 ms oldu. Bu nedenle hız sonucu ölçülen uygulama ve donanımla sınırlıdır.

Sabit adımda temiz B doğruluğu M16-C için %13,59, G4 için %17,43 oldu. Aradaki fark −3,84 yüzde puandı. %95 güven aralığı −5,22 ile −2,47 puan arasındaydı. M16-C, 1.296 temiz görevin hiçbirinde 64 doğruya ulaşamadı. On iki koşulun dördünü geçti ve deney **VETO** ile sonuçlandı.
