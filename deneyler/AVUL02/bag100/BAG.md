# Ses hangi görüntüye aitti?

Sekiz bağımsız algı kopyasında, her birinin T95’te gördüğünden farklı bir ses–şekil ilişkisi kurdum. Sabit gecikmede sekizi de doğru zamanı buldu. Her seste gecikme değiştiğinde de **sesin genellikle hangi şekle ait olduğunu öğrendiler**. Fakat hangi andaki görüntünün o sesi çıkardığını seçmekte şans düzeyinde kaldılar.

Örneğin peş peşe üç kare görüldüğünde tahta vuruşunun kareyle ilişkisini bilmek, vuruşun bu karelerden hangisinden geldiğini söylemeye yetmiyor.

## 216 gözlemden sonra

| Eğitimde sesin geldiği an | Üç ilişkiyi de doğru öğrenen | Yeni zor seslerden doğru şekli hatırlama | Seçilen gecikmenin yeni olaylara uyumu |
|---|---:|---:|---:|
| Sabit, 0 ile 3 adım arası | 8/8 | 1.192/1.440 · %82,78 | 1.440/1.440 · %100 |
| Her adımda yeniden seçilen 0–3 | 8/8 | 1.192/1.440 · %82,78 | 359/1.440 · %24,93 |
| Sabit 4 adım, pencerenin dışında | 0/8 | 354/1.440 · %24,58 | 0/1.440 |
| Eğitimde görüntüyle ilgisiz ses | 0/8 | 310/1.440 · %21,53 | Tanımsız |

Zaman sütunu, her kopyanın seçtiği tek gecikmenin yeni olayların gecikmeleriyle ne sıklıkta örtüştüğünü ölçer. Sabit durumda yalnız sekiz gecikme seçimi yapıldı. Değişken durumda kopya başına 180 yeni gecikme eş olasılıkla çekildi. Tek gecikmeyi kullanırken beklenen uyum %25. Zaman ölçümü, sahneden yeni bir olayı hedef gösterme testi içermiyor.

Şekil sınavında öğrenilen eşleme donduruldu. Her kola kopya başına aynı 180 yeni zor ses verildi. Hedef, o kopyanın saklı ilişkisindeki doğru şekildi. Eğitimde ses ve görüntü tamamen ilgisiz olduğunda bile model zorunlu olarak bir ilişki seçti. Bu koldaki %21,53’ü genellememek gerekir. Toplam sekiz eşleme öğrenildiği için rastlantı etkisi büyük. Sabit eğitim seslerini her kopyada 64 kez yeniden karıştırınca ortalama %33,10 elde edildi. Doğru eşlemeyi öğrenenlerde sınav hedeflerini bağımsız karıştırınca sonuç 486/1.440 (%33,75) oldu.

24 gözlemle yetinildiğinde değişken gecikmede tüm eşleşmeleri doğru bulan kopya sayısı 5/8, zor ses başarısı 1.013/1.440 (%70,35) oldu. Sabit gecikmede 24 gözlem de bu örnekte yeterliydi.

## Yöntem ve sınırlar

- Burada yalnız algı ile kısa zamanlı eşleme ölçüldü. T90 karar ağının ağırlıkları veya davranış başarısı bu kontrolün konusu değildi.
- Üç şekille üç ses arasında altı farklı bire bir eşleme olabilir. Altısı da kullanıldı, iki eşleme tekrarlandı. Şekil ve ses sınıflarının örnekleri başlangıçta etiketli öğretildi. Sonraki eşlemeyi bulurken `bind` yalnız tahmin edilen sınıfları aldı.
- Her zaman adımında bir görüntü ve bir ses var. Değişken gecikmede her ses son dört görüntüden birine bağımsız bağlandı. Aynı görüntü birden çok sesin kaynağı olabilir. Adımlar donanım gecikmesini temsil etmiyor.
- Algılayıcılar simülasyonun RGB ve PCM örneklerini okudu. Öğrenici, ilk üç adım sonrasında kalan 213 adımın tamamında dört olası gecikmeyi saydı. Her gecikmede her sese en sık eşlik eden şekli belirledi. Toplam isabeti en yüksek gecikmeyi sakladı. Gecikme her defasında değişse de gözlemlerin yaklaşık dörtte biri seçilen gecikmeyi desteklediği için her sese en çok hangi şeklin eşlik ettiği öğrenilebiliyor.
- Bundan sonraki iki açık soru, bir ilişki bulunmadığında eşleme yapmaktan vazgeçip geçemeyeceği ve her olaya ayrı zaman seçip seçemeyeceği. Bu çalışmada bu özellikler eklenmedi.

## Tekrar

[Kurulum](../README.md) tamamlandıktan sonra yerel çıktı dizininde `python3 -B bag100/gecikme.py > yeni.json` komutunu çalıştırın. Bu ek deneyin örneklerini program tohumlardan üretir.
