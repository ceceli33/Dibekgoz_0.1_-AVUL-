# AVUL 004 R1 · Ayrı öğrenilen işlemler yeni bir sırada çalıştı mı?

[Proje](../../README.md) · [Deney planı ve eşikler](README.md) · [Ölçümler](sonuc.json) · [Denetim](denetim.py) · [Deney kodu](avul004.py)

**Öğrenci, eğitimde yan yana görmediği iki işlemi yeni girdilerde uygulayarak 4.608 sorunun 4.266’sında beş hedefin tamamını buldu.** İşlem adları gizlendiğinde dört gürültülü örnekten 96 işaretin 92’sinin hangi sırayı anlattığını doğru belirleyip kabul etti. Aynı sınamada rastgele dönüşümlere ait 96 işaretin hiçbirini kabul etmedi. Tek örnekle ise 47’sini yanlış kabul etti.

Tarama ve doğrulama panellerinde önceden belirlenen **11 ölçütün aynı 8’i geçti**. 004-D’nin beş ölçütü de geçti. Öğrenen seçici, basit uyum kuralına karşı aranan üstünlüğü sağlayamadı. Çok merkezli belleğin iki ölçütü de geçmedi.

## 004-D · Görülmemiş birleşimler

Her dünyada 24 konum ve bu konumların yerini değiştiren altı işlem var. Beş etkin konum birlikte gösteriliyor. Öğrenci her işlem için **hangi konumun nereye gittiğini** gürültülü gözlemlerden çıkarıyor. İki bağlamdan hangisinde işlemleri yazılı yönde, hangisinde tersten uygulayacağını da öğreniyor. 15 olası işlem çiftinden altısı her iki yönüyle sıra eğitiminden çıkarıldı. Eğitimde üçlü yoktu.

![AVUL 004 doğrulamasında yeni işlem dizilerine aktarım ve gizli işaretler](../../belgeler/004_aktarim.svg)

Aşağıdaki değerler, aksi belirtilmedikçe sekiz doğrulama başlangıcında ana öğrenciye aittir. Her tahmin ve cevap beş üyeli olduğu için F1, bulunan doğru hedeflerin payıdır. Tam isabet için beşinin de doğru olması gerekir. Son sütunda aynı girdide iki farklı bağlamın **her ikisini de** eksiksiz çözme oranı verilir.

| Soru | F1 | Tam isabet | İki bağlam da tam |
|---|---:|---:|---:|
| Tek işlem, yeni girdi | 0,9909 | 2.202 / 2.304 | — |
| Tanıdık işlem çifti, yeni girdi | 0,9808 | 2.100 / 2.304 | %87,07 |
| **Yeni ikili** | **0,9833** | **4.266 / 4.608** | **%88,45** |
| **Yeni üçlü** | **0,9754** | **4.113 / 4.608** | **%83,85** |
| Aynı ikili soruları, bağımsız rastgele cevap kuralı | 0,2099 | 0 / 4.608 | %0 |

Yeni ikilide bağlamı yok saymak F1’i 0,5964’e, öğrenilen yönü tersine çevirmek 0,2096’ya indirdi. Her adımda beş yakın örneğin sonuçlarını birleştiren yöntem ikilide 0,3454, üçlüde 0,2715 aldı. Girdi ve sonuç eşleşmeleri karıştırıldığında bu değerler 0,2052 ve 0,2058 oldu. Rastgele cevap kuralındaki 0,2099, beş konumu rastgele seçmenin beklenen F1’i olan 5/24 ≈ 0,2083’e yakındı.

### İşlem adları gizlenince

Öğrenci her yeni işaret için altı işlemden oluşan **30 olası sıralı çifti** sınadı. Gösterimlerde bir veya iki hedef yanlıştı. En iyi eşleşmenin puanı ve ikinciye farkı önceden belirlenen eşiklere ulaşırsa öğrenci seçimini kabul etti. Her işaret için gösterimlerde yer almayan 24 yeni girdi kullanıldı.

| Gösterim | İlk sıradaki aday doğru | Doğru seçti ve kabul etti | İlgisiz işareti yanlış kabul etti | Yeni girdide tam isabet |
|---:|---:|---:|---:|---:|
| 1 | 65/96 | 53/96 | 47/96 | %52,13 |
| 2 | 94/96 | 92/96 | 9/96 | %89,54 |
| **4 · ana ölçüm** | **95/96** | **92/96** | **0/96** | **%90,19** |
| 8 | 96/96 | 91/96 | 0/96 | %89,97 |

