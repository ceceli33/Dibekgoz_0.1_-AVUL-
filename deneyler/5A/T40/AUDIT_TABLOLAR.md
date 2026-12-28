# T40 · Bağımsız denetim tabloları

Sekiz kök eşit ağırlıklı. Ödüller yüzde, farklar yüzde puan. Her model kendi uyutmasız sürümüyle eşlendi. Uzun tek ve ikili akışlar ön kayıt ölçütünü ayrı sınar. Kısa koşul yalnız tanı amaçlıdır. Kayıt devamı uzun akışta doğrulandı.

## R ilişkisi kaybolup geri geldiğinde

|Koşul|Kol|Sessiz /8|Tam /8|Kalıcı gecikme|Dönüş %|Uyutmasız %|Fark|Üstün|Geride|Ölçüt|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|7|7|170,0|59,09|60,02|-0,929|0|7|Geçti|
|Uzun tek|T38|6|6|240,5|57,89|58,63|-0,742|0|6|Geçti|
|Uzun tek|T39|1|1|170,0|59,76|59,79|-0,029|0|1|Kaldı|
|Uzun ikili|T37|8|8|155,0|62,20|63,00|-0,805|1|7|Geçti|
|Uzun ikili|T38|8|8|162,5|61,91|62,47|-0,558|0|8|Geçti|
|Uzun ikili|T39|8|8|347,0|61,78|62,73|-0,952|0|8|Geçti|
|Kısa tek|T37|1|1|372,0|59,96|60,06|-0,096|0|1|—|
|Kısa tek|T38|3|3|173,0|58,65|58,71|-0,060|1|1|—|
|Kısa tek|T39|0|0|—|59,92|59,92|+0,000|0|0|—|
|Kısa ikili|T37|4|4|104,5|63,07|63,14|-0,067|1|3|—|
|Kısa ikili|T38|4|4|120,5|62,68|62,78|-0,100|0|4|—|
|Kısa ikili|T39|4|4|257,5|62,57|62,85|-0,281|0|4|—|

Sessiz, dönüş başladığında R arşivde ve geçici erişim de kapalı. Tam döngü ilk A içinde öğrenim, B içinde tüm yollardan çıkarma, sessiz başlangıç ve aynı kimlik, rota ve katsayıyla kalıcı dönüş gerektirir. Gecikme, yalnız tam döngülerdeki ortanca adım sayısıdır. Uyutmasız farklarda eşitlikler üstün ve geride sütunlarına yazılmaz.

## Gerçek R dönüşünde erişim davranışı

|Koşul|Kol|İlk R /8|B uyku /8|B kalıcı uyanış|B geçici adım|Geçici n|İlk erişim|İlk 128 erişim|İlk 128 değişen|Tüm erişim|Tüm değişen|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|8|7|0|0|7|102,0|247|34|736|104|
|Uzun tek|T38|8|6|0|116|6|13,0|369|47|1070|138|
|Uzun tek|T39|8|1|0|0|1|42,0|86|21|128|32|
|Uzun ikili|T37|8|8|0|16|8|62,5|468|35|880|62|
|Uzun ikili|T38|8|8|0|169|8|13,0|497|62|822|98|
|Uzun ikili|T39|8|8|0|0|8|119,0|121|25|1328|235|
|Kısa tek|T37|8|1|0|0|1|164,0|0|0|208|31|
|Kısa tek|T38|8|3|0|10|3|10,0|187|21|346|53|
|Kısa tek|T39|8|0|0|0|0|—|0|0|0|0|
|Kısa ikili|T37|8|4|0|0|4|46,0|209|31|256|36|
|Kısa ikili|T38|8|4|0|17|4|13,5|332|43|395|52|
|Kısa ikili|T39|8|4|0|0|4|114,5|95|21|448|94|

İlk erişim, sessiz başlayıp geçici erişim yapan köklerdeki ortanca gecikmedir. Adım sayıları sekiz kökün toplamıdır. Değişen eylem, geçici erişimin o anki kopyada engellenmesiyle seçim farklılaştığında sayılır. Bu kopya ilerideki çevrimleri değiştirmez.

## İkinci gerçek ilişki Q

|Koşul|Kol|İlk A birlikte /8|Q tüm B /8|Son A birlikte /8|Q korunup R tam döndü /8|Hatalı yeni grup|
|---|---:|---:|---:|---:|---:|---:|
|Uzun ikili|T37|8|8|8|8|0|
|Uzun ikili|T38|8|8|8|8|0|
|Uzun ikili|T39|3|3|8|3|0|
|Kısa ikili|T37|8|8|8|4|0|
|Kısa ikili|T38|8|8|8|4|0|
|Kısa ikili|T39|3|3|8|1|0|

