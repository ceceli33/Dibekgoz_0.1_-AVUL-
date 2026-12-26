# AVUL 005 R1 · Başlangıç ile sonuç arasında ne oldu?

[**Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/005/AVUL_005.ipynb) · [Python kodu](avul005.py) · [Denetimler](test_005.py) · [004 bulguları](../004/SONUC.md)

**Tamamlandı · [Sonuç raporu](SONUC.md) · [Toplu ölçümler](sonuc.json) · [Denetim](denetim.py) · [Ek kontroller](ek_kontrol.py)**

14 ölçütten taramada 7’si, doğrulamada 8’i geçti. Üç adımlı 32 yolun 30’u, dört adımlı 32 yolun 9’u bulundu. Ek sorular kararı geri çekebildi. Hatalı bağlantılar sabit kaldı.

**Deney planı.** 004-D’de 30 olası işlem sırasını kod hazırladı. Dört gürültülü gösterim sonunda öğrenci 96 işaretin 92’sini doğru sırayla kabul etti. 005-D’de bu listeyi ana öğrenciden kaldırıyoruz. Öğrenciye hangi hareketlerin kullanıldığı, sayıları, sıraları ve ara durumlar gösterilmiyor.

| Bölüm | Öğrenci ne yapıyor? | Başarının karşılığı |
|---|---|---|
| A · Seçici kayıt | Her gözlemi kalıcı eşlemeye katıp katmayacağına karar verir. | Daha az yazmayla doğru konumları öğrenir. |
| B · Bağlantılar | Değişen taleple tek tek bağlar açar, desteği kaybolanları siler. | Bağ sayısı azalır, görev başarısı ve geri öğrenme korunur. |
| C · Dünyalar arası aktarım | Farklı haritalarda ortak işlem sırası öğrenir. | Hedef dünyada birleşik hareket örneği görmeden doğru çıktı verir. |
| **D · Gizli yol** | Bir hareketi tekrarlayabilir, gereksiz adımları atlayabilir ve kararını sorgulayabilir. | Hem gerçek sırayı bulur hem de görülmemiş girdileri çözer. Yanıltıcı işaretleri ayırır. |

A’nın çıkardığı adresler C ve D’nin temel hareketlerini oluşturur. B aynı koşuda bağımsız bir ağ ölçümüdür. Her başlangıçta öğrenme sıfırdan başlar. Hazır dil modeli, Transformer, GPU veya önceki özel deney kayıtları gerekmez.

## 005-D · Öğrenci işlem yolunu nasıl öğreniyor?

Bir işaretin anlamının **D → E → B → D** olduğunu düşünelim. Öğrenci bu diziyi görmez. Beş noktanın başlangıç konumlarını ve işlemler bittikten sonra beş noktanın yaklaşık nerede olduğunu görür. Aynı işaretin farklı örneklerinde aynı gizli dizi kullanılır. Amaç önce diziyi çıkarmak, sonra daha önce görmediği 24 girdiye uygulamaktır. Her gösterimde sonucun bir veya iki üyesi başka üyeyle değiştirilir. Doğru üyelerin hangileri olduğu gizlidir.

```mermaid
flowchart TD
    A["Tek hareketlerin gürültülü gözlemleri"] --> M["A · Altı öğrenilmiş adres haritası"]
    M --> G["Dört seçim kapısı"]
    I["Başlangıç kümesi"] --> G
    G --> P["Yumuşak çıktı"]
    P --> L["Son gözlemle örtüşme"]
    O["Gürültülü son küme"] --> L
    L -->|10 güncelleme| G
    G --> H["Boş adımları çıkar ve yolu seç"]
    H --> Q{"Yeterli kanıt var mı?"}
    Q -->|Evet| Y["Yeni girdileri tahmin et"]
    Q -->|Hayır| R["Reddet"]
    Y --> V["Ek kolda dört soru seç"]
    V --> K["Kararı koru veya geri çek"]
```

### Hazır olan kısım ve öğrenilen kısım

