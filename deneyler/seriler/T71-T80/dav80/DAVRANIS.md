# T71–T80 • Bir kez doğruyu bulmak ile doğruyu sürdürmek

Bu ek denetim sadece yazılımdaki seçimleri inceler. Duygu, tanı veya biyolojik karşılık çıkarmak için kullanılamaz. Dört öğrencinin her birine aynı koşullarda T70, her zaman önde görünen seçeneği alan sürüm, altı iç işaretin birbirini etkilemediği sürüm ve tam sürüm uygulanır.

## Üç davranışın ölçümü

1. **Eski kurala uygun seçim.** Bir ilişki 3.072 adım boyunca vardır, 2.048 adım kaybolur, sonra tersine döner. Sonraki ilk 128 adım içinde eski ve yeni kuralın farklı seçenekleri üstün gördüğü anlara bakılır. İlk kez yeni kurala uygun seçim yapılmadan önceki eski seçimler ve sonrasında eskiye dönüşler ayrı sayılır. İlk isabet şans eseri de olabilir. Eski seçeneğe yönelmek tek başına hafızanın buna neden olduğunu göstermez.
2. **Kısa süreli yanıltmadan sonra toparlanma.** Geçmişi aynı iki akıştan birinde eski ilişki 32 adım belirir ve kaybolur. Diğerinde hiç belirmez. Sonraki koşullar birebir aynıdır. İlk 32 ve 128 adımda farklı tercih sayısı, net fazladan keşif ve seçilen seçeneklerin gerçek su olasılığındaki fark hesaplanır. Seçenekler eşit değerdeyse farklı karar zarara yol açmayabilir.
3. **İşaret vermeyen ortamda keşif.** İki seçeneğin de yazı tura gibi olduğu 1.024 adımda, seçim kuralının kendi ilk tercihinden kaç kez ayrıldığı ve 32 adımlık sabit bloklarda en çok kaç kez ayrıldığı sayılır. Çiftin sağ ve sol sırasının değişmesi kendi başına keşif sayılmaz. Keşiflere açık bir bedel konmadığından sık keşif otomatik olarak zarar sayılmaz.

## Ek deney sonucu

Toplam 269.824 seçim yapıldı. Her öğrenci ve sürüm için üç uzun akışın ilk 5.120 adımı aynı sonucu verdi. Kısa işaretin bitiminden sonra ortamın iki kopyasının sunacağı sonuçlar da birebir eşleşti.

| Karar yöntemi | Tersine dönünce eski tercihler / 263 | Tersine dönünce beklenen su | 32 adımlık yanıltma bittikten sonra beklenen su farkı | Yazı turada keşif / 4.096 |
|---|---:|---:|---:|---:|
| T70 | 93 | %59,28 | +0,07 puan | 256 |
| Her zaman en yüksek tahmin | 80 | %60,71 | −0,42 puan | 0 |
| İç işaretler birbirinden bağımsız | 114 | %58,58 | −0,21 puan | 329 |
| Birbirine bağlı tam sürüm | 86 | %60,29 | −0,84 puan | 417 |

Her iki su sütunu da ilgili olaydan sonraki ilk 128 kararı kapsar. Fark sütununda her yöntem kendi yanıltılmayan kopyasıyla karşılaştırılır. Beklenen su, seçilen kaynak için simülatörün tanımladığı su gelme olasılıklarının ortalamasıdır.

İlk isabetten önce her yöntemde toplam iki eski tercih vardı. Asıl ayrım, ilk isabetten sonraki 257 çelişkide ortaya çıktı. Tam sürüm 84 kez eski seçeneğe döndü. Bağlantısız sürümde 112, T70’te 91, en yüksek tahmini seçen sürümde 78 dönüş oldu. İç bağlantılar bu ölçüde dört öğrenciden üçünde iyileşme sağladı, birinde sonuç aynı kaldı.

Tam sürüm kısa yanıltmadan sonra dört öğrencide de su olasılığı kaybetti. 512 kararda toplam 45 tercih farklılaştı, net keşif sayısı ise bir azaldı. Demek ki burada seçimlerin zarar görmesini tek başına daha çok keşifle açıklayamayız. Yazı turada tam sürümün en yoğun bloklarında 6, 6, 8 ve 7 keşif görüldü. T70’te blok başına sayı tasarım gereği ikiydi.

**Sınırlar.** Gerçek olasılıklar yalnız seçimler tamamlandıktan sonra puanlanır. Öğrenici seçmediği kaynağın sonucunu görmez. Geçici ve kalıcı değişim deneyleri ilk 5.120 kararı paylaşır. Denetimdeki her sürüm ve her öğrenci için bu eşitlik ayrıca sınanır. Dört başlangıç, dört ayrı denemedir. Aynı öğrencinin yüzlerce kararı bağımsız öğrenci sayısını artırmaz. Sonuçlar ana karar ölçütlerini değiştirmez.

**Yöntem kaynağı.** Oberwelland Weiss ve arkadaşları, olasılıklı görevlerde ilk doğru tercihten önceki hatalar ile doğru tercihten sonra eskiye dönüşleri ayrı inceliyor. Burada bu ayrım, kuralların birbiriyle çeliştiği sanal karar anlarına uyarlandı. [Developmental Differences in Probabilistic Reversal Learning](https://doi.org/10.3389/fnins.2020.536596).

**Tekrar.** Hazırlanmış T70 dizinini T70 ortam değişkenine atadıktan sonra bu klasörde `python -B davranis.py > tekrar.json` çalıştırılabilir. `davranis.json` toplu değerleri, günlükleri üreten kodun özetlerini, tohumları ve her öğrenciye ait sayımları içerir.
