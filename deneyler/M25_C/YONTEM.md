# AVUL M25-C · Deney tasarımı ve sınırlar

[Çalıştırma kılavuzu](README.md) · [Önceden yazılmış ölçütler](kod/KABUL.md) · [Sayım açıklaması](kod/SAYIM_NOTU.md) · [Sonuçlar](sonuc/olcum.json)

## Bir karar nasıl oluşuyor?

Her sentetik dünyada sekiz kayıt var. Bir kayıtta üç ipucu ve iki sonuç yer alıyor. Her biri 28 işaretli bayt. Bunların yanına dört eski gözlem ve her birinin daha sonra kontrol edilmiş karşılığı yazılıyor. Bu 16 satır [Bağlarca belleğinden](kod/motor/bag.py) sırasıyla geri açılıyor. Bellek, hangi olayın doğru olduğuna karar vermiyor. Sınavda 5.632 geçmişin sırası ve içeriği kaydetme ve açma işleminden sonra doğrulandı.

1. **İlk tahmin.** Ağ tüm olayları görüyor. Sıfırla maskelenmiş vektörlerden benzerlik, uzaklık, görünürlük ve eski doğrulamaların tutarlılığı hesaplanıyor. Aynı ağırlıklar her olay ve kanalı puanlıyor. Ağın sekiz olaya dağıttığı olasılıklar iki ayrı sonuç için adayların puanlarına katkı veriyor.
2. **Amaç.** Dışarıdan iki sonucun önemi ve bir ölçümün bedeli geliyor. Ağın karar katmanları, sabit olarak hesaplanan kovaryanslar ve ilk tahminler dahil 52 girdiden her kanala değer biçiyor. Üç kanalı ayrı ayrı okuma seçenekleri ve durma arasından en yüksek puan kazanıyor.
3. **İkinci bakış.** Ağ durursa ilk tahmin geçerli. Devam ederse ortam yalnız seçilen kanalı hatasız veriyor. Aynı ağ güncellenmiş gözlemle sonuçları yeniden hesaplıyor. En fazla bir ek ölçüm var.

[Kaynak kodu](kod/motor/ag.py) sabit özellik hesabıyla eğitilen dönüşümleri ayrı gösteriyor. Ağ bir görevi kendiliğinden icat etmiyor. Durma ilk hesabı ve belleğin açılmasını ortadan kaldırmıyor.

## Ne öğreniliyor?

Her eğitim başlangıcında aynı 128.000 sahne kullanılıyor. 100 tur × 20 güncelleme × 64 sahne. Gerçekleşen olay ile iki doğru aday denetimli öğrenme hedefleri. Eğitim sırasında her olası okuma ayrı ayrı deneniyor. Bir kanalın hedef değeri, amaçla ağırlıklandırılmış karesel olasılık hatasındaki düşüşten ölçüm bedeli çıkarılarak bulunuyor. Durmanın hedef değeri sıfır. Değer kaybının türevi geri çağırma katmanına aktarılmıyor. Bu kayıp, doğru cevap sayısıyla birebir aynı ölçü değil.

Sınav sırasında ağırlıklar sabit. Eğitimdeki karşılaştırmalı hedefler, olay numarası ve gizli doğru değerler giriş olarak verilmiyor. [Karar katmanları yenilendiğinde](sonuc/28.json) N sınavındaki 512 eylemden sırasıyla 491, 144 ve 402 tanesi değişti. Bu müdahale öğrenilen ağırlıkların katkısını gösteriyor. Sabit özelliklerin tek başına ne kadar yarar sağladığını ayırmıyor.

## Aynı dünyada sınanan beş davranış

