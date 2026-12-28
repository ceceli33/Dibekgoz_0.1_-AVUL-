# Dibekgöz · AVUL

**Deneyimden öğrenen küçük bir ağ, ne zaman hafızasına bakacağını ve ne zaman daha çok hesap yapacağını öğrenebilir mi?**

Mustafa Akbaş · AVUL 0.2 · 28 Aralık 2026

[**Deney numarasına git**](arsiv/README.md)　·　[**Konuya göre bul**](arsiv/konular.md)　·　[**Karara göre bul**](arsiv/kararlar.md)　·　[**Arama kılavuzu**](arsiv/KILAVUZ.md)

| Nerede kaldık? | Kayıt | Karar |
|---|---|---|
| Son deney | [T100](arsiv/0001-0100/0091-0100.md#t100) | 11/20 koşul geçti. İki seçici araştırma aşamasında. |
| Son kabul | [T90 · AVUL 0.2](deneyler/seriler/T81-T90/SONUC.md) | 22/22 koşul geçti. Sekiz öğrenci de kaldığı yerden devam etti. |
| Korunan yedek | [T28](deneyler/5A/TURLAR.md#t28) | Yeni bağ kurabilen 5A sürümü. Sonraki modellerin karşılaştırma noktası. |

## Ne arıyorsunuz?

| Soru | En kısa yol |
|---|---|
| Öğrenci doğru şekli hatırlayıp neden yanlış nesneyi seçiyor? | [T98 · İlk kararın bozulması](deneyler/seriler/T91-T100/SONUC.md#ilk-karar) |
| Sinir ağı ne zaman uyanmalı? CPU kazancının bedeli ne? | [T92 · Seçici](arsiv/0001-0100/0091-0100.md#t92) · [T99 · İşlem yükü](arsiv/0001-0100/0091-0100.md#t99) |
| Renk, şekil, ilk ses ve doygunluk nasıl sınandı? | [T94 · Algı](arsiv/0001-0100/0091-0100.md#t94) · [T95 · Ses ve nesne](arsiv/0001-0100/0091-0100.md#t95) · [T96 · Besin arama](arsiv/0001-0100/0091-0100.md#t96) |
| Gerçekten öğrenen bir sinir ağı var mı? | [Ağ denetimi](deneyler/seriler/T41-T50/sinir/SINIR_AGI.md) · [T57 · Alt ağ](arsiv/0001-0100/0051-0060.md#t57) · [T89 · Karşılaştırma](arsiv/0001-0100/0081-0090.md#t89) |
| Bir bağ nasıl uyutulup yedekten çağrılıyor? | [T37 · Uyku](deneyler/5A/TURLAR.md#t37) · [S10 · Geri çağırma](arsiv/0001-0100/0041-0050.md#t50) · [T56 · Zıt bilgiler](arsiv/0001-0100/0051-0060.md#t56) |
| Sıkılma, merak ve güven nasıl hesaplanıyor? | [T63 · Güven](arsiv/0001-0100/0061-0070.md#t63) · [T72 · Sönüm](arsiv/0001-0100/0071-0080.md#t72) · [T79 · Katkı](arsiv/0001-0100/0071-0080.md#t79) |
| Bir yöntem neden kabul edilmedi? | [5A retleri](arsiv/kararlar.md#ret) · [Sonraki olumsuz sonuçlar](arsiv/kararlar.md#olumsuz) |

## Numarasını biliyorum

Her onlu sayfada numaraya dokunarak o deneyin sorusuna, sonucuna, ölçüm dosyasına ve koduna ulaşabilirsiniz.

| Deneyler | Araştırma | Ayrıntı |
|---|---|---|
| [T01–T10](arsiv/0001-0100/0001-0010.md) | Yön, güven ve ilk işaretler | [T00 kurulumu](deneyler/5A/TURLAR.md#t00) |
| [T11–T20](arsiv/0001-0100/0011-0020.md) | Nesne tanıma ve hareket | [T19](deneyler/5A/TURLAR.md#t19) |
| [T21–T30](arsiv/0001-0100/0021-0030.md) | İhtiyaçla oluşan bağlantılar | [T28](deneyler/5A/TURLAR.md#t28) |
| [T31–T40](arsiv/0001-0100/0031-0040.md) | Eski beceri, uyku ve ayrı sınama | [T40 raporu](deneyler/5A/SONUC.md) |
| [T41–T50 · S01–S10](arsiv/0001-0100/0041-0050.md) | T37 ile QHM yedek çağrısı | [Pilot raporu](deneyler/seriler/T41-T50/SONUC.md) |
| [T51–T60](arsiv/0001-0100/0051-0060.md) | İki zıt bilgiyi birlikte saklama | [9/16](deneyler/seriler/T51-T60/SONUC.md) |
| [T61–T70](arsiv/0001-0100/0061-0070.md) | Geçici güven ve yanıltıcı işaretler | [28/34](deneyler/seriler/T61-T70/SONUC.md) |
| [T71–T80](arsiv/0001-0100/0071-0080.md) | Keşfi düzenleyen altı iç sinyal | [29/48](deneyler/seriler/T71-T80/SONUC.md) |
| [T81–T90](arsiv/0001-0100/0081-0090.md) | AVUL 0.2'nin birleşik eğitimi | [22/22](deneyler/seriler/T81-T90/SONUC.md) |
| [T91–T100](arsiv/0001-0100/0091-0100.md) | Hafıza seçimi, ses ve görüntü | [11/20](deneyler/seriler/T91-T100/SONUC.md) |

T41–T50, T40 sonrası pilotun özgün S01–S10 kayıtlarına ulaşmak için kullanılan dizin adlarıdır. Ayrı bir T50 sürüm kabulü yoktur. Kesirler o seride sağlanan koşulları gösterir. Farklı serilerin başarı puanı olarak karşılaştırılamazlar.

## T100'de öğrendiğimiz en önemli şey

Öğrenci bir sesi doğru şekille eşleştirdi. Başka görevlerden sonra **ses ve şekil eşlemesi korunduğu halde ilk seçim başarısı %84,96’dan %49,09’a düştü.** Eski karar tablosunu, basit ipuçlarını ve seçici ağırlıklarını deneme kopyalarına elle geri koyunca başarı %82,55'e döndü. [1.536 sahnelik kontrol](deneyler/seriler/T91-T100/SONUC.md#ilk-karar)

İki seçici sürekli açık ağa göre karar CPU süresini %69,16 azalttı. Ödül oranı 1,53 puan düştü. Bu süre algılama ve dünya üretimini kapsamıyor. Görüntü ve ses deneylerinde denetimli simülasyon kullanıldı. Canlı kamera ve mikrofonla tanıma henüz sınanmadı.

**Açık soru** · Aynı hafıza bütçesinde eski becerinin hangi durumda kullanılacağını, görevin adı söylenmeden öğrenmek mümkün mü? Bir sonraki karşılaştırmada ilk cevabı ve geri bildirimle toparlanmayı ayrı ölçmek gerekiyor.

## Tekrar ve arşiv

- [Kayıtları eğitim yapmadan doğrula](deneyler/seriler/README.md) · [5A başlangıcı](deneyler/5A/TEKRAR.md) · [T41–T80 CPU tekrarı](deneyler/seriler/TEKRAR.md) · [T81–T100 CPU tekrarı](deneyler/AVUL02/README.md)
- [Tüm deneyler](arsiv/README.md) · [T1000’e kadar adres düzeni ve yeni kayıt ekleme](arsiv/KILAVUZ.md) · [Kaynak veri](arsiv/veri/)
- [Bölüm 1 · Önceki README, 000–006, S03, S04-D ve 5A](BOLUM_1.md) · [v1.0.0 sürüm notları](RELEASES/v1.0.0.md) · [Lisans](LICENSE.md) · [Atıf](CITATION.cff)

Depo kodu, yöntemleri ve ölçümleri içerir. Öğrenci ağırlıkları ve yerel çalışma kayıtları yayımlanmaz.
