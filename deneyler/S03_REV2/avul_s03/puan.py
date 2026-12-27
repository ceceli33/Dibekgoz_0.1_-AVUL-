"""AVUL S03 · Bağımsız puanlayıcı.

Yalnız mühürlenmiş tahminleri, dondurulmuş ağırlıkları ve cevap anahtarını okur.
Öğrenciye hiçbir şey geri yazmaz. Kararlar karar.json içindeki önceden
kilitlenmiş kurallarla verilir. Payda sıfırsa ölçü 'hesaplanamadı' olur.
"""
import collections
import hashlib
import json

import numpy as np

BOOT = 10000


def _birim(a):
    return a / np.sqrt((a * a).sum(-1, keepdims=True) + 1e-8)


def siralar(Y, E, aday, hedef):
    """hedef: sözcük kimliği; havuz dışıysa n+1."""
    Ea = _birim(E[aday])
    S = _birim(Y) @ Ea.T
    pos = {int(a): i for i, a in enumerate(aday)}
    n = len(aday)
    r = np.full(len(Y), n + 1, np.int64)
    for i, h in enumerate(hedef):
        j = pos.get(int(h))
        if j is not None:
            s = S[i]
            r[i] = 1 + int((s > s[j]).sum()) + int(((s == s[j]) & (np.arange(n) < j)).sum())
    return r, S


def anlam_olcu(r, ilk, hedef, girdiler, kapsam, n):
    ok = (ilk == hedef) & kapsam
    kop = np.array([int(p) in set(s) for p, s in zip(ilk, girdiler)])
    rr = np.where(kapsam, r, n + 1)
    return dict(n=int(len(r)), ilk=int(ok.sum()), oran=float(ok.mean()) if len(r) else None,
                ilk10=int(((rr <= 10)).sum()), ortanca=float(np.median(rr)) if len(r) else None,
                mrr=float(np.where(rr <= n, 1.0 / rr, 0.0).mean()) if len(r) else None,
                kapsam=float(kapsam.mean()) if len(r) else None, kopya=float(kop.mean()) if len(r) else None)


def bootstrap_fark(xa, xb, tohum=51207, n=BOOT):
    """xa, xb: (tohum, grup). Gruplar birlikte yeniden örneklenir."""
    xa, xb = np.asarray(xa, float), np.asarray(xb, float)
    d = (xa - xb).mean(0)
    G = d.shape[0]
    if G == 0:
        return dict(fark=None, ci=[None, None], tohum_fark=[], pozitif_tohum=0)
    g = np.random.default_rng(tohum)
    idx = g.integers(0, G, (n, G))
    b = d[idx].mean(1)
    tf = (xa - xb).mean(1)
    return dict(fark=float(d.mean()), ci=[float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))],
                tohum_fark=[float(x) for x in tf], pozitif_tohum=int((tf > 0).sum()))


def bootstrap_oran(x, tohum=51207, n=BOOT):
    x = np.asarray(x, float)
    if x.size == 0:
        return dict(oran=None, ci=[None, None])
    m = x.mean(0)
    g = np.random.default_rng(tohum)
    b = m[g.integers(0, len(m), (n, len(m)))].mean(1)
    return dict(oran=float(m.mean()), ci=[float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))])


def d_gruplari(anahtar, ids):
    """grup -> [(sıra, dünya)] ; yalnız üç dünyası da olan gruplar."""
    gr = collections.defaultdict(list)
    for i, k in enumerate(ids):
        a = anahtar[k]
        gr[(a["aile"], a["grup"])].append((i, a["dunya"]))
    return {g: sorted(v, key=lambda x: x[1]) for g, v in gr.items() if len(v) == 3 and {d for _, d in v} == {0, 1, 2}}


def _uygun(a, havuz=None):
    hedef = a["cevap_id"]
    return (hedef >= 3 and not a.get("bilinmeyen", 0)
            and (havuz is None or hedef in havuz))


