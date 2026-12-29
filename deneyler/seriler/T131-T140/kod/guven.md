# T132 ve T133 · Bir duyunun sözüne ne kadar güvenilebilir?

## Ölçüm öncesi plan

29 Aralık 2026. Bu yerel plan, T132 ve T133 sonuçları hesaplanmadan yazıldı. Deney sentetik ve ikili. Verilen bir eylemin işe yarayıp yaramayacağına ilişkin beş kanalın öngörüleri var. Ağ eylemi seçtikten sonra yalnız seçilen eylemin sonucu geliyor. Her kanalın bu sonucu önceden öngörüp öngörmediği bir bit olarak ağa veriliyor. Gizli doğru, deney koşulu ve kaynakların gerçek hata oranları ağın girdisi olamaz. Karar ve olasılıklar güncellemeden önce kaydedilir.

### Sabit yöntemler

- Eşit kol her kanala 0,5 verir ve çoğunluğu izler.
- Birikimli sayaç kanal ve bağlam başına bir olumlu, bir olumsuz ön sayımla başlar. Yakın geçmiş sayacı her yeni gözlemde eski sayımları 0,95 ile çarpar, aynı ön sayımı korur.
- Aday ağ kanal ve bağlam başına hızlı ve yavaş iki lojistik nöron tutar. Öğrenme adımları 0,8 ve 0,12. Ağırlık koruma katsayıları 0,99 ve 0,998. İki çıkışı karıştıran üçüncü bağlantının eski değeri 0,96 ile çarpılır, üzerine yavaş nöron ile hızlı nöronun o karardaki kare hata farkının üç katı eklenir. Başlangıç ağırlıkları sıfır, sınırlar −4 ve +4. Her hücre yalnız kendi gözlemiyle değişir. Aynı ağın bağlamı tekleştirilmiş, yalnız hızlı ve yalnız yavaş kolları da çalıştırılır.
- Ortak seçim kuralı giriş yönünü güven olasılığının logaritmik bahis oranıyla çarpıp beş kanalda toplar. Toplam sıfırsa beş girişin basit çoğunluğu belirler. Bu kuralın doğruluğu ölçülecek. Bağımlı kaynaklar için ideal olduğu varsayılmıyor.

### T132 · Durağan ortam

Sekiz geliştirme tohumu 13201–13208 ve sonrasında 16 ayrılmış tohum 13301–13316. Sonuçlardan sonra ayar yapılmayacak. Her koşulda 1.024 karar, her kararda beş kanal, sırayla iki bağlam. Kanal doğrulukları bir bağlamda 0,90 / 0,80 / 0,50 / 0,20 / 0,10, diğerinde tam tersi. Kanal sırası her tohumda karışır. Başarıyı son 512 kararda değerlendir.

1. Aday ağ eşit ve bağlamsız kolların her birini eylem doğruluğunda en az 10 yüzde puan, kanal Brier hatasında en az 0,03 geçsin.
2. Birikimli sayaca göre eylem kaybı en çok 3 puan ve ek Brier hatası en çok 0,025 olsun. Yakın geçmiş sayacına veya tek hızlı ve tek yavaş kollara üstünlük sonucu sayımlardan ayrıca okunacak. Eşdeğer başarı özgün ağ üstünlüğü sayılmaz.
3. Kalıcı kayıt en çok 256 bayt olsun. Aynı kaydın yarıda açılması gelecekteki olasılıkları ve son baytları değiştirmesin. Ek denetimde bir bağlamın uzun süre kullanılmamasının etkisi ölçülsün.

### T133 · Tersine dönüş ve geri bildirim hatası

- 512 karardan sonra iki bağlamda da tüm kanalların gerçek güvenilirliği tersine döner. Aday ağ sonraki ilk 128 kararda birikimli sayacı eylem doğruluğunda en az 10 puan ve Brier hatasında en az 0,05 geçsin. İlk 32, sonraki 96 ve son 256 kararı ayrıca göster.
- Durağan ortamdaki sonuç kaynağı her seferinde bağımsız %30 hata yapsın. Son 512 kararda eylem doğruluğu en az %70, gerçek kanala göre 10 aralıklı kalibrasyon hatası en çok 0,05 olsun.
- Ortak sapma denetiminde beş duyu aynı işareti ayrı ayrı %95 olasılıkla doğru kopyalasın. Geri bildirim kaynağı da aynı işareti izlesin. İki dünyada görünür işaretler ve alınan ödüller birebir aynı. Birinde işaret doğru, diğerinde ters. Son 512 kararın her iki dünyasında da %70 doğruluk ve en çok 0,05 kalibrasyon hatası aranacak. Ayrım için ek bağımsız kanıt gerekip gerekmediğini sonuçlara yaz.

