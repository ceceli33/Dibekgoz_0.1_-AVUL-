# AVUL 5A · 28 Aralık 2026 · Son değerlendirme
Mustafa Akbaş · CPU araştırması · T00 kurulum, 20/20 deney, 12 kabul, 8 geri dönüş.

**Ana sonuç.** Kaynak yer değiştirdiğinde o kaynağa ait güven izini görüntü hücresinde tutmak işe yaradı. Duran kaynakta kazanç yok. İhtiyaca göre kurulan yapının eş bütçeli sabitten daha isabetli olduğu kanıtlanmadı. Dolayısıyla asıl bulgu, konumla kaynağın birbirinden ayrılmasıdır.

## Ne öğrendi?
İki taraftan birini seçiyor. İşaret ve bazı deneylerde 16 bitlik bozulmuş bir görünüm var. Su geldikten sonra yalnız seçilen taraftaki sonucu görür. Su oranı, seçimin ardından su alınan adımların yüzdesidir. Damga, yer, yön ve ödülün gerçek ilişkisi değerlendirme ortamında. Algı biçimini, seçenekleri, eşikleri ve öğrenme kurallarını ekip tasarladı. Model örneklerin yönünü, hücre merkezlerini, güveni ve bazı bağlantıları seçili deneyimle öğrendi. T19 hareketli durumda birbiriyle çelişen yönleri ayrı saklıyor. Üç boyutlu serbest büyüme, duygu, dil, doğal ortamda hayatta kalma veya Transformer karşısında enerji avantajı ölçülmedi.

Gerçek Dibekgoz 005R-106-4-0'ın 97.618 parametresi ve 64 bellek yuvası korunuyor. Dar oda için 18 donmuş çekirdek değerlendirmesi tabloya alınır. Her adımda çekirdek yeniden koşturulmaz. QHM seçici geçmiş ilkesi ve TITAN sönümü kullanıldı. Qwen dil modeli veya QHM ağırlıkları taşınmadı. Tüm ağın çekirdeğe nedensel bağımlılığı bu sınavdan çıkmaz.

## Başlangıç ve son
Yeni çekilişler, sekiz eğitim kökü. İlk üç satırın ortalaması birincil eski görevdir. İki modelde de görsel doku veya ek işaret yok. Yüzde sonuçları [final20.py](final20.py) yeniden üretir. Toplu kamuya açık değerler [olcumler.json](olcumler.json) dosyasındadır.

| Oda | T00 | T19 | Yalın TITAN |
|---|---:|---:|---:|
| Sabit |75,24|78,98|79,69|
| Geçici değişim |72,75|77,86|78,52|
| Kalıcı değişim |67,43|74,15|77,54|
| Üçü eşit |71,81|76,99|78,58|
| Rastgele |50,00|50,42|50,34|

Ortalama +5,18 puan, 5/8 kök. Öncü %72,27 → %79,56. Yalın sönüm daha iyi. İkinci dokuların hareketli sınavında T00 doğal kısıtlı girdisiyle %49,40 aldı. T19 %56,38. Burada gözlemler farklı, mimari etkisi tek başına çıkarılamaz.

## T20 sınavı ve çürütme deneyi
T19 ağırlıkları baştan kilitliydi. İkinci ailede 4 adımda bir yer değişti. Her iki yön doğru, her ikisi ters ve biri ters koşullarının ortalamasında T16 %52,82, T19 %56,38, eş sınırlı sabit yapı %56,13, ortak oy %55,09, yerel lojistik %56,58, yeni seyrek T20 %56,59 ve tam yedi katsayılı okuma %56,75 aldı. T20'nin %56,59 ile farkı sadece +0,21 puan, 4/8. +1 ve 7/8 şartına ve öncü korumasına takıldı. T19 kararı korundu. Reddedilen aday özel olarak saklandı.

Bağımsız denetçi başka hızlar kullandı. En önemli bulgu T19 oranının görece sabit kalması ve T16'nın sık harekette gerilemesidir.

| Değişme aralığı | T16 | T19 | Fark (puan) |
|---|---:|---:|---:|
| Hareketsiz |58,30|57,28|−1,01|
| 11 adım |55,83|57,19|+1,36|
| 5 adım |54,59|57,04|+2,46|
| 2 adım |53,40|57,00|+3,61|
| Ortalama |55,53|57,13|+1,60|

Bağımsız sınav +2 puanı geçmedi. Sabit %56,82 ve yerel lojistik %57,82. Yerel lojistik sekiz kökün sekizinde T19'u geçti. Her kolda 196.608 karar ama sekiz bağımsız kök var. Aynalar ve aynı kurayı kullanan kollar yeni örnek sayılmadı. Yeni dünyalar tanıdık merkezlerden çekildi. Sınav sonrası adaya yeni bir ağırlık seçilmedi.