def d_olcu(ilk, anahtar, ids, girdiler, aday=None):
    """Tüm maddeler paydada. Boş yanıt, bilinmeyen ve havuz dışı hedef başarısız."""
    if len(ids) != len(girdiler) or len(ilk) != len(ids) or len(set(ids)) != len(ids):
        raise ValueError("Dünya tahminleri ile girdi kimlikleri eşleşmiyor")
    gr = d_gruplari(anahtar, ids)
    havuz = set(map(int, aday)) if aday is not None else None
    dogru = np.array([_uygun(anahtar[k], havuz) and p == anahtar[k]["cevap_id"]
                      for p, k in zip(ilk, ids)], dtype=bool)
    kop = np.array([p in set(s) for p, s in zip(ilk, girdiler)])
    aile = collections.defaultdict(lambda: dict(grup=[], madde=[], kopya=[], sabit=[]))
    for (a, g), v in sorted(gr.items(), key=lambda x: hashlib.sha256(x[0][1].encode()).hexdigest()):
        ii = [i for i, _ in v]
        aile[a]["grup"].append(int(dogru[ii].all()))
        aile[a]["madde"].append(float(dogru[ii].mean()))
        aile[a]["kopya"].append(float(kop[ii].mean()))
        aile[a]["sabit"].append(int(len({ilk[i] for i in ii}) == 1))
    return {a: {k: np.array(v) for k, v in d.items()} for a, d in aile.items()}, dogru


def karar_ana(fark, tum_sifir, kural):
    if tum_sifir:
        return "GÖREV BAŞARISIZ (bütün kollar sıfır)"
    if fark["fark"] is None:
        return "HESAPLANAMADI"
    if fark["ci"][0] > 0 and fark["pozitif_tohum"] >= kural["en_az_pozitif_tohum"]:
        return "OLUMLU"
    if fark["ci"][1] < kural["anlamli_ustunluk"]:
        return "OLUMSUZ"
    return "BELİRSİZ"


def mudahale_olcu(T, anahtar, es, E, aday, cevap_ids):
    """Paket D · içerik taşınınca kararın beklenen yöne kayması ve denetimler."""
    Ea = _birim(E[aday])
    pos = {int(a): i for i, a in enumerate(aday)}
    taban = T["taban"]                     # (çift, 2, d)
    if not es or len(taban) != len(es):
        raise ValueError("Tanıda eksik eş dünya grubu")
    sa = _birim(taban[:, 0]) @ Ea.T
    out = {}
    hedef_a = np.array([pos.get(anahtar[e["a"]]["cevap_id"], -1) for e in es])
    hedef_b = np.array([pos.get(anahtar[e["b"]]["cevap_id"], -1) for e in es])
    # Kayma iki ayrı ve puanlanabilir hedef gerektirir. Bu kısıt yalnız
    # tanıda kullanılır. D2 ana paydasında bütün gruplar yer almaya devam eder.
    gecerli = np.array([_uygun(anahtar[e["a"]], pos) and _uygun(anahtar[e["b"]], pos)
                        for e in es], dtype=bool) & (hedef_a != hedef_b)
    ids = [e[d] for e in es for d in ("a", "b", "c")]
    tam = {k for k, a in anahtar.items() if a["aile"] == "D2"}
    if len(ids) != len(set(ids)) or set(ids) != tam:
        raise ValueError("Merkez tanısı tüm D2 dünyalarını birer kez içermeli")
    for e in es:
        uc = [anahtar[e[d]] for d in ("a", "b", "c")]
        if len({a["grup"] for a in uc}) != 1 or [a["dunya"] for a in uc] != [0, 1, 2]:
            raise ValueError("D2 tanısında grup veya dünya sırası tutarsız")
    out["d2_grup"] = {}
    for ad in ("taban", "merkez_sabit", "merkez_rastgele", "merkez_havuz"):
        k = "D2_ilk_" + ad
        if k not in T:
            if ad == "taban" or "oku0_es" in T:
                raise ValueError("Üçlü dünya tanısı eksik: " + k)
            continue
        if T[k].shape != (len(es), 3):
            raise ValueError("Eksik D2 üçlüsü: " + k)
        grup, _ = d_olcu(T[k].reshape(-1), anahtar, ids, [()] * len(ids), aday)
        out["d2_grup"][ad] = grup["D2"]["grup"].tolist()
    out["tum_cift"] = len(es)
    out["kayma_disinda"] = int((~gecerli).sum())
    ilk_a = sa.argmax(1)
    ii = np.arange(len(es))
    out["taban_dogru_a"] = int(((ilk_a == hedef_a) & gecerli).sum())
    out["cift"] = int(gecerli.sum())
    for ad in T:
        if ad.endswith("_tur") or ad.startswith(("B_", "D2_ilk_")) or ad == "taban":
            continue
        y = T[ad]
        s = _birim(y) @ Ea.T
        ilk = s.argmax(1)
        degisim = (ilk != ilk_a)
        # puan farkı: (eş dünya cevabı − kendi cevabı) artışı
        i = ii[gecerli]
        d0 = sa[i, hedef_b[i]] - sa[i, hedef_a[i]]
        d1 = s[i, hedef_b[i]] - s[i, hedef_a[i]]
        kay = d1 - d0
        dogru_pay = s[ii, hedef_a] - np.max(np.where(np.arange(s.shape[1])[None] == hedef_a[:, None], -9, s), 1)
        out[ad] = dict(degisim=float(degisim[gecerli].mean()) if gecerli.any() else None,
                       es_yonune_gecis=int((degisim & (ilk == hedef_b) & gecerli).sum()),
                       kayma_dizisi=kay.tolist(),
                       ortalama_kayma=float(kay.mean()) if kay.size else None,
                       kayma_ci=_ci(kay), dogru=int(((ilk == hedef_a) & gecerli).sum()),
                       dogru_payi=float(dogru_pay[gecerli].mean()) if gecerli.any() else None,
                       en_buyuk_fark=float(np.abs(y - taban[:, 0]).max()))
    return out


