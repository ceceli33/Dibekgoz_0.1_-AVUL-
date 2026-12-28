# Sıkılma gerçekten seçimi etkiliyor mu?

**Evet. En belirgin etkisi, iki kaynağın puanı birbirine yakınken görülüyor.** Davranışı değiştirmek ölçülebilir bir özellik. Su bulmaya yarayıp yaramadığını ayrıca karşılaştırmak gerekir.

## 16.384 gerçek simülasyon kararında tek adımlık müdahale

Sekiz öğrenci kopyasının her birini yeni bir karma akışta 2.048 adım çalıştırdım. Her karardan hemen önce aynı durum, puanlar, öğrenilmiş ağırlıklar ve rastgele sayıyla iki ayrı karşılaştırma yaptım. İlkinde yalnız sıkılma girdisini en düşük ve en yüksek değere aldım. İkincisinde, doğal girdiyle çalışan sistemin sinyaller arasındaki bağlantılarını yalnız o adımda kapattım. Kopyaların sonuçlarını sonraki adıma taşımadım.

| Puan farkı | Karar | Doğal keşif | Sıkılma 0 ve 1 arasında değişen seçim | Bağlantılar kesilince değişen seçim |
|---|---:|---:|---:|---:|
| Tüm kararlar | 16.384 | 1.097 | 113 | 72 |
| 0,10'dan küçük | 7.556 | 1.029 | 106 | 69 |
| 0,40 ve üzeri | 5.302 | 3 | 1 | 0 |

Son iki satır seçilmiş alt gruplardır. Keşif, puanı yüksek olan tercihin veya eşitlikte seçilen ilk tercihin tersine gitmektir. Bağlantıları bir an kesmek, geçmiş etkilerini sıfırlamaz. Deneyin tamamında kapatmak başka bir sorudur.

## Eşit koşullarda altı ayrı girdi

Altı iç değeri 0,5'ten başlattım. Bir girdiyi 0 veya 1'de, diğerlerini 0,5'te tuttum. Puan farkı 0,05 ve alternatifin yaş göstergesi 0,5. Öğrenmeyi kapattım. Tabloda girdiyi 0'dan 1'e yükseltmenin keşif olasılığına etkisi yüzde puan cinsinden yer alıyor.

| Girdi | İlk adım | 128. adım |
|---|---:|---:|
| İhtiyaç | −1,79 | −12,22 |
| Sıkılma | +1,07 | +9,82 |
| Merak | +1,93 | +7,28 |
| Odak | −1,14 | −5,76 |
| Güven | −0,42 | −3,41 |
| Yorgunluk | −0,75 | −14,29 |

Bu yönler başlangıç tasarımından geliyor. Sistem altı değişkenin anlamını kendi keşfetmedi. Sıkılma için tek bir açma eşiği yok. Etki birikerek seçim olasılığını değiştiriyor.

## Nerede aksayabilir?

- **Yüksek puan farkı keşfi bastırıyor.** İkinci bir sabit girdi sınamasında su 4/8, alternatif yaşı 0,5, iki hata ortalaması 0,25 ve önceki keşif girdisi 0 tutuldu. Sıkılma girdisi 0'dan 1'e yükselince 128. adımda keşif olasılığı, puan farkı 0,05 iken %11,15'ten %29,38'e, fark 0,45 iken %0,075'ten %0,269'a çıktı. Bu davranış doğru tahminde kazancı koruyabilir, yanlış tahminde düzeltmeyi geciktirebilir.
- **Doyma var.** Su 8/8 ve puan farkı 0,05 iken sıkılma girdisinin 0,90, 0,95 ve 1 değerleri aynı %43,63 düzeyine geldi. İç değer üst sınıra dayandığında ek uyarının etkisi kayboluyor.
- **Kısa ödül yanılabilir.** Öğrenme kuralı o kararın sonucunu yakın geçmiş ortalamasıyla karşılaştırıyor. Ödülsüz keşif sonradan başka seçimleri iyileştirirse o kazanç ilk keşfe açıkça geri yazılmıyor. Yorgunluk girdisi de gerçek işlem maliyetini değil, önceki adımda keşif yapılıp yapılmadığını izliyor.

Bir sonraki ayrıştırıcı deneyde önce yüksek doğrulukla öğrenilen seçenek yerini sessizce diğerine bıraksın. İlk yeniden deneme süresi ve sonraki kazanım ölçülsün. Aynı anda seçeneklerin hiç değişmediği ikizde gereksiz keşif bedeli kayda girsin.

## Yeniden çalıştırma

`python3 -B red80.py --bench` sabit girdi sınamalarını üretir. Ana paketteki T70 hazırlığı ve ortam değişkeni ile `python3 -B red80.py` aynı sekiz karma akışı da çalıştırır. Tohumlar 185710001–185710008. Sonuçlar `denetim.json` içindedir. Bütün yüzdeler simülasyona aittir.
