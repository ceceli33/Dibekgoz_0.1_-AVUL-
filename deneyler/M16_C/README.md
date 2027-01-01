# AVUL M16-C · Dört gruplu bellekte bağlantı yenileme

**Mustafa Akbaş · AkbasCore AI · 1 Ocak 2027 · Araştırma sürümü**

[Çalıştırma](#çalıştırma) · [Yöntem](YONTEM.md) · [Özgün şartname](KABUL.md) · [Sonuç tablosu](sonuc/sayim.csv) · [Atıf ve kayıt](KAYIT.md) · [CPU paketini indir](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/raw/main/deneyler/AVUL_M16_C_CPU.zip)

**Soru.** Sekiz örnek verilen küçük bir sinir ağı, G4’ün doğruluğunu M14-C’nin hesaplama süresinde yakalayabilir mi? M16-C, aynı hücreyi 12 kez çalıştırır. Hücre her turda iletileri değiştirir. Hangi satırlar arasında ne kadar bilgi taşınacağını belirleyen dört bağlantı matrisini yalnızca 1. ve 7. turlarda yeniler. Bu iki tur tasarım sırasında seçildi. Bağlantı değerlerini ve yanıtı öğrenilmiş ağırlıklar belirler.

**Bulgumuz.** Doğrusal B görevlerinde M15-C’ye göre 592 ek doğru yanıt aldık. Böylece G4 ile M15-C arasındaki 1.123 yanıtlık farkın %52,72’si kapandı. M16-C ilk ölçümde M14-C’nin hızına ulaştı. Hesabı sadeleştiren ek kontrolde M14-C daha hızlıydı. G4 doğruluğu yakalanamadı.

**Karar · 4/12 geçti, VETO.** 1.296 temiz görev değerlendirmesinde M16-C’nin en iyi sonucu 37/64 oldu. Hiçbir model bir görevi tam çözemedi. Deney, sınırlı bir sentetik görevde bellek güncelleme sıklığını inceler. Dil modeli başarımı, genel akıl yürütme veya Transformer mimarisi karşısında genel bir üstünlük göstermez.

## Aynı 4.000 adımda sonuçlar

Her model üç başlangıçla değerlendirildi. Temiz ve ±10 sütunlarında 82.944, temiz B sütununda 13.824 yanıt var. Süre, 64 bağımsız sorgunun topluca ileri geçişine ait. Küçük Transformer iki blokludur.

| Ağ | Parametre | Temiz | Tek satır ±10 | Temiz B | Medyan ms | p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| **M16-C** | **17.366** | **%7,50** | **%6,13** | **%13,59** | **7,4318** | **12,51** |
| M15-C | 17.318 | %6,45 | %5,25 | %9,30 | 8,2082 | 14,47 |
| M14-C | 17.298 | %6,22 | %5,23 | %9,79 | 7,4341 | 14,14 |
| G4 | 17.366 | %8,50 | %6,72 | %17,43 | 21,1162 | 34,34 |
| Tek kurulum | 17.366 | %7,17 | %5,92 | %12,07 | 6,4248 | 13,79 |
| Her tur yenileme | 17.366 | %8,41 | %6,62 | %16,82 | 12,3766 | 22,39 |
| Küçük Transformer | 17.377 | %5,01 | %4,70 | %5,98 | 2,0344 | 5,70 |

![M16-C eksi karşılaştırıcı. B ailesinde M15-C’ye göre 4,28 puan kazanç, G4’e göre 3,84 puan kayıp.](sonuc/B_farki.svg)

B’de M15-C’ye göre farkın %95 aralığı +3,22 ile +5,38 puan arasında. G4’e göre aralık −5,22 ile −2,47 puan arasında. [Şekli üreten betik](sekil.py) ile [sayım kodu](sayim.py) aynı eşli yeniden örneklemeyi kullanır. Aralıklar üç eğitim tohumuna koşulludur.

## Aynı eğitim süresinde sonuçlar

Ayrı bir koşuda her model ve başlangıç için 30 CPU saniyesi ayrıldı. Donanıma göre tamamlanan adım sayısı değişir. [Eğitim süreleri ve adımlar](sonuc/egitim.csv) ile [çıkarım ölçümleri](sonuc/sure.csv) ayrı kaydedildi.

| Ağ | Temiz | Tek satır ±10 | Temiz B |
|---|---:|---:|---:|
| **M16-C** | **%6,57** | **%5,27** | **%9,64** |
| M15-C | %6,32 | %5,12 | %9,15 |
| M14-C | %6,28 | %5,07 | %9,27 |
| G4 | %5,05 | %4,49 | %7,04 |
| Tek kurulum | %6,56 | %5,30 | %9,70 |
| Her tur yenileme | %5,64 | %4,75 | %7,84 |
| Küçük Transformer | %4,97 | %4,81 | %5,74 |

## Çalıştırma

ZIP’i açıp `M16_C` dizinine geçin. Depodan çalıştırıyorsanız dizin `deneyler/M16_C`. Denenen ortam Linux x86-64, Python 3.12.16 ve NumPy 2.3.5. GPU gerekmez. Komutlar Bash içindir. NumPy kurulduktan sonra deney çevrimdışı çalışır.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B sayim.py
```

**1. Eğitim yapmadan inceleme.** Son komut SHA-256 listesini denetler. 2.903.040 tahmini kapsayan [blok ve tohum toplamlarından](sonuc/blok.csv) 245 satırın sayım sütunlarını, eşli farkları ve 2–12. maddelerin kararlarını hesaplar. Beklenen son satırlarda `592/1123`, `6 7 8` ve `VETO` yer alır. İlk madde kaynak incelemesini de içerdiğinden özgün kayıttan aktarılır. Blok toplamları tekil yanıtları ve ham hata büyüklüklerini içermez. CSV’deki ortalama mutlak hata ve 0,0001 toleransındaki görev sayısı için tekrar eğitim gerekir.

**2. Kurulumu sınama.** Aşağıdaki komut veriyi üretir, üç veri özetini ve kuralları denetler, 32 adım eğitir ve ayrı bir dizinde 64 tahmin yapar. Bu yalnızca kurulum testidir.

```bash
python -B tekrar.py --kisa --cikti prova
```

**3. Bir modeli sıfırdan eğitme.** 111 başlangıcı ve 4.000 adımla M16-C’yi kurar. Aynı kontrol ortamında temiz sonuç 1.951/27.648’dir. İkinci komut, üretilen modeli yalnız sekiz gözlem ve sorgularla çalıştırır.

```bash
python -B tekrar.py --tek --cikti tek
python -B tek/motor/predict.py < tek/ornek.json
```

**4. Yedi modeli karşılaştırma.** İlk komut 21 sabit adım eğitimini üç süreçte çalıştırır. Ardından hız, ek eğimler, eski B görevleri, türev ve sıralama kontrollerini yürütür. Linux dışında `--hiz` seçeneğini kaldırın. İkinci komut 21 eğitimi süre bütçesiyle baştan yürütür ve en az 630 CPU saniyesi ister. Komutlar birbirinden bağımsızdır.

```bash
python -B tekrar.py --tam --is 3 --hiz --cikti sabit
python -B tekrar.py --sure --cikti zaman
```

Her çalıştırmada yeni bir çıktı dizini seçin. Eğitim çıktıları yalnız bilgisayarınıza yazılır. `tekrar.csv` her model ve tohumun sayımlarını, `tahmin/` ham çıktıları içerir. `hit_delta` yerel doğru sayısından arşivdeki doğru sayısını çıkarır. Sayıların eşitliği, her yanıtın aynı olduğunu kanıtlamaz. Sayımları toplarken `ALL` satırlarıyla aile satırlarını birlikte toplamayın. Sayısal kitaplık ve donanım farkları eğitim sonuçlarını etkileyebilir. Yerel ölçümler arşiv kararını değiştirmez.

## İnceleme rehberi

- [Yöntem](YONTEM.md) hücre denklemini, veri bölünmesini, yeniden örneklemeyi ve genelleme sınırlarını açıklar. 216 sınav işlevinden 47’sinin biçimi, sabit terim çıkarıldığında eğitimle örtüşür.
- [Veri üreticisi](kod/uret.py) ve [bağımsız denetim](kod/bankcheck.py) eğitim ve sınav işlevlerini denetler. Sonuçlar artık açıktır. Aynı sınavı kullanarak yapılacak yeni geliştirmeler için ayrı bir doğrulama kümesi gerekir.
- [Hücre](kod/cell16.py), [eğitim](kod/fit.py) ve [tek motor](kod/deploy.py) ayrı dosyalardadır. Karşılaştırıcılar birbirinden bağımsız eğitilir. Tek bir tahminde yalnız bir ağ çalışır.
- 1 MB sınırı, açılmış çıkarım kodu ile tek ağırlık takımının toplamına uygulandı. Özgün boyut 79.574 bayttı. Python, NumPy ve çalışma belleği bu hesaba dahil değildir. 64’lü ölçümde izlenen geçici tahsis zirvesi 2.098.860 bayttı.
- [Atıf ve sürüm kaydı](KAYIT.md) arşiv özetlerini, katkıları ve sürümün nasıl doğrulanacağını açıklar. [Araştırma lisansı](LICENSE.md) geçerlidir.
