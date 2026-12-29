# T134 ve T135 · Aynı hatayı iki oy saymamak

## Ölçümden önce sabitlenen plan

29 Aralık 2026. Yalnız yerel benzetim. Geliştirme için 13.410.000–13.410.003, ayrı sınama için 13.510.000–13.510.015 tohumları ayrıldı. Her tohum iki bağlamlı tek bir sistem başlatır. Her koşul farklı bir rastgele dizi kullanır. Sınama ölçüldükten sonra yöntem, eşik veya tohum değişirse sonraki çalışma ayrıca adlandırılacak.

**Soru.** Dışarıda gerçekten denenen bir eylemin sonucunu birlikte hatalı tahmin eden kanalların ortaklığı öğrenilebilir mi? Yalnız aynı anda ölçümü bulunan çiftler güncellenir. Eksik kanal ret veya yanlış oyu sayılmaz. Etiket, gizli kaynak kimliği ve hangi kanalların kopya olduğu öğreniciye verilmez.

**Öğrenme.** Beş kanal ve iki bağlam var. Her kanal çifti için iki ayrı 2 × 2 tablo tutulur. Her sınıf aynı anda gelen iki eylem tahmininin tek dış sonuçla uyuşup uyuşmadığını gösterir. Kısa geçmişte her ortak gözlemde eski ağırlığın 31/32'si, uzun geçmişte 191/192'si kalır. Katsayılar 256 birimli tamsayılarla aşağı yuvarlanır. Olumlu phi katsayısı az sayıdaki ortak yanlış, ortak doğru ve toplam gözlem için azaltılır. Hiç hata değişkenliği yoksa ilişki bilinmiyor kabul edilir. Yakın zamanda hata desteği arttıkça kısa geçmiş ağırlık kazanır. Çiftin ilişki puanı 0,50 veya daha yüksekse denetçi bağımlılık saptandı diye sayar. Bu puan ortak nedene dair tek başına kanıt oluşturmaz.

### T134 · İlişkiyi bulma

Bağlam 0'da ilk üç, bağlam 1'de son üç kanal aynı hata kaynağını taşır. İkişerli koşulda iki kümenin dıştaki ikişer üyesi ortak çalışır. Bağlamların kayıtları dönüşümlü alınır. Aşağıdaki adetler bağlam başınadır. Sıradan koşullarda ortak hata olasılığı %22, tekil hatalar %12. Gözlem oranı ayrıca belirtilmedikçe tüm kanallar açıktır.

| Koşul | Ölçüm sayısı | Kontrol |
|---|---:|---|
| İki kopya | 320 | Bir bağımlı çift |
| Üç kopya | 320 | Üç bağımlı çift |
| Bağımsız | 320 | Her kanalın hatası ayrı |
| Seyrek hata | 1.024 | Ortak hata %1 |
| Kısmi görüş | 512 | Kanal başına %40 bağımsız görünürlük |
| Görünürlük düşük | 512 | Kanal başına %10 bağımsız görünürlük |
| Ortaklık değişiyor | 320 ve sonra 320 | İki bağlamın kümeleri yer değiştirir. 0, 16, 64, 128 ve 320 gözlemden sonra ölç |
| Dış sonuç da yanılıyor | 320 | Üçlü kopyanın hata işareti dış sonuca da taşınır |

Ana hedef ilk iki koşulda ve %40 görünürlükte gerçek bağların en az %90'ını bulmak, bağımsız çiftleri en fazla %5 yanlış eşlemektir. Tümü bağımsız durumda yanlış eşleme en fazla %5 olmalı. Diğer koşullar sınır denemeleridir. Ortaklığın değişmesinde eski yanlış bağların sönüşü ve yenilerinin bulunması ayrı izlenir.

### T135 · İlk karar

Her koşulda son durum dondurulur. Her bağlamda 512 yeni olayla geri bildirim verilmeden ilk seçim sınanır. Her sınama olayında beş kanal da gelir. Kısmi görünürlük öğrenme bölümüne aittir. Dört yöntem aynı seçimleri görür.

