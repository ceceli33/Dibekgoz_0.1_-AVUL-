# AVUL · Sözcüklerden önce ne öğrenilebilir?

[Proje](../README.md) / [Ders 000](../deneyler/000/SONUC.md) · Mustafa Akbaş · 26 Aralık 2026

Bir çocuk bardağın adını bilmeden onu almak için elini uzatabilir. AVUL için bu benzetmeden çıkardığımız ilk soru şu. Bir sistem, daha önce gördüğü bir nesneyi hatırlayıp içinde neyin eksik olduğuna göre farklı bir eylem seçebilir mi?

Bunun küçük bir örneğini CPU'da çalıştırdık. [İlk deney](../deneyler/000/SONUC.md) seçilen eylemle gözlenen etki arasında ilişki kuruyor. Buradan insan bebeğinin gelişimini açıkladığımız veya sınırsız sohbet edebilen bir sisteme ulaşacağımız sonucu çıkmaz.

## Üç ayrı iddia

1. **Dil olmadan öğrenme.** Bir sahne, bir hareket ve hareketin sonucu sayılarla temsil edilebilir. “Susadım” cümlesini üretmeden önce hangi hareketin susuzluğu azalttığı öğrenilebilir. İlk pilot yalnızca bu ilişkinin basit bir örneğini gösteriyor.
2. **Seçici hesap.** Bir hücre o anda sonucu etkileyemiyorsa çalıştırılmayabilir. Seçimin kendisi, ağırlıkların taşınması ve belleğe erişim de bedel getirir. İlk pilotta bütün küpe göre süre kazandık. Sabit bir plan daha hızlı çıktı.
3. **Üç boyutlu bağlantı.** Bir hücreyi x, y, z ile adreslemenin yararı, bu adreslerin hangi bilgilerin buluşacağını belirlemesine bağlı. İlk deneyde küpün komşuluklarını değiştirmek ortalama doğruluğu yalnız 0,11 yüzde puan değiştirdi. Doğrusal model bu kolay görevde daha iyi sonuç verdi. Geometri henüz gerekçelendirilmedi.

### Transformer neden pahalı?

