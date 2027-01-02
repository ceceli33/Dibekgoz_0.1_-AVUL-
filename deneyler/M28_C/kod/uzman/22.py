"""Bağımsız dış denetim. Yalnız ham girdilerden eylemleri ve yerleri doğrula."""
import json,sys
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K))
from sinav_veri import dunya

def tercih(kayit):
    n=len(kayit)
    h=kayit.astype(int).reshape(n,8,5,14,2)
    d,e,z=h[:,:,0],h[:,:,1:4],h[:,:,4]
    var=(e!=0).any(axis=(-2,-1))
    assert (var.sum(-1)==1).all() and np.all(np.sort(var.sum(1))==[2,3,3])
    tut=np.all(z==d,-1)
    assert np.all((d*d).sum(-1)==100) and np.all(tut.sum(-1)==7)
    assert (tut|(z==0).all(-1)).all()
    isaret=np.sign((e*d[:,:,None]).sum(-1))
    assert (abs(isaret).sum(2)==1).all()
    assert (abs(e-d[:,:,None]*isaret[...,None])<=1).all()
    # Her D'nin eşit sayıda paralel ve karşıt tanığı olmalı.
    yon=isaret.sum(2)
    kod=d[...,0]*100+d[...,1]
    assert np.array_equal(np.sort(np.where(yon>0,kod,2000),-1),np.sort(np.where(yon<0,kod,2000),-1))
    oneri=isaret*np.where(tut,1,-1)[:,:,None]
    sonuc=np.sign(oneri.sum((1,3)))
    assert (abs(sonuc)==1).all()
    assert (oneri==sonuc[:,None,:,None]*var[...,None]).all()
    return sonuc

def kontrol(ad):
    veri=dunya(ad)
    n=len(veri['x'])
    tercih1,tercih2=map(tercih,[veri['h'],veri['ht']])
    assert np.array_equal(veri['h'][:,:,:4],veri['ht'][:,:,:4])
    assert np.array_equal(tercih1,-tercih2)
    x=veri['x'].astype(int).reshape(n,9,5,14,2)
    assert np.array_equal(x[:,0],x[:,6]) and np.array_equal(x[:,7],x[:,8])
    d=x[:,:,1]-x[:,:,0]
    e=x[:,:,2:]
    isaret=np.sign((e*d[:,:,None]).sum(-1))
    assert (abs(e-isaret[...,None]*d[:,:,None])<=1).all()
    t=np.repeat(tercih1[:,None],9,axis=1)
    t[:,6]=tercih2
    ilk=(isaret*t[...,None]).sum(2)
    f=veri['f'].astype(int).reshape(n,2,3,14,2)
    yon=np.sign((f*d[:,7:,None]).sum(-1))
    assert (abs(yon).sum(2)==1).all()
    assert (abs(f-2*yon[...,None]*d[:,7:,None])<=1).all()
    ek=2*(yon*tercih1[:,None,:,None]).sum(2)
    assert (ek[:,0]==2*np.sign(ilk[:,7])).all() and (ek[:,0]==-ek[:,1]).all()
    zayif=abs(ilk[:,7])==1
    assert (zayif.sum(-1)==7).all()
    sonuc=np.concatenate([ilk,ilk[:,7:]+ek],1)
    a=np.where(sonuc==0,0,np.where(sonuc>0,1,2))
    assert np.array_equal(a,veri['a'])
    assert np.all((a[:,:9]==1).sum(2)==[2,0,7,1,14,0,4,7,7])
    assert np.all((a[:,:9]==2).sum(2)==[4,2,2,8,0,14,2,7,7])
    kayma=np.concatenate([d,d[:,7:]],1)
    assert np.array_equal(kayma,veri['d'])
    sakla=(a==1)[...,None]
    ort=(kayma*sakla).sum(2,keepdims=True)/np.maximum(1,sakla.sum(2,keepdims=True))
    cikti=np.where(sakla,kayma,np.where((a==2)[...,None],ort,0.))
    np.testing.assert_array_equal(cikti,veri['y'])
    return dict(dunya=n,gecmis=2*n,gecmis_nokta=2*n*8*14,amac_turu=len(np.unique(tercih1,axis=0)),
                ilk_etiket=n*9*14,son_etiket=n*2*14,zayif=int(zayif.sum()),guclu=int((~zayif).sum()),
                koordinat=n*11*14,hata=0)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Python -O kullanmayın')
    veri={ad:kontrol(ad) for ad in 'AB'}
    veri['ok']=True
    Path(__file__).with_suffix('.json').write_text(json.dumps(veri,indent=2)+'\n',encoding='utf-8')
    print(veri)
