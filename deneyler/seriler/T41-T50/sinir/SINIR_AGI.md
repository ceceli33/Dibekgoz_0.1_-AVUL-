# AVUL’da hangi bölüm gerçekten sinir ağı?

**Evet, T28’in kararına katılan küçük bir sinir ağı var.** Üzerine bellek ve elle yazılmış seçim kuralları eklenmiş. Onların her birini yeni bir sinir ağı sayamayız. Karar şu üç ayrı soruya dayanıyor.

1. Ağırlıklı girdilerden doğrusal olmayan ara nöronlar üzerinden çıktı üretiliyor mu?
2. Sonuçtaki hata hem ara katmanın gelen bağlantılarını hem sonraki katmanın bağlantılarını değiştirebiliyor mu?
3. Bu bağlantıları etkisizleştirdiğimizde gerçekten bir şey değişiyor mu?

Bunlar bu araştırmadaki işlemsel kontrollerdir. Sinir ağlarını tanımlamanın tek yolu geri yayılım değildir. Bir ağ eğitimden sonra dondurulsa da tahminde kullanılabilir.

## T28’in içi

- `plastic.py` içindeki `Plastic.predict` 12 girişten iki tanh nöronuna ve bir sigmoid çıkışa gidiyor. `Plastic.update` hem giriş hem çıkış ağırlıklarını hatayla güncelliyor. Sekiz T28 kaydının hepsinde bu alt ağ 7.168 güncelleme görmüş. Bu 12→2→1 boyutu yalnızca ilgili alt ağa ait. `t02.py` ayrıca önceki sinyale tanh nöronlarıyla düzeltme ekliyor.
- T28 görevinde bu eski ağın ağırlıkları sabit. Seçilen kaynaktan geri bildirim alındığında önceki deneyimin kısa kayıtları ve etkin bağlantı seçimi değişebilir. `t28.py` içindeki `fit_scalar` olası altı ikili özelliğin katsayılarını öğreniyor. `choose_proposal` ve `update28` elle konmuş sınırlar içinde yeni bir bağlantıyı değerlendiriyor. Dört sayısı saklama sınırı, altı sayısı denenebilecek çift sayısı.
- `t37.py` içindeki `proposal`, `dormancy`, `revive` ve `previsible` yeni aday oluşturma, uyutma, yeniden seçme ve tahmin yollarını yönetiyor. Arşive kaldırılan bağlantı kimlik, katsayı ve yol bilgisiyle korunuyor. Kullanım dışı bir kaydın yeniden okunmaya aday olarak puanlanması da işlem maliyeti doğuruyor.
- QHM 110'un `bridge.c` kodu `engine.h` içindeki beş girişli eşik nöronuyla oylama yapıyor. `Cell.old`, `repair` ve `install` işlevli yedek kayıt sistemi bu köprüde çalıştırılmıyor. Ayrı QHM 100 beceri deneyinde `skills100.c` işaretli ilişkileri sınırlı adres alanında saklıyor. Kaydın geri gelmesi ile yeni bir sinirsel temsil öğrenilmesi ayrı ayrı ölçülmeli.

**Nedensel kontrol.** T28’in karma ortamda gördüğü her kararın öncesinde, yalnız tek karar için Plastic ağının iki çıkış ağırlığını sıfırladım. Aynı iki seçenek ve aynı rastgele sayılar kullanıldı. Ardından ağırlıklar ve keşif durumu geri yüklendi. Sadece özgün seçimden öğrenildi. 32.768 aday puanından 32.729’u 10⁻¹⁰ eşiğinin üzerinde değişti. Seçilen eylem 16.384 adımın 1.147’sinde (%7,00) değişti. Keşif kararı 154 adımda farklıydı. Özgün sekiz karar dizisi ve son durum bütünüyle korundu. Bu %7 değeri başarı kazancı ölçmüyor.

## Eklediğim öğrenilebilir ağ

