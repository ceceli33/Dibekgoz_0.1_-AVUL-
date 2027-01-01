# AVUL M11 · J1 belleği ve 12 tur

Mustafa Akbaş · AkbasCore AI · 1 Ocak 2027 · CPU araştırma kaydı

**Bir ağ sekiz örnekten öğrendiği ilişkiyi 64 yeni girdiye taşıyabiliyor mu?** Beş yöntemden hiçbiri tek bir görevi bile 64/64 çözmedi. J1 belleğiyle on iki tur çalışan J12, tek soruda en yüksek ortalamayı elde etti. Kazancı eğitimde karşılaştığı türlerde yoğunlaştı. M11 referans olarak korunuyor.

[Kaynak paketi](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/raw/refs/heads/main/deneyler/AVUL_M11_J12_CPU.zip) · [Yöntem](YONTEM.md) · [Sayımlar](sonuc/) · [Atıf](ATIF.bib) · [Depo lisansı](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/LICENSE.md)

## CPU ile çalıştırma

Paketi açıp `M11_J12` klasörüne geçin. Depoyu indirdiyseniz çalışma klasörü `deneyler/M11_J12` olur. Referans ortamı Linux x86-64, Python 3.12.16, NumPy 2.3.5 ve OpenBLAS 0.3.30. Örnek komutlar Linux içindir. Kurulumdan sonra deney çevrimdışı çalışır. Haricî bir veri dosyası veya model hesabı gerekmez.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
sha256sum --quiet -c SHA256SUMS
python -B sayim.py
```

Son komut eğitim çalıştırmadan aile sayılarını, 440 görevdeki toplam doğruları ve 65 eşleştirilmiş farkın güven aralıklarını yayımlanmış sayımlardan yeniden hesaplar. Model tahminlerini yeniden üretmek için eğitim gerekir.

| Amaç | Komut | Ne elde edilir? |
|---|---|---|
| Altyapı sınaması | `python -B tekrar.py --kisa --is 5 --cikti deneme` | Beş ağın her biri için 111 tohumu ve 200 adım. Ana sonuçlarla kıyaslamayın. |
| Ana deney | `python -B tekrar.py --is 3 --cikti tam` | 5 ağ × 3 başlangıç × 16.000 adım ve 440 görev |
| Aynı makinede kısa süre | `python -B sure30.py --cikti sure` | Beş eşzamanlı eğitim, her tohum için 30 CPU saniyesini geçmeyen son kesit |

Her komut için yeni bir çıktı klasörü seçin. `--is` aynı anda çalışacak süreç sayısını belirler. Az çekirdekli bilgisayarda ana deney için 1 seçilebilir. Her süreç tek hesap iş parçacığı kullanır. Python doğrulamalarını kapatan `-O` seçeneğini kullanmayın.

## Yayımlanan deney

| Ağ | Ana doğru / 69.120 | Ana doğruluk | A–D | E–F | G–H | 64/64 ana görev | Çalışma boyutu |
|---|---:|---:|---:|---:|---:|---:|---:|
| M11 | 5.700 | %8,25 | %9,58 | %5,58 | %8,67 | 0/1.080 | 77.297 B |
| İki bloklu küçük Transformer | 5.853 | %8,47 | %9,71 | %5,99 | %9,69 | 0/1.080 | 82.648 B |
| Claude J1 | 6.503 | %9,41 | %11,63 | %4,96 | %9,39 | 0/1.080 | 84.028 B |
| T12 · M11 hücresi, 12 tur | 7.136 | %10,32 | %12,68 | %5,62 | %8,67 | 0/1.080 | 77.298 B |
| **J12 · J1 belleği, 12 tur** | **10.761** | **%15,57** | **%20,76** | **%5,19** | **%9,76** | **0/1.080** | **84.029 B** |

A–D, 240 yeni kuralı tanıdık türlerde sınar. E–F, 120 kuralı eğitimde olmayan iki türde sınar. Bu 360 görevin her birinde 64 sorgu ve üç eğitim başlangıcı bulunur. G–H ölçümü ayrı 80 göreve aittir ve ana ortalamaya girmez. Her ailede en az %90 tam görev hedefi karşılanmadı. Üç başlangıç üç bağımsız sınav sayılmadı.

J12’nin 64 soruluk görev başına ortanca CPU süresi 11,23 ms, küçük Transformer’ın 2,61 ms oldu. Ölçüm donanıma ve eşzamanlı yüke bağlıdır. Bu karşılaştırma burada tanımlı küçük sayısal Transformer ile sınırlıdır. Genel dil başarısı ölçülmedi.

## Kendi sonuçlarınızı okuma

- `tam/olcum.csv` dosyasında `condition=final` ve `group=core` satırlarını seçin. Her ağ için üç satırın `correct` toplamını 69.120’ye bölün. `exact` toplamı aynı ağın tam görev sayısını verir.
- `tam/gorev.csv` dosyasındaki her satır bir görev, her model sütunu 192 tahmindeki doğru sayısıdır. `tam/fark.csv` eşleştirilmiş yüzde puan farklarını verir. Arşiv karşılıkları [sonuc](sonuc/) dizinindedir.
- `tam/donmus.json` ve `tam/tahmin/` yerelde oluşur. Veri bütünlüğü ve eğitim sırası sabitlenmiştir. BLAS, işlemci ve kayan nokta işlem sırasına göre yeniden eğitilen ağların sonuçları değişebilir. Özgün J1’in %9,41’i aynı kodun yerel eğitim tekrarında %9,45 oldu.
- Model ağırlıkları, ham işlem kayıtları ve cevap anahtarları pakete konmadı. Yayımlanan öğretmen kodu sınavı ve eğitim verisini yerelde üretir. Açılmış olan bu 440 görev, sonradan ayarlanan modeller için yeni bir kör sınav sayılmamalıdır.

Yayın kontrolünde iki veri dosyası da özgün baytlarla eşleşti. Beş ağın kısa eğitimi sıfırdan sınandı. Yayıma hazırlanan ölçüm kodu, yerelde korunan özgün ağırlıklarda beş ölçüm koşulundaki 2.112.000 ham tahmini aynen üretti. Bu kontrol tam eğitimin başka donanımda aynı son ağırlıklara ulaşacağını garanti etmez.
