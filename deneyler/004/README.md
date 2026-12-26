# AVUL 004 R1 · Ayrı deneyimlerden yeni bir ilişki çıkarma

[**Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/004/AVUL_004.ipynb) · [Kaynak kod](avul004.py) · [Yazılım testleri](test_004.py) · [003 bulguları](../003/SONUC.md)

**Tamamlandı · [004 sonuçları](SONUC.md) · [Toplu veriler](sonuc.json) · [Yeniden hesapla](denetim.py)**

İki panelde de 11 ölçütten 8’i geçti. 004-D’nin beş ölçütü de geçti.

CPU, Python ve NumPy yeterli. Transformer, hazır ağırlık, metin derlemi ve önceki koşuların özel dosyaları kullanılmaz.

**Ana soru (004-D).** Bir öğrenci, ayrı olaylarda gördüğü hareketleri daha önce yan yana gelmedikleri bir sırada uygulayabilir mi? İşlemlerin adlarını gizlediğimizde birkaç örnekten bu sırayı bulup yeni bir girdiye taşıyabilir mi? Bildiği hiçbir sırayla açıklanamayan hareketleri ne sıklıkla yanlış kabul ediyor?

[003’te](../003/SONUC.md) grup üyeliği değerliydi. Basit adres listesi, çok boyutlu vektörden daha az yer tuttu. Tek koruma işaretinin hangi grubu kurtardığı son tekrar sırasına bağlıydı. 004, bu nedenle geçici örnekler silindikten sonra **örnekler arasındaki ortak dönüşümü** saklamayı deniyor. Bellek boyutu, yeni durumdaki başarı ve yanlış genelleme ayrı ayrı ölçülüyor.

| Bölüm | Ne değişiyor? | Karar için neye bakıyoruz? |
|---|---|---|
| A · Kalıcılaştırma | Geçici gözlemleri sil, çıkarılan bağlantıları tut. | Önceki girdilerde kayıp ve aynı bayta sığan örnek belleğine karşı fark |
| B · Öğrenen denge merkezi | Her üç adaydan birini gelecekteki beklenen yararına göre seç. | Son, rastgele ve basit uyum seçiminden fark. Olay sırası ters çevrilince değişim |
| C · Çok merkezli bellek | Her deneyimi farklı boyutlarda üç merkeze birlikte yaz, sonra birini sil. | Eşit paket boyutunda tek merkez, doğrudan ilişki tablosu ve en kötü merkez kaybı |
| **D · Aktarım** | Yeni ikililer, üçlüler, ters bağlamlar ve adı gizli işlemler. | İlk cevap, eksiksiz sonuç, doğru sırayı tanıma ve yanlış kabul |

## 004-D · Sınavın mantığı

Bir oyuncak örnekte A, 1 ile 2’nin yerini değiştirsin. B, 2 ile 3’ün yerini değiştirsin. Etkin beş nokta **1, 4, 5, 6, 7** olsun. A ardından B yapılırsa ilk nokta 3’e, B ardından A yapılırsa 2’ye gider. Yalnızca hangi hareketlerin bulunduğunu bilmek yeterli olmaz. Sırayı da bilmek gerekir.

Gerçek deneyde her başlangıçta 24 konum ve altı yeni rastgele bire bir dönüşüm vardır. Her girdi beş etkin konumdan oluşan sırasız bir kümedir. Öğrenciye tek tek hangi noktanın nereye gittiği söylenmez. Hareketi, girdiyi ve sonucun iki gürültülü gözlemini görür. Başlangıçlar arasında öğrenci yeniden kurulur.

```mermaid
flowchart TD
  O["Tek hareketli olaylar"] --> S["Üç adaydan birini seç"]
  S --> K["Ortak bağlantıları çıkar"]
  K --> P["Kalıcı ilişki tablosu"]
  K --> V["Çok merkezli kayıt"]
  P --> T["Geçici örnekleri bırak"]
  V --> T
  T --> D["İki bağlamda sıra öğren"]
  D --> F["Öğrenciyi dondur"]
  F --> I["Yeni ikili ve üçlü diziler"]
  F --> Y["Yeni işaretin örneklerini karşılaştır"]
  Y --> A{"Yeterli kanıt var mı?"}
  A -->|Evet| U["Seçilen sırayı yeni girdide uygula"]
  A -->|Hayır| R["Eşleşmeyi reddet"]
```

### 1. Yeni birleşim ve bağlam