Altı hareketin her biri 24 konumun bir permütasyonudur. Kod, ardışık en fazla dört işlem yapılabileceğini varsayar. Her kapı altı hareketle birlikte bir de hiçbir şey değiştirmeyen geçişi kullanabilir. Aynı hareket birden fazla kapıda seçilebilir. Her işaretin her başlangıcında **4 × 7** ayarlanabilir sayı vardır. Kapılar bir önceki durumdan gelen bilgiyi taşır. Ağ kendi yürütme algoritmasını veya hareket ailesini icat etmez.

1. İlk durumda etkin adresler 1, kalanlar 0’dır. Her kapı yedi seçeneğin oluşturacağı durumları softmax ağırlıklarıyla toplar. Eğitim boyunca ara durumlar kesirli olabilir.
2. Son durumla gürültülü gözlemin ortak etkinliği ölçülür. Diğer kapılar sabitken tek kapıyı tek bir harekete yönlendirmenin puanı ileri ve geri iletilen değerlerden hesaplanır. Bu aynı zamanda o seçeneğin karışım ağırlığına göre kısmi türevdir. Birim test bağımsız ileri hesapla denetler.
3. Her kapıda bu yedi değerin ortalaması çıkarılır. Standart sapmaya 0,005 eklenerek ölçeklenir. Yeni puan, eski puanın 0,8 katı ve bu sinyalin 1,1 katı toplamıdır. Bu sezgisel güncelleme 10 kez uygulanır. İşaret başına sekiz rastgele başlangıç kullanılır. İlk puanların standart sapması 1,1’dir ve boş geçişe 1,1 eklenir.
4. Her kapıda en yüksek puanlı seçenek kalır. Boş geçişler çıkarılır. Sekiz son yol gösterim isabetiyle puanlanır. Boş yol, 0,56’dan düşük uyum ve farklı yollar arasında en yüksek puanda eşitlik ret nedenidir. Aynı yolu farklı boşluklarla bulmak eşitlik sayılmaz. Eşitlik yalnız o yöntemin denediği yollar arasındadır.

Ana öğrenci bütün dizileri listelemez. Yumuşak hesap tüm seçenekleri her kapıda kullanır. Sekiz ayrık son yol puanlaması, 1.554 yolu taramaya kıyasla işlem veya enerji tasarrufunu kanıtlamaz. Gizli dizinin yalnız gösterimlerden her zaman tek türlü belirlenebildiğini varsaymıyoruz.

### Sınav ve yanıltıcı durumlar

Her dünyada 32 işaret karıştırılır. İlk **1, 2, 4, 8** gösterimle ayrı öğrenmeler aynı yeni girdilerde sınanır. Ana ölçüm **8** gösterimdedir. Bir başlangıcın A, C ve D bölümlerinde her beşli girdi yalnız bir örneğe ayrılır. Karşılaştırma yöntemleri aynı örnekleri kullanır.

| İşaret | Adet | Neyi ortaya çıkarır? |
|---|---:|---|
| Bilinen hareketlerle kurulabilen | 16 | Bir, iki, üç ve dört adımlı dörder yol. İki ve üstü adımlarda ikişer yol tekrar içerir. |
| Rastgele | 8 | Bildiği işlemlerle ilgisiz bir dönüşümü kabul etme eğilimi |
| Yakın kural | 4 | Üç adımlı bir yolun iki kaynak adresinin hedefleri yer değiştirdiğinde istisnayı kaçırma |
| Sınır ötesi | 4 | Beş gerçek adımı dört kapıyla açıklamaya çalışma |

**Yakın kural tuzağı.** İki adresin ikisi birden seçilmişse veya ikisi de seçilmemişse sonuç değişmez. Rastgele bir girdide ayrım olasılığı 2 × (5/24) × (19/23) ≈ %34,4’tür. Bu yüzden özellikle gerçek cevabın eski yoldan ayrıldığı yeni sorgular için ayrıca tam isabet sayılır. Rastgele ve uzun kontrol kuralları üretildikleri aileye göre adlandırılır. Başka bir kısa yolla rastlantısal eşdeğerlik matematiksel olarak dışlanmaz.

