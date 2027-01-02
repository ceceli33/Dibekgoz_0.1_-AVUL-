"""M28-C ek tanı. Bir tercih gözlenemezken karşıt hedefleri birlikte bilme denetimi."""
import sys,json
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from motor.ag import Motor,basla
from bellek import tur
from sinav_veri import dunya

def hakem(h,x):
    gecmis=h.astype(int).reshape(len(h),8,5,14,2)
    son=gecmis[:,:,4]
    tercih=np.sign(np.einsum('necip,neip->nc',gecmis[:,:,1:4],son))
    assert np.all(np.abs(tercih)==1)
    goruntu=x.astype(int).reshape(len(x),5,14,2)
    d=goruntu[:,1]-goruntu[:,0]
    ipucu=np.sign(np.einsum('ncip,nip->nci',goruntu[:,2:],d))
    puan=(ipucu*tercih[:,:,None]).sum(1)
    return np.where((d!=0).any(-1),np.where(puan>0,1,2),0),tercih

def main():
    veri=dunya('B',n=128,kok=280124)
    h,x=veri['h'],veri['x'][:,0]
    a,s=hakem(h,x)
    np.testing.assert_array_equal(a,veri['a'][:,0])
    c= np.any(h[:,:,1:4]!=0,axis=-1)
    assert (c.sum(-1)==1).all()
    modeller={str(t):Motor(K/'egitim'/f'C{t}.npz').p for t in (111,222,333)}
    rapor=dict(kabul_disi=True,kume='B',kok=280124,dunya=128,
        secim='Her gizlenen tür için yalnız iki doğru eylem dizisi farklıysa eşe dahil edilir.',
        yontem='Eksik türün tüm geçmiş olayları, kalan ilk olayla değiştirilir.',turler=[])
    for j in range(3):
        kayip=c[:,:,j]
        b=h.copy()
        b[:,:,4]=np.where(kayip[...,None],veri['ht'][:,:,4],h[:,:,4])
        a2,s2=hakem(b,x)
        np.testing.assert_array_equal(s2,s*np.where(np.arange(3)==j,-1,1))
        fark=(a!=a2).any(-1)
        n=int(fark.sum())
        assert n>0
        ilk=(~kayip).argmax(1)
        def gizle(eski):
            return np.where(kayip[...,None,None],eski[np.arange(len(h)),ilk][:,None],eski)[fark]
        gor=tur(np.concatenate([gizle(h),gizle(b)]))
        gorx=np.concatenate([x[fark],x[fark].copy()])
        np.testing.assert_array_equal(gor[:n],gor[n:])
        np.testing.assert_array_equal(gorx[:n],gorx[n:])
        assert not gor[:,:,j+1].any()
        hedef=np.concatenate([a[fark],a2[fark]])
        acik=tur(np.concatenate([h[fark],b[fark]]))
        o=dict(tur=j+1,ayri_hedefli_es=n,ayni_girdi=n,tekil=2*n,sonuclar={})
        for ad,p in modeller.items():
            v,y,_=basla(p,gor,gorx)
            np.testing.assert_array_equal(v[:n],v[n:])
            np.testing.assert_array_equal(y[:n],y[n:])
            tam=(v.argmax(-1)==hedef).all(-1)
            cift=int((tam[:n]&tam[n:]).sum())
            assert cift==0 and tam.sum()<=n
            temel=(basla(p,acik,gorx)[0].argmax(-1)==hedef).all(-1)
            o['sonuclar'][ad]=dict(eksik_tekil=int(tam.sum()),eksik_cift=cift,
                tam_tekil=int(temel.sum()),tam_cift=int((temel[:n]&temel[n:]).sum()))
        rapor['turler'].append(o)
    rapor['ok']=True
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
