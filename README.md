# Dibekgöz 0.1 · AVUL
**Deneyimden öğrenen, ihtiyacına göre karar veren küçük bir yapay zekâ**  
Mustafa Akbaş · 26 Aralık 2026 · Araştırma prototipi · Python ve NumPy · CPU

**Araştırma sorusu.** Bir ajan, dili öğrenmeden önce bir olayı hatırlamayı, değişen bilgiyi güncellemeyi ve yalnız gereken sinir yollarını çalıştırmayı öğrenebilir mi? Üç boyutlu yerel bağlantılar bu işi hangi koşullarda kolaylaştırır?

[**003’ü Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/003/AVUL_003.ipynb) · [003 planı ve karar ölçütleri](deneyler/003/README.md) · [Kod](deneyler/003/avul003.py)

**Yeni deney · 003.** Ağ, birlikte gördüğü bağlantıları grup başına tek bir vektörde saklıyor. Eski dünyanın bir kısmı değiştiğinde eksik bir ipucundan hâlâ geçerli olan bağları tamamlayabilir mi? Kaç yanlış anı ürettiğini, değişen grup sayısını ve her grup için seçtiği boyutun maliyetini ölçüyoruz. Tam koşunun sonuçları bekleniyor.

**Son bulgu · 002.** Ağ, çevrenin gerektirdiği bağlantı sayısı azalınca ortalama 384 etkin bağdan 129’a indi, sonra yeniden 384’e çıktı. Eski ortama dönünce birlikte çalışan bağları grup halinde hatırlamak ilk beş turda basit kuralı sekiz doğrulama başlangıcının tamamında geçti. İlk kez görülen düzlemde basit kural daha hızlı öğrendi.

[**002 sonuçlarını oku**](deneyler/002/SONUC.md) · [Kimliksiz ölçümler](deneyler/002/sonuc.json) · [Bağımsız denetim](deneyler/002/denetim.py)

[**002’yi Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/002/AVUL_002.ipynb) · [002 deney planı](deneyler/002/README.md)

[001’i Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/001/AVUL_001.ipynb) · [001 raporu](deneyler/001/SONUC.md) · [Ölçümler](deneyler/001/sonuc.json) · [Kod](deneyler/001/secici.py) · [Akademik arka plan](belgeler/ARASTIRMA.md)

## Bir bakışta araştırma programı

