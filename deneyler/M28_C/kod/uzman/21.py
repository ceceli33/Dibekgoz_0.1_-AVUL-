"""M28-C · Eğitim geçmişlerini ve saklı tutulan hareket sayılarını sınar."""
from hashlib import sha256
import numpy as np
import egitim_veri


def ozetler(h,n):
    if h.shape!=(n,8,5,28) or h.dtype!=np.int8:
        raise ValueError(f"{n} adet 8 × 5 × 28 int8 geçmiş bekleniyor")
    return (sha256(v.tobytes(order="C")).digest() for v in h)


def kontrol(a,b):
    sinav={ad+"_"+k:list(ozetler(v[k],256))
           for ad,v in (("A",a),("B",b)) for k in ("h","ht")}
    egitim=set()
    adet=np.zeros(15,dtype=np.int64)
    for tur in range(1,101):
        for adim in range(16):
            (h,x,_),_=egitim_veri.uret(tur,adim)
            egitim.update(ozetler(h,48))
            if x.shape!=(48,5,28) or x.dtype!=np.int8:
                raise ValueError("48 adet 5 × 28 int8 girdi bekleniyor")
            etkin=(x[:,1]!=x[:,0]).reshape(48,14,2).any(axis=2)
            adet+=np.bincount(etkin.sum(axis=1),minlength=15)
    sayilar={ad:sum(o in egitim for o in grup) for ad,grup in sinav.items()}
    ortak=sum(sayilar.values())
    tekil=set().union(*sinav.values())
    toplam=int(adet.sum())
    yasak=int(adet[[2,6,9]].sum())
    return dict(ok=toplam==76800 and ortak==0 and yasak==0,
                egitim=toplam,egitim_tekil=len(egitim),
                sinav=sum(map(len,sinav.values())),sinav_tekil=len(tekil),
                cakisma=ortak,cakisma_tekil=len(egitim & tekil),
                grup_cakismalari=sayilar,egitim_hareket_sayilari=adet.tolist(),
                egitimde_2_6_9=yasak)
