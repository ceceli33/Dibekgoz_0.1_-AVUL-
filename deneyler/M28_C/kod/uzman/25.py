"""Kabul dışı ölçek deneyi. Geçmiş ve ilk taslak sabit, hareket ve ipuçları birlikte ölçekli."""
from pathlib import Path
import json,sys
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from motor.ag import Motor,basla
from bellek import tur
from sinav_veri import dunya

def isaret(x):
    v=x.astype(int).reshape(len(x),5,14,2)
    return np.sign(np.einsum('ncip,nip->nci',v[:,2:],v[:,1]-v[:,0]))

def main():
    n,kok=128,280125
    d=dunya('B',n=n,kok=kok)
    h=tur(d['h'])
    x=d['x'][:,0].astype(int)
    hedef=d['a'][:,0]
    p={f'C{s}':Motor(K/'egitim'/f'C{s}.npz').p for s in (111,222,333)}
    rapor=dict(kabul_disi=True,kume='B',kok=kok,dunya=n,sahne='4+2',
               yontem='D ve E birlikte ölçeklenip en yakın tamsayıya yuvarlandı. Geçmiş ve R sabit. Konum toleransı 1 birim.',sonuc={})
    for olcek in (.5,1,1.5,2):
        z=x.copy()
        z[:,1]=x[:,0]+np.rint((x[:,1]-x[:,0])*olcek).astype(int)
        z[:,2:]=np.rint(x[:,2:]*olcek).astype(int)
        if z.min() < -128 or z.max()>127:raise OverflowError('int8')
        z=z.astype('i1')
        np.testing.assert_array_equal(isaret(z),isaret(x))
        np.testing.assert_array_equal(z[:,1].astype(int)-z[:,0],(x[:,1]-x[:,0])*olcek)
        grup=rapor['sonuc'][str(olcek)]={}
        for ad,w in p.items():
            v,y,_=basla(w,h,z)
            tam=(v.argmax(-1)==hedef).all(1)
            yakin=(np.linalg.norm(y-d['y'][:,0]*olcek,axis=-1)<=1).all(1)
            grup[ad]=dict(eylem=int(tam.sum()),cizim=int((tam&yakin).sum()))
        print(olcek,grup)
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()
