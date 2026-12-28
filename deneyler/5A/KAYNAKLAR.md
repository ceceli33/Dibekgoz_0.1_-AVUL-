# Kaynaklar ve yöntemsel dayanak

## T21–T40 · Seçilmiş yöntem kaynakları

Bu dizin, tur notlarında anılan çalışmaların deney sorularıyla bağlantısını gösterir. Aşağıdaki sonuçlar için ölçüm kaynağı [AVUL tur defteri](TURLAR.md) ve [toplu kayıt](olcumler.json) dosyalarıdır.

| Tur | Konu | Çalışmalar |
|---|---|---|
| T21–T24 | Güven, değişim ve keşif zamanı | [Adams ve MacKay · Bayesian Online Changepoint Detection](https://arxiv.org/abs/0710.3742) · [Russo ve Van Roy · Learning to Optimize via Information-Directed Sampling](https://arxiv.org/abs/1403.5556) |
| T25–T28 | Yeni birim önerisi ve seyrek bağlantı | [Fahlman ve Lebiere · Cascade-Correlation](https://papers.nips.cc/paper/1989/hash/69adc1e107f7f7d035d7baf04342e1ca-Abstract.html) · [Evci ve diğerleri · Rigging the Lottery](https://proceedings.mlr.press/v119/evci20a.html) · [Yildirim ve diğerleri · Continual Learning with Dynamic Sparse Training](https://proceedings.mlr.press/v234/yildirim24a.html) |
| T29–T34 | Öneriyi yeni sonuçlarla sınama ve yöntemler arasında seçim | [Wasserman ve diğerleri · Universal Inference](https://pmc.ncbi.nlm.nih.gov/articles/PMC7382245/) · [Herbster ve Warmuth · Tracking the Best Expert](https://doi.org/10.1023/A:1007424614876) |
| T35–T40 | İzlemeyi sürdürme, bağlantıyı devreden çıkarma ve eski bilgiyi koruma | [Howard ve diğerleri · Confidence Sequences](https://arxiv.org/abs/1810.08240) · [Guo ve diğerleri · Dynamic Network Surgery](https://arxiv.org/abs/1608.04493) · [Wu ve diğerleri · Conservative Bandits](https://proceedings.mlr.press/v48/wu16.html) |

## T00–T20 · İlk serinin kaynak notları

# T20 · Son sınavın kanıt sınırları

**Tahmin.** T19'da yalnız ortak oy tek ters koşulda %51,12, yerel T16 okuması %56,77. Yeni okumada tek ters koşulda ortak oyun katkısını sınırlamak yarar sağlamalı. İki ters koşulda ise yerel kanıtın birikmesi daha yavaş olabilir. Yeni hücrelerin T16'ya göre kazancının sabit 16 hücreye göre kazançtan büyük olmasını bekliyorum. Her karşılaştırmanın sekiz eşli farkını koruyun.

- [Platt, 1991](https://doi.org/10.1162/neco.1991.3.2.213) yeniliğe göre birim ayırmanın öncüllerindendir. AVUL'da öneri, birleşme ve ileri sınamayla kalıcı kabul ayrı olaylardır. Etkin azalma ile geri dönüş için saklanan toplam baytları ayrı bildirin.
- [López-Paz ve Ranzato, 2017](https://arxiv.org/abs/1706.08840) eski görevlerdeki değişimi izler. Aynı gözlemle T00 kıyası, birinci ailenin korunması ve yeni ailenin ek katkısı üç ayrı sorudur. Ek algı kanalı olan görevde tüm farkı mimariye yükleyemeyiz.
- [Cawley ve Talbot, 2010](https://jmlr.org/papers/v11/cawley10a.html) model seçiminin değerlendirmeyi yanlılaştırabileceğini gösteriyor. T19 kilitli tekrarını T20 adayıyla birlikte sunun. Aynı sınavla seçilen son sürüm için ayrıca bağımsız bir sınav yapılmış sayılmaz.

**Kapsam.** Yeni akışlar öğrenilmiş doku adreslerini koruyor. Sonuç bilinen dokularda sentetik karar ve uyum hakkında bilgi verir. Bilinmeyen her kaynağa aktarım, genel zekâ, doğal duygu veya enerji verimliliği bu sınavda ölçülmüyor.

**Depolar.** Aşağıda listelenen on dosya tekrar alındı. Üç depoda bu dosyaların Git SHA değerleri aynı. Dibekgoz 4L denetle.py ve sonuclar.json beceri koruması, QHM TEST015 memory15.py ve sonuc.json bölgesel okuma ve alarm, AVUL S04-D eksik.py ve cesitlilik.json ters yön ve kapsam ayrımı açısından incelendi. Denetim yalnız bu dosyaları kapsıyor.


---

# T01 · Yön ve geçmiş için kaynak denetimi

28 Aralık 2026. Üç deponun o anda erişilebilen ana sayfası, ilgili açık ölçümler ve kod okundu. Buradaki hesaplar önceki yayımlanmış verilerin kontrolleridir. T01 sınavına örnek veya hedef olarak aktarılmadı.

## Depolardan çıkan sınanabilir ayrımlar

- **Dibekgoz.** 4L REV1.1'in yön değiştiren 3.432 eşli yaşamında komut devresiyle 417,34, devresiz 205,78 adım raporlandı. Ayrı uzun akışta basit kural 482,65 ve öz yönetim 442,90. denetle.py içindeki iki komut dönüşümünün 16 etkinlik düzeni × 17 eylemini ayrı bir hesapla taradım. Eş kopyaları sadece bir kez uygulamak 272 girdinin 22'sinde son komutu değiştiriyor. Görünüşte benzer iki işlevi birleştirirken bileşik kararı yeniden ölçmek gerekir. Ders 3 ag_tam, tehlike ve bellek yollarını gözlemle birlikte kullanır. T01 odasında suyun hangi taraftan geleceği bu sabit bakışlardan öğrenilemez.
- **QHM.** TEST015 REV1 verisinin F alanında 64. tur sonrası tam, dört ve iki yuva sonuçları sırasıyla %93,29, %92,32 ve %74,44. C alanında tam tersleme 12/12, kısmi değişim 1/12 alarm üretiyor. memory15.py içinde karar, gözlemin özelliklerini bekleyen kayda alıyor. sonuc aşamasında seçim veya tam güncelleme gerçekleşiyor. Öneri, yön değişiminin tüm davranışı değiştirdiği deneme ve yalnız bir kaynağın değiştiği deneme için ayrı sonuç vermek.
- **AVUL.** S04-D eksik.py içindeki fresh, görünür geçişleri puanlayıcıya ayırıyor. cesitlilik.json dosyasının sekiz nesneli serbest eğitim kolunda 8 tohumdan tekrar toplandığında gerekli yol görünürken 1.221/1.376, eksikken 175/2.720 tam grup var. Bu sayılar dil veya su bulma ölçümü değil. Yeni odada da kaynak kimliği ve gözlem yeterliliği puanlayıcıda kalmalı.

## Birincil araştırmalar ve deney önerileri

1. [Zinkevich ve Balch, Symmetry in Markov Decision Processes and its Implications for Single Agent and Multiagent Learning](https://www.cs.cmu.edu/~maz/publications/symmetry7.pdf). Durum ve eylem dönüşümü geçiş ve ödül yapısını koruyorsa simetrik bir en iyi politika bulunabilir. T01 için öneri, dünya yansıtıldığında kaynak geçmişlerini ve eylemleri de karşılıklı değiştirmek. Simetri yalnız nüfus düzeyinde olabilir. Gizli kaynağı sabit tutup sadece eylemi değiştirmek aynı sınamayı vermez.
2. [Nguyen ve arkadaşları, 2024, Equivariant Reinforcement Learning under Partial Observability](https://arxiv.org/abs/2408.14336). Eksik gözlem altında simetriye uyumlu ajanlar inceleniyor. Aynı anlık görüntü farklı geçmişleri temsil edebilir. T01'de olasılığın aynalı eşinde kaç puan değiştiği ile ortam başarısını ayrı ölçmek gerekir. Eş sonuçlu iki kopya yanlış seçimi birlikte yapabilir.
3. [Saxe ve arkadaşları, 2011, On Random Weights and Unsupervised Feature Learning](https://icml.cc/Conferences/2011/papers/551_icmlpaper.pdf). Görüntü sınıflandırmasında eğitilmemiş ağırlıkların da yararlı temsil verebildiği gösterildi. AVUL'a aktarım bir araştırma hipotezidir. Çekirdek için sıfır ve eş boyutlu sabit rastgele denetim birlikte kullanılmalı. Değer ölçekleri, parametre sayısı, etkileşim sayısı ve başlatma kökeni kaydedilmeli. Yalnız dört rastgele sayı üreten kontrol bir bütün donmuş ağ kontrolü yerine geçmez.

**T02 önerisi.** Karar öncesinde sonuçla kusurlu ilişkisi olan, üretim mekanizması açıklanmış bir algısal ipucu ekleyin. Eski odadaki taraf geçmişiyle aynı davranışı göstermeyen kısmi bir değişim olsun. Aynı geçmiş korunurken yalnız ipucunu değiştirin ve başka bir koşulda ipucunu karıştırın. Gerçek ve rastgele donmuş gövdeler aynı sensörü görsün. İpucunu doğrudan okuyan basit sınıflandırıcıyı da karşılaştırın. Çekirdeğin katkısını ancak yeni koşulda ve gerekli bilgiler ona ulaşabiliyorsa yorumlayın.

## Kaynak sürümleri

Aşağıdaki kimlikler inceleme anındaki Git dosya nesnelerinin SHA değerleridir. Ana dal bağlantıları zamanla değişebilir.

- [Dibekgoz / README.md](https://github.com/ceceli33/Dibekgoz/blob/main/README.md) `8b4a5e733823f9c155670e3e89f33dafde3949c7`
- [Dibekgoz / okul/006B/Ders4L_REV1_1/sonuclar.json](https://github.com/ceceli33/Dibekgoz/blob/main/okul/006B/Ders4L_REV1_1/sonuclar.json) `8b121fd0bc4795178809b7c72882e502b605a641`
- [Dibekgoz / okul/006B/Ders4L_REV1_1/denetle.py](https://github.com/ceceli33/Dibekgoz/blob/main/okul/006B/Ders4L_REV1_1/denetle.py) `a8e125bd7065717282933cd75ef664e3bcc1ccfc`
- [Dibekgoz / okul/006B/Dibekgoz_006B_Ders3_T4.py](https://github.com/ceceli33/Dibekgoz/blob/main/okul/006B/Dibekgoz_006B_Ders3_T4.py) `f9a472e2c747bed76a5efa9c87fb5385e97043da`

- [Qwen-H3-Memory- / README.md](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/README.md) `97082f8eb0b509ec22e30e3a541f0925379e3022`
- [Qwen-H3-Memory- / deneyler/TEST015/REV1/sonuc.json](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/sonuc.json) `7702fe507af3cf7d31b2e81513de69c0258c3394`
- [Qwen-H3-Memory- / deneyler/TEST015/REV1/memory15.py](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/memory15.py) `7b802aa8406f4ac202de24d703e55e51d37e6096`

- [Dibekgoz_0.1_-AVUL- / README.md](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/README.md) `24823e70deb737d17e691ba8eae73e7a68bb5101`
- [Dibekgoz_0.1_-AVUL- / deneyler/S04_D/cesitlilik.json](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/S04_D/cesitlilik.json) `8caa52f5a34cd6061f85e7941d5c2845a216abf9`
- [Dibekgoz_0.1_-AVUL- / deneyler/S04_D/eksik.py](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/S04_D/eksik.py) `674ba9dd0e05460b7066b77d6cc919706997afd7`
