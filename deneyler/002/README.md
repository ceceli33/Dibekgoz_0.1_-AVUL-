# AVUL 002 R1 · İhtiyaca göre bağlantı kurma, budama ve geri çağırma

[Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/002/AVUL_002.ipynb) · [Kod](avul002.py) · [Denetimler](test_002.py) · [001](../001/SONUC.md)

**Tam Colab koşusu doğrulandı.** [Sonuçları oku](SONUC.md) · [Ölçümler](sonuc.json) · [Ek denetim](ek_olcumler.json) · [Tekrar kodu](denetim.py)

İlk ortama dönüldüğünde grup belleği sekiz doğrulama başlangıcının tamamında basit kuralı geçti. Tek tek bağları geri açmak aynı eşiği geçemedi. Aşağıdaki deney planı için [koşu öncesi sürüme](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/8daef7e80235d6cf609111f724206e3cece2abbb/deneyler/002/README.md) de bakılabilir.

001’de eşleşen geometri hazır verilmişti. Burada öğrenciye yalnız bir kaynak hücre ve tahmininden sonra o olayda etkinleşmiş gürültülü noktalar gösterilir. 64 hücre sabit, yönlü bağlantılar değişkendir. İhtiyaç, kaynağın etkisini doğru tahmin etmek olarak tanımlandı. Deney, 001’in yayılım kolunun devamıdır. Önceki besin ve su ağırlıklarını kullanmaz.

## Neden bu tasarım?

