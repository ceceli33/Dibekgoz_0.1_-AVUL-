# AVUL 5A · Dil öncesi yapısal öğrenme

Mustafa Akbaş · 28 Aralık 2026 · CPU · **40/40 tamamlandı** · **14 kabul, 26 ret** · **Korunan sürüm T28**

[Tur tur kararlar](TURLAR.md) · [T40 sonuçları](SONUC.md) · [Ölçümler](olcumler.json) · [Tekrar kılavuzu](TEKRAR.md) · [Yöntem kaynakları](KAYNAKLAR.md) · [Ana sayfa](../../README.md)

[![40 turun kararları. Onay işaretli 14 tur kabul edildi. Son kabul T28.](turlar.svg)](TURLAR.md)

## Bir dakikada deney

Önünde iki su kaynağı olduğunu düşün. Soldakinin üzerinde çizgili bir işaret var. Kaynaklar yer değiştirdiğinde “solda su vardı” bilgisi seni yanıltabilir. “Çizgili kaynağa son denemelerimde güvenebildim” bilgisi daha işe yarar. Peki çizgiler yalnız belirli bir ikinci işaretle birlikte anlam taşıyorsa? T19 ilk soruyu, T26 ve T28 ikinci soruyu ele aldı.

Ajan bir seçim yapar ve yalnızca o seçimin sonucunu öğrenir. Doğru kaynağın adı, ortamın ne zaman değiştiği ve seçilmeyen taraftaki sonuç ona verilmez. Olası ipuçlarını, bağlantı türlerini, ödülü ve değerlendirme kurallarını araştırmacılar belirledi.

### Hangi parça ne yapıyor?

| Parça | Görevi | Deneydeki durumu |
|---|---|---|
| [Dibekgöz](core.py) | Önceden eğitilmiş küçük sinir ağı. Durumla ilgili sinyalleri üretir. | 97.618 parametre ve 64 bellek yuvası sabit tutuldu. Bu oda için 18 görünüm önceden hesaplandı. Her seçimde dışarıya istek gönderilmez. |
| [AVUL dış ağı](plastic.py) | Sonuçlara bakarak ağırlıklarını ve kullandığı hücreleri değiştirir. | Başlangıçta 8 birim ve 113 öğrenilebilir ağırlık. Her tur sekiz ayrı öğrenciyle değerlendirildi. |
| [Görüntü ve kaynak belleği](t19.py) | Bir kaynağa ait deneyimi, konumu değiştiğinde de bulmayı sağlar. | T19’da öğrenci başına 13–16 etkin görsel hücre. Sekiz öğrencinin toplamı 120. |
| [İpucu çiftleri](t28.py) | Tek tek yetersiz olan işaretlerin birlikte suyu öngörüp öngörmediğini sınar. | T28 kaydında her öğrencide iki kalıcı çift var. Geçici bir çift, ileri gözlemlerle yeterli destek bulursa kalıcılaşabilir. |
| [Uyutma ve geri çağırma](t37.py) | Bir bağlantıyı karardan çıkarır, kimliğini ve katsayısını saklar, kanıt birikince geri yükler. | T37–T40’ta sınandı. T28’e eklenmedi. |

Dibekgöz ve AVUL aynı karar sürecine katkı veriyor. Bu seride yalnız AVUL tarafı değişti. İki ağı birlikte eğitmenin etkisi 40 turun kapsamı dışında. TITAN geçmişin etkisini zamanla azaltan bir hesap sağlar. QHM seçici hafıza fikrine kaynak oldu. Qwen veya başka bir dil modeli kullanılmadı.

## Bir sonuç neden kabul edilmedi?

T00 kurulumu izleyen turlarda aday, o tur için yazılmış bütün koşulları sağlayınca sonraki turun başlangıcı oldu. Ret durumunda önceki sürüm korundu. Araştırmada işe yarayan fikirler sonraki adayların tasarımına girebildi.