Q tüm B için B başlangıcında da etkin olmalıdır. Q yoksa bu sütun Q doğumundaki gecikmeden de etkilenir. İlk ve son A birlikteliği iki ilişkinin en az bir adım aynı anda etkin bulunmasını gerektirir.

## ABB kontrolünde R geri gelmediğinde

|Koşul|Kol|Sessiz /8|Erişen /8|İlk 128 erişim|İlk 128 değişen|Tüm erişim|Yalnız erken kanıt|Değişen|Yanlış kalıcı|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|7|0|0|0|0|0|0|0|
|Uzun tek|T38|6|7|3|1|69|69|17|0|
|Uzun tek|T39|1|0|0|0|0|0|0|0|
|Uzun ikili|T37|8|1|0|0|48|0|4|0|
|Uzun ikili|T38|8|8|44|5|259|179|38|0|
|Uzun ikili|T39|8|0|0|0|0|0|0|0|
|Kısa tek|T37|1|0|0|0|0|0|0|0|
|Kısa tek|T38|3|7|5|0|175|143|37|0|
|Kısa tek|T39|0|0|0|0|0|0|0|0|
|Kısa ikili|T37|4|2|0|0|64|0|8|0|
|Kısa ikili|T38|4|8|8|2|411|315|64|0|
|Kısa ikili|T39|4|0|0|0|0|0|0|0|

Aynı ABB bandı kısa ve uzun dönüş zamanlarından itibaren ayrı ölçülür. Pencereler örtüştüğü için toplama yapılmamalı. Hiç uyumayan bir kökte yanlış uyanış olmaması koruma başarısı göstermez. Yalnız erken kanıt, T38’in standart kanıt hazır olmadan kullandığı geçici yoldur.

## Geçici erişim kararları

|Koşul|Kol|Erken kanıt 128|Değişen 128|Erken kanıt toplam|Değişen toplam|Faydalı tüm|Zararlı tüm|ABA toplam Δp|ABB toplam Δp|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|0|0|0|0|97|5|39,36|0,00|
|Uzun tek|T38|52|6|110|13|121|12|47,80|-0,72|
|Uzun tek|T39|0|0|0|0|27|5|10,24|0,00|
|Uzun ikili|T37|0|0|0|0|50|10|18,38|0,24|
|Uzun ikili|T38|84|11|86|11|86|10|34,02|2,66|
|Uzun ikili|T39|0|0|0|0|201|26|64,42|0,00|
|Kısa tek|T37|0|0|0|0|30|1|11,80|0,00|
|Kısa tek|T38|25|4|26|4|49|2|20,48|-1,08|
|Kısa tek|T39|0|0|0|0|0|0|0,00|0,00|
|Kısa ikili|T37|0|0|0|0|30|5|11,56|-0,10|
|Kısa ikili|T38|43|3|43|3|43|5|16,80|1,50|
|Kısa ikili|T39|0|0|0|0|73|18|23,72|0,00|

Δp aynı geçmişte geçici karar ile bu kararı kapatan kopyanın seçtikleri eylemlerin gerçek olasılık farkıdır. Yalnız değerlendirme sonrasında hesaplanır. Buradaki toplamın birimi yüzde puan değildir. İki uzun vadeli politikanın ödül farkıyla karıştırılmamalı.

## Tüm kollar ve evreler

