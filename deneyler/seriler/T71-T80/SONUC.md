# Ajan ne zaman başka bir yol aramalı?

[On aşamanın dizini](../../../arsiv/0001-0100/0071-0080.md) · [Tekrar](../TEKRAR.md) · [Ana sayfa](../../../README.md)


**AVUL × QHM · T71–T80 · 28 Aralık 2026 · CPU**

**Kısa karar** — Altı iç sinyal birbirini ve ajanın kararlarını değiştirdi. Eski sabit keşif düzeninden daha iyi sonuç aldık. Aynı ağın yalnızca en yüksek puanlı kaynağı seçen sürümü daha çok su buldu. İç bağlantıların kendi başına sağladığı ek fayda gösterilemedi. Yeni düzenek araştırma adayı olarak kaldı. Kabul edilmiş öğrenci T28 korunuyor.

## İki muslukla anlatırsak

Bir musluk her zaman %65 olasılıkla su veriyor. Diğeri önce %30, 1.024 seçimden sonra %90 olasılıkla su veriyor. Ajana değişim haber verilmiyor. Yalnızca açtığı musluktan su gelip gelmediğini öğreniyor. Ajan ikinci musluğa hiç dönmezse iyileştiğini anlayamayabilir. Gereğinden çok deneme yaparsa artık iyi seçeneği bildiği anlarda su kaybedebilir.

İyileşen kaynağa ilk dönüş, yeni düzenekte ortalama 17,38'inci seçimde, o an en yüksek puanı alanda 23,50'nci seçimde gerçekleşti. Ortancalar 2,5 ve 4,5. 16 eşli akışın 10'unda ilk ziyaret aynı anda oldu. Yeni düzenek beşinde daha erken, birinde daha geç denedi. Ortalama farkı birkaç uzun bekleyiş büyütüyor. İlk ziyaret, yeni kuralı öğrendiği anlamına gelmez.

**Sonradan yapılan inceleme** — Değişimden sonraki 16.384 seçimin 348'inde yeni denetleyici o an önde görünen tercihten ayrıldı. Bunların 67'sinde daha iyi kaynağa, 281'inde daha düşük olasılıklı kaynağa yöneldi. Özellikle son 896 adımda sayılar 32'ye karşı 218 oldu. Bu kıyas, her tek kararın o andaki değerini gösterir. Keşfin ileride sağladığı bilgiyi ölçmez. Uzun vadeli karşılık için bütün akışlar ayrı ayrı çalıştırıldı.

## En önemli karşılaştırma

T79'da aynı sekiz T28 başlangıcının her biri iki yeni akışta sınandı. Her satır aynı 16 başlangıç ve akış çiftini kullanıyor. Yüzdeleri yüksek olan daha iyi.

| Karar yöntemi | Karma görevde bulunan su | İkinci musluk iyileşince beklenen su |
|---|---:|---:|
| T70, her 16 seçimde tam bir keşif | %61,54 | %87,01 |
| Rastgele keşif, oranı önceden sabit | %60,77 | %86,89 |
| Yalnız puan farkı ve son ziyaretten beri geçen süre | %62,48 | %88,09 |
| Altı sinyal, birbirleriyle doğrudan bağ yok | %62,44 | %87,89 |
| Bağlı sinyaller, çıkış katsayıları sabit | %62,35 | %87,73 |
| **Bağlı sinyaller, çıkış katsayıları öğreniliyor** | **%62,31** | **%87,78** |
| Aynı ağın en yüksek puan verdiğini seç | %62,61 | %88,07 |

Karma görevde her akış 2.048 seçim. Son sütundaki ölçü, değişim sonrasındaki 1.024 seçimde seçilen kaynakların gerçek olasılıklarının ortalamasıdır. Bu olasılıklar yalnız seçimlerden sonra değerlendirici tarafından kullanıldı. O bölümde gerçekleşen su oranı yeni sistemde %88,09, en yüksek tahminde %88,38 oldu.

Karma görevde bağlı ve öğrenen sürümün T70'e farkı +0,77 puan, en yüksek puanı seçene göre −0,30 puan, iç bağları kapalı kopyasına göre −0,13 puan. İki akışın öğrenci başına ortalamasında T70 karşısında yedi üstünlük ve bir eşitlik, en yüksek puanı seçen karşısında bir üstünlük ve yedi kayıp var. Farklar küçük. Bu sonuç her ortam için geçerli bir sıralama kanıtlamıyor.

