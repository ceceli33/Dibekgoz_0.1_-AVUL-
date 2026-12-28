# AVUL 5A · Dil Öncesi Yapısal Öğrenme

Mustafa Akbaş · 28 Aralık 2026 · CPU araştırması · T00 kurulum ve T01–T20 deneyleri

**Hipotez.** Dil öncesi bir ajan, kendi seçtiği eylemlerin sonuçlarıyla çevresindeki işaretlerin güvenilirliğini öğrenebilir; yeni duyusal örüntüler için hücre oluşturabilir, işlevce yakın hücreleri birleştirebilir ve katkısı doğrulanmayanları geri alınabilir biçimde eleyebilir.

Bu seri, önceki AVUL sözlük ve ilişki öğrenme hattından ayrı tutuldu. Türkçe sözcük, hazır dil modeli, Transformer katmanı veya sınav cevapları kullanılmadı. Gerçek Dibekgoz çekirdeğinin sabit çıktıları, seçici hafıza ve sönümlü geçmiş üzerine küçük bir dış öğrenme ağı kuruldu.

## Bir bakışta sonuç

| Ölçüt | Sonuç |
|---|---:|
| Tamamlanan tur | 20/20 |
| Kabul / geri alma | 12 / 8 |
| Korunan son mimari | T19 |
| Eski üç görev (T00 → T19) | %71,81 → %76,99 |
| Aynı eski görevlerde doğrudan TITAN sönümü | %78,58 |
| Yeni hareketli kaynakların üç yön koşulu (T16 → T19) | %52,82 → %56,38 |
| Bağımsız 12 koşulun ortalaması (T16 → T19) | %55,53 → %57,13 |
| Bağımsız sınavda sabit yapı / yerel lojistik | %56,82 / %57,82 |
| İkinci ailede yapısal gelişim (8 kopya toplamı) | 128 öneri → 12 birleşme → 54 eleme → 62 kalıcı hücre |

**Karar.** Kaynağa bağlı kısa geçmiş, hızlı konum değişiminde faydalı. T20 adayı yazılı kabul şartını karşılamadığı için T19 korundu. Daha az karmaşık yöntemler güçlü rakipler. Dinamik yapının sabite genel üstünlüğü veya üç boyutlu yerleşimin avantajı kanıtlanmadı.

![AVUL 5A T19 işlevsel mimarisi](mimari.svg)

![Son bağımsız sınavda kaynak hareketi ve yapı değişimi](bulgular.svg)

## Okuma ve tekrar

- [SONUC.md](SONUC.md) — 20 deneyin toplu bilimsel sonuçları ve sınırlar.
- [olcumler.json](olcumler.json) — yalnız toplulaştırılmış ölçümler.
- [KAYNAKLAR.md](KAYNAKLAR.md) — birincil çalışmalar ve üç depo arasındaki ilişki.
- [TEKRAR.md](TEKRAR.md) — aynı açık çekirdekten başlayarak CPU üzerinde eğitim ve sınama.
- [T00 planı](PLAN_T00.md), [T01](T01/PLAN.md)–[T20](T20/PLAN.md) — tarihsel ölçüm planları; programların karar koşulları bunlarla birlikte korunur.
- [Dış ağ](plastic.py), [donmuş çekirdek okuyucusu](core.py), [seçici izler ve T00](nursery.py), [T19 bütünleşmesi](t19.py), [T20 sınavı](t20.py), [bağımsız denetim](T20/audit.py), [yapı denetimi](T20/structure.py).

T00'da 18 olası ön-eylem görünümündeki çekirdek çıktıları önceden hesaplanır. Sonraki adaylar aynı öğrenci soyundan ilerler. Sekiz başlangıç araştırma tekrarıdır, tek bir büyük ağ olarak toplanmaz. Deney ortamı iki su kaynağıyla sınırlı sentetik bir odadır; su artışı oranı seçimin ardından su kazanılan adımların yüzdesini ifade eder. Gizli su sonuçları, doğru kaynak kimliği ve çevre sınıfı karar vericiye verilmez.

## Sonraki araştırma

1. Aynı kaynağın farklı görünümlerini ortak hücrede, çelişkili örüntüleri ayrı hücrelerde tutabilmek.
2. Kaynakların güvenilirliği değiştiğinde kısa süreli yanıltma ile kalıcı değişimi sonuçlardan ayırmak.
3. Yeni nöron önerilerinin üst sınıra dolmasını engellemek; aynı gözlem, bellek ve hesap bütçesinde sabit ve basit rakiplerle karşılaştırmak.
4. Dil eklemeden önce daha zengin, açık uçlu bir çevrede algı-eylem-hafıza döngüsünü sınamak.

Bu çalışma duygu, bilinç, doğal dil yeteneği, gerçek dünyada yaşam veya enerji tasarrufu iddia etmez. Mimari ilkesi ve lisans için [ana depo](../../README.md) ve [lisans](../../LICENSE.md) geçerlidir. Dibekgoz kaynağının koşulları ayrıca [DIBEKGOZ_LICENSE.md](DIBEKGOZ_LICENSE.md) içinde korunmuştur.

### English abstract

AVUL 5A investigates pre-linguistic adaptive structural learning in a restricted synthetic two-source decision task. Eight independent lineages share a frozen, publicly available Dibekgoz kernel. Agents learn from chosen-action outcomes; their outer networks can propose, merge, reject and retain local units. Across 20 sequential CPU rounds, 12 candidates were accepted and eight rolled back. The retained T19 improved the earlier three-task mean from 71.81% to 76.99%, while a simple TITAN damping baseline obtained 78.58%. In a separate movement test, T19 gained 3.61 percentage points over its predecessor when sources switched locations every two steps, but lost 1.01 points with stationary sources. The independent average gain (1.60 points) did not meet the predeclared two-point threshold; a local logistic baseline was stronger. These results establish a limited, conditional benefit of source-bound memory, not general intelligence, energy efficiency or a proven advantage of three-dimensional layouts. The code, historical plans and aggregate metrics support fresh CPU reproduction without publishing the trained AVUL checkpoint or raw logs.
