# T131–T140 · Bir anıya ne zaman itiraz edilmeli?

[AVUL](../../../README.md) · [On kayıt](../../../arsiv/0101-0200/0131-0140.md) · [Plan](PLAN.md) · [Ek kontrol](EK_KONTROL.md) · [Ölçümler](sonuclar/) · [Kod](kod/)

**T140 beş koşuldan dördünü geçti. Kabul edilen sürüm T90.** Bütün duyular sekiz tur aynı yanlış cevabı önerdiğinde eylemin sonucu bağımsız kalırsa 80 sabit kaydın tamamı korundu. Sonuç da aynı yanlışı onaylarsa 69 kayıt bozuldu. Bu 69 kayıt en sonunda doğruya dönse de ilk hasarı saydık.

![Sekiz turluk yanıltmada tek başına duyusal hata sıfır, ortak hata 69 anıyı bozdu.](../../../belgeler/t140.svg)

## Yöntem

On rakamın bilinen adresleriyle çalıştık. Bir adresin ilk anlamı biliniyor. Beş adres, 64 turun 33–48. turları arasında anlam değiştiriyor. Başlangıçtaki 16 tur alışma süresi. Geriye her başlangıç için 480 karar kalıyor. İki temel okuma ses ve el yazısı. Üçüncü okumayı web simgesi, Türkçe metin veya kamera arasından seçiyoruz. Kamera el yazısı galerisini kullanıyor. Deney, kayıtlı içeriklerin benzetim içinde tekrar sunulmasıyla yürütüldü. Yeni kişiyi tanıma ve canlı aygıt başarısı ölçülmedi.

Sekiz ikili görevde hangi eylemin sonuç verdiği öğreniliyor. Güven, birlikte hata yapma ve denemeden yanıt alma olasılığı güncelleniyor. Bu tahminlerden duyu ve soru seçen kuralları araştırmacılar yazdı. Öğrenciye gerçek hedef, hata türü ve ileride gelecek sonuç verilmedi. Aynı eylem birkaç anlamla uyumlu olabilir.

<a name="t131"></a>
### T131 · Önceki deney

