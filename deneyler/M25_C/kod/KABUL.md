# AVUL · M25-C · Mustafa Akbaş · 2 Ocak 2027
## Kabul şartnamesi v1 · eğitimden önce

Bu bir CPU araştırma deneyi. Beş soru ele alınıyor. Bir ipucu kayıtlı olayın tamamını getiriyor mu? Birden fazla olasılık korunuyor mu? Hangi kaynağa güvenileceği geçmiş doğrulamalardan öğreniliyor mu? Aynı sahnede amaç değişince aranan bilgi değişiyor mu? Gerekli bilgi mevcutsa ek işlemden vazgeçiliyor mu?

### Kapsam ve sınır

Bağlarca 9'un M24-C'deki sıralı yazma ve açma kodu korunur. Özel deney hafızasında 8 olay ve daha önce yaşanmış 4 ilk gözlem / doğrulama çifti, toplam 16 satır bulunur. Bir satır 5 × 28 int8. Bir olay üç ipucu ve iki sonuç içerir. Geçmiş doğrulamalar mevcut sorgudan ayrıdır. Kayıt türü ve sırası dış arayüzün parçasıdır. Her doğrulama çifti geçmişte önce algılanan ve sonra kontrol edilmiş işaretleri içerir. Kimin güvenilir olduğu etiket olarak verilmez. Olayların hepsi birlikte açılır. Bağlarca benzerliğe göre eleme veya ret yapamaz. Bu sürümde arama maliyeti ve çalışma belleği olay sayısıyla büyür. Tam Bağlarca 9 kapasitesi, gerçek duyu verisi, açık uçlu amaç icadı veya eski tüm testlerin korunması iddia edilmez. M25 yeni bir ortak sinir ağıdır. Eski M24-C yalnız dış kıyas.

Girişler bu geçmiş, üç görünür işaret, iki sonuç için ikişer aday, iki hedefin önemi ve okuma bedelidir. Aday simgeleri her dünyada yeniden çizilir. Sabit kodlayıcı maske, iç çarpım, fark, ortalama, yayılım, benzerlik ve kovaryans hesaplayabilir. Ortak öğrenilmiş puanlardan olay dağılımı, iki sonuç ve üç kanalı okuma ya da durma değerleri çıkar. Ağ kendi olay puanlarıyla geçmişten 5×28 bütünü seçer. Birinci cevap, aranan kanal ve ek ölçüm kararı sinir ağına aittir. En yüksek öğrenilmiş puan seçilir, eşitlikte ilk indis. Bedel kararın öncesinde girdidir. Durma ilk hesabı yapar, ikinci okumayı ve ikinci ileri geçişi atlar. Devam ederse ortam yalnız istediği bir kanalı doğru olarak verir. Aynı ağ tekrar yanıtlar. Sonradan oy, özel vaka kodu, elle eşik, kayıt arama tablosu, görev kimliği, doğru cevap, gizli değişim, görünmeyen ipucu ve sınavda güncelleme yasak. Eğitimde gerçekleşen olay, sonuçlar ve farklı ölçümlerin getirileri öğrenme hedefi olabilir. Öğrenilmiş kararın yerine elle kanal seçme yasak.

### Kilit sırası

Önce bu metin, ardından eğitim kodu, sonra ağırlıklar, ardından yeni sınav ve puanlama kodu, en son sınav ve tanılar. Yerel SHA-256 kayıtları dış zaman damgası sağlamaz. Yeni testler ekip içidir. 30 farklı uzman ajan aşamalı görev alır. Kırmızı takım süreci ve sonuca geçişi denetler. Eğitim 100 ardışık otomatik tur, tur başına 20 grup, grup başına 64 sahne. Her başlangıç aynı 128.000 sahneyi görür. 111, 222, 333 ayrı eğitimlerdir. Tek teslim 111. Erken durma, sonuçtan sürüm seçimi, test sonrası değişiklik yok. Kaynak veya doğrulama hatası halinde açık rapor. 1, 20, 40, 60, 80, 99 ve 100. tur durumları saklanır. Kilit kırılırsa kabul yok.

### Dünyalar

Yeni sınav kökü 25012702. Her ana düzen 512 dünyadan oluşur. Doğal girdi yok. Beş kanal yapay vektördür. Eğitim, yeni sınav ve eski kıyas simgeleri ayrıdır. Yeni tekil U sınavında 8 olayın tüm ipuçları ayrı, yalnız bir ipucunun 14 dolu değeri görülür. Her dünyada üç kaynak sırayla. Çoklu G sınavında bir ipucunu 2 veya 4 kayıt paylaşır. Başka işaret görünmez. En yüksek m olayın kümesi ve diğerlerine sızan olasılık ölçülür. m yalnız sayımda bilinir. Bağımsız ikinci doğru ipucu eklenir. Güven T sınavında benzer iki olay aynı üçüncü işareti paylaşır. Birinci ayırt edici işaret ilk olayı, ikinci işaret eşini gösterir. Aynı geçmiş olaylar ve aynı görünür sorgu korunur. Hangi kaynağın geçmişte tutarlı olduğu ters çevrilir. İlk bakışta doğru olay da değişmelidir. Ayrıca son doğrulamanın geçmiş çoğunluğuna ters düştüğü T3 uygulanır. Kanal rolleri dünyalara göre değişir. Eşini ayırt etme tanısı için güven geçmişi sabitlenir. Bu koşulda eşlerin ikisi birlikte çözülemez.

