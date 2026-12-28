# T41–T80 · Açık kayıtlardan CPU deneyi

T41–T50, ilk araştırmanın S01–S10 kayıtlarına verilen arama karşılıklarıdır. Dört blok da 5A serisinde korunan sekiz T28 öğrencisinin kopyalarıyla çalışır. Bloklar birbirinden bağımsız çalıştırılabilir. Her on adımın sonunda ayrı bir deney kaydı oluşur.

## Kayıtlı sayıları kontrol et

Depo kökünde çalıştırın. Bu denetim Linux, Python 3 ve GNU sha256sum ile kaynak özetlerini, kayıt zincirlerini ve ölçümleri kontrol eder. Öğrenci üretmez.

```sh
S=deneyler/seriler
for d in T41-T50 T51-T60 T61-T70 T71-T80
do
  (cd "$S/$d" && sha256sum --quiet -c SHA256SUMS) || exit 1
done
python3 -B "$S/T41-T50/say.py" "$S/T41-T50/results"
python3 -B "$S/T51-T60/karar.py" "$S/T51-T60/sonuclar"
python3 -B "$S/T61-T70/karar70.py" "$S/T61-T70/sonuclar"
python3 -B "$S/T71-T80/plan80.py" "$S/T71-T80/sonuclar"
```

## Deneyleri yeniden çalıştır

Linux, Python 3.12, NumPy, SciPy, GCC ve UBSan gerekir. GPU gerekmez. Yalnız güvendiğiniz kaynak dosyalarıyla çalışın. Python denetimlerini açık bırakın. Dosya sonlarının LF olarak korunması özetlerin eşleşmesini sağlar.

1. [5A tekrar kılavuzuna](../5A/TEKRAR.md) göre T40'a kadar çalıştırın. Aşağıdaki ilk komut herkese açık başlangıç modelini indirir. Daha önce ürettiğiniz klasör varsa ilk komutu atlayın.
2. İkinci komuta 5A çıktısını ve henüz bulunmayan ayrı bir klasörün yolunu verin. Yerel öğrenci kayıtları bu klasörlerde kalır. Çalışma klasörünü yayımlamayın.

```sh
python3 -B deneyler/5A/reproduce.py --out ../avul-5a --through 40
python3 -B deneyler/seriler/hazirla.py ../avul-5a ../avul-yerel --calistir tumu
```

**Yalnız bir blok** için ikinci komuttaki `tumu` yerine `41`, `51`, `61` veya `71` yazın. Her hazırlıkta yeni bir hedef adı kullanın. T41–T50 özgün yürütücüsünde altı süreç kullanır. T51 ve sonrası varsayılan dört işçiyle başlar. Örneğin `--isci 2` ile sınırlandırabilirsiniz.

`--calistir` seçeneği olmadan hazırlık tamamlanır ve deney başlamaz. Hazırlanmış bir klasörde daha sonra yalnız son bloğu başlatmak için depo kökünde şu komutlar çalışır.

```sh
W="$(cd ../avul-yerel && pwd)"
T70="$W/T61-T70" python3 -B "$W/T71-T80/chain80.py" "$W/T71-T80/yeni" 4
python3 -B "$W/T71-T80/plan80.py" "$W/T71-T80/yeni"
```

## Çıktıyı yorumla

- Yeni kayıtlar her bloğun `yeni` klasörüne yazılır. İlk blok S01–S10, diğerleri T51–T80 adlarını kullanır. Var olan sonuçların üzerine yazılmaz. Süreler, CPU eşikleri ve bunlara bağlı dosya özetleri makineye göre değişebilir.
- S01'den kişisel öğrenci dosyalarının özetleri çıkarıldı. S02–S10 ölçümleri aynı kaldı, zincirdeki önceki kayıt özetleri yeniden hesaplandı. [Kaynak eşlemesi](T41-T50/KAYNAK.json) iki S10 özetini gösterir. Arşivlenmiş T51 özgün S10'u, yerelde yeni üretilen T51 ise dağıtılan açık S10'u kaynak gösterir.
- Her blok bir önceki bloğun sabit başvuru kayıtlarını kullanır. Önceki bloğun az önce ölçülen makineye bağlı süreleri sonraki bloğun başlangıcını değiştirmez. T61 özgün T60 kaydını, T71 özgün T70 kaydını doğrular.
- 5A'nın korunan öğrencileri, QHM 110 yardımcısı ve yayımlanan sonuçlar yerelde ayrı kopyalara alınır. Bu işlem özgün paketlerdeki özel arşiv hazırlığını gerektirmez.
