"""S02 AvulAlan.forward işlevinin ortak işlem kümesiyle birebir aktarımı.

Amaç: S02'nin bilgi akışını CPU'da ölçmek ve T4'te özgün PyTorch sınıfıyla
eşliğini sınamak. Parametre adları ve biçimleri özgün state_dict ile aynıdır
(Linear ağırlıkları (çıkış, giriş)). Özgün sınıf s02_ozgun.py içindedir.
"""
import numpy as np

H32 = 32


def baslat(g, d):
    def L(o, i, bias=True):
        s = 1 / np.sqrt(i)
        r = {".weight": g.uniform(-s, s, (o, i)).astype(np.float32)}
        if bias:
            r[".bias"] = g.uniform(-s, s, o).astype(np.float32)
        return r
    P = {"olcek.weight": np.ones(d, np.float32), "olcek.bias": np.zeros(d, np.float32),
         "merkez.weight": np.ones(d, np.float32), "merkez.bias": np.zeros(d, np.float32)}
    for ad, (o, i, b) in dict(adres=(3, d, True), sira=(d, 3 * d, True), iz=(d, 2 * d, False), yaz=(H32, d, True),
                              komsu=(6, H32, True), yerel=(H32, H32, False), denge=(H32, d, False),
                              gecit=(H32, 2 * H32, True), oku=(d, H32, False), cikis=(d, d, False)).items():
        for k, v in L(o, i, b).items():
            P[ad + k] = v
    P["yon"] = (g.standard_normal((6, H32)) * 0.25).astype(np.float32)
    return P