## Hesaplama yapısındaki değişiklik
Öncüde T00 kurulum eğitimi sonrası 29 katsayı, T19 dış sayacı 331. Bunlar eşdeğer kayan noktalı ağırlıklar değil. 15 yerel hücrenin her biri 16 merkez biti ve sayaçtan türetilen yön puanıyla sayıldı, kullanılmayan 5 eski katsayı dahil. Öncü dış durum 28.754 → 40.111 bayt. Son sıkıştırılmış dış durum 9.645 bayt. Donmuş çekirdek dosyası 384.159 bayt. Bunlar RAM veya tam arşiv boyutu değildir. Kök başına kayıtta 56.320 eğitim etkileşimi. Geri dönülen adayların harcaması bu sayıya eklenmedi. T20 kodunun yeniden ürettiği yerel sonuç tablosunda kol süreleri ve süreç belleği bulunur. Bu ölçüler enerji tüketimi sayılmaz.

Sekiz kökte T14'ten 58 hücre kaldı. T19 ikinci ailede 128 geçici hücre oluşturdu, 12 birleşme ve 54 elemeden sonra 62 yeni hücre kaldı. 120 etkin görsel hücre sekiz ayrı kopyanın toplamı. Her kopya 13–16 kullanıyor. Tüm geçici havuzlar tavana ulaştı. Doğum bütçesi ve birleştirme yöntemleri elle tasarlandı. Kalıcılaşma, ayrılan ileri gözlemlerde olasılık hatası azalınca gerçekleşti. Bağımsız gürültü kontrolünde bir yanlış kalıcılaşma görüldü. Eski ve yeni kapsamanın kesişmesi yeni alanın %1,23'ü, eski hücreye öncelik tanındı. Ham bankalar geri alma için tutuldu. Sayım [T20/structure.py](T20/structure.py) ile yeniden sınanabilir.

## Turlar
|Tur|Karar|Temel kanıt|
|---|---|---|
|01|Kabul|Simetrik okuma %65,59 → %75,24.|
|02|Kabul|Bit işareti %54,50 → %60,03. Gürültüde 5/8 büyüme.|
|03|Kabul|23 duyu hücresi 9 oldu. Başarısız bir sıkıştırma geri alındı.|
|04|Geri al|Yararlı ortamda sadece 1/8 büyüdü.|
|05|Geri al|Olasılık hatası azalsa da davranış eşiği geçilmedi.|
|06|Kabul|Ortak ilişki izi +5,46 puan. Sabitle aynı.|
|07|Kabul|Ters yönlü veya tek taraflı değişimde yerel iz +3,77 puan.|
|08|Kabul|Deneme zamanı %57,03 → %57,69. Açgözlü rakip daha iyi.|
|09|Geri al|İki zaman ölçeği ilk 32 adımda −0,44 puan.|
|10|Geri al|Damga eşleme +1,93 puan, sınır +2.|
|11|Kabul|Tek eğim +2,57 puan. Kısa bozulma sırasında −10,13.|
|12|Kabul|Uzun terslikte son 16 adım +12,77. Temizde −1,52.|
|13|Geri al|Doku +2,54, şart +4. Doku yokken belirgin zarar.|
|14|Kabul|67 adaydan 58 doğrulandı. Tam havuz geri yüklendi.|
|15|Kabul|Yakın ters +18,25, yakın doğru kontrolde −10,06.|
|16|Kabul|Hareketli tek terste hücre belleği taraf belleğine +3,98.|
|17|Geri al|Ek doku +0,96 ve 5/8.|
|18|Geri al|Yeni yönlerde +1,76, iki ters durumda −3,92.|
|19|Kabul|Hareketli üç koşul +2,96, 8/8. Sabit rakibe fark küçük.|
|20|Geri al|Ek okuma +0,21, 4/8. T19 geri yüklendi.|

## Kanıt ve yeniden inceleme

T00–T20 planları ve CPU deney kaynakları bu dizindedir. [Tekrar kılavuzu](TEKRAR.md) kamuya açık ve sabitlenmiş özgün Dibekgoz çekirdeğinden yeni ağırlıklarla deney zincirini yeniden üretir. AVUL ağırlıkları, ham günlükler ve devam paketleri bu yayında bulunmaz. T20 kodunda t16 adlı kol, T19 öncesi durumla eşleşir; final20.py orijinal T16 ile üç akışın karar eşliğini kontrol eder.

Yukarıdaki sonuçlar ilk araştırma koşusunun toplulaştırılmış ölçümleridir. Kararlar her turun planına göre verildi. Bazı kolların bütçeleri yalnız etkileşim sayısında eşittir; maliyet ve kapasite tam eşleşmeyebilir. T20'nin bağımsız sınavı tanıdık doku adreslerinde yeni hareket ve ödül akışlarını inceler. Dinamik yapının sabit ve basit yöntemleri geçmesi bir sonraki araştırma sorusudur.

[Bibliyografya ve kaynak sürümleri](KAYNAKLAR.md)
