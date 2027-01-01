# AVUL M16-C • Kabul ve veto şartnamesi

1 Ocak 2027 • Sürüm 1 • Yeni eğitim, sınav örneklemesi ve hız ölçümü öncesi

## Soru ve tek aday

G4'ün dört gruplu belleğinin doğruluğu, M14-C'nin 64 bağımsız sorudaki hızında elde edilebiliyor mu? Öncelik doğrusal B ailesidir. Tek aday M16-C. 12 tur boyunca aynı hücre ve aynı ağırlıklar kullanılır. Birinci ve yedinci turda o andaki iç durumdan dört ayrı bağlantı haritası üretilir. Aradaki turlarda haritalar saklanır. Her turda iletiler yenilenir. Harita üretiminde G4'ün ilk okumasındaki gibi koordinat izdüşümü, geçici bellek, gruba bağlı öğrenilmiş enerji ölçekleri ve ikinci okuma kullanılır. Her yenilemede geçici adres hesabı ilk koordinat izdüşümünden başlar. Yenileme aralığı sabit bir mimari seçimdir. Ağın hangi turda çalışacağına karar verdiği iddia edilmeyecek. İçerik, adres, ileti ve yanıt sinir ağına aittir.

Aynı başlangıçtan iki kontrol ayrı eğitilir. İlk tur haritasını 12 tur koruyan once16 ve her tur yenileyen always16. Karşılaştırmada özgün G4, M14-C, M15-C ve iki bloklu küçük Transformer da yer alır. Kazanan kontrol sonradan aday olamaz. Tüm eşikler önceden konmuş araştırma kararlarıdır. Tek madde aksarsa VETO. 2–7 birlikte geçerse hız ve doğruluk alt hedefi ayrıca kaydedilir. Bu durum tek başına motorun kabulü için yeterli değildir.

## Ortak düzen

- Açılmış çıkarım dosyaları, model kodu ve tek ağırlık takımı en çok 1.000.000 bayt. Python ve NumPy hariç. En çok 17.377 eğitilebilir sayı. Bellek tahsisi ayrıca tek, sekizli ve 64'lü gruplarda bildirilecek. Paylaşımlı yanıt önbelleği yok.
- Her soru birbirinden bağımsız sekiz (s,x,y,z) satırı ve bir etiketsiz (s,x,y) alır. Ölçekler 5 ve 12. Son yanıt yalnız son turda ters ölçek ve yarımda çifte tek yuvarlama. Aile, konum, kural, doğru yanıt, tohum, görev kimliği, önceki soru, harici model, arama, hazır katsayı çözücü, oylama, elle karar eşiği, sınavda öğrenme veya sonradan düzeltme yasaktır. Eğitimden sonra model seçme ve özel B yolu yoktur. Denetçiler yalnız ölçer.
- Ortak 384 eğitim işlevi, 111/222/333, 64 örneklik paketler, aynı Adam, 4.000 adım. Her örnekte 1/4 olasılıkla bir gözleme tamsayı ±3…15 eklenir. B örneklerinin payı değiştirilmez. M15'in dört karşılaştırıcısının 12 sabit adım ağırlığı, kod ve her 200 adımlık eğitim akışları eşleşirse aynen kullanılır. Yeni üç sürüm sıfırdan eğitilir. Ayrıca yedi koşul üç tohumda sıfırdan 30'ar CPU saniyesi eğitilir. Her tohumda dönüşümlü birer saniye, son adım dahil. Sabit adım ve süre sonuçları birbirine karıştırılmaz.
- Yerel sınav ancak 42 takım dondurulduktan sonra 16017239 tohumuyla örneklenir. A B C D U O için 36'şar işlev. Sabit terimlerin büyüklüğü sırasıyla 6, 4, 9, 7, 6 ve 7 veya 8. B'nin üç katsayısı sıfırdan farklı ve en büyük mutlak katsayı 3. Her ailede eski 7.486 işlevle ve 888 eski soru kaydının 64 cevabıyla tam çakışmalar elenir. Her işlev için iki ayrık sekizli ve 64 ortak farklı sorgu kullanılır. O çiftleri ortak sorgu ve destek konumları alır. Bankadaki diğer her işlev, temiz sekizlinin en az üç yanıtında farklı olmalıdır. Temiz, tek ±10 ve aynı satıra aynı aileden en yakın farklı değer eklenen çeldirici birlikte ölçülür.
- Her fark M16-C eksi belirtilen karşılaştırıcı, üç tohum birlikte, birim yüzde puan. Her aile içinde 20.000 eşli yeniden örnekleme. Aynı işlevin iki görünümü, tüm sorguları ve üç tohumu bir arada. O'da iki işlev tek blok. %95 yüzdelik aralıklar bu eğitim tohumlarına koşulludur. Genel motor eşiği önceki gibi korunur. M15'in açılmış B sorularında geriye dönük sayım ek tanıdır.
- Hızda tek iş parçacığı ve tek çekirdek, her koşulda 12 ısınma, aynı 64 bağımsız sorguda 120 dönüşümlü CPU ölçümü. Aynı girdi, aynı NumPy ortamı, 3 tohum eşit. Ham ağın tamamı, adres kurma dahil. Önceden hazırlanmış gizli durum yok. Tekli ve sekizli tanılarda 36 tekrar. Ek bir denetimde farklı görevlerden karışık 64 soru kullanılacak. Hükmü ilk ölçüm belirler.
 