`denetle.py` içindeki `Net` doğrudan AVUL’un ürettiği dört işareti alıyor. QHM oylarını, hazır çift çarpımlarını, doğru kural adını veya gizli ortam zamanını almıyor. Dört gizli nöronun çıktıları, bağlantı gücü öğrenilebilen bir çıkış nöronuna gidiyor. T28’in puanı ayrıca sabit bir doğrudan yoldan katkı sağlıyor.

- Ara katmanda h = tanh(W × [x,1]), son katmanda p = sigmoid(0,5 × logit(p28) + v·h + b).
- Seçilen sonuç y geldiğinde g = p − y. Çıkış bağlantılarının türevi g × h. Bir ara nörona gelen bağlantıların türevi g × vᵢ × (1 − hᵢ²) × [x,1]. İki türev de önceki ağırlıklarla hesaplanıyor. Öğrenme adımı 0,06.
- Toplam 25 serbest katsayı var. Ara katmana 20, çıktı katmanına 5. Doğrudan yol katsayısı 0,5 sabit. Bu ağ çevrim içi öğreniyor. Nöron sayısı sabit. T37’nin uyuması ile QHM yedeğini birleştiren deney bu denetimden ayrıca yürütülüyor.

## Sonuçlar

Sekiz T28 öğrencisi, her görev ve yöntem için aynı başlangıçtan kopyalandı. Her kopya kendi seçiminin sonucunu gördü. İlk iki görev 2.048, diğerleri 1.024 seçim sürdü. Altı yöntemde 294.912 ana karar ölçüldü.

| Yöntem | Karma | Zayıf yeni ipucu | Önceki görev |
|---|---:|---:|---:|
| T28 | %57,36 | %54,05 | %60,45 |
| Ek ağ donuk | %57,36 | %54,08 | %60,22 |
| Yalnız çıkış katmanı öğreniyor | %60,06 | %56,80 | %60,16 |
| İki katman öğreniyor | **%61,07** | **%57,86** | %60,08 |
| Ek ağ rastgele geri bildirim alıyor | %56,19 | %51,76 | %59,68 |
| Altı çift çarpımı kullanan lojistik model | %61,49 | %58,81 | %60,56 |

Karma görevde tam öğrenen ek ağ T28’i 8/8, yalnız çıkışın öğrendiği kolu 7/8 başlangıçta geçti. Donuk ek ağ ve T28’in aynı ortalamayı alması, aynı kararlara işaret etmiyor. İki kolda farklı seçim oranı %22,62. Gerçek bir üstünlük için daha basit rakip de önem taşıyor. Ağ, 11 katsayılı lojistik rakibin karma görevde ortalama 0,42 ve zayıf yeni ilişkide 0,95 puan gerisinde kaldı. Bu sınama işlem ve bellek bütçelerini eşitlemedi. Gürültülü ortamda her kaynak bağımsız %80 şansa sahipti. Oradaki küçük başarı farklarından bir yöntem lehine sonuç çıkarılmamalı.

## Hata arama ve sınırlar

- 8 öğrenci × 3 an × 25 parametrede sayısal türevi gerçek seçilen girdilerle karşılaştırdım. En büyük mutlak fark 1,40 × 10⁻¹¹ altında. Bir adım sonrasındaki ağırlık da analitik güncellemeyle eşleşti.
- Tam ağın ara katmanında ve çıkışında ağırlıklar gerçekten değişti. Donuk ağda iki değişim de sıfır. Yalnız çıkış eğitildiğinde ara katmandaki değişim sıfır.
- Kararı değiştirmeden aynı seçilen girdide ara nöronların çıkışlarını bir sıra kaydırmak ortalama karesel tahmin hatasını karma görevde 0,2032’den 0,2335’e çıkardı. Bu gölge tahmin, karar yolunu veya öğrenmeyi etkilemedi.
- Seçilmeyen sonuçlar ters çevrildiğinde tam ağın karma görevde bütün kararları, son T28 durumu ve ek ağırlıkları sekiz başlangıçta da birebir kaldı. T28, T37 ve T39 kabul dosyaları başta ve sonda aynıydı.
- Tablodaki sonuçlar keşif niteliğinde. Bağımsız dış doğrulama, kalıcı beceri birleştirme veya ağın kendiliğinden büyümesi bu testle kanıtlanmıyor. Kaydedilen CPU süreleri türev denetimi ve ölçüm ek işlemlerini de içerebildiğinden bütçe yarışında kullanılmamalı.

