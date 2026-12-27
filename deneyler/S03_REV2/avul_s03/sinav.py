"""AVUL S03 · Temiz sınav ve tanı süreci.

Ayrı bir Python süreci olarak çalışır:  python -E -s -m avul_s03.sinav <dizin> <kip>
Dizinde yalnız şunlar bulunur: agirlik.npz, ayar.json, girdi.json, aday.json
ve tanı kipinde es.json (yalnız eş dünya kimlikleri). Cevap anahtarı, sözlük
metni, tanım dizileri, iyileştirici ve öğrenme belleği bu dizine konmaz.
Süreç ağ bağlantısını kendi içinde kapatır, yüklenen modülleri kaydeder,
ağırlık özetinin sınav öncesi ve sonrası aynı kaldığını mühre yazar.
"""
import hashlib
import json
import socket
import sys
import time
from pathlib import Path

import numpy as np


def _ag_kapat():
    def yasak(*a, **k):
        raise OSError("AVUL sınav süreci: ağ erişimi kapalı")
    socket.socket.connect = yasak
    socket.create_connection = yasak
    socket.getaddrinfo = yasak


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _arka(ad):
    if ad == "torch":
        from . import ops_torch as B
    else:
        from . import ops_np as B
    return B


def _yukle(dz, B):
    from . import okuyucu as G
    ham = (dz / "agirlik.npz").read_bytes()
    P = G.ac(B, ham)
    cfg = json.loads((dz / "ayar.json").read_text())
    return P, cfg, ham


def _paketler(girdi, n=128):
    sira = np.argsort([len(x["s"]) for x in girdi], kind="stable")
    for i in range(0, len(sira), n):
        yield sira[i:i + n]


def tahmin(dz, B, P, cfg, girdi, aday, mud=None):
    from . import model as M
    from .okuyucu import doldur
    sab = M.komsuluk(cfg["topoloji"], cfg["R"], cfg["topo_tohum"]) if cfg["mimari"] == "S03" else None
    n = len(girdi)
    Y = np.zeros((n, cfg["d"]), np.float32)
    tur = np.zeros(n, np.float32)
    ust = np.zeros((n, 10), np.int64)
    for p in _paketler(girdi):
        X, uz = doldur([girdi[i]["s"] for i in p])
        y, ek = M.ileri(B, P, X, uz, cfg, mud=mud, sabitler=sab)
        Y[p] = B.np_(y)
        tur[p] = B.np_(ek["tur"]).reshape(-1)
        sk = B.np_(M.puanla(B, P, y, aday))
        if not np.isfinite(sk).all():
            raise FloatingPointError("Sınavda sonlu olmayan skor")
        ust[p] = np.asarray(aday)[np.argsort(-sk, 1, kind="stable")[:, :10]]
    return Y, tur, ust


def calistir(dz, kip="sinav", arka="numpy"):
    _ag_kapat()
    dz = Path(dz)
    izinli = {"agirlik.npz", "ayar.json", "girdi.json", "aday.json", "es.json", "iz_kimlik.json"}
    fazla = sorted(p.name for p in dz.iterdir() if p.is_file() and p.name not in izinli and not p.name.startswith("cikti"))
    if fazla:
        raise RuntimeError("Sınav dizininde izin verilmeyen dosya: " + ", ".join(fazla))
    B = _arka(arka)
    # Sınav ayrı bir süreç. Türev grafiğine ve eğitim belleğine gerek yok.
    if arka == "torch":
        B.torch.set_grad_enabled(False)
    if arka == "torch":
        import torch
        torch.set_grad_enabled(False)
    P, cfg, ham = _yukle(dz, B)
    from .okuyucu import ozet_agirlik
    once = ozet_agirlik(B, P)
    girdi = json.loads((dz / "girdi.json").read_text())
    aday = np.array(json.loads((dz / "aday.json").read_text()), np.int64)
    t0 = time.perf_counter()
    cikti = {}
    if kip == "sinav":
        Y, tur, ust = tahmin(dz, B, P, cfg, girdi, aday)
        cikti = dict(y=Y, tur=tur, ust=ust, ilk=ust[:, 0])
    elif kip == "tani":
        cikti = tani(dz, B, P, cfg, girdi, aday)
    elif kip == "iz":
        cikti = izle(dz, B, P, cfg, girdi, aday)
    else:
        raise ValueError(kip)
    sure = time.perf_counter() - t0
    sonra = ozet_agirlik(B, P)
    import io
    buf = io.BytesIO()
    np.savez(buf, **cikti)
    (dz / "cikti.npz").write_bytes(buf.getvalue())
    yuklu = sorted(m for m in sys.modules if m.startswith("avul_s03"))
    yasak = [m for m in yuklu if m.split(".")[-1] in ("veri", "dunya", "puan", "kayit", "kosu", "egitim", "s02_ozgun")]
    muhur = dict(kip=kip, arka=arka, model=sha(ham), girdi=sha((dz / "girdi.json").read_bytes()), aday=sha((dz / "aday.json").read_bytes()),
                 cikti=sha((dz / "cikti.npz").read_bytes()), agirlik_once=once, agirlik_sonra=sonra, ayni=once == sonra,
                 moduller=yuklu, yasak_modul=yasak, sure_s=sure, n=len(girdi))
    (dz / "cikti_muhur.json").write_text(json.dumps(muhur, indent=1))
    if not muhur["ayni"] or yasak:
        raise RuntimeError("Sınav temizlik denetimi başarısız")
    return muhur


