# AVUL M28-C · Seçici koruma ve kısmi yeniden inşa

**Mustafa Akbaş · AkbasCore AI · 2 Ocak 2027**

[CPU paketini indir](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/raw/main/deneyler/AVUL_M28_C_CPU.zip) · [Yöntem](YONTEM.md) · [Ön kayıt](kod/KABUL.md) · [Ham sonuç dizilerinin özetleri](sonuc/ham_ozet.json) · [Sürüm ve atıf](KAYIT.md) · [Lisans](LICENSE.md)

Bir ressam çizimin iki parçasını beğenip diğer dördünü onların etrafında yeniden düzenlemek istiyor. Hangi ikisini tutacağını geçmişteki deneyimlerinden çıkarabilir mi? Yeni bir gözlem gelince ilk kararını ne zaman değiştirmeli?

Bu sentetik deneyde Bağlarca 9 ile çalışan tek sinir ağı, 14 noktanın her biri için bir eylem ve yeni konum üretiyor. **Dördünü yeniden kurup ikisini koruması gereken 512 çizimin tamamını üç ayrı eğitimde de doğru tamamladı.** Hareketler yarıya küçültülünce üç eğitimde de 128 çizimin hiçbiri tam doğru çıkmadı. Bu iki sonuç birlikte okunmalı.

![Aynı çizimde iki korunan hareket ters çevrildiğinde dört noktanın yeniden konumlanması](olcum.svg)

Yukarıdaki çizim [27. kontrolün](kod/uzman/27.py) 87. dünyasındaki C111 koordinatlarını gösteriyor. Yeşil 3 ve 4'ün hareketi ve ilgili ipuçları ters çevrildiğinde mavi 7, 8, 11 ve 12'nin kendi girdileri sabit kaldı. Ağ bu dört noktayı sağa doğru yaklaşık 6 birim ötelemekten sola doğru yaklaşık 6 birim ötelemeye geçti. [Ölçülebilen 110 çiftin](sonuc/27.json) tamamında yön değişti. Diğer 18 çiftte ortak kayma sıfırdı.

## Sonuçlar

| Ölçüm | C111 | C222 | C333 |
|---|---:|---:|---:|
| 4 yeniden kur, 2 koru | 512/512 | 512/512 | 512/512 |
| İlk yedi sahnedeki tam çizimler | 3.584/3.584 | 3.584/3.584 | 3.584/3.584 |
| Destek ve karşı kanıt sonrası iki tam çizim birlikte | 511/512 | 512/512 | 511/512 |
| Ek sınavda yarım büyüklük | 0/128 | 0/128 | 0/128 |
| Ek sınavda iki kat büyüklük | 79/128 | 56/128 | 55/128 |
| Bir geçmiş olayının sonucu yanlışken | 84/128 | 84/128 | 87/128 |

Tam çizim için 14 kararın hepsi doğru olmalı ve hiçbir nokta hedefinden 1 birimden fazla uzaklaşmamalı. C111 eğitimden önce seçildi. Üç ağ aynı dünyaları ayrı ayrı gördü. Birbirlerinin kararlarını kullanmadılar. [Önceden belirlenen 12 koşul](sonuc/KARAR.json) iki küme ve üç başlangıçta sağlandı. Ek sınavlar bu karara katılmadı.

[Ölçek deneyi](sonuc/25.json) ve [iç kontrol](sonuc/29.json) yarım boyda 388 güçlü hareketin doğru tanındığını, 380 zayıf hareketin tamamının sabit sanıldığını gösterdi. Küçük hareketleri gözden kaçırma ve [çelişkili anılara duyarlılık](sonuc/23.json) sürüyor. M27-C'de sunulan hareketler ve kullanılan hedef farklıydı. İki sürümün puanları doğrudan karşılaştırılamaz.

## CPU’da tekrar

Paketin içindeki `M28_C` dizininde çalışın. Depoyu klonladıysanız yol `deneyler/M28_C`. Referans ortam Linux x86-64, Python 3.12.16 ve NumPy 2.3.5. Hazır model indirilmez. İnternet yalnız NumPy kurulumu gerekiyorsa kullanılır.

**1. Hızlı kontrol.** Python standart kitaplığıyla dağıtılan dosyaların SHA-256 özetlerini ve iki ayrı sayımın uyumunu kontrol edin.

```sh
python -B sayim.py
```

**2. Eğitim ve kısa gösterim.** NumPy kuruluysa ilk satırı atlayın. C111'in iki geçmiş ve iki farklı ek kanıtla kararlarını inceleyin.

```sh
python -m pip install -r requirements.txt
python -B cpu.py --ornek deneme
```

**3. Tam tekrar.** İkinci adımı çalıştırmadan da başlayabilirsiniz. NumPy hazır olmalı. Yeni bir çıktı dizini kullanın.

```sh
python -B cpu.py tam
```

100 tur, üç başlangıç, 99. turdan dönüş, sıfırdan yeniden eğitim, iki küme, ek sınavlar ve altı ham sonuç dosyasının dizi özetleri denetlenir. Tam tekrarda sonuçlar `tam/M28` içinde kalır. Boş bir dizinden sıfırdan üretilen aday `tam/M28/motor/agirlik.npz` yolundadır. Farklı CPU veya BLAS sürümü küçük sayısal farklardan dolayı katı denetimi bozabilir. [Etkileşimli raporu](rapor.html) çevrimdışı incelemek için paketten çıkarıp tarayıcıda açın.

## Kaynakları inceleme

- [Tek sinir ağı](kod/motor/ag.py) · [Bağlarca 9](kod/motor/bag.py) · [Bölge bölge okuma](kod/motor/hafiza.py)
- [Eğitim](kod/EGIT.py) · [Örnek üretimi](kod/egitim_veri.py) · [Sınav verisi](kod/sinav_veri.py) · [Sınav](kod/SINAV.py)
- [Bağımsız sayım](kod/uzman/20.py) · [Kabul hesabı](kod/PUAN.py) · [Kırmızı takım ve görevler](kod/UZMANLAR.md)
- [Boyut ve süre](sonuc/14.json) · [Kayıtlı puanlar](sonuc/KARAR.json) · [Bir çizimin hata incelemesi](sonuc/incele.json)

Ağın 506 öğrenilen parametresi var. Motor kaynakları, tek ağırlık ve dolu kalıcı bellek toplam **74.630 bayt**. Python, NumPy ve geçici çalışma belleği ayrı ölçülür. Çalışma üç yapay yön ipucuyla sınırlıdır. Estetik yargı veya gerçek görüntüler üzerinde anlam kavrayışı ölçülmedi.
