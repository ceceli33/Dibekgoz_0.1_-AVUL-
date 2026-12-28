# AVUL × QHM • T51–T60 araştırma sonucu

[On aşamanın dizini](../../../arsiv/0001-0100/0051-0060.md) · [Tekrar](../TEKRAR.md) · [Ana sayfa](../../../README.md)


28 Aralık 2026 · CPU · 8 öğrenci · 2 doğrulama akışı/öğrenci

**Karar — T28 korunuyor.** Ağ bir ilişkinin tersine döndüğünü öğrenip eski yönü ayrıca saklayabiliyor. Doğrulamada ters kurala uyum güçlendi ve yanlış açılma azaldı. Eski kural geri geldiğinde ağın ilk kararları kötüleşti. Hafızanın eksiksiz saklanması, kullanılacağı anın doğru seçilmesi için tek başına yeterli olmadı.

## Nereden başladık?

Önceki çalışma T40 sonrasında yürütülen S01–S10 pilotudur. “Önceki birleşim” S10 içindeki fusion koluna karşılık gelir. T50 adı dizinde bu aşamayı bulmaya yarar.

Aktarım denetçisi önceki kodu izledi. Uyku araştırmacısı özgün QHM 100 çekirdeğini T28'in seçtiği sonuçlarla sınadı. Kırmızı takım yanlış çağırma ve bilgi sızıntısı testlerini yazdı. Yönetici yeni öğrenen katmanı, iki yönlü yedeği, otomatik yürütücüyü ve kıyasları birleştirdi.

Önceki ekip QHM 110 yardımcısını S03–04'te çalıştırmıştı. S10'da ise T37 temelli ayrı bir geri çağırma yolu vardı. Ana yol uyuyunca çocuğu siliniyordu. İki yönlü yedek ve ayrı doğrulama prototipleri son kararda birlikte yer almıyordu. Ayrıntılar AKTARIM.md içinde.

## Ne aktarıldı?

1. QHM 110'un C yardımcısı iki kaynağın puanını seçimden önce etkiliyor. Sonuç geldikten sonra yalnız seçilen kaynağın tek bitini öğreniyor. Yanlı gürültüde sürekli aynı ödülü tahmin eden basit rakibi de geçmesi gerekiyor.
2. Ana tahmin ve ilgili işaret, öğrenen bir ara nörona giriyor. İki giriş ağırlığı ve beş çıkış katsayısı seçilen sonuçla güncelleniyor. Uykuya geçen bağlantı, kendi ağırlığı, rotası ve öğrendiği alt katmanla saklanıyor. Ters yön yeni bir kayıt açabiliyor. Aynı adreste bir yön etkin kalıyor.
3. Uyuyan yolun tahmini çalıştırılmıyor. Seçilmiş sonuçla tahmin arasındaki farkın yönü her uygun adımda izleniyor. Sekizer gözlemlik beş blok ilk uyarıyı veriyor. İlk pencere bir daha kullanılmıyor. Hızlı sürüm 24, ana aday 64 ayrı yeni gözlemle doğruluyor. İlk kez kurulan ters yön eski hafızanın başarısı sayılmıyor.
4. QHM 100'ün olay kuyruğu ve yerel eş araması ayrı bir gölge deneyinde çalıştı. Ana karar yolunda kullanılan parçalar çoğunluk nöronu, yardımcı ve AVUL'a uyarlanmış yedek mekanizması. Bütün 110 aşama tek karar motoruna aktarılmadı. Bağlantı adayları ve eşikler tasarımcı tarafından belirleniyor.

## T59 doğrulaması

Yüzdeler su bulunan seçimlerin oranıdır. Ters kural son 3.072 seçimi, ilk dönüş 5.120'nci seçimden hemen sonraki 128 seçimi kapsar. Başarısız öğrenciler de ortalamaya dahildir. A ve B aynı sekiz öğrencinin farklı rastgele akışlarıdır.

| Ölçüm | Önceki birleşim | Yeni aday | Yorum |
|---|---:|---:|---|
| Ters kural | %57,53 | %64,01 | +6,47 yüzde puan, 8/8 öğrenci ortalamasında artış |
| Karma görev | %60,59 | %62,23 | T28 %58,38, sabit güçlü rakip %62,41 |
| Kural dönmediğinde yanlış açılan akış | 10/16 | 3/16 | Toplam yanlış olay 11 → 3 |
| İlk 128 içinde aynı yolu kalıcı geri getirme | 11/16 | 13/16 | Aynı kimlik, ağırlık ve rota |
| Dönüşte ilk 128 seçim | %60,89 | %58,94 | −1,95 puan, sürekli açık yol %62,89 |
| Dönüşte 3.072 seçimin tamamı | %63,44 | %63,44 | Fark yaklaşık +0,006 puan |

**Kritik ayrım.** Yeni adayın üç yanlış açılışının tamamı gerçekte var olmayan ters yönün ilk kez kurulmasıydı. Kayıtlı olumlu yolun yanlış çağrılma sayısı sıfırdı. Sadece eski olumlu yola bakmak bu üç hatayı gizlerdi. Bir sonraki iyileştirme için yeni ters yönün kabulü ve bilinen yönün geri çağrısı ayrı sınanmalı.

### Hangi mekanizma işe yaradı?

T60 kararından sonra aynı ters akışlarda birer parçayı çıkararak tekrar koştuk. Ana adayın süre dışındaki tüm kayıtlı ölçümleri tekrarlandı. Bu ek inceleme yeni bir doğrulama grubu oluşturmuyor.