Rastgele kontrolün olasılığı T74 geliştirme kaydından %6,866 olarak sabitlendi. T79 karma görevinde akış başına ortalama 139,25 rastgele keşfe karşı yeni sistemde 140,25 keşif görüldü. Yakın sayıda denemeyi daha iyi zamanlamak yararlı oldu. Bu karşılaştırma iç bağlantıların katkısını tek başına ayırmaz. İki musluk görevinde rastgele kontrol 137,44 kez, yeni sistem 69,44 kez denedi. Bu ikinci görevde keşif sayıları eşit değildi.

## Neyi biz koyduk, neyi ajan öğrendi?

- Eski AVUL kodundaki sıkılma sayacı fotoğraftaki sönümün bir bölümünü zaten kullanıyordu. Durgunluk s arttıkça 1 − (1 + 0,6s) exp(−0,6s) yükselir. Önceki T70, geçici anılara güveni ayarlıyor ve keşfin zamanını seçiyordu. Sayısı her 16 karara bir olarak kilitliydi.
- Yeni kolda bu kotayı kaldırdık. Her adımda ihtiyaç, sıkılma, merak, odak, güven ve keşif yorgunluğu güncelleniyor. Bir sinyal diğerini güçlendiriyor veya bastırıyor. İhtiyaç su göstergesinden, sıkılma önde görünen seçenekteki durgunluktan, merak diğer seçeneğin yaşı ve yakın hata değişiminden besleniyor. Odak ve güven puan farkı ve hata bilgilerini kullanıyor. Yorgunluğa son keşif ekleniyor.
- Altı durumu, aralarındaki bağlantıları, hızları, katsayıların başlangıcını ve sınırlarını biz belirledik. Sinyallerin doğrudan birbirine etkisi sabit. Ajan altı sinyalin keşif kararındaki ağırlıklarını ve bir başlangıç katsayısını kendi seçiminin sonucu üzerinden güncelledi. T70'in önceki öğrenme yolları da açık kaldı. Bu yedi katsayı seçimin hemen ardından gelen ödülle öğreniyor. Gecikmeli faydayı hangi eski keşfe yazacağını ayrıca öğrenmiyor.
- Yeni katman, hangi kaynağa bakacağını değiştirerek bir sonraki gözlemi ve belleğe ulaşan deneyimi değiştiriyor. Belleğin ne zaman silineceğini veya uyandırılacağını doğrudan yönetmiyor. Ajan burada iki kaynaktan birini seçiyor. Serbestçe dolaşma, yeni eylem üretme, hormon üretimi veya duygu yaşama sınanmadı.
- Her 32 adımda eski ortamın kısa izleri ve su göstergesi yeniden başlıyor. Yeni altı iç durum ile yedi katsayı aynı akışta korunuyor. Yeni deney başlarken ilk kuruluma dönülüyor.

## On aşamanın dökümü

| Aşama | Ölçüm ve sonuç |
|---|---|
| T71 | Önceki T70 karar zinciri, 28/34 sonuç ve sekiz başlangıç denetlendi. T28 dosyaları her aşamada aynı kaldı. |
| T72 | Sabit girdiye dönüşte 192 uç denemenin tamamında altı değer en geç 44 adımda 0,5'in 0,01 yakınına geldi. 178'inde en az bir bileşen dengeyi geçti. Birleşik sistem için sıfır aşım garantisi yok. |
| T73 | Bir öğrencide 8.192 adım boyunca tek seçili sonuca erişim, yedi ara yükleme ve sağ-sol değişimi sınandı. Ayrı 1.024 adımda eski T70 yolu aynen üretildi. |
| T74 | İlk sekiz karma akışta su oranı T70 %62,27, yeni %62,94, en yüksek puan %63,15. |
| T75 | Önceki beceri ve sabit düzende yeni kol sırasıyla %62,90 ve %64,58 su buldu. |
| T76 | İki eşit yazı tura kaynağında su %50,45, keşif %11,04. İki %80'lik kaynakta su %79,52. İki musluk değişiminde son bölümün beklenen suyu %87,90. |
| T77 | Eski ilişki gerçekten geri dönünce ilk 128 seçimde su T70 %61,62, yeni %63,96, en yüksek puan %62,70. İlk avantaj yeni akışlarda aynı büyüklükte tekrarlanmadı. |
| T78 | Kural hiç dönmediğinde ve yalnız 32 adımlık bir yanıltma olduğunda yeni sürümde 5.120'den sonra kalıcı uyandırma görülmedi. Tersine dönen ilişkide son bölümün su oranı %64,98. |
| T79 | İki yeni grupta karma görev, ikinci musluğun iyileşmesi, eski beceri, sabit ortam ve gerçek dönüş yeniden sınandı. Gerçek dönüşte ilk 128 seçimin suyu yeni %61,77, T70 %61,52, en yüksek puan %63,09. Hedef anının ilk 128 adımda kalıcı dönüşü yeni kolda 12/16, T70'te 12/16. |
| T80 | Koşudan önce koda yazılan 48 kontrolün 29'u geçti. Kalan 19'u, iki ana görevde basit veya eksiltilmiş sürümlere üstünlük ve öğrenci bazlı kazanım sayısıyla ilgiliydi. Bu sayı yüzde başarı veya bağımsız istatistiksel test sayısı değildir. |

