# AVUL S04-D · İki bağlantıyı sırayla kullanmayı öğrenmek

**Karar · CPU araştırmasına devam.** Küçük bir ağ, yeni bir dünyada hangi bağlantıyı önce okuyacağını deneyimden öğrenebiliyor. Bunun için iyi yapılandırılmış olaylar, gözlenebilir bağlantılar ve bağımsız tek adımlı deneyimler sağladık. Yeni sözcük anlamlarını öğrenme ve 3B bölgelerin yararı açık araştırma soruları. S03 ağırlıklarını kullanmadık ve T4 eğitimini başlatmadık.

[İlk plan](PLAN.md) · [S03 REV2](../S03_REV2/) · [Ana ölçümler](sonuc.json) · [Tekrar](tekrar.json) · [Ara durum müdahalesi](aktarim.json) · [Ad değişimi](yabanci.json) · [Eksik gözlem](cesitlilik.json)

## Bir sorunun ağın içinden geçişi

Bir dünya, her hareketin her nesneyi nereye götürdüğünü gösteren kısa olay dizilerinden oluşuyor. Aşağıdaki örnekte ağ aynı gözlemleri ve aynı üç simgeyi alıyor. İki kopyanın eğitiminde çift hareketlerin yalnız son gözlemi farklı. Tablo her turda ara vektörde en güçlü bileşeni gösteriyor.

| Soru · 21, 2, 22 | İlk okuma | İkinci okuma | Son okuma | Gözlemlerdeki iki geçiş |
|---|---:|---:|---:|---|
| Normal eğitim | 24 | 24 | **9** | 21 hareket 2 ile 24’e, 24 hareket 22 ile 9’a gider |
| Ters sonuçlarla eğitim | 5 | 5 | **8** | 21 hareket 22 ile 5’e, 5 hareket 2 ile 8’e gider |

Kaynak, tekrarın 1009 başlangıcı, 2910541 numaralı panelde ilk dünya ve ilk soru. Simgeler sayısal kimliklerdir. Ara değerlerin nasıl oluştuğunu ayrıca müdahaleyle sınadık.

## Ağ neyi gördü?

- Eğitimde her dünya için 6 nesne ve 4 hareket var. Hareketler başlangıçta bağımsız rastgele permütasyonlar. Olaylar kaynak, hareket ve hedef sırasıyla yazılıp olay bazında karıştırılıyor. Sınırlar işaretlenmiyor. Sorguda kaynak simgesi üç konumdan birinde, kalan iki simgenin sırası hareket sırasını belirliyor.
- Her eğitim 1.400 güncelleme × 48 yeni dünya. Karışık kolda yaklaşık yarısı tek hareketli ve boş sorgu konumu sıfır vektörü. Kalan yarısı çift hareketli. Öğrenme sinyali simülatörün son gözlemine göre çapraz entropi. Çift hareketlerde ara hedef etiketi yok. Kısa örnekler ayrı dünyalardan. Sonucun eğitimde gösterildiği gözetimli bir deney.
- Sınavda modelin girdi olarak aldığı bilgiler o dünyanın gözlem akışı ve sorgu. Ağırlıklar donuk. Hedefler, doğru yol, cevap seçenekleri, dış model, sözlük, öğretmen veya arama aracı yok. Her soruda iç durum sıfırlanıyor. Grafik üreticisi ve puanlayıcı, modelin ileri hesabından ayrı.
- 36 simge için ortak birim vektörler, aynı simgeyi eşleştirmeyi kolaylaştırıyor. Üçlü kayan pencereler ve çarpımsal okuma mimarinin tasarlanmış ön kabulleri. Hareketler, nesneler ve olaylar arasındaki düzen güçlü ipuçları taşıyor. Tam gözlemde çözüm için gereken tekil geçişler akışta mevcut. Ağ bunları birleştiriyor.
- İlk sınavda 16 nesne kimliği eğitimden tamamen ayrı. Dört hareket tanıdık, sınavdaki dört sıralı çift eğitimde yok. Her dünyada iki hareket sırası ve üç kaynak konumu soruluyor. **Altı ilk tahminin tamamı doğruysa bir tam grup.** Tüm 36 çıkış serbest olsa da okuma gözlenen simgeleri öne çıkarıyor. Bu nedenle 1/36 şans varsaymadık.
- Ana panelde başlangıç, iki tek adım sonucu ve iki sıralı sonuç birbirinden farklı. Ek olarak filtresiz panel kullandık. Her panel 512 dünya. Sekiz başlangıç aynı dünyalarda puanlanıyor. 4.096 grup değerlendirmesi, 512 farklı dünyaya ait. Altı soru da ortak olaylara bağlı.

