# Arama ve yeni kayıt ekleme

[Ana sayfa](../README.md) · [Numara](README.md) · [Konu](konular.md) · [Karar](kararlar.md)

## Telefondan bulma

1. Numarayı biliyorsanız [dizinde](README.md) ilgili aralığı açın. Örneğin [T95](0001-0100/0091-0100.md#t95) için T91–T100 satırını seçin. Üst tablodaki numaraya dokunun.
2. Numarayı hatırlamıyorsanız [konular](konular.md) sayfasından “Görüntü, ses ve hareket” gibi bir başlığa gidin. En yeni aralıklar önce gelir. Tarayıcıda “Sayfada bul” da kullanabilirsiniz.
3. Bir sürümün neden kaldığını öğrenmek için [kararları](kararlar.md) açın. Her kaydın sonunda rapora, ölçüme, plana ve deney koduna ayrı bağlantı var.

T00 kurulumdur. T01–T40 özgün 5A kararlarıdır. T41–T50, T40’tan sonraki S01–S10 pilotunun dizin karşılıklarıdır. T51, önceki deney olarak S10’u gösterir. S01, S03 REV2 veya S04-D gibi diğer proje adlarıyla karıştırılmamalıdır. Burada S01–S10 yalnız bu pilotu ifade eder.

## Bilgisayardan arama

Depo kökünde Python 3.10 veya üzeri yeterlidir. Arama internete bağlanmaz. Türkçe harflerin yerine temel Latin harfleri de kullanılabilir. Birden çok sözcük verilirse hepsi eşleşmelidir.

```sh
python3 -B arsiv/dizin.py T140
python3 -B arsiv/dizin.py --konu guven --aralik 101 140
python3 -B arsiv/dizin.py T95
python3 -B arsiv/dizin.py S10
python3 -B arsiv/dizin.py eski bag
python3 -B arsiv/dizin.py --konu hafiza --aralik 40 100
python3 -B arsiv/dizin.py --durum kabul
python3 -B arsiv/dizin.py --konu islem --durum sinirli
```

## Uzun seride kayıt düzeni

Her yüzlük dilimde bir JSON dosyası, her onluk dilimde bir okuma sayfası vardır. Eski bağlantılar yeni bir alt dosya eklendiğinde aynı kalır. Bir kaydın adresini sayısından hesaplayabilirsiniz.

| Örnek | Yüzlük klasör | Sayfa ve bölüm |
|---|---|---|
| T40 | 0001-0100 | 0031-0040.md#t40 |
| T100 | 0001-0100 | 0091-0100.md#t100 |
| T101 | 0101-0200 | 0101-0110.md#t101 |
| Gelecekte T1000 | 0901-1000 | 0991-1000.md#t1000 |

T101–T140 ikinci yüzlükte yer alır. T1000 yalnız adres örneğidir.

## Yeni sonuç geldiğinde

1. Deney kodunu, planı, raporu ve ayıklanmış ölçümleri ekleyin. Kişisel bağlantı, anahtar, ağırlık, öğrenci dosyası veya eğitim arşivini eklemeyin. Kaynak lisanslarını koruyun.
2. [veri](veri/) altındaki ilgili yüzlüğün JSON’una sıra atlamadan yeni satır ekleyin. Yeni yüzlüğü açarken `title`, `sections` ve `records` alanlarını kullanın. `sections` her başlayan onluk grup için kısa bir başlık içerir. Deneyin bitmesini beklemeden boş gelecek sayfaları oluşturmayın.
3. Her kayıtta `n` tam sayı, `title` başlık, `question` soru, `result` ölçüm ve sınır, `topics` konu listesi, `status` sonuç türüdür. `code`, `plan`, `detail`, `data` yollarını depo kökünden verin. T51 ve sonrasında ölçüm JSON’undaki `stage` numarayla aynı olmalıdır. Uygun konu ve durumlar [dizin.py](dizin.py) içindedir.
4. Aşağıdaki komutları çalıştırın. Birincisi numara, konu ve karar sayfalarını üretir. İkincisi eksik numara, yanlış kaynak, etiket ve güncel olmayan sayfaları denetler. Elle düzenlenecek ana README’nin son deney, son kabul ve açık soru bölümünü ayrıca güncelleyin. Eski sürümleri ve sürüm etiketlerini koruyun.

```sh
python3 -B arsiv/dizin.py --yaz
python3 -B arsiv/dizin.py --kontrol
```

Önceki karşılaştırmaları yorumlarken örnek sayısı, ortam, maliyet kapsamı ve ölçütün aynı olup olmadığına bakın. Sekiz öğrencinin iki ayrı akışı 16 bağımsız öğrenci anlamına gelmez. Bilgi geri çağırma, ilk karar ve geri bildirimle tekrar öğrenme ayrı ölçümlerdir.
