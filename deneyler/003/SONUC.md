# AVUL 003 R1 · Bir anı ne zaman işe yarar, ne zaman yanıltır?

[Proje](../../README.md) · [Koşu öncesi plan](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/98bf77f7d97068526a9231fc2f241e7037b971f2/deneyler/003/README.md) · [Ölçümler](sonuc.json) · [Ek inceleme](ek_olcumler.json) · [Denetim kodu](denetim.py)

**Grup belleği, eski ortamın küçük bir kısmı değiştiğinde eksik bilgiyi tamamladı.** Bağların %10’u değiştiğinde ilk ipucundaki kazanç 17,53 F1 puanıydı. %25 değişimde kazanç 5,99 puana indi. Bağların yarısı değiştiğinde ise arşivi okuyan ağ sekiz doğrulama başlangıcının tamamında geride kaldı. Çok boyutlu vektörle saklama, aynı grupların kayıpsız adres listesiyle saklanmasına göre ek kazanç sağlamadı.

## 1 · Doğru bağları hatırlama ve yanlışları düzeltme

20 yöntem aynı 64 kaynaktan gelen gürültülü gözlemleri gördü. Öğrenmeden sonra her yöntem kendi arşivini dondurdu. Aynı geçmişten altı farklı dönüş sınandı. Her başlangıçta önce kaynakların isabet, yanlış ve eksik sayılarından F1 hesaplandı, sonra sekiz doğrulama başlangıcının ortalaması alındı. Bir puan 0,01 F1 farkıdır. [002’de](../002/SONUC.md) tahmin gözlemden önceydi. Burada ilk puan **bir eksik ipucundan sonra** ölçüldü.

![İlk hatırlama puanı ve geçersiz bağların geri açılma oranı](../../belgeler/003_donus.svg)

| Değişen bağlar | Birleşik F1 | Okuma kapalı F1 | Fark (puan) | Gizli doğru bağların bulunan payı | İptal edilmiş bağların açılan payı, 1. → 3. ipucu |
|---|---:|---:|---:|---:|---:|
| %0 | 0,9254 | 0,6709 | +25,45 | %85,1 | — |
| %10 | 0,8462 | 0,6710 | +17,53 | %75,4 | %82,0 → %4,3 |
| %25 | 0,7280 | 0,6682 | +5,99 | %47,8 | %61,3 → %3,0 |
| %50 | 0,6503 | 0,6685 | −1,82 | %5,1 | %14,8 → %0,9 |
| %75 | 0,6680 | 0,6695 | −0,15 | %0,2 | %2,0 → %0,1 |
| %100 | 0,6654 | 0,6671 | −0,17 | — | %1,9 → %0,1 |

Gizli bağlar ilk ipucunda görülmeyen, hâlâ geçerli eski bağlardır. İptal edilmiş bağlarda payda eski ortamdan çıkarılan bağlardır. Çizgi, ilgili kümenin boş olduğunu gösterir. %25 ile %50 arasındaki geçiş noktası bu ölçümlerden belirlenemez.

%10 değişimde ilk ipucunda **512 iptal edilmiş bağın 420’si** tahminde yer aldı. Üçüncü ipucunda bu sayı 22’ye düştü. Ağ, son iki gözlemde de destek bulamayan eski bağları geri çekiyor. Bu düzeltme kuralını araştırmacı verdi. İptal edilmiş bir bağ gözlem gürültüsüyle de açılabilir.

## 2 · Kazancın ne kadarı gruplamadan geliyor?

%10 ve %25 değişime eşit ağırlık verildi. Grup büyüklükleri ve her adresin görülme sıklığı sabit tutulup grup üyeleri karıştırıldığında ilk F1 **11,84 puan** düştü. İki kolda da çözülmüş kümeler aynı F1 kuralıyla sıralandı. Hangi bağların birlikte görüldüğü bu görevde değerli bilgi taşıyor.

