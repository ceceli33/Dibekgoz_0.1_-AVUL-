# AVUL 006 · Hangi bağlantı değişti ve yeni kanıt onu düzeltebilir mi?

[**Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/006/AVUL_006.ipynb) · [Python kodu](avul006.py) · [Yazılım testleri](test_006.py) · [005 bulguları](../005/SONUC.md)

**Durum · R1 deneyi hazır.** Tam koşunun sonuçları bekleniyor. CPU yeterli. Hazır model, önceki koşu veya kişisel veri gerekmiyor.

[005-D](../005/SONUC.md) sekiz örnekten 128 gizli yolun 103’ünü çözdü. Öğrenci kendi sorularıyla sekiz yanlış kabulü geri çekebildi. Ancak bağları yeniden yazamadığı için eski kuralın yanlış cevap verdiği 249 ayırt edici sorguda tam isabet sağlayamadı. **006-D’nin ana sorusu, öğrencinin hatalı bağlantıyı değiştirerek daha önce görmediği girdilerde eski yanlışlarını düzeltebilmesi.** Ayrıca öğrenciye soru seçme hakkı vermenin yararını aynı sayıda rastgele soruyla karşılaştırıyoruz.

| Bölüm | Öğrenci ne yapıyor? | Karar için neye bakıyoruz? |
|---|---|---|
| A | Hatalı kaynakları arıyor. | İlk şüpheliler ve önerilen değişikliklerin gerçek adreslerle örtüşmesi |
| B | Eski haritayı koruyor, değişen bağlantıları ayrı yazıyor. | Sağlam bağlar, eski bağlamdaki başarı, yazılan bağlantı sayısı |
| C | Sık yinelenen kısa hareketleri bir araya getiriyor. | Eşit aday bütçesinde 4–6 adımlı yolları bulup kabul etme |
| **D** | **Soru seçiyor, yeni eşleme öneriyor, denetliyor ve gerekirse yeniden deniyor.** | **İlk denetim sonrası tam düzeltme, doğruyken bozulan cevaplar, geçici değişikliği kalıcı yazma ve ek soruların katkısı** |

## 006-D · Bir düzeltmenin izlediği yol

Örneğin beş etkin kaynaktan biri artık başka bir hedefi açıyor. Eski ve yeni kuralın aynı çıktıyı verdiği bir soru bu hatayı açığa çıkaramaz. Öğrenci hangi hedeflerde kararsız kaldığını hesaplar. Önce belirsizliği yüksek bir girdi seçer. Bir düzeltme önerdiğinde de eski ve yeni kuralın en farklı sonuçları verdiği girdilerle önerisini sınar. Her cevapta beş hedeften rastgele bir ya da ikisi yanlış adreslerle değiştirilir.

```mermaid
flowchart TD
    A["64 geçmiş gözlemle eski haritayı öğren"] --> B["Yeni ortamdan 8 örnek al"]
    B --> C["20 adaydan 1 soru seç ve cevabı gözle"]
    C --> D{"12 soru tamam mı?"}
    D -->|Hayır| C
    D -->|Evet| E["Yeni bağlantıları öner"]
    E --> F{"4 kontrol sorusunda toplam fark en az 2 mi?"}
    F -->|Evet| G["Değişen bağları kaydet"]
    F -->|Hayır| H["Eski haritayı kullan"]
    H --> I["İlk kararı yeni girdilerle puanla"]
    G --> I
    H -->|Sadece reddedilen değişiklik| J["4 ek soru ve 4 yeni kontrol"]
    J --> K["İkinci kararı ayrı puanla"]
```

Puanlamayı ayrı bir değerlendirici yapar. Öğrenci puanları, sınav girdilerini ve doğru cevapları görmez. İlk kararla ikinci karar aynı sınavda karşılaştırılır. İlk denetimde reddedilen önerilerde eski harita cevap üretir. Her sorguya cevap verilir.

### Dünya ve kanıt

A, B ve D bir başlangıçta aynı 32 bağımsız işaretin haritalarını kullanır. Her harita 24 kaynağı 24 ayrı hedefe bire bir bağlar. Bir girdi aynı anda beş kaynağı açar. Her işaretin geçmişi farklıdır. Başlangıçta 64 gürültülü gösterimden kaynak ve hedeflerin birlikte görülme sayılarını çıkarırız. Toplam desteği en yüksek bire bir eşlemeyi `linear_sum_assignment` ile buluruz. Öğrenci dönüşüm ailesini bilir. Hangi bağlantıların değiştiğini, sayısını ve olay türünü bilmez.