| Ters kural, son 3.072 karar | Su | Tam adayın farkı |
|---|---:|---:|
| Tam aday | %64,006 | — |
| Arşivden ters yön açılması engellendi | %62,795 | +1,211 puan |
| QHM 110 yardımcısı çıkarıldı | %63,947 | +0,059 puan |
| Öğrenen çocuk çıkarıldı | %63,947 | +0,059 puan |
| İki çoğunluk koşulu kaldırıldı | %64,003 | +0,002 puan |

Ters yön açılmasının etkisi sekiz öğrencinin tamamında olumlu. Önceki sisteme göre 6,47 puanlık farkın tamamını bu parçaya bağlayamayız. Bileşenler birbirini etkilediğinden farklar toplanamaz. T57 karma görevinde yardımcının çıkarılması %61,57'yi %59,79'a düşürdü. Yardımcının etkisi göreve bağlı. T59'da karma görevde oylamasız sürüm %62,19 aldı. Oylamanın tek başına belirgin katkısı gösterilemedi.

## Aşamaların kanıtı

| Aşama | Gözlem |
|---|---|
| T51 | Önceki on kayıt birbirine bağlandı. T28 ve T39'daki sekiz kabul edilmiş öğrenci aynı. Her aşama sonunda koruma yeniden denetlendi. |
| T52 | T28'in 32.768 seçimiyle yoğun QHM 100 gölge deneyinde 5.656 tahmin çağrısı yine 5.656 oldu. Yönlendirilmiş su deneyinde kullanılabilir taze çıktı sıfırdı. %93,09 azalma yalnız seyrek yapay öğretmende görüldü. |
| T53 | Her iki sürümde tek öğrencinin 8.192 kararında seçilmeyen sonuç kapalıydı. Yedi ara yükleme, ayna ve ortak geçmiş eşleşti. Bir hızlı yanlış bağlantı 768 güncellemeyle saklanıp yanlış geri geldi. Aynı akışta uzun doğrulama iki yanlış açılışı sıfırladı, gerçek dönüşün gecikmesi 64'ten 104'e çıktı. Ek 1.568 uyuyan nöron hesabı karar veya öğrenilen durumu değiştirmedi. |
| T54 | Ana adayın sekiz dönüşünün yedisi ilk 128 içindeydi. Çocuğu silen sürümde de yedisi bu sürede döndü. |
| T55 | Dönüşsüz sekiz akışta hızlı aday 7 akışta 8 yanlış açılma, uzun doğrulama 1 akışta 1 yanlış açılma üretti. |
| T56 | İlk kural, boşluk, ters kural, boşluk, ilk kural dizisinde 8/8 çocuk bellekteki kayıtla aynı döndü. İkisi ilk kez ters dönem başladıktan sonra uyudu. Önceki boşlukta doğru uyuyup son dönüşte geri gelme 6/8. Son dönemde su %63,19, çocuğu sıfırlayanda %63,22. |
| T57 | Karma görevde önceki birleşimin çocuk güncellemesi sıfır, yeni adayınki 11.392. Öğrenme var. Çocuksuz sürüm %61,50 ile tam adaya yakın. |
| T58 | Önceki ilişkilerde T28'e göre +0,04 puan, sabit görevde +0,78 puan. Yanlı gürültüde yardımcı 8.192 adımın 32'sinde puana müdahale etti. Bütün eski beceriler sınanmadı. |
| T59 | A ve B akışları ayrı sonuçlandırıldı. Her biri sekiz öğrenciyi içeriyor. |
| T60 | 16 koşulun 9'u geçti. Ana öğrenci değişmedi. |

## T60 karar tablosu

| Ölçüt | Sınır | A | B |
|---|---:|---:|---:|
| Erken kalıcı dönüş | ≥6/8 | 6/8 | 7/8 |
| Yanlış etkinleşen akış | ≤1/8 | 2/8 | 1/8 |
| İlk 128, önceki birleşime fark | ≥−1 puan | −2,44 | −1,46 |
| İlk 128, sürekli açığa fark | ≥−1 puan | −3,42 | −4,49 |
| Ters kural farkı | ≥+2 puan | +6,64 | +6,30 |
| Karma, iki rakibin iyisine en çok 1 puan uzaklık | ≥7/8 | 6/8 | 8/8 |
| Karma, CPU süre oranı | ≤1,20 | 1,061 | 1,221 |

Kalan iki ölçüt T58 eski görevleridir ve ikisi de geçti. T54–59 toplamı 512 koşu ve 2.859.008 simülasyon kararıdır. Bu sayı bağımsız örnek sayısı değildir. Puan farkları yuvarlamadan önce hesaplandı. Tek koşu işlemci süreleri paralel yükten etkilenebilir. Önceki birleşimin tanılama kayıtları ve yeni adayın izleme giderleri farklıdır. Süre oranı yalnız bu uygulamaların döngülerini karşılaştırır. Enerji, gerçek cihaz hızı veya genel üstünlük kanıtlanmadı.

**Sonraki sınama için öneri.** Kayıtlı yön, ilk uyarıdan sonra düşük ağırlıkla geçici tahmin yapabilsin. Daha önce görülmemiş ters yön, uzun doğrulamayı tamamlayana kadar karar ve kalıcı kayıt dışında kalsın. T60 ölçütleri korunarak yeni akışlarda, özellikle ilk 128 seçim ve yanlış açılış birlikte ölçülsün. Bu fikir henüz sınanmadı.
