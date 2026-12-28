# T40 sonrasını incelemek

[Ana sayfa](../../README.md) · [T01–T100 dizini](../../arsiv/README.md) · [Özgün T40 karşılaştırması](../5A/SONUC.md)

Her satırda önce raporu, ardından yöntemi ve sayıları açabilirsiniz. Toplam 60 aşama bulunur. T41–T50, özgün S01–S10 adlarıyla eşleşir.

| Araştırma | Yöntem | Ölçüm | Sonuç |
|---|---|---|---|
| [T41–T50](T41-T50/SONUC.md) | [T37 ve QHM](T41-T50/hybrid.py) | [S01–S10](T41-T50/results/) | Eşleşen 12 akışta ortanca kalıcı geri dönüş süresi 184 seçimden 32’ye indi. Yanlış çağrılar sürdü. |
| [T51–T60](T51-T60/SONUC.md) | [İki yönlü yedek](T51-T60/motor.py) | [Kayıtlar](T51-T60/sonuclar/) | Ters ilişkiyi korumanın ilk kararlarda bedeli oldu. |
| [T61–T70](T61-T70/SONUC.md) | [Güven](T61-T70/guven.py) | [Kayıtlar](T61-T70/sonuclar/) | Altı koşul ilk 128 seçimde kaçtı. |
| [T71–T80](T71-T80/SONUC.md) | [Keşif](T71-T80/loop80.py) | [Kayıtlar](T71-T80/sonuclar/) | İç sinyallerin ayrı katkısı açıklığa kavuşmadı. |
| [T81–T90](T81-T90/SONUC.md) | [AVUL 0.2](../AVUL02/AVUL02/avul02.py) | [Kayıtlar](T81-T90/sonuclar/) | 22/22 koşul, sekiz öğrenci. |
| [T91–T100](T91-T100/SONUC.md) | [Hafıza ve ağ seçimi](../AVUL02/scheduler100.py) | [Kayıtlar](T91-T100/sonuclar/) | 11/20 koşul, T90 korundu. |

## Ölçümleri eğitim yapmadan doğrula

Depo kökünden Python ve Linux araçlarıyla çalıştırın. Komutlar arşivdeki sayıları, deney sırasını ve karar hesaplarını kontrol eder. Ağ eğitimi ya da aygıt erişimi gerekmez.

```sh
python3 -B arsiv/dizin.py --kontrol
python3 -B deneyler/seriler/kontrol.py
```

[İlk pilotun özgün ve açık kayıt özetleri](T41-T50/KAYNAK.json) ayrı tutulur. S01’de yalnız yayımlanan kaynakların özetleri kaldığı için S02–S10 bağlantıları yeniden hesaplandı. T51 eski pilotun özgün özetini taşıyor. T60 ile T61, T70 ile T71 ve T80 ile AVUL 0.2 başlangıcı da karşılaştırılır. T81–T100 kamu kayıtlarında eğitim durumları ve yerel dosya listeleri bulunmaz. Son iki seri için karar hesaplarını yeniden üretecek ölçüler saklandı.

## Deneyleri tekrarla

[5A başlangıçlarını üret](../5A/TEKRAR.md) · [T41–T80’i çalıştır](TEKRAR.md) · [T81–T100’ü çalıştır](../AVUL02/README.md)

Yayın denetiminde daha önce üretilmiş 5A kayıtlarıyla S01–S10 ölçümleri yeniden elde edildi. T51–T80 için kayıtlı sonuçlar denetlendi ve her onluk gruptan kısa bir işlemci denemesi yapıldı. T81–T100 tekrarında 144 öğrenci kaydının açılmış içeriği özgün kayıtlarla aynı çıktı. Tüm seri bu yayın sırasında sıfırdan yeniden eğitilmedi. CPU süreleri donanıma ve yüke göre değişebilir.

[5A ve AVUL](../../LICENSE.md) · [QHM kaynak lisansı](T51-T60/uyku/LICENSE.md) · [Dibekgöz kaynak lisansı](../AVUL02/AVUL02/lisans/DIBEKGOZ_LICENSE.md)