| Olay | Bir dünyadaki sayı | Ne değişir? |
|---|---:|---|
| `swap` | 8 | İki kaynak hedeflerini değiştirir. |
| `cycle` | 4 | Üç hedef döngüsel olarak yer değiştirir. |
| `double` | 4 | Dört kaynakta iki takas olur. |
| `same` | 8 | Kural değişmez. Gereksiz yazma ölçülür. |
| `temporary` | 4 | İki hedef geçici olarak değişir. İlk denetimden hemen önce ortam eski kurala döner. |
| `far` | 4 | Tüm harita bağımsız olarak yeniden çekilir. Bu zor koşul ayrıca raporlanır. |

İlk üç satırın 16 olayı `local` grubunu oluşturur. İşaret başına 64 yeni sınav girdisi ve eski bağlam için 32 ayrı girdi bulunur. Aynı dünyada geçmiş, ilk örnekler, 24 turun her birindeki 20 soru adayı ve iki sınav toplam **20.736 farklı girdi** kullanır. Yöntemler aynı havuzları ve tur bazında eşlenmiş gürültü kaynaklarını paylaşır. Öğrenci yalnız seçtiği soruya yanıt alır. Testte temiz doğru cevapları dış değerlendirici hesaplar.

### Yeni bağlantı nasıl seçilir?

1. İlk sekiz gözlemde yeni hedefleri eski haritanın tersinden geçiririz. Kaynaklarla bu adreslerin birlikte görülme sayılarını bir matriste toplarız. Mevcut bağlantıyı korumak için köşegene 1,35 ekleriz.
2. Her satırın en yüksek değerini çıkarıp farkı 2,6 ile çarpar, üstelini alırız. Altı kez sırayla satırları ve sütunları toplamları bir olacak biçimde ölçekleriz. Elde edilen yaklaşık eşleme `P` ile her aday girdinin beklenen çıktısını `y = xP` olarak hesaplarız. `Σ yᵢ(1−yᵢ)` değeri en yüksek olan girdiyi sorarız. Gelen cevabı sayımlara ekleyip bir sonraki soruyu yeniden seçeriz.
3. On iki sorudan sonra destek toplamını en yüksek yapan bire bir eşlemeyi buluruz. Bunu eski haritaya uygulayarak yeni haritayı öneririz. Yalnız değişen bağlantılar yazılır. Hesaplama sırasında 24 adresin tümü karşılaştırılır.
4. Öneriyi sabit tutarak dört yeni havuzda eski ve önerilen haritaların çıktılarının en fazla ayrıldığı soruyu seçeriz. Gözlenen hedeflerle örtüşme sayısında öneri dört soru toplamında en az iki isabet öndeyse kaydederiz. Aksi halde eski sürüm korunur. **Ana sonuç bu noktadaki `D_main` kararıdır.**
5. `D_retry` yalnız farklı bir harita önerip denetimden geçemeyen işaretlerde çalışır. İlk denetimdeki cevaplar artık geçmiş kanıta eklenir. Öğrenci dört yeni öğrenme sorusu seçer ve yeni öneriyi dört taze soruyla aynı eşikte denetler. Her yeniden denemenin bedeli sekiz sorudur. `D_retry_random` ek dört öğrenme sorusunu rastgele seçer. İki kol aynı olayları yeniden dener.

### Ana ölçüm ve karşılaştırmalar

**Düzeltme oranı** (`local.recovery`) için önce doğru çıktısı değişen, ayrıca öğrencinin eski haritayla gerçekten yanlış yanıtladığı yeni girdileri sayarız (`opportunities`). Bu girdilerde son kararla **beş hedefin tümü** doğru olanların sayısını (`corrected`) ilk sayıya böleriz. Boş payda sıfır olarak kaydedilir. `harmed` başlangıçta doğruyken bozulan cevapların sayısıdır. Bunun yanında çıktısı değişen tüm girdilerdeki tam isabet (`fixed / divergence`), değişmeyenlerdeki isabet (`stable`), tam harita doğruluğu (`restored`) ve eski bağlamda tam isabet (`recalled`) verilir.

