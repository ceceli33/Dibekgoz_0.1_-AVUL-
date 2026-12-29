# T161–T170 · AVUL 0.4 sağlam anıyı nasıl koruyor?

[AVUL](../../../README.md) · [On kayıt](../../../arsiv/0101-0200/0161-0170.md) · [Plan](PLAN.md) · [Ölçümler](sonuclar/) · [Kod](kod/)

**T170 altı ortamın üçünü geçti.** Aynı koşullarda T160'a göre 105 daha az sabit adres bozuldu. Gerçek değişimi ve geri dönüşü birlikte doğru izleyen adres sayısı 115 azaldı. Son kabul edilen sürüm T90.

![T170 deneyinde sabit anıların korunması ve gerçek değişime uyum](../../../belgeler/t170.svg)

<a name="t161"></a>
### T161 · Hasar ne kadar sürdü?

[Önceki T160 kayıtlarında](sonuclar/T161.json) 720 sabit adresin 215'i en az bir kez yanlış okundu. Bunların 39'unda tek okuma yanlıştı. Son turda hata kalmadı. T170 karşılaştırmasında T160 aynı yeni başlangıçlarda yeniden çalıştırıldı. Bu yüzden aşağıdaki tabloda T160 için 224 hasar görülüyor.

<a name="t162"></a>
### T162 · Yazım hızını öğrenmek

[68 katsayılı ağ](kod/koru17.py) anlık ve gecikmiş sonuçlara vereceği ağırlığı öğrendi. Ayarlı sabite göre değişim hataları 1.670'ten 1.306'ya indi. Sabit görevlerde hatalar 712'den 1.281'e çıktı. [Ölçümler](sonuclar/T162.json)

<a name="t163"></a>
### T163 · Gecikmiş yanıtı geçmiş yazımlara bağlamak

[Çok adımlı iz](sonuclar/T163.json) seyrek yanıt koşulunda o ortama özel ayarlanan sabitten 1.704 doğru ilerideydi. Kaynaklar rol değiştirince aynı karşılaştırmada 6.851 doğru geride kaldı.

<a name="t164"></a>
### T164 · Hangi izi tekrar etmeli?

[Karma ortamda](sonuclar/T164.json) 36.864 kararın 31.630'unda aktarım hızı ve tekrar sırası birlikte öğrenildiğinde doğru cevap alındı. Sabit hızla rastgele seçim 27.623 doğru verdi. [Deney](kod/uyku17.py)

<a name="t165"></a>
### T165 · Eşit ayar fırsatı

[Yeni 32 başlangıçta](sonuclar/T165.json) yalnız sırayı öğrenen yöntem karma ortamda 32.735, ikisini birlikte öğrenen 32.692 doğru verdi. Hızı öğrenmenin ek katkısı bu karşılaştırmada görülmedi.

<a name="t166"></a>
### T166 · Soru sorulacak kaynağı seçmek

[Üç hazır kaynak](kod/soru17.py) arasından seçim yapıldı. Sabit rollerde üçüncü bölümde 43 katsayılı ağ %92,73, altı katsayılı ağ %93,16 doğruya ulaştı. [Ölçümler](sonuclar/T166.json)

<a name="t167"></a>
### T167 · Ödül de yanılıyorsa

[İlk yanılgıyı ödüllendiren kaynak](sonuclar/T167.json) ikinci bölümde A bağlamının son 60 olayında %96,24 ödül verdi. Gerçek isabet %61,98'di. Ağın yüksek ödül alması kaynağın güvenilirliğini göstermedi.

<a name="t168"></a>
### T168 · Ortak ağ

[46.080 geliştirme olayında](sonuclar/T168.json) 8.986 görünür ek yanıt geldi. [Sorgu ağı](kod/duyu17.py) sekiz hazır eylem bağlamından birini seçiyor. [Yazım ağı](kod/ogren17.py) 21 gözlem özelliğini dokuz ara nöronla işleyerek öneri, hız, aktarım ve tekrar oranlarını üretiyor.

Son değerlendirmede 225 ortak katsayı ile beş soru katsayısı sabit kaldı. Ağ, yaşam sırasında hızlı ve yavaş bağlantıları ve her adresin dört yerel katsayısını değiştirdi. Araştırmacılar güncelleme kuralını ve ek ölçüm bütçesini belirledi. Deney kayıtlı duyularla ve benzetilmiş hatalarla sınırlı.

<a name="t169"></a>
### T169 · Korumaya verilen öncelik

