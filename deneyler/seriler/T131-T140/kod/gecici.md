# AVUL · Kalıcı sözcük ve iki geçici rakip

## Ölçüm öncesi plan

T136–137 için bu bağımsız bileşen deneyi ilk koşudan önce yazıldı. Deneyde sentetik olaylar kullanılacak. Kalıcı yanıt, o sırada sınanan öneri ve kanıt toplamış iki rakibin durumu birbirinden ayrılacak. Ölçen taraf doğru sözcüğü saklayacak. Öğrenci her anahtar için yalnız artan olay numarasını, önerilen sözcüğü ve aynı olayda bir kez verilen sonucu alacak.

**Kural.** Adaya +1 destek puanı ekle, −1 yalnız o adayı zayıflatsın ve sıfır hiçbir puanı değiştirmesin. Mevcut kalıcı cevabı doğrulayan +1 her iki rakibi birer puan zayıflatsın. Kalıcı cevabı çürüten işaret tek başına yeni bir sözcük öğretmesin. Sıfır puanlı rakibi kaldır. İki yer doluysa üçüncü olumlu aday daha zayıf rakibin yerini alsın. Puanlar eşitse desteği daha eski olan rakip çıksın. Kalıcı değişim ancak yeni destek alan rakip altı net puana ve diğer rakibe karşı en az iki puan farka ulaştığında gerçekleşsin. İki puan da altıya ulaşırsa ikisinden birer düş. Değişimde eski cevabı tek adımlık yedeğe taşı ve geçici alanı boşalt.

**T136 · Sınır ve geri dönüş.** Bir anahtarda aynı öneri için ilk altı olayın üç olası sonucunu bütün dizilerde sayacağım. Beş olayda erken değişim olmamalı. İki rakip dönüşümlü sunulduğunda toplam tekrar sayısı tek başına değişim getirmemeli. Kalıcı cevaba destek her ikisini de zayıflatmalı. Üçüncü aday, çelişkili kopya, geç kalmış olay, yanlış anahtar, kesinti, bozuk durum ve geri alma sınanacak. On anahtar 512 bayt içinde kalmalı. Geçici tek aday, iki rakip ve yedek birlikteyken geri açma aynı sonucu vermeli.

**T137 · Gürültü ve baskı.** T130'daki 990124–991147 tohumları ve 64 tur yeniden kullanılacak. Bir anahtarda bir tur bir olaydır. Aynı yanlış sözcüğü 64 tur öneren akış ile 32 turdan sonra o sözcüğün doğru olduğu eşli akışı ayrı ölçeceğim. Her olayda T130'un ilk işareti alınacak. %15 hatayı bir, dört veya 64 turluk bloklarla üreteceğim. Tam dondurma, T130'daki beş işaretli tekrar denemesi ve tek işaretli puan taşıma karşılaştırılacak. Olay maliyetleri ayrıca ölçülecek. Yeni modül ilk hatadan sonra da çalışacağından ilk yanlış yazma ve son kalıcı yanıt ayrı sayılacak. Değişim öncesi yanlış yazanlar temiz geçişe girmeyecek. Zamanından önce kullanılan geçici cevapların maliyeti de ayrıca sayılacak.

**Baskı ve eskiye dönüş.** Kayıtlı doğruya karşı 1, 4, 5, 6, 8 ve 32 olay art arda yanlış olumlu destek alacak. Sonraki 12 olay eski doğruyu destekleyecek. Kalıcı yanlış sayısı, geçici yol kullanılsaydı oluşacak yanlış sayısı ve eskiye dönüş gecikmesi ölçülecek. Aynı baskının gerçek değişimle gözlemsel olarak özdeş olduğu sınır açıkça raporlanacak.

**Karar.** Her gürültü koşulunda 64 turda hiç yanlış yazmamış kayıt oranı en az %95, 32 turu koruyup sonraki 32 turda temiz geçiş yapan oranı en az %90 olmalı. İki eşiği birlikte değerlendireceğim. Bunlar üretim için yeterlilik ölçütü değildir.

## Sonuçlar

[gecici.py](gecici.py) ve [sayısal kayıt](../sonuclar/T137.json) yalnız bu bağımsız deneyin ölçümlerini içeriyor. T130 karşılaştırması eski ana öğrenciyi çalıştırmadan, aynı rastgele çekilişler ve önceki karar kurallarıyla tekrarlandı.

### T136 · Yanıtı ne değiştiriyor?