# ------------------------------------------------------------------ tanı (Paket B, C, D)
MUDAHALELER = [
    # ad, açıklama
    ("taban", "müdahale yok"),
    ("oku0_kes", "ilk turda merkeze gelen okuma çıkarılır (seçilen ara mesaj)"),
    ("oku0_ilgisiz", "ilk turdaki okumaya aynı büyüklükte, ona dik rastgele değişiklik"),
    ("oku1_kes", "ikinci turda merkeze gelen okuma çıkarılır"),
    ("oku1_ilgisiz", "ikinci tura aynı büyüklükte dik rastgele değişiklik"),
    ("oku0_es", "ilk tur okuması eş dünyadan alınır (içerik değişimi)"),
    ("oku1_es", "ikinci tur okuması eş dünyadan alınır"),
    ("oku0_geri", "eş dünya müdahalesinin gerçekleşen farkı tersine çevrilir"),
    ("oku0_ayni_dunya", "aynı dünyanın başka grubundan değil, kendi okuması: kimlik"),
    ("oku0_ilgisiz_grup", "aynı uzunlukta başka gruptan okuma (ilgisiz içerik)"),
    ("icerik_karistir", "yönlendirme korunur, sözcük içerikleri örnek içinde karıştırılır"),
    ("adres_perm", "içerik korunur, bölge adresleri sabit bir permütasyonla değişir"),
    ("alfa_perm", "merkez seçtiği bölgelerin yerine başka bölgeleri okur"),
    ("merkez_dondur", "merkez ilk turdan sonra güncellenmez"),
    ("geri_dondur", "merkezin ihtiyaç işareti bölgelere değişmeden gider"),
    ("bolge_ic_kes", "bölgelerin kendi iç durum güncellemesi kesilir"),
    ("bolge_bolge_kes", "bölgeden bölgeye mesajlar kesilir"),
    ("merkez_girdi_kes", "merkeze gelen bütün mesajlar kesilir"),
    ("merkez_sabit", "öğrenilen seçim yerine yük sırasına göre sabit okuma"),
    ("merkez_rastgele", "rastgele bölge okuma"),
    ("merkez_havuz", "dolu bütün bölgelerin eşit ağırlıklı ortalaması (eş maliyet değil, daha pahalı)"),
    ("tur_sabit", "öğrenilen durma kapalı, hep son tur"),
]


