"""M28-C · Eylem ve çizim sayılarının ham veriden bağımsız denetimi."""
from pathlib import Path
from math import hypot
import json
import numpy as np

def say(file):
    with np.load(file,allow_pickle=False) as z:
        a,karar,y,yer=(z[k] for k in ("a","karar","y","yer"))
    if a.shape!=(256,11,14) or karar.shape!=a.shape:
        raise ValueError("Eylem boyutu uyuşmuyor")
    if y.shape!=a.shape+(2,) or yer.shape!=y.shape:
        raise ValueError("Konum boyutu uyuşmuyor")
    if any(not np.isin(v,[0,1,2]).all() for v in (a,karar)):
        raise ValueError("Eylem kodu geçersiz")
    if any(not np.isfinite(v).all() for v in (y,yer)):
        raise ValueError("Sonlu olmayan koordinat")
    eylem,cizim,ikiz=[0]*11,[0]*11,0
    for i in range(256):
        son_iki=0
        for j in range(11):
            dogru=yakin=0
            for k in range(14):
                if a[i,j,k]==karar[i,j,k]:
                    dogru+=1
                dx=float(yer[i,j,k,0])-float(y[i,j,k,0])
                dy=float(yer[i,j,k,1])-float(y[i,j,k,1])
                if hypot(dx,dy)<=1.0:
                    yakin+=1
            if dogru==14:
                eylem[j]+=1
                if yakin==14:
                    cizim[j]+=1
                    if j>=9:
                        son_iki+=1
        if son_iki==2:
            ikiz+=1
    return dict(eylem=eylem,cizim=cizim,ikiz=ikiz)

if __name__=="__main__":
    kok=Path(__file__).resolve().parents[1]
    adlar=[k+str(s) for k in "AB" for s in (111,222,333)]
    kayit={ad:say(kok/"sonuc"/(ad+".npz")) for ad in adlar}
    (kok/"uzman"/"20.json").write_text(json.dumps(kayit,indent=2)+"\n",encoding="utf-8")