## Hangi parça ne yapıyor?

[Merkez](merkez.py) her üçlü pencereyi öğrenilen üç karışımla iki anahtar ve bir değer vektörüne çeviriyor. Soru ve önceki iç durumdan iki okuma vektörü üretiliyor. Her pencerenin değeri iki anahtarla ayrı ayrı uyuşma derecelerinin çarpımıyla ağırlıklandırılıyor. Öğrenilen bir kapı bu toplamla önceki durumu karıştırıyor. Sonuç normalleştirilip diğer tura gidiyor.

“Doğrusal merkez” yalnızca sorudan her turun karışım ve kapı katsayılarına giden dönüşümü anlatıyor. Bellek, çarpım, sigmoid ve normalleştirme doğrusal olmayan işlemler. Üç tur sabit. Tüm pencereler taranıyor. Kendiliğinden durma, fiziksel işlem tasarrufu, öğrenilen bölge sayısı veya enerji kazancı ölçmedik.

## 1 · İlk pilot ve önceden belirlenen ölçüt

[Plan ve kaynak sürümü](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/348e3e22635baa9dd10c542a1eff4fcf0237f0ec/deneyler/S04_D) eğitim başladıktan sonra, ana sınavdan önce GitHub’a kaydedildi. Eşli iki kontrol eğitim başladıktan sonra eklendi. Başlangıç seçimi ve erken durdurma yapılmadı.

| Kol | Tam grup / 4.096 | Tam grup oranı |
|---|---:|---:|
| Ana aday · 3.858 parametre, tanh | 2.600 | %63,48 |
| Doğrusal merkez · 2.952 parametre | 4.096 | %100 |
| İç durum geri bildirimli merkez | 810 | %19,78 |
| Aynı dünyalar, yalnız uzun örnekler · tanh | 520 | %12,70 |
| Soruya göre ayarlanmayan merkez | 38 | %0,93 |
| Tek okuma | 4 | %0,10 |
| Yalnız kısa örnekler | 0 | %0 |
| Aynı dünyadan rastgele hedef | 0 | %0 |
| Eğitimsiz | 0 | %0 |

**Ana aday ölçütü geçemedi.** Tek yanıtları 21.018/24.576 doğruydu. Tam grup sonuçları sırayla 512, 1, 512, 512, 39, 512, 512, 0. Plan en az altı başlangıçta %80’in aşılmasını istiyordu. Beşi geçti. [Tüm kollar ve eşli karşılaştırmalar](sonuc.json) saklandı.

Doğrusal karşılaştırma kolu 12 nesne, filtresiz dünya ve olayların yeniden karıştırılması panellerinde de bütün grupları çözdü. [Ek sınavda](ek_sonuc.json) dokuz nesneli, birleşen yollarda tanıdık hareketlerle %99,78 elde etti. Olayların içindeki simge sırası ters yazılınca %2,93’e, sorgudaki iki harekete hiç görülmemiş adlar verilince %1,27’ye düştü.

## 2 · Yeni sekiz başlangıç ve ara duruma müdahale

Pilotta öne çıkan doğrusal kolu [yeniden eğittik](dogrula.py). Bu aşamada JSON içindeki mixed, doğrusal merkezin karışık eğitimidir. Yeni panelde 8 nesne, ek geniş panelde 16 nesne var. Normal ve ters kopyaların başlangıçları ile giriş akışları eşleştirildi. Girdilerin aynı olduğu dosya özetleriyle sınandı.

| Yeni sınav | Normal sırada tam grup | Ters sırada tam grup |
|---|---:|---:|
| Normal sonuçlarla eğitim | 4.096 | 0 |
| Ters sonuçlarla eğitim | 0 | 4.096 |

