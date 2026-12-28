# AVUL 5A · Sonuçlar ve kabul kararları

28 Aralık 2026 · **T40 tamamlandı. T28 korundu.** T01–T20’de 12, T21–T40’ta 2 kabul var. T00 kurulumuyla birlikte 41 kayıt ve 40 deney kararı bulunuyor.

[Her turun gerekçesi](TURLAR.md) · [T28 ne öğrendi?](#t28) · [Neden 12 ret?](#retler) · [Hafıza](#hafıza) · [İlk 20 tur](#t00-t20) · [Kod ve tekrar](TEKRAR.md)

## T28

**Yeni bir bağlantı kurma izni ne kazandırdı?** Son kabul edilen sekiz T28 kopyası, ek ön eğitim almadan yeni koşullara girdi. Bir grupta yeni bağlantı kurulabildi. Diğer grupta yeni bağ eklenmesi kapalıydı. İki grup da seçtiği eylemin sonucuyla mevcut bağlantıları arasında seçim yapmayı sürdürdü. Sınama sırasında öğrenilenler kalıcı başlangıç sürümüne aktarılmadı.

| T40’ta doğrudan T28 karşılaştırması | Yeni bağ açık | Yeni bağ kapalı | Fark (puan) |
|---|---:|---:|---:|
| Güçlü ilişki · ana | %62,543 | %51,923 | **+10,620** |
| Güçlü ilişki · ayrı | %63,104 | %52,643 | **+10,461** |
| Zayıf ilişki · ana | %54,175 | %52,661 | +1,514 |
| Zayıf ilişki · ayrı | %53,979 | %52,045 | +1,935 |
| Karma · ana | %57,825 | %57,831 | −0,006 |
| Karma · ayrı | %58,411 | %58,429 | −0,018 |

Güçlü yeni ilişki sınamasında her öğrenci bir ek ipucu çifti öğrendi. Karma görevde yeni çift kurmanın belirgin bir kazancı görülmedi. Yeni ilişki arayışı önceden tanımlanmış olası çiftlerle sınırlıydı. [Doğrudan sınama kodu](t40.py) · [Sayısal kayıt](olcumler.json)

### Başlangıçtan bugüne aynı görevle kıyas

T40’ta ilk üç eski oda yeni örneklerle tekrarlandı. Adım başındaki su düzeyi dışarıdan belirlendi. Ajanlar aynı başlangıç koşulunu gördü. Farklı seçimler yaptıklarında deneyimledikleri sonuçlar değişebildi.

| Su düzeyi | T00 | T19 | T28 | Yalın TITAN |
|---|---:|---:|---:|---:|
| Sabit | %73,682 | %78,988 | %78,988 | %79,525 |
| Değişken | %76,123 | %79,590 | %79,590 | %80,200 |

T28 iki düzenin her birinde T00’ı 7/8 başlangıçta geçti. Yalın TITAN karşısında yalnız 1/8 öndeydi. T19 ve T28’in 128 ölçüm izi aynı çıktı. Eski odalarda ek ipuçları verilmediği için T28’in yeni bölümü kapalı kalıyor. Bu sonuç yeni yol etkin olduğunda eski becerinin her koşulda korunduğunu göstermez. [Eski oda ölçümü](T40/RESEARCH_OLD.py)

## Retler

**T28’den sonra neden T28’i geçen adaylar da reddedildi?** Adayın aynı koşullarda önceki sürümle birlikte güçlü bir rakiple de karşılaştırılması gerekiyordu. Eski görevi koruma, gürültüde gereksiz bağ kurmama ve tura özgü beceriler ayrıca sınandı. Bu şartlardan birinin kaçması yeterliydi.

Tablodaki sayılar **adayın karma görevdeki farkı**, yüzde puan olarak ana / ayrı sınama sırasındadır. Her satır kendi ortamında değerlendirilir. En iyi rakip, o turdaki kontrol yöntemleri arasında en yüksek ortalamayı alan koldur. “Yakınlık” rakibin en fazla 1 puan gerisinde kalan ya da onu geçen başlangıç sayısıdır. Daha az bağlantıyla kabul yolunda en az 7/8 gerekliydi.

| Tur | T28’e fark | En iyi rakibe fark | Geçilemeyen koşul |
|---|---:|---:|---|
| [T29](TURLAR.md#t29) | +3,284 / +3,918 | −0,323 / +0,024 | Rakibe yakınlık 6/8 |
| [T30](TURLAR.md#t30) | +4,022 / +3,900 | −0,104 / −0,348 | Eski görevde kayıp |
| [T31](TURLAR.md#t31) | +3,430 / +3,113 | −0,403 / −0,488 | Rakibe yakınlık 6/8 ve 5/8 |
| [T32](TURLAR.md#t32) | +3,241 / +3,638 | −0,372 / −0,488 | Rakibe yakınlık iki kez 5/8 |
| [T33](TURLAR.md#t33) | +4,071 / +4,150 | −0,220 / −0,360 | Ayrı sınamada yakınlık 6/8 |
| [T34](TURLAR.md#t34) | +2,362 / +3,845 | −1,666 / −0,812 | Eski görev ve rakip |
| [T35](TURLAR.md#t35) | +3,088 / +3,595 | −1,276 / −0,653 | Uyutma, geri dönüş ve rakip |
| [T36](TURLAR.md#t36) | +2,997 / +3,589 | −0,891 / −0,665 | Uyutma, geri dönüş, eski görev, eski seçime dönüş ve rakip |
| [T37](TURLAR.md#t37) | +2,460 / +2,313 | −1,367 / −1,917 | Eski görev ve rakip |
| [T38](TURLAR.md#t38) | +3,241 / +2,838 | −1,050 / −1,440 | Eski görev, rakip ve güçlü yeni ilişkide yoğun model |
| [T39](TURLAR.md#t39) | +3,314 / +3,833 | −0,800 / −0,427 | Ana sınamada rakibe yakınlık 4/8 ve ortalama kayıp |
| [T40](TURLAR.md#t40) | +3,619 / +3,491 | −0,385 / −0,897 | Ana sınamada eski görev, ayrı sınamada rakip |

### T40 kararı

[T40 planı](T40/PLAN.md) T39’un önceden seçilmiş B yöntemini T28 kopyalarından yeni örneklerle tekrar eğitti. Yeni bir yöntem veya eşik seçilmedi. Önceki reddi tek tekrarın tersine çevirmesi plan gereği mümkün değildi. Puanlara dayalı bağımsız yeterlilik hesabı da iki nedenle başarısız oldu.

| Karşılaştırma | Ana | Ayrı |
|---|---:|---:|
| Karma görevde aday | %61,444 | %61,902 |
| Karma görevde T28 | %57,825 | %58,411 |
| Karma görevde en güçlü sabit rakip | %61,829 | %62,799 |
| Eski bağlamda T28’e fark | **−1,465 puan** | −0,574 puan |
| Karma görevde rakibe yakınlık | 7/8 | **4/8** |

Ana ölçümde eski bağlam kaybı izin verilen 1 puanı geçti. Ayrı ölçümde güçlü rakibe göre ortalama kayıp 0,897 puanla 0,5 sınırını da aştı. İki ölçümde aynı sekiz başlangıç kullanıldı. İkinci ölçüm yeni örnekler sağlar, bağımsız öğrenci sayısını 16’ya çıkarmaz.

## Hafıza

**T37’de ne başarıldı?** Bir bağın tahmine katkısı çıkarıldığında hatanın ne kadar artacağına bakıldı. Kullanılmayan bilgi tüm etkin yollardan çıkarıldı. İlişkinin kimliği, ağırlığı ve yolu saklandı. Yeterli kanıt dönünce aynı kayıt yeniden etkinleşti. T35’te tek yolu kapatmak, aynı bilginin ikinci bir yoldan kullanılmasını engellemiyordu. T36’da yollar birleştirildi ama ana sınamada hiçbir grup uyumadı.

| İlk resmî sınama | Tam döngü | Sonuç |
|---|---:|---|
| T37 | 8/8 | Kalıcı dönüş ortancası 168 adım. Dönüş ödülü, uyutmasız eşinden 0,354 puan düşük. |
| T38 | 7/8 | Bir kopyada ilişki gerçek dönüşten önce geçici biçimde okunuyordu. |
| T39 | 7/8 | Güçlü ve zayıf ilişkinin her biri ayrı eğitimlerde 8/8 bulundu. |
| T40’ta T39 tekrarı | 7/8 | Kalıcı dönüş ortancası 192 adım. İlk 128 seçimde kayıp 4,980 puan, tüm dönüşte 0,248 puan. |

**Ayrı denetim neden önemli?** T40’ta üç yöntem aynı yeni akışlara girdi. Tek ilişkide bir kural kaybolup tekrar geliyor. İkili düzende ikinci bir kural sürekli yürürlükte. Tam döngü için ilk dönemde öğrenme, ara dönemde tüm yollarda kapanma, dönüş başında sessizlik ve sonrasında aynı kimlik, yol ve katsayıyla kalıcı dönüş arandı.

| T40 ek denetimi | Uzun tek | Uzun ikili | Kısa tek | Kısa ikili |
|---|---:|---:|---:|---:|
| T37 | 7/8 | 8/8 | 1/8 | 4/8 |
| T38 | 6/8 | 8/8 | 3/8 | 4/8 |
| T39 | 1/8 | 8/8 | 0/8 | 4/8 |

T39 uzun tek ilişkide sekiz başlangıcın yedisinde bağı hiç uyutmadı. Geri dönüş sayısının düşük olması burada bilgiyi unuttuğu anlamına gelmez. Uzun koşullarda en az 4/8 tam döngü ve uyutmasız eşe göre en çok bir puan kayıp aranıyordu. T37 ve T38 iki koşulu da geçti. Kısa ara ölçümleri tanı amaçlıydı.

T38 ikili uzun koşulda ilk erişimi 13 adıma düşürdü. Aynı ilişkinin hiç dönmediği eş kontrolde 259 geçici okuma 38 kararı değiştirdi. T37 için bu sayılar 48 ve 4, T39 için 0 ve 0 oldu. Bu kontrolde hatalı kalıcı dönüş görülmedi. Erken erişim ile doğru zamanda geri çağırma ayrı ölçülmeli.

**Maliyet.** T40’ın resmî dönüş deneyinde aday karar verirken yeni ilişki terimlerini %13,34 daha az kullandı. Arşivi yoklamak ve bağlantının katkısını sınamak işlem gerektirdi. Tam süreç CPU süresi uyutmasız 2,769 saniyeden 3,522 saniyeye çıktı. Bu koşuda artış %27,2 oldu. Süre makineye bağlıdır. Elektrik tüketimi ölçülmedi.

[Ek denetim planı](T40/AUDIT_PLAN.md) · [Denetim kodu](T40/AUDIT_run.py) · [Ayrıntılı tablolar](T40/AUDIT_TABLOLAR.md) · [Tur defteri](TURLAR.md)

## T00-T20

Mustafa Akbaş · CPU araştırması · T00 kurulum, 20/20 deney, 12 kabul, 8 geri dönüş.

**Ana sonuç.** Kaynak yer değiştirdiğinde o kaynağa ait güven izini görüntü hücresinde tutmak işe yaradı. Duran kaynakta kazanç yok. İhtiyaca göre kurulan yapının eş bütçeli sabitten daha isabetli olduğu kanıtlanmadı. Dolayısıyla asıl bulgu, konumla kaynağın birbirinden ayrılmasıdır.

## Ne öğrendi?
İki taraftan birini seçiyor. İşaret ve bazı deneylerde 16 bitlik bozulmuş bir görünüm var. Su geldikten sonra yalnız seçilen taraftaki sonucu görür. Su oranı, seçimin ardından su alınan adımların yüzdesidir. Damga, yer, yön ve ödülün gerçek ilişkisi değerlendirme ortamında. Algı biçimini, seçenekleri, eşikleri ve öğrenme kurallarını ekip tasarladı. Model örneklerin yönünü, hücre merkezlerini, güveni ve bazı bağlantıları seçili deneyimle öğrendi. T19 hareketli durumda birbiriyle çelişen yönleri ayrı saklıyor. Üç boyutlu serbest büyüme, duygu, dil, doğal ortamda hayatta kalma veya Transformer karşısında enerji avantajı ölçülmedi.

Gerçek Dibekgoz 005R-106-4-0'ın 97.618 parametresi ve 64 bellek yuvası korunuyor. Dar oda için 18 donmuş çekirdek değerlendirmesi tabloya alınır. Her adımda çekirdek yeniden koşturulmaz. QHM seçici geçmiş ilkesi ve TITAN sönümü kullanıldı. Qwen dil modeli veya QHM ağırlıkları taşınmadı. Tüm ağın çekirdeğe nedensel bağımlılığı bu sınavdan çıkmaz.

## Başlangıç ve son
Yeni çekilişler, sekiz eğitim kökü. İlk üç satırın ortalaması birincil eski görevdir. İki modelde de görsel doku veya ek işaret yok. Yüzde sonuçları [final20.py](final20.py) yeniden üretir. Toplu kamuya açık değerler [olcumler.json](olcumler.json) dosyasındadır.

| Oda | T00 | T19 | Yalın TITAN |
|---|---:|---:|---:|
| Sabit |75,24|78,98|79,69|
| Geçici değişim |72,75|77,86|78,52|
| Kalıcı değişim |67,43|74,15|77,54|
| Üçü eşit |71,81|76,99|78,58|
| Rastgele |50,00|50,42|50,34|

Ortalama +5,18 puan, 5/8 kök. Öncü %72,27 → %79,56. Yalın sönüm daha iyi. İkinci dokuların hareketli sınavında T00 doğal kısıtlı girdisiyle %49,40 aldı. T19 %56,38. Burada gözlemler farklı, mimari etkisi tek başına çıkarılamaz.

## T20 sınavı ve çürütme deneyi
T19 ağırlıkları baştan kilitliydi. İkinci ailede 4 adımda bir yer değişti. Her iki yön doğru, her ikisi ters ve biri ters koşullarının ortalamasında T16 %52,82, T19 %56,38, eş sınırlı sabit yapı %56,13, ortak oy %55,09, yerel lojistik %56,58, yeni seyrek T20 %56,59 ve tam yedi katsayılı okuma %56,75 aldı. T20'nin %56,59 ile farkı sadece +0,21 puan, 4/8. +1 ve 7/8 şartına ve öncü korumasına takıldı. T19 kararı korundu. Reddedilen aday özel olarak saklandı.

Bağımsız denetçi başka hızlar kullandı. En önemli bulgu T19 oranının görece sabit kalması ve T16'nın sık harekette gerilemesidir.

| Değişme aralığı | T16 | T19 | Fark (puan) |
|---|---:|---:|---:|
| Hareketsiz |58,30|57,28|−1,01|
| 11 adım |55,83|57,19|+1,36|
| 5 adım |54,59|57,04|+2,46|
| 2 adım |53,40|57,00|+3,61|
| Ortalama |55,53|57,13|+1,60|

Bağımsız sınav +2 puanı geçmedi. Sabit %56,82 ve yerel lojistik %57,82. Yerel lojistik sekiz kökün sekizinde T19'u geçti. Her kolda 196.608 karar ama sekiz bağımsız kök var. Aynalar ve aynı kurayı kullanan kollar yeni örnek sayılmadı. Yeni dünyalar tanıdık merkezlerden çekildi. Sınav sonrası adaya yeni bir ağırlık seçilmedi.

## Hesaplama yapısındaki değişiklik
Öncüde T00 kurulum eğitimi sonrası 29 katsayı, T19 dış sayacı 331. Bunlar eşdeğer kayan noktalı ağırlıklar değil. 15 yerel hücrenin her biri 16 merkez biti ve sayaçtan türetilen yön puanıyla sayıldı, kullanılmayan 5 eski katsayı dahil. Öncü dış durum 28.754 → 40.111 bayt. Son sıkıştırılmış dış durum 9.645 bayt. Donmuş çekirdek dosyası 384.159 bayt. Bunlar RAM veya tam arşiv boyutu değildir. Kök başına kayıtta 56.320 eğitim etkileşimi. Geri dönülen adayların harcaması bu sayıya eklenmedi. T20 kodunun yeniden ürettiği yerel sonuç tablosunda kol süreleri ve süreç belleği bulunur. Bu ölçüler enerji tüketimi sayılmaz.

Sekiz kökte T14'ten 58 hücre kaldı. T19 ikinci ailede 128 geçici hücre oluşturdu, 12 birleşme ve 54 elemeden sonra 62 yeni hücre kaldı. 120 etkin görsel hücre sekiz ayrı kopyanın toplamı. Her kopya 13–16 kullanıyor. Tüm geçici havuzlar tavana ulaştı. Doğum bütçesi ve birleştirme yöntemleri elle tasarlandı. Kalıcılaşma, ayrılan ileri gözlemlerde olasılık hatası azalınca gerçekleşti. Bağımsız gürültü kontrolünde bir yanlış kalıcılaşma görüldü. Eski ve yeni kapsamanın kesişmesi yeni alanın %1,23'ü, eski hücreye öncelik tanındı. Ham bankalar geri alma için tutuldu. Sayım [T20/structure.py](T20/structure.py) ile yeniden sınanabilir.

## Turlar

[Tüm 40 turun ayrıntılı gerekçeleri](TURLAR.md)

|Tur|Karar|Temel kanıt|
|---|---|---|
|01|Kabul|Simetrik okuma %65,59 → %75,24.|
|02|Kabul|Bit işareti %54,50 → %60,03. Gürültüde 5/8 büyüme.|
|03|Kabul|23 duyu hücresi 9 oldu. Başarısız bir sıkıştırma geri alındı.|
|04|Geri al|Yararlı ortamda sadece 1/8 büyüdü.|
|05|Geri al|Olasılık hatası azalsa da davranış eşiği geçilmedi.|
|06|Kabul|Ortak ilişki izi +5,46 puan. Sabitle aynı.|
|07|Kabul|Ters yönlü veya tek taraflı değişimde yerel iz +3,77 puan.|
|08|Kabul|Deneme zamanı %57,03 → %57,69. Açgözlü rakip daha iyi.|
|09|Geri al|İki zaman ölçeği ilk 32 adımda −0,44 puan.|
|10|Geri al|Damga eşleme +1,93 puan, sınır +2.|
|11|Kabul|Tek eğim +2,57 puan. Kısa bozulma sırasında −10,13.|
|12|Kabul|Uzun terslikte son 16 adım +12,77. Temizde −1,52.|
|13|Geri al|Doku +2,54, şart +4. Doku yokken belirgin zarar.|
|14|Kabul|67 adaydan 58 doğrulandı. Tam havuz geri yüklendi.|
|15|Kabul|Yakın ters +18,25, yakın doğru kontrolde −10,06.|
|16|Kabul|Hareketli tek terste hücre belleği taraf belleğine +3,98.|
|17|Geri al|Ek doku +0,95 ve 5/8.|
|18|Geri al|Yeni yönlerde +1,76, iki ters durumda −3,92.|
|19|Kabul|Hareketli üç koşul +2,96, 8/8. Sabit rakibe fark küçük.|
|20|Geri al|Ek okuma +0,21, 4/8. T19 geri yüklendi.|

## Kanıt ve yeniden inceleme

T00–T20 planları ve CPU deney kaynakları bu dizindedir. [Tekrar kılavuzu](TEKRAR.md) kamuya açık ve sabitlenmiş özgün Dibekgoz çekirdeğinden yeni ağırlıklarla deney zincirini yeniden üretir. AVUL ağırlıkları, ham günlükler ve devam paketleri bu yayında bulunmaz. T20 kodunda t16 adlı kol, T19 öncesi durumla eşleşir; final20.py orijinal T16 ile üç akışın karar eşliğini kontrol eder.

Yukarıdaki sonuçlar ilk araştırma koşusunun toplulaştırılmış ölçümleridir. Kararlar her turun planına göre verildi. Bazı kolların bütçeleri yalnız etkileşim sayısında eşittir; maliyet ve kapasite tam eşleşmeyebilir. T20'nin bağımsız sınavı tanıdık doku adreslerinde yeni hareket ve ödül akışlarını inceler. İkinci seride bu soruyu [T21’den itibaren](TURLAR.md#t21) yeni koşullarda inceledik.

[Bibliyografya ve kaynak sürümleri](KAYNAKLAR.md)