def _ci(x, n=BOOT):
    x = np.asarray(x, float)
    if x.size == 0:
        return [None, None]
    g = np.random.default_rng(7)
    b = x[g.integers(0, len(x), (n, len(x)))].mean(1)
    return [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]


def yayilim_olcu(T, N):
    """Paket B · gönderici bölgeden çizge uzaklığına göre ulaşma turu."""
    if "B_ilgili_D" not in T:
        return {"durum": "hesaplanamadı (S03 dışı)"}
    import itertools
    A = (N.sum(0) > 0).astype(int)
    A = np.maximum(A, A.T)
    R = A.shape[0]
    uz = np.full((R, R), 99)
    for s in range(R):
        uz[s, s] = 0
        on = [s]
        k = 0
        while on:
            k += 1
            yeni = []
            for u in on:
                for v in np.nonzero(A[u])[0]:
                    if uz[s, v] == 99:
                        uz[s, v] = k
                        yeni.append(v)
            on = yeni
    out = {}
    for tur_ad in ("ilgili", "ilgisiz"):
        D = T["B_" + tur_ad + "_D"]          # (çift, tur+1, R)
        g = T["B_gonderen"].astype(int)
        tab = collections.defaultdict(list)
        for p in range(D.shape[0]):
            for r in range(R):
                d_ = int(uz[g[p], r])
                tab[min(d_, 4)].append(D[p, :, r])
        out[tur_ad] = {str(k): np.mean(v, 0).round(5).tolist() for k, v in sorted(tab.items())}
        out[tur_ad + "_merkez_secim_degisimi"] = np.mean(T["B_" + tur_ad + "_alfa"], 0).round(5).tolist()
    del itertools
    return out


def kisayollar(anahtar, ids, girdiler, E, aday, U):
    """Yalnız dış denetim. Öğrenciye girmez."""
    Ea = _birim(E[aday])
    pool = set(int(a) for a in aday)
    sonuc = {}
    ort = []
    for s in girdiler:
        v = E[[w for w in s if w >= 3]]
        ort.append(v.mean(0) if len(v) else np.zeros(E.shape[1]))
    ilk_ort = np.asarray(aday)[(_birim(np.array(ort)) @ Ea.T).argmax(1)]
    sonuc["ortalama"] = ilk_ort
    sik = []
    for s in girdiler:
        c = collections.Counter(w for w in s if w in pool)
        sik.append(c.most_common(1)[0][0] if c else -1)
    sonuc["siklik"] = np.array(sik)
    for j in range(1, 13):
        sonuc[f"konum_{j}"] = np.array([s[-j] if len(s) >= j else -1 for s in girdiler])
    return sonuc


def ozet_sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
