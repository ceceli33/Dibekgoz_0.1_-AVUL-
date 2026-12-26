# AVUL 003 R1 · Grup belleği ve çok boyutlu geri çağırma

[**Colab’da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/003/AVUL_003.ipynb) · [Kaynak kod](avul003.py) · [Yazılım testleri](test_003.py) · [002 bulguları](../002/SONUC.md)

**003 tamamlandı.** [Sonuç raporu](SONUC.md) · [Kimliksiz ölçümler](sonuc.json) · [Ek inceleme](ek_olcumler.json) · [Denetim kodu](denetim.py) · [Koşu öncesi plan](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/98bf77f7d97068526a9231fc2f241e7037b971f2/deneyler/003/README.md)

%10 ve %25 değişimin ortalamasında grup arşivini okumak ilk ipucundaki F1’i 11,76 puan artırdı. Değişken boyutlu vektörler, aynı grupları saklayan adres maskesini geçemedi. Sakin dönemde grup sayısı %73,98 azaldı ve eski ortamı hatırlama 25,53 puan geriledi.

## Deney planı

002’de eski ortam aynen geri geldiğinde grup belleği başarılıydı. Vektörde ilişki saklama ayrı bir sınavdı. 003’te her yerel grup tek bir ikili vektör olarak kaydediliyor. Öğrenci, geri döndüğü ortamı kısmen görüyor. Geçerli eski bağları hatırlarken eskimiş bağları da yanlışlıkla geri getiriyor mu?

Örneğin, bir kaynak eskiden A, B, C ve D noktalarını birlikte etkiliyordu. Şimdi D’nin yerini E aldı. Öğrenci yalnız A, B ve E’yi görürse C’yi hatırlaması yararlı, D’yi de geri getirmesi hatalı. Toplam F1 bu iki olayı birleştirir. Rapor ikisini ayrıca sayar.

| Soru | Deneyde değişen özellik | Başlıca ölçüm |
|---|---|---|
| 1. Bir kaynak kaç anı tutmalı? | Yerel ihtiyaç 2, 4 veya 6 örüntü. Sonra uzun süre tek örüntü. | Grup sayısı, arşiv baytı ve küçülme sonrası hatırlama |
| 2. Eski dünya ne kadar değişebilir? | Aynı geçmişten %0, %10, %25, %50, %75 ve %100 değişim | İlk ipucu F1, eskimiş bağların ilk ve üçüncü ipucunda açılma oranı |
| 3. Her anıya kaç boyut gerekli? | Yazarken 32, 100, 200, 512 veya 1.024 boyuttan seçim | Hatasız çözme, boyut dağılımı, sabit boyuta göre bedel |
| 4. Grup ve vektör birlikte işe yarıyor mu? | Eksik ipucuyla grubu bul, çöz ve güncel gözlemle birleştir | Görünmeyen geçerli bağlar, yanlış anılar, maskeye ve listeye göre fark |

## Öğrenci ne yapıyor?

```mermaid
flowchart TD
  A["Gürültülü yerel gözlemler"] --> B["Son beş gözlemde çoğunluk"]
  B --> C{"Kararlı grup tanıdık mı?"}
  C -->|Evet| D["Son görülme zamanını yenile"]
  C -->|Hayır| E["Grubu vektöre yaz ve boyutu sınayarak seç"]
  D --> F["Yerel paket arşivi"]
  E --> F
  F --> G["Dönüşte paketleri çöz ve sırala"]
  H["Eksik ipucu"] --> G
  G --> I{"Yeterli kanıt var mı?"}
  I -->|Evet| J["Desteklenen eski bağları ekle"]
  I -->|Hayır| K["Güncel gözlemleri kullan"]
```

**Dünya.** 64 kaynak ve 64 ayrı hedef var. İlk ortamda her kaynağın 4 × 4 × 4 çevrimsel ızgarada altı komşusu ve iki veya altı ek hedefi var. Etiketler karıştırılıyor. 32 kaynak sekiz, 32 kaynak on iki hedefi etkiliyor. Toplam 640 yönlü bağ var. Öğrenciye koordinatlar, temiz cevaplar, değişim oranı ve talep sınıfı verilmiyor.

