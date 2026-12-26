# Ders 000 · İlk kararın maliyeti

[AVUL](../../README.md) / [Ön araştırma](../../belgeler/ARASTIRMA.md) / [Kod](avul.py) / [Ölçümler](sonuc.json) / [Testler](test_avul.py)

**26 Aralık 2026 · Keşif amaçlı CPU pilotu**

Aynı hesaplamanın gereksiz parçalarını çalıştırmadan 6.144 kararın tamamını aynen ürettik. Sabit bir plan daha hızlıydı. Küpsüz model hem daha hızlı hem de daha doğru çıktı. Bu görevde ek ağın bedelini haklı çıkaran bir beceri bulamadık.

## Öğrencinin gördüğü dünya

Başlangıçta dört tür nesne için birbirinden dik, sekiz sayılı dört işaret üretilir. Her başlangıçta işaretler yenilenir. Her gözlemde bunlara bağımsız gürültü eklenir (standart sapma 0,28). Bir nesne birinci açığı, diğeri ikinci açığı 0,3 birim azaltır. İkisi etkisizdir. Etkisizlerin her biri yarı olasılıkla görünmez. Boş yön sıfır vektörüdür.

Her öğrenci 768 sahnede, her sahnede **tek bir rastgele eylem** dener. Öğrenci seçtiği eylemin iki etkisini görür. Diğer yönlerin etkileri ve doğru yön eğitim hedefi olarak verilmez. Dünya sabittir. Keşif politikasını araştırmacı belirlemiştir. Ajanın kendi merakını ya da açlık sinyalini icat ettiği bir deney değildir.

Sınavda her öğrenci 384 yeni sahne görür. Girdi yalnız bir defa işlenir. Merkezde tutulan aynı 32 sayılık iz, sırasıyla (0,85, 0,15) ve (0,15, 0,85) ihtiyaçlarıyla okunur. Yeni öğrenme yapılmaz. Tüm 24 yerleşim hem eğitimde hem sınavda eşit sıklıkta bulunur. Yeni olan gürültü ve örnek akışıdır. Yeni nesne türlerine genelleme sınanmadı.

Eğitimde 1–8, sınavda 9–32 boş zaman adımı kaydedilir. Bu sırada iz hiç değişmez. Deney, bilgiye erişimi sınar. Gecikme sırasında bozunmaya veya dikkat dağıtıcı olaylara dayanma becerisi ölçülmedi.

## Ağ ve öğrenme

- **Girdiler** dört yatay yönü temsil eder. Konumlar sırasıyla (1,0,−1), (0,1,1), (−1,0,−1), (0,−1,1). Dördü de merkezden iki kenar uzaktadır.
- **Hücreler** yalnızca bir eksende bir adım ötedeki komşularından ve kendilerinden bilgi alır. Her hücrede farklı, rastgele başlatılmış 32 × 32 sabit ağırlık vardır. Dört eşzamanlı turda komşu toplamı, kendisi dahil kaynak sayısının kareköküne bölünür. Hücre kendi matrisini ve tanh işlevini uygular. Sabit giriş izdüşümü ile birlikte 27.904 sabit ağırlık vardır.
- **Merkez** son turda yalnızca (0,0,0) hücresini okur. Duruma 1 ekleyip her yön için iki bedensel etki tahmin eder. İhtiyaç vektörüyle iç çarpımı en yüksek yönü seçer. Eşitlikte ilk yönü seçer. Kural araştırmacı tarafından verilmiştir.
- **Öğrenme** seçilen yönün 33 × 2 ağırlığını ardışık en küçük kareler yöntemiyle günceller. Dört eylemde toplam 264 öğrenilen katsayı ve eğitim için dört adet 33 × 33 yardımcı matris vardır. Öğrenci çevredeki hücrelerin ağırlıklarını veya bağlantılarını değiştirmez.
- **Seçici hesap** girişlerin hangilerinin dolu olduğunu okur. Bir hücre ancak ilk girdilerden o tura kadar erişilebiliyorsa ve kalan sürede merkeze sinyal gönderebiliyorsa hesaplanır. Sıfır girdinin kendiliğinden sinyal üretmemesi, başlangıcın sıfır olması, yalnız son merkez durumunun okunması ve sabit dört tur bu kısayolu mümkün kılar. Kalıcı bir çevre belleği eklendiğinde bu koşullar tekrar sınanmalıdır.

## Karşılaştırmalar

| Kol | Doğru / 6.144 | İkisi de doğru / 3.072 | Güncelleme | Komşu mesajı | µs / karar |
|---|---:|---:|---:|---:|---:|
| Tüm küp | 6.111 | 3.039 | 108,00 | 432,00 | 72,84 |
| Seçici küp | 6.111 | 3.039 | 39,52 | 100,89 | 48,16 |
| Sabit yollar | 6.111 | 3.039 | 45,00 | 120,00 | 42,62 |
| Bağları değiştirilmiş ağ | 6.104 | 3.032 | 36,58 | 92,31 | 49,28 |
| Rastgele hücreler | 3.867 | 1.259 | 39,52 | 63,82 | 52,50 |
| Küpsüz doğrusal model | 6.144 | 3.072 | 0 | 0 | 6,52 |

Güncellemeler dört tur toplamının sahne başına ortalamasıdır. Bir hücre birden fazla turda sayılabilir. Mesaj sayısı hücrenin kendi katkısı dışındaki yönlü komşu katkılarını sayar. Küpsüz model de merkezi hesaplar.

