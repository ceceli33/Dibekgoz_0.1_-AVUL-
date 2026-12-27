"""AVUL S03 · Eğitim döngüsü, iyileştirici, kontrol noktası ve devam.

Öğrenme sinyalleri yalnız sözlükten gelir:
  1. Tanımdan başlığı bulma (bütün aday havuzuna karşı çapraz entropi).
  2. Tanım içi boşluk doldurma: tanımdaki bir sözcük gizlenir, ağ onu bütün
     sözlük birimleri arasından bulur. Böylece bağlam taşıyan iletişime baskı
     oluşur. Cevap anahtarı, dünya soruları ve mantık kuralı yoktur.
  3. Küçük düzenleyiciler: tur maliyeti (ACT) ve adres dengesi.
"""
import hashlib
import io
import json
import time

import numpy as np

from . import model as M

KAYIP_AYAR = dict(lam_bosluk=0.5, lam_tur=0.01, lam_denge=0.01, kirp=1.0, lr=0.002, lr_E=0.018, wd=1e-4,
                  b1=0.9, b2=0.999, eps=1e-8, tur_sayisi=8, grup=128)


# ---------------------------------------------------------------- iyileştirici
class Adam:
    """Yoğun parametrelerde AdamW, sözcük tablosunda tembel (satır bazlı) Adam.
    İki arka uçta aynı matematik. Durum NumPy dizisi olarak saklanır."""

    def __init__(self, B, P, ayar):
        self.B, self.a = B, ayar
        self.t = 0
        self.m = {k: np.zeros(B.np_(v).shape, np.float32) for k, v in P.items()}
        self.v = {k: np.zeros(B.np_(v).shape, np.float32) for k, v in P.items()}
        self._cihaz = None
        if B.AD == "torch":
            import torch
            self.m = {k: torch.zeros_like(v) for k, v in P.items()}
            self.v = {k: torch.zeros_like(v) for k, v in P.items()}

    def adim(self, P):
        B, a = self.B, self.a
        self.t += 1
        t = self.t
        bc1, bc2 = 1 - a["b1"] ** t, 1 - a["b2"] ** t
        yogun = [k for k in P if k != "E"]
        # küresel norm kırpma (S02 ile aynı: yalnız yoğun parametreler)
        if B.AD == "torch":
            import torch
            with torch.no_grad():
                gs = [P[k].grad for k in yogun if P[k].grad is not None]
                top = torch.sqrt(sum((g * g).sum() for g in gs)) if gs else torch.tensor(0.0)
                if not torch.isfinite(top):
                    raise FloatingPointError("Gradyan sonlu değil")
                olc = min(1.0, a["kirp"] / (float(top) + 1e-6))
                for k, p in P.items():
                    g = p.grad
                    if g is None:
                        continue
                    if k == "E":
                        if not torch.isfinite(g).all():
                            raise FloatingPointError("Sözcük gradyanı sonlu değil")
                        satir = (g.abs().sum(1) > 0)
                        m, v = self.m[k], self.v[k]
                        m[satir] = a["b1"] * m[satir] + (1 - a["b1"]) * g[satir]
                        v[satir] = a["b2"] * v[satir] + (1 - a["b2"]) * g[satir] ** 2
                        p[satir] -= a["lr_E"] * (m[satir] / bc1) / (torch.sqrt(v[satir] / bc2) + a["eps"])
                        p[list(M.SABIT_SATIR)] = 0.0
                    else:
                        g = g * olc
                        p.mul_(1 - a["lr"] * a["wd"])
                        self.m[k].mul_(a["b1"]).add_((1 - a["b1"]) * g)
                        self.v[k].mul_(a["b2"]).add_((1 - a["b2"]) * g * g)
                        p.sub_(a["lr"] * (self.m[k] / bc1) / (torch.sqrt(self.v[k] / bc2) + a["eps"]))
            return float(top)
        gs = [B.gradyan(P[k]) for k in yogun if B.gradyan(P[k]) is not None]
        top = float(np.sqrt(sum(float((g * g).sum()) for g in gs))) if gs else 0.0
        if not np.isfinite(top):
            raise FloatingPointError("Gradyan sonlu değil")
        olc = min(1.0, a["kirp"] / (top + 1e-6))
        for k, p in P.items():
            g = B.gradyan(p)
            if g is None:
                continue
            w = B.deger(p)
            if k == "E":
                satir = np.abs(g).sum(1) > 0
                m, v = self.m[k], self.v[k]
                m[satir] = a["b1"] * m[satir] + (1 - a["b1"]) * g[satir]
                v[satir] = a["b2"] * v[satir] + (1 - a["b2"]) * g[satir] ** 2
                w[satir] -= a["lr_E"] * (m[satir] / bc1) / (np.sqrt(v[satir] / bc2) + a["eps"])
                w[list(M.SABIT_SATIR)] = 0.0
            else:
                g = g * olc
                w *= (1 - a["lr"] * a["wd"])
                self.m[k] = a["b1"] * self.m[k] + (1 - a["b1"]) * g
                self.v[k] = a["b2"] * self.v[k] + (1 - a["b2"]) * g * g
                w -= a["lr"] * (self.m[k] / bc1) / (np.sqrt(self.v[k] / bc2) + a["eps"])
        return top

    def durum(self):
        B = self.B
        return dict(t=self.t, m={k: B.np_(v) for k, v in self.m.items()}, v={k: B.np_(v) for k, v in self.v.items()})

    def yukle(self, d):
        self.t = int(d["t"])
        for k in self.m:
            if self.B.AD == "torch":
                import torch
                self.m[k] = torch.as_tensor(d["m"][k], dtype=self.m[k].dtype, device=self.m[k].device)
                self.v[k] = torch.as_tensor(d["v"][k], dtype=self.v[k].dtype, device=self.v[k].device)
            else:
                self.m[k] = np.array(d["m"][k], np.float32)
                self.v[k] = np.array(d["v"][k], np.float32)