Aynı dünyalarda yalnız çift adımlarla eğitilen kopya normal sırada 1/4.096, rastgele hedef ve eğitimsiz kopyalar 0/4.096 aldı. Sorunun merkez katsayılarına etkisini kaldırmak veya yazma karışımlarını eşitlemek sonucu sıfıra indirdi. Anahtarlardan bağımsız biçimde değerleri kaydırınca 8 grup çözüldü.

**Ara durum sonucu taşıyor mu?** [Müdahale kodu](aktarim.py) ilk veya ikinci bağı değiştiren eş bir dünyanın iç durumunu ilk ya da ikinci turdan sonra asıl dünyaya aktarıyor. Sonraki okumalar asıl gözlemleri kullanıyor. Müdahale yalnız tanı amacıyla yapıldı. Normal sınavda başka dünyadan bilgi aktarılmadı.

| Eş dünyada değişen | 1. turdan sonra aktarım | 2. turdan sonra aktarım |
|---|---:|---:|
| İlk bağ | 8.192/8.192 eş dünyanın sonucuna geçti | 8.192/8.192 eş dünyanın sonucuna geçti |
| İkinci bağ | 8.192/8.192 asıl sonucu korudu | 8.192/8.192 asıl sonucu korudu |

Her iki koşul ve zamanda ilgisiz soruların 4.096/4.096’sı doğru kaldı. Bu ayrım, ilk bağın etkisinin ara durumda korunduğunu ve ikinci bağın daha sonra okunduğunu destekliyor.

## 3 · Bütün adlar yabancı olduğunda

[279 parametreli merkez](birliktelik.py) soru simgelerinin kimlikleri yerine gözlemlerde hangi sorgu simgesinin hangisinin yanında kaç kez geçtiğini ölçen 3 × 3 tablo kullanıyor. Bu özellik çıkarımını biz tasarladık. Ad değişimine dayanıklılık bu tasarımdan geliyor. Tam olay akışında iki hareket bitişik gelmiyor. Bu da roller hakkında güçlü bir ipucu.

[Keşif panelinde](yabanci.json) bütün nesne ve hareket simgeleri eğitim dışındaydı. Her biri akışta sekiz kez geçti. Doğrusal merkez 0/4.096 aldı. 279 parametreli aday 3.584/4.096 (%87,50) aldı. Yedi başlangıç eksiksiz çözdü, 1601 hiç tam grup çözemedi. Ad değiştiğinde bu küçük ağın tahminleri aynı kaldı. Bitişiklik tablosu sıfırlanınca veya sorgudan bağımsız döndürülünce tam grup sıfıra indi.

Aynı hareketin birden fazla nesneyi aynı hedefe götürebildiği ayrı bir panelde 2.075/4.096 (%50,66) elde edildi. Burada örnek seçimi de değiştiği için farkı yalnız yolların birleşmesine bağlamadık.

## 4 · Belirleyici ek deney · eğitimde birleşen yollar

[32 ek CPU eğitimi](cesitlilik.py) için sekiz yeni başlangıç kullandık. Her başlangıçta 279 parametre, ilk ağırlıklar, sorular, olayların kaynakları, hareketleri, sırası ve eğitim bütçesi aynı. Bir kolda her hareketin hedefleri bire bir eşlendi. Diğerinde her geçişin hedefi bağımsız çekildi. Böylece iki farklı kaynağın aynı yere gidebildiği dünyalar oluştu. Ters sonuç ve aynı dünyadan rastgele sonuç kolları ikinci kolla birebir aynı girdileri aldı.

[Sınavda](eksik.py) tüm simgeler yeni, dünyalar filtresiz. Aşağıdaki her hücre 512 dünya × 8 başlangıç için tam grup sayısını verir. Tüm kollar aynı sınava girdi. Eğitimde 6 nesne vardı.

| Birleşen yollu sınav | Bire bir eğitim | Birleşmeye izin veren eğitim | Rastgele hedef |
|---|---:|---:|---:|
| 8 nesne | 2.123 · %51,83 | **3.623 · %88,45** | 166 · %4,05 |
| 12 nesne | 1.759 · %42,94 | **3.602 · %87,94** | 71 · %1,73 |

Sekiz başlangıcın her birinde iki büyüklükte de fark pozitif. 8 nesnede yeni eğitim kolunun tam grup sayıları 511, 512, 512, **40**, 512, 512, 512, 512. 2309 başlangıcı 12 nesnede de yalnızca 21 grup çözdü. Genelleme güçlü olsa da her başlangıçta öğrenme kararlı biçimde gerçekleşmedi.