**Tam ve sabit kollar.** Tüm küp her turda 27 hücre çalıştırır. Sabit plan dört giriş de varmış gibi gerekli yolları önceden seçer. İki kolun da seçiciyle farklı karar sayısı sıfırdır. Bu eşitlik işlemleri doğru atladığımızı gösterir. İhtiyacın ağı yönlendirmeyi öğrendiği anlamına gelmez.

**Bağlantı düzeni.** Her hücrenin derecesi, merkeze uzaklığı ve giriş yerleri korunarak merkezden eşit uzaklıktaki katman çiftleri arasında kenarların uçları değiştirildi. Ortalama 54 kenarın 34,5’i değişti. Seçici küp üç başlangıçta kazandı, üçünde kaybetti, ikisinde eşit kaldı. Net fark yalnız yedi karar. Her iki ağda da seçici yürütme var. Gerekli hücre sayıları farklı. Bu pilot geometrinin üstünlüğünü göstermedi.

**Rastgele hücreler.** Her maske ve turda aynı sayıda hücre hesaplandı. Son turda merkez zorunlu tutuldu. Rastgele planlar bazı gerekli yolları keser. Bu kol doğru bağlantıların önemini sınar. Öğrenilmiş bir yönlendiriciyle karşılaştırma sağlamaz.

**Doğrusal model.** Dört işareti yan yana koyup aynı 264 katsayılı öğrenme yöntemine doğrudan verir. Düz modelde sabit küp parametreleri yoktur. Dört işaret bu dünyada kolay ayrılabildiği için güçlü ve ucuz bir referanstır.

## Öğrenme ve kontroller

| Keşif | 0 | 24 | 96 | 288 | 768 |
|---|---:|---:|---:|---:|---:|
| Seçici doğruluk | %25,00 | %57,49 | %87,52 | %97,98 | %99,46 |

- Aynı sahnede her iki seçimin de doğru olması %98,93. Yönün değişmesi tek başına yeterli sayılmadı.
- İz silindiğinde %25,00. İhtiyaçlar eşitlenip her iki soru için aynı karar kullanıldığında %49,89.
- Her yönden eşit olasılıkla seçim %25. Yalnız dolu yönlerden rastgele seçimin bu sahnelerde beklenen başarısı %35,41. Dört yönün de dolu olduğu alt grupta 1.557 / 1.570 doğru (%99,17).
- Sekiz farklı başlangıçta seçici kol %98,83–99,87 aralığında. Her sahnenin iki kararı eşlidir. 6.144 kararı bağımsız eğitim tekrarı olarak yorumlamıyoruz. Aynı sınav sahneleri öğrenme eğrisi için de kullanıldı. Ayrı bir doğrulama çalışması yapılmadı.

## Hangi maliyeti ölçtük?

Linux x86_64, Python 3.12.16, NumPy 2.3.5. Başlangıçlar 41, 83, 127, 173, 239, 307, 389, 457. Her kol 32 sahnede ısıtıldı. Ardından her başlangıçta sıra dönüşümlü olarak altı kez 384 tekil karar ölçüldü. Her tekrarın geçen süresi karar sayısına bölündü. Tabloda önce tekrarların, sonra sekiz başlangıcın medyanı var. Girdi maskesi, planı bulma, kodlama, izi saklama ve tek karar dahil. Kurulum, rastgele dünya üretimi, eğitim ve dosya yazımı hariç.

- Tam küpe karşı **%63,4 daha az hücre güncellemesi** ve **%33,9 daha kısa karar süresi**. Ham doğrusal çarpma-toplama terimi tahmini 205.200’den 55.043’e indi. Bu hesap matris boyutlarından gelir. Gerçek donanım sayacı değildir ve tanh gibi işlemleri içermez.
- Sabit plana karşı %12,2 daha az hücre güncellemesi olmasına karşın **%13,0 daha uzun süre**. Küçük işlemlerde yönlendirme bedeli önemlidir.
- Seçici kodlayıcı 16 giriş düzeninin tablolarını ve gruplanmış ağırlıkları hazır tutar. NumPy dizileri seçicide 3.175.712, tam küpte 246.592, sabitte 375.152 bayt. Seçicide yaklaşık **12,9 kat** dizi alanı kullanıldı. Bu sayılar sürecin toplam RAM tüketimi değildir. Çok sayıda girişte tüm olasılıkları önceden saklamak ölçeklenmez.
- Farklı donanımlarda ve tekrar koşularında süre değişir. Joule, güç tüketimi, GPU kazancı ve bir Transformer karşısındaki hız ölçülmedi.

## Tekrarlama

Aynı dizinde `python3 -m unittest -v` ile altı denetimi, ardından `python3 avul.py --out tekrar.json` ile deneyi çalıştır. Yeni dosya adı kullan. [Kayıt](sonuc.json) betiğin SHA-256 özetini, başlangıçları, ham süre tekrarlarını, kol ölçülerini ve eşleşmeyen karar sayılarını içerir. [Defter](AVUL_000.ipynb) aynı deneyi ve ayarlanabilir örneği içerir.

**Sonraki karar** sabit planı ve küpsüz modeli koruyarak araya yanıltıcı gözlem koymak. Yeni bir bağlantının hangi gerçek hatayı çözdüğünü görmeden ağı büyütmeyeceğiz.