# ---------------------------------------------------------------- veri sırası
def tur_sirasi(n, uz, tohum, tur, grup):
    """S02 ile aynı biçim: tur başına sabit tohum, uzunluğa göre kümeleme, paket karıştırma."""
    rng = np.random.default_rng(tohum + 111007 + tur)
    s = rng.permutation(n)
    parca = []
    for j in range(0, n, 8 * grup):
        f = s[j:j + 8 * grup]
        parca.append(f[np.argsort(uz[f], kind="stable")])
    p = np.concatenate(parca) if parca else s
    paket = [p[i:i + grup] for i in range(0, len(p), grup)]
    rng.shuffle(paket)
    return paket


def doldur(diziler, uz=None):
    uz = np.array([len(x) for x in diziler]) if uz is None else uz
    X = np.zeros((len(diziler), max(1, int(uz.max()))), np.int64)
    for i, x in enumerate(diziler):
        X[i, :len(x)] = x
    return X, uz


def bosluk_paketi(diziler, rng, V):
    """Her satırda bir konum gizlenir. Hedef o konumdaki sözcük birimidir."""
    yeni, hedef = [], []
    for x in diziler:
        x = list(x)
        uygun = [i for i, w in enumerate(x) if w >= 3]
        if not uygun:
            uygun = list(range(len(x)))
        i = int(rng.choice(uygun))
        hedef.append(x[i])
        x[i] = M.MASKE_ID
        yeni.append(x)
    return yeni, np.array(hedef)


# ---------------------------------------------------------------- tek adım
def adim_kaybi(B, P, cfg, X, uz, hedef, aday, ka, rng, V, sabitler=None, maliyet=None):
    y, ek = M.ileri(B, P, X, uz, cfg, sabitler=sabitler)
    skor = M.puanla(B, P, y, aday)
    L1 = M.capraz(B, skor, hedef)
    kay = L1
    par = {"baslik": float(B.np_(L1))}
    if cfg["mimari"] == "S03":
        tur = B.ortalama(ek["tur"])
        msk_np = (np.arange(X.shape[1])[None, :] < uz[:, None]).astype(np.float32)[:, :, None]
        den = M.adres_dengesi(B, ek["adres"], msk_np)
        kay = kay + ka["lam_tur"] * tur + ka["lam_denge"] * den
        par.update(tur=float(B.np_(tur)), denge=float(B.np_(den)))
    if ka["lam_bosluk"] > 0:
        Xm, hm = bosluk_paketi([X[i, :uz[i]] for i in range(len(uz))], rng, V)
        Xm, _ = doldur(Xm, uz)
        ym, _ = M.ileri(B, P, Xm, uz, cfg, sabitler=sabitler)
        tum = np.arange(3, V)
        sm = M.puanla(B, P, ym, tum)
        L2 = M.capraz(B, sm, hm - 3)
        kay = kay + ka["lam_bosluk"] * L2
        par["bosluk"] = float(B.np_(L2))
    par["toplam"] = float(B.np_(kay))
    return kay, par


def ozet_agirlik(B, P):
    h = hashlib.sha256()
    for k in sorted(P):
        h.update(k.encode())
        h.update(np.ascontiguousarray(B.np_(P[k]), dtype=np.float32).tobytes())
    return h.hexdigest()


def paketle(B, P, cfg=None):
    buf = io.BytesIO()
    np.savez(buf, **{k: np.asarray(B.np_(v), np.float32) for k, v in P.items()})
    return buf.getvalue()


