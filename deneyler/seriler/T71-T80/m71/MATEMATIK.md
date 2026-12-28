# T71–T80 için bağımsız matematik kontrolü

## Basit bir değişiklik de kazandırıyor mu?

T70 her 16 kararda bir kere düşük puan verdiği seçeneğe geçiyor. Yalnızca bu zorlamayı kaldırdım. Başka iç sinyal eklemedim. İki yöntemi aynı sekiz karma akışta, her birinde 2.048 kararla sınadım. Her çift aynı başlangıç dosyasını ve dış ortam akışını kullandı. Seçim değişince sonraki öğrenme yolu da doğal olarak değişebildi.

| Ölçüm | T70 | Zorlama kapalı |
|---|---:|---:|
| Ortalama su başarısı | %61,9934 | %63,2019 |
| Ortalama Brier hatası, küçüğü iyi | 0,188856 | 0,189721 |
| Akış başına zorunlu geçiş | 128 | 0 |

Zorlamayı kapatmak suyu sekiz akışın sekizinde artırdı. Fark ortalama +1,2085 yüzde puanı, aralık +0,293 ile +2,148 puan. Tahmin hatası ortalamada biraz büyüdü. Düşük puanlı seçeneğe zorunlu geçişin sıfırlanması, seçilen tarafın hep aynı kaldığı anlamına gelmez.

Bu sekiz kısa akış bir teşhis deneyidir. Sonuçtan kalıcı üstünlük veya her koşulda keşfi kapatma kararı çıkarılamaz. Ama yeni denetleyici yalnız T70'i yenerse, kazancı daha az zorlama tek başına açıklayabilir. Adayı zorlamasız seçimle, aynı sayıda geçişi farklı zamanlara dağıtan basit bir yöntemle ve iç bağlantıları kapalı kendi kopyasıyla da kıyaslayın. Sıklığı önceden ayrı veride ayarlayın. Test akışı bittikten sonra ona bakarak bütçe eşlemek, ancak geriye dönük incelemede kullanılabilir.

## Sönümleme nerede işe yarar?

Fotoğrafta geçen D(t) = (1 + ωt) exp(−ωt) çarpanı için ω pozitif ve t ≥ 0 ise türev −ω²t exp(−ωt) olur. D, 1'den 0'a iner. ω = 0,6 iken 12. adımda ilk etkinin yaklaşık %0,612'si kalır. Bütün ifadeyi cos(θ) ile çarpınca sabit açıdaki son değer cos(θ)·P∞ olur. Ortak bir taban istenirse yalnız geçici kısmı açıyla çarpmak gerekir. Bu hesap bir darbenin sönmesini gösterir. Tek başına ne zaman yeni bir şey denenmesi gerektiğini belirlemez.

Bir aday tasarımında her iç değer 0 ile 1 arasında tutulabilir. Önce tüm hedefleri eski durumdan hesaplayıp sonra eşzamanlı güncelleyin.

- Hedefᵢ = kırp(bᵢ + uᵢ + Σⱼ Wᵢⱼ xⱼ, 0, 1).
- xᵢ(yeni) = (1 − αᵢ) xᵢ + αᵢ Hedefᵢ, burada 0 < αᵢ ≤ 1.
- b taban, u gözlenen sonuçtan gelen etki, W karşılıklı etki, α güncelleme hızıdır.

Sabit girdide ve her satır için Σⱼ |Wᵢⱼ| < 1 ise aynı girdiyi gören iki durum arasındaki en büyük bileşen farkı her adımda en fazla q = maxᵢ [1 − αᵢ + αᵢ Σⱼ |Wᵢⱼ|] < 1 katına iner. Kırpma mesafeyi büyütmediği için bu üst sınır geçerlidir. Sabit girdide tek denge vardır. n adım sonra fark en fazla başlangıç farkının qⁿ katıdır. Hedefin sabit olması hâlinde tek bir bileşen hedefi aşmaz. Hedef hareket edince tek tek bileşenler için bu garanti kalkar.

**Kapalı döngüde sınır** α = 1/4 ve W = 0 iken sabit girdide fark her adımda 3/4'e düşer. Girdi, x < 1/2 iken 1, diğer durumlarda 0 olsun. Bu kez x tam olarak 3/7 → 4/7 → 3/7 döngüsüne girebilir. Sönümleme varken bile kararların sürekli gidip gelmesi mümkün. Bu örnek bir matematik karşı örneğidir. AVUL'da böyle bir döngü gözlendiği iddiası taşımaz.

Ölçümlerde hedefin ne sıklıkta sınıra vurduğuna, kararların art arda değişmesine, en uzun keşifsiz süreye ve bozucu etki kalktıktan sonra toparlanma süresine de bakın. Bir iç değerin tabanı, davranışın tabanını garanti etmez. Her adımda koşullu deneme olasılığı en az p > 0 ise n adım hiç denememe olasılığı en fazla (1−p)ⁿ olur. Kesin süre sınırı için ayrıca sayaç gerekir. Bu da başlı başına bir zorlamadır ve kontrol grubunda aynı biçimde sınanmalıdır.