Dört gösterimde üç kez doğru aday ilk sıraya geldiği hâlde öğrenci eşleşmeyi reddetti. Doğru seçim ve doğru kabul için payda, bilinen işlemlerden kurulan 96 işarettir. Yanlış kabul için ayrı 96 rastgele işaret kullanıldı. Son sütunda **retler hata sayıldı**. Dört gösterimde 2.304 cevabın 2.078’i eksiksizdi. Gözlenen 0/96 yanlış kabul, gelecekte hiç hata olmayacağı anlamına gelmez.

Önceden öğrenilen işlemleri kullanan öğrenci, dört gösterimde retler dahil **0,9460 F1** aldı. Sadece aynı dört örnekten yeni bir eşleme kuran yöntem 0,3196, en yakın örneği kopyalayan yöntem 0,3102 aldı. Bu fark, daha önce öğrenilen işlemlerin yeniden kullanımını ölçer. İki karşılaştırma yöntemi o işlem bilgisinden yararlanmıyor.

## 004-A · Örnekleri bıraktıktan sonra ne kaldı?

Her işlem için 24 blokta üçer aday görüldü. Öğrenci toplam 432 adaydan 144’ünü seçti. Birlikte etkinleşen konumları sayarak altı eşleme çıkardı. Eşlemeler 144 bayt, iki bağlam kararı 2 bayt tuttu.

| Arşivde tutulan bilgi | Bayt | Tüm eski girdilerde F1 | Seçilmiş girdilerde F1 | Yeni ikilide F1 |
|---|---:|---:|---:|---:|
| Eşlemeler ve seçilen örnekler | 1.442 | 0,9369 | 0,8271 | 0,9833 |
| Yalnız eşlemeler ve yönler | 146 | 0,9933 | 0,9965 | 0,9833 |
| 144 örnekten okurken eşlemeleri yeniden kur | 1.298 | 0,9933 | 0,9965 | 0,9833 |
| Aynı 146 bayta sığan son 16 örnekten eşleme kur | 146 | 0,3600 | 0,4111 | 0,2164 |

Paket arşivi **%89,88 küçüldü**. İlk yöntem, seçilmiş bir girdi tekrar geldiğinde eşlemenin tahminini ilk gürültülü gözlemle değiştiriyordu. Eski girdilerdeki iyileşmeyi bu önceliğin kalkması açıklıyor. Elenen 288 eski girdide iki yöntemin de F1’i 0,9918’di. Bu sınama, çıkarılan ilişkinin örnekleri silince kullanılabildiğini gösteriyor. Uzun süreli unutma veya biyolojik uyku sınanmadı.

## 004-B · Öğrenen denge merkezi hangi durumda katkı sağladı?

Seçici, altı ayrı hazırlık dünyasında bir örnek eklemenin sonraki 20 gözlemi tahmin etmeye etkisini öğrendi. Ana deneyde seçim kuralı donduruldu. Blok başına bir örnek alma sınırını araştırmacı koydu.

| İşlem başına blok | Öğrenen seçici, ikili F1 | Basit duyusal uyum, ikili F1 | Rastgele seçim, ikili F1 | Tüm adaylar, ikili F1 | Öğrenen seçici, üçlü F1 |
|---:|---:|---:|---:|---:|---:|
| 8 | 0,4139 | 0,4073 | 0,3199 | 0,8003 | 0,3061 |
| 16 | 0,8127 | 0,7788 | 0,5886 | 0,9973 | 0,7426 |
| **24** | **0,9833** | **0,9632** | **0,8113** | **1,0000** | **0,9754** |
| 40 | 1,0000 | 1,0000 | 0,9734 | 1,0000 | 1,0000 |

Ana bütçede seçici, yeni ikilide rastgele seçimi 17,20 puan, son adayı almayı 19,16 puan geçti. İki karşılaştırmada da sekiz başlangıcın tümünde öndeydi. Basit uyuma karşı ortalama fark +2,01 puan olsa da yalnızca **3/8** başlangıçta öne geçti. Üstünlük için gereken en az 6/8 sağlanmadı. Eğitim blokları ters çevrilince ortalama mutlak fark 0,69 puanda kaldı. Tüm adayları kullanan kol eşlemelere üç kat örnek kattı.

## 004-C · Birden fazla merkezin maliyeti