Altı hareketin 15 farklı tekrarsız, yönsüz çifti vardır. Her dünyada rastgele bir halka üzerindeki altı komşu çift, iki yönüyle de sıra eğitiminden çıkarılır. Kalan dokuz çift için onar giriş iki bağlamda gösterilir. 180 örnekte yalnız sonucun gürültülü hali verilir. Hangi bağlamda soldan sağa, hangisinde sağdan sola yürüneceğini öğrenci iki yönün isabetini karşılaştırarak seçer.

| Sınama | Her başlangıçta sorgu | Ayrım |
|---|---:|---|
| Eski girdi | 432 | Ana eğitimde karşılaşılan adayların temiz sonuçları. Kabul edilen 144 ve elenen 288 ayrıca ölçülür. |
| Tek hareket | 288 | Yeni girdi, bilinen hareket |
| Tanıdık ikili | 288 | Eğitimde görülen çift, yeni girdi |
| **Yeni ikili** | **576** | Eğitimden çıkarılan altı çift, iki bağlam, çift başına 48 yeni girdi |
| **Yeni üçlü** | **576** | Eğitimde hiç üçlü yok. Her iki komşu çift de sıra eğitiminden çıkarılmıştır. |
| Kural dışı | 576 | Yeni ikiliyle aynı sorular, bağımsız rastgele dönüşümlerin ürettiği cevaplar |

Bağlam çifti aynı girdi ve aynı hareketleri kullanır. Uygulama yönü değişir. İki doğru sonucun farklı olduğu çiftlerde ikisini de eksiksiz bilme oranı ayrıca hesaplanır. Kural dışı dalda sorudan anlaşılamayan bir değişim vardır. Bu dalda şans düzeyine yakın sonuç beklenir. Bilgi sızıntısı denetimidir.

### 2. İşlemin adını sakla

Her başlangıçta karıştırılmış **24 yeni işaret** sınanır. On ikisi saklı altı ikilinin iki yönüne, on ikisi bağımsız rastgele dönüşümlere karşılık gelir. Öğrenciye işaretin türü, doğru işlem adları veya eğitimden çıkarılan çiftlerin listesi verilmez.

1. Aynı işaretin ilk 1, 2, 4 ve 8 gösterimini ayrı ayrı değerlendir. Her gösterimde sonucun bir veya iki üyesi yanlış adresle değiştirilmiştir.
2. Daha önce öğrenilen altı hareketten kurulabilen **30 sıralı çiftin tamamını** dene. Tekrar eden hareket yoktur. En iyi adayın gösterimlerdeki ortalama F1’i en az 0,58 ve ikinci adayla farkı en az 0,075 ise kabul et.
3. Kararı aynı işarete ait **24 yeni girdide** sına. Bu girdiler gösterimlere veya başka sınavlara karışmaz. Doğru cevaplar seçim için kullanılamaz.
4. Aynı gösterimlerden sıfırdan yeni bir bağlantı tablosu çıkaran ve en yakın örneği kopyalayan iki rakiple karşılaştır. Kural dışı işaretlerde yanlış kabulü say.

Ana ölçüm dört gösterimdedir. İlk sekiz örneğin yalnız ilgili ön bölümü kullanılabilir. Doğru sırayı seçmek ve yeni girdinin beş hedefini de bulmak ayrı başarılardır. Reddedilen bilinen işaretlerde ana F1 ve tam isabet sıfır sayılır. Yalnız kolay soruları cevaplayan bir sistem böylece yüksek puan alamaz.

## 004-A, B ve C · Hafıza nasıl oluşuyor?

**Gözlem.** Her blokta aynı harekete ait üç farklı aday vardır. Her adayın iki gözleminde 0, 1, 2 veya 4 hedef sırasıyla %24, %30, %22 ve %24 olasılıkla değiştirilir. Hata sayısı iki gözlemde ortaktır. Adayların %18’inde ikinci gözlem ilkini aynen tekrar eder. İki duyunun uyuşması doğruluğu garanti etmez. Ana bütçe işlem başına 24 bloktur. Öğrenme eğrisi, aynı 40 blokluk akışın 8, 16, 24 ve 40 blokluk ön bölümlerini ve aynı yeni soruları kullanır.