## On iki zorunlu madde

1. Bütünlük, tek motor, boyut ve hilesizlik. Sonlu ağırlık ve yanıt, her parametre tensöründe ölçekli yön türevi farkı 0,00001 altında, boş klasörde çalışma, toplu ve tekli işlem, gözlem ve soru sırası ile tekrar çağrıda ham fark 0,003 altında. Doğrulanan hile doğrudan veto.
2. B temiz doğruluk G4'ü en az yakalar. G4'e farkın %95 alt sınırı −1 puandan yüksek olur. Üç tohumun hiçbirinde G4'ten 2 puandan fazla geriye düşmez.
3. B temizde M15-C'nin en az 5 puan üzerinde ve farkın %95 alt sınırı pozitiftir. G4 M15-C'yi geçtiyse kayıp telafi oranı ayrıca bildirilir.
4. B'de ±10 ve çeldiricide ayrı ayrı G4 doğruluğu yakalanır. İki farkın %95 alt sınırları −1 puandan yüksektir.
5. Altı aile toplamında temiz, ±10 ve çeldirici doğruluk G4'ü ayrı ayrı yakalar. Her üç farkın %95 alt sınırı −0,5 puandan yüksektir.
6. B dışındaki beş ailenin hiçbirinde temiz doğruluk G4'ten 1 puandan fazla düşük olamaz. U ve O aktarımı ayrıca raporlanır.
7. 64 sorgulu medyan ve p95 birlikte M14-C'yi aşmaz. G4 ve küçük Transformer ile hız farkı ayrıca gösterilir.
8. 30 CPU saniyesinde temiz ve ±10 doğruluk G4, M14-C ve küçük Transformer'ın her birini yakalar. B temizde de bu üçü yakalanır.
9. Yenilemenin katkısı. Temizde tek kurulumlu kontrol aşılır ve %95 alt sınır pozitiftir. Her tur yenilemeye göre temizde en fazla 0,5 puan düşüş ve medyanda daha kısa süre gerekir.
10. B'de iki temiz sekizlide aynı soruyu birlikte doğru çözme G4'ü yakalar. Aynı yanlış ayrıca sayılır.
11. B'de tek hatayla kaybedilen temiz doğru yüzdesi G4'ü aşmaz. İkisinin birlikte temiz doğru verdiği sorularda koruma da G4'ü yakalar. Tanımsız oran veto sayılır.
12. Ana hedef. Her ailede ve her tohumda temiz görevlerin en az %90'ında 64/64. Ayrıca bütün ham hataları 0,0001 içinde olan görev sayılır.

## Denetim

100 hesaplama oturumu önceki kaydın SHA-256 özetiyle otomatik ilerler. Teknik sorun kaydedilip son sağlam noktadan sürdürülür. Bilimsel başarısızlık ölçümleri durdurmaz. 30 farklı uzman dönüşümlü çalışır. İki geçmiş ve iki akademik tarama aşamalar arasında tekrarlanır. Kırmızı takım veri, yöntem, bütçe, ölçüm ve kararı kontrol eder. Ölçüm kodu sınavdan önce ayrıca mühürlenir. Dış araştırmaların yeni teslimleri ve sonraki gizli sınav kullanılmaz. Önceki dosyalar korunur.
