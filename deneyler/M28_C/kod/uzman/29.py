"""25. deneyde hareket ve yön izdüşümünün ilk karara etkilerini ayrı ölç."""
import json,sys
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from motor.ag import Motor,basla,ilk_ozellik,baglam,oku
from bellek import tur
from sinav_veri import dunya

def main():
    n,kok=128,280125
    v=dunya('B',n=n,kok=kok)
    h=tur(v['h'])
    x=v['x'][:,0].astype(int)
    hedef=v['a'][:,0]
    z=x.copy()
    z[:,1]=x[:,0]+np.rint((x[:,1]-x[:,0])*.5).astype(int)
    z[:,2:]=np.rint(x[:,2:]*.5).astype(int)
    assert z.min()>=-128 and z.max()<=127
    ham=[z.astype('i1'),x.astype('i1')]
    (t,dh,eh),(t2,df,ef)=[ilk_ozellik(h,u) for u in ham]
    np.testing.assert_array_equal(t,t2)
    np.testing.assert_allclose(dh*2,df,atol=1e-14,rtol=0)
    # Güç etiketleri yalnız dış sayım içindir.
    eski=h.astype(int).reshape(n,8,5,14,2)
    tercih=np.sign(np.einsum('necip,neip->nc',eski[:,:,1:4],eski[:,:,4]))
    zayif=np.abs((np.sign(ef)*tercih[:,None]).sum(-1))==1
    rapor=dict(kabul_disi=True,kume='B',kok=kok,dunya=n,sahne='4+2',
        yontem='İç temsilde d ve E·d ayrı değiştirildi. Yarım ölçek her iki vektörün birlikte küçültüldüğü 25. deneyden gelir. Sürekli konum puanlanmadı. Sabit sayılan hareketler yalnız altı etkin nokta üzerinden hesaplandı.',
        sonuc={})
    for s in (111,222,333):
        p=Motor(K/'egitim'/f'C{s}.npz').p
        _,c=baglam(p,t)
        grup=rapor['sonuc'][f'C{s}']={}
        for ad,i,j in [('yarim',0,0),('yalniz_d_tam',1,0),('yalniz_izdusum_tam',0,1),('tam',1,1)]:
            logits,y=oku(p,(dh,df)[i],((eh,ef)[j]@c)[:,None])
            if i==j:
                puan,yer,_=basla(p,h,ham[i])
                np.testing.assert_array_equal(logits[:,0],puan)
                np.testing.assert_array_equal(y[:,0],yer)
            secim=logits[:,0].argmax(-1)
            dogru=secim==hedef
            grup[ad]=dict(eylem=int(dogru.all(1).sum()),etkin_dogru=int(dogru[hedef>0].sum()),
                          etkin_sabit_sanilan=int((secim[hedef>0]==0).sum()),etkin_toplam=int((hedef>0).sum()),
                          zayif_sabit=int(((secim==0)&zayif).sum()),zayif_toplam=int(zayif.sum()))
        print(s,grup)
    rapor['iki_ucta_puan_ve_konum_birebir']=True
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
