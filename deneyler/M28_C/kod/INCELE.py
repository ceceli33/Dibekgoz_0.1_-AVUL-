"""Ek tanı. B'de son bakışta en uzak nokta, öğrenilmiş paylar ve dış karşılaştırma."""
from pathlib import Path
import json
import numpy as np
from sinav_veri import dunya
from motor.ag import Motor,basla,izd,ac,oku
from bellek import tur
from SINAV import kilit
K=Path(__file__).resolve().parent
def main():
    kilit()
    v=dunya('B')
    h=tur(v['h'])
    rapor={}
    for s in (111,222,333):
        p=Motor(K/'egitim'/f'C{s}.npz').p
        with np.load(K/'sonuc'/f'B{s}.npz',allow_pickle=False) as z:
            y=z['y'][:,10]
            gercek=z['yer'][:,10]
            karar=z['karar'][:,10]
        _,_,(d,c,b)=basla(p,h,v['x'][:,8])
        k=b+(izd(ac(v['f'][:,1]),d)@c)*p['G']
        _,_,_,prob,att,havuz,katsayi,son=oku(p,d,k[:,None],True)
        np.testing.assert_array_equal(gercek,son[:,0]*10)
        # Yalnız dış incelemede, ağın koruma kararlarına eşit pay verilseydi.
        # Doğru cevap veya düzeltilmiş kararı adaya vermiyoruz.
        maske=(karar==1)
        pay=maske/np.maximum(1,maske.sum(-1,keepdims=True))
        alt=np.einsum('bi,bij->bj',pay,d)
        q=katsayi[:,0]
        baska=(q[:,:,:1]*d+q[:,:,1:]*alt[:,None])*10
        hata=np.linalg.norm(gercek-y,axis=-1)
        hata2=np.linalg.norm(baska-y,axis=-1)
        i,j=np.unravel_index(np.argmax(hata),hata.shape)
        rapor[str(s)]=dict(dunya=int(i+1),nokta=int(j+1),kod=int(karar[i,j]),
            hatalar=[float(hata[i,j]),float(hata2[i,j])],uzaklik_max=[float(hata.max()),float(hata2.max())],
            y=y[i,j].tolist(),yer=gercek[i,j].tolist(),korunan=(np.flatnonzero(maske[i])+1).tolist(),
            pay=att[i,0,:-1][maske[i]].tolist(),esit_pay=pay[i][maske[i]].tolist(),
            karisim=p['C'].tolist(),sahne_toleransini_asan=[int((h.max(-1)>1).sum()) for h in [hata,hata2]])
    (K/'incele.json').write_text(json.dumps(rapor,allow_nan=False,indent=2)+'\n')
    kilit()
if __name__=='__main__':main()