| Deney kolu | Ayırdığı etki |
|---|---|
| `D_before`, `D_0`, `D_4`, `D_8`, `D_main` | Eski harita ve sekiz örneğin ardından 0, 4, 8 veya 12 öğrenme sorusu. Güncelleme yapan her kol ayrıca dört denetim sorusu alır. |
| `D_random`, `D_balanced` | Aynı denetimle rastgele seçim veya az görülen kaynaklara öncelik verme |
| `D_static`, `D_risk` | İlk sekiz örneğin belirsizliğini sabit tutma veya 005’ten esinlenen sabit hata puanıyla en şüpheli kaynağı diğerlerinden ayırma |
| `D_passive`, `D_blind_audit` | Her iki aşamada rastgele seçim veya yalnız denetimde rastgele seçim |
| `D_shuffle` | İlk cevapları işaret içinde, öğrenme cevaplarını işaretler arasında kaydırarak girdi ve kanıt ilişkisini bozma |
| `D_noaudit` | Aynı dört kontrol cevabını alıp dikkate almadan öneriyi yazma |
| `D_overwrite`, `D_scratch` | Eski sürümün üzerine yazma veya yalnız son eşleme hesabında eski bağı destekleyen 1,35 puanı kaldırma |
| `D_main_noise`, `D_random_noise` | Eski bellek, havuz ve sınav sabitken üç yeni gürültüyle soruları baştan seçip sonuçları ortalama |
| `D_retry`, `D_retry_random` | İkinci denemenin toplam katkısını ve bu turdaki soru seçiminin ayrı katkısını ölçme |

İkinci tur ilk denetime göre hem daha fazla yanıt alır hem de önceki denetimi öğrenmede kullanır. Bu nedenle ikinci turdaki artış tek başına soru seçiminin yararını göstermez. Geçici değişim tam denetim öncesinde sona erer. Başka zamanlarda sona eren geçici değişimlere genelleme ayrıca sınanmalıdır.

## 006-A · Hatanın yerini bulma

Bir kaynak açıkken beklenen hedefin kaç kez eksik kaldığını ve kaynak kapalıyken kaç kez beklenmedik biçimde göründüğünü toplarız. Bu sayıyı kaynağın görülme sayısının bir fazlasına böleriz. İki adresli kalıcı takaslarda en yüksek puanlı iki kaynağın ne kadarının doğru olduğu ve ikisinin birlikte bulunması ölçülür. Karşılaştırma en sık görülen iki kaynaktır. On iki sorudan sonra, denetimden önce, önerinin değiştirdiği kaynak kümesini bütün yerel olaylardaki gerçek değişimle karşılaştırırız. Burada öğrenciye kaç kaynak seçmesi gerektiği söylenmez.

## 006-B · Eski beceriyi koruma

Her işaretin eski haritası 24 bayt tutar. Kabul edilen her değişiklik bir kaynak ve bir hedef olmak üzere iki bayt ekler. Gözlem kayıtları olmadan eski ve güncel sürüm bu baytlardan yeniden kurulur. Bu sayılar yalnız adres verisini kapsar. Kayıt başlıkları, çalışma belleği ve hesaplama maliyeti hariçtir.

Eski bağlam sorularında hangi sürümün okunacağı açıkça belirtilir. Eski sürümün korunması bir tasarım kararıdır. Öğrencinin kendiliğinden bağlam tanıdığı sonucuna varılamaz. `D_overwrite` aynı güncellemeyi yapar ve eski bağlamda da yalnız yeni haritayı kullanır.

## 006-C · Kısa hareket gruplarını uzun yollarda kullanma

005-D’de öğrenci dört adımlı 32 gizli yolun dokuzunu buldu. Burada arama bütçesi sabitken önceden deneyimlenen ikilileri bir arada aramanın etkisini ölçüyoruz. Bu bölüm A, B ve D’den bağımsızdır. Temel hareketleri öğrenme hatasını ayırmak için 24 konumu dönüştüren altı gerçek harita her kola verilir. Öğrenciye gizli yol, uzunluk, ara durumlar ve temiz sınav cevapları verilmez.

**Kısa deneyimler.** Tekrar dahil 36 sıralı çiftten sekizi sık kullanılır. Her biri dört ayrı olay grubunda, başka 16 çift birer grupta görülür. Karıştırılan 48 grubun her birinde aynı çiftin dört farklı girdideki etkisi gösterilir. Her girdide beş konum etkin, her son gözlemde bir veya iki adres hatalıdır. Öğrenci her grup için 36 olası çifti puanlar. En iyi çiftin ortalama isabeti en az 0,56 ise ve eşitlik yoksa o çifte bir oy verir. En çok oy alan sekiz çifti saklar. Oy eşitliğinde küçük işlem numaraları öne geçer.