|Koşul|Kol|İlk A %|B %|İlk 128 %|Kalan %|Dönüş %|Akış %|Dönüş Brier|Fırsat kaybı puan|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|58,58|50,67|53,81|59,67|59,09|55,74|0,22018|3,58|
|Uzun tek|T38|57,57|50,35|55,47|58,15|57,89|54,91|0,22439|4,69|
|Uzun tek|T39|59,09|50,40|58,50|59,89|59,76|56,00|0,21832|2,87|
|Uzun tek|noSleep37|58,58|50,49|59,77|60,04|60,02|55,96|0,21579|2,71|
|Uzun tek|noSleep38|57,57|49,98|58,50|58,64|58,63|55,00|0,22185|3,96|
|Uzun tek|noSleep39|59,09|50,23|58,50|59,92|59,79|55,94|0,21799|2,82|
|Uzun tek|dense|60,30|49,92|57,42|60,10|59,84|56,20|0,22077|2,68|
|Uzun ikili|T37|62,02|56,51|59,28|62,52|62,20|59,98|0,19621|3,77|
|Uzun ikili|T38|61,19|55,28|59,47|62,17|61,91|59,17|0,19828|4,11|
|Uzun ikili|T39|60,62|56,52|58,40|62,14|61,78|59,41|0,20530|4,21|
|Uzun ikili|noSleep37|62,02|54,90|64,45|62,82|63,00|59,62|0,19247|3,12|
|Uzun ikili|noSleep38|61,19|54,08|62,79|62,42|62,47|58,89|0,19498|3,71|
|Uzun ikili|noSleep39|60,62|56,42|63,87|62,59|62,73|59,68|0,19799|3,23|
|Uzun ikili|dense|63,42|57,09|62,70|63,10|63,07|60,90|0,19380|2,87|
|Kısa tek|T37|58,58|49,59|56,25|60,19|59,96|57,92|0,21663|2,93|
|Kısa tek|T38|57,57|49,79|55,27|58,85|58,65|56,92|0,22180|4,03|
|Kısa tek|T39|59,09|49,61|57,91|60,04|59,92|58,05|0,21769|2,88|
|Kısa tek|noSleep37|58,58|49,65|56,35|60,29|60,06|57,98|0,21618|2,79|
|Kısa tek|noSleep38|57,57|49,41|55,76|58,89|58,71|56,90|0,22147|3,91|
|Kısa tek|noSleep39|59,09|49,61|57,91|60,04|59,92|58,05|0,21769|2,88|
|Kısa tek|dense|60,30|48,98|53,52|60,27|59,88|58,30|0,22488|2,76|
|Kısa ikili|T37|62,02|54,98|61,33|63,18|63,07|61,49|0,19210|3,13|
|Kısa ikili|T38|61,19|53,67|60,16|62,84|62,68|60,82|0,19418|3,69|
|Kısa ikili|T39|60,62|55,37|59,47|62,76|62,57|60,84|0,19967|3,52|
|Kısa ikili|noSleep37|62,02|54,18|62,01|63,21|63,14|61,40|0,19129|3,03|
|Kısa ikili|noSleep38|61,19|53,32|61,62|62,85|62,78|60,82|0,19349|3,62|
|Kısa ikili|noSleep39|60,62|55,43|62,11|62,89|62,85|61,00|0,19829|3,21|
|Kısa ikili|dense|63,42|56,66|62,21|63,48|63,41|62,36|0,19179|2,75|

Fırsat kaybı her adımda en yüksek gerçek olasılıktan seçilen eylemin olasılığı çıkarılarak elde edilir. Brier kaybı seçilen eylemin tahmin hatasının karesidir. İkisi için düşük değer iyidir. Kısa ara, sabit 4096 adımlık toplam nedeniyle daha uzun son dönem verir.

## Kök eşli farklar

|Koşul|Kol|İlk 128|Kalan|Dönüş|Dönüş standart hata|Dönüş ortanca|−1 puandan kötü /8|Dönüş yoğun farkı|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun tek|T37|-5,957|-0,371|-0,929|0,18|-1,020|4|-0,748|
|Uzun tek|T38|-3,027|-0,489|-0,742|0,19|-0,875|3|-1,951|
|Uzun tek|T39|+0,000|-0,032|-0,029|0,03|+0,000|0|-0,079|
|Uzun ikili|T37|-5,176|-0,309|-0,805|0,22|-0,728|2|-0,870|
|Uzun ikili|T38|-3,320|-0,247|-0,558|0,12|-0,483|1|-1,156|
|Uzun ikili|T39|-5,469|-0,449|-0,952|0,30|-0,651|2|-1,290|
|Kısa tek|T37|-0,098|-0,096|-0,096|0,10|+0,000|0|+0,088|
|Kısa tek|T38|-0,488|-0,035|-0,060|0,10|+0,000|0|-1,230|
|Kısa tek|T39|+0,000|+0,000|+0,000|0,00|+0,000|0|+0,042|
|Kısa ikili|T37|-0,684|-0,030|-0,067|0,05|+0,000|0|-0,336|
|Kısa ikili|T38|-1,465|-0,018|-0,100|0,06|-0,023|0|-0,727|
|Kısa ikili|T39|-2,637|-0,134|-0,281|0,14|-0,136|1|-0,841|

Son sütun yoğun modele göre, diğer farklar aynı modelin uyutmasız eşine göredir. Standart hata sekiz kök farkının örnek standart sapmasının √8’e bölümüdür. Tekrarlı pencereler ve kollar bağımsız sınamalar sayılmaz.

## Önceki beceriye aktarım