def tani(dz, B, P, cfg, girdi, aday):
    """Her eş dünya için müdahale çıktıları. Cevap ve beklenen yön bu süreçte yoktur."""
    from . import model as M
    from .okuyucu import doldur
    es = json.loads((dz / "es.json").read_text())
    kim = {x["id"]: i for i, x in enumerate(girdi)}
    sab = M.komsuluk(cfg["topoloji"], cfg["R"], cfg["topo_tohum"]) if cfg["mimari"] == "S03" else None
    g = np.random.default_rng(20261227)
    out = {}
    s03 = cfg["mimari"] == "S03"
    adlar = [a for a, _ in MUDAHALELER] if s03 else ["taban"]
    Rr = cfg.get("R", 27)
    perm_adres = g.permutation(Rr)
    yayilim = []
    if not es:
        raise ValueError("D2 tanısı için dünya grubu yok")
    es_ids = [e[a] for e in es for a in ("a", "b", "c")]
    if len(set(es_ids)) != len(es_ids) or len(kim) != len(girdi):
        raise ValueError("D2 tanısında yinelenen dünya kimliği")
    for e_i, e in enumerate(es):
        ia, ib, iu = (kim[e[a]] for a in ("a", "b", "c"))
        e2 = es[(e_i + 1) % len(es)]
        ic = kim[e2["a"]]
        X, uz = doldur([girdi[i]["s"] for i in (ia, ib, iu)])
        if not np.all(uz == uz[0]):
            raise ValueError("D2 dünyalarının uzunlukları tutarsız")
        iza, izb = {}, {}
        if s03:
            M.ileri(B, P, X[:1], uz[:1], cfg, iz=iza, sabitler=sab)
            M.ileri(B, P, X[1:2], uz[1:2], cfg, iz=izb, sabitler=sab)
        es_izi = {}
        for ad in adlar:
            mud = {}
            if ad.startswith("oku") and s03:
                k = int(ad[3])
                o = iza["oku"][k]
                if ad.endswith("_kes"):
                    mud["oku_kes"] = (k, o)
                elif ad.endswith("_ilgisiz") and not ad.endswith("grup"):
                    r = g.standard_normal(o.shape).astype(np.float32)
                    r -= (r * o).sum(-1, keepdims=True) / ((o * o).sum(-1, keepdims=True) + 1e-12) * o
                    r *= np.linalg.norm(o) / (np.linalg.norm(r) + 1e-12)
                    mud["oku_kes"] = (k, -r)
                elif ad.endswith("_es"):
                    mud["oku_yama"] = (k, izb["oku"][k])
                elif ad.endswith("_geri"):
                    # Önce gerçekten yapılan değişimi ölç, sonra aynı yamayı uygulayıp
                    # farkı hesap grafiğinde geri çıkar. Kimlik denetimi doğrudan o'yu yazar.
                    degisen = es_izi["oku"][k]
                    mud["oku_yama"] = (k, izb["oku"][k])
                    mud["oku_kes"] = (k, degisen - o)
                elif ad.endswith("ayni_dunya"):
                    mud["oku_yama"] = (k, o)
                elif ad.endswith("ilgisiz_grup"):
                    izc = {}
                    Xc, uzc = doldur([girdi[ic]["s"]])
                    M.ileri(B, P, Xc, uzc, cfg, iz=izc, sabitler=sab)
                    mud["oku_yama"] = (k, izc["oku"][k])
            elif ad == "icerik_karistir":
                pr = g.permutation(int(uz[0]))
                mud["icerik_karistir"] = _karistir(B, P, X[:1], uz[:1], cfg, pr)
            elif ad == "adres_perm":
                mud["adres_perm"] = perm_adres
            elif ad == "alfa_perm":
                mud["alfa_perm"] = perm_adres
            elif ad in ("merkez_dondur", "geri_dondur", "bolge_ic_kes", "bolge_bolge_kes", "merkez_girdi_kes"):
                mud[ad] = True
            cfg2 = dict(cfg)
            if ad.startswith("merkez_") and ad.split("_")[1] in ("sabit", "rastgele", "havuz"):
                cfg2["merkez"] = ad.split("_")[1]
                mud["rastgele_tohum"] = e_i
            if ad == "tur_sabit":
                cfg2["durma"] = False
            if ad in ("taban", "merkez_sabit", "merkez_rastgele", "merkez_havuz"):
                # Aynı ağırlıklar ve üç dünyanın tümü. Öğrenciye sadece sayısal
                # girdiler ulaşır. Birinci cevaplar ana sınavın aynı kurallarıyla.
                y, ek = M.ileri(B, P, X, uz, cfg2, mud=mud, sabitler=sab)
                sk = B.np_(M.puanla(B, P, y, aday))
                if not np.isfinite(sk).all():
                    raise FloatingPointError("D2 merkez tanısında sonlu olmayan puan")
                out.setdefault("D2_ilk_" + ad, []).append(np.asarray(aday)[sk.argmax(1)])
                if ad == "taban":
                    # Mesaj tanısındaki karşılaştırma tek örneklik geçişe aittir.
                    cift = np.concatenate([iza["y"], izb["y"]]) if s03 else B.np_(y)[:2]
                    out.setdefault(ad, []).append(cift)
                    out.setdefault(ad + "_tur", []).append(B.np_(ek["tur"]).reshape(-1)[:2])
                    continue
            else:
                iz = es_izi if ad == "oku0_es" else None
                y, ek = M.ileri(B, P, X[:1], uz[:1], cfg2, mud=mud, sabitler=sab, iz=iz)
            out.setdefault(ad, []).append(B.np_(y)[0])
            out.setdefault(ad + "_tur", []).append(float(B.np_(ek["tur"]).reshape(-1)[0]))
        if s03:
            yayilim.append(_yayilim(B, P, X, uz, cfg, sab, iza, izb, g))
    sonuc = {k: np.array(v) for k, v in out.items()}
    if yayilim:
        for k in yayilim[0]:
            sonuc["B_" + k] = np.array([y[k] for y in yayilim])
    return sonuc


