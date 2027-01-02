"""Ek tanı. İlk k geçmiş olayın yalnız Z bağlantılarını ters çevir, bugünkü hedefi koru."""
import sys,json
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
import bellek,sinav_veri
from motor.ag import Motor,basla
def main():
    n,kok=128,280123
    d=sinav_veri.dunya('A',n=n,kok=kok)
    p={f'C{s}':Motor(K/f'egitim/C{s}.npz').p for s in (111,222,333)}
    rapor=dict(kabul_disi=True,kume='A',kok=kok,dunya=n,sahne='4+2',sonuc={})
    for k in (0,1,2,3,4,8):
        h=d['h'].copy()
        h[:,:k,4]=d['ht'][:,:k,4]
        assert np.all(np.any(h[:,:k,4]!=d['h'][:,:k,4],axis=2))
        acilan=bellek.tur(h)
        grup=rapor['sonuc'][str(k)]={}
        for ad,w in p.items():
            v,y,_=basla(w,acilan,d['x'][:,0])
            tam=(v.argmax(-1)==d['a'][:,0]).all(-1)
            yakin=(np.linalg.norm(y-d['y'][:,0],axis=-1)<=1).all(-1)
            grup[ad]=dict(eylem=int(tam.sum()),cizim=int((tam&yakin).sum()))
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,indent=2)+'\n',encoding='utf-8')
    for k,g in rapor['sonuc'].items():print(k,[(v['eylem'],v['cizim']) for v in g.values()])
if __name__=='__main__':main()