## Ölçüm sınırları ve ek denetimler

[Sönüm hesabı](m71/MATEMATIK.md) · [Davranış](dav80/DAVRANIS.md) · [Denetim](red80/KIRMIZI.md)

T74–T79 toplamı 768 yöntem koşusu ve 2.375.680 karardır. Aynı sekiz öğrenciden gelen ölçümler birbiriyle ilişkilidir. A ve B aynı başlangıçların farklı rastgele akışlarıdır. Ayrı gözlem sayısı karar sayısına eşit değildir. Deney planı yerel dosyada sabitlendi. Dışarıdan onaylanmış bir ön kayıt veya genel başarı kanıtı yok.

T79 karma görevinde yeni kolun ortalama işlemci süresi, aynı ağın en yüksek tahmini seçen sürümünden yaklaşık %9,7 uzundu. Adayın ek durumu son kayıt anında en fazla 359 baytlık JSON metni tuttu. Bu ölçüm RAM kullanımının tamamını göstermez. Kontroller aynı sayıda çevre adımı aldı. İşlem ve bellek maliyetleri eşitlenmedi. Tahminin karesel hatası yeni kolda 0,19003, en yüksek tahminde 0,19123. Biraz daha düşük hata daha çok su sağlamadı.

**Tek adımlık müdahale.** Sekiz yeni karma akışta aynı geçmiş, puanlar ve rastgele sayı korundu. Yalnız sıkılma girdisini 0 ve 1 olarak karşılaştırınca 16.384 kararın 113'ü değişti. İç bağları yalnız o adımda kesmek 72 kararı değiştirdi. Puan farkı 0,40 ve üstündeki 5.302 kararın sadece üçünde keşif oldu. Sıkılma tek başına bir emir vermiyor.

**Yanıltma denetimi.** Dört başlangıçlı ek çalışmada kısa yanıltma bittikten sonra kalıcı uyandırma olmadan da yanlış seçimler sürebildi. Tam sürümün sonraki 128 adımda beklenen suyu yanıltılmayan kopyasına göre ortalama 0,84 puan düşüktü. Ayrıntılar dav80/DAVRANIS.md içinde.

**Bir sonraki soru.** Bir deneme bugün su vermese bile sonraki seçimleri iyileştiriyor mu? Bunu öğrenmek için aynı durumdan iki kopya başlatıp ilk seçimi farklı yapmak, ardından 32 ve 128 adımlık toplam getiriyi izlemek gerekir. Gerçek olasılıklar öğreniciye verilmemeli. Geri bildirimin bilgi değerini, yapılan keşif sayısını ve gerçek maliyeti ayrı ayrı denetlemek gerekir. Bu öneri T80 kararına katılmadı.

## Tasarımın kaynakları

Beş yapay zekâ araştırma ajanı matematik, sinirbilim, nöroendokrin düzenleme, hesaplamalı psikiyatri ve bağımsız hata denetimi görevlerini yürüttü. Bu bir yazılım deneyidir. Akademik çalışmalar ölçüm fikri sağladı. Sayısal sabitleri bu kaynaklardan almadık.

- [Farklı hızlarda geri bildirim üzerine derleme](https://pmc.ncbi.nlm.nih.gov/articles/PMC3854162/)
- [Hedefli ve rastgele keşfin ayrımı](https://doi.org/10.1037/a0038199)
- [Rastgelelik ve ortam değişimini ayırt etme](https://doi.org/10.1038/s41467-021-26731-9)
- [Öğrenme ilerlemesi ve etkinlik seçimi](https://doi.org/10.1038/s41467-021-26196-w)
