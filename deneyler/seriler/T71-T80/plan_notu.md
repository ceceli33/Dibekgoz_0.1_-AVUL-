# T80 kararını okuma kılavuzu

Karar kuralları koşudan önce plan80.py içinde sabitlendi. Bu metin sonuçlar çıktıktan sonra aynı kuralları açıklamak için hazırlandı. Deney bir araştırma adayı seçer, kabul edilmiş öğrenciyi değiştirecek bir yazma işlemi içermez.

**A ve B ayrı ayrı** 23 koşul içerir. İlk 14 koşul iki görevde incelenir. Karma görevde gerçek su oranı, musluk görevinde değişim sonrası beklenen su karşılaştırılır. Her görevde T70, en yüksek puan, fark ve yaş kuralı, sabit rastgele keşif karşısında en az 0,30 puan kazanç aranır. İç bağlar kapalı ve çıkışı sabit sürümlerin her birine karşı en az 0,10 puan gerekir. Ayrıca en yüksek puana karşı en az 6/8 öğrencide kazanım aranır.

Kalan dokuz koşul karma görevde özgün tabana ve sabit karşılaştırıcıya karşı birer puandan fazla gerilememe, önceki beceri ve sabit düzende T70'e göre birer puandan fazla gerilememe, gerçek dönüşün ilk 128 adımında T70'e göre bir puandan fazla gerilememe, en az altı doğru erken dönüş, karma görevde en yüksek puanlı sürüme göre Brier artışının 0,003'ü aşmaması ve CPU oranının 1,25'i aşmaması, ek kayıt metninin 1.024 baytı aşmamasıdır.

**İki ek koşul** T78'de hiç dönmeyen kural ve kısa yanıltma için ayrı ayrı uygulanır. Son bölümde en çok bir öğrencide kalıcı açılma görülebilir. Toplam 48 koşulun hepsi geçilirse ileri inceleme adayı seçilir.

**Sınır.** Bu eşikler araştırmacı tercihidir. CPU ölçüsü, işçi sayısına ve sistem yüküne duyarlıdır. T70'in önceki 34 koşulundan ayrı sorular soruldu. 29/48 ile 28/34'ü bir ilerleme yüzdesi gibi karşılaştırmayın.