**Öğrenme.** 20 kaynak iki, 20 kaynak dört, 24 kaynak altı farklı yerel örüntü görüyor. Yedi evre, her biri 10–12 gözlem. İlk üç evre A, B, A sırasıyla sunuluyor. Sonraki dört evre diğer örüntüler arasında dönüyor. Her doğru hedef %90 olasılıkla gösteriliyor. Ayrıca bir rastgele adres hedef dışındaysa ekleniyor. Son beş gözlemin çoğunluk kümesi 2–16 üyeli ve önceki kümeyle F1 ≥ 0,90 ise kayıt adayı oluyor. Mevcut paketle F1 ≥ 0,85 ise zaman damgası yenileniyor. Aksi halde yeni paket açılıyor.

**Büyüme ve unutma.** Varsayılan üst sınır kaynak başına altı paket. Son eşleşmenin üzerinden 54 adımdan fazla geçerse paket siliniyor. Kapasite aşılırsa en uzun süredir eşleşmeyen paket çıkıyor. Ayrı bir sınamada öğrenci son örüntüyü 66 adım daha görüyor. Sonra ilk ortama ait aynı eksik ipucu yeniden sunuluyor. Sakin dönemden önceki ve sonraki F1 birlikte raporlanıyor. `iz_koru` kolu en az sekiz adım aradan sonra tekrar eşleşen en son grubu yaşlanmaya karşı koruyor. Koruma kapasite sınırını aşamıyor.

**Bir grup, bir vektör.** Her hedefin ortak sözlükte +1 ve −1 değerli bir vektörü var. Kümedeki hedef vektörleri toplanıyor, toplamın işareti alınıyor ve kaynak rolüyle bileşen bazında çarpılıyor. Sıfır toplam +1 sayılıyor. Her bileşen bir bit. Öğrenci paketi aynı rolle çözüp 64 hedefi iç çarpımla sıralıyor. İlk k adresi alıyor. k, öğrenilen grubun boyu. Yeni grubu tam geri veren ve son seçilen adresle sıradaki aday arasında en az 0,03 normalize puan farkı bırakan en kısa vektör seçiliyor. Hiçbiri geçmezse 1.024 boyut saklanıyor ve varsa çözme hatası sayılıyor.

Boyut her **yeni yazmada** seçilir. Daha önce kaydedilen vektörler yerinde genişletilmez. `up` ve `down` aynı kaynağın ardışık yazmaları arasındaki boyut değişimleridir. Sırasız grup üyeliği temsil edilir. 002’deki sıralı rol-değer sınavından farklı bir görevdir. Fiziksel uzayın üç ekseniyle vektörün boyutu ayrı değişkenlerdir.

## Dönüş ve ölçümler

Arşiv dondurulur. Sınava yalnız paketler ve ortak sözlük taşınır. Altı dal aynı arşivi, aynı görünürlük maskelerini ve aynı rastgele ek adresleri kullanır. Her değişim düzeyinde belirli sayıda eski bağ ilk kümenin dışından yenileriyle değiştirilir. %10 kolunda kaynak başına bir bağ, toplam 64/640 değişir. Diğer oranlar her kaynakta tamdır. Dallar birbirinden öğrenmez.

Altı ipucunda doğru hedefin gösterilme olasılığı sırasıyla %55, %72 ve dört kez %80’dir. Her seferinde en çok bir yanlış adres eklenir. **Ölçüm ipucundan sonra yapılır.** 002’de tahmin gözlemden önceydi. İki deneyin ilk F1 puanları doğrudan karşılaştırılamaz.

- Güncel tahmin en fazla son üç ipucunda çoğunlukla görülen adreslerden oluşur. Eşleştirmede çoğunluk iki adresten küçükse son ipucu kullanılır. Vektörlü kol adayları, ipucu adreslerinin normalize iç çarpım toplamını ipucu boyunun kareköküne bölerek sıralar.
- En iyi adayla en az iki ortak adres ve F1 ≥ 0,60 yeterli. Alternatif olarak en az üç ortak adres, F1 ≥ 0,46 ve diğer grupların en iyi F1 puanına en az 0,18 fark gerekir. İlk ipucunda kabul edilen grup güncel kümeye katılır. Sonrasında son iki gözlemde de görünmeyen eski bağ geri çekilir.
- `first`, `early` ve `last` ilk ipucu, ilk üç ipucunun toplamı ve son ipucu için F1 değerleridir. Her başlangıçta 64 kaynağın sayaçları toplanır. F1 = 2 × doğru / (2 × doğru + yanlış + kaçan). Sonra başlangıçların ortalaması alınır.
- `hidden` ilk ipucunda gizli kalan, hâlâ geçerli eski bağların bulunan oranıdır. `stale` ve `stale3` iptal edilmiş bağların ilk ve üçüncü ipucunda tahminde bulunma oranıdır. Gürültü de yanlış bağ üretebilir. `new` yeni bağları bulma oranı, `read` grubun kabul edildiği kaynak oranı, `added_precision` ipucunda olmayan ek tahminlerin doğru payıdır. Payda yoksa değer boş bırakılır.