def _yerlesim():
    k = np.arange(64)
    xyz = np.stack((k // 16, (k // 4) % 4, k % 4), -1)
    yon = np.concatenate([np.eye(3, dtype=int), -np.eye(3, dtype=int)])
    off = xyz[:, None, :] + yon[None, :, :]
    valid = ((off >= 0) & (off < 4)).all(-1)
    a = np.array([16, 4, 1])
    yakin = np.where(valid, off @ a, 64)
    ek = np.array([[i >> 2 & 1, i >> 1 & 1, i & 1] for i in range(8)])
    return yakin, ek, a


YAKIN, EK, ADIM = _yerlesim()


def _lin(B, P, ad, x, bias=True):
    y = x @ B.takas(P[ad + ".weight"], 0, 1)
    return y + P[ad + ".bias"] if bias else y


def ileri(B, P, ids, uz, mud=None, iz=None, bozuk=None):
    mud = mud or {}
    ids = np.asarray(ids)
    uz = np.asarray(uz)
    b, t = ids.shape
    m = (np.arange(t)[None, :] < uz[:, None]).astype(np.float32)[:, :, None]
    M = B.sabit(m)
    g = B.gom(P["E"], ids)
    x = B.katman_olcek(g, P["olcek.weight"], P["olcek.bias"]) * M
    sifir = B.sifir((b, 1, x.shape[-1]))
    onc = B.birlestir([sifir, B.dilim(x, (slice(None), slice(0, t - 1)))], 1)
    son = B.birlestir([B.dilim(x, (slice(None), slice(1, t))), sifir], 1)
    alt = np.tril(np.ones((t, t), np.float32))
    j = np.arange(t, dtype=np.float32)[None, :, None]
    sol = (B.sabit(alt) @ x - x) / B.sabit(np.sqrt(np.maximum(j, 1)))
    sag = (B.sabit(alt.T.copy()) @ x - x) / B.sabit(np.sqrt(np.maximum(uz[:, None, None] - 1 - j, 1)).astype(np.float32))
    if mud.get("iz_kes"):  # tanı: iki yönlü toplam izleri kapat
        sol, sag = sol * 0.0, sag * 0.0
    yakin = _lin(B, P, "sira", B.birlestir([onc, x, son], 2))
    z = B.tanh(yakin + _lin(B, P, "iz", B.birlestir([sol, sag], 2), False)) * M
    c = B.topla_(z, 1) / B.sabit(uz[:, None].astype(np.float32))
    r = 3.0 * B.sigmoid(_lin(B, P, "adres", x))
    rv = B.np_(r)
    low = np.clip(np.floor(rv), 0, 2).astype(np.int64)
    dr = r - B.sabit(low.astype(np.float32))
    idx = ((low[:, :, None, :] + EK[None, None]) * ADIM).sum(-1)            # (b,t,8)
    if mud.get("karisik") and bozuk is not None:
        idx = bozuk[idx]
    ekb = EK.astype(bool)
    w = None
    for ax in range(3):
        d_ax = B.dilim(dr, (slice(None), slice(None), slice(ax, ax + 1)))     # (b,t,1)
        sec = B.sabit(ekb[:, ax][None, None, :].astype(np.float32))
        f = sec * d_ax + (1.0 - sec) * (1.0 - d_ax)                         # (b,t,8)
        w = f if w is None else w * f
    w = w * M
    deger = B.birlestir([B.tanh(_lin(B, P, "yaz", z)), B.sabit(np.ones((b, t, 1), np.float32))], 2)  # (b,t,33)
    yaz = B.bicim(B.bicim(deger, (b, t, 1, 33)) * B.bicim(w, (b, t, 8, 1)), (b, t * 8, 33))
    oh = np.zeros((b, t * 8, 64), np.float32)
    oh[np.arange(b)[:, None], np.arange(t * 8)[None, :], idx.reshape(b, -1)] = 1.0
    kutu = B.takas(B.sabit(oh), 1, 2) @ yaz                                # (b,64,33)
    yuk = B.dilim(kutu, (slice(None), slice(None), slice(32, 33)))
    h = B.dilim(kutu, (slice(None), slice(None), slice(0, 32))) / (1.0 + yuk)
    aktif_np = (B.np_(yuk) > 0).astype(np.float32)
    aktif = B.sabit(aktif_np)
    Nm = []
    for dd in range(6):
        Z = np.zeros((64, 64), np.float32)
        for c_ in range(64):
            if YAKIN[c_, dd] < 64:
                Z[c_, YAKIN[c_, dd]] = 1.0
        Nm.append(B.sabit(Z))   # (alıcı, gönderen)
    dc = B.bicim(c @ B.takas(P["denge.weight"], 0, 1), (b, 1, 32))
    if iz is not None:
        iz.update(aktif=aktif_np[..., 0], h0=B.np_(h), c=B.np_(c), idx=idx, w=B.np_(w))
    for _ in range(2):
        agir = B.sigmoid(_lin(B, P, "komsu", h))                            # (b,64,6)
        hareket = None
        for dd in range(6):
            nb = Nm[dd] @ h
            a_d = B.dilim(agir, (slice(None), slice(None), slice(dd, dd + 1)))
            hh = nb * a_d * B.dilim(P["yon"], dd)
            hareket = hh if hareket is None else hareket + hh
        if mud.get("komsu_kes"):
            hareket = hareket * 0.0
        hedef = B.tanh(h @ B.takas(P["yerel.weight"], 0, 1) + hareket + (0.0 if mud.get("denge_kes") else dc))
        kapi = B.sigmoid(_lin(B, P, "gecit", B.birlestir([h, hedef], 2)))
        h = (h + kapi * (hedef - h)) * aktif
    geri = B.topla_(h * yuk, 1) / B.sabit(uz[:, None].astype(np.float32))
    sinyal = geri @ B.takas(P["oku.weight"], 0, 1)
    if mud.get("kapali"):
        sinyal = sinyal * 0.0
    if mud.get("c_kes"):
        c = c * 0.0
    if iz is not None:
        iz.update(sinyal=B.np_(sinyal), c_norm=np.linalg.norm(B.np_(c), axis=-1), s_norm=np.linalg.norm(B.np_(sinyal), axis=-1))
    q = B.katman_olcek(c + sinyal, P["merkez.weight"], P["merkez.bias"]) @ B.takas(P["cikis.weight"], 0, 1)
    return q, {"tur": np.full((b, 1), 2.0, np.float32)}
