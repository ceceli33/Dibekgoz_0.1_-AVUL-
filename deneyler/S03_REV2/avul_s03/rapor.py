"""AVUL S03 · Türkçe rapor, eşleştirilmiş CSV ve kimliksiz özet."""
import json

import numpy as np


def _y(x, b=1):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x * 100:.{b}f}".replace(".", ",")
    return str(x)


def _ci(c):
    if not c or c[0] is None:
        return "—"
    return f"[{_y(c[0])} ; {_y(c[1])}]"


def uret(sonuc, tani, maliyet, vb, eslik, ortam, run_id, kollar, tohumlar):
    L = [f"# AVUL S03 · Koşu raporu `{run_id}`", ""]
    L.append(f"Donanım: {ortam.get('gpu', 'GPU yok')} · arka uç {ortam.get('arka')} · Python {ortam.get('python')} · NumPy {ortam.get('numpy')}"
             + (f" · PyTorch {ortam.get('torch')}" if ortam.get("torch") else ""))
    L.append("")
    L.append("Bu rapor otomatik üretildi. Kararlar karar.json içindeki önceden kilitli kurallardan gelir. Hiçbir yüzde hedeflenmedi.")
    L.append("")
    # Veri
    L.append("## 1 · Veri ve sınav")
    L.append(f"Kaynak SHA-256 `{vb['kaynak_sha256'][:16]}…` · S02 ile aynı: **{'evet' if vb['kaynak_ayni'] else 'HAYIR, yeni sürüm'}**")
    for kip in ("kok_ek", "kok"):
        g = vb[kip]
        L.append(f"- {kip}: {g['aday']} aday başlık, {g['sozcuk']} birim, {g['egitim_tanim']} eğitim tanımı, {g['sinav']} anlam sınavı sorusu "
                 f"({g['sinav_tam_bilinen']} tamamen bilinen), {g['gelistirme']} geliştirme, {g['yeni_baslik']} yeni başlık, ek birimi {g['ek_birimi']}.")
    ds = vb.get("dunya_sinav", {})
    L.append(f"- Üç dünya sınavı aileleri (grup): {json.dumps(ds.get('aile', {}), ensure_ascii=False)} · üretimde elenen: {json.dumps(ds.get('sorun', {}), ensure_ascii=False)}")
    L.append(f"- Sızıntı denetimi: `{json.dumps(vb.get('sizinti', {}), ensure_ascii=False)[:900]}`")
    L.append("")
    # Rakip
    r = sonuc.get("rakip") or {}
    for kip in ("kok_ek","kok"):
        kap = vb["sizinti"]["D2_sinav_"+kip]
        L.append(f"D2 {kip} kapsamında {kap['grup']} grubun {kap['birlikte_mumkun']} tanesinde bütün girdiler biliniyor ve üç cevap havuzda. Her grup paydada kaldı.")
    L.append("## 2 · Geliştirme bölümünde rakip kilidi")
    L.append(f"Seçilen en güçlü basit rakip: **{r.get('rakip')}** · geliştirme (D2 grup, madde, anlam ilk cevap): {json.dumps(r.get('gelistirme', {}))}")
    L.append("")
    # Ana
    L.append("## 3 · Ana sonuç · D2 üç dünyanın üçü de ilk seferde doğru")
    L.append("| Kol | Tohum başına tam grup / grup | Ortalama | Yalnız soru (kestirme) | Girdi kopyası | Üç cevap aynı |")
    L.append("|---|---|---:|---:|---:|---:|")
    csv = ["kol,tohum,aile,grup_sayisi,tam_grup,madde_dogruluk,kopya,sabit_cevap"]
    for ad in kollar:
        d = sonuc["D"].get(ad, {})
        if "D2" not in d:
            continue
        g = d["D2"]["grup"]
        L.append(f"| {ad} | " + " · ".join(f"{int(np.sum(x))}/{len(x)}" for x in g) + f" | {_y(float(np.mean([np.mean(x) for x in g])), 2)} | "
                 f"{_y(float(np.mean([np.mean(x) for x in d['D2']['yalniz_soru_grup']])), 2)} | {_y(float(np.mean([np.mean(x) for x in d['D2']['kopya']])))} | "
                 f"{_y(float(np.mean([np.mean(x) for x in d['D2']['sabit']])))} |")
        for f, v in d.items():
            if f.startswith("_"):
                continue
            for t, (gg, mm, kk, ss) in zip(tohumlar[ad], zip(v["grup"], v["madde"], v["kopya"], v["sabit"])):
                csv.append(f"{ad},{t},{f},{len(gg)},{int(np.sum(gg))},{np.mean(mm):.6f},{np.mean(kk):.6f},{np.mean(ss):.6f}")
    L.append("")
    L.append("### D2 kapsam denetimi")
    L.append("Üç cevabı havuzda ve bütün girdileri bilinen gruplar ayrı gösterilir. Ana karar yukarıdaki bütün grupları kullanır.")
    L.append("")
    L.append("| Kol | Cevaplanabilir gruplarda doğru sayısı / kapsam | Tüm gruplar |")
    L.append("|---|---|---:|")
    for ad in kollar:
        cap = sonuc["D"][ad]["_D2_kapsam"]
        oran = " · ".join(str(n) + "/" + str(cap["uygun"]) for n in cap["dogru"]) if cap["uygun"] else "Hesaplanamadı"
        L.append(f"| {ad} | {oran} | {cap['tum']} |")
    L.append("")
    k = sonuc.get("kiyas", {})
    if "ana" in k:
        a = k["ana"]
        L.append(f"**Ana kıyas** S03_ANA − {a['rakip']}: fark {_y(a['fark'], 2)} yüzde puan, %95 {_ci(a['ci'])}, tohum farkları "
                 f"{', '.join(_y(x, 2) for x in a['tohum_fark'])} · **KARAR: {a['karar']}**")
    else:
        L.append("**Ana kıyas hesaplanamadı** (gerekli kollardan biri eksik).")
    if sonuc.get("hepsi_sifir"):
        L.append("")
        L.append("Birincil paneldeki bütün kollar D2'de sıfır tam grup aldı. Görev bu koşulda başarısızdır; mekanizma kararları yorumlanmaz.")
    L.append("")
    ks = sonuc.get("kestirme")
    if ks:
        t = ks["tablo"]
        L.append("**Kolay kestirmeler** (dış denetim, D2 tam grup / grup): " + ", ".join(f"{k_} {t[k_].get('D2', {}).get('tam_grup', '—')}/{t[k_].get('D2', {}).get('grup', '—')}" for k_ in ("ortalama", "siklik", ks["en_iyi_konum"])) + f". {ks['not_']}")
        L.append("")
    L.append("## 4 · Ailelere göre (tohum ortalaması: madde doğruluğu / tam grup)")
    aileler = ["D1", "D2", "D3", "D4", "TERS", "GECIKME", "BAGLAC", "KALIP", "AKTARIM"]
    L.append("| Kol | " + " | ".join(aileler) + " | C_SORU madde |")
    L.append("|---|" + "---|" * (len(aileler) + 1))
    for ad in kollar:
        d = sonuc["D"].get(ad, {})
        h = []
        for f in aileler:
            if f in d:
                h.append(f"{_y(float(np.mean([np.mean(x) for x in d[f]['madde']])))} / {_y(float(np.mean([np.mean(x) for x in d[f]['grup']])))}")
            else:
                h.append("—")
        cs = [x for x in d.get("_C_SORU_madde", []) if x is not None]
        L.append(f"| {ad} | " + " | ".join(h) + f" | {_y(float(np.mean(cs))) if cs else '—'} |")
    L.append("")
    L.append("## 5 · Eşleştirilmiş kıyaslar (D2 tam grup, yüzde puan, %95 grup önyükleme)")
    L.append("| Kıyas | Fark | %95 | Pozitif tohum | Not |")
    L.append("|---|---:|---|---:|---|")
    for ad, v in k.items():
        if ad == "ana":
            continue
        L.append(f"| {ad} | {_y(v['fark'], 2)} | {_ci(v['ci'])} | {v['pozitif_tohum']}/{len(v['tohum_fark'])} | {v.get('karar', '')} |")
    L.append("")
    # Tanı
    L.append("## 6 · Mekanizma tanısı (Paket D, müdahaleler yalnız tanıdır)")
    for ad, t in tani.items():
        if not t["tohum"]:
            continue
        o = t["tohum"][0]
        L.append(f"### {ad} (ilk tohum, {o.get('cift')} eş çift, tabanda doğru {o.get('taban_dogru_a')})")
        L.append("| Müdahale | Karar değişimi | Eş dünyaya geçiş | Ortalama kayma | %95 | Doğru | En büyük çıkış farkı |")
        L.append("|---|---:|---:|---:|---|---:|---:|")
        for m, v in o.items():
            if isinstance(v, dict) and "degisim" in v:
                kc = v["kayma_ci"]
                kcs = "—" if kc[0] is None else f"[{kc[0]:.4f} ; {kc[1]:.4f}]"
                ok = "—" if v["ortalama_kayma"] is None else f"{v['ortalama_kayma']:.4f}"
                L.append(f"| {m} | {_y(v['degisim'])} | {v['es_yonune_gecis']} | {ok} | {kcs} | {v['dogru']} | {v['en_buyuk_fark']:.2e} |")
        if t.get("karar"):
            L.append("")
            if ad == "S03_ANA":
                L.append(f"Koşul 1 (mutlak alt sınır ve ana kıyas) **{t['karar']['kosul1']}**. Mekanizma **{t['karar']['mekanizma']}**.")
            L.append(f"Koşul 2 (içerik taşınınca beklenen yön ve geri dönüş): **{t['karar']['kosul2']}** · Koşul 3 (ilgisiz müdahaleden güçlü): **{t['karar']['kosul3']}** · "
                     f"geri koymada en büyük fark {t['karar']['geri_en_buyuk_fark']:.2e}")
        if "yayilim" in o and isinstance(o["yayilim"], dict) and "ilgili" in o["yayilim"]:
            L.append("")
            L.append("Paket B · gönderici bölgeden çizge uzaklığına göre durum farkı (tur 0 → son). İlgili = eş dünya içeriği, ilgisiz = aynı büyüklükte rastgele.")
            for tur_ad in ("ilgili", "ilgisiz"):
                L.append(f"- {tur_ad}: " + "; ".join(f"uzaklık {u}: " + " → ".join(f"{x:.3f}" for x in v) for u, v in o["yayilim"][tur_ad].items()))
                L.append(f"  merkez seçim değişimi (L1, tur tur): {o['yayilim'][tur_ad + '_merkez_secim_degisimi']}")
        L.append("")
    if sonuc.get("iz_ornekleri"):
        L.append(f"İz örnekleri (kural: {sonuc['iz_ornekleri']['kural']}): {json.dumps(sonuc['iz_ornekleri']['secim'])}. Yoksa yok yazılır.")
        L.append("")
    # Tur kullanımı
    L.append("## 7 · Paket C · ailelere göre beklenen tur (S03 kolları)")
    for ad in kollar:
        tt = sonuc["D"].get(ad, {}).get("_tur")
        if tt and ad.startswith("S03"):
            L.append(f"- {ad}: " + ", ".join(f"{f} {np.mean([x.get(f, np.nan) for x in tt]):.2f}" for f in ["D1", "D2", "D3", "D4", "GECIKME"]))
    L.append("")
    # Anlam
    L.append("## 8 · Anlam sınavı (bilinmeyen ve havuz dışı başarısız)")
    L.append("| Kol | Küme | İlk cevap | İlk 10 | Ortanca sıra | MRR | Kapsam | Girdi kopyası |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for ad in kollar:
        for kume, sat in sonuc["anlam"].get(ad, {}).items():
            n = sat[0]["n"]
            if not n:
                L.append(f"| {ad} | {kume} | Veri yok | — | — | — | — | — |")
                continue
            L.append(f"| {ad} | {kume} | {' · '.join(str(s['ilk']) for s in sat)} / {n} | {' · '.join(str(s['ilk10']) for s in sat)} | "
                     f"{np.mean([s['ortanca'] for s in sat]):.0f} | {np.mean([s['mrr'] for s in sat]):.4f} | {_y(sat[0]['kapsam'])} | {_y(float(np.mean([s['kopya'] for s in sat])))} |")
    L.append("")
    # Maliyet
    L.append("## 9 · Maliyet (ölçülen; enerji ölçülemedi)")
    L.append("| Kol·tohum | Parametre | Sözcüksüz | Disk bayt | Eğitim adımı | Eğitim süresi s | Sınav ms/örnek | GPU tepe MB |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k_, v in maliyet.items():
        mm = v.get("maliyet", {})
        L.append(f"| {k_} | {v.get('parametre')} | {v.get('parametre_sozcuksuz')} | {v.get('disk_bayt')} | {mm.get('adim', '—')} | "
                 f"{v.get('duvar_s', 0):.1f} | {v.get('sinav_ornek_ms', 0):.3f} | {v.get('gpu_tepe_bellek_mb', '—')} |")
    L.append("")
    L.append("Etkin bölge sayısı, açık olup kullanılmayan bölgeler ve tek yola kapanma tani.npz ve tani.json içinde ayrıca durur. Zaman ve etkin bağ azalması enerji tasarrufu sayılmaz. Güç ölçülmedi: **enerji ölçülemedi**.")
    if eslik:
        L.append("")
        L.append(f"Arka uç eşliği: {json.dumps(eslik)}")
    L.append("")
    L.append("## 10 · Sınırlar")
    L.append("- Sözlük tek başına ilişki bileşimini öğretmeyebilir. Sıfır sonuç geçerli bir olumsuz sonuçtur.")
    L.append("- Tohumlar aynı sözlük dökümünden gelir; bağımsız birim dünya grubudur. Dört tohum dar bir örneklemdir.")
    L.append("- Üç dünya maddeleri programla üretildi ve sembolik olarak denetlendi. İnsan gözden geçirmesi bu koşuda yapılmadı.")
    L.append("- Müdahaleler yalnız tanıdır, asıl sınav cevabını değiştirmez. Rastgele bozmaya duyarlılık tek başına anlamsal kullanım kanıtı değildir.")
    ozet = dict(run_id=run_id, ana=k.get("ana"), hepsi_sifir=sonuc.get("hepsi_sifir"), rakip=r.get("rakip"),
                d2={ad: [int(np.sum(x)) for x in sonuc["D"][ad]["D2"]["grup"]] for ad in kollar if "D2" in sonuc["D"].get(ad, {})})
    return "\n".join(L) + "\n", "\n".join(csv) + "\n", ozet