Altı işaretin 729 olası dizisinde beşinci olay bitene kadar kalıcı cevap hiç değişmedi. Altıncı olayda yalnız altı olumlu işaret içeren dizi yeni yanıtı kalıcılaştırdı. İki farklı yanlış sözcüğe dönüşümlü olarak 128 olumlu işaret verildiğinde ikisi de beş puanda kaldı. Birine art arda iki ek destek gelince o sözcük kalıcı oldu.

Her kayıt için kalıcı cevaba olumlu destek verildiğinde iki rakibin de puanı dörtten üçe indi. Üçüncü olumlu öneri, eşit puandaki iki rakipten desteği daha eski olanın yerini aldı. On kayıtta on sonuç da beklenen sırayla eşleşti.

Öneri ile kanıt arasındaki 60 kesintinin tümünde geri açılan durum, olay bitiminde kesintisiz kopyayla bayt bayt aynı oldu. On anahtarda kalıcı yanıt, yedek, bekleyen öneri ve iki rakip aynı anda doluyken **300 bayt** ölçüldü. Tek bir anahtarın 29 baytlık bölümü ile dosyanın 10 baytlık ortak üstbilgi ve denetim alanı hesaba dahildir. Python nesneleri ve diğer ağlar bu boyuta girmez. Kayıt 300 ayrı noktada kesildi. Her baytın bir biti de ayrı bir kopyada değiştirildi. Bu 600 hata ve sağlama toplamı güncellenmiş on biçim hatası reddedildi. Açık öneri kapatıldıktan sonra yedeğe dönme on anahtarda da çalıştı.

### T137 · Öğrenme ve koruma ayrı sonuçlar verdi

Her koşulda 1.024 başlangıç ve 64 tur vardı. Kayıtlı sözcük 0, sürekli önerilen sözcük 1 idi. Sabit dünyada 0 doğru kaldı. Değişen dünyada 33. turdan itibaren 1 doğru oldu. İlk 32 turu doğru geçirip sonraki 32 turda yeni cevabı benimsemek temiz geçiş sayıldı. İlk hatayı erken yapan bir model son cevapta tesadüfen doğru olsa bile bu işareti alamadı.

| Hatanın süresi | Sabit dünyada bozulan | İlk 32 turda bozulan | Temiz geçiş | Değişim sonunda doğru | Ortanca geçiş | İki ölçüt |
|---|---:|---:|---:|---:|---:|---|
| Bağımsız işaret | 0 | 0 | 1.024 | 1.024 | 8 tur | Geçti |
| Tur içindeki ortak işaret | 0 | 0 | 1.024 | 1.024 | 8 tur | Geçti |
| Dört tur | 263 | 138 | 882 | 1.020 | 6 tur | Kaldı |
| 64 tur | 143 | 143 | 881 | 1.024 | 6 tur | Kaldı |

Yeni modül bir turda tek işaret alıyor. İlk iki satırın ilk işaret dizileri aynı olduğundan bunlar bağımsız iki tekrar sayılmaz. Tek adayın sürekli önerildiği bu düzende T130'un tur başına tek işaretli koluyla ilk değişim turu her satırda aynı çıktı. İkinci rakip yuvasının katkısı bu tek adaylı deneyden çıkarılamaz.

T130'un 3/5 kuralıyla reddedilen isteği her tur yeniden açma, bağımsız koşulda 838 kaybı ve 441 temiz geçişi yeniden verdi. Sabit koşulda 110.318, değişen koşulda 79.124 işaret kullandı. Yeni modül her iki koşulda da 65.536 işaret kullandı. Tam dondurma sabit dünyada hiç kaybetmedi, daha sonra değişen 1.024 kuralın hiçbirini öğrenmedi. Önceki deneyin aynı tohumlarını kullanmak karşılaştırma sağlar. Bu tekrar yeni bir örneklem sunmaz.

### Yanlış geçicinin bedeli

Kanıt işlendikten sonra en yüksek puanlı geçici cevabı varsa hemen kullanmak, bağımsız hatalı sabit akışta 65.536 yanıtın 11.402'sini bozdu. Kalıcı cevabın yanlış sayısı sıfırdı. Değişen akışın tümünde geçiciye öncelik 6.098, kalıcı yolu beklemek 7.163 yanlış üretti. Sonuçlar, en son işaret görüldükten sonraki yanıtları ölçüyor. İşaret gelmeden önceki ilk eylemi ölçmüyor.