| Temsil | İlk F1, %10 ve %25 ort. | Arşiv (bayt) | Öğrenme (ms) | Sorgu (ms) |
|---|---:|---:|---:|---:|
| Doğrudan adres listesi | 0,78745 | 2.508,25 | 206,4 | 52,7 |
| 64 bit adres maskesi | 0,78745 | 3.112,50 | 140,5 | 46,6 |
| Değişken boyutlu vektör | 0,78713 | 11.466,00 | 570,7 | 73,7 |
| Sabit 512 boyut | 0,78529 | 17.671,50 | 498,2 | 79,8 |
| Sabit 1.024 boyut | 0,78710 | 34.237,50 | 718,1 | 78,0 |

Vektörler çözülüp aynı F1 kuralıyla sıralandığında maske ve listeyle altı dönüşün tüm sayaçları eşleşti. Vektör benzerliğiyle sıralamanın farkı −0,03 puandı. Kaynak başına 256 bayt sınırında vektör her iki kayıpsız yöntemden 1,88 puan geride kaldı.

Ağ, yeni grup yazarken yeterli gördüğü en kısa vektörü seçti. Dönüş öncesi 2.075 paketin 26’sı 32, 473’ü 100, 719’u 200, 789’u 512, 68’i 1.024 boyutluydu. Paket arşivi sabit 1.024 boyuta göre **%66,51 küçüldü**, ancak listenin **4,57 katı** yer tuttu.

Arşiv boyutu başlıkları içerir. Vektörlerin 131.072 baytlık ortak sözlüğü, çalışma belleği ve Python nesneleri bu sayının dışındadır. Colab süreleri başlangıç başına ortalamadır ve değerlendirme işlemlerini de içerir. Sorgu süresi altı dönüşü kapsar. Toplam RAM ve enerji tüketimi ölçülmedi.

## 3 · Küçülmenin unutma bedeli

İki, dört ve altı örüntü gören kaynaklar sırasıyla ortalama 2,08, 4,22 ve 5,56 grup tuttu. Her kaynak son örüntüsünü 66 adım daha gördükten sonra ilk ortama ait aynı eksik ipucuyla yeniden sınandı.

| Yöntem | Kaynak başına grup, önce → sonra | İlk F1, önce → sonra | Kayıp (puan) |
|---|---:|---:|---:|
| 54 adımı aşan kayıtları sil | 4,05 → 1,05 | 0,9254 → 0,6701 | 25,53 |
| Tekrarlanan son grubu koru | 4,05 → 1,44 | 0,9254 → 0,7772 | 14,82 |
| Yaşlanmayı kapat, en çok altı grup tut | 4,25 → 4,29 | 0,9229 → 0,9213 | 0,17 |

İlk yöntemde grup sayısı %73,98 azaldı. Son F1, arşivi hiç okumayan kolun 0,6709 puanına yaklaştı. Yaşlanma kapalıyken hatırlama korundu, fakat arşiv küçülmedi.

## 4 · Önceden belirlenmiş sekiz karar

[Plan](README.md) ve [karar kodu](avul003.py) korundu. Sekizer başlangıçlı tarama ve doğrulama panellerinde aynı beş ölçüt geçti. Aşağıdaki sayılar doğrulama panelindendir. Üstünlük aranan farkların en az altı başlangıçta pozitif olması gerekiyordu.