| Aşama | Soru | Kanıt ve karar |
|---|---|---|
| [000 · İlk seçim](deneyler/000/SONUC.md) | İhtiyaç değişince aynı anıdan farklı yön seçilebilir mi? | 6.111 / 6.144 doğru. İz silinince %25. Tüm küpe göre süre %33,9 kısaldı. Düz model daha hızlıydı. |
| [001 A · Seçici hafıza](deneyler/001/SONUC.md) | Yeni görüntüye ne zaman güvenmeli? | Yanıltıcı görüntüde %91,31 koruma, gerçek taşınmada %89,84 güncelleme. Bellek eşiği geçti. 3B üstünlük eşiği geçmedi. |
| [001 B · Bağlantılar](deneyler/001/SONUC.md#yayilim) | Hangi ağ yerel yayılımı öngörüyor? | Bir kaynak ve bir adımda kısmen bozulmuş 3B dünyada küp, 2B dünyada düzlem önde. Burada öğrenme yok. |
| [002 A · Bağlantı gelişimi](deneyler/002/SONUC.md) | Ağ hangi bağlantıları koruyor? | 11 kol, 16 başlangıç. Tek bağ belleğinde budamasız kola göre %49,88 daha az etkin bağ kullanımı. Hız kazancı belirsiz. |
| [002 B · Grup belleği](deneyler/002/SONUC.md) | Tanıdık ortam ne kadar hızlı geri geliyor? | Dönüşün ilk beş turunda altı grup 0,837 F1, basit kural 0,652 F1. Tek tek adresleri geri açmak 0,595 F1 verdi. |
| [002 C · Çok boyutlu bellek](deneyler/002/SONUC.md) | Tek vektörde 16 ilişkinin tümü doğru okunuyor mu? | Ek denetimde 512 boyutta 316/512, 1.024 boyutta 508/512 hatasız paket. Doğrudan adres listesi daha az yer tutuyor. |
| [003 · Birleşik bellek](deneyler/003/README.md) | Eksik ipucuyla hangi grubu geri getirmeli, hangi eski bağdan vazgeçmeli? | Plan hazır. Altı değişim oranı, 20 karşılaştırma kolu, 8 tarama ve 8 doğrulama başlangıcı. |
| Uzun vadeli hedef | Anı ve davranış nasıl dile bağlanır? | Kalıcı öğrenme, geri alınabilir büyüme ve budama, ortak görevler, nesne ve eylemlere bağlı Türkçe sözcükler, karşılıklı konuşma. |

**Kapsam.** 000 ve 001’de ajan dört yönden birini seçti. 002’de ayrı bir ağ, tek bir kaynaktan hangi noktalara sinyal yayılacağını öğrendi. 003’te öğrenci, ipucunu gördükten sonra eksik ilişkileri tamamlıyor. Transformer, Qwen, hazır ağırlık veya metin eğitimi kullanmaz. Henüz konuşmaz. İhtiyaçlar ve bağlantı kuralları araştırmacı tarafından tanımlanır. Her koşu öğrencileri yeniden kurar.

## 002 · Değişen çevrede bellek

Her kaynak hücre önce tahmin yapar, sonra eksik ve gürültülü bir gözlem alır. Öğrenciye ortamın adı, değişme anı ve doğru bağlantı haritası verilmez. 64 hücre sabit kalır. Bağlantılar eklenir ve kaldırılır.

![Tek bağ belleği ve budamasız kontrolün karşılaştırması](belgeler/002_baglar.svg)

İlk ortama dönüşte altı grup saklayan ağın F1 puanı bir tur gözlemden sonra 0,077’den 0,994’e çıktı. Aynı akışın ek denetiminde, o anki gözlemde bulunmayan 228 bağlantı geri açıldı. 226’sı doğruydu. İlk ortam bu deneyde aynen geri geldi. Bir kısmı değişmişse ne olacağı henüz bilinmiyor.

![Altı grup, basit kural, tek bağ ve pasif arşiv için dönüşün ilk beş turu](belgeler/002_donus.svg)

## 000 ve 001 · Mimari ve öğrenilen kısım

![27 hücre, 54 bağlantı, turkuaz algı girişleri ve turuncu merkez](belgeler/ag.svg)

Dört yönden sekizer sayı gelir. 3 × 3 × 3 küpte sabit ağırlıklı hücreler dört tur komşularıyla bilgi alışverişi yapar. Merkezdeki 32 sayılık izden her eylemin açlığa ve susuzluğa etkisini tahmin eden 264 katsayı öğrenilir. Denge merkezi bu iki etkiyi mevcut ihtiyaçlarla ağırlıklandırır. Küpsüz kontrol aynı 32 giriş sayısını doğrudan okur.

001’de her iki görüntü de işlenir. Altı ek katsayı, gürültülü bir işaretten hangi görüntüye güvenileceğini öğrenir. **Bellek seçimi öğrenilir. Hücrelerin hesaplanıp hesaplanmayacağını belirleyen kural sabittir.** Gövde dondurulduğu için eski görevin korunması kendiliğinden unutmayı önleme kanıtı sayılmaz.

![Su kararlarında öğrenilmiş seçim ve dört kontrol](belgeler/hafiza.svg)

## 001 · Üç boyutun katkısı

Aşağıdaki panel farklı bir deneydir. Her ağda 64 hücre, hücre başına altı komşu ve 192 bağlantı vardır. Soru, bir olayın hangi noktalara yayılacağını tahmin etmektir. F1, kaçırılan ve yanlış seçilen noktaları birlikte değerlendirir.

![Kısmen bozulan bir dünyada kendi komşuluğuna uygun ağın F1 puanı daha yüksek](belgeler/komsuluk.svg)

Sekiz kaynak ve iki adımda 3B ağırlıklı dünyada hedef noktaların %99,19’una ulaşıldı. Her yeri seçen basit kontrol bile 0,996 F1 aldı. Yoğun koşuldaki yüksek puan, geometrinin yararını göstermiyor. Elektrik tüketimi ölçülmedi.

## Araştırmayı devralacak kişi veya model için

1. [002 sonuçlarını](deneyler/002/SONUC.md) ve [003 planını](deneyler/003/README.md) birlikte oku. 002’de grup hatırlama ve vektörde ilişki saklama ayrı deneylerdi. 003’te tek karar sürecinde birleşiyorlar. Önceki ağırlıklara ihtiyaç yok.
2. [003 kodunu](deneyler/003/avul003.py) ve [denetimleri](deneyler/003/test_003.py) incele. Doğrulama başlangıçlarını ayrı tut. İlk ipucunda tamamlanan doğru bağları, yanlış açılan eski bağları ve üçüncü ipucundaki düzeltmeyi birlikte raporla.
3. Grup yapısını, vektörün katkısını ve küçülmenin unutma bedelini ayrı değerlendir. Aynı bayt sınırındaki kayıpsız adres listesi ve maske ile kıyasla. Paket boyuna ek olarak ortak sözlük maliyetini belirt.
4. Her deneyi ayrı dizinde tut. Olumsuz sonuçları da kaydet. Özel arşivlerden yalnız kimliksiz ölçümleri yayımla. Üstteki tabloya son doğrulanmış kararı ve sıradaki soruyu yaz.

## Ders 000 · Başlangıç deneyi

[Colab 000](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/000/AVUL_000.ipynb) · [Rapor](deneyler/000/SONUC.md)

Ajan dört yöndeki nesneleri kısa bir an görür. Keşif sırasında rastgele bir yöne uzanır ve yalnızca o seçimin bedeninde yaptığı değişimi hisseder. Nesnelerin adlarını ya da doğru yönü kimse söylemez. Sınavda görüntü kapandıktan sonra önce açlık, sonra aynı görüntü iziyle susuzluk sinyali verilir.

**Kendin dene.** Defterde sahne numarasını 7, keşif sayısını 96 olarak seç. İlk çalıştırmada ajan açken güneye, susamışken batıya yöneldi. Belleği sil ve aynı sahneye yeniden bak. Ardından keşif sayısını 0'dan 768'e çıkar.

| Deneme sayısı | 0 | 24 | 96 | 288 | 768 |
|---|---:|---:|---:|---:|---:|
| Doğru yön | %25,00 | %57,49 | %87,52 | %97,98 | %99,46 |

26 Aralık 2026 · Ders 000 · 8 bağımsız başlangıç, 3.072 sınav sahnesi ve 6.144 eşleştirilmiş karar. Aynı sahnede **iki ihtiyacı da** doğru karşılayan sahne sayısı 3.039. Görüntü izi silinince doğruluk %25’e, ihtiyaçlar eşitlenince %49,89’a indi.

## Küpler bize ne kazandırdı?

Üç eksende 27 hücre, birbirine 54 komşuluk bağıyla bağlı. Dört girişten merkeze ulaşabilecek yolları hesaplamak yeterli. Devre dışı kalan hücrelerin matris çarpımlarını atlıyoruz. Seçimi bu aşamada kod yapıyor. Ajan yalnızca eylemlerin bedensel etkisini tahmin etmeyi öğreniyor.

| Aynı sınav | Doğru karar | Hücre güncellemesi / sahne | Süre / karar |
|---|---:|---:|---:|
| Tüm küp | %99,46 | 108,00 | 72,84 µs |
| Girdiye göre seçilen yollar | %99,46 | 39,52 | 48,16 µs |
| Önceden belirlenen yollar | %99,46 | 45,00 | 42,62 µs |
| Küpsüz doğrusal model | %100,00 | 0 | 6,52 µs |

**Kararımız.** Gereksiz hesapları atlamak işe yaradı. Ancak sabit yollar daha hızlıydı. En iyi sonuç bu basit dünyada küpsüz modelden geldi. Üç boyutun üstünlüğü açık bir araştırma sorusu. Süreler tek CPU ortamında ölçüldü. Elektrik tüketimi ölçülmedi. [Altı karşılaştırma, bellek bedeli ve sınırlar](deneyler/000/SONUC.md)

## Ders 000’ı bilgisayarda çalıştır

Python 3.10 veya üzeri ve NumPy yeterli. Aşağıdaki komutları deponun ana klasöründe çalıştır. Birinci komut yalnızca NumPy eksikse gerekir.

```bash
python3 -m pip install numpy
cd deneyler/000
python3 -m unittest -v
python3 avul.py --quick
python3 avul.py --out kendi_kosum.json
```

Son komut sekiz başlangıcı çalıştırır ve yeni dosyaya yazar. Mevcut bir dosyanın üzerine yazmaz. [Colab defteri](deneyler/000/AVUL_000.ipynb) çizim için Matplotlib de kullanır. Hesap anahtarı ve Drive bağlantısı gerekmez.

## İki araştırma kolu

[Dibekgöz](https://github.com/ceceli33/Dibekgoz) bize ihtiyacın hangi davranışı değiştirdiğini, [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ise bir bağlantının gerçekten gerekli olup olmadığını nasıl sınayacağımızı öğretti. AVUL bu deneylerden soruları devralıyor. Kendi dünyasını, ağını ve deney kayıtlarını ayrı tutuyor.
