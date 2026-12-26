# AVUL 001 · Seçici hafıza

[Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/001/AVUL_001.ipynb) · [Kod](secici.py) · [Önceki ders](../000/SONUC.md)

**R1 · Tam koşu doğrulandı.** [Sonuç raporu](SONUC.md) · [Kimliksiz ölçümler](sonuc.json) · [Yayılım denetimi](denetim.py)

 CPU yeterli. Tek hücreyi çalıştır. Varsayılan kayıt açık. Drive izni verirsen her çalışma AVUL/001 altında yeni bir klasöre özet ve ayrıntılı JSON yazar. Kapalıysa özet indirilir. Defter GitHub’a yazmaz. Yerel çalışma için depoyu indirip bu dizinde Python 3.10+ ve NumPy ile `python3 secici.py --out sonuc.json` komutunu kullan. Ayrı prova tohumu için `--quick` ekle.

## A · Hangi hatıraya inanmalı?

Her öğrenci 000 deneyindeki 768 keşfi yeniden yaşar. Sonra gövde ve öğrenilmiş etki katsayıları dondurulur. 768 ek denemede ikinci bir görüntü suyun yerini bir nötr nesneyle değiştirir. Besin aynı yerde kalır. İki olasılık vardır.

- Gerçek taşınmada ikinci görüntüye güvenmek gerekir.
- Yanıltıcı görüntüde ilk yeri hatırlamak gerekir.

Öğrenciye altı sayılı gürültülü bir yan işaret verilir. İşaretin yönü her başlangıçta yeniden üretilir. İşaret hangi görüntünün güvenilir olduğu ile ilişkilidir, suyun yerini bildirmez. Öğrenci rastgele seçtiği tek eylemin bedensel sonucuyla tahmin hatasını azaltarak altı katsayı öğrenir. Öğrenirken iki tahmini yumuşak biçimde karıştırır, sınavda birini seçer. İki kare de hesaplanır. Bu, dışarıdan tasarlanmış bir ipucunu öğrenme deneyidir. İpucunun kendiliğinden keşfini veya uzun süreli belleği sınamaz.

Sınavda 384 görüntü çifti iki olay türüyle de gösterilir. Her olayda besin ve su ayrı sorulur. Öğrenci başına 1.536 karar, her tabloda satırlar yanıltıcı ve gerçek olay, sütunlar besin ve sudur. Kararlar eşlidir. İstatistik birimi başlangıçtır. İlk sekiz başlangıç 000 ile ortak, son sekiz yeni doğrulamadır. Tohum 991 yalnız yerel yazılım provası içindir.

**Kontroller.** İlkini koru, sonuncuyu yaz, ortalama al, ipucunu karıştır ve izi sil. Aynı öğrenme işlemi seçici küp, düz doğrusal okuma, yeniden bağlanmış ağ ve sabit yollu küpte tekrarlanır. Gövde süreleri iki gözlem ve bir karar içerir. Eski görev dondurulmuş katsayılarla ölçülür. Bu koruma tasarımla sağlanır, sürekli öğrenmede unutmayı çözdüğümüz anlamına gelmez.

**Önceden belirlenen pilot ölçütleri.** Doğrulamada seçici küp her iki su koşulunda ortalama en az %80, besinde her ikisinde en az %95 almalı. İki su koşulunun ortalaması en güçlü sabit kontrol ve karıştırılmış ipucu ortalamasını ayrı ayrı en az 15 yüzde puan geçmeli. Üç boyutlu yapıya ek doğruluk üstünlüğü vermek için ayrıca hem düz hem yeniden bağlanmış kola karşı ortalama su farkı en az 3 puan ve her birine karşı en az 6/8 başlangıçta pozitif olmalı. Bunlar pilot karar eşikleridir.

## B · Üç boyut hangi durumda yararlı olabilir?

Bir depoda üst raftaki sızıntının aşağıdaki kutuları etkilemesi ile tek katlı bir zemindeki yayılım farklı komşuluklar gerektirir. Birbirini etkileyen noktalar ağda da yakınsa az sayıda tur yeterli olabilir. [Parçacık etkileşimleri](https://arxiv.org/abs/2002.09405) ve [seyrek üç boyutlu veriler](https://arxiv.org/abs/1711.10275) bu soruyu motive ediyor. Uzak sinyalleri dar bağlantılarda birleştirmek ise [bilgi kaybı](https://arxiv.org/abs/2111.14522) yaratabilir.

Bu ayrı tanıda 64 düğüm, her düğümde altı komşu ve 192 yönsüz kenar sabit. 4×4×4 küp, 8×8 çapraz bağları olan düzlem ve kenarları karıştırılmış ağ karşılaştırılır. İlk iki düzen sınır etkisini eşitlemek için periyodiktir. Dünya ile adayın algı noktaları aynı indeksleri kullanır.

| Koşul | Aranan sonuç |
|---|---|
| Tam 3B veya tam 2B | Eşleşen adayın F1 değeri tanım gereği 1 olmalı. Bu yazılım denetimidir. |
| Kısmen bozulmuş 3B~ ve 2B~ | Dünyada 32 kenar takası denenir. Yerel uyum bozulunca avantaj sürüyor mu? |
| Bağımsız rastgele dünya | Komşuluk ipucu ortadan kalkınca fark azalıyor mu? |
| 1 veya 8 etkin kaynak, 1 veya 2 tur | Kaynaklar artıp dünya dolduğunda fark kapanıyor mu? |

Her koşulda 256 başlangıç deseni. F1 yalnız ilk kaynaklar dışında yeni ulaşılan yerleri ölçer. Ana karşılaştırma tek kaynak ve tek turda 3B~ dünyasında 3B ile en iyi diğer aday arasındaki farktır. Aynı testi 2B~ dünyasında tersine yap. İki yönde de eşleşen ağ kazanırsa çıkarım **göreve uygun komşuluk** olur. Bu panelde öğrenme yoktur ve A bölümündeki ajanın başarısı hakkında doğrudan kanıt sunmaz.

Ek hız deneyi aynı küpte 1, 8 ve 32 etkin kaynakla tek adım yayılımı bütün düğümlerde ve yalnız etkin kaynaklardan hesaplar. Sonuçlar birebir aynı olmalı. 512 desen üzerinde altı tekrarın medyanı raporlanır. Karar başına geçen süre, eğitim süresi ve kodlayıcı dizilerinin boyutu farklı ölçümlerdir. Joule ölçülmez.