## Yirmi karşılaştırma kolu

| Kollar | Hangi etkiyi ayırıyor? |
|---|---|
| `birlesik`, `okuma_yok`, `yanlis_rol` | Aynı arşivi doğru rolle oku, okumayı kapat veya başka kaynağın rolüyle çöz. Yanlış rol çözücüye bağımlılığı sınar. |
| `cozulmus`, `karisik` | Çözülmüş kümeleri F1 ile sırala. İkinci kolda grup büyüklüklerini ve adres sıklıklarını koruyarak üyeleri gruplar arasında değiştir. Birlikte saklamanın katkısını bu çift gösterir. |
| `maske`, `liste` | Aynı üyeleri 64 bit maske veya adres başına altı bitle kayıpsız tut. F1 ile sırala. `cozulmus` ile kıyas temsili, `birlesik` ile `cozulmus` kıyası sıralamayı sınar. |
| `kati`, `kopyala` | Yalnız güçlü eşleşmeyi kabul et veya kabul edilen grubu güncel düzeltme uygulamadan kopyala. |
| `d32`, `d100`, `d200`, `d512`, `d1024` | Her grubu aynı sabit boyutta yaz. |
| `uc_yuva`, `alti_yuva`, `iz_koru` | Üç veya altı yuva sınırıyla yaşlanmayı kapat ya da yinelenen bir grubu koru. |
| `butce_hd`, `butce_maske`, `butce_liste` | Kaynak başına 256 bayt ortak üst sınır. Başlık dahil. Aynı sınır, aynı fiilî tüketimi gerektirmez. |

**Maliyet.** Her paketin dört baytlık başlığı tür ve boyut kodunu, üye sayısını ve zamanı içerir. Vektörde veri boyutu yukarı yuvarlanmış boyut / 8 bayttır. Maske 8 bayt, liste yukarı yuvarlanmış 6k / 8 bayttır. `archive_bytes` ve `post_bytes` yalnız saklanan paketleri sayar. Vektörler ayrıca 131.072 baytlık ortak int8 sözlük kullanır. Python nesneleri, eğitim penceresi ve sorguda geçici çözülen kümeler arşiv boyuna dahil değildir. Öğrenme ve sorgu süreleri değerlendirme yükü de içerir. Sorguda bir kaynak bir kez çözülerek altı dalda kullanılır. Toplam RAM, telefon performansı ve elektrik tüketimi ölçülmez.

## Tam koşudan önce sabitlenen kararlar

Geliştirme başlangıçları 3001 ve 3011. Zayıf eşleşme kuralı ve bir grubu koruma denemesi geliştirme sırasında eklendi. Ana deney [kodda](avul003.py) sabitlenmiş 8 tarama ve farklı 8 doğrulama başlangıcı kullanır. Tüm kollar bir başlangıçta aynı veriyi görür. Bağımsız birim başlangıçtır. Hüküm doğrulama paneline dayanır. Eşikler pilot karar kurallarıdır.

Varsayılan kıyas %10 ve %25 değişimde ilk F1 farklarının eşit ağırlıklı ortalamasıdır. Bir puan 0,01 F1 veya oran farkıdır. Aşağıdaki “üstünlük” için ayrıca 8 başlangıcın en az 6’sında pozitif fark gerekir.