def ac(B, ham):
    with np.load(io.BytesIO(ham), allow_pickle=False) as f:
        return {k: B.parametre(f[k]) for k in f.files}


class Egitici:
    """Kontrol noktası: parametreler, iyileştirici momentleri ve adım sayısı,
    RNG durumu, tur ve paket sayacı, maliyet sayaçları birlikte saklanır."""

    def __init__(self, B, cfg, veri_, tohum, ka=None, E0=None, kayitci=None, kol="", sure_kontrol=600.0):
        self.B, self.cfg, self.ka = B, cfg, dict(KAYIP_AYAR, **(ka or {}))
        self.veri, self.tohum, self.kol = veri_, tohum, kol
        V = len(veri_["sozcuk"])
        self.V = V
        Pn = M.baslat(cfg, V, tohum, E=E0)
        self.P = {k: B.parametre(v) for k, v in Pn.items()}
        self.opt = Adam(B, self.P, self.ka)
        self.tur, self.paket = 0, 0
        self.rng = np.random.default_rng(tohum + 5)
        self.iz, self.maliyet = [], dict(adim=0, ornek=0, sure_s=0.0, ileri_gecis=0)
        self.kayitci, self.sure_kontrol = kayitci, sure_kontrol
        self.sabitler = M.komsuluk(cfg["topoloji"], cfg["R"], cfg["topo_tohum"]) if cfg["mimari"] == "S03" else None
        self.aday = np.arange(3, 3 + veri_["n_aday"])
        rows = veri_["rows"]
        self.hedef = np.array([i for i, _ in rows])
        self.diz = [s for _, s in rows]
        self.uz = np.array([len(s) for s in self.diz])
        self.ilk_ozet = ozet_agirlik(B, self.P)

    # -- kontrol noktası
    def durum(self):
        return dict(tur=self.tur, paket=self.paket, rng=self.rng.bit_generator.state, iz=self.iz, maliyet=self.maliyet,
                    opt=self.opt.durum(), P=paketle(self.B, self.P), cfg=self.cfg, ka=self.ka, tohum=self.tohum, kol=self.kol,
                    ilk_ozet=self.ilk_ozet)

    def yukle(self, d):
        assert d["cfg"] == self.cfg and d["tohum"] == self.tohum and d["kol"] == self.kol, "Uyumsuz kontrol noktası"
        P = ac(self.B, d["P"])
        for k in self.P:
            self.B.yaz(self.P[k], self.B.np_(P[k]))
        self.opt.yukle(d["opt"])
        self.tur, self.paket = int(d["tur"]), int(d["paket"])
        self.rng.bit_generator.state = d["rng"]
        self.iz, self.maliyet = d["iz"], d["maliyet"]

    def egit(self, dur_sonra=None, kayit_her=None):
        """dur_sonra: (tur, paket) sonrası kesinti benzetimi için."""
        B, ka = self.B, self.ka
        son_kayit = son_nabiz = time.monotonic()
        while self.tur < ka["tur_sayisi"]:
            paketler = tur_sirasi(len(self.diz), self.uz, self.tohum, self.tur + 1, ka["grup"])
            while self.paket < len(paketler):
                p = paketler[self.paket]
                X, uz = doldur([self.diz[i] for i in p], self.uz[p])
                t0 = time.perf_counter()
                B.gradyan_sifirla(self.P.values())
                kay, par = adim_kaybi(B, self.P, self.cfg, X, uz, self.hedef[p], self.aday, ka, self.rng, self.V, self.sabitler)
                B.geri_yay(kay)
                gn = self.opt.adim(self.P)
                B.zamanla_es()
                self.maliyet["sure_s"] += time.perf_counter() - t0
                self.maliyet["adim"] += 1
                self.maliyet["ornek"] += len(p)
                self.maliyet["ileri_gecis"] += len(p) * (2 if ka["lam_bosluk"] > 0 else 1)
                par.update(tur=self.tur + 1, paket=self.paket, gn=gn)
                self.iz.append(par)
                self.paket += 1
                if dur_sonra is not None and (self.tur, self.paket) == tuple(dur_sonra):
                    return "kesildi"
                if getattr(self, "nabiz", None) and time.monotonic() - son_nabiz > 60:
                    self.nabiz()
                    son_nabiz = time.monotonic()
                if self.kayitci and time.monotonic() - son_kayit > self.sure_kontrol:
                    self.kayitci(self, "sure")
                    son_kayit = son_nabiz = time.monotonic()
                if kayit_her and self.paket % kayit_her == 0 and self.kayitci:
                    self.kayitci(self, "paket")
            self.tur += 1
            self.paket = 0
            if self.kayitci:
                self.kayitci(self, "tur")
        return "bitti"