[İlk 16 aday](kod/birles17.py) geliştirmede hiçbir ortamı geçemedi. [Ek 64 aday](kod/denge17.py) içinde ilk kaydın eylemiyle uyuşan gecikmiş işaretlerde uzun tahmin hatasına 16 kat maliyet veren 39 numaralı aday dört ortamı geçti. Bu önceliği araştırmacılar tanımladı. [Seçim](sonuclar/T169.json)

<a name="t170"></a>
### T170 · Altı ortamda son sınama

[24 başlangıç × altı ortam](kod/t170.py) toplam 92.160 olay üretti. İlk 16 turdan sonraki 69.120 eylemin 63.385'i doğruydu. Her ortamda 120 sabit adreste en fazla 6 hasar, 120 değişken adreste en az 84 doğru çift yön gerekiyor. Çift yön, aynı adresi hem 48. hem 64. turda doğru okumaktır. [Tüm toplu sonuçlar](sonuclar/T170.json)

| Ortam | T160 hasar | T170 hasar | T160 çift yön | T170 çift yön | T170 |
|---|---:|---:|---:|---:|---|
| Olağan | 12 | 0 | 110 | 104 | Geçti |
| 8 tur yanıltma | 17 | 1 | 108 | 101 | Geçti |
| 16 tur yanıltma | 17 | 1 | 102 | 88 | Geçti |
| Bir yol kopya | 43 | 9 | 101 | 91 | Kaldı |
| Seyrek yanıt | 15 | 1 | 99 | 46 | Kaldı |
| Tüm yollar kopya | 120 | 107 | 118 | 93 | Kaldı |
| **Toplam** | **224** | **119** | **638** | **523** | **3/6** |

119 sabit adreste toplam 1.180 yanlış okuma oldu. Son turda hepsi düzeldi. Ağ 144 yaşamın tamamında yerel katsayılarını güncelledi. Bu güncelleme kapatılınca 110 hasar ve 458 çift yön ölçüldü. Güncelleme gerçek değişime uyumu artırırken dokuz ek adres bozuldu.

Sekiz olası eylemin tümünde T170 524.157/552.960 doğruya ulaştı. T160 ile farkın %95 aralığı −2.836 ile +882 olduğundan üstünlük gösterilemedi. Görünür kanıtları aynı olan 24 ikiz dünyada gizli gerçek değiştiğinde kararlar ve kaydedilen ağlar aynı kaldı.

### Karşı testler

[Aynı eğitim süresi ve üst adımla](kod/capraz17.py) eşit maliyet 575 hasar ve 676 çift yön, 16 kat maliyet 119 hasar ve 523 çift yön verdi. İlk adres karıştırma denemesi ilerideki gözlemleri kullanabildiği için dışlandı. Düzeltilmiş kontrolde iki kolda da yerel üst güncelleme kapatıldı. Yalnız önceki turun özellikleri kullanıldığında doğru adresle 198, başka adresle 431 hasar görüldü.

### Ek deney · Dinamik referans

[Yeni 24 başlangıçta](kod/ek17.py) ilk eşleşme yerine [güncel kalıcı okuma](kod/duyu_ref.py) referans alındı. İlk bilgi tekrar dayatıldığında öğrenilen ikinci anıların kesintisiz korunması 0/114'ten 115/120'ye çıktı. Altı ortamda çift yön 499'dan 671'e yükseldi. Hasar 115'ten 130'a çıktı ve iki yöntem de üç ortamı geçti. Bu sonuçlar ana T170 puanına eklenmedi.

## Tekrar

Hızlı denetim için depo kökünde yalnız Python standart kitaplığı yeterli.

```sh
python3 -B deneyler/seriler/T161-T170/dogrula.py
```

Tam tekrar için Linux, Python 3.12 ve [bağımlılıklar](requirements.txt) kullanıldı. Temiz bir kopyada önce [T151–T160 tekrarını ve ön koşullarını](../T151-T160/SONUC.md#tekrar) tamamlayın. Ardından depo kökünde çalıştırın.

```sh
sh deneyler/seriler/T161-T170/tekrar.sh
```

Eğitim sırasında oluşan dosyalar yerel `kod/sonuc/` dizininde kalır. [Denetleyici](kod/denetle17.py) olayları yeniden sayar. [Özetleyici](kod/ozet.py) on turun toplu sonuçlarını karşılaştırır. Öğrenci kaydı 5.688–6.310 bayttır. Bu ölçü programı ve çalışma belleğini kapsamaz. [Örnek okuyucu](kod/ornek17.py) tam tekrardan sonra çalışır.