**Uzun yollar.** Her başlangıçta 4, 5 ve 6 adımın her birinden 24 parçalı, 24 rastgele yol seçilir. Her parçalı yol, sık çiftlerin yeni bir birleşimidir. Dört adımda iki çift, altı adımda üç çift kullanılır. Beş adımda iki çifte başta, arada veya sonda tek bir hareket eklenir. Bu birleştirme biçimi kodda tanımlıdır. Öğrenilen bilgi hangi çiftlerin sık kullanıldığıdır. Rastgele yollar aynı uzunluktaki bütün dizilerden çekilir. Aynı sınavda önceki yollar aynen tekrarlanmaz. Her yol için sekiz gürültülü gösterim ve 24 yeni sınav girdisi vardır. Öğrenme ve sınav girdileri ayrıdır.

| Yöntem | Her uzunluk için 384 farklı aday nasıl seçilir? |
|---|---|
| `learned` | Öğrenilen sekiz çiftten kurulan yollardan en fazla 288’i alınır. Kalan yerler ortak rastgele dizilerle tamamlanır. |
| `atomic` | Tek hareketlerden kurulan diziler arasından 384 farklı yol rastgele seçilir. |
| `random` | Öğrenilen sözlüğün yerine rastgele sekiz farklı çift konur. Seçim aynı şekilde yapılır. |

Bir başlangıçta her yöntem adaylarını bir kez oluşturur. Her gizli işaretin gösterimleri tüm uzunluklar birlikte **1.152** adaya karşı puanlanır. En yüksek isabet 0,56’nın altındaysa veya birden fazla en iyi yol varsa öğrenci yanıtı reddeder. Dört adımda sekiz çiftle yalnız 64 farklı parçalı yol kurulur ve hepsi adaylara girer. Beş adımda tek hareketin yeri belirsiz olduğundan aday uzayı altı adımdakinden daha geniş olabilir. Karşılaştırma puanlanan son yol sayısını eşitler. Sözlüğü öğrenme ve aday üretme maliyetleri dahil bir hız ya da enerji ölçümü yapılmaz.

**Okuma.** `learned`, `atomic`, `random` doğru yol ve kabul oranını verir. `_4`, `_5`, `_6` uzunluğa göre ayırır. `flat_` öneki aynı ölçümün rastgele yollardaki değeridir. `_coverage` gerçek yolun adaylar arasında bulunma, `_wrong` yanlış yolu kabul etme oranıdır. `_exact` beş hedefin tamamını, `_f1` bulunan hedeflerin payını ölçer. Reddedilen görevler bu iki ölçümde sıfır alır. `library` ve `random_library` sık çiftlerin ne kadarının sözlükte yer aldığını gösterir. Her rejimde bir başlangıç başına 72 işaret ve 1.728 yeni sorgu vardır.

## Karar planı · 14 pilot ölçütü

İki geliştirme başlangıcı (6001 ve 6007) yöntem ve eşiklerin hazırlanmasında kullanıldı. Tam deney bunları dışarıda bırakır. Sekiz tarama ve sekiz doğrulama dünyası için aynı kurallar uygulanır. Her dünyanın oranı eşit ağırlık alır. Toplam adetler ayrıca saklanır. Bu nedenle oranların ortalaması toplam isabetin toplam fırsata oranından biraz farklı olabilir.

**+ ile verilen her üstünlük**, belirtilen ortalama yüzde puan farkının yanında aynı panelde en az 6/8 dünyada kesin üstünlük gerektirir. Kayıp sınırlarında bu koşul aranmaz. Gürültü tekrarları aynı dünyanın tek oyudur. Ölçütler pilot kararlardır. İstatistiksel anlamlılık testi veya genel bir zekâ puanı oluşturmazlar.

