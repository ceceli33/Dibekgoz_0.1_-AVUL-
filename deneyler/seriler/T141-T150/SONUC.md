# T141–T150 · Üç onay bir anıyı korumaya yeter mi?

[AVUL](../../../README.md) · [On kayıt](../../../arsiv/0101-0200/0141-0150.md) · [Plan](PLAN.md) · [Ölçümler](sonuclar/) · [Kod](kod/)

**T150 altı ortamdan dördünü geçti. Son kabul edilen sürüm T90.** Üç ölçüm yolundan biri ilk yanlış sonucu kopyaladığında 120 sabit kaydın tamamı korundu. Üçü de aynı yanlışı tekrarladığında 119 kayıt bozuldu. Yanıtlar seyrekleşince koruma sürdü, gerçek değişimlerin çoğu kaçtı.

[Önceki serinin](../T131-T140/kod/) öğrenilmiş eylem tablosu ve duyu güveni kullanıldı. Araştırmacılar ek yolları benzetimde kurdu ve kalıcı yazma eşiğini belirledi. Öğrencinin bağımsız kanıtı kendi başına keşfettiği gösterilmedi. Kamera girdisi el yazısı galerisinden gelir. Canlı aygıtlar sınanmadı.

<a name="t141"></a>
### T141 · Başlangıç kontrolü

[T140 tekrarı](sonuclar/T141.json) aynı 16 başlangıçta 80 sabit kaydın 69'unun geçici olarak bozulduğunu doğruladı. Sonunda 80'i de düzeldi. Değişen adreslerin 76'sı iki yönde de doğruydu.

<a name="t142"></a>
### T142 · Güvenilir yol seçimi

[512 benzetimde](sonuclar/T142.json) ilk sonuç yanıldığında hangi yolun doğru yanıt verdiğine bakarak 510 doğru seçim yaptık. İlk sonuçtan en çok ayrılan yolu seçmek 512, genel doğruluğu kullanmak 218 doğru seçim verdi.

<a name="t143"></a>
### T143 · Seçilen yolla yazma

[Ayrı ölçümde](sonuclar/T143.json) 2.560 sabit kaydın 10'u zarar gördü. 2.560 değişen kaydın 2.208'i hem değişim hem dönüş sonunda doğruydu.

<a name="t144"></a>
### T144 · Ölçüm koşulları değişince

[İlk sonucun %25 oranında kopyalanması](sonuclar/T144.json) hasarı 157'ye çıkardı. Yararlı yol yer değiştirdiğinde 2.542 sabit kayıt bozuldu. Başvuru sırasında ölçülen güven her koşula taşınamadı.

<a name="t145"></a>
### T145 · Geçici yanıt

[Temiz ortamda](sonuclar/T145.json) aday geçici olarak okunabildi. İlk doğru eyleme kadar ortanca süre değişimde dört, dönüşte üç ziyaretti. Kalıcı kaydı güncellemek her iki yönde de ortanca sekiz ziyaret aldı.

<a name="t146"></a>
### T146 · Gecikme ve kayıp

[İki yönlü başarı](sonuclar/T146.json) gecikmeli yanıtta 499/512, seyrek yanıtta 107/512, %30 hatalı yanıtta 256/512 oldu.

<a name="t147"></a>
### T147 · Aynı girdiler, farklı gerçekler

[Ek yanıtın ilk sonucu kopyaladığı veya hiç gelmediği](sonuclar/T147.json) eşleştirilmiş dünyalarda girdiler aynıydı. Yanıtsızlığa yarım hata bedeli veren ölçütte baskı sırasındaki maliyet %50 oldu. T145–T147 boyunca yedi ortamdan ikisi geçti.

<a name="t148"></a>
### T148 · Birleşik geliştirme

[Üç ortamın tamamı](sonuclar/T148.json) dört geliştirme başlangıcında geçti. T142–T147 ayrı bileşen deneyleridir. Birleşik deneyde [öğrenci](kod/ogrenci.py) üç ayrı yoldan olumlu kanıt bekler.

<a name="t149"></a>
### T149 · Yöntem karşılaştırması

[Sekiz yöntem](sonuclar/T149.json) dört yeni başlangıçta karşılaştırıldı. Üç yol isteyen yöntem altı ortamdan dördünü geçti. Seyrek yanıtta 20 değişen kaydın 11'i iki yönde doğruydu.

<a name="t150"></a>
### T150 · Ayrı değerlendirme

[24 başlangıçta](sonuclar/T150.json) her ortam için 120 sabit ve 120 değişen adres izlendi. Hasar, en az bir kez yanlış yanıtı etkinleştiren sabit adres sayısıdır. İki yön, aynı adresin hem 48. hem 64. turda doğru olmasıdır.

| Ortam | Hasar | Değişim | Dönüş | İki yön | Ek istek | Karar |
|---|---:|---:|---:|---:|---:|---|
| Olağan | 0 | 118 | 118 | 116 | 798 | Geçti |
| 8 tur yanıltma | 0 | 118 | 119 | 117 | 1.505 | Geçti |
| 16 tur yanıltma | 0 | 118 | 119 | 117 | 2.324 | Geçti |
| Bir yol kopya | 0 | 118 | 119 | 117 | 2.304 | Geçti |
| Seyrek sonuç | 0 | 78 | 86 | 44 | 3.125 | Kaldı |
| Üç yol kopya | 119 | 119 | 119 | 118 | 1.487 | Kaldı |

69.120 puanlı olayda öğrenci önceki kaydın yanlış olduğu 13.207 olayın 9.349'unda itiraz etti. 6.509 kez doğru kayda da itiraz etti. Kalıcı yazımlar 1.417 hatayı düzeltti, 119 doğru yanıtı bozdu. Bir kaydı silmek düzeltme sayılmadı.

İlk aday 55.109, olay öncesi kayıt 55.913, olay sonu kayıt 57.211 kez doğruydu. İlk anlamı hiç değiştirmemek 57.600 doğru verdi. **Öğrenen yöntem toplamda 389 doğru geride kaldı.** Öğrenci 11.543 ek ölçüm istedi ve 9.220 yanıtı işledi. Örneklenen kalıcı durum 7.012–7.176 bayttı. Bu ölçüm programı, çalışma belleğini ve ortamı kapsamaz.

[Ek karşılaştırmada](kod/ek150.py) T140 akışındaki 80 sabit kaydın 69'unu eski yöntem, sıfırını üç ayrı yol, 74'ünü aynı sonucu tekrar almak bozdu. Altı ilk destekle iki olumlu yolu yeterli saymak seyrek yanıtta iki yönlü başarıyı 35/80'den 51/80'e çıkardı. İki yol kopya olduğunda hasar 6/80'den 30/80'e yükseldi.

## Tekrar

Depo kökünden hızlı kontrol yalnızca Python standart kitaplığını kullanır.

```sh
python3 -B deneyler/seriler/T141-T150/dogrula.py
```

Tam tekrar için yeni bir çalışma kopyası, [bağımlılıklar](requirements.txt) ve [T111–T120 galerisini](../T111-T120/kod/ornek_uret.py) kullanın. Python 3.12 ile sınandı. Aşağıdaki komutlar seri dizininden çalışır.

```sh
sha256sum -c SHA256SUMS
sh tekrar.sh
```

[Denetim](kod/denetle150.py) olay günlüklerinden karar ve bütçe sayılarını çıkarır. [Karşılaştırma](kod/ozet.py) on turun özetlerini yayımlanan JSON dosyalarıyla eşleştirir. Yerelde oluşan günlükleri ve örnek öğrenci durumunu depoya eklemeyin.