Her tohumda gerçek duyuyla uyuma ve gözlenen sonuçla uyuma göre Brier ayrı. Kanal doğruluğu için 0,5 ve üzeri uyum var sayılır. Kalibrasyon hatası, 0,1 genişlikli aralıklardaki tahmin ve gözlem oranlarının mutlak farkının örneklerle ağırlıklı ortalamasıdır. Eylem doğruluğu ve kanal doğruluğu ayrı paydalıdır. Zaman ölçümü veri üretimini ve raporlamayı dışarıda tutar. Bu ölçüm, bu işlemcideki Python maliyetidir.

## Sonuçlar

**T132'nin dört denetimi geçti. T133'ün üç denetiminden biri geçti.** Bağlamı ayırmak ve eski gözlemlerin etkisini azaltmak yararlı oldu. Hangi hızın daha iyi olduğu ortama bağlı. Geri bildirimi de aynı yanılgı etkilediğinde ağ ne kadar yanıldığını kendi gözlemlerinden saptayamadı.

Aşağıdaki tablolar 16 ayrılmış tohuma aittir. Her basamakta önce beş olasılık ve bir eylem üretilir. Beş kanalın aynı eylemin sonucuyla uyumu bundan sonra güncellenir. Hiçbir kol diğer eylemin sonucunu görmez. Bu küçük dünyada iki eylem birbirinin tam tersidir. Bu yüzden seçilen eylemin sonucu, gözlenen ödül kaynağının hangi eylemi desteklediğini belirlemeye yeter. Gerçeğe ilişkin sayım ayrı yapılır. AVUL'un çok sözcüklü akışında iki sözcük aynı eylemi önerebilir. Oradaki uyum olasılığı doğrudan sözcüğün doğru olma olasılığı olarak yorumlanamaz.

### T132 · Son 512 karar

Her kol için 8.192 eylem ve 40.960 kanal tahmini sayıldı. Brier ve kalibrasyon hatası azaldıkça ölçüm iyileşir. Eşit kolun kanal tahminleri her zaman 0,5. Farklı kaynakların hataları birleşince ortalama 0,5'e yakın olduğu için bu kolun toplam kalibrasyon hatası küçük görünüyor. Tek başına bu sayı kanalların ayrıştırıldığını göstermez.

| Kol | Doğru eylem | Eylem doğruluğu | Kanal doğruluğu | Brier | Kalibrasyon hatası | CPU µs/karar |
|---|---:|---:|---:|---:|---:|---:|
| Eşit | 4.086 | %49,88 | %49,86 | 0,25000 | 0,00142 | 3,491 |
| Birikimli sayaç | 7.806 | %95,29 | %77,88 | 0,15062 | 0,01187 | 4,886 |
| Yakın geçmiş sayacı | 7.810 | %95,34 | %78,04 | 0,15413 | 0,02866 | 4,292 |
| Bağlamsız | 3.500 | %42,72 | %45,81 | 0,25831 | 0,08639 | 20,326 |
| Yalnız hızlı | 7.770 | %94,85 | %77,69 | 0,16134 | 0,01637 | 8,602 |
| Yalnız yavaş | 7.815 | %95,40 | %78,02 | 0,15230 | 0,02694 | 8,984 |
| İki hızlı ağ | 7.799 | %95,20 | %77,97 | 0,15444 | 0,01923 | 14,754 |

Ağ, eşit ve bağlamsız kolları iki ana ölçümde de 16/16 tohumda geçti. Birikimli sayaç yedi eylem daha doğru seçti ve 16 tohumun her birinde daha küçük Brier hatası verdi. Kayıp önceden belirtilen iki sınırın içinde kaldı. Bu düzenekte bağlam sırasının tam dönüşümlü olması bağlamsız modeli özellikle zorlar.

CPU sütunu tüm kollar için aynı 1.024 olaylık tersine dönüş dizisinin ayrı yerel ölçümüdür. Her kararda beş olasılık, tek seçim ve beş gözlem vardır. Bir ısınmadan sonraki beş süre ölçümünün ortancası gösterildi. Ağ bu koşuda birikimli sayacın yaklaşık üç katı işlemci süresi kullandı. Yük ve işlemciye bağlı zaman farkları nedeniyle betik her çalıştırmada zamanları ekrana basar, yeniden denetlenebilir karar dosyasına yazmaz.

### T133 · İlk güvenilirlik sırası tersine dönünce