| Soru | Kontrol | Sonuç |
|---|---|---|
| Tek parça bütünü çağırıyor mu? | U için bir kanalda 14 dolu bileşen görünür. Üç yön ayrı ayrı denenir. | Her eğitimde 512/512 dünyada üç yönde de 140 baytlık doğru kayıt geri geldi. |
| Birden fazla olasılık korunuyor mu? | G2 ve G4 için ilk ipucu ortak. Tam küme, toplam olasılık ≥0,90 ve üye başına ≥0,60/m aranır. | Her iki küme boyutunda 512/512. Dışarıdan ikinci ipucu verilince doğru olay 512/512. |
| Güven geçmişten etkileniyor mu? | T için aynı çelişkili sahnede iki kaynağın geçmiş doğrulamaları yer değiştirir. T3 için son doğrulama çoğunluğa ters düşer. | T çiftleri 512/512. T3 çiftleri C111, C222 ve C333 için sırasıyla 511, 512 ve 512. |
| Amaca göre kanal değişiyor mu? | E için iki işaret de eksik. Aynı gözlemde yalnız amaç değiştirilir. | Dört karar birlikte 512/512. Sabit amaçla tekil kanal doğruluğu %50. |
| Bilgi yeterliyken duruyor mu? | D için aynı sekiz karar M24-C ile tekrarlanır. N ve NB için yeni dünyalar kullanılır. | D için gereksiz okuma 2.048’den sıfıra indi. N ve NB’de ayrı ayrı 256 gerekli bakış, sıfır gereksiz bakış ve 512 doğru son cevap. |

D ve E eski M24-C dünyalarını kullanır. M24-C kendi arayüzüyle sekiz olayı alır. M25-C’nin ek geçmişi D ve E’de ayırt edici bilgi taşımaz. N ve NB aynı 512 dünyanın iki yorumudur. Bunları birleştirerek örnek sayısını ikiye katlamıyoruz. Bütün sınavlar proje ekibi tarafından üretildi.

## Ölçüm maliyeti

Net puan = 100 × (istenen sonuçta doğruluk oranı − 0,08 × ek ölçüm oranı). D için M24-C 92 ve M25-C 96 puan aldı. Ölçüm yapmayan kontrol ilk cevabı kullanır. Eşit bedelli rastgele kontrol, ağın ek ölçüm istediği durumlarda üç kanalın eşit olasılıklı beklentisini kullanır.

| D üzerinde C111 | Net puan | M25-C kazancı ve %95 aralığı |
|---|---:|---:|
| M25-C | 96,00 | — |
| Ek ölçüm yok | 75,88 | +20,12 [18,63 – 21,61] |
| Aynı bedelle rastgele kanal | 79,92 | +16,08 [15,09 – 17,07] |

Aralıklar 10.000 eşli yeniden örneklemeden geliyor. Örnekleme birimi dünyadır. Aynı dünyadaki sekiz karar birlikte tutulur. Bu yöntem eğitimler arasındaki değişimi ölçmez.

## Hangi koşulda başarısız oluyor?

[Ek yanıltma deneyinde](sonuc/25.json) bir ipucunun yerine başka bir geçerli işaret kondu. Ortaya çıkan gözlem gerçek bir diğer olayla aynı. Bu iki olayın doğru cevapları zıt. Üç başlangıçta da ağ temiz eşinde 512 kez doğru, yanıltıcı eşinde 512 kez yanlış cevap vererek durdu. Eşlerden hangisinin gerçek olduğunu ayırmak için yeni bilgi gerekiyor.

[Geçmişteki hataların sayısını](sonuc/29.json) sıfırdan dörde çıkarınca C111, bugün yanıltıcı olan 512 örnekte sırasıyla 0, 0, 309, 495 ve 507 doğru verdi. Bütün bu koşullarda ek okumadan durdu. Burada yalnız bugünkü işaretin yanıltıcı olduğu durumlar sayıldı. Geçmişteki hataların bugünkü temiz bir işarete etkisi de sınanmalı. Bu ek tanılar önce belirlenen 12 ölçütün dışında.

## Kaynak kullanımı

[3.129 parametreli C111 ölçümleri](sonuc/boyut.json) için motor kaynakları 10.491, ağırlık 27.882, kayıtlı bellek 58.031 bayt. Toplam **96.404 bayt**. Önceden konan 1.000.000 bayt sınırı bu kalıcı toplama uygulanıyor. Python, NumPy, eğitim ve çalışma belleği ayrıca değerlendirilir.

Isınmış tek çağrıda yaklaşık 212 bin baytlık geçici tahsis görüldü. İlk çağrıda yaklaşık 1,29 MB, yükleme dahil yaklaşık 1,42 MB görüldü. Bu değerler süreç toplam belleğini ölçmüyor. İki örnek durumda medyan süreler 0,326 ms ve 0,443 ms. Bunlar aynı makinede 25 ısınma sonrası 200’er ölçümden gelir. Ölçüm sayısının yarıya inmesi, enerji tüketimi için aynı oranı kanıtlamaz.