**A · Kalıcılaştırma.** Girdi ve iki gözlemin ortalaması 5/24 tabanından merkezlenir. Birlikte etkinleşmelerin dış çarpımları her hareket için ayrı birikir. En yüksek puanlı boş kaynak ve hedefi eşleştiren açgözlü kural, 24 konumluk bir eşleme çıkarır. Bu aşama geçici kayıtların kalıcı tabloya aktarılmasıdır. Bekleme veya biyolojik uyku simülasyonu yapılmaz.

- `birlesik` altı eşleme ve iki bağlam kararını saklar. Öğrenilen adresler 144, bağlam 2 bayttır. `once` ayrıca 144 seçilmiş gözlemi saklar ve tek adımlı tam eşleşmede ilk gürültülü gözleme öncelik verir. Bu nedenle silme sonrası artış, hatalı gözlemin tahmini ezmesinin ortadan kalkmasından da kaynaklanabilir.
- `yeniden` yalnız 144 gözlemi ve yönleri saklayıp tabloyu okurken yeniden kurar. Aynı sonuç beklenir. `butce_iz` aynı 146 bayta sığan son 16 gözlemi hareketlere 3, 3, 3, 3, 2, 2 dağıtır. `sil` bütün belleği kaldırır ve girdiyi geri verir.

**B · Denge merkezi.** Ayrı altı hazırlık dünyasında aday eklemenin sonraki 20 gürültülü gözlemde oluşturduğu puan farkı hesaplanır. Her aday aynı geçmişten değerlendirilir. Grup içinde ortalama çıkarılır ve 0,08 düzenlemeli doğrusal en küçük karelerle bir seçim puanı öğrenilir. Özellikler iki duyunun uyumu, önceki ilişkilerden destek, az görülme ve bunların deneyimle etkileşimleridir. Bu küçük seçici ana dünyalara geçmeden dondurulur. Ana dünyada gelecek gözlem, temiz etiket ve sınav bilgisi kullanmaz.

`son`, `rastgele`, `uyum`, `ters_deger` ve `ters_akis` son adayı, rastgele adayı, duyuları en uyumlu adayı, beklenen yararı en düşük adayı ve ters blok sırasındaki öğrenen seçimi sınar. `tum` bütün adayları işleyen yüksek bütçeli karşılaştırmadır. Saklanacak örneği seçme puanı öğrenilir. Üçte bir oranı araştırmacı tarafından sabittir.

**C · Çok merkezli temsil.** `cok` aynı ilişkinin iki tarafını bağımsız sabit işaret matrisleriyle farklı boyutlara taşır. Her koordinatta toplamın işareti bir bit olarak saklanır. Üç merkez 24 × 32, 32 × 48 ve 48 × 48 boyutludur. Geri yansıtılan puanlar toplanır ve aynı eşleştirme kuralıyla okunur. `eksik_1`, `eksik_2`, `eksik_3` eğitimin ardından bir merkezin gerçek paketini siler. Bağlam yeniden öğrenilmez.

| Temsil | Hareket başına bit | Altı hareket ve bağlam | Ek işaret sözlüğü |
|---|---:|---:|---:|
| Üç merkez | 4.608 | 3.458 B | 5.568 B |
| Tek merkez, 64 × 72 | 4.608 | 3.458 B | 3.264 B |
| Doğrudan 24 × 24 int8 | 4.608 | 3.458 B | 0 B |
| Çıkarılmış adres eşlemesi | 192 | 146 B | 0 B |

Sayılar paket verisini gösterir. Merkez boyutları sabittir. Eşit paket bütçesi toplam RAM eşitliği sağlamaz. Seçici katsayıları (8 adet float64, 64 B), sözlüğü yeniden üretme bilgisi, çalışma alanı, eğitim verileri, yorumlayıcı ve ölçüm maliyeti paketlere dahil değildir.

**D için ek kontroller.** `yakin` her adımda en benzer beş örneğin sonuçlarını ortak üye sayısının karesiyle ağırlıklandırır. `tek_adim` yalnız son hareketi uygular. `baglam_yok` yazılı sırayı izler. `ters_sira` öğrenilen yönü çevirir. `karisik` seçilen girdileri ve çıktı çiftlerini koruyup eşleşmelerini aynı hareket içinde karıştırır. İşaret sınavındaki sekiz yöntem kaynak kodundaki `BLIND` listesinde belirtilir.

## Ölçüm ve önceden belirlenen pilot kararları

