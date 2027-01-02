"""Ek tanı. Sadece korunacak iki hareketi ve eş ipuçlarını ters çevir."""
from pathlib import Path
import sys,json
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
import sinav_veri,bellek
from motor.ag import Motor,basla

def main():
    n,kok=128,280127
    v=sinav_veri.dunya('B',n=n,kok=kok)
    kod=v['a'][:,0]
    d=v['d'][:,0].astype(int)
    g=(d*(kod==1)[...,None]).sum(1)/2
    sec=(g!=0).any(1)
    h=bellek.tur(v['h'][sec])
    x=v['x'][sec,0].copy()
    a=kod[sec]
    tut=a==1
    kur=a==2
    assert np.all(tut.sum(1)==2) and np.all(kur.sum(1)==4)
    u=x.astype(int).reshape(-1,5,14,2)
    yeni=u.copy()
    yeni[:,1][tut]=2*u[:,0][tut]-u[:,1][tut]
    for j in range(2,5):yeni[:,j][tut]*=-1
    assert np.array_equal(u[:,0],yeni[:,0])
    assert np.array_equal(u.transpose(0,2,1,3)[~tut],yeni.transpose(0,2,1,3)[~tut])
    for z in (u,yeni):
        proj=np.einsum('nkij,nij->nki',z[:,2:],z[:,1]-z[:,0])
        if z is u:ilk=proj
        else:np.testing.assert_array_equal(proj,ilk)
    x2=sinav_veri.i8(yeni.reshape(x.shape))
    y=v['y'][sec,0]
    y2=sinav_veri.hedef(yeni[:,1]-yeni[:,0],a)
    np.testing.assert_array_equal(y2,-y)
    np.testing.assert_array_equal(y2[kur],np.repeat(-g[sec],4,axis=0))
    rapor=dict(kabul_disi=True,kume='B',kok=kok,dunya=n,sahne='4+2',cift=int(sec.sum()),
               sifir_ortalama=int((~sec).sum()),kurulan_nokta=int(kur.sum()),sonuc={})
    def say(m):return int(np.sum(m))
    def norm(v):return np.linalg.norm(v,axis=-1)
    for t in (111,222,333):
        p=Motor(K/f'egitim/C{t}.npz').p
        s,b,_=basla(p,h,x)
        s2,b2,_=basla(p,h,x2)
        tam=(s.argmax(-1)==a).all(-1)&(norm(y-b)<=1).all(-1)
        tam2=(s2.argmax(-1)==a).all(-1)&(norm(y2-b2)<=1).all(-1)
        hat=norm(b2[kur]-y2[kur])
        delta=norm((b2-b)[kur]-(y2-y)[kur])
        rapor['sonuc'][f'C{t}']=dict(ilk=say(tam),ters=say(tam2),birlikte=say(tam&tam2),
            karsi_otelenen=say(hat<=1),yon_uyum=say((b2[kur]*y2[kur]).sum(1)>0),
            ortalama_hata=float(hat.mean()),en_buyuk_hata=float(hat.max()),
            yer_degisim_hatasi_en_cok_bir=say(delta<=1))
    metin=json.dumps(rapor,allow_nan=False,indent=2)
    Path(__file__).with_suffix('.json').write_text(metin+'\n',encoding='utf-8')
    print(metin)
if __name__=='__main__':main()
