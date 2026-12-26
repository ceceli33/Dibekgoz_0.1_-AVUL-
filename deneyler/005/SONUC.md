# AVUL 005 · Ağ gizli işlem sırasını buldu mu?

[Deney planı ve 14 ölçüt](README.md) · [Kod](avul005.py) · [Toplu sonuçlar](sonuc.json) · [Denetim](denetim.py) · [Ek kontroller](ek_kontrol.py)

**Ağ, sekiz gürültülü gösterimden sonra 128 gizli işlem sırasının 103’ünü doğru bulup kabul etti.** Üç adımda 32 yolun 30’unu, dört adımda ise yalnızca 9’unu çözdü. Kendi seçtiği sorularla sekiz yanlış kabulü geri çekti. Bu sırada dört doğru sıradan da vazgeçti. Yanlış bağlantının nasıl değiştirileceğini öğrenme yeteneği bu sürümde yoktu.

Önceden belirlenen 14 pilot ölçütün taramada **7’si**, doğrulamada **8’i** geçti. 005-D’de yol keşfi, karmaşık yollar, rastgele örneklemeyi geçme ve yabancı işlemleri reddetme ölçütleri sağlandı. Tam taramaya yaklaşma, yakın kuralları ayırma ve soru seçimi ölçütleri sağlanmadı. Her panelde sekiz ayrı başlangıç kullanıldı. Aşağıdaki sonuçlar doğrulama paneline aittir. Bağımsız tekrar birimi başlangıçtır. Aynı dünyadaki sorular ortak hareketleri paylaşır.

![AVUL 005-D doğrulaması. Gizli yol uzunluğuna göre doğru kabul sayısı ve dört ek sorunun doğru ve yanlış kabullere etkisi](../../belgeler/005_kesif.svg)

## 005-D · Uzun yollarda ne değişti?

Her işaret bir işlem sırasını temsil eder. Öğrenci altı temel hareketin 24 adresi nasıl değiştirdiğini önce ayrı ayrı öğrenir. Sonra yalnızca ilk ve son görüntüleri görür. Son görüntüde beş hedeften bir veya ikisi yanlıştır. Öğrenci hangi hareketlerin hangi sırayla kullanıldığını, kaç adım gerektiğini ve tekrarları çıkarır. Kod dört seçim kapısı, her kapıda altı hareket ve bir boş geçiş sağlar. Ana öğrenciye hazır yol listesi verilmez.

Bir, iki, dört ve sekiz gösterimden sonra doğru bulunup kabul edilen yol sayısı sırasıyla **21, 75, 93 ve 103** oldu. Sekiz gösterimde kalan 25 yol reddedildi. Her yol 24 yeni soruyla sınandı. Tam isabet için beş hedefin tamamı doğru olmalıdır. F1 bulunan doğru hedeflerin payıdır. Retler iki ölçümde de sıfır sayılır.

| Adım | Doğru yol ve kabul | Yeni sorularda tam isabet | F1 |
|---|---:|---:|---:|
| 1 | 32/32 | 734/768 | 0,9911 |
| 2 | 32/32 | 724/768 | 0,9859 |
| 3 | 30/32 | 694/768 | 0,9297 |
| 4 | 9/32 | 154/768 | 0,2651 |
| **Toplam** | **103/128** | **2.306/3.072** | **0,7930** |

Tekrarlı 48 yolun 33’ü doğru bulunup kabul edildi. Dört adımlı görevde önceden belirlenen %25 eşiği %28,13 ile geçildi. Yine de kaçırılan 25 yolun **23’ü dört adımlıydı**. Tarama panelinde de benzer bir düşüş görüldü. Üç adımda 31/32 olan başarı dört adımda 11/32’ye indi.

| Aynı sınavda karşılaştırma | Doğru yol ve kabul | F1 |
|---|---:|---:|
| Gösterimlerde girdi ve sonuç eşleşmesi bozuldu | 0/128 | 0,0000 |
| Kapılar güncellenmedi | 12/128 | 0,0938 |
| 128 rastgele yol denendi | 56/128 | 0,4314 |
| **Öğrenen kapılar** | **103/128** | **0,7930** |
| 1.554 olası yolun tamamı tarandı | 128/128 | 0,9859 |

Öğrenen kapılar rastgele örneklemeyi sekiz başlangıcın tamamında geçti. Tam tarama ise 19,29 F1 puanı öndeydi. İzin verilen fark 10 puandı. İşlem maliyetleri eşitlenmedi. Bu karşılaştırma hız veya enerji kazancı göstermez.

## 005-D · Soru seçimi hataları düzeltti mi?

Öğrenci 64 rastgele işaretin ve dört kapıyı aşan 32 beş adımlı işaretin tamamını reddetti. **Yakın kural** sınamasında ise bilinen üç adımlı bir yolun yalnızca iki adresinin hedefleri yer değiştirdi. Öğrenci bu 32 işaretten 27’sindeki değişikliği başlangıçta gözden kaçırdı. Yanlış kabul oranı %84,38 oldu. Üst sınır %20 idi.

