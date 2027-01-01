# Araştırma kaydı ve atıf

**Mustafa Akbaş · AkbasCore AI · AVUL M16-C · 1 Ocak 2027**

Mustafa Akbaş, AVUL projesinin araştırma yönünü, tek merkezi motor ilkesini, kaynak sınırını ve M16-C’nin hedeflerini belirledi. Deney, G4 doğruluğunu M14-C hızında elde etmeyi ve özellikle doğrusal B ailesindeki kaybı azaltmayı amaçladı. Bu kayıt, deneyi ve kabul edilmeyen adayı birlikte belgeler. Yazılım geliştirme, deney yürütme, denetim ve belgelemede yapay zekâ desteği kullanıldı. Önceki çalışmalarda Claude ve K3.1 Pro ile ayrı kollar araştırıldı. G4’ün dört gruplu bellek okuması Claude M12-A hattına dayanır. Burada o çalışmanın elle ayarlanan ileti tavanı kullanılmadı.

Önerilen atıf — Akbaş, M. (2027, 1 Ocak). *AVUL M16-C · Dört gruplu bellekte bağlantı yenileme* [Araştırma yazılımı ve deney kaydı]. AkbasCore AI. GitHub. [Sürüm dizini](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/main/deneyler/M16_C).

[Bu deneye ait CITATION.cff](CITATION.cff) · [BibTeX](ATIF.bib) · [Depo lisansının kopyası](LICENSE.md)

## Hangi sürüm incelendi?

Atıf yaparken GitHub’daki dosya görünümünde `y` tuşuyla kalıcı bağlantıya geçin. Bağlantıdaki 40 haneli Git kimliğini atfa ekleyin. Bir klondaki ilgili son değişiklik şu komutla görülebilir.

```bash
git log -1 --format="%H %cI %s" -- deneyler/M16_C
```

İlk yayın kaydının commit iletisi, herkese açık ZIP dosyasının ve içerik listesinin SHA-256 özetlerini içerir. Arşiv özetini, ZIP’i açmadan önce indirme dizininde kontrol edebilirsiniz.

```bash
sha256sum AVUL_M16_C_CPU.zip
```

ZIP içindeki `M16_C` dizininde aşağıdaki komutlar listenin özetini ve tüm kayıtlı dosyaları denetler. Aynı listeyi `python -B sayim.py` de okur. Önce liste özetini GitHub kaydındaki değerle karşılaştırın.

```bash
sha256sum SHA256SUMS
sha256sum -c SHA256SUMS
```

İçerik özeti, aynı baytların sonradan karşılaştırılmasına yarar. GitHub’daki hesap, sunucu zamanı ve Git geçmişi yayın izini oluşturur. Bu kayıt kendi başına resmî tescil, nitelikli zaman damgası veya bağımsız bilimsel doğrulama sağlamaz.

## Paylaşım kapsamı

- Paket, eğitim ve çıkarım kaynaklarını, sentetik veri üretimini, değerlendirme kodunu ve sonuçları içerir. Özgün çalışma alanı, özel arşivler ve eğitimden çıkan ağırlıklar paketin dışındadır.
- [Kabul şartnamesi](KABUL.md) özgün sürümün baytlarını korur. [Kayıt dosyası](sonuc/kayit.json) şartname, özel deney arşivi, model arşivi ve 100. tur kaydının SHA-256 özetlerini içerir. Özel dosyalara erişmeden bunların içeriği doğrulanamaz. Bu yayın, geçmişteki planlama zamanının bağımsız kanıtı olarak kullanılamaz.
- [Sentetik arşiv](kod/arsiv.npz), önceki 672 görev için 64’er ızgara indisi ve tam sayı yanıt içerir. Üretici bunları tam tekrarları elemek için kullanır. Öğrenci bu arşivi okumaz. [Blok tablosu](sonuc/blok.csv) her ailedeki üç tohumun doğru sayılarını ve eşli yeniden örnekleme için gereken toplamları içerir. Her blok 384 yanıtı, O ailesinde 768 yanıtı özetler. İki görünüm ve bozuk giriş için gereken ortak sayımlar `kayit.json` içindeki `B_totals` alanındadır. Tekil tahminler ve yanıt düzeyindeki doğruluk işaretleri yayın paketinde yer almaz.
- Özgün koşuda plan gereği karşılaştırıcıların 12 ağırlık takımı yeniden kullanıldı. Dağıtımdaki tekrar komutu 21 sabit adım eğitimini de sıfırdan yapar. Yayın hazırlığındaki aynı ortam tekrarında 21 dosyanın tamamı özgün ağırlık dosyalarıyla bayt düzeyinde eşleşti. 1.741.824 sabit adım tahmininin tamamında doğru/yanlış sonucu aynı çıktı. Bu denetim, dışarıdan bir laboratuvarın tekrarı sayılmaz.
- Süreli deneyde 21 eğitim ayrı yürütüldü. `--sure` yerel CPU süresini esas aldığı için sayılar aynı donanımda bile değişebilir. Her iki bütçede de sınav kayıtları artık açıktır.

## On iki kararın özeti

| Madde | Sonuç | Ölçüt |
|---|---|---|
| 1 | Geçti | Özgün bütünlük ve kaynak incelemesi. Arşivden aktarıldı. |
| 2 | Kaldı | B’de G4’e göre −3,84 puan. |
| 3 | Kaldı | B’de M15-C’ye göre +4,28 puan. Eşik +5 puandı. |
| 4 | Kaldı | Bozuk ve çeldiricili B için ortak koşul sağlanmadı. |
| 5 | Kaldı | Üç giriş koşulunda G4’ü yakalama şartı sağlanmadı. |
| 6 | Geçti | B dışındaki her ailede temiz kayıp en çok 1 puan. |
| 7 | Geçti | İlk ölçümde 64’lü medyan ve p95 M14-C’yi aşmadı. |
| 8 | Geçti | Süreli koşuda üç zorunlu karşılaştırıcıya karşı üç ölçüt de sağlandı. |
| 9 | Kaldı | Her tur yenilemeye göre temiz fark −0,91 puan. Sınır −0,5 puandı. |
| 10 | Kaldı | B’de iki görünümde birden doğru yanıtlama G4’e yetişmedi. |
| 11 | Kaldı | Temiz doğru yanıtları tek hataya karşı koruma şartı sağlanmadı. |
| 12 | Kaldı | 64/64 doğru görev sayısı sıfır. |