## Tekrarlama

T70'in hazırlanmış kök dizininde guven.py, motor.py, gate.c ve AVUL_QHM_10_Asama bulunmalı. Python, NumPy ve GCC gereklidir. Bu klasörden çalıştırın.

```sh
python3 -B policy_check.py /yol/AVUL_QHM_T61_T70 > policy.json
python3 -B damping.py > damping.json
```

policy_check.py yalnız ayrı Python sürecinde T70'in ikinci kopyasındaki 16'da 1 doğrulamasını sıfır zorlama doğrulamasıyla değiştirir. T70'in kendi karşılaştırma kolu aynı kalır. T28'in sekiz başlangıç dosyasının SHA-256 özetleri çalışma öncesi ve sonrasında karşılaştırılır. Tohumlar 154680001–154680008 aralığındadır. damping.py bağımsız matematik örneklerini sınar.

## Adayın gerçek denetimi

loop80.py içindeki step işlevi yukarıdaki şemada x yerine bağlantı teriminde x − 0,5 kullanıyor. Bu sabit kaydırma daralma hesabını değiştirmiyor. Girişler değişmezken satır başına sınırlar şöyledir.

| Sinyal | Hız α | Mutlak ağırlık toplamı | Fark çarpanı üst sınırı |
|---|---:|---:|---:|
| İhtiyaç | 0,30 | 0,21 | 0,7630 |
| Sıkılma | 0,18 | 0,63 | 0,9334 |
| Merak | 0,22 | 0,89 | 0,9758 |
| Odak | 0,25 | 0,87 | 0,9675 |
| Güven | 0,11 | 0,29 | 0,9219 |
| Yorgunluk | 0,085 | 0,30 | 0,9405 |

Genel sınır 0,9758. Aynı girdiler altında iki iç durum arasındaki en büyük mutlak fark 188 adımda 0,01'in altına iner. Bu hesap başlangıçta 1'e kadar farkı kapsar.

- 4.096 rastgele başlangıç çiftinde hesaplanan üst sınır aşılmadı. İlk durumların 24.576 bileşen hedefinden 1.657 tanesi (%6,74) kırpma sınırına geldi. Bunlar tekdüze rastgele girişlerdir, gerçek çalışma oranı ayrı ölçülmelidir.
- Tüm girdiler 0,5 iken denge de 0,5. Bu dengeden başlayıp altı girdiyi 0 veya 1 yapan 64 birleşimi 1, 12 ve 64 adım boyunca uyguladım. Sonrasında girdileri 0,5'e geri aldım. 192 denemenin her birinde tüm değerler en geç 44 adım içinde 0,5'in 0,01 yakınına döndü.
- 178 denemede en az bir bileşen geri dönüş sırasında dengenin öbür tarafına geçti. Örneğin (1, 0, 1, 1, 1, 1) girdisini 64 adım vermek merakı 0,5556 yaptı. Girdiler 0,5'e döndükten 6 adım sonra merak 0,2959'a indi. Ölçüm iki tarafta 0,00001'i aşan sapmalarla, ilk toparlanmaya kadarki zamanla sınırlı. En büyük bileşen farkı azalırken tek bir bileşen bu şekilde taşabiliyor.
- Girdiler ve durumlar 0–1 aralığında iken öğrenilebilir katsayıların her biri ilk değerinden en çok 1,5 uzaklaşıyor. Puan farkı ve yaş 0–1 ise seçim öncesi ağırlıklı toplam için güvenli dış sınırlar −22,025 ve 7,125. Lojistik seçim olasılığının matematiksel alt sınırı yaklaşık 2,72 × 10⁻¹⁰ olduğu için işe yarar bir asgari keşif sıklığı çıkarılamaz. Bu uç değere gerçekten ulaşıldığı iddia edilmiyor.
- Öğrenme kuralı doğrudan o adımın ödülünü kullanıyor. Bugünkü denemenin çok sonraki yararını hangi önceki harekete yazacağını ayrıca öğrenmiyor. İleriye dönük kazanç için değişim sonrası toplam başarıyı da ölçmek gerekir.

Kanıt yalnız step işlevinde iki kopyanın aynı girdiyi aldığı durum için geçerlidir. Gerçek seçimin sonraki girdileri ve öğrenilen katsayıları değiştirdiği bütün ajan için ayrıca davranış testi gerekir. Darbe testleri laboratuvar girdileridir. Bu köşe birleşimlerinin ortamda mutlaka görüleceği varsayılmadı.

```sh
python3 -B loop_audit.py /yol/loop80.py > loop_audit.json
```