İlk kabulden sonra iki ayrı yöntem dörder ek soru sordu. Öğrenen yöntem, önceki gösterimlerde sonucu sık sık eksik kalan adresleri ayırt etmeye çalıştı. İki yöntem de dört soruyu yanıtları görmeden seçti. Kod, ek kanıtla yalnızca ilk kabulü geri çekebiliyordu.

| Karar | Yakın kuralda yanlış kabul | Doğru yol ve kabul | Bilinen yollarda eksiksiz cevap |
|---|---:|---:|---:|
| İlk karar | 27/32 | 103/128 | 2.306/3.072 |
| Dört rastgele soru sonrası | 24/32 | 98/128 | 2.257/3.072 |
| Öğrencinin seçtiği dört soru sonrası | 19/32 | 99/128 | 2.269/3.072 |

Öğrenci kendi sorularıyla sekiz, rastgele sorularla üç yanlış kabulü geri çekti. Fark 15,63 yüzde puandı. İyileşme yalnızca **4/8** başlangıçta görüldü. Diğer dördünde eşitlik vardı. Önceden aranan 6/8 üstünlük sağlanmadı.

İki adresin değişmesi her girdinin çıktısını değiştirmez. Gerçek cevabın eski kuraldan ayrıldığı **249 yeni sorunun hiçbirinde** eksiksiz doğru çıktı üretilemedi. Bu sayı hem ilk kararda hem iki ek soru kolunda sıfır kaldı. Yanlış kabullerin azalması doğru bağlantının öğrenildiğini göstermiyor.

## 005-A, B ve C · Bellek ve aktarım

| Bölüm | Geçen ölçütler | Geçmeyen ölçütler |
|---|---|---|
| **A · Seçici kayıt** | Gözlemlerin %32,03’ünü kullanarak 1.152 adresin 1.144’ünü doğru öğrendi. Aynı sayıda rastgele kayıttan 3,47 puan öndeydi. | İki gözlemin uyumuna göre seçim %99,65 adres isabeti aldı. Öğrenen seçici %99,31’de kaldı. |
| **B · Bağlantılar** | Ortalama bağ sayısı 183,0’dan 49,4’e indi ve 183,0’a döndü. Kaybolan 1.051 gerçek ek bağın tümü yeni gözlemlerle yeniden kuruldu. Budamasız kola göre bağ × tur maliyeti %39,84 azaldı. | Dönüşün ilk altı turunda F1 0,8443, budamasız kolda 0,9155 oldu. Kayıp 7,11 puanla 5 puan sınırını aştı. |
| **C · Ortak sıra** | Üç dünyadan ikişer örnekle öğrenilen sıra hedef dünyaya aktarıldı. 100/128 doğru kabul, 2.248/3.072 eksiksiz çıktı elde edildi. İşaretler kaydırıldığında doğru kabul sıfıra indi. | Tek dünyadan altı örneğe göre F1 farkı +2,15 puan, üstünlük 5/8 oldu. Gereken 3 puan ve 6/8 sağlanmadı. |

A’da yazma oranı ilk 24 gözlemde %72,66, son 24’te %5,30’du. Her aday incelendi. B ayrı bir ağda sınandı. C’de her dünyanın haritası farklıydı, işaret kimlikleri ve temel hareket kanalları hizalıydı. Bu ölçümlerden toplam RAM tüketimi, doğal dil becerisi veya genel zekâ sonucu çıkarılamaz.

## İki ek kontrol · Sonuçlar görüldükten sonra

[Ek kontrol kodu](ek_kontrol.py) aynı sekiz doğrulama dünyasını kullanır. Bu ölçümler ilk 14 karara dahil değildir.

1. **Hareketleri kusursuz bilmek yeterli mi?** Öğrenilen temel haritalar yerine doğru haritalar verilince doğru sıra ve kabul 103’ten 104’e, tam çıktı 2.306’dan 2.496’ya çıktı. 24 yol hâlâ bulunamadı. Bunların 22’si dört adımlıydı. Temel adres hataları çıktıyı bozabiliyor. Uzun sırayı bulma güçlüğü ise doğru adreslerle de sürüyor.
2. **Soru seçiminin avantajı gürültüye dayanıyor mu?** Her yöntemin seçtiği dört soru ve ilk kararları sabit tutup yalnız cevap gürültüsünü 1.000 kez yeniden ürettik. Başlangıçtaki 27 yanlış kabulden geri çekilenlerin ortalaması öğrencinin seçimiyle **8,505**, rastgele seçimle **8,698** oldu. Doğrulama koşusundaki 8’e karşı 3 avantajı tekrarlanmadı. Bu tekrarlar aynı dünyaların gürültü duyarlılığını ölçer.

## 006’ya taşınan soru

Öğrenci, eski kuraldan ayrılan bağlantının yerini bulabilir mi? Yeni kanıtla bu bağı değiştirirken eski becerilerini koruyabilir mi? 006’da ilk kabulü geri çekme, bağlantıyı onarma ve farklı bir girdide doğru sonucu üretme ayrı ayrı ölçülmeli.

[Toplu veriler](sonuc.json) iki panelin sonuçlarını içerir. [Denetim koduyla](denetim.py) sentetik dünyalar yeniden üretilebilir. Yerel tekrarda 16 başlangıcın 22 ölçüm grubu ve iki panelin sonuçları Colab koşusuyla birebir eşleşti.
