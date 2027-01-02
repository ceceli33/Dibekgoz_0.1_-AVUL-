# AVUL M25-C · Bütünü hatırlamak ve ne zaman duracağını öğrenmek

**Mustafa Akbaş · AkbasCore AI · 2 Ocak 2027 · Tek merkezi ağ ve Bağlarca 9**

[CPU paketini indir](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/raw/main/deneyler/AVUL_M25_C_CPU.zip) · [Özgün şartname](kod/KABUL.md) · [Yöntem ve sınırlar](YONTEM.md) · [Kayıt ve atıf](KAYIT.md) · [Sonuçlar](sonuc/olcum.json)

Bir çocuk, kimin geldiğini anlamak için yeniden sese kulak verebilir. Ne getirildiğini sorarsak gördüğü şey yeterli olabilir. **Aynı gözlemde yalnız amaç değişince tek bir ağ, yeni ölçüm isteyip istemediğini değiştirebilir mi?** Buradaki ses ve görüntü birer benzetme. Deneyde her işaret 28 sayılık sentetik bir vektör.

Üç ayrı eğitimde de M25-C önceki sınavdaki **4.096 doğru yanıta 2.048 ek ölçümle** ulaştı. M24-C aynı sonuca 4.096 ölçümle ulaşmıştı. Bu fark gözlem maliyetini ölçüyor. Enerji veya işlem süresindeki düşüş ayrıca sınanmalı.

![M24-C ve M25-C için ek ölçüm maliyeti ve tanıdık yanlış ipucuyla bulunan sınır](olcum.svg)

**Önemli sınır.** Hedef işareti bilinen başka bir değerle değiştirdiğimiz ek deneyde her başlangıçta 512 denemenin tamamında ağ yanlış cevap verip durdu. Görünür girdiler, doğru cevabı ters olan temiz bir olayla birebir aynıydı. İki durumu ayırmak için ek kanıt gerekiyordu. [Kırmızı takım ölçümü](sonuc/25.json)

## Aynı sahnelerde karşılaştırma

Aşağıdaki sayılar her başlangıçta ayrı ayrı elde edildi. 512 dünya × 2 geçmiş × 2 gizleme × 2 amaç kullanıldı.

| Ölçüt | M24-C | M25-C |
|---|---:|---:|
| Gereken doğru kanalı seçme | 2.048/2.048 | 2.048/2.048 |
| Bilgi yeterliyken gereksiz ölçüm | 2.048/2.048 | 0/2.048 |
| Sekiz eylemin hepsi doğru | 0/512 | 512/512 |
| Son hedef doğruluğu | 4.096/4.096 | 4.096/4.096 |
| Maliyet sonrası net puan | 92/100 | 96/100 |

**Yerel karar 12/12 KABUL.** Bu, M25-C için tanımlanan sentetik koşulları kapsıyor. T serisinde kabul edilmiş AVUL 0.2 korunuyor. M16-C’nin sayısal kural keşfi görevi farklıydı. Puanları sürümler arasında ortak bir başarı ölçeği gibi okumayın. Tüm eski yetenekler ve gerçek dünya güvenilirliği bu deneyde sınanmadı.

## CPU’da yeniden üretme

ZIP’i açtıktan sonra `M25_C` dizininde çalışın. Depoyu klonladıysanız bu dizin `deneyler/M25_C` altında. Paket hazır ağırlık veya kullanıcı verisi içermez.

**1.** Python 3.12 ile dosya bütünlüğünü, iki ayrı sayımın özetlerini ve net puanı eğitim yapmadan kontrol edin.

```sh
python -B sayim.py
```

**2.** NumPy kurulu değilse ayrı bir Python ortamında bağımlılığı kurun. Örneği çalıştırınca C111 sıfırdan eğitilir. Aynı sahnede ilk soruda birinci kanalı okur, ikinci soruda durur.

```sh
python -m pip install -r requirements.txt
python -B cpu.py --ornek deneme
```

**3.** Tam tekrarda yeni bir çıktı dizini kullanın. Önce M22-V tabanı ve M24-C kıyası, sonra üç M25-C başlangıcı üretilir. Sınav, ek tanılar, ayrı sayımlar ve eğitimin yeniden başlatılması otomatik çalışır.

```sh
python -B cpu.py tam
```

Referans ortam Linux x86-64, Python 3.12.16, NumPy 2.3.5, OpenBLAS 0.3.30, işlem başına tek BLAS iş parçacığı. Aynı anda birden fazla CPU işlemi çalışır. NumPy kurulduktan sonra ağ ve GPU gerekmez. Tam tekrar bayt düzeyinde katıdır. Farklı işlemci, BLAS veya paket sürümü aynı puanda bile özet farkı yaratabilir. Hata durumunda çalışma dizini inceleme için korunur. Mevcut bir çıktı dizininin üzerine yazılmaz.

## Kodu inceleme

- [Sinir ağı](kod/motor/ag.py) ve [Bağlarca](kod/motor/bag.py) tek motorun iki bileşenidir. Uygulama örneği [ornek.py](kod/ornek.py) dosyasındadır.
- [Eğitim](kod/EGIT.py) ve [veri üretimi](kod/egitim_veri.py) her başlangıçta 100 tur, 2.000 güncelleme ve 128.000 sahne kullanır.
- [Sınav](kod/SINAV.py), [ölçütler](kod/PUAN.py) ve [veto denetimi](kod/KARAR.py) yeniden üretilen sonuçları değerlendirir.
- [Ayrı sayım](sonuc/KARAR.json), [M24-C kıyası](sonuc/27.json), [öğrenilmiş karar katmanları](sonuc/28.json) ve [yanıltma geçmişi](sonuc/29.json) okunabilir özetlerdir.

[Araştırma lisansı](LICENSE.md) · [CITATION.cff](CITATION.cff) · [BibTeX](ATIF.bib) · [Dosya özetleri](SHA256SUMS)