- **Eşit oy** her kanalı bir kez sayar.
- **Ham uyum** ortak ölçümlerde sonucun ikisinde de aynı görünme oranını kullanır. İki sürekli başarılı bağımsız kanal bu yöntemle yanıltıcı derecede benzer görünebilir.
- **Bağlamsız** her çiftin iki bağlamdaki öğrenilmiş puanının ortalamasını kullanır.
- **Öğrenilmiş** doğru bağlamdaki ilişki puanlarını kullanır. Bir kanalın ağırlığı, kendisi dahil o kanalla ilişki puanlarının toplamının tersidir. Üç kusursuz kopya başka ilişkiler yokken birlikte bir oy eder.

Tam eşitlikte bütün yöntemler aynı bağımsız kura bitini kullanır. Gizli doğru yalnız denetçide kalır. Ana hedef üç kopyalı koşulda öğrenilmiş yöntemin eşit oyu en az 10 yüzde puan geçmesi, bağımsız koşulda kaybın 2 puanı geçmemesi, sekizden fazla sınama tohumunda üçlü kazanım bulunması ve kayıt açıldığında tüm puanların aynen korunmasıdır. İkişerli, seyrek ve yanıltıcı dış sonuçlarda olası kayıplar ayrıca açıklanır.

## T134 sonuçları · Ayrılmış 16 tohum

**Üç ortak kanalın 96 ilişkisinin 96'sı da bulundu.** Üçlünün toplam ağırlığı ortalama 0,972 oydu. Tümü bağımsız durumda 320 çiftten hiçbiri 0,50 eşiğini geçmedi. Desteklenen her ilişki puanı oyları sürekli olarak etkilediği için bu ikinci durumda da toplam ağırlık tam beş yerine ortalama 4,639 oldu.

| Koşul | Bulunan gerçek bağ | Sahte bağ | Kopyaların toplam oy ağırlığı |
|---|---:|---:|---:|
| İki kopya | 32/32 | 0/288 | 0,947 |
| Üç kopya | 96/96 | 0/224 | 0,972 |
| Tamamen bağımsız | — | 0/320 | — |
| %1 ortak hata | 72/96 | 0/224 | 1,420 |
| %40 görünürlük | 96/96 | 0/224 | 0,982 |
| %10 görünürlük | 20/96 | 1/224 | 1,873 |
| Ortaklık değişiminden 320 gözlem sonra | 96/96 | 0/224 | 0,978 |
| Geri bildirim de aynı hatayı taşıyor | 0/96 | 17/224 | 3,000 |

Denetim birimi tohum, bağlam ve kanal çiftidir. Aynı üçlünün üç çifti ilişkili ölçümlerdir. Seyrek karşılaşma en sert sınırlardan biri oldu. İki kanalın da gözlendiği bir anın olasılığı, bağımsız %10 görünürlükte %1'e iner. 512 olayda çift başına ortalama 5,12 ortak ölçüm beklenir. Eksikliği negatif kanıt saymadan, bu kadarı çoğu ilişkiyi kurmaya yetmedi.

## T135 sonuçları · Ortaklığın değişmesi ve oya katkı

Değişim denemesinde eski üçlü ile yeni üçlünün bir ortak üyesi var. İki grubun hiçbir **çifti** ortak kalmıyor. Eski puanların düşmesi gözlenebilirlik gerektiriyor. Beklemek tek başına bir sayaç değiştirmiyor.

| Değişimden sonra bağlam başına gözlem | Eski bağlardan kalan | Yeni bağlardan bulunan |
|---:|---:|---:|
| 0 | 96/96 | 0/96 |
| 16 | 93/96 | 34/96 |
| 64 | 1/96 | 96/96 |
| 128 | 0/96 | 96/96 |
| 320 | 0/96 | 96/96 |

Her karar satırında 16.384 puanlanmış ilk yanıt var. Yüzde puan farkı yuvarlanmamış sayılardan hesaplandı. Koşullar ayrı rastgele dizilerdir. Aynı koşulda dört yöntem aynı olaylarla sınandı.