[Dibekgöz 4K](https://github.com/ceceli33/Dibekgoz/tree/main/okul/006B/Ders4K) geri dönüş ile fiilen yeniden öğrenmeye başlamanın ayrı ölçülmesi gerektiğini gösterdi. [QHM 009](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST009/REV2/SONUC.md) koruma ve ilk öğrenmenin ayrılmasını, [010](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST010/REV1/SONUC.md) ise ayrı mekanizmaları basit rakiplerle sınamayı motive etti. Özel ağırlık veya arşiv kullanılmaz.

## Bir öğrencinin kesintisiz yaşamı

Küp (6 çıkış) → aynı küpte gürültü → yalnız bir eksen (2) → düzlem (6) → uzak rastgele hedefler (4) → ilk küp (6). Her evre 17–23 tur, her turda 64 kaynak birer kez rastgele sırayla etkinleşir. Öğrenciye numaraları karıştırılmış noktalar gösterilir. Koordinatlar, geçiş zamanları ve temiz hedefler öğrenmeye girmez. Gerçek hedeflerin %9’u bağımsız olasılıkla gözlemden düşer ve bir rastgele nokta eklenmeye çalışılır. Gürültü evresinde oran %22 ve ekleme girişimi beştir.

Önce canlı çıkışlar tahmin edilir. Değerlendirici temiz hedefle karşılaştırır. Sonra yerel öğrenme yalnız o kaynağın gürültülü gözlemini alır. Bir kaynağın etkin çıkışları gerçek bir kümede eklenir ve kaldırılır. Bağ sayısı burada fiziksel RAM veya joule ölçüsü değildir.

| Kol | Kural |
|---|---|
| uyarla | Son dört gözlemin üçünde görülen noktaya bağ aç. Art arda üç kaçırmada çıkar. Son 12 çıkarılan adres için dönüşte iki görülme yeterli. |
| sil | Aynı kural, çıkarılan bağ unutulur. |
| birlik / uc | En az üç güncelleme değişmeyen yerel gruplardan son altı / üç farklı grubu sakla. Yeni gözlemle ortak en az iki hedef, F1 ≥ 0,70 ve canlı kümeye göre 0,25’ten fazla fark varsa grubu geri çağır. Bireysel uyuyan adres kuralı bu kollarda kapalı. |
| pasif | Altı grubu sakla, okuma. |
| basit | Son üç gözlemin ikisinde görülenleri seç. |
| hemen | İlk görülmede bağ aç. |
| budamasiz | Üç gözlemle büyü, hiç silme. Üst sınır 63, diğer öğrenen kollarda 8. |
| rastgele | Her kaynak ve turda uyarla ile aynı sayıda çıkışı rastgele seç. |
| kup / duzlem | Ortamın ilgili geometrisini baştan bilen sabit referanslar. |

Gruplar gerçek birleştirilmiş anıların küçük bir modelidir. Saklanan adresler maliyet taşır. Kuralı ve eşikleri araştırmacı belirler. Ağ bağlantılarını öğrenir, kendi öğrenme algoritmasını icat etmez. Prova tohumu 1973’te üç grubun dönüşe yetmemesi üzerine altı grup eklendi. Her iki seçenek raporlanır. 1973 ve defter kontrolünde kullanılan 1979 ana panellerde yoktur.

## Tam koşu öncesi karar ölçüleri

Sekiz tarama ve sekiz yeni doğrulama başlangıcı. Hüküm doğrulama grubuna dayanır. Aynı başlangıçta tüm kollar aynı olayları görür. F1 toplam doğru pozitif, yanlış pozitif ve kaçan hedef sayılarından hesaplanır. Bağımsız birim başlangıçtır. Erken pencere ilk beş tur, son pencere son dört turdur.

- Daralmada etkin bağ ortalaması ilk küpün en çok %55’i, düzlemde dar evrenin en az 1,7 katı olmalı. Her evrenin son F1 ortalaması en az 0,85 olmalı.
- Seçim için evrelerin ortalama son F1 değeri eş bütçeli rastgele koldan en az 15 puan önde olmalı.
- Dönüşte erken F1 için uyarla, sil kolundan en az 5 puan, basit koldan en az 3 puan önde olmalı. İki hüküm bağımsız. Grup belleği basit koldan en az 3 puan önde olmalı ve gürültü sonunda sil kolundan en çok 2 puan geride kalmalı. Olumlu fark aranan karşılaştırmalarda en az 6/8 galibiyet gerekir.
- Budama için toplam etkin çıkış sayısı budamasız kolun en çok %80’i olmalı, hiçbir evrenin son F1 ortalaması 2 puandan fazla gerilememeli. Budamasız kolun kapasitesi farklıdır. Süre ve saklanan ek kayıtları ayrıca incele.

Ham iz sütunları sırasıyla doğru pozitif, yanlış pozitif, kaçan hedef, etkin çıkış, eklenen, silinen, geri açılan, doğru geri açılan, yanlış eklenen, yedekte tutulan adres ve geçen saniyedir. Geri açılanlar eklenenlere dahildir. Yedek adrese son gözlemler dahil değildir. Zaman, öğrenme ile denetim yükünü birlikte kapsar.

## Ek soru · Tek vektörde kaç ilişki korunur?

[Çok boyutlu vektör temsillerinden](https://arxiv.org/abs/2111.06077) esinlenen bağımsız panelde rol ve değer işaretleri çarpılır, toplanır ve her koordinat bir bite indirilir. Rol ile sorgulanan vektörde 64 aday arasından en yüksek iç çarpım seçilir. Boyutlar 32, 100, 200, 512 ve 1024. Paket başına 1, 4, 8 veya 16 ilişki. Satırlar boyut, ilişki sayısı, paket baytı, doğru ve toplam sorgu sayısıdır.

Ortak sözlük, rol tablosu ve geçici çalışma belleği paket boyutuna dahil değildir. Sabit sıradaki 16 rolün her biri 64 değerden birini alıyorsa basit adres listesi 16 × 6 bit = 12 baytta kayıpsızdır. Vektörün değeri eksik veya çağrışımsal sorguda ayrıca sınanmalıdır. Bu panel dil modeli sıkıştırması göstermez.

## Çalıştırma

CPU, Python 3.10+ ve NumPy. Bu dizinde `python3 -m unittest -v`, ardından `python3 avul002.py --out kosu.json`. Yerel prova için `--quick` ekle. Colab tek hücrelidir, grafikler için Matplotlib kullanır. Kayıt açıkken her koşu AVUL/002 altında yeni özel klasöre bir ham ve bir özet JSON yazar. Kapalıysa özet indirilir. Otomatik yayın yapılmaz.