| Temsil | Paket (bayt) | Ek sözlük (bayt) | Yeni ikili F1 | Yeni üçlü F1 |
|---|---:|---:|---:|---:|
| Çıkarılan adres eşlemeleri | 146 | 0 | 0,9833 | 0,9754 |
| Doğrudan int8 ilişki tablosu | 3.458 | 0 | 0,9860 | 0,9795 |
| Tek merkez | 3.458 | 3.264 | 0,8289 | 0,7655 |
| Üç merkez | 3.458 | 5.568 | 0,8593 | 0,8009 |

Üç merkez, yeni ikilide tek merkezin 3,04 puan önündeydi. Ancak sekiz başlangıcın beşinde kazandı ve doğrudan tablonun 12,67 puan gerisinde kaldı. Eğitimden sonra en büyük merkez silinince F1 0,7319’a indi. **12,74 puanlık kayıp**, 10 puan sınırını aştı.

Paket boyutu kalıcı veriyi sayar. Seçicinin 64 baytlık katsayıları, sözlüğü üretmek için gereken bilgiler, geçici hesaplama alanı ve program bu sayıya dahil değildir. Toplam RAM, enerji ve telefon performansı ölçülmedi.

## Denetim ve yorum sınırları

22 karşılaştırma kolu, sekiz tarama ve sekiz ayrı doğrulama başlangıcı kullanıldı. Dört gösterimde taramada %86,55, doğrulamada %90,19 tam isabet gözlendi. Kararlar doğrulama paneline dayanır. Bir puan 0,01 farktır. Bağımsız tekrar birimi başlangıçtır. Aynı dünyadaki işaretler ve sorgular ortak işlemleri paylaşır.

[Toplu sonuçlar](sonuc.json) Colab ölçümlerini verir. NumPy 2.4.6, OpenBLAS Haswell ve tek iş parçacığıyla yerel tekrarda bütün deney sayaçları ve panel sonuçları eşleşti. Yerel varsayılan hesaplama ayarlarında bazı puanlar değişti. Örneğin aynı NumPy sürümünde doğrulama ikili F1’i 0,9757, dört gösterimde tam isabet %87,72 oldu. **Her iki panelde de 11 karar aynı kaldı.** Tekrarlar aynı deney başlangıçlarını kullandı.

[Denetim kodu](denetim.py) tam eşleşme arar. `python3 denetim.py` iki paneli yeniden çalıştırır. `python3 denetim.py --ham kosu.json` elinizdeki tam koşuyu denetler. Puanlar değişip kararlar aynı kalsa bile program farkı bildirir.

### Ek kontrol · Öğrenmeden çözebilir mi?

Bu [yerel kontrol](ek_kontrol.py) sonuçlar görüldükten sonra eklendi. İlk 11 kararın dışındadır. Gözlem almayan, rastgele altı eşleme ve sabit iki yön kullanan öğrenci aynı doğrulama girdilerinde yeni ikilide 0,2111, üçlüde 0,2071 F1 aldı. İki görevde de eksiksiz cevap sayısı sıfırdı. Ayrı bir karşılaştırmada eğitim tamamlandıktan sonra yapay dünyanın gerçek haritaları yeniden üretilerek öğrenciyle karşılaştırıldı. Öğrencinin öğrendiği 1.152 konum bağlantısından 1.140’ı ve 16 yönün tümü doğruydu. Bu kontrol, önceden programlanmış yeteneklerle deneyimlerden öğrenilen bilgiyi ayırmaya yardımcı olur.

## 005 · Hazır adaylar olmadan sıra bulunabilir mi?

004’te öğrenci hangi konumun nereye gittiğini ve bağlamın hangi sırayı gerektirdiğini öğrendi. Bire bir dönüşüm ailesini, adımları sırayla uygulama yöntemini ve 30 adayın nasıl taranacağını araştırmacı verdi. Bu görevdeki başarı tek başına doğal dil edinimi veya serbest kural keşfi göstermez.

**005-D’de** öğrenciye yalnızca girdi ve gürültülü son gözlem verildiğinde, hazır aday listesi olmadan kaç işlem yapıldığını, bunların sırasını ve hangi işlemlerin tekrarlandığını çıkarabilir mi? Bununla birlikte hangi kayıtları seçmenin fayda sağladığını, bellek kapasitesinin ihtiyaçla büyüyüp küçülebildiğini ve öğrenilen sıranın sembollerin anlamlarının değiştiği dünyalara taşınıp taşınamadığını sınamak gerekiyor.