**Öğrenci kendi kararına itiraz edebilir mi?** İlk karar dondurulduktan sonra kabul edilen her işaret için dört yeni denemeye izin verilir. Her turda 12 yeni girişten birini seçebilir. Dördünü seçtikten sonra sonuçları alır. Önceki örneklerde etkin olup beklenen hedefi eksik kalan her adres için eksik sayısı, görülme sayısının bir fazlasına bölünür. Bir girişin puanı en yüksek riskin iki katından beş riskin toplamının çıkarılmasıyla bulunur. Öğrenci şüpheli bir adresi diğerlerinden ayırmaya çalışır. Rastgele kontrol aynı havuzların ilk öğelerini alır. İki yöntem aynı sayıda ek gözlem alır.

Bu iki ek kolda hata sayısının bir veya iki olduğu bilgisi verilir. Dört gözlemden herhangi birinde aday yolun isabeti üç ya da dört değilse ilk kabul geri çekilir. İlk ret geri alınmaz. Yeni yol öğrenilmez. Bu ek bilgi sekiz gösterimlik ana puana karışmaz. Hatalı bir temel harita, doğru yolu da reddettirebilir.

### D’nin kontrolleri

| Kol | Bilgi veya işlem farkı |
|---|---|
| `D_1`, `D_2`, `D_4`, **`D_8`** | Aynı gösterim dizisinin farklı uzunlukları |
| `D_init` | Kapılar güncellenmez. Aynı sekiz başlangıçtan gösterimleri en iyi açıklayan aday seçilir. |
| `D_draw` | Uzunluk 1–4 arasında eşit olasılıkla çekilir. Rastgele 128 yol denenir. |
| `D_mix` | Gösterim sonuçları aynı işaretin girdilerine göre bir sıra kaydırılır. |
| `D_agree`, `D_random`, `D_all` | Kapılar aynı kalır, temel hareketleri öğrenen A yöntemi değişir. |
| `D_30` | 004’teki 30 tekrarsız sıralı çift. 005’teki kabul kuralını kullanır. |
| `D_1554` | 6 + 36 + 216 + 1.296 olası boş olmayan yolun tamamı, öğrenilmiş haritalarla taranır. Tanısal karşılaştırmadır. |
| `D_base` | Sıfırdan doğrudan eşleme, en yakın örneği kopyalama ve girdiyi değiştirmeme. Her zaman yanıt verirler. |
| `D_probe`, `D_randprobe` | Öğrencinin seçtiği dört yeni deneme veya dört rastgele denemeyle ilk kararı tekrar sına. |

## 005-C · Aynı sıra farklı dünyalarda işe yarar mı?

Bağımsız bir işaret grubu için üç kaynak dünya ve bir hedef dünya kullanılır. Her dünyada altı harekete ait konum eşlemeleri rastgele yeniden üretilir. **İşaret kimlikleri ve temel hareketlerin kanal numaraları hizalıdır.** Bir işaretin temsil ettiği sıra ortaktır. Hedef dünyada tek hareketler A ile öğrenilir. O dünyanın birleşik hareketlerinin örnekleri sıra öğrenimine hiç girmez. Kaynakların geri bildirimleri ortak kapılarda ortalanır. Kaynaklarda bulunan sıra hedefin kendi adres eşlemeleriyle uygulanır.

- `C_pool` üç dünyadan ikişer gösterim alır. `C_six` tek dünyadan altı, `C_two` iki gösterim alır. İlk iki kolun birleşik örnek bütçesi eşittir. Üç farklı temel haritayı öğrenmenin ek maliyeti vardır.
- `C_mix` ikinci ve üçüncü dünyada işaretleri kaydırır. `C_old` doğru kaynak eşleşmesini korur, hedefte ilk dünyanın eski adreslerini kullanır. Sonuç ile gizli sırayı öğrenme ayrı değerlendirilir.

## 005-A · Hangi gözlem hafızaya yazılmalı?

Her dünyada altı hareketin her biri 24 adresi birebir başka adreslere eşler. Her hareket için 96 farklı giriş gelir. Her girişte beş adres etkindir. İki duyu aynı sonucu gürültülü görür. Sırasıyla %24, %30, %22 ve %24 olasılıkla 0, 1, 2 veya 4 doğru adres yanlış adreslerle değiştirilir. İki duyu için hata sayısı ortaktır. Ayrıca %18 olasılıkla ikinci gözlem ilkinin aynısıdır. Bu yüzden oybirliği yanılabilir.