- [T25](TURLAR.md#t25) yeni nöronlar öğrenebildi. Aynı sayıda nöronla başlayan sabit model daha iyi seçim yaptı.
- [T26](TURLAR.md#t26) ve [T28](TURLAR.md#t28) daha az katsayı veya daha az ipucu çiftiyle güçlü bir rakibe yakın kaldı. Planlarında bu ayrı bir kabul yoluydu.
- [T33](TURLAR.md#t33) güçlü yeni bağı 8/8 buldu. Ayrı karma sınamada basit rakibe yeterince yaklaşan öğrenci sayısı 6 oldu. En az 7 gerekiyordu.
- [T37](TURLAR.md#t37) hafızayı geri getirdi. Eski göreve dönünce kaybı izin verilen bir puanı aştı.
- [T40](TURLAR.md#t40) yeni ayar seçmeden T39’un yöntemini sınadı. Ana ölçümde eski görev, ayrı ölçümde güçlü rakip koşulu geçilmedi.

## Nereden devam etmeli?

1. [T28 planı](T28/PLAN.md), [uygulaması](t28.py) ve [ek denetimi](T28/red28.py) korunan modelin dayanağıdır. Sınama sırasında öğrenilen ek bağlantılar başlangıç modeline yazılmadı.
2. [Final karşılaştırması](SONUC.md) aynı adayın güçlü ve zayıf yanlarını birlikte gösterir. [T40 kodu](t40.py) T28’in doğrudan sınamasını da içerir. [Bağımsız deney](T40/AUDIT_PLAN.md) kısa ve uzun aradan sonra hatırlamayı ayırır.
3. **Yeni bir araştırma sorusu** — Ajan sakladığı bir bağı geri çağırmadan önce, bu bağın bütün karar yollarına birlikte katkısını sınarsa daha erken ve daha az hatayla seçim yapabilir mi? Bu öneri henüz sınanmadı.

## İlk 20 turdaki yapı ve ölçümler

Aşağıdaki çizimler ve ölçüler T19’u gösterir. Daha sonra T26 ve T28 ile eklenen ipucu çiftleri bu çizimlerde yer almaz.

| Ölçüt | İlk 20 turun sonucu |
|---|---:|
| Eski üç görev (T00 → T19) | %71,81 → %76,99 |
| Aynı eski görevlerde doğrudan TITAN sönümü | %78,58 |
| Yeni hareketli kaynakların üç yön koşulu (T16 → T19) | %52,82 → %56,38 |
| Bağımsız 12 koşulun ortalaması (T16 → T19) | %55,53 → %57,13 |
| Bağımsız sınavda sabit yapı / yerel lojistik | %56,82 / %57,82 |
| İkinci ailede yapısal gelişim (8 kopya toplamı) | 128 öneri → 12 birleşme → 54 eleme → 62 kalıcı hücre |

**Karar.** Kaynağa bağlı kısa geçmiş, hızlı konum değişiminde faydalı. T20 adayı yazılı kabul şartını karşılamadığı için T19 korundu. Daha az karmaşık yöntemler güçlü rakipler. Dinamik yapının sabite genel üstünlüğü veya üç boyutlu yerleşimin avantajı kanıtlanmadı.

![AVUL 5A T19 işlevsel mimarisi](mimari.svg)

![Son bağımsız sınavda kaynak hareketi ve yapı değişimi](bulgular.svg)

[T00 kurulumu](PLAN_T00.md) · [T20 denetimi](T20/audit.py) · [Yapı sayımı](T20/structure.py) · [Tüm kararları doğrula](dogrula.py)

Bu sonuçlar iki seçenekli sentetik karar görevleriyle sınırlı. Doğal dil, bilinç, üç boyutlu yerleşimin üstünlüğü ve enerji kazancı ölçülmedi. [Depo lisansı](../../LICENSE.md) ve [Dibekgöz kaynak koşulları](DIBEKGOZ_LICENSE.md) geçerlidir.

### English abstract

AVUL 5A tests adaptive structural learning from chosen-action feedback in a synthetic two-source task. Eight lineages share a frozen Dibekgöz kernel. Of 40 CPU rounds after setup, 14 were accepted and 26 rolled back. T28 remains the last accepted model. In the final direct test, enabling new connections improved reward by 10.62 and 10.46 percentage points on a strong new interaction across two sets of draws. Gains vanished in the mixed task. T37 demonstrated reversible removal and exact restoration of a learned relationship in eight of eight primary trials. Prior-task retention and strong baseline comparisons prevented adoption. T40 independently retested the locked T39 method. The repository provides code, plans and aggregate measures. Trained AVUL states and individual logs stay local.
