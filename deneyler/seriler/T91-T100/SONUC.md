# T91–T100 · Hafızayı ne zaman okumalı, ağı ne zaman çalıştırmalı?

[T91–T100 dizini](../../../arsiv/0001-0100/0091-0100.md) · [Önceki seri](../T81-T90/SONUC.md) · [Deney kodu](../../AVUL02/) · [Açık ölçümler](sonuclar/) · [Doğrulayıcı](dogrula.py)

**T100 araştırma sürümü olarak kaldı.** İki seçici karar vermek için harcanan CPU süresini %69,16 azalttı. Ödül oranı ise ağı her adımda çalıştıran sürümden 1,53 puan düşük çıktı. 20 koşulun 11’i geçti. AVUL 0.2 için kabul edilen sürüm T90 olarak korundu.

**En önemli hafıza bulgusu** · Öğrenci bir sesi duyunca doğru şekli hatırlayabiliyor, yine de başka bir nesneyi seçebiliyor. [Aynı 1.536 sahnede yapılan ek kontrol](#ilk-karar) bu iki beceriyi ayırdı.

## İki seçici ne öğreniyor?

İlk seçici iki basit ipucunun son başarılarına bakıyor. Ayrıntılı bilgi gerekirse 16 adresli hafıza tablosuna gidiyor. İkinci seçici tablonun önerisiyle yetinmeye ya da ağır AVUL kolunu da çalıştırmaya karar veriyor. Her iki seçici yalnız seçilen yolun sonucuyla güncelleniyor. Ağlar bu aşamada topluca açılıyor.

[T91](sonuclar/T91.json) sekiz öğrencinin her birinde 512 kararı karşılaştırdı. Ağ sürekli açıkken önceki seçimler, ödüller, tahmin hataları ve son model durumları birebir korundu. [T92](sonuclar/T92.json) ve [T93](sonuclar/T93.json) seçicileri eğitti. [T98](sonuclar/T98.json) duyusal dersin ardından her öğrenciyi 10.240 ek kararla eski görevlere döndürdü.

| Tur | Görev | Karar | Tablo okundu | Ağ da açıldı |
|---|---|---:|---:|---:|
| T92 | Karma | 16.384 | 12.953 | 5.547 |
| T93 | Musluk iyileşti | 16.384 | 3.578 | 1.367 |
| T93 | Üç işaret | 16.384 | 12.866 | 5.011 |
| T98 | Eski kural döndü | 65.536 | 41.968 | 19.566 |
| T98 | Yeniden karma | 16.384 | 11.962 | 6.314 |

Ağ çağrıları tablo okumalarına dahildir. Bu eğitim adımlarına T96’daki 2.644 nesne seçimi eklendiğinde sekiz öğrencide toplam 133.716 yeni karar birikti. Sınama kopyalarından ana öğrencilere bilgi aktarılmadı.

## İlk görüntü, ses ve sanal doygunluk

- [T94](sonuclar/T94.json) · Her öğrenci 180 görüntü ve 180 sesle ilk sınıfları öğrendi. Ayrı 1.440 zor görüntünün 1.420’sinde şekil, renk ve görünür boyut birlikte doğru bulundu. 1.440 zor sesin 1.186’sında ses türü doğruydu.
- [T95](sonuclar/T95.json) · Her öğrenci 216 gözlemden sesle şeklin kaç adım arayla geldiğini çıkardı. Sabit gecikme 8/8 öğrencide doğru bulundu. Yeni zor seslerde doğru şekli hatırlama 1.202/1.440 oldu. Bu deneyde her öğrenci için tek gecikme geçerliydi.
- [T96](sonuclar/T96.json) · Sanal enerji ve hareket maliyeti araştırmacılar tarafından belirlendi. 6.144 adımda 2.644 arama ve 2.248 besin kazanımı oldu. Eğitim sonunda hesaplanan arama olasılığı enerji %15 iken %94,97, enerji %85 iken %16,47 idi.
- [T97](sonuclar/T97.json) ve [T99](sonuclar/T99.json) · İki nesneden doğru olanı seçmede sesin katkısı ölçüldü. Basit eşleme kuralı yalnız sesin çağırdığı şekle gidiyor. Eşitlikte kura çekiyor.

| Tur | Sahne | Uyumlu ses | Sesler karışık | Sessiz | Basit eşleme |
|---|---:|---:|---:|---:|---:|
| T97 | 4.096 | %85,79 | %49,51 | %48,97 | %86,45 |
| T99 | 3.072 | %82,03 | %49,67 | %51,07 | %86,59 |

Burada ölçülen doğru nesne seçimidir. Doğru nesnenin besin verme olasılığı %88, diğerinin %12 olduğu için nesne isabeti ve ödül oranı ayrıdır. Öğrenciler sınama boyunca seçtikleri sonuçları görerek öğrenmeye devam etti. T97 ve T99 farklı sahneler kullandı.

Görüntüler 64 × 64 RGB, sesler 16 kHz ve 16 bitlik 250 milisaniye uzunluğunda sayısal örneklerdi. Algı ölçülerini mühendisler tasarladı. Görsel ve işitsel sınıflar etiketlerle öğretildi. T95’teki eşleşmeler ve gecikme ajana verilmedi. İki nesnenin bölgeleri önceden ayrıldı. Canlı aygıtla nesne tanıma veya gerçek mesafe ölçümü gösterilmedi.

## T99 · İşlem maliyeti ve ödül

Klasik görevlerde sekiz yöntemin her biri aynı 88 akışta 311.296 karar aldı. Toplamlar karar sayısına göre ağırlıklandırıldı. A ve B grupları aynı sekiz başlangıcın farklı akışlarıdır. Uzun görevler genel ortalamayı daha çok etkiler.

| Yöntem | Ödül | Tablo okundu | Ağ çağrısı | CPU saniyesi |
|---|---:|---:|---:|---:|
| Yalnız basit ipucu | %58,67 | 0 | 0 | 2,28 |
| Yalnız tablo | %64,04 | 311.296 | 0 | 5,27 |
| Rastgele sıra | %63,00 | 192.667 | 84.302 | 41,75 |
| İki seçici | %63,71 | 192.667 | 84.302 | 45,54 |
| Seçici ağırlıkları sabit | %63,58 | 242.585 | 81.638 | 41,14 |
| Sabit eşikler | %64,79 | 222.348 | 159.746 | 77,48 |
| Tablo her adımda açık | %64,89 | 311.296 | 138.974 | 71,43 |
| Tablo ve ağ hep açık | %65,25 | 311.296 | 311.296 | 147,65 |

- İki seçici, üç yolun kullanım sayılarını her akışta aynı tutup sırasını karıştıran yöntemi 0,72 puan geçti. Süreler eşitlenmedi. Yalnız tablo daha düşük CPU süresiyle iki seçiciden 0,32 puan daha fazla ödül aldı.
- Tabloyu her adımda okuyan, yalnız ağı gerektiğinde açan kol da incelenmeye değer. Ağı sürekli açık tutmaya göre ödül kaybı 0,36 puan, karar süresi tasarrufu %51,62 oldu. Bu aday sonuçlar görüldükten sonra öne çıktı.
- Süreler seçimi ve geri bildirimi kapsıyor. Yerel CPU ölçümü elektrik tüketimini veya bütün sistemin hızını vermez. Ayrı 1.536 sahnede özellik çıkarma da eklenince karar ve algı için toplam süre kazancı yaklaşık %21 oldu.

## T100 · Dokuz koşul neden kaçtı?

[Karar kaydı](sonuclar/T100.json) iki grupta da 10 koşul arıyor. Ağ çağrılarını en az %25, tablo okumalarını %5, karar CPU süresini %20 azaltmak gerekiyor. Aynı çağrı sayılarını rastgele sıralayan kola karşı en az 0,5 puan ve sekiz öğrencinin en az altısında üstünlük isteniyor. İki grup da bu beşer koşulu geçti.

Kalan koşullar her görevde sürekli açık ağdan en çok 1 puan geride kalmaktı. Aşağıdaki sayılar iki seçicinin sürekli açık ağa göre ödül farkını yüzde puanı olarak verir.

| Görev | A grubu | B grubu |
|---|---:|---:|
| Karma | -2,50 | -3,16 |
| Musluk iyileşti | -0,53 | -1,11 |
| Üç işaret | -1,92 | -2,34 |
| Sabit ortam | -1,10 | -1,87 |
| Eski kural döndü | -1,43 | -1,21 |

Bu on karşılaştırmadan yalnız A grubundaki iyileşen musluk sınırı tuttu. Tersine dönüş yalnız A’da ek görevdi, kabul hesabına girmedi. Sekiz öğrenci de kesintilerden sonra aynen devam edebildi. T90’ın 22 koşulu farklı bir araştırma sorusuna aittir.

## İlk karar

T100 kararı sonrasında 1.536 sahnenin her biri için öğrenci baştan kendi kaydına döndürüldü. Önceki sahnenin ödülü bir sonraki yanıtı etkileyemedi. Sekiz öğrencide de T96 ve T100 arasındaki algı sınıfları ile ses ve şekil eşlemeleri aynı kaldı. T100 kopyalarına T96’dan farklı bileşenler elle geri verildi.

| Durum | Doğru seçim | İlk seçim isabeti |
|---|---:|---:|
| T96 | 1.305 | %84,96 |
| T100 | 754 | %49,09 |
| Eski ipucu değerleri | 903 | %58,79 |
| Eski tablo | 1.050 | %68,36 |
| Eski ipuçları ve tablo | 1.198 | %77,99 |
| Eski ipuçları, tablo ve seçici ağırlıkları | 1.268 | %82,55 |

Ses ile şekil arasındaki bağ korunurken kararın bozulması, aynı adreslerin başka görevlerde farklı anlamlar için kullanılmış olabileceğini düşündürüyor. Elle geri yükleme bunu tek başına kanıtlamaz. Öğrenci bu bileşenleri kendiliğinden geri getirmedi. Aynı 1.536 sahne peş peşe ödül verilerek çalıştırıldığında T100’ün ortalama isabeti %76,69’a çıktı.

**Zamanlama için ayrı kontrol** · 122.880 yeni kararda öğrenilen sıralama %63,76 ödül verdi. Yalnız ağın açılma anı karışınca üç tekrarın ortalaması %63,73, hem tablo hem ağ sırası karışınca %62,93 oldu. Bu ölçümde kazancın çoğu tabloya ne zaman bakılacağıyla ilişkili görünüyor.

[İlk cevap deneyi](../../AVUL02/ilk100.py) · [Parça değişimi](../../AVUL02/nerede100.py) · [Zamanlama](../../AVUL02/zaman100.py) · [Değişken gecikme](../../AVUL02/bag100/BAG.md)

## Açık kaydı doğrulamak

Bu dizinde `python3 -B dogrula.py` çalıştırın. Standart Python ile beş sonuç tablosu ve T100’ün 20 koşulu yeniden hesaplanır. İlk karar incelemesi yalnız toplu sayaçlardan doğrulanır. Bu işlem eğitimi tekrar çalıştırmaz.

`i` anonim başlangıç sırası, `n` gözlem sayısı, `reads` tablo okumaları, `wakes` ağ çağrıları, `hits` doğru seçimler, `reward` alınan ödül sayısı ve `cpu` işlemci saniyesidir. `posthoc_memory`, `posthoc_timing` ve `posthoc_cpu` kabul kararından sonraki ek incelemelerdir.