**Yazma kararı nasıl öğreniliyor?** 5010–5020 arasındaki 11 hazırlık tohumunun her birinde dörder ayrı dünya kurulur. Her hareketin ilk 0, 4, 8, 16, 24, 32, 48 veya 64 kaydı geçmiş kabul edilir. Sıradaki dört adayın her biri aynı geçmişe tek başına eklenir. Hiçbirinin eklenmediği duruma göre izleyen 24 girişte iki duyuyla ortalama örtüşme ne kadar değişiyor? Hazırlık hedefi bu farktır. Böylece 8.448 aday için dokuz katsayılı, L2 düzenlemeli doğrusal bir tahminci öğrenilir. Aynı geçmişi veya gelecek gözlemlerini paylaşan adaylar bağımsız deney tekrarı sayılmaz.

**Yeni dünyada** katsayılar sabittir. Her hareketin yazıcısı yalnız o ana kadar tuttuğu kayıtların eş etkinlik tablosunu ve o anki gözlemi kullanır. İki duyunun uyumu, tam eşitliği, gözlemin önceki tablonun beş tahminiyle örtüşmesi ve biriken kayıt sayısı karara girer. Beklenen artış 0,75 yüzde puanı aşarsa kayıt tabloya eklenir. Bu eşik geliştirme provalarında (5001, 5003) seçildi. Yazılacak adet önceden verilmez. İlk ve son 24 girdideki yazma oranları da ölçülür.

Her kolda seçilen girdilerin ve iki duyunun merkezlenmiş eş etkinlikleri tamsayıyla toplanır. En yüksek değerden başlayarak boş kaynak ve hedefler eşleştirilir. Eşitlikte önce kaynak, sonra hedef sırası kullanılır. Haritanın yönü kaynaktan hedefe doğrudur. Temiz haritayı yalnız veri üreticisi ve dış değerlendirici bilir.

| Kol | Hangi kayıtları kullanır? |
|---|---|
| `learned` | Her kayda geldiği anda ayrı karar verir. |
| `random` | Her hareket için öğrenen kadar kaydı akış tamamlandıktan sonra rastgele seçer. |
| `agree` | Aynı adedi akışın tamamından, iki duyunun örtüşmesine göre seçer. Eşitlikte erken kayıt kazanır. |
| `all` | 576 kaydın tamamını kullanır. |

`kept` seçilen kayıt sayısının 576'ya oranıdır. Bu ölçü yazma sıklığını gösterir. Sabit boyutlu eş etkinlik tablosu yerinde kalır ve yazıcı tüm adayları inceler. Bellek baytı, çalışma süresi veya enerji tasarrufu için ayrı ölçüm gerekir.

## 005-B · İhtiyaca göre bağlantı açma ve silme

Bu küçük bağımsız sınamada bir kaynak uyarıldığında sinyalin bir adımda hangi komşulara ulaşacağını tahmin ediyoruz. Buradaki öğrenciler diğer bölümlerin kararlarını etkilemez.

24 kaynağın her biri kendisi dışındaki 23 adresten ikisine sürekli bağlı. İlk genişlemede o kaynağın rastgele seçilmiş 4–7 ek komşusu etkinleşir. Sonra yalnız iki temel komşu kalır. Aynı ek komşular son evrede geri döner. Kaynak başına 120 tur var. Sıfırdan sayınca genişleme 16–24, daralma 41–48, geri dönüş 86–95 arasındaki rastgele turlarda başlar. Bu zamanlar her kaynakta ayrı çekilir. Öğrenciye geçişler, evre, gerçek komşular veya bağlantı sayıları verilmez.