|Geçmiş|Kol|Ödül %|Taze T28 farkı|Brier|
|---|---:|---:|---:|---:|
|Uzun ikili|T37|58,50|-2,686|0,20837|
|Uzun ikili|T38|58,97|-2,209|0,20043|
|Uzun ikili|T39|58,61|-2,576|0,20560|
|Uzun ikili|noSleep37|58,35|-2,832|0,20921|
|Uzun ikili|noSleep38|58,89|-2,295|0,20049|
|Uzun ikili|noSleep39|57,96|-3,223|0,20789|
|Uzun ikili|dense|58,69|-2,490|0,21685|
|Uzun ikili|T28_fresh|61,18|+0,000|0,18700|
|Uzun tek|T37|58,79|-2,393|0,20508|
|Uzun tek|T38|59,19|-1,990|0,19852|
|Uzun tek|T39|59,00|-2,185|0,20347|
|Uzun tek|noSleep37|58,37|-2,808|0,20735|
|Uzun tek|noSleep38|58,92|-2,258|0,20023|
|Uzun tek|noSleep39|58,04|-3,137|0,20606|
|Uzun tek|dense|58,57|-2,612|0,21485|
|Uzun tek|T28_fresh|61,18|+0,000|0,18700|

Her uzun ABA sonundan ayrı 1024 adımlık akış başlar. Taze çevrim içi T28 aynı bant üzerinde bir kez çalışır. Aynı referans her iki geçmişte gösterildiğinden iki kat sayılmaz.

## 4096 adım başına ortalama maliyet

|Koşul|Kol|CPU sn|Karar kopyası hariç sn|İzleme sn|JSON B|Ham seçim|Ham güncelleme|Çıkarma|Arşiv yoklama|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun ikili|T37|2,998|1,048|0,0031|61152|13848|9562|6660|1034|
|Uzun ikili|T38|2,598|1,105|0,0033|64582|13836|9496|6650|938|
|Uzun ikili|T39|3,606|1,289|0,0040|59966|12408|7354|5754|1130|
|Uzun ikili|noSleep37|2,009|1,000|0,0000|60392|15664|10230|0|0|
|Uzun ikili|noSleep38|1,733|1,003|0,0000|62558|15460|10200|0|0|
|Uzun ikili|noSleep39|2,761|1,240|0,0000|59642|14336|8300|0|0|
|Uzun ikili|dense|0,677|0,677|0,0000|44010|—|—|—|—|
|Uzun tek|T37|2,483|1,070|0,0026|61206|6436|5606|3024|814|
|Uzun tek|T38|2,377|1,086|0,0034|63826|6340|5542|2938|944|
|Uzun tek|T39|1,490|1,078|0,0003|58284|7836|5576|3828|98|
|Uzun tek|noSleep37|1,802|0,974|0,0000|60965|7896|6156|0|0|
|Uzun tek|noSleep38|1,521|1,038|0,0000|62936|7936|6246|0|0|
|Uzun tek|noSleep39|1,636|1,217|0,0000|58225|8000|5674|0|0|
|Uzun tek|dense|0,676|0,676|0,0000|44011|—|—|—|—|

Süreler süreç CPU ölçümüdür. Karar kopyası hariç süreye küçük gözlemci ve arşiv yoklama maliyetleri dahildir. İzleme, gözlemcinin ayrıca zaman tuttuğu bölüm olup sürelerden tekrar çıkarılmaz. Ham terimler yeni grup ve adayları ölçer. Yoğun kol için eşdeğer sayaç yok. JSON, izler dahil tüm durumu içerir.

## Uzun akış denetim toplamları

|Koşul|Kol|Tam tekrar|Arşiv mutasyonu|Yükleme|Tam döngüde yükleme|Arşiv adımı|Sessiz adım|Geçici adım|Çıkarma|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Uzun ikili|T37|8|8|8|8|8272|7376|896|53280|
|Uzun ikili|T38|8|8|8|8|7504|6513|991|53200|
|Uzun ikili|T39|8|8|8|8|9040|7712|1328|46032|
|Uzun tek|T37|8|7|7|7|6512|5776|736|24192|
|Uzun tek|T38|8|6|6|6|7552|6366|1186|23504|
|Uzun tek|T39|8|1|1|1|784|656|128|30624|

Sayaçlar sekiz kök toplamı. Arşivde birden çok grup bulunursa her grup ayrı sayılır. Yükleme sayısı en az bir kez uykuda kaydı yeniden yüklenip aynı son duruma ulaşan akışları gösterir. Sessiz bir arşiv katsayısı kopyada değiştirilerek seçim hesabına sızma ayrıca sınandı.