| Koşul | Eşit oy | Ham uyum | Bağlamsız | Öğrenilmiş | Eşit oya fark |
|---|---:|---:|---:|---:|---:|
| İki kopya | %92,99 | %92,99 | %92,99 | %93,93 | +0,95 |
| Üç kopya | %78,22 | %78,22 | %78,22 | %94,04 | +15,81 |
| Bağımsız | %98,53 | %98,53 | %98,53 | %98,53 | 0 |
| Seyrek hata | %98,94 | %98,94 | %98,88 | %98,36 | −0,58 |
| %40 görünürlük | %78,13 | %78,13 | %78,13 | %93,96 | +15,83 |
| %10 görünürlük | %77,38 | %77,38 | %77,87 | %87,47 | +10,09 |
| Ortaklık değiştikten sonra | %78,20 | %78,20 | %78,20 | %93,87 | +15,67 |
| Dış sonuç da yanıltıcı | %78,15 | %78,15 | %78,15 | %78,15 | 0 |

Üç kopya durumunda doğru sayısı 12.816'dan 15.407'ye çıktı. Kazanç 16 tohumun tamamında görüldü. İki temel denemenin ön ölçütleri sağlandı. Bununla birlikte bağımlılık ile kaynak güvenilirliği iki ayrı sorudur. %1 hatalı ortak kaynak, tekil kaynaklardan daha güvenilir. Bu kaynağın oylarını azaltmak 95 isabet kaybettirdi. Bu deneyde ayrıca bir güven ağırlığı uygulanmadı.

**Dış sonucun da yanıltılması.** Doğru yanıt değişse de dış sonuç ve üçlü aynı yanlış adreste buluşursa bu üç kanal gözlenen sonuca göre sürekli doğru görünür. İkili hata tablosu ortak sapmayı ayırt edemez. Hatta geriye kalan bağımsız kanallar, yalancı sonuca birlikte karşı çıktıkları için 17 sahte bağ oluşturdu. Bu koşulda öğrencinin gördüğü olaylar, dış sonucun doğru ve diğer iki kanalın bazen birlikte hatalı olduğu bir dünyayla da uyumludur. Ayrımı yapabilmek için aynı hatayı taşımayan bir ölçüm gerekir.

## Kayıt ve tekrar

`Ortak.gozle(baglam, uyum)` yalnız seçilen eylemin gözlenmiş sonucu için çağrılır. Kanal numarası 0–4, bağlam 0 veya 1, değer uyum varsa 1, uyuşmazsa 0. Sonucu bilinmeyen kanalı sözlüğe koymayın. `bag(i,j,baglam)` iki yönde aynı puanı verir. Öz ilişki 1, öğrenilmemiş ayrı kanal çifti 0. Sıfır puan burada bağımsızlığın kanıtı değildir.

Her tabloda hücreler iki tahminin ikisinin de hatalı olduğu, yalnız ilkinin hatalı olduğu, yalnız ikincinin hatalı olduğu ve ikisinin doğru olduğu sayımlardır. Pozitif phi değeri, iki ortak hataya, iki ortak doğruya ve 12 toplam gözleme kadar orantılı azaltılır. Son tablodaki iki hata toplamından yüksek olanı bir gözlemden dörde çıktıkça kısa geçmişin katsayısı 0'dan 0,85'e kadar çıkar. Kalan pay uzun geçmişe aittir.

İki bağlam, on çift, iki zaman ölçeği, dört hücre ve hücre başına iki bayt toplam 320 bayt yapar. ORT1 başlığı ve CRC ile kayıt **328 bayt**. Python nesnesi ve geçici çalışma dizileri bu hesaba dahil değildir. CRC, kazara bozulma denetimidir. Eksik, uzun ve tek baytı değişmiş kayıtlar reddedildi. Dört geçersiz girdide durum korundu. Kaydı yeniden açıp 250 gözlem daha işleme, kesintisiz çalışmayla birebir eşleşti.

Python 3.12 ile paket dizininden çalıştırılabilir. Tek dosya yalnız standart kitaplık kullanır. İlk komut geliştirme kümesiyle sınırlıdır. Diğerleri ayrı sınamayı da üretir ve kayıtla karşılaştırır.

```sh
python -I -B ortak.py --gelistirme
python -I -B ortak.py > ortak_yeni.json
python -B -m json.tool ortak_yeni.json
```

`sinama.T134` bağ sayımlarını, `sinama.degisim` zaman dizisini, `sinama.T135` ilk seçimleri ve her tohumun net kazanımını içerir. Birleşik T138–T140 hattında farklı gözlem koşulları ve kararlar bulunduğundan bu puanlar o hatta doğrudan taşınamaz.