**Sırayı öğrenme kontrolü.** Sekiz nesnede yalnız AB ve BA sonuçlarının farklı olduğu 3.448 grup değerlendirmesinde normal kopya kendi sırasında 3.043, tersinde 0 tam grup aldı. Ters sonuçla eğitilen kopya kendi sırasında 3.042, normal sırada 0 aldı. Rastgele hedef kopyası normal sırada 3 grup çözdü. Sonuçlar aynı olan sorular üzerinden sıra bilgisi iddia etmiyoruz.

**Gözlemleri eksiltme.** Her dünyadan olayların %25’ini rastgele çıkardık. İki sırayı da izlemek için gerekli geçişlerin hâlâ gözlenip gözlenemediğini yalnızca puanlama için hesapladık. Bu bilgi modele verilmedi. Aşağıdaki tablo birleşen yollarla eğitilen ağın aynı eksiltme deneyi içindeki alt kümelerini gösteriyor.

| Dünya | Tüm gruplar | Gerekli bütün geçişler görünür | En az bir gerekli geçiş eksik |
|---|---:|---:|---:|
| 8 nesne | 1.396/4.096 · %34,08 | 1.221/1.376 · %88,74 | 175/2.720 · %6,43 |
| 12 nesne | 1.163/4.096 · %28,39 | 1.065/1.208 · %88,16 | 98/2.888 · %3,39 |

Geçişler bağımsız rastgele üretildiği için gizlenen bir geçişin hedefini kalan gözlemler her zaman belirleyemez. Düşük sonuç tek başına muhakeme yetersizliği göstermez. Ayrıca eksik grupların bir kısmında iki yön aynı sonuca ulaşabilir. Bu küçük isabetleri gizli bir kuralın keşfi olarak yorumlamıyoruz.

**S04 için öneri.** Bir sonraki CPU deneyinde ilk gözlemden sonra ham akışı kaldır. Gecikme, araya giren başka dünyalar ve sonradan değişen bağlantıları ayrı ayrı sına. İlk anda görülüp kaybolan geçişle hiç gösterilmeyen geçişi ayır. Yalnız ilk durumda hatırlama, ikincisinde belirsizliği ifade etme veya hangi gözlemin eksik olduğunu seçme becerisi ölçülsün. Sonrasında Türkçe ilişkilerde tek havuz, geçici bağ ve denge merkezi katkıları eşit bütçede ayrıştırılabilir. T4’e geçiş açık bir karar olarak kalıyor.

## Tekrar üretme

Python 3.12.16, NumPy 2.3.5, CPU. Ağ ve türevleri NumPy ile yazıldı. Aşağıdaki ilk iki denetim eğitim başlatmaz. Kaynak özetleri ve toplu sayılar denetlenir. Kayıtlı sayıları doğrulamak, eğitimi yeniden çalıştırmakla aynı kanıtı sağlamaz.

~~~bash
cd deneyler/S04_D
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest -v test_s04 test_ek
python denetle.py
~~~

Tam yeniden üretim için boş hedef dizin adları kullanın. İşçi sayısı olan 4 azaltılabilir. Tekrar ölçümleri yeni dosyalara yazılır. Ağırlıklar yerel dizinlerde kalır. CPU süreleri ve sayısal yuvarlama ortamlar arasında değişebilir.

~~~bash
python egitim.py yerel1 4
python ek.py yerel1 4
python sinav.py yerel1 4 tekrar_ana.json
python dayaniklilik.py yerel1 4 tekrar_ek.json
python dogrula.py yerel2 4 tekrar_dogrulama.json
python aktarim.py yerel2 4 tekrar_aktarim.json
python yabanci.py yerel3 yerel2 4 tekrar_yabanci.json
python cesitlilik.py yerel4 4
python eksik.py yerel4 4 tekrar_cesitlilik.json
~~~

Bu dizinde yalnızca deney kodu, kontroller ve toplu sonuçlar yayımlanır. 88 ilk pilot, 32 doğrusal tekrar, 8 birliktelik ve 32 eğitim çeşitliliği koşusu toplam 160 eğitimdir. Eğitimsiz kontroller bu sayıya dahil değildir.
