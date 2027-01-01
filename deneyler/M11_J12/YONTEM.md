# Yöntem ve denetim

## Beş koşul

Her örnekte ilk sekiz satırda (s, x, y, z, 1) ve son satırda (s, x, y, 0, 0) bulunur. Üç giriş 5’e, z değeri 12’ye bölünür. Çıkış yeniden 12 ile çarpılır. Tek soru başarısı en yakın tam sayıya yuvarlanan çıktıyla ölçülür. Tam yarım değerlerde NumPy en yakın çift tam sayıyı seçer.

| Ad | Bellek ve hesap | Saklanan parametre |
|---|---|---:|
| M11 | Üç ortak ağırlıklı geçiş, 16 × 16 geçici bellek | 17.377 |
| TR | İki blok, 32 genişlik, iki dikkat başı, 64 ara birim | 17.377 |
| J1 | Claude’un yedek belleği, üç dış tur | 17.371 |
| T12 | K3.1 Pro’nun ek hesap fikri, M11’in aynı hücresi 12 kez | 17.377 |
| J12 | Aynı J1 belleği, 12 dış tur | 17.371 |

T12, K3.1 Pro’nun ayrı B mimarisini kullanmaz. J12 her okumada iki evre, her evrede tek yazma uygular. Toplam 12 okuma ve 24 yazma vardır. J=1 iken yazma momentumu kullanılmaz. Depolanan bir etkisiz katsayı da parametre sayısına dahildir. Claude’un 16 adımlık iç düzeltmesi alınmadı. Bellek yazma biçimi ve tekrar sayısı tasarım kararıdır. Adresler, mesajlar ve güçlendirme parametreleri eğitimle değişir. [Hazırlama kodu](tekrar.py) uzun sürümleri yalnız ilgili dış tur sayısını değiştirerek kurar.

## Üretim, eğitim, sınav

1. [Veri üreticisi](veri.py) −5 ile 5 arasındaki 1.331 girişte işlev eşitliğini denetler. A, B, C ve D eğitim havuzları sırasıyla 100, 220, 140 ve 20 işlev içerir. Önceki örneklem seçimleri tohumlardan yeniden yapılır. 2.929 önceki aday ve 1.454 yeni aday içinde seçilen 440 yeni görev arasında tekrarlanan işlev yoktur. Her görevde 72 farklı giriş vardır. Sekiz gözlem, 4.383 adayın her rakibinden en az üç sonuçta ayrılır. Bu şart örnek dağılımını sınırlar. Tekillik yalnız bu sonlu küme için geçerlidir.
2. Eğitim grubu her aileden 16 örnek içerir. Tohumlar 111, 222 ve 333. Ağırlıklar her koşulda yeniden başlatılır. Aynı tohumdaki her ağ 16.000 × 64 = 1.024.000 örneği aynı sırayla görür. Adam, 500 adım ısınma, 0,0015 tepe öğrenme hızı, kosinüs düşüşü ve gradyan norm sınırı 1 kullanılır. [Eğitim kodu](kod/fit.py) ve [240 kümülatif girdi özeti](akis.json) eğitim sırasını denetler. Her 200 adımda float32 girdi ve hedef dizilerinin o ana kadarki SHA-256 özeti alınır. Ağırlık özetiyle aynı şey değildir.
3. Veri üreticisi eğitimden önce ayrı klasörde çalışır. Eğitim süreçleri kendi klasörlerinde yalnız eğitim havuzunu okur. Tüm ağırlıklar ve eğitim akışları denetlendikten sonra [değerlendirici](tekrar.py) her ağ için temiz çalışma dizinine gerekli dosyaları kopyalar. [Öğrenci](ogrenci.py) yalnız sekiz gözlem ve sayısal soru girdilerini alır. Aile, kural, sınav satırı ve beklenen yanıtlar aktarılmaz. Sorgular bağımsızdır. Arama, sembolik çözücü, örneğe özel sayı tablosu, model oylaması ve sınavda eğitim kullanılmaz. Ayrı süreç ve kaynak incelemesi işletim sistemi düzeyinde güvenlik yalıtımı sağlamaz.
4. Aileler A ikinci dereceli terimler, B doğrusal toplam, C çarpım ve toplam, D mutlak değerli ifade, E iki mutlak değer, F iki ifadenin çarpımı, G mutlak değer içeren çarpım, H iç içe mutlak değer. A–F her biri 60, G–H her biri 40 görev. Ana puan 64/64 görev, sıkı ölçümde ayrıca bütün ham hatalar en çok 0,0001. Tek soru, MAE ve RMSE ikincil ölçülerdir.
5. Ters sırada gözlem satırları çevrilir. Kaydırmada yalnız sonuç sütunu bir konum döndürülür. Bozuk gözlemde sıfır tabanlı görev sıra numarasının 8’e bölümünden kalan satıra çift görevde +10, tek görevde −10 eklenir. J12 ana doğruluğu kaydırmada %3,03, bozuk gözlemde %8,63 oldu. Bu iki ölçüm eğitim veya seçim için kullanılmadı.

## Belirsizlik ve sınırlar

[İstatistik kodu](sayim.py) her ailenin görevlerini aynı sayıda ve yerine koyarak 20.000 kez çeker. Tohum 270101531. Üç başlangıç ve tüm sorgular aynı görev içinde kalır. Aynı çekiliş her ağda kullanılır. Alt ve üst sınırlar %2,5 ve %97,5 yüzdelikleridir. Karşılaştırmalar keşif amaçlıdır, çoklu kıyas düzeltmesi yoktur.

Ana sınavda (J12 − J1) − (T12 − M11) etkileşimi +4,08 puan, %95 aralığı +3,36 ile +4,83. E–F’de +0,19 puan, aralık −0,42 ile +0,80. Yeni türlerde her iki tekil sürüme karşı en az 5 puan tam görev kazancı ve sıfırın üzerinde alt sınır hedeflenmişti. Tüm tam görev sayıları sıfır olduğundan bu hedef karşılanmadı.

[Kesit ölçümü](sonuc/kisa_sure.csv) beş ayrı eğitim sürecini aynı makinede birlikte başlatır. Her tohumda 30 CPU saniyesi içinde kalan son 200 adımlık kaydı alır. J12 ortalama 25,8 saniyede 800 adım ve %9,58 ana doğruluk elde etti. T12 %8,65, M11 %7,61, J1 %7,49, TR %7,12 aldı. Ana koşuların farklı ortamlarda kaydedilmiş `at30` satırları ayrı ölçümlerdir. Eşit adım eşit işlem maliyeti sağlamaz.

[Boyutlar](sonuc/sure.csv) tek çalışma modelinin sıkıştırılmamış Python kaynağı ve bir ağırlık dosyasını kapsar. Sınır 1.000.000 bayt. Python, NumPy, geçici bellek, denetim kodu ve eğitim verisi hariçtir. Çıkarımda bir ısınmanın ardından 64 sorunun işlemci süresi ölçülür. Zamanlar bağımsız bir donanım kıyaslaması olarak değerlendirilmemelidir.
