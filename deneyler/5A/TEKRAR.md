# AVUL 5A · CPU’da bağımsız tekrar

Python 3.12 (özgün koşu 3.12.16), NumPy 2.3.5 ve SciPy 1.17.0. Linux tabanlı bir ortam önerilir. Bazı betikler `resource` modülünü ve çoklu süreçleri kullanır. GPU, Colab, hesap anahtarı ve özel depolama erişimi gerekmez.

**Kapsam.** Buradaki kaynak kod ve tarihsel planlarla sıfırdan yeni deney kayıtları üretilir. Özgün Dibekgoz gövdesi zaten [kamuya açık sabitlenmiş sürümde](https://github.com/ceceli33/Dibekgoz/blob/b959c1bfda4035effb2ceca5090be2506e3905ae/okul/006B/son.npz) bulunuyor. `fetch_core.py` bu dosyayı çekip SHA-256 değerini doğrular; değiştirmez. Depoya ikinci bir ağırlık kopyası eklenmedi. AVUL'a ait özel eğitim durumları dağıtılmaz.

## Hızlı başlangıç

Depoyu indirdikten sonra terminalde `deneyler/5A` dizinine geçin. 40 turun tamamı için şu komutları çalıştırın.

```bash
python3 -m pip install -r requirements.txt
python3 -B reproduce.py --through 40 --out ../5A_40_yeni
```

Çıktı için yeni bir dizin adı seçin. Program dizin zaten varsa durur. Eğitim, ölçümler ve yeni durumlar yalnız bu dizine yazılır. Çıktıların yanlışlıkla Git’e eklenmesini önlemek için burada bir `.gitignore` oluşturulur. Çıktı klasörünü veya o klasörde üretilen kayıtları yayımlamayın.

| Seçenek | Neyi çalıştırır? |
|---|---|
| Varsayılan veya `--through 20` | İlk seriyi ve T20 hareket / yapı denetimini korur. |
| `--through 40` | İlk serinin ardından T21–T40 eğitimlerini, kendi içlerindeki ayrı sınamaları, karar kontrolünü ve T40 eski oda ölçümünü çalıştırır. |
| `--through 40 --audit` | Bunlara ek olarak T21–T40’ın ayrı denetim betiklerini ve T40 geri çağırma tablolarını üretir. Daha uzun sürer. |
| `--full-check` | Bu seçeneği destekleyen erken turlarda sekiz başlangıcın tümü için ek kontrol yapar. |
| `--core /path/to/son.npz` | Daha önce indirilmiş, aynı özete sahip açık çekirdeği kullanır. |

**Kaydedilen bir koşuyu eğitim yapmadan denetlemek için** aynı kaynak dizininde aşağıdaki komutu kullanın.

```bash
python3 -B dogrula.py ../5A_40_yeni
```

[Doğrulayıcı](dogrula.py) T00 özetini ve her turun kararını o turdaki ölçüm satırlarından yeniden hesaplar. Her öğrenci için kabul edilen durumun seçilen adayla, ret durumunda önceki sürümle aynı olduğunu denetler. T21–T40 için yayımlanan toplu ölçümleri de karşılaştırır. Tam seride beklenen özet **40 tur, 14 kabul, 26 ret, 320 model kaydı**. T00’ın sekiz kurulum dosyası bu 320’ye dahil değildir. İlk 20 turun klasörünü kontrol ederken `--through 20` ekleyin.

### Sonuç dosyalarını okuma

- [olcumler.json](olcumler.json) içindeki `rounds` dizisi tüm turları içerir. `accepted` o turdaki kararı, `retained` tur sonunda elde kalan sürümü gösterir. `previous_task`, `T20` ve `structure` ilk seriye aittir.
- `T21_T40` altında `percent` su alınan seçimlerin yüzdesidir. `grow` aday, `parent` önceki kabul edilmiş sürüm, `best_control` o turda kıyaslanan en başarılı kontroldür. T24’te zamanlamayı tek başına sınayan eş okuma `legacy` adını taşır. T26’dan itibaren `main` ve `audit` aynı sekiz başlangıcın farklı çekilişleridir. Bağımsız ek denetimler bunlardan ayrıdır.
- `gates` içindeki `false` o koşulun kaçtığını gösterir. `strong` güçlü rakip kıyasını, `prior` eski bağlamı, `recall` eski seçime dönüşü, `return_dormant` ve `return_woke` ise grubun devreden çıkışını ve yeniden etkinleşmesini sınar. `T28_direct_percent` T40’taki ayrı T28 karşılaştırmasıdır. `formal_qualified` yalnız kör finalin sayısal yeterliliğidir.
- T21–T24’ün ana planları kod içindeki dosya özetiyle denetlenir. T30–T40 ana planlarının kamu kopyalarından özel depolama, paket kimlikleri ve oturum notları çıkarıldı. Deneyler, eşikler, tohumlar ve sonuçları hesaplayan ana `tNN.py` dosyaları korundu. T30’da sonuçlar alınmadan önce olasılık hesabı sayısal taşmaya karşı düzeltildi. T28’in ikincil ters işaret koşulundaki adım farkı [tur defterinde](TURLAR.md#t28) belirtilmiştir.
- T40’ın eski görevleri hesaplayan betiğinde durum listesi son kararı okuyacak şekilde güncellendi. Sabitlenmiş T37–T39 kodu ve T40 deney hesabı korunur. Dosya özeti denetimleri için satır sonlarını LF olarak koruyun. Python’u `-O` ile çalıştırmayın.
- Tüm serinin aynı makinede baştan üretilmesi zaman alır. Eski turları tek tek rastgele sırayla çalıştırmak gerekli ara kayıtları sağlamaz. T28’den sonraki adayların önceki ret ağırlıklarını almadığını program denetler.

### Kayıt denetimi

T00 kurulum özeti, 40 karar ve 320 seçilmiş durum özgün satırlar ve deney koduyla kontrol edildi. T29–T40’taki sekizer durum özgün T28 kayıtlarıyla bayt düzeyinde aynı kaldı. Yeni bir koşuyu eski koşuyla karşılaştırırken model içeriğiyle sıkıştırılmış dosyayı ayırın. T26 tekrarında sekiz modelin açılmış içeriği aynıydı. Bazı gzip dosyalarında işletim sistemi başlık baytı farklıydı. Bir koşu içindeki geri alma kontrolü ayrıca yapılır.

### T40 yayını sırasında yapılan kontroller

| Kapsam | Ne tekrarlandı? |
|---|---|
| T00–T20 | Sabitlenmiş açık çekirdekten sıfırdan çalışan ilk seri, kurulumla birlikte 168 dosyada özgün kayıtla bayt düzeyinde eşleşti. |
| T21–T29 | Doğrulanmış ilk seri kayıtlarından ayrı bir çalışma klasöründe eğitim ve sınama tekrarlandı. Dokuz turun her birinde karar, yayımlanan ana ölçümler ve açılmış sekiz model içeriği eşleşti. |
| T30–T34 ve T36–T39 | Özgün sekizer ölçüm satırından kararlar ve seçilen durumlar yeniden hesaplandı. Bu dokuz turda eğitimin tamamı yeniden çalıştırılmadı. |
| T35 ve T40 | Doğrulanmış ara kayıtlardan ana eğitim ve sınamalar yeniden çalıştırıldı. Kabul koşulları, dönüş ödülleri ve yayımlanan ölçümler eşleşti. |
| T40 eski odalar | Tüm dört yöntem tekrar çalıştırıldı. 512 iz özeti özgün koşuyla eşleşti. Bu karşılaştırmanın içinde T19 ve T28 için 128 eşli iz var. |

Bu denetimler bölümler halinde yürütüldü. Tüm eğitim ve ek kontroller tek bir komutta baştan sona yeniden koşturulmadı. Ayrı denetimlerde T35–T40 özet betikleri kaydedilmiş sekizer başlangıçla yeniden çalıştırıldı. [T40 tabloları](T40/AUDIT_TABLOLAR.md) bu toplu hesaptan gelir. Yeni CPU sürelerinin eski sürelerle eşleşmesi beklenmez.

## İlk 20 tur için özgün kullanım

Bu komut `--through 20` ile aynı kapsamı çalıştırır.


```bash
python3 -m pip install -r requirements.txt
python3 reproduce.py --out ../5A_yeni_kosum
```

Önceden indirilmiş çekirdekle ilk seriyi de çalıştırabilirsiniz.

```bash
python3 reproduce.py --out ../5A_yeni_kosum --core /path/to/son.npz
```

Çıktı dizini önceden var olmamalıdır. Betik mevcut araştırma dosyalarını değiştirmez. Önce çekirdek ve yapısal öğrenme yazılım testlerini yürütür, ardından T00–T20 sırasını korur. Kabul kararlarını yeniden hesaplar; ret halinde kabul edilmiş ebeveyni taşır. En sonda ilk-son karşılaştırmasını ve bağımsız hareket denetimini yapar. `--full-check` her uygun deneyde tüm sekiz kökün ek geri oynatmasını açar. Eğitim ve testler CPU'ya göre birkaç dakika veya daha uzun sürebilir.

## Yöntem

- T00, iki su kaynağı, su düzeyi 0–9; karar öncesi tüketim ve seçimin ardından gözlenen ikili sonuç. Çekirdek için 18 ön-eylem görünümü.
- T01–T08 yeni bit ve seçici izler; T09–T12 kalıcı adres ve geçici sapma; T13–T16 gürültülü doku ve yerel güven; T17–T20 birleşme, budama ve bağımsız sınama.
- Aday eşiklerini planlar ve kod tanımlar. T10–T20 geliştirme ve sınav tohumları ayrıdır. Kod, kabul edilen gelişim yolunda sabitlenen geliştirme seçimini içerir; `--dev` destekleyen deneyler geliştirme karşılaştırmasını tekrar yapabilir. Bu seçenekler ana koşudan önce ayrı kopyada kullanılmalıdır.
- 8 eğitim kökü bağımsız örnek birimidir. Aynı çekilişle yapılan karşılaştırmalar, aynı kökün adımları ve aynalanan akışlar bağımsız örnek olarak sayılmaz.
- Sonuçların yeniden üretildiği çalışma ortamına bağlı küçük sayısal farklar olabilir; çalışma zamanı ve RAM donanıma bağlıdır. Tohumlar ve sürümler sabitlenmiştir. Doğrudan karşılaştırma için [olcumler.json](olcumler.json) toplu ilk sonuçları verir.

## Yeniden sınama

İlk seriyi yeniden sınamak için oluşturulan çıktı klasörüne geçin.

```bash
python3 -B t20.py --check --full
python3 -B final20.py
python3 -B T20/audit.py
python3 -B T20/structure.py
```

`final20.py` aynı gözlemle ilk ve son ajanı karşılaştırır; yeni doku görevinin ek algı bilgisi ayrı raporlanır. Hareket denetimi farklı zaman aralıklarında T19'u kendi ebeveyni, sabit yapı ve yerel lojistik okumayla sınar. Yapı denetimi etkin merkez sayısını, birleşmeyi ve eski adreslerin korunmasını doğrular. Kabul zinciri tarihsel sonuçlarla birebir yeniden elde edilmeden son durumun aynı olduğunu iddia etmeyin.

Üretilen yerel kayıt ve ağırlıkları paylaşmak için ayrıca karar gerekir. Bu depo yalnız kaynak kod, plan, yöntem ve toplu sonuç içerir.

## İlk yayının tekrar sonucu

Yeni ve boş bir çalışma klasöründe açık çekirdekten T00–T20 eğitim zinciri yeniden çalıştırıldı. 20 kabul/ret kararı aynı çıktı. T00 kurulumundaki 8 ve T01–T20'deki 160 kabul kaydı (toplam 168 sıkıştırılmış durum dosyası) özgün özel koşuyla bayt düzeyinde eşleşti; ilk-son karşılaştırmasının her ölçümü de aynı çıktı. Bu dosyaların hiçbiri yayına eklenmedi. T02 doğrulayıcısındaki özel arşiv sağlama toplamına bağlı satır, yeniden üretilen T01 planı ve kaynak kodu doğrulamasıyla değiştirildi; T02'nin eğitim, durum ve ölçüm denetimleri korundu. Eğitim betikleri ve tarihsel planlar aynen korundu.