| Sınama | Bulgular | Karar |
|---|---|---|
| Grup yapısı | Karışık gruplara göre +11,84 puan, 8/8 | Geçti |
| Geri çağırma | Okuma kapalıya göre +11,76, yanlış role göre +11,80, gizli doğru bağlarda okuma kapalıya göre +61,60 puan. Üçünde de 8/8 | Geçti |
| Büyük değişim | %75 ve %100 ortalamasında −0,16 puan. Tam değişimde grup kabulü %1,17 | Geçti |
| Yerel grup sayısı | Yüksek ve düşük ihtiyaç arasında 3,49 grup fark. Sakin dönem sonunda %26,02 kaldı. Altı yuvalı kola göre %0, %10 ve %25 ortalamasında +0,20 puan | Geçti |
| Küçülürken hatırlama | 25,53 puan kayıp, sınır 3 | Geçmedi |
| Tek grup koruyarak hatırlama | Grupların %35,42’si kaldı, kayıp 14,82 puan, sınır 3 | Geçmedi |
| Değişken boyut | 1.024 boyuta göre +0,0032 puan, arşiv oranı %33,49. Ardışık yazmalarda boyut hem arttı hem azaldı | Geçti |
| Maskeye göre vektör üstünlüğü | −0,03 puan, maskenin 3,68 katı arşiv | Geçmedi |

## 5 · Sonradan yapılan yerel inceleme · Tekrar sırası

[Açık kodla yapılan ek incelemede](ek_olcumler.json) başlangıçtaki A kümesini eksiksiz saklayan kaynaklar sayıldı. Sekiz doğrulama başlangıcındaki 512 kaynak örneğinin 469’unda sakin dönem öncesinde A tamdı. Sonrasında bu sayı normal budamada 0, tek grup korumada 174, yaşlanma kapalıyken 467 oldu. Korunan 174 örneğin tamamı altı örüntülü kaynaklardan geldi. Ana deneyde örüntü sayısıyla birlikte tekrar sırası da değişiyordu.

Bunu ayırmak için dört örüntülü 160 kaynakta aynı gözlem bloklarının yalnızca dördüncü ve altıncı sıralarını değiştirdik. Her iki sırada da son D bloğundaki gözlemleri döngüyle 66 adım daha sunduk. Tekrar arası en az sekiz adım olan son grup, tek koruma işaretini alıyordu.

| Evre sırası | Sakin dönemden önce tam A | Sonrasında tam A | Sonrasında ilk F1 |
|---|---:|---:|---:|
| A B C **B** C **A** D | 145/160 | 145/160 | 0,9246 |
| A B C **A** C **B** D | 145/160 | 0/160 | 0,6653 |

İlk sırada koruma işareti A’da kaldı, ikincide B’ye geçti. Böylece aynı kapasitede koruma kuralının sıraya duyarlılığı görüldü. Bu ek kontrol aynı doğrulama başlangıçlarını kullanır ve sekiz ana kararın dışındadır.

## 6 · Tekrar ve sonraki soru

Ham sayaçlardan yeniden hesaplanan tarama ve doğrulama özetleri kayıtla eşleşti. Colab’da NumPy 2.4.6, yerel tekrarda NumPy 2.3.5 kullanıldı. 16 başlangıç × 20 kol × 6 değişim düzeyi × 6 ipucundaki **138.240 sayaç değeri** aynı çıktı. Süreler bu eşitliğin dışında tutuldu. Her iki çalıştırma aynı tohumları kullandığı için bağımsız örnek sayısı artmadı.

Bu dizinde `python3 -m unittest -v` yazılım testlerini çalıştırır. `python3 denetim.py --ek` ana deneyi ve ek incelemeyi tekrarlar. Kendi tam koşunuz hazırsa `python3 denetim.py --ham kosu.json` ile özet ve kararları yeniden hesaplayabilirsiniz. [Colab defteri](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/003/AVUL_003.ipynb) tam deneyi yeniden çalıştırır.

**004-D için soru.** 003’te ağ, tanıdık bir kaynağın eksik bağlantılarını tamamladı. Ayrı deneyimlerdeki ortak ilişkiyi öğrenip daha önce birlikte görmediği öğelere ilk karşılaşmada uygulayabilir mi? Bunu sınamak için yeni birleşimleri eğitimden ayırmak ve aynı örnekleri saklayan basit bir bellekle karşılaştırmak gerekir.
