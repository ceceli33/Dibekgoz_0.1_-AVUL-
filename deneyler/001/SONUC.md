# AVUL 001 R1 · Seçici hafıza ve yerel bağlantılar

26 Aralık 2026 · Mustafa Akbaş · [Proje](../../README.md) · [Önceden belirlenen ölçütler](README.md) · [Sayısal özet](sonuc.json)

**Karar.** Öğrenci görüntülerin güvenilirliğini ayırt etmeyi öğrendi. Bu işte küp, basit doğrusal modelin gerisinde kaldı. Ayrı bir yayılım sınavında, en yararlı ağın hangisi olduğunu olayların izlediği komşuluk ve yayılma miktarı belirledi.

## A · Hangi bilgiyi korumalı?

16 başlangıcın ilk sekizi tarama, son sekizi yeni doğrulamadır. Her öğrencinin 384 görüntü çifti, yanıltıcı ve gerçek taşınma olarak iki kez gösterildi. Her birinde su ve besin soruldu. Başlangıç başına 1.536, kol başına 24.576 karar. Aynı sahnedeki kararlar eşleştirilmiştir.

| Seçici küpte doğruluk | Tarama | Yeni doğrulama | Eşik |
|---|---:|---:|---:|
| Su, yanıltıcı görüntü | %91,76 | 2.805 / 3.072 · %91,31 | ≥ %80 |
| Su, gerçek taşınma | %91,05 | 2.760 / 3.072 · %89,84 | ≥ %80 |
| Besin, yanıltıcı görüntü | %99,09 | 3.044 / 3.072 · %99,09 | ≥ %95 |
| Besin, gerçek taşınma | %99,32 | 3.048 / 3.072 · %99,22 | ≥ %95 |

![Birbirine zıt iki durumda bellek kontrolleri](../../belgeler/hafiza.svg)

İki su koşuluna eşit ağırlık verildiğinde öğrenilen seçim **%90,58**. İlkini koruma %49,64, sonuncuyu yazma %49,53, ortalama %47,41, ipucunu karıştırma %49,89, izi silme %24,97. En iyi sabit kurala karşı +40,93, karışık ipucuna karşı +40,69 yüzde puan. İki fark da 15 puan eşiğini geçti. Yuvarlama ham sayılardan yapıldı.

İpucu olayın güvenilirliğiyle ilişkili olacak şekilde üretilmiştir. Öğrenciye doğru yön verilmez. Öğrenci altı katsayıyla bu işareti kullanmayı öğrenir. İki görüntü de hesaplanır. Bellekte hangi içeriğin korunacağıyla hangi hücrenin çalıştırılacağı ayrı kararlardır.

| Kodlayıcı | Su ortalaması | Eski görev | Karar süresi | Kodlayıcı dizileri |
|---|---:|---:|---:|---:|
| Seçici küp | %90,58 | %99,17 | 165,91 µs | 3.175.712 B |
| Sabit yollu küp | %90,58 | %99,17 | 140,22 µs | 375.152 B |
| Bağları değiştirilmiş küp | %90,77 | %99,40 | 159,31 µs | 2.526.240 B |
| Küpsüz doğrusal | %91,44 | %100 | 17,84 µs | 0 B |

**3B üstünlük ölçütü geçmedi.** Seçici küp düz modele göre −0,86 puan ve 2/8 galibiyet, bağları değiştirilmiş küpe göre −0,20 puan ve 3/8 galibiyet aldı. Gerekli fark her ikisine karşı en az +3 puan ve 6/8 galibiyetti. Düz modeldeki sıfır yalnız ek kodlayıcı dizilerini ifade eder. Hepsinde öğrenme ve karar belleği vardır. Eski ağırlıklar sabitlendiği için unutmanın önlendiğini ileri süremeyiz.

<a id="yayilim"></a>
## B · 3B mimari hangi koşulda yararlı?

Bu bölümde öğrenci eğitilmedi. Her biri 64 düğüm, altı komşu ve 192 kenar içeren üç şema, aynı 256 kaynak deseninden ulaşılan noktaları tahmin etti. Her başlangıç için F1, tüm desenlerin isabet ve hata sayıları birleştirilerek hesaplandı, sonra sekiz başlangıç ortalandı. İlk kaynaklar puan dışıdır. Tam eşleşen 3B ve 2B dünya sonuçları tanım gereği 1 olur. Aşağıdaki asıl sınavda dünyaların bazı kenarları değiştirildi.