**Önce tahmin, sonra gözlem.** Başlangıçta öğrenilmiş bağ yoktur. Öğrenci desteği en az 0,30 olan bağları etkinleştirir. Değerlendirici tahmini temiz hedefle karşılaştırır. Ardından bütün kollar aynı hatalı gözlemi görür. Eşit olasılıkla bir gerçek komşu çıkarılır veya bir ilgisiz adres eklenir. Öğrenci her saklanan bağın desteğini, eski desteği ile o turda görülme göstergesinin ortalamasına günceller. Yeni adres ancak şu an ve önceki iki gözlemden en az birinde görülmüşse 2/3 destekle eklenir.

- **Seyrek ağ** desteği 0,06’nın altına inen bağı siler. Sabit bir bağlantı kotası yoktur.
- **Budamasız ağ** aynı okuma eşiğini kullanır. Zayıflayan bağları da saklar ve desteğini günceller. Bir gözlem eski bir bağı yeniden etkinleştirebilir.
- **Sabit küçük ağ** kaynak başına üç yuvalıdır. Adresleri değiştirebilir. Seyrek kuralın ardından gerekirse desteği en yüksek üç bağı tutar. Eşitlikte küçük adres önce gelir.

**Ölçüm.** Her başlangıçta 24 kaynağın doğru pozitifleri toplanır. F1, doğru pozitiflerin iki katının tahmin ve hedef sayıları toplamına oranıdır. `f1`, `full_f1` ve `static_f1` tüm turları kapsar. `return_f1` dönüşün ilk altı, `late_f1` deneyin son altı turunu ölçer. Aynı pencereler budamasız kolda `full_` önekiyle verilir.

`cost` ve `full_cost` her tahminden önce tutulmuş yönlü bağ sayılarının toplamıdır. `static_cost` baştan ayrılan üç yuvayı her tur sayar. `savings = 1 − cost / full_cost` budamasız kola göre bağ × tur tasarrufudur. İki gözlemlik ortak geçmiş, geçici adaylar, Python nesneleri ve güncelleme maliyeti bu sayıya dahil değildir. Bu ölçüden süre, RAM veya enerji kazancı çıkarılamaz.

`peak`, `valley` ve `final` ilk genişlemenin, daralmanın ve son genişlemenin son altı turundaki ortalama toplam saklı bağ sayısıdır. Pencereler her kaynağın kendi geçişine göre hizalanır. `grown` ve `pruned` yanlış adresler ve tekrarlar dahil bütün ekleme ve silmeleri sayar. `possible` gerçek ek bağların toplamıdır. İlk genişleme sonunda kayıtta olup dönüş öncesinde silinmiş gerçek ek bağlar `lost`, bunlardan son tahminde tekrar kayıtta olanlar `revived` ile sayılır. Yeniden kayıt için gözlem gerekir. Bu ölçüm kalıcı arşivden anında hatırlamayı göstermez.

## Önceden belirlenen 14 pilot kararı

Her panel sekiz başlangıçtan oluşur. İlk panel tarama, ikincisi bağımsız doğrulamadır. Sonuç kararı doğrulama paneline dayanır. Her işarette 24 yeni sorgu vardır. C ve D için doğrulamada ayrı ayrı 128 açıklanabilir işaret ve 3.072 yeni sorgu bulunur. Bunlar aynı dünyalardaki haritaları paylaşır. Bağımsız birim başlangıçtır. Aşağıdaki kararlar için ortalama farklar yuvarlanmadan hesaplanır. **Üstün** koşulu, belirtilen ortalama puan farkıyla birlikte en az 6/8 başlangıçta pozitif fark gerektirir. Bir puan 0,01 farktır. Ölçütler ayrı değerlendirilir.

- `path` ve `length` ret olsa da önerilen yolun veya uzunluğun doğru olma oranıdır. `recovered` hem doğru sıra hem kabuldür. Temel hareketlere ilişkin tek tek adres hataları olsa bile sıra doğru bulunabilir.
- `exact` beş hedefin de doğru olduğu sorgu oranıdır. `f1` beş hedeften bulunanların ortalama payıdır. Bu ikisinde reddedilen bilinen işaretlerin **tüm sorguları sıfır** alır. `forced` ret kararını kaldırınca alınan F1’dir.
- D’de özel bir kol belirtilmedikçe sekiz gösterimlik ilk karar kullanılır. Bilinenleri bulma ve yabancı işareti kabul etme farklı paydalardadır. Yakın kurallarda ve beş adımda başarı iddiası için yalnız genel F1 yeterli değildir.