[T130'un](../T121-T130/SONUC.md) 96.000 karşılaştırması ve son kabul kararı doğrulandı. [Geçiş özeti](sonuclar/T131.json) yalnızca önceki sonucun denetimidir.

<a name="t132"></a>
### T132 · Güven

[İki hızla öğrenen güven ağı](kod/guven.md), durağan koşulda [7.799/8.192](sonuclar/T132.json) doğru eylem verdi. Birikimli sayaç 7.806 doğru verdi. İki hız kullanmak tek başına daha iyi sonuç sağlamadı.

<a name="t133"></a>
### T133 · Yanıltıcı geri bildirim

Güvenilir kaynaklar yer değiştirince ilk 128 kararda ağ %86,82, birikimli sayaç %4,54 ve yalnız hızlı öğrenen kol %87,70 doğruluk gösterdi. [Ortak sapmada](sonuclar/T133.json) gözlenen ödül %99,83 iken gerçek doğru sayısı 14/8.192 oldu. Model gördüğü sonuçla uyumu öğreniyor.

<a name="t134"></a>
### T134 · Birlikte yanılan duyular

Üç kopya olduğunda [96 gerçek bağın 96’sı](sonuclar/T134.json) bulundu. Dış sonuç da aynı hatayı yapınca bu sayı sıfıra indi ve 17 sahte bağ oluştu. [Ortaklık ölçümü](kod/ortak.md) nedensel bağımsızlığı kanıtlamaz.

<a name="t135"></a>
### T135 · Kopyaların ağırlığı

Üç kopyanın toplam etkisini yaklaşık bir oya indirmek [16.384 kararda](sonuclar/T135.json) doğru sayısını 12.816'dan 15.407'ye çıkardı. Çok seyrek yanılan bir kaynağın kopyalarını azaltmak ise 95 doğru kaybettirdi.

<a name="t136"></a>
### T136 · Geçici hipokampüs

Her adres için bir etkin yanıt, bir yedek ve iki geçici aday saklandı. En az altı net destek ve iki puan fark istendi. [729 dizide](sonuclar/T136.json) erken yazma olmadı. 60 ara kayıtta devam eşleşti. Tam geçici bellek 300 bayt tuttu.

<a name="t137"></a>
### T137 · Ortak hatanın süresi

[Bağımsız hatada](sonuclar/T137.json) 1.024 temiz geçiş oldu. Dört tur süren ortak hatada değişim grubunda 882 temiz geçiş, ayrı sabit grupta 263 hasar görüldü. [İki adayın katkısı](kod/gecici.md) ayrıca ölçüldü.

<a name="t138"></a>
### T138 · Ek soru ve duyu seçimi

[Dört geliştirme başlangıcında](sonuclar/T138.json) üç ortam da geçti. 5.760 ilk adayın 5.228’i doğruydu. İki seçimi de rastgele yapan kol 4.943 doğru verdi. Her olayda aynı okuma ve deneme sınırları uygulandı.

<a name="t139"></a>
### T139 · Parçaları ayırma

[11 yöntem ve dört ayrı başlangıçta](sonuclar/T139.json) eylem eğitimi 319/320 eşleşti. Ortak yanıltmada sabit adreslerin 19/20’si zarar gördü. İki yöntem eklendiğinde veya çıkarıldığında etkileri birbirine eklenemez. Güven ve ortaklık hem duyuyu seçerken hem oy verirken kullanılır.

<a name="t140"></a>
### T140 · Ayrılmış 16 başlangıç

[Her koşulda](sonuclar/T140.json) 7.680 ilk karar, 80 değişen ve 80 sabit adres dizisi var. Koşullar aynı başlangıçları paylaşıyor. İlk aday, ödül görülmeden seçiliyor. Değişim ve dönüş sırasıyla 48. ve 64. turdaki kalıcı cevabı, hasar da en az bir kez yanlış yazılan sabit adresi sayıyor.

| Ortam | İlk doğru | Rastgele | Değişim | Dönüş | Hasar |
|---|---:|---:|---:|---:|---:|
| Bağımsız | 7.268 | 6.928 | 78 | 79 | 0 |
| Kopya | 6.973 | 6.310 | 77 | 80 | 0 |
| Güven değişir | 6.623 | 6.230 | 73 | 80 | 0 |
| Duyular yanıltılır | 6.358 | 5.774 | 78 | 79 | 0 |
| Ödül de yanıltılır | 6.363 | 5.772 | 78 | 78 | 69 |

Her ortamda ilk adayın rastgele kola farkı en az iki yüzde puan, değişim ve dönüş doğrusu en az 56/80, hasar en çok 4/80 olmalıydı. Kamera her dört olayda en çok bir kez kullanılabiliyordu. Alışma dahil 51.200 olayda 11.255 kamera okuması yapıldı. 400 noktada ölçülen sıkıştırılmış durum 6.926–7.070 bayttı. Üst sınır 8.192 bayt. Kod, çalışma belleği ve günlükler bu ölçüme girmez.

- **İlk aday** 33.585/38.400 doğru (%87,46). Başlangıç anlamını her zaman söylemek 32.000 doğru (%83,33) verdi. Sabit güven 0,75 ve etkin ortaklık indirimi 34.184 doğru (%89,02) verdi. Öğrenilen güven bu ölçümde geride kaldı.
- **Belleğe itiraz** eski cevabın farklı bir eylem beklediği durumda yeni adayın olumlu sonuç almasıdır. 7.396 hatalı bellek okumasının 5.441’ine isabetli itiraz geldi. Ayrıca 597 yanlış alarm, 833 kalıcı onarım ve 69 sağlamdan yanlışa geçiş oldu. Aynı kayıt tekrar sorgulanabilir.
- **Kalıcı yanıt** güncelleme sonrasında 31.768 kez doğruydu. Bu, ilk anlamı koruyan yöntemin 232 gerisinde. İlk olumlu sonuçta yazma %96,09 doğruya ulaştı ancak 400 sabit dizinin 139’unu bozdu.

### Sonucu gördükten sonra iki ek sınama

[Üç kopya](kod/ikiz.py) aynı altı seçilmiş gözlemi aldı. Gerçekten 1’den 5’e geçiş ile 1 doğru kalırken 5’in hatalı biçimde onaylanması tüm adımlarda aynı kayıtları üretti. İkisi de 5 yazdı. Bağımsız sonuç alan kopya 1’i korudu.

[16 yeni başlangıçta](kod/sure.py) aynı adrese en az dokuz ziyarete yayılan desteği beklemek, sekiz turluk ortak yanıltmada 64/80 hasarı 0/80’e indirdi. Ortanca öğrenme süresi 8’den 10 ziyarete çıktı. Yanıltma 12 tur sürünce 77/80 hasar görüldü. Bu ek kural T140 kararına girmedi.

## Tekrar

Kayıtlı sayılardan kararları doğrulamak için bu dizinde `python3 -B dogrula.py` yeterlidir. T132–T137 benzetimlerini tek tek çalıştırmak için [kod](kod/) dizininde `python3 -B guven.py`, `python3 -B ortak.py` ve `python3 -B gecici.py` komutlarını kullanın.

Tam tekrar için yeni bir depo kopyasında aşağıdaki komutları bu dizinden çalıştırın. İlk iki komut bağımlılıkları ve [açık galeri kaynaklarını](../T111-T120/SONUC.md) alır. Son komut CPU üzerinde çalışır. Ham günlükler ve örnek durum yerelde üretilir. Daha önce üretilen sonuçların üzerine yazılmaz.

```sh
python3 -m pip install -r requirements.txt
python3 -B ../T111-T120/kod/ornek_uret.py
sh tekrar.sh
```

[Çapraz sayım](kod/capraz140.py) birleşik üç turdaki 71.680 günlük satırından 53.760 kararı puanlar. [Özet karşılaştırması](kod/ozet.py) T132–T140 sayılarını yayımlanan dosyalarla karşılaştırır. Ortam sürümleri sıkıştırılmış kayıt boyutunu etkileyebilir.
