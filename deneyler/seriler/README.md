# T40 sonrasını incelemek

[Ana sayfa](../../README.md) · [T01–T170 dizini](../../arsiv/README.md) · [Özgün T40 karşılaştırması](../5A/SONUC.md)

Her satırda önce raporu, ardından yöntemi ve sayıları açabilirsiniz. Toplam 130 aşama bulunur. T41–T50, özgün S01–S10 adlarıyla eşleşir.

| Araştırma | Yöntem | Ölçüm | Sonuç |
|---|---|---|---|
| [T41–T50](T41-T50/SONUC.md) | [T37 ve QHM](T41-T50/hybrid.py) | [S01–S10](T41-T50/results/) | Eşleşen 12 akışta ortanca kalıcı geri dönüş süresi 184 seçimden 32’ye indi. Yanlış çağrılar sürdü. |
| [T51–T60](T51-T60/SONUC.md) | [İki yönlü yedek](T51-T60/motor.py) | [Kayıtlar](T51-T60/sonuclar/) | Ters ilişkiyi korumanın ilk kararlarda bedeli oldu. |
| [T61–T70](T61-T70/SONUC.md) | [Güven](T61-T70/guven.py) | [Kayıtlar](T61-T70/sonuclar/) | Altı koşul ilk 128 seçimde kaçtı. |
| [T71–T80](T71-T80/SONUC.md) | [Keşif](T71-T80/loop80.py) | [Kayıtlar](T71-T80/sonuclar/) | İç sinyallerin ayrı katkısı açıklığa kavuşmadı. |
| [T81–T90](T81-T90/SONUC.md) | [AVUL 0.2](../AVUL02/AVUL02/avul02.py) | [Kayıtlar](T81-T90/sonuclar/) | 22/22 koşul, sekiz öğrenci. |
| [T91–T100](T91-T100/SONUC.md) | [Hafıza ve ağ seçimi](../AVUL02/scheduler100.py) | [Kayıtlar](T91-T100/sonuclar/) | 11/20 koşul, T90 korundu. |
| [T101–T110](T101-T110/SONUC.md) | [AVUL 0.3](T101-T110/kod/seri.py) | [Kayıtlar](T101-T110/sonuclar/) | 14/15. Sesi 32 örnek kaydırınca performans düştü. |
| [T111–T120](T111-T120/SONUC.md) | [Duyu hattı](T111-T120/kod/hat.py) | [Kayıtlar](T111-T120/sonuclar/) | 6/9. Görüntü bütçesi, yeni kişi ve ortak yanıltma açık. |
| [T121–T130](T121-T130/SONUC.md) | [Kendi hatasını sorgulama](T121-T130/kod/sorgu.py) | [Kayıtlar](T121-T130/sonuclar/) | Etkin deneme 2/5 ortamda geçti. |
| [T131–T140](T131-T140/SONUC.md) | [Geçici bellek ve güven](T131-T140/kod/birlesik.py) | [Kayıtlar](T131-T140/sonuclar/) | 4/5. Ödül de yanıltılınca 69/80 sabit kayıt bozuldu. |
| [T141–T150](T141-T150/SONUC.md) | [Bağımsız kanıt ve geçici cevap](T141-T150/kod/seri150.py) | [Kayıtlar](T141-T150/sonuclar/) | 4/6. Seyrek yanıt ve tüm yolların aynı hatayı kopyalaması açık kaldı. |
| [T151–T160](T151-T160/SONUC.md) | [Yaşarken değişen eylem ağı](T151-T160/kod/t160.py) | [Kayıtlar](T151-T160/sonuclar/) | 0/6. 144 ağın tamamında eylem ağırlıkları ve öğrenme hızı değişti. Koruma hedefi kaçtı. |
| [T161–T170](T161-T170/SONUC.md) | [Sağlam anıyı korumayı öğrenme](T161-T170/kod/t170.py) | [Kayıtlar](T161-T170/sonuclar/) | 3/6. Aynı başlangıçlarda hasar 224’ten 119’a indi. Gerçek değişim ve dönüşü izleme de zayıfladı. |

## Ölçümleri eğitim yapmadan doğrula

Depo kökünden Python ve Linux araçlarıyla çalıştırın. Komutlar arşivdeki sayıları, deney sırasını ve karar hesaplarını kontrol eder. Ağ eğitimi ya da aygıt erişimi gerekmez.

```sh
python3 -B arsiv/dizin.py --kontrol
python3 -B deneyler/seriler/kontrol.py
```

[İlk pilotun özgün ve açık kayıt özetleri](T41-T50/KAYNAK.json) ayrı tutulur. S01’de yalnız yayımlanan kaynakların özetleri kaldığı için S02–S10 bağlantıları yeniden hesaplandı. T51 eski pilotun özgün özetini taşıyor. T60 ile T61, T70 ile T71 ve T80 ile AVUL 0.2 başlangıcı da karşılaştırılır. T81–T100 kamu kayıtlarında eğitim durumları ve yerel dosya listeleri bulunmaz. T81–T100 için karar hesaplarını yeniden üretecek ölçüler saklandı.

## Deneyleri tekrarla

[5A başlangıçlarını üret](../5A/TEKRAR.md) · [T41–T80’i çalıştır](TEKRAR.md) · [T81–T100’ü çalıştır](../AVUL02/README.md)

Yayın denetiminde daha önce üretilmiş 5A kayıtlarıyla S01–S10 ölçümleri yeniden elde edildi. T51–T80 için kayıtlı sonuçlar denetlendi ve her onluk gruptan kısa bir işlemci denemesi yapıldı. T81–T100 tekrarında 144 öğrenci kaydının açılmış içeriği özgün kayıtlarla aynı çıktı. Tüm seri bu yayın sırasında sıfırdan yeniden eğitilmedi. CPU süreleri donanıma ve yüke göre değişebilir.

### T101–T140 için CPU tekrarı

[T101](T101-T110/SONUC.md#tekrar) yerel bir T90 tekrarıyla başlar. T111 ve T112 ile T125 ve T126 yerelde üretilen T110 öğrencilerini kullanır. [T113 sonrası duyu galerisi](T111-T120/SONUC.md#cpu-ile-tekrar) açık kaynaklardan ayrı kurulabilir. [T129–T130](T121-T130/SONUC.md) ve [T138–T140](T131-T140/SONUC.md#tekrar) aynı galeriyi kullanır. Bu komutlarla oluşan çalışma kayıtlarını depoya göndermeyin.

Önceki T90 kabulü sürüyor. T130 ve T140 farklı deney tasarımları kullandığı için 2/5 ile 4/5 basit bir performans değişimi olarak yorumlanamaz.

### T141–T170 için CPU tekrarı

Önce [T150](T141-T150/SONUC.md), ardından [T160](T151-T160/SONUC.md) ve [T170](T161-T170/SONUC.md) adımlarını izleyin. Her seri için plan, toplu ölçümler, kaynak kodu ve tekrar komutu ayrı klasörde. Gerekli yerel girdiler ve üretim sırası ilgili raporda açıklanıyor.

T160’ın kendi sınamasında 215 sabit adres en az bir kez yanlış okundu. T170 karşılaştırmasında T160 aynı 24 yeni başlangıçta tekrar çalıştırıldı ve 224 adres yanlış okundu. T170’in 119 hasarıyla karşılaştırılacak sayı 224’tür.

[5A ve AVUL](../../LICENSE.md) · [QHM kaynak lisansı](T51-T60/uyku/LICENSE.md) · [Dibekgöz kaynak lisansı](../AVUL02/AVUL02/lisans/DIBEKGOZ_LICENSE.md)