def _karistir(B, P, X, uz, cfg, pr):
    """Sözcük içerik vektörlerini (anahtar ve değer) örnek içinde karıştırır, adresleri korur."""
    from . import model as M
    T = X.shape[1]
    msk, _ = M.maske(B, uz, T)
    e = B.gom(P["E"], X)
    x = B.katman_olcek(e, P["ln_a"], P["ln_b"]) * msk
    u = M._kodla(B, P, x, msk, cfg["pencere"])
    k = B.np_(u @ P["W_k"])
    v = B.np_(u @ P["W_v"])
    n = int(uz[0])
    k[:, :n] = k[:, pr]
    v[:, :n] = v[:, pr]
    return dict(k=k, v=v)


def _yayilim(B, P, X, uz, cfg, sab, iza, izb, g):
    """Paket B · Bir bölgenin bilgisini eş dünyadan alınca başka bölgelere ne zaman
    ve ne kadar ulaşıyor? Aynı büyüklükte ilgisiz değişiklikle karşılaştırılır."""
    from . import model as M
    R = cfg["R"]
    h0a, h0b = iza["hr"][0][0], izb["hr"][0][0]
    fark = np.linalg.norm(h0a - h0b, axis=-1)
    r = int(np.argmax(fark))                     # eş dünyada en çok değişen bölge: gönderici
    sonuc = {}
    for tur_ad, vek in (("ilgili", h0b[r]), ("ilgisiz", None)):
        if vek is None:
            d = g.standard_normal(h0a[r].shape).astype(np.float32)
            d *= np.linalg.norm(h0b[r] - h0a[r]) / (np.linalg.norm(d) + 1e-12)
            vek = h0a[r] + d
        iz = {}
        y, _ = M.ileri(B, P, X[:1], uz[:1], cfg, mud={"bolge_yama": (r, vek[None])}, iz=iz, sabitler=sab)
        D = np.stack([np.linalg.norm(iz["hr"][k][0] - iza["hr"][k][0], axis=-1) for k in range(len(iz["hr"]))])  # (tur+1, R)
        A = np.stack([np.abs(iz["alfa"][k][0] - iza["alfa"][k][0]).sum() for k in range(len(iz["alfa"]))]) if iz["alfa"] else np.zeros(1)
        Mg = np.stack([np.linalg.norm(iz["mesaj"][k][0] - iza["mesaj"][k][0], axis=-1) for k in range(len(iz["mesaj"]))]) if iz["mesaj"] else np.zeros((1, R))
        sonuc[tur_ad + "_D"] = D
        sonuc[tur_ad + "_alfa"] = A
        sonuc[tur_ad + "_mesaj"] = Mg
        sonuc[tur_ad + "_y"] = B.np_(y)[0]
    sonuc["gonderen"] = r
    sonuc["fark0"] = fark
    sonuc["yuk"] = iza["yuk"][0]
    return sonuc


def izle(dz, B, P, cfg, girdi, aday):
    """Önceden tanımlı kuralla seçilmiş örneklerin kararından geriye iz."""
    from . import model as M
    from .okuyucu import doldur
    kim = json.loads((dz / "iz_kimlik.json").read_text())
    sab = M.komsuluk(cfg["topoloji"], cfg["R"], cfg["topo_tohum"]) if cfg["mimari"] == "S03" else None
    out = {}
    ix = {x["id"]: i for i, x in enumerate(girdi)}
    for j, k in enumerate(kim):
        X, uz = doldur([girdi[ix[k]]["s"]])
        iz = {}
        M.ileri(B, P, X, uz, cfg, iz=iz, sabitler=sab)
        for a in ("alfa", "lam", "durma", "oku", "c"):
            if iz.get(a):
                out[f"{j}_{a}"] = np.array(iz[a])
        out[f"{j}_adres"] = iz["adres"]
        out[f"{j}_yuk"] = iz["yuk"]
        out[f"{j}_s"] = X[0]
    return out


if __name__ == "__main__":
    m = calistir(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "sinav", sys.argv[3] if len(sys.argv) > 3 else "numpy")
    print(json.dumps({k: v for k, v in m.items() if k != "moduller"}))