[Özgün Transformer](https://arxiv.org/abs/1706.03762) ardışık bloklar içerir. Blok içindeki öz dikkat, farklı konumlar arasında doğrudan bilgi taşır. Klasik tam dikkatte bir dizinin bütün konumları birlikte işlenirken, uzunluk n ve genişlik d için konum çiftlerinin işlem maliyeti yaklaşık n²d, yoğun izdüşüm ve genişliği d ile orantılı ileri besleme maliyeti yaklaşık nd² ile büyür. Önbellekle tek yeni sözcük parçası üretmenin maliyeti ayrı hesaplanır. [Verimlilik taraması](https://arxiv.org/abs/2009.06732) bu ayrımı açıklar.

Bu nedenle “iki boyut pahalı, üç boyut ucuz” varsayımını başlangıç kabulü yapmıyoruz. Örneğin bir küpün kenarı iki kat büyüyünce sekiz kat hücre olur. Bütününü çalıştırmak pahalılaşır. Yerel yollar kısa mesajlara izin verir, ancak uzak iki bölgenin uzlaşması daha fazla tur isteyebilir. Bütün hücreleri birbirine doğrudan bağlamak da bağlantı sayısını yaklaşık karesel büyütür.

[FlashAttention](https://arxiv.org/abs/2205.14135) aynı dikkat sonucunu bellek hareketlerini düzenleyerek hızlandırdı. [Switch Transformer](https://arxiv.org/abs/2101.03961) her girdide uzmanların bir kısmını kullanır. Dolayısıyla seçici çalışma farklı mimarilerde sınanabilir. AVUL’un kendi sorusu, **geçmiş deneyim ve bedensel ihtiyaç hangi yerel işlemin yapılmasına değdiğini öngörebilir mi?**

## İki araştırma kolundan ne alıyoruz?

| Açık deney | Bulgu | AVUL’a etkisi |
|---|---|---|
| [Dibekgöz 4J REV2.1](https://github.com/ceceli33/Dibekgoz/blob/main/okul/006B/Ders4J_REV2_1/Ders4J_REV2_1.md) | İki akışta da hazır adaylardan su belleği seçildi. Normal oyunda kanalsız eğitim 567,9, öz seçim 643,2, hazır su kanalı 666,5 adım verdi. Demir kazma donmuş öğrenciye göre %58,3’ten %50,2’ye indi. | Yaşam uzarken kaybolan bir beceriyi ortalama ödülün altında gizleme. Hazır kuralı da dene. |
| [4J kanal hesabı](https://github.com/ceceli33/Dibekgoz/blob/main/okul/006B/Ders4J_REV2_1/Dibekgoz_006B_Ders4J_REV2_1_T4.py#L755-L758) | Önce adayların ilk matris çarpımı, ardından maskeleme yapılıyor. | Hangi hücrenin çalışacağını pahalı işlemden önce seç. |
| [Qwen-H3 TEST006](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST006/60eba3f5341aa804/K0001-b7852391/SONUC.md) | Küçük yol %61,2, sonradan açılan bağlantılar %68,0, baştan açık yol %71,9. Ek birimler çıkarılınca %59,1. | Ek bağlantının yararı ile ne zaman açılacağının yararını ayrı ölç. |
| [TEST007](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST007/f7ba2596fc417f30/K0001-4e4e4bed/SONUC.md) | Budamayla etkin birim × tur 16.677’den 15.072’ye indi. Denetimler dahil eğitim işlemci süresi 22,3’ten 25,7 saniyeye çıktı. | Yalnızca etkinlik sayısına bakarak tasarruf ilan etme. |
| [TEST008](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c/SONUC.md) | Ortam dönüşünden önceki tekrarlayan çekirdeği geri takınca yeni beceri %70,2’den %78,7’ye çıktı. Eski beceri %85,4’ten %85,3’e geldi. Önerilen bellek yöntemi iki doğrulamada da hedefi kaçırdı. | Merkezde daha yavaş ve çevrede daha hızlı öğrenmeyi ayrı bir kolda sına. |

Buradaki aktarım deney tasarımıyla sınırlı. Qwen’in gizli katmanları ve ağırlıkları AVUL’a girmiyor. İlk modelde özel bir denge organı keşfedilmiş değil. İki bedensel ihtiyacı ayrı temsil ediyor ve seçim üzerindeki etkilerini ölçüyoruz.

## Araştırmadaki yakın örnekler

| Soru | Birincil çalışma | Tasarım için anlamı |
|---|---|---|
| Bedensel açık bir hedef oluşturabilir mi? | [Keramati ve Gutkin, 2014](https://doi.org/10.7554/eLife.04811) | İç durumla ilişkili sonuçları değerli kılmak için matematiksel temel. |
| Bir ajan dünyayı sıkıştırarak öğrenebilir mi? | [World Models, 2018](https://arxiv.org/abs/1803.10122) | Algı ve geleceği tahmin etme ile basit bir karar mekanizmasını ayırmak mümkün. |
| Bazı birimler bekleyebilir mi? | [Recurrent Independent Mechanisms](https://arxiv.org/abs/1909.10893) | İlgili tekrarlayan birimler güncellenebilir. Bu çalışma seçimi dikkatle yapıyor. AVUL 000 ulaşılabilirlik kullanıyor. |
| Üç boyutta yerel kurallar yeterli olabilir mi? | [Growing 3D Artefacts and Functional Machines, 2021](https://arxiv.org/abs/2103.08737) | Yerel hücreler üç boyutlu biçimler oluşturabiliyor. Bu sonuç dil ya da enerji verimliliği hakkında hüküm vermiyor. |
| Bağlantılar değişebilir mi? | [RigL, 2020](https://proceedings.mlr.press/v119/evci20a.html) ve [Neural Developmental Programs, 2023](https://arxiv.org/abs/2307.08197) | Bağlantı bütçesini koruyarak yeniden bağlama ve yerel etkileşimle büyüme ayrı ayrı denenebilir. |
| Transformer olmadan dil dizileri öğrenilebilir mi? | [Mamba, 2023](https://arxiv.org/abs/2312.00752) | Dikkat katmanı kullanmadan dil modelleme için somut örnek. Büyük modelin eğitim maliyeti küçük ajanın bütçesine taşınamaz. |
| Sözcüklere nereden başlanabilir? | [Grounded Language Learning in a Simulated 3D World, 2017](https://arxiv.org/abs/1706.06551) ve [BabyAI, 2018](https://arxiv.org/abs/1810.08272) | Nesne ve eylemle ilişkili komutları, eğitimde birlikte görülmemiş birleşimlerle sınamak mümkün. |

Bu tarama benzer mekanizmaların bulunduğunu gösteriyor. AVUL için öncelik veya dünyada ilk olma iddiası taşımıyor.

## Gelişim taslağı

**Merkez.** Açlık ve susuzluğu ayrı tut. Ardından beklenen etkiyi gerçekleşen etkiyle karşılaştır. Örneğin bir yönde daha önce su bulunduysa ve son denemede hiç su gelmediyse “su orada” bilgisinin güvenini düşür. Bunu yaparken aynı yerde daha önce öğrenilen besin bilgisini koru.

**Dört yan ve dikey bağlantılar.** Başlangıçta dört yan, dört algı yönüdür. Dikey eksen aynı ağdaki komşuların buluşması için üçüncü bağlantı eksenidir. Sonraki bir adayda alt bölüm anlık algıyı, orta bölüm gereksinim ve beklenen sonucu, üst bölüm daha yavaş değişen anıları taşıyabilir. Bu görev dağılımını 000'de ölçmedik. Sabit uzmanlık ile kendiliğinden ayrışmayı ayrı koşullarda sınamak gerekir.

**Büyüme ve küçülme.** Aynı hata tekrarlanınca önce eksik algı, yanlış ödül ve yetersiz bellek olasılıklarını ayır. Bir kopyada küçük bir yan yol aç. Diğerinde aynı kapasiteyi baştan aç, üçüncüde rastgele zamanda aç. Deneme süresi, kontrol maliyeti ve zarar gören beceriler dahil karşılaştır. Yeni yol çıkarıldığında kazanç kayboluyor, geri takıldığında dönüyorsa onu korumak için neden vardır. Sık kullanılmayan hayati bağlantılara ayrıca seyrek olay sınavı yap.

**Dil.** İlk sözcüğe gelmeden önce aynı kaynağı başka konumlarda tanı. Sonra bir başka ajandan yardım istemeyi yararlı kılan bir ortam kur. Örneğin kaynağı yalnız biri görsün, kapıyı yalnız diğeri açabilsin. Önce sinyalin iletişim değeri ölçülsün. Ardından Türkçe “su”, “ver”, “solda” işaretleri gerçek olaylara bağlansın. Sinyalleri karıştırınca işbirliği bozulmalı. “Sağdaki suyu ver” gibi eğitimde birlikte görülmeyen sözcükleri eylemle sınamak gerekir. Serbest Türkçe konuşma daha sonra, ayrı bir dil üretimi ve veri çalışması gerektirir.

<a id="ders-001"></a>
## Ders 001 · Araya giren olay

**Durum** deney önerisi, henüz çalıştırılmadı.

İlk dersin en zayıf noktası hafızanın yazıldıktan sonra hiç zorlanmaması. Şimdi aynı öğrenciye iki farklı olay gösterelim. Önce suyun ve besinin yerini görsün. Ardından ya ilgisiz bir hareket olsun ya da su gerçekten başka yere taşınsın. İhtiyaç en son bildirilsin. Her iki durumda da doğru davranış için farklı bir bellek işlemi gerekir.

1. Birbirine eş sahnelerde yalnızca ikinci olayı değiştir. Bir kol ilk izi korusun, biri her gözlemde üzerine yazsın, biri çelişkiyi kullanarak güncellesin. Her olay türü için hem açlığı hem susuzluğu sor.
2. Birbirinden bağımsız iki sınav uygula. İlgisiz olaydan sonra eski yeri hatırlama ve taşınmadan sonra yeni yeri seçme. Sürekli kopyalamak ile sürekli unutmak farklı sınavlarda başarısız olmalı.
3. Küpsüz doğrusal modelin yanında eşit öğrenme bütçeli küçük bir tekrarlayan ağ, sabit plan, seçici küp ve yeniden bağlanmış ağ kullan. Öğrenme örnekleri ve sınav dünyaları aynı olsun. Düğümlerin kalıcı izleri varsa eski atlama kuralını körlemesine kullanma. Tam hesapla eşleşmeyi tekrar sınamak gerekir.
4. Eski görevde kayıp, iki yeni görevde doğru seçim, karar süresi, plan belleği ve eğitim maliyetini birlikte göster. Sonuçları görmeden önce bağımsız doğrulama dünyalarını ve kabul ölçülerini sabitle. Kontrol grupları da aynı işi görüyorsa daha ucuz olanı koru.
5. Enerji karşılaştırması için ölçüm aralığı ve cihaz kapsamı aynı olmalı. Isınma sonrası aynı iş yükünü yeterince uzun tekrar et. Enerji sayacı veya priz ölçeriyle toplam joule, doğru karar başına joule ve boşta tüketimi ayrıca bildir. Ölçüm yoksa yalnız süre, işlem ve bellek rakamlarını yayımla.

Bu dersin belirleyici sorusu, öğrencinin aynı anda **eski bir doğruyu koruyup artık yanlış olanı değiştirebilmesi**.