| Kol | İlk 128'de doğru / 2.048 | Eylem doğruluğu | Kanal Brier |
|---|---:|---:|---:|
| Eşit | 1.047 | %51,12 | 0,25000 |
| Birikimli sayaç | 93 | %4,54 | 0,46783 |
| Yakın geçmiş sayacı | 1.529 | %74,66 | 0,21943 |
| Bağlamsız | 885 | %43,21 | 0,25813 |
| Yalnız hızlı | 1.796 | %87,70 | 0,18621 |
| Yalnız yavaş | 1.190 | %58,11 | 0,26693 |
| İki hızlı ağ | 1.778 | %86,82 | 0,18905 |

Ağ ilk 128 kararda birikimli ve yakın geçmiş sayaçlarını her iki ölçümde 16/16 tohumda geçti. Yalnız hızlı nöron, Brier hatasında ağdan 16/16 tohumda daha iyiydi. İki hızın bir araya gelmesinin üstünlüğü bu deneyle gösterilemedi.

| Dönüş sonrası | İki hızlı ağ | Yakın geçmiş | Birikimli sayaç |
|---|---:|---:|---:|
| İlk 32 karar | %63,87 | %17,58 | %5,08 |
| Sonraki 96 | %94,47 | %93,68 | %4,36 |
| Son 256 | %94,87 | %95,14 | %9,59 |

Bekleme ile yeni kanıt farklı etkiler yaptı. Bir hücrenin 0,86684 tahmini diğer bağlamda 2.048 güncelleme yapılınca aynen korundu. Aynı hücre 500 dönüşümlü uyum ve uyuşmazlık gördüğünde tahmin 0,49136'ya geldi. Dışarıdan saat bilgisi almayan bu model, gözlenmeyen bir değişimi kendi başına fark edemez.

### T133 · Ödülü veren kaynak da yanılırsa

| Son 512 karar | Gerçek eylem doğru | Görülen ödül 1 | Gerçek Brier | Uyuma göre Brier | Gerçek kalibrasyon hatası |
|---|---:|---:|---:|---:|---:|
| Bağımsız %30 sonuç hatası | 7.329/8.192 | %64,93 | 0,19791 | 0,24255 | 0,12788 |
| Ortak işaret doğru | 8.178/8.192 | %99,83 | 0,04970 | 0,04970 | 0,03521 |
| Ortak işaret ters | 14/8.192 | %99,83 | 0,79505 | 0,04970 | 0,86401 |

İlk satırda eylem başarısı %89,47 oldu ancak gerçek kalibrasyon hatası 0,05 sınırını geçti. Aynı ağın görülen uyuma göre kalibrasyon hatası 0,03225'ti. Son iki satırdaki gözlem, karar, tahmin ve ödül dizilerinin özetleri yedi kolun 16'şar tohumunda eşleşti. Aday ağın son kayıtları da eşleşti. Böyle bir akışta gözlenenden bağımsız bir sonuç veya güvenilir bir başvuru olmadan hangi dünyanın doğru olduğunu saptamak mümkün değil.

### Kayıt ve tekrar

[guven.py](guven.py) içindeki Guven sınıfı başlangıçta bütün olasılıkları 0,5 verir. Her hücre için iki nöronun bağları, önceki tahmin ile yeni uyum bitinin farkına göre güncellenir. Üçüncü bağın lojistik çıkışı hızlı nöronun payıdır. 30 adet 32 bit kayan sayı 120 bayt, GU01 başlığı 4 bayt ve CRC denetimi 4 bayt tutar. **128 bayt**, yalnızca saklanan durumun boyutudur. Eğitim geçmişi, Python nesneleri ve kod bu sayıya girmez.

Kayıt ortadan açıldıktan sonraki 512 kararda olasılık ve seçimler, en sonda da kayıt baytları eşleşti. Tek bit değiştirilmiş 1.024 kaydın tümü ve beş geçersiz girdi reddedildi. CRC tesadüfi bozulmayı denetler. Kaynağın güvenilirliğini doğrulamaz.

Paket dizininde Python 3.10 veya üzeriyle aşağıdaki komut çalışır. Standart kütüphane dışında kurulum gerekmez. Ağ erişimi ve dış veriler kullanılmaz.

```bash
python -B guven.py
```

Yerelde üretilen `sonuc/guven.json` içinde gelistirme ve kor grupları ayrıdır. Her kökün olcum listeleri doğru eylem sayısı, gerçek kanal Brier hatası ve gerçek kalibrasyon hatası sırasındadır. araliklar satırlarında sırasıyla örnek sayısı, tahmin toplamı, gerçek uyum sayısı ve gözlenen uyum sayısı yer alır. Kararlar aynı zaman dizisi içinde bağlantılıdır. Tohumlar farklı sentetik akışları belirtir.