## Yeniden çalıştırma

Python, NumPy, SciPy, Linux ve AVUL 5A'nın T40'a kadar doğrulanmış kaynak ve durum dosyaları gerekir. İlk argüman `t40.py` ile `T28/accepted8701.json.gz` içeren dizindir. Yeni çıktı dosyalarına yönlendirin.

```sh
python -B denetle.py "$AVUL_5A" 3 > tekrar_sonuc.json
python -B etki.py "$AVUL_5A" > tekrar_etki.json
```

Görev sırası mix, weakadditive, prior, biased. Başlangıç tohumları 77000101 + 100 × görev sırası + öğrenci sırası. Ağ başlangıcı 774401 + öğrenci sırası. İki sıra da sıfırdan başlar. 8701–8708 kayıtları kullanılır. Ölçüm ayrıntıları `sonuc.json` ve `etki.json` içindedir.

## Birleşimin kendi küçük ağı

Ana deneydeki `hybrid.py` dosyasının yedekten çağırma sonrasında oluşturduğu alt ağı ayrıca sınadım. Bu ağ, yukarıdaki bağımsız 25 katsayılı denetim ağından farklıdır. Geçmişten geri getirilen bağlantının ağırlığı korunuyor. Çocuk, ondan başlatılan bir giriş katsayısını ve beş çıkış katsayısını kendi gördüğü sonuçlara göre değiştiriyor.

| S07 üzerinde bağımsız denetim | Sonuç |
|---|---:|
| Kaydedilen su oranı ve güncelleme sayısı birebir aynı | 8/8 |
| Giriş katsayısının değiştiği güncelleme | 24.968 / 24.976 |
| Çıkış katsayılarının değiştiği güncelleme | 24.976 / 24.976 |
| 144 sayısal türevden beklenen ve gerçekleşen ağırlık arasındaki en büyük mutlak fark | 5,39 × 10⁻¹³ |
| 49.952 tahminde aşağıdaki sadeleştirme ile en büyük mutlak fark | 2,22 × 10⁻¹⁶ |

**Neden basit rakip hâlâ önemli?** Ara işlem tek bir işaret alıyor. İşaret u yalnızca −1 veya +1 olunca tanh(a × u) = u × tanh(a) olur. Her çıkış katsayısını tanh(a) ile çarptığımızda, ara nöronun o andaki bütün tahminlerini yalın bir çarpımla üretebiliyoruz. Bunu tüm etkin tahminlerde denedim. Katsayıların zamanla hangi kuralla değiştiği yine farklı olabilir. Daha güçlü bir nöronlar arası etkileşimi sınamak için ara nöronun en az iki bağımsız girişten gelen ağırlıklı toplamı işlemesi ve doğrusal olmayan bileşenin katkısının yeniden ölçülmesi uygun olur.

**Ölçüm uyarısı.** İnceleme sırasında çalışan ilk değerlendirme betiği doğum kaydının dördüncü alanındaki kanıt puanını uyutma kaydındaki yol ile karşılaştırıyordu. T37 doğum kaydında yol altıncı alandadır. Bu yüzden ilk betiğin `full` ve `latency` alanları doğrudan kullanılamaz. Su ve öğrenme hesapları bu eşleştirmeden önce yapılır. Yayımlanan S01–S10 ölçümlerinde bu hesap düzeltildi.

```sh
python -B birlesim.py "$DENEY" "$AVUL_5A" > tekrar_birlesim.json
```

İlk dizin `hybrid.py` dosyasını içerir. Komut denetlenen sürümün özetini ve ölçümleri yerel bir dosyaya yazar. Başlangıç tohumları 95170001–95170008, görev returnworld, her akış 8.192 seçimdir. S07’deki bütün güncellemeler sayıldı. Bazıları görev henüz geri gelmeden hatalı uyanmış olabilir. Güncelleme sayısı doğru hatırlama ölçüsü sayılmaz.
