# T51–60 · deneme öncesi seçim

T40'ta korunan sekiz T28 öğrencisi değişmeyecek. Önceki S10 birleşimi fusion kıyasıdır. Bu paket resmi T50 sürümü varsaymaz. Tek öğrenciyle görülen yanlış hatırlama nedeniyle hızlı joint (24 yeni gözlem, eşik 6) yanında strict (64 yeni gözlem, eşik 18) seçildi. İkinci gruba bakarak aday değiştirme yok. Diğer yeni kollar strict'ten tek mekanizma çıkarır veya değiştirir. Bu yerel plan bir dış ön kayıt değildir.

- T51 kaynak, arşiv zinciri ve T28.
- T52 QHM100 C gölge deneyi. T53 her iki adayda kırmızı takım ve strict için ek uyuyan sigmoid hesaplayan kontrol.
- T54 kural döner, çocuk ve oy katkısı. T55 yokluk ve ters kural. T56 A, boş, ters A, boş, A. T57 karma görev ve parçalar. T58 eski ve zayıf ipuçları.
- T59 iki yeni dünya grubu A ve B. T60 sonuç kapıları. Aynı sekiz öğrenciye yeni akışlar verildiği için 16 bağımsız öğrenci yok.
- T54–59 tohumu 112000001 + aşama × 100000 + grup × 10000 + görev kodu × 100 + öğrenci sırası (0–7). Geliştirme 0, A 1, B 2. Dönüş, yokluk ve ters 0 ile aynı öneki alır. Çift dönüşte ikinci önekten sonrası için tohuma 100 eklenir. Karma 2, prior 3, stable 4, biased 5, weakadditive 6.
- T59 her grupta strict ilk 128 içinde hedefi aynı ağırlık ve rota ile kalıcı döndürmeli (en az 6/8). İlk 128 su ortalaması fusion ve keep'in en çok 1 yüzde puan altında olabilir. Dönmeyen kuralda 3072 sonrasında herhangi bir arşiv etkinleşmesi en çok 1/8 öğrencide olabilir. Ters kuralda son 3072 su ortalaması fusion üstünde en az 2 puan olmalı. Karma görevde öğrenci bazında base ve fixed'in iyisinden en fazla 1 puan geride olmak en az 7/8. Karma ortalama CPU süresi fusion × 1,2'yi aşmamalı. T58 prior ve stable ayrı ayrı ortalamada base kaybı en çok 1 puan. Bütün kapılar birlikte gereklidir. Geçmek bile otomatik terfi vermez.
- Kararlar verildikten sonra seçilen tek sonuç açıklanır. Her 16 kararda 1 keşif. Gerçek hedef yalnız ölçüm kodunda. Sessiz dönem 3073–5120. Dönüş ilk 128 adım ortalaması başarısız öğrencileri de içerir. Uyku süresince eski nöronun çıktısı hesaplanmaz fakat artık işaretleri izlenir. Ölçüm enerjiyi göstermez.
