# AVUL 0.2 · T81–T100 CPU tekrarı

[Proje](../../README.md) · [5A başlangıçları](../5A/TEKRAR.md) · [Kurulum](tekrar.py) · [T81–T90](AVUL02/run90.py) · [T91–T100](seri100.py) · [Karşılaştırma](toplam100.py)

İki seri de aynı sekiz öğrenciyi kullanır. T81, T28'in korunan durumuna T80'e kadar geliştirilen modülleri ekler. [T80 kararı](AVUL02/T80.json) başlangıç kaydını T28 olarak korur. T90'da 22 koşulun tümü sağlandı. T100'de 20 koşuldan 11'i sağlandı ve T90 başvuru sürümü olarak kaldı.

## 1 · Yerel başlangıçları üret

Linux x86-64, Python 3.12, GCC, NumPy 2.3.5 ve SciPy 1.17.0 kullanıldı. Küçük bayt sırası, LF satır sonları ve etkin Python doğrulamaları gerekir. Komutları bu klasörden çalıştırın. İsimleri kullanılmamış, tercihen depo dışındaki çıktı dizinlerini seçin.

```sh
python3 -m pip install -r ../5A/requirements.txt
python3 -B ../5A/reproduce.py --through 40 --out ../../../AVUL_5A_yeni
```

5A tekrarını önceden tamamladıysanız mevcut sonuç dizininizi aşağıdaki komuta verebilirsiniz. [5A kılavuzu](../5A/TEKRAR.md) açık Dibekgöz çekirdeğinin indirilmesini ve çevrimdışı kullanımı anlatır. Hazır özel öğrenci dosyası gerekmez.

## 2 · T81'den T100'e ilerle

```sh
python3 -B tekrar.py --durum ../../../AVUL_5A_yeni --cikti ../../../AVUL_02_yeni --isci 8
```

Yalnız başlangıcı sınamak için şu komutu ayrı bir çıktı dizininde çalıştırın.

```sh
python3 -B tekrar.py --durum ../../../AVUL_5A_yeni --cikti ../../../AVUL_kontrol --kur
```

Her iki komut T20–T39'daki sekizer durumun açılmış içeriğini [doğrulama özetleri](giris.json) ile karşılaştırır. T29–T39'un T28'e geri döndüğünü ayrıca sıkıştırılmış dosyaları karşılaştırarak denetler. Girişteki betikler çalıştırılmaz. Kod, aynı deponun 5A dizininden alınır. T80 ve iki ek ölçüm kaydı model ağırlığı içermez. T80'e kadar olan ara deneylerin tümü bu komutta yeniden yürütülmez.

T81–T90 bittiğinde CPU süreleri her makinede değiştiğinden günlüklerin dosya özetleri de farklı çıkar. Bu nedenle [T91 girişinde](agent100.py) üretilen T90 zincirini ve sekiz M90 durumunun sıkıştırılmamış içerik özetlerini denetleyip yerel günlük özetini kullanıyoruz. Eşleşme sağlanmazsa çalışma durur. Farklı bir sayısal ortamda bu denetimin başarısız olması mümkündür.

## 3 · Ne üretildiğini kontrol et

Yeni çıktı klasöründe şu komutlar çalışır.

```sh
python3 -B seri100.py
python3 -B toplam100.py
```

| Çıktı | İçerik |
|---|---|
| `AVUL02/seri/T90.json` | İlk serinin kabul hesabı ve kaldığı yerden devam denetimi |
| `seri/T99.json` | Aynı görevler üzerinde sekiz yöntemin ölçümleri |
| `seri/T100.json` | Son 20 koşul, kaynak özetleri ve devam denetimi |
| `ozet.json` | Karar süreleri, gerçek ağ çağrıları, ödül ve duyusal doğruluk |
| `AVUL02/seri/M90/` ve `seri/M100/` | Yeniden üretilen yerel öğrenci durumları |

Çalışma klasörü otomatik olarak Git kapsamı dışında tutulur. Bu klasörü paylaşmayın. Koşuların çıktılarını karşılaştırırken CPU süresini, ona bağlı kabul göstergelerini ve günlük özetlerini model durumlarından ayrı ele alın. Eğitim, sınama ve seri sonrası ek incelemeler farklı ölçümlerdir. Bu komut iki ana seriyi kapsar.

## 4 · Kodda nereden başlamalı?

| Araştırma sorusu | Kaynak |
|---|---|
| Eski ağlar, güven ve hafıza birlikte nasıl çalışıyor? | [AVUL 0.2](AVUL02/avul02.py), [T80 döngüsü](AVUL02/t80/loop80.py), [T70 güveni](AVUL02/core/guven.py) |
| T90'ın kabulü nasıl hesaplanıyor? | [Sınama planı](AVUL02/plan90.py) |
| Hafızaya ne zaman bakılıyor, ağır ağ ne zaman uyanıyor? | [İlk seçici](scheduler100.py), [ikinci seçici](agent100.py) |
| Görüntü, ses, gecikme ve sanal doygunluk nasıl birleştiriliyor? | [Duyu deneyleri](duyu100.py), [görüntü](gorme100/vision.py), [ses](ses100/hearing.py), [ihtiyaç](ihtiyac100/needs.py) |
| T100'ün koşulları ve zamanlama karşılaştırmaları nerede? | [Deney sırası ve karar hesabı](seri100.py) |

İlgili bileşenler için [Dibekgöz](AVUL02/lisans/DIBEKGOZ_LICENSE.md) ve [QHM](AVUL02/lisans/QHM.md) kaynak lisansları korunur.

## 5 · Ek karşılaştırmaları çalıştır

Ana seri tamamlanınca aşağıdaki komutları üretilen yerel çıktı dizininde çalıştırın. Aynı dizinde M96 ve M100 kayıtlarına ulaşılabilmelidir. Çıktıları kaydederken yeni dosya adları seçin.

```sh
python3 -B ilk100.py > ilk100.json
python3 -B nerede100.py > nerede100.json
python3 -B zaman100.py > zaman100.json
python3 -B bag100/gecikme.py > gecikme.json
```

[İlk cevap](ilk100.py) her örneğe aynı öğrenci durumundan başlar. [Parça karşılaştırması](nerede100.py) önceki komutun çıktısı ile aynı sahneleri doğrular ve yalnız deneme kopyalarında T96 bileşenlerini geri koyar. [Zamanlama](zaman100.py) iki ayrı karıştırmayı, [gecikme](bag100/BAG.md) değişken ses zamanını sınar. Bunlar T100'ün ilk kabul hesabına eklenmez.

[İlk karar tablosu](../seriler/T91-T100/SONUC.md#ilk-karar) · [Deney arşivi](../../arsiv/README.md)
