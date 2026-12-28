# AVUL × QHM • Ağ bir anıya ne zaman güveneceğini öğrenebiliyor mu?

[On aşamanın dizini](../../../arsiv/0001-0100/0061-0070.md) · [Tekrar](../TEKRAR.md) · [Ana sayfa](../../../README.md)


**T61–T70 araştırma sonucu • 28 Aralık 2026 • CPU**

**Kısmen.** Ağ, anının tahmini işe yaradığında karar üzerindeki ağırlığını artırdı, işaret kaybolduğunda azalttı. Kural hiç dönmediğinde sabit güvene göre gereksiz tercih değişiklikleri %71,5 azaldı. Gerçek dönüşte ilk 128 seçimin su oranı T60'tan 0,88 puan yüksek, sabit güvenli yöntemden 0,63 puan düşüktü. T70 önceden belirlenen 34 koşulun 28'ini karşıladı. Kabul edilen öğrenci T28 olarak kaldı.

## Öğrenci ne yapıyor?

Örneğin iki kaynaktan birini seçecek. Önceki bir ilişkiye ait kayıt uyuyor. Seçilen kaynakların yakın sonuçları eski ilişkiyi yeniden desteklerse kayda 48 adım boyunca geçici öneri hakkı veriliyor. O sırada ağ iki tahmini de sonuç açıklanmadan önce yapıyor. Birinde normal karar yolunu, diğerinde eski bağlantıyı ve ondan öğrenmiş küçük katmanı kullanıyor. Yalnız seçtiği kaynağın su verip vermediğini öğreniyor.

Her sonuçtan sonra iki tahminin karesel hatalarını karşılaştırıyor. Eski tahmin daha iyi çıktığında sonraki karardaki ağırlığı artabiliyor. Yeterince kötüleştiğinde öneriyi izlemeye devam ediyor fakat seçime katmıyor. Ağ her yön için kısa bir güven geçmişi de tutuyor. Yeni bir ters ilişki, doğrulanıp saklanana kadar bu ayrıcalığa sahip değil.

İlk uyarı, 48 adım, başlangıç güveni, susturma eşiği ve kesin kabul kuralları araştırmacı tarafından belirlendi. Öğrenilen kısım her belirli öneriye verilecek ağırlıktır. Ağın kendi mimarisini veya eşiklerini keşfettiği sonucu çıkarılamaz.

## T69 doğrulaması

A ve B, aynı sekiz öğrencinin iki yeni rastgele akışıdır. Her satır 16 eşli akışa dayanır. Her yöntem aynı seçenekleri ve simülasyon koşullarını gördü. Seçimler farklılaştığında aldıkları geri bildirim de farklılaşabildi.

| Ölçüm | T60 | Sabit %75 güven | Öğrenilen güven |
|---|---:|---:|---:|
| Dönüşte ilk 128 seçimde su | %59,52 | %61,04 | %60,40 |
| Aynı yolun ilk 128 içinde kalıcı dönüşü | 16/16 | 15/16 | 16/16 |
| Dönüşün 3.072 seçiminde su | %63,51 | %63,60 | %63,59 |
| Kural hiç dönmediğinde kesin açılan akış | 2/16 | 1/16 | 1/16 |
| Kural yokken geçici önerinin ilk tercihi değiştirdiği karar | Geçici oy yok | 759 | 216 |
| 32 adımlık sahte dönüşten sonraki 128 adımda tercih değişimi | Geçici oy yok | 120 | 47 |
| 32 adımlık ters işaretten sonraki 128 adımda tercih değişimi | Geçici oy yok | 29 | 12 |

Kuralın yokluğunda 16 × 5.120 = 81.920 karar izlendi. Geçici öneri yüzünden keşif öncesi ilk tercihin değişmesi %0,927'den %0,264'e indi. Bu sayılar yanlış eylem veya kaybedilen su sayısı değildir. Yeni yöntem ve sabit yöntem farklı karar geçmişleri yaşadı. Kesin açılma her ikisinde de 1/16 olduğu için bunun azalmasını öğrenilen güvene bağlayamıyoruz. Geçici oyu tamamen susturup sıkı ters yön eşiğini tutan kontrol de 1/16 verdi.

Öğrenilen sürümün uyguladığı ortalama ağırlık, dönüşün ilk 128 kararındaki 664 değerlendirmede %77,45 ve kuralın bulunmadığı 3.312 değerlendirmede %22,59 oldu. Sıfıra indirilen öneriler dahil, bu ortalamalar yalnız değerlendirme başlatılan anlara aittir. İki dönemde seçilen örneklerin farklı olabileceği unutulmamalı.

**En önemli sınır.** Ana aday eski bağlantıyı 16 akışın hepsinde doğru geri getirdi. T60 da aynı akışlarda 16/16 yaptı. Gelişme, geri getirmeden önceki bazı kararlarda görüldü. İlk 128 seçimde öğrenci başına iki akış ortalamasıyla yeni aday T60'ı 4 öğrencide geçti, 3'ünde eşitlendi ve 1'inde geride kaldı. Sabit güvene karşı 2 öğrencide önde, 6 öğrencide gerideydi. Sürekli açık yol %63,23 ve önceki S10 birleşimi %61,18 aldı.

