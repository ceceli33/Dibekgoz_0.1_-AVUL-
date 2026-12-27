# AVUL S03 REV2 çalıştırma kılavuzu

Bu dizin, Türkçe sözlük pilotunun modelini, eğitim döngüsünü, sınav üreticisini, değerlendirme kodunu ve testlerini içerir. Komutları bu dizinde çalıştırın. S04 ayrı bir araştırmadır.

## Eğitim gerektirmeyen denetim

Python 3.11 veya üstü, NumPy ve SciPy ile aşağıdaki denetim ağın sayısal türevlerini, soru üretimini, ayrı sınav sürecini ve kesintiye karşı kayıt davranışını sınar. Geçici dizinler kullanır.

```bash
python3 -m pip install 'numpy>=1.26' 'scipy>=1.11'
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B -m unittest -v testler.test_turev testler.test_yol_rev testler.test_kayit_rev \
  testler.test_s03.Harita testler.test_s03.Model testler.test_s03.Puan testler.test_s03.TemizSinav
```

## İsteğe bağlı yapay veri provası

Tüm testler için PyTorch da gerekir. Aşağıdaki prova, küçük bir yapay sözlükle birkaç eğitim adımı çalıştırır. Kayıt ve devamı yerel dizinlerde sınar. Bu çalışmadan dil başarısı çıkarılamaz. CPU provası için CPU ortamı seçin.

```bash
python3 -m pip install -r gereksinimler.txt
python3 -B -m unittest discover -s testler -v
mkdir prova
python3 -B araclar/sentetik_sozluk.py prova/sentetik_tr.gz
python3 -B araclar/prova_torch_rev2.py "$PWD/prova" --kisa
```

## Özgün pilotu yeniden kurma

```bash
python3 -B araclar/defter_kur.py cikis
```

Bu komut eğitim başlatmadan bir kaynak ZIP’i ve boş çıktılı Colab defteri üretir. Oluşan `cikis/Avul_S03_T4_REV2.ipynb` dosyasını Colab’da açın. S03’ü yeniden eğitmek istiyorsanız GPU seçip BAŞLAT hücresini çalıştırın. H veya boş yanıt yerel arşivi seçer. E seçeneği yalnızca kendi Drive alanınızda kayıt ve devam içindir. Depoya yerel çalışma dizinlerini, eğitilmiş ağırlıkları veya sonuç ZIP’lerini yüklemeyin.

- Pilotun özgün ortamı Tesla T4, Python 3.13.18, PyTorch 2.14.1+cu130, NumPy 2.4.6 ve SciPy 1.16.3 idi. Çalışma süresi ve kayan nokta sonuçları ortama göre değişebilir.
- [Kaynak ve atıflar](KAYNAK.txt) Kaikki Türkçe Vikisözlük dökümüne aittir. Ham veri pakete dahil edilmez. Döküm güncellenirse varsayılan çalıştırıcı [veri özeti](avul_s03/veri.py) eşleşmediği için durur. Aynı döküm olmadan özgün veri bölmesini yeniden üretmek mümkün olmayabilir.
- [Karar planı](karar.json) 4.096 aday, sekiz tur ve 18 kol içerir. Ana panel 11 kol ve dörder başlangıçtan oluşur. Süreye bağlı ikincil panelle en çok 69 eğitim yapılır. 170 dakikalık bütçe ikincil eğitimlerin başlayıp başlayamayacağını belirler. Tüm işlem daha uzun sürebilir.
- [Eğitim](avul_s03/egitim.py) başlık ve gizlenmiş sözcük tahminini birlikte kullanır. [Sınav](avul_s03/sinav.py) öğrenciye yalnız sayısal girdileri verir. [Puanlama](avul_s03/puan.py) cevapları ayrı okur. Her üç dünyanın da ilk yanıtla çözülmesi gerekir. Bilinmeyen girdi ya da aday havuzu dışında cevap varsa madde yanlış sayılır.
- İki bağlantıda 256 grubun 76’sı tam kapsamlıdır. Dört bağlantıda 288 sorunun tamamında bilinmeyen birim bulunur. Bu son bölümden mantık yeteneği hakkında sonuç çıkarılamaz.
- Koşu sonunda `TAMAM.json` ve `sonuc/rapor.md` dosyalarını kontrol edin. `KISMI.json` eksik iş olduğunu gösterir. Yayımlanan kaynaklar model ağırlığı veya özel koşu kaydı içermez.