![Tek kaynak ve bir adımda iki farklı komşuluk yapısının karşılaştırması](../../belgeler/komsuluk.svg)

**Kısmen bozulmuş 3B dünyada doğrulama F1 değerleri**

| Kaynak | Adım | 3B | 2B | Karışık | 3B − en iyi diğer ağ | Her yeri seç |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0,7692 | 0,2178 | 0,1045 | +0,5514 | 0,1739 |
| 1 | 2 | 0,7540 | 0,4035 | 0,4530 | +0,3011 | 0,6060 |
| 8 | 1 | 0,8631 | 0,6170 | 0,5768 | +0,2461 | 0,7286 |
| 8 | 2 | 0,9847 | 0,9675 | 0,9936 | −0,0089 | 0,9959 |

- **Yerel olaylarda** ilk üç satırda 3B her seferinde 8/8 başlangıçta iki rakibi de geçti. En geniş fark tek kaynak ve tek adımda görüldü.
- **Düzen değiştiğinde** kısmen bozulmuş 2B dünyada tek kaynak ve tek adımda 2B ağ 0,7625, 3B ağ 0,2034 aldı. 2B de 8/8 kazandı. Rastgele dünyada aynı koşulda üçü de 0,104 altında kaldı. Bulguların desteklediği açıklama, ağ ile ortamın komşuluklarının uyumudur.
- **Yayılım yoğunlaştığında** son satırda karışık ağ 8/8 önde. Hedef olabilecek noktaların %99,19’u zaten etkin. Sonradan eklenen “her yeri seç” kontrolü bütün ağlardan yüksek puan aldı. Bu koşul doğru bağlantı seçimini ayırt edemiyor. F1 büyürken üstünlük küçülebiliyor.

Son sütun, koşu sonrasında [denetim betiği](denetim.py) ile eklendi. Etkin hedef oranı p ise bütün adayları seçen kuralın F1 değeri 2p/(1+p). Önce her başlangıçta hesaplandı, sonra ortalandı. Gelecek deneyde yanlış pozitif oranı ve dengeli doğruluk da izlenmeli.

### Seçici yayılım hız sağladı mı?

| Etkin kaynak | Tam tarama | Seçici | Yorum |
|---:|---:|---:|---|
| 1 | 4,8246 µs | 4,8242 µs | Pratikte aynı |
| 8 | 5,1918 µs | 5,1539 µs | %1’den az fark |
| 32 | 5,3758 µs | 6,1062 µs | Seçici yaklaşık %13,6 daha uzun |

Bu süreler tek adımda aynı 3B küpün iki farklı yürütülme biçimine aittir. 2B ile 3B arasındaki süre farkını ölçmez. Küçük süre farklarından genel hız veya enerji avantajı çıkarılamaz. Joule ölçülmedi.

## Denetim ve tekrar

Tam Colab koşusu NumPy 2.4.6 kullandı. Sekiz tarama ve sekiz doğrulama kaydıyla özet yeniden üretildi. 16 × 4 kol için öğrenme ve eski görev isabetleri bağımsız yerel yeniden çalıştırmada eşleşti. İki gruptaki 60’ar F1 ortalaması da yayımlanan hassasiyette doğrulandı. Süreler özgün Colab ölçümleridir.

Bu dizinde `python3 denetim.py` yayılımı, `python3 secici.py --out tekrar.json` tam deneyi çalıştırır. Kimliksiz özette scan tarama, validation doğrulamadır. Her 2 × 2 dizide satırlar yanıltıcı ve gerçek olayı, sütunlar besin ve suyu gösterir. paired_water_pct sırası tohum, seçici, düz, karışık, sabittir. f1 dizileri dünya, aday, kaynak, adım ve F1 içerir. us sırası kaynak, tam ve seçici süredir. Özel koşu kimlikleri ve ham dosyalar paylaşılmadı.

**002 için öneri.** Ağı gerçek komşuluk bilgisine erişmeden eğit. Aynı olay akışında önce 3B, sonra 2B ve tekrar 3B ortama geç. Eski komşuluğu hatırlama, yanlış bağlantıyı düzeltme, maliyet ve uyum süresini ölç. Öneri henüz çalıştırılmadı.