| Ölçüt | Geçiş koşullarının tümü |
|---|---|
| A · İlk ipucu | İki şüpheli kaynakta isabet ≥ %35 ve sıklığa göre +15 puan |
| A · Yer | Doğru kaynak kümesi ≥ %60, kesinlik ≥ %80 ve duyarlılık ≥ %75 |
| B · Koruma | Sağlam bağ koruma ≥ %98, eski bağlamda üzerine yazmaya göre +15 puan, önceki başarıdan kayıp ≤ 1 puan |
| B · Yerel güncelleme | İşaret başına ortalama en fazla 4 değişiklik, tam harita ≥ %55 ve çıktısı değişmeyen sorularda isabet ≥ %95 |
| C · Parçalar | Doğru yolu bulup kabul etmede hem tek hareketlere hem rastgele çiftlere göre +10 puan, beş adımda ≥ %15 ve altı adımda ≥ %35 |
| C · Rastgele yollar | Öğrenilen çiftlerin tek hareketlere göre kaybı ≤ 5 puan |
| D · Düzeltme | Yerel olaylarda ve iki adresli takaslarda ayrı ayrı ≥ %60 düzeltme, yerel olaylarda karıştırılmış yanıtlara göre +30 puan |
| D · Seçim | Rastgele soruya göre +8, dengeli seçime göre +5 puan |
| D · Ardışık seçim | İlk belirsizlikleri sabit tutmaya göre +3 puan |
| D · Tekrar | Üç yeni gürültünün ortalamasında rastgele seçime göre +5 puan |
| D · Denetim | Geçici değişimde yazma ≤ %10 ve sabit ortamda ≤ %5. Geçici değişimde denetimsiz yazmaya göre en az +30 puan iyileşme |
| D · Denetimin bedeli | Denetimsiz yönteme göre düzeltme kaybı ≤ 10 puan |
| D · İkinci tur | İlk denetime göre +3 puan, geçici değişimde yazma ≤ %10 ve sabit ortamda ≤ %5 |
| D · İkinci seçim | Ek dört soruyu rastgele seçen ikinci tura göre +3 puan |

D’de aksi belirtilmedikçe ölçüm yerel düzeltme oranıdır. Denetim ölçütünde yazma oranının düşük olması iyidir. Sonuç dosyasında `results.dogrulama.table` ortalamaları, `totals` sayıları, `decision.checks` geçişleri ve `decision.contrasts` puan farklarıyla üstün başlangıç sayılarını içerir. Gösterilen örnek, ilk doğrulama dünyasının ilk iki adresli değişimindeki ilk ayırt edici sınav girdisidir. Başarısına göre seçilmez.

## Çalıştırma ve gizlilik

[Colab defterini aç](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/006/AVUL_006.ipynb) ve **Tümünü çalıştır** seçeneğini kullan. Defter tek kod hücresinde çalışır ve GitHub’dan ek kod indirmez.

- **E** ile Drive izni verilir. Yazma ve geri okuma kontrolü başarısızsa hesap başlamadan durur. Başarılı olursa her çalıştırma için AVUL/006 altında ayrı klasör açılır. Ham sonuç ve özet dosyası kontrol edilir, ardından TAMAM.json yazılır. Son satırlarda **DRIVE KAYDI DOĞRULANDI · 2/2** aranır. Hesaplamanın bitmesi tek başına kayıt onayı sayılmaz.
- **H** veya boş cevap Drive bağlantısı kurmadan ZIP yedeği hazırlar. Hesap sonrası Drive yazımında ya da eşitlemede sorun olursa da yerel ZIP yedeği sunulur. Defter hiçbir sonucu GitHub’a göndermez.
- Yerel bilgisayarda bu dizinde aşağıdaki komutlar kullanılabilir. Son komut için yeni bir dosya adı seçilmelidir. Python sürümü Drive’a bağlanmaz.

```bash
python3 -m pip install numpy scipy
python3 -m unittest -v
python3 avul006.py --quick
python3 avul006.py --out kendi_006_kosum.json
```

**Sınırlar.** 006-D, 005’teki soruları yeniden kullanmaz. Önceki işlem dizisinin kendisini yeniden kurma becerisi ile nihai adres eşlemesini onarma becerisi ayrılmıştır. C ve D ayrı görevlerdir. Bu deney, dört ile altı adımlı gizli bir yolun içinde bozulan tek bir ara işlemi bulup onarmayı henüz sınamaz. Seçim kuralı ve kalıcı yazma eşiği tasarımcı tarafından belirlenir. Soru seçmek, sunulan beşli girdiler arasında seçim yapmaktır. Doğal dil, enerji tüketimi ve 3B topolojinin üstünlüğü burada ölçülmez.
