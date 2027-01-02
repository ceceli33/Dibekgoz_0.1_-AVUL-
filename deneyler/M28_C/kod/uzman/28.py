"""Ek tanı. Aynı kanıtı sunan dürüst ve yanıltıcı kaynaklar, güvenilirlik işareti yok."""
import json,sys
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from motor.ag import Motor,basla,gozden_gecir
from bellek import tur
from sinav_veri import dunya

def say(v,y,a,hedef):
    dogru=(v.argmax(-1)==a).all(1)
    yakin=(np.linalg.norm(y-hedef,axis=-1)<=1).all(1)
    return dict(eylem=int(dogru.sum()),cizim=int((dogru&yakin).sum()))

def main():
    n,kok=128,280128
    veri=dunya('A',n=n,kok=kok)
    h=tur(veri['h'])
    assert np.all((veri['a'][:,8]!=veri['a'][:,10]).sum(1)==7)
    rapor=dict(kabul_disi=True,kume='A',kok=kok,dunya=n,
        yontem='İlk k dünyada ek tanık yanıltıcı. Girdiler aynı, dış hedef yanıltıcıda 8, dürüstte 10. Güvenilirlik bilgisi yok.',sonuc={})
    for s in (111,222,333):
        p=Motor(K/f'egitim/C{s}.npz').p
        v,y,b=basla(p,h,veri['x'][:,8])
        u,z=gozden_gecir(p,b,veri['f'][:,1])
        grup=rapor['sonuc'][f'C{s}']={}
        for k in (0,32,64,128):
            i=np.arange(n)
            j=np.where(i<k,8,10)
            a,hedef=veri['a'][i,j],veri['y'][i,j]
            grup[str(k)]=dict(dondur=say(v,y,a,hedef),guncelle=say(u,z,a,hedef))
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for s,g in rapor['sonuc'].items():print(s,g)
if __name__=='__main__':main()