| Karar | Geçme ölçüsü |
|---|---|
| Grup yapısı | Çözülmüş doğru gruplar karışık gruplardan en az 5 puan üstün. |
| Geri çağırma | Birleşik kol okuma kapalı ve yanlış rollü kolların her birinden en az 5 puan, gizli bağlarda okuma kapalı koldan en az 10 puan üstün. |
| Büyük değişim | %75 ve %100 ortalamasında okuma kapalı kola göre kayıp en çok 2 puan. %100’de grubu kabul oranı en çok %10. Kısmi değişimdeki yanlış hatırlama ayrıca incelenir. |
| Yerel grup sayısı | Altı ve iki örüntülü kaynaklar arasında en az bir grup farkı. Sakin dönemden sonra kalan grup sayısı en çok %65. %0, %10 ve %25 ortalamasında altı yuvalı kola göre kayıp en çok 3 puan. |
| Hatırayı koruma | Sakin dönem sonrası tam dönüşte ilk F1 kaybı en çok 3 puan. Koruma kolunun ayrıca en çok %65 grup tutması gerekir. |
| Değişken boyut | 1.024’e göre kayıp en çok 2 puan, arşiv en çok %75, yazma boyutu iki yönde de değişmiş olmalı. |
| Maskeye göre vektör üstünlüğü | En az 2 puan üstünlük veya en çok 1 puan kayıpla en az %20 küçük paket arşivi. Ortak sözlüğün bedeli ayrıca değerlendirilir. |

Bir kararın geçmesi diğerini garanti etmez. Özellikle eski grubun eksik doğru üyelerini bulmak, geçersiz üyelerini de ilk anda geri getirebilir. İlk ve üçüncü ipucundaki yanlışları birlikte okuyun.

## Tekrar ve kayıt

Colab’da CPU yeterli. Tek hücreyi çalıştırın. Başlangıçta **E** seçerseniz Google Drive’a izin verin. **DRIVE HAZIR** mesajından sonra deney başlar. Bu mesajdan önce bağlantı veya yazma denetimi başarısız olursa hesaplama başlamaz.

Ham ve özet JSON dosyaları AVUL/003 altında her koşuya özel bir klasöre yazılır. Geçici dosya ve son kopya okunarak doğrulanır. İki dosyanın SHA-256 değerlerini içeren `TAMAM.json` en son yazılır. Defterin kendisinin bağladığı Drive oturumunda kapanışta eşitleme yapılır. Önceden bağlı oturum açık bırakılır. **DRIVE KAYDI DOĞRULANDI · 2/2** mesajı bağlı klasördeki dosyaların geri okunduğunu belirtir. **H** veya boş yanıt Drive’a bağlanmadan ZIP indirir. Deney sonundaki yazma veya eşitleme hatasında da yerel ZIP hazırlanır. GitHub’a otomatik aktarım yapılmaz.

Kayıt kodu [Dibekgöz 4J REV2.1](https://github.com/ceceli33/Dibekgoz/blob/8935aaca34005d7ce555ff3312ee0f904d34742d/okul/006B/Ders4J_REV2_1/Dibekgoz_006B_Ders4J_REV2_1_T4.ipynb) içindeki E/H, ZIP ve eşitleme adımlarını, [QHM TEST008](https://github.com/ceceli33/Qwen-H3-Memory-/blob/f7e6e9dce9d4d2de486c099aa17dd763bf5851de/deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c/QHM_TEST008_CPU.ipynb) içindeki Drive bağlantısını ve [QHM TEST010](https://github.com/ceceli33/Qwen-H3-Memory-/blob/f7e6e9dce9d4d2de486c099aa17dd763bf5851de/deneyler/TEST010/REV1/src/calistir.py) içindeki dosya yazma ve denetleme işlevlerini kullanır. AVUL diğer deneylerin Drive dosyalarını okumaz.

Yerel çalıştırma için bu dizinde Python 3.10+ ve NumPy yeterlidir.

```bash
python3 -m unittest -v
python3 avul003.py --quick
python3 avul003.py --out kosu.json
```

İkinci komut yalnız geliştirme provasıdır. Son komut yeni bir dosyaya tam kayıt yazar. Ham kayıtta `runs → arms → counts` altında her oran için altı satır vardır. Sütunlar sırasıyla doğru, yanlış, kaçan, açılan eski geçersiz, toplam geçersiz, bulunan yeni, toplam yeni, bulunan gizli, ilk ipucunda gizli kalan geçerli, kabul edilen grup, o anki ipucuna eklenen ve bunların doğru olanlarıdır. Ham dosya, başlangıç ve kol düzeyinde sayaçları saklar. Defterin çizimleri Matplotlib kullanır.
