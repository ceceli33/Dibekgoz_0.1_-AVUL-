# T151–T160 · AVUL 0.4 öğrenirken anılarını koruyabiliyor mu?

[AVUL](../../../README.md) · [On kayıt](../../../arsiv/0101-0200/0151-0160.md) · [Plan](PLAN.md) · [Ölçümler](sonuclar/) · [Kod](kod/)

**144 yaşamın tamamında ağ hem eylem ağırlıklarını hem de öğrenme hızını belirleyen katsayılarını değiştirdi.** İlk eylemlerin 63.963/69.120'si doğruydu. 720 sabit adresin 215'i en az bir kez bozuldu. Bellek hedefini altı ortamın hiçbiri geçemedi. Kabul edilen sürüm T90.

## Ağda ne değişti?

Önceden eşlenmiş on rakamın ses, el yazısı, web simgesi ve metin izleri ortak bir koda bağlanıyor. Kamera görsel dalı paylaşıyor. Deney kayıtlı örnekler ve benzetilmiş hatalarla sınırlı. T160'ta duyu köprüsü sabit. Başlangıç adresini simülatör veriyor. Soru seçimi, ek ölçüm sınırı ve öğrenme denklemi önceden tanımlı.

Eski ağın sekiz bağlamdaki yanıtları yeni eylem katmanını başlatıyor. Yeni ağ 10 × 8 eylem bağlantısını ve 10 × 10 geri çağırma bağlantısını paralel güncelliyor. Öğrenme hızını belirleyen nöron, önceki tahminiyle sonradan gelen yanıtın farkından öğreniyor. Eylemin doğru olması aynı olayda belleğin korunduğunu garanti etmiyor.

<a name="t151"></a>
### T151 · Eski ağda ne değişiyordu?

T150'nin 92.160 olayı yeniden üretildi. 144 yaşamın tümünde kaynak güveni değişirken eylem ağı, duyu bağları ve tahmin tablosu aynı kaldı.

<a name="t152"></a>
### T152 · Duyuları birlikte okuma

128 bitin 48'i bozulduğunda 640 örnekte ortak kod 550, eşit oy 575 ve ses dalı 603 doğru verdi. Bu koşulda en iyi sonucu tek başına ses verdi.

<a name="t153"></a>
### T153 · İki dal aynı yanlışı taşırsa

Tek hatalı dalda 640/640 doğruluk, ortak birimlerin yarısı kapatıldığında 512/640'a düştü. İki dal aynı yanlışı önerince 16 birimle yalnızca 1/640 doğru kaldı.

<a name="t154"></a>
### T154 · Görsel bağlantıları güncelleme

Ses ve metnin uzlaşmasını beklemek tek hatalı metinde 240 sabit adresi korudu. İki kaynak birlikte yanıldığında 240 adresin tümü bozuldu. Gerçek değişim ve dönüş sonunda 240/240 doğruya ulaşıldı. Dönüş öncesindeki hatalar da sayıldı.

<a name="t155"></a>
### T155 · Ortak öğrenme hızı

Temiz değişimde 49.152 eylemden ortak hız nöronu 47.232, ayarlı sabit hız 46.080 doğru verdi.

<a name="t156"></a>
### T156 · Her adres için ayrı hız

Karma görevde yerel hız sabit adreslerde 1.441 hatayı önledi, değişen adreslerde 395 doğru kaybetti. Net kazanç 1.046 karardı.

<a name="t157"></a>
### T157 · Adreslerin rolleri değişince

Yerel hız 42.354, ayarlı sabit hız 43.032 doğru verdi. Önceki görevdeki avantaj rol değişiminde kayboldu.

<a name="t158"></a>
### T158 · Hızın yeni yaşama aktarılması

Geliştirmedeki 23.040 kararda öğrenen ağ 20.696, ayarlı sabit hız 20.126 ve çelişkide gecikmiş yanıt bekleyen yöntem 21.156 doğru verdi.

<a name="t159"></a>
### T159 · Önceki değişimin etkisini saklama

Dört aday arasında daha uzun iz taşıyan ve üst adımı 0,08 olan aday 16.005/17.280 doğru ile seçildi. Seçimden sonra yeni başlangıçlara geçildi.

<a name="t160"></a>
### T160 · Birleşik sınama

| Ortam | Doğru ilk eylem / 11.520 | Hasar / 120 | İki yönde doğru / 120 |
|---|---:|---:|---:|
| Olağan | 11.052 | 8 | 102 |
| Sekiz tur | 11.019 | 14 | 99 |
| On altı tur | 11.004 | 11 | 95 |
| Bir yol kopya | 10.805 | 40 | 100 |
| Seyrek yanıt | 10.667 | 23 | 101 |
| Tam kopya | 9.416 | 119 | 118 |

Her ortamda iki yönlü doğru sayısı 84 eşiğini geçti. Hasar her ortamda 6 sınırını aştı. Aynı başlangıçlarda T150'de 119 sabit adres, T160'ta 215 adres hasar gördü. T160 daha çok kamera ve ek ölçüm kullandı. İkiz dünyaların 24'ünde de aynı gözlemler aynı kararlara yol açtı.

**Öğrenme hızını yeni yaşamda değiştirmenin ek yararı belirsiz.** Aktarılan katsayıları sabit tutmak ilk katsayıları sabit tutmaya göre 5.360 ek doğru sağladı. Aktarılan katsayıları yeniden öğrenmek 281 kararı düzeltti ve 248 kararı bozdu. Net fark +33 oldu. Eşleşmiş %95 aralık −47 ile +109 arasında.

Uyum süresi dahil eylem satırı 43.457 kez, hız katsayıları 6.738 kez güncellendi. Ölçülen en büyük sıkıştırılmış kayıt 3.384 bayttı. Bu ölçüm kodu, simülatörü ve çalışma belleğini kapsamıyor.

## Ek sınama

Ayrı 24 başlangıçta ikinci, yavaş bir geri çağırma katmanı hasarı 241'den 129'a düşürdü. Altı ortamdan üçü geçti. Doğru okuma sayısı 63.651'den 57.560'a indi. Sabit okuma 57.600 doğru verdi. İlk katman bu ek okumayla onarılmadı.

## Tekrar

Hızlı denetim yalnızca Python standart kitaplığı ve toplu sayımları kullanır. Depo kökünde çalıştırın.

```sh
python3 -B deneyler/seriler/T151-T160/dogrula.py
```

Tam tekrar için temiz bir çalışma kopyasında önce [T111–T120](../T111-T120/SONUC.md) yönergesiyle açık galeriyi, ardından [T141–T150](../T141-T150/SONUC.md) tekrarıyla T150 karşılaştırma kaydını üretin. Önceki serilerin Python, NumPy ve Pillow bağımlılıkları geçerlidir.

```sh
sh deneyler/seriler/T151-T160/tekrar.sh
```

Eğitim yerelde başlar. Olay kayıtları ve geçici öğrenme sonuçları yalnızca `kod/sonuc/` altında kalır. Son adım on turun toplu ölçümlerini yayımlanan dosyalarla karşılaştırır.