Ayrı baskı deneyinde gerçekte doğru olan sözcük sabit tutuldu. Yanlış sözcüğe art arda olumlu destek geldi, ardından 12 olayda eski doğru önerilip desteklendi.

| Yanlış olumlu olay sayısı | Kalıcı cevapta yanlış adım | Geçici öncelikli yanlış adım | Kalıcı yanıtın düzelmesi için doğru olay |
|---:|---:|---:|---:|
| 1 | 0 | 1 | 0 |
| 4 | 0 | 7 | 0 |
| 5 | 0 | 9 | 0 |
| 6 | 6 | 6 | 6 |
| 8 | 8 | 8 | 6 |
| 32 | 32 | 32 | 6 |

Altı kesintisiz olumlu işaret hem gerçek değişimde hem yanlış ortak geri bildirimde aynı yazma kararını verir. Yeni kanıt olmadan birinin hangisi olduğunu bu düzen belirleyemez. Otomatik dönüş için eski değerin yeniden önerilmesi gerekir. Yalnız yeni sözcüğün çürütülmesi eski değeri kendiliğinden doğrulamaz.

### Sonradan eklenen rakip sayısı karşılaştırması

İlk sonuçlardan sonra ikinci rakip yuvasının katkısı için 14013600–14014111 tohumlarında 512 yeni akış kullanıldı. Her turda alternatiflerden biri eşit olasılıkla önerildi. İlk 32 turda 0 doğruydu. Son 32 turda 1 doğruydu. Sonuçların %10'u belirsizdi. Diğerlerinin işareti %15 olasılıkla ters çevrildi. Tek yuva kontrolünde olumlu destek alan farklı rakip mevcut rakibin yerini aldı. Diğer kurallar ve görünen olaylar eşlendi.

| Alternatif sayısı | Son hedefe en az altı olumlu işaret gelen akış | Tek yuva ile temiz son doğru | İki yuva ile temiz son doğru |
|---|---:|---:|---:|
| 2 | 511 | 349 | 480 |
| 3 | 480 | 157 | 362 |
| 9 | 62 | 5 | 28 |

İlk 32 turda hiçbir kolda yanlış kalıcı değişim görülmedi. Dokuz alternatifte 512 akışın yalnız 62'sinde son hedef sözcüğe altı olumlu işaret geldi. Buna hedeften önce gelen hatalı olumlu işaretler de dahildir. Kalan 450 akışta bu eşikle kalıcılaştırmak baştan olanaksızdı. İki rakip yuvası daha fazla fırsatı değerlendirdi. Seyrek öneri sınırını aşamadı.

## Kullanım

```python
from gecici import Gecici

b = Gecici()
b.basla(0, 4)
for olay in range(6):
    assert b.oner(0, 7, olay)
    assert b.aday(0) == 7
    assert b.kanit(0, olay, 1)
    assert b.oku(0) == (4 if olay < 5 else 7)
b = Gecici.restore(b.dump())
assert b.geri_al(0) and b.oku(0) == 4
```

- Anahtar ve sözcükler 0–9 aralığındaki tam sayılardır. Olay kimliği anahtar başına artan yerel uint32 sayacından gelir. Sayaç sarmaz. Aynı kaydı yeniden başlatmak reddedilir.
- `oner(k, aday, olay)` yeni olay açar. `kanit(k, olay, yon)` o olayın tek sonucunu alır. Bekleyen öneri bitmeden yeni bir öneri işlenmez. Yanlış sıra ve tekrarlar `False` döndürür. Belirsiz sonuç için 0 gönderilebilir.
- `oku(k)` kalıcı değeri verir. `aday(k)` olay açıkken geçici öneriyi, öneri kalıcı değerle aynıysa `None` döndürür. Olay kapanınca en yüksek puanlı rakibi veya `None` verir. Puanlar eşitse en yakın zamanda destek alan rakip öne geçer. `durum(k)` iki rakibin puanlarını ve destek olaylarını içerir.
- `geri_al(k)` açık olay yokken tek yedek değeri geri yükler, rakipleri temizler ve olay sırasını korur. `dump()` ile `Gecici.restore(raw)` geçici alanı ve yarım olayı da taşır. CRC32 kazara değişmeyi sınar. Kaynağı doğrulamaz.

Klasör içinde `python -B gecici.py` sonucu standart çıktıya yazar. Python 3.10 veya üstü yeterlidir.