Tüm cevaplarda beş tahmin ve beş hedef olduğu için F1, doğru adres sayısının beşe bölünmesine eşittir. Bağımsız birim başlangıçtır. 8 tarama ve 8 ayrı doğrulama başlangıcı kullanılır. Hüküm doğrulama grubuna dayanır. Bir puan 0,01 farktır. “Üstün” yazan her karşılaştırmada ortalama fark eşiğine ek olarak en az 6/8 pozitif fark gerekir. Belirtilmedikçe puan yeni ikili F1’idir.

| Karar | Geçiş koşulu |
|---|---|
| A · Kalıcılaştırma | Arşiv en çok öncekinin %25’i. Tüm eski girdiler ve seçilmiş alt kümede kayıp en çok 3 puan. Eşit bütçeli örnek belleğinden 10 puan üstün. |
| B · Seçim | Rastgele ve son örnekten ayrı ayrı 3 puan üstün. |
| B · Basit yönteme katkı | İki duyunun uyumuyla seçimden 2 puan üstün. |
| B · Sıra dayanımı | Ters blok sırasında başlangıç başına mutlak farkların ortalaması en çok 5 puan. |
| C · Üç merkez | Tek merkezden 2 puan üstün ve doğrudan int8 tabloya göre kayıp en çok 3 puan. |
| C · Merkez kaybı | Üç merkezden herhangi biri silindiğinde en kötü ortalama kayıp en çok 10 puan. |
| D · Yeni ikili | F1 ≥ 0,70. Yakın örneklere ve son harekete göre 10’ar, karışık eşleşmeye göre 15 puan üstün. |
| D · Bağlam | Çiftlerin en az %25’inde iki sonuç da eksiksiz. Bağlamsız ve ters yönlü kolların her birinden 10 puan üstün. |
| D · Yeni üçlü | F1 ≥ 0,60. Üçlüde yakın örneklerden 10, karışık eşleşmeden 15 puan üstün. |
| D · Gizli işlem | Dört örnekte doğru sıra ve kabul ≥ %65. Retler dahil eksiksiz çıktı ≥ %30. Retler dahil F1, sıfırdan öğrenme ve kopyalamadan ayrı ayrı 10 puan üstün. |
| D · Yanlış kabul | Dört örnekte ilgisiz işareti kabul ≤ %10. Kural dışı ikili F1 ≤ 5/24 + 0,05. |

Bu ölçütler ayrı değerlendirilir. Geliştirme başlangıçları 4001 ve 4003’te en yüksek bütçede bazı yöntemler doygunluğa ulaştığı için esas karşılaştırma 24 blokta sabitlendi. Geliştirme ve seçici eğitimi başlangıçları ana panellerin dışındadır.

**Yorum sınırı.** Öğrenci eşlemeleri, yönleri ve kayıt yararına ilişkin ağırlıkları öğrenir. Bire bir dönüşüm ailesi, iki yön seçeneği, sırayla uygulama algoritması ve aday taraması hazır verilir. Yeni kuralların serbestçe icadı, insan düzeyinde anlam veya doğal dil edinimi bu deneyle gösterilemez.

## Çalıştırma ve gizlilik

Tek hücrede **E** ve Drive izni ile 003’teki aynı yazma ve geri okuma kontrolü çalışır. Ardından özel AVUL/004 altında yeni bir koşu klasörüne ham JSON, özet ve iki dosyanın bütünlük bilgilerini taşıyan TAMAM.json yazılır. **DRIVE KAYDI DOĞRULANDI · 2/2** satırını kontrol edin. **H** veya boş yanıt yerel ZIP indirir. Deney sonrası yazma veya eşitleme hatasında da ZIP hazırlanır. Drive’a yazma ön kontrolü başarısızsa E modunda deney başlamaz. Otomatik GitHub aktarımı yoktur.

Bu dizinde Python 3.10+ ve NumPy ile yerel komutlar aşağıdadır. Defter grafikler için ayrıca Matplotlib kullanır.

```bash
python3 -m unittest -v
python3 avul004.py --quick
python3 avul004.py --out kosu.json
```

Prova iki geliştirme başlangıcı kullanır. Son komut tam paneli yeni dosyaya yazar. Ham kayıtta `runs` başlangıçları ve `arms` yöntemleri ayırır. `tasks` isabet ve tam cevap sayaçlarını, `curve` bütçe eğrisini, `retention` seçilen ve diğer eski örnekleri, `blind` işaret ölçümlerini içerir. `results` panel ortalamalarını ve kararları verir. İşaretlerin ham kabul sayıları özette orana çevrilir. `seconds` tüm deneyin çalışma süresidir.