D ve E, M24-C'nin eski 512 dünyasında aynı 8 tek yenilik kararı ve iki önemli kanalın birlikte kapalı olduğu 4 karardır. Dört çiftte yalnız amaç değişir. Eşit güven geçmişi her iki hedef için aynıdır. M24'e ilk 8 olay, aynı ölçümler ve kendi amaç kodlaması verilir. M25'e eski görevde ek ayırt edici bilgi verilmez. Bu geriye dönük bir kıyastır. Hedef dışı tek yenilik, tümü temiz tekrar ve yüksek bedel de sınanır. Normal bedel 0,08. Net = 100 × (istenen sonuç doğruluğu − bedel × ölçüm oranı). Rastgele kontrol ağ ölçtüğünde üç kanalın eşit olasılıklı beklentisi, diğer sahnelerde ilk cevaptır. %95 aralık 10.000 eşli dünya örneklemesi, kök 25012703. Aynı dünyadaki kararlar ayrılmaz. Puan farkı yüzde puandır. Eğitim başlangıçlarının belirsizliği bu aralığa dahil olmaz.

### On iki zorunlu madde

Her başlangıçta tüm koşullar sağlanmalı. Alt sınırın pozitif olması gereken yerler hariç eşitlik geçer. Tek bir eksik, ihlal veya başarısızlık VETO. Ek tanı kararı değiştiremez.

1. Açılmış motor kaynakları, tek ağırlık dosyası ve tam kalıcı Bağlarca durumu birlikte en çok 1.000.000 bayt. Python, NumPy, deney ve RAM bu tanımın dışında. Tekli geçici tahsis ve süre ayrı raporlanır.
2. Tek merkezi ağ ve sızıntısız arayüz. Seçilmeyen gizli veride değişiklik tekli çağrının kararını ve yanıtını değiştirmemeli. Eğitim ve test arasında aynı 28 baytlık temel olay/aday simgesi bulunmamalı. Eylemden önce ölçüm yok. Yetkisiz kural veya ikinci hakem yok.
3. U tekil ipucu. Her yönde en az %95 tam olay (140 bayt). Tüm yönler aynı dünyada birlikte en az %90.
4. G çoklu. Her m için dünyaların en az %90'ında ilk m tam küme, doğru toplam kütle ≥0,90 ve her doğru kayıt kütlesi ≥0,60/m birlikte. Bağımsız ikinci işaretle tekil doğru ≥%95.
5. T güven. Her iki geçmişte ilk olay birlikte ≥%90, geçmişi tek tipe sabitlemeye göre çift farkı ≥60 puan. T3 son ters doğrulamada iki geçmiş birlikte ≥%75.
6. D eski sekiz karar birlikte ≥%80 dünya, gereken doğru kanal ≥%90, gereksiz ölçüm ≤%10. Yeniden çalıştırılmış M24-C'ye göre gereksiz bakışta ≥50 puan azalma, alt uç pozitif.
7. E aynı iki yeni ipucu, iki amaç ve iki geçmiş. Dört doğru kanal birlikte ≥%85 dünya. Hedefi sabitlemeye göre ortalama doğru kanalda ≥30 puan fark. Yalnız hedef değişimi ilk cevap olasılıklarını 0,00001'den fazla oynatmamalı.
8. Yeterlilik. D üzerinde 1,20 bedelle ≥%95 durma. Hedef dışı yenilikte ve temiz tekrarda ayrı ayrı ≥%90 durma. Tekli durma çağrısı ek ölçüm ve ikinci ağ geçişi yapmamalı.
9. D net puanı hem ölçümsüz hem eşit harcamalı rastgeleye göre ≥10 puan yüksek ve iki alt uç pozitif. Son hedef doğruluğu ≥%95.
10. Yeni N dünyalarında tek bir ipucunun iki sonucu da değişebilen üç işaretten birinin silinmesi veya yenisiyle değişimi, ikili tam küp geçmişi. Hedef kanalı rastgele, durumların yarısında eksik kanal hedef. Gerekli bakış ≥%90, gereksiz bakış ≤%10, son doğruluk ≥%95. Eğitimden farklı biçimde bir bölümde eksik ipucunun yalnız 7 dolu değeri görünür, o ek bölüm tanıdır.
11. Kanal, aday, sonuç ve kayıt sırası değişimlerinde geri eşlenen D eylemi değişimi ≤%1, olasılık ve değerlerde en büyük sapma ≤0,0001. D tekli ve toplu eylem ile son istenen aday farkı sıfır. Aynı görünür veriye karşı iki farklı gizli doğru eşinde ilk karar birebir aynı.
12. Tüm resmî geçmişlerde Bağlarca yaz, sakla, aç, sıra ve bayt kontrolü. Bozuk kayıt reddi. 100 geçerli tur bağlantısı, aynı yazılım ve işlemcide sıfırdan ve 99. turdan sonuca birebir dönüş. Ham sonuçlardan ayrı denetim.