| Karar | Koşul |
|---|---|
| A · Seçim | Yazma oranı ≤ %60. Adres isabeti tüm kayıtlara göre en çok 3 puan düşük ve rastgele seçime göre 2 puan üstün. |
| A · Uyum | Adres isabeti basit uyum kuralından 1 puan üstün. |
| B · Yapı | Daralmada bağ sayısı ilk genişlemenin en çok %60’ı, sonunda en az %90’ı. Kaybolan gerçek ek bağ olmalı ve en az %90’ı tekrar kurulmalı. |
| B · Maliyet | Bağ × tur tasarrufu ≥ %25. F1 budamasızdan en çok 3 puan düşük ve sabit küçük ağdan 10 puan üstün. |
| B · Dönüş | Dönüşün ilk altı turunda F1 kaybı budamasıza göre en çok 5 puan. |
| C · Aktarım | Doğru yol ve kabul ≥ %55. F1 eski adres ve karışık işaret kontrollerinden ayrı ayrı 20 puan üstün. |
| C · Çeşitlilik | Üç kaynaktan ikişer gösterim tek kaynaktan altı gösterime göre F1’de 3 puan üstün. |
| D · Yol | Doğru yol ve kabul ≥ %60, eksiksiz ≥ %45. F1 güncellemesiz ve karışık kollardan 15’er, doğrudan eşleme ve kopyadan 10’ar puan üstün. |
| D · Karmaşık yollar | Doğru yol ve kabul üç adımda ≥ %50, dört adımda ≥ %25 ve tekrarlı yollarda ≥ %40. |
| D · Örnekleme | F1, 128 rastgele yoldan 10 puan üstün. |
| D · Tam tarama farkı | F1 tam taramadan en çok 10 puan düşük. |
| D · Yabancı | Rastgele işlemlerde kabul ≤ %10 ve beş adımda ≤ %15. |
| D · Yakın kural | İki adresi değişen kuralı kabul ≤ %20. |
| D · Soru seçimi | Ek sorularla yakın kabulü rastgele sorulara göre 10 puan daha fazla azaltmada üstünlük. İlk karara göre doğru yol ve kabul kaybı en çok 5 puan. |

### Çalıştırma ve denetleme

Colab’da tek hücreyi çalıştırın. **E** ve Drive izniyle 004’teki yazma ve geri okuma kontrolü korunur. Her çalıştırma AVUL/005 altında yeni bir klasör açar. Ham ve özet JSON dosyaları doğrulanınca bütünlük kayıtlarını içeren TAMAM.json yazılır. **DRIVE KAYDI DOĞRULANDI · 2/2** mesajını kontrol edin. Ön kontrol başarısızsa deney başlamaz. Hesaplama sonrası yazma veya eşitleme sorunu çıkarsa yerel ZIP yedeği hazırlanır. **H** veya boş yanıt Drive’a bağlanmadan ZIP indirir. Defter özel kayıtları GitHub’a göndermez.

Bilgisayarda Python 3.10+ ve NumPy ile bu klasörde aşağıdaki komutlar çalışır. Defter ayrıca Matplotlib kullanır.

```bash
python3 -m unittest -v
python3 avul005.py --quick
python3 avul005.py --out kosu.json
```

Prova yalnız 5001 ve 5003 geliştirme başlangıçlarını kullanır. Bunlar protokolü geliştirmek için görüldü. Deney ölçütleri bilimsel kesinlik veya istatistiksel anlamlılık ilan etmez. Tam çalıştırma 16 farklı başlangıç kullanır. Çıktıda `runs` her başlangıcın 22 ölçüm grubunu ve önceden tanımlı örneğini içerir. `results` altında `tarama` ve `dogrulama` ayrıdır. `table` başlangıç ortalamalarını, `totals` toplam sayıları, `decision` eşikleri ve eşlenik farkları içerir. Süre tek ortamın ölçümüdür.
