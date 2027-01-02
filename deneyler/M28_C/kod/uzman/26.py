"""M28-C ek tanı. Her ipucu türünden ilk olayı koru ve aynı türün yuvalarına kopyala."""
from pathlib import Path
import json,sys
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from motor.ag import Motor,basla
from sinav_veri import dunya
from bellek import tur

def main():
    n,kok=128,280126
    d=dunya('B',n=n,kok=kok)
    h=d['h']
    gorunen=np.any(h[:,:,1:4]!=0,axis=-1)
    assert (gorunen.sum(2)==1).all()
    assert (np.sort(gorunen.sum(1),axis=1)==[2,3,3]).all()
    satir=np.arange(n)[:,None]
    ilk=gorunen.argmax(1)[satir,gorunen.argmax(2)]
    assert all(len(set(i))==3 for i in ilk)
    uc=h[satir,ilk]
    np.testing.assert_array_equal(np.any(uc[:,:,1:4]!=0,axis=-1),gorunen)
    bellek={'ozgun':tur(h),'uc_farkli_olay':tur(uc)}
    rapor=dict(kabul_disi=True,kume='B',kok=kok,dunya=n,sahne='4+2',
               secim='Yalnız E satırlarından tür belirlenir. Aynı türün ilk olayı o türdeki tüm yuvalara yazılır.',sonuc={})
    for s in (111,222,333):
        p=Motor(K/f'egitim/C{s}.npz').p
        sonuc=rapor['sonuc'][f'C{s}']={}
        for ad,g in bellek.items():
            v,y,_=basla(p,g,d['x'][:,0])
            dogru=(v.argmax(-1)==d['a'][:,0]).all(-1)
            uzak=np.linalg.norm(y-d['y'][:,0],axis=-1)
            sonuc[ad]=dict(eylem=int(dogru.sum()),cizim=int((dogru&(uzak.max(1)<=1.)).sum()),ortalama_hata=float(uzak.mean()))
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(rapor)
if __name__=='__main__':main()
