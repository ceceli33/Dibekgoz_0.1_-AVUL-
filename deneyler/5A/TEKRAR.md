# Bağımsız CPU tekrarı

Python 3.12 (özgün koşu 3.12.16), NumPy 2.3.5 ve SciPy 1.17.0. Linux tabanlı bir ortam önerilir. Bazı betikler `resource` modülünü ve çoklu süreçleri kullanır. GPU, Colab, hesap anahtarı ve özel depolama erişimi gerekmez.

**Kapsam.** Buradaki kaynak kod ve tarihsel planlarla sıfırdan yeni deney kayıtları üretilir. Özgün Dibekgoz gövdesi zaten [kamuya açık sabitlenmiş sürümde](https://github.com/ceceli33/Dibekgoz/blob/b959c1bfda4035effb2ceca5090be2506e3905ae/okul/006B/son.npz) bulunuyor. `fetch_core.py` bu dosyayı çekip SHA-256 değerini doğrular; değiştirmez. Depoya ikinci bir ağırlık kopyası eklenmedi. AVUL'a ait özel eğitim durumları dağıtılmaz.

Deponun bu klasöründe:

```bash
python3 -m pip install -r requirements.txt
python3 reproduce.py --out ../5A_yeni_kosum
```

Daha önce indirilmiş **kamuya açık** çekirdeği kullanmak için:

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

Üretilen çıktı klasöründe:

```bash
python3 -B t20.py --check --full
python3 -B final20.py
python3 -B T20/audit.py
python3 -B T20/structure.py
```

`final20.py` aynı gözlemle ilk ve son ajanı karşılaştırır; yeni doku görevinin ek algı bilgisi ayrı raporlanır. Hareket denetimi farklı zaman aralıklarında T19'u kendi ebeveyni, sabit yapı ve yerel lojistik okumayla sınar. Yapı denetimi etkin merkez sayısını, birleşmeyi ve eski adreslerin korunmasını doğrular. Kabul zinciri tarihsel sonuçlarla birebir yeniden elde edilmeden son durumun aynı olduğunu iddia etmeyin.

Üretilen yerel kayıt ve ağırlıkları paylaşmak için ayrıca karar gerekir. Bu depo yalnız kaynak kod, plan, yöntem ve toplu sonuç içerir.

## Yayın öncesi tekrar sonucu

Yeni ve boş bir çalışma klasöründe açık çekirdekten T00–T20 eğitim zinciri yeniden çalıştırıldı. 20 kabul/ret kararı aynı çıktı. T00 kurulumundaki 8 ve T01–T20'deki 160 kabul kaydı (toplam 168 sıkıştırılmış durum dosyası) özgün özel koşuyla bayt düzeyinde eşleşti; ilk-son karşılaştırmasının her ölçümü de aynı çıktı. Bu dosyaların hiçbiri yayına eklenmedi. T02 doğrulayıcısındaki özel arşiv sağlama toplamına bağlı satır, yeniden üretilen T01 planı ve kaynak kodu doğrulamasıyla değiştirildi; T02'nin eğitim, durum ve ölçüm denetimleri korundu. Eğitim betikleri ve tarihsel planlar aynen korundu.