## Ek kontrol • Rastlantısal ödülün etkisi

T70 kararı kapandıktan sonra 32 akışın üç kolu yeniden çalıştırıldı. Su ve tahmin hataları kayıtlarla eşleşti. Model çalışmasını bitirdikten sonra, yalnız seçmiş olduğu kaynakların simülatördeki su olasılığını hesapladık. Bu olasılıklar öğrenmeye verilmedi. Aynı öğrencileri ve akışları kullanan ek analiz yeni bir doğrulama grubu oluşturmaz.

| Ortam denklemine göre beklenen su | T60 | Sabit | Öğrenilen |
|---|---:|---:|---:|
| Gerçek dönüş, ilk 128 | %59,88 | %62,18 | %61,81 |
| İlişkinin olmadığı 5.120 adım | %57,37 | %57,30 | %57,36 |

Gerçek dönüşte beklenen su bakımından yeni aday T60'ın sekiz öğrencide de önünde, sabit güvenin altısında gerisindeydi. Aynı seçilmiş kaynakta öneri ağırlığını değiştirerek hesaplanan Brier hatası da benzer bir ayrım gösterdi. Küçük değer daha iyi tahmin anlamına gelir.

| Aynı seçimler üzerinde hata | Geçici oy olmadan | Sabit | Öğrenilen |
|---|---:|---:|---:|
| Gerçek dönüş sırasında | 0,22022 | 0,18904 | 0,19441 |
| Kural yokken | 0,22638 | 0,24203 | 0,23107 |

Kural yokken öğrenilen ağırlık sabit ağırlığın verdiği zararı azalttı. Susmak bu konumlarda en düşük tahmin hatasını verdi. Gerçek dönüşte ise hızlı ve sabit destek daha başarılıydı. Bu karşılaştırma yalnız öğrenilen sürümün değerlendirme başlattığı seçilmiş eylemler için geçerlidir.

## On aşamanın özeti

| Aşama | Sonuç |
|---|---|
| T61 | T60 özeti, özgün girdiler ve iki kısa yanıltma ortamı doğrulandı. İki kısa işaret bittikten sonra ortam, hiç dönmeyen kuralla birebir eşleşiyor. |
| T62 | Tek öğrencide 8.192 tek bitlik seçim, yedi ara yükleme, ayna ve 5.120 ortak adım geçti. Yeni etkiler kapatılınca T60'ın karar ve sonuçları aynen üretildi. |
| T63 | Gerçek dönüşte ilk 128 su oranı T60 %57,52, öğrenilen %58,40, sabit %59,08. |
| T64 | Kural dönmeyince ilk tercih değişiklikleri sabit 366, öğrenilen 94. İkisinde de kesin açılan öğrenci yok. |
| T65 | 32 adımlık sahte dönüş sonrası ilk 128'de tercih değişikliği sabit 48, öğrenilen 23. |
| T66 | Ters kuralda öğrenilen %64,445, T60 %64,437. Yarı güçteki gerçek dönüşte öğrenilen %58,68, sabit %58,81. |
| T67 | Önceki ilişkilerde T28'e göre +0,02, sabit görevde −0,16 puan. Denenen görevler bütün eski becerileri temsil etmiyor. |
| T68 | İlk ilişki, boşluk, ters ilişki, boşluk, ilk ilişki dizisinde dört kol da 8/8 kalıcı dönüş yaptı. Önceki güven izini silmek belirgin kayıp yaratmadı. |
| T69 | Ters kuralda yeni aday %63,64, T60 %63,61. Karma görevde iki yöntem %62,01 ile aynı. Karma görevde geçici öneri başlamadı. |
| T70 | 28/34 koşul geçti. Altı eksik de ilk 128 seçimle ilgili. T28 değişmedi. |

## Kararın gerekçesi

| İlk 128 seçimde öğrenilen yöntemin farkı | Gereken fark | A | B |
|---|---:|---:|---:|
| T60 karşısında | en az +1 puan | +1,56 | +0,20 |
| Sabit güven karşısında | sıfırdan büyük | −0,39 | −0,88 |
| S10 birleşimi karşısında | en az −1 puan | −1,07 | −0,49 |
| Uyutmayan yöntem karşısında | en az −1 puan | −3,42 | −2,25 |

Bu sekiz karşılaştırmanın altısı başarısız. Kalan 26 koşul geçti. T63–T69 toplamı 768 koşu ve 4.980.736 simülasyon kararıdır. Bu kararlar birbirinden bağımsız örnekler değildir. Karma görev CPU ortalamaları T60'ın 1,024 ve 1,014 katıydı. Bu görevde güven yolu devreye girmediğinden aktif güven öğrenmesinin enerji maliyetine ilişkin bir sonuç çıkarılamaz.

**Bir sonraki deney önerisi.** Eski bir anının güvenilirliği ile bugünkü ortamın o anıya uygunluğu ayrı ayrı öğrenilebilir. Geçmişteki başarısız denemelerden kalan güvensizliğin gerçek dönüşü geciktirip geciktirmediğini anlamak için önceki güveni sıfırlayan kontrol yeni akışlarda tekrar sınanmalı. Bu mekanizmanın avantajı henüz gösterilmedi.
