"""Tek ağın önce ilk, sonra ek kanıtlı çıktısı. Hakem sonuçlara sonradan katılır."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
import sys,json,runpy
import numpy as np
from motor.ag import basla,gozden_gecir,Motor
from motor.hafiza import VerimliNet
from bellek import tur
from EGIT import check,init,SEEDS
K=Path(__file__).resolve().parent
def kilit():
    for a in ('KILIT','BASLANGIC','DONDU','SORU'):check(a+'.sha256')
def permute(x,s):
    v=x.reshape(len(x),-1,14,2)
    return np.take_along_axis(v,s[:,None,:,None],axis=2).reshape(x.shape)
def calis(p,h,ht,x,ek):
    puan=[];yer=[];ara=[]
    for j in range(9):
        v,y,b=basla(p,ht if j==6 else h,x[:,j])
        puan.append(v);yer.append(y)
        if j>=7:ara.append(b)
    for i,b in enumerate(ara):
        v,y=gozden_gecir(p,b,ek(i))
        puan.append(v);yer.append(y)
    return np.stack(puan,1),np.stack(yer,1)
def ilkler(p,h,ht,x):
    return np.stack([basla(p,ht if i==6 else h,x[:,i])[0].argmax(-1) for i in range(7)],1).astype('i1')
def sinav(s,h,ht,x,f,perm):
    m=Motor(K/'egitim'/f'C{s}.npz')
    p=m.p
    v,y=calis(p,h,ht,x,lambda i:f[:,i])
    karar=v.argmax(-1).astype('i1')
    yok=x[:,8].copy();yok[:,2:]=0
    _,_,b=basla(p,h,yok)
    son_tek=gozden_gecir(p,b,f[:,1])[0].argmax(-1).astype('i1')
    ilkgun=ilkler(init(s)[0],h,ht,x)
    def tekrarla(g,j):return np.repeat(g[:,j:j+1],8,1)
    tek_olay=np.stack([ilkler(p,tekrarla(h,j),tekrarla(ht,j),x) for j in range(8)],1)
    vp,yp=calis(p,permute(h,perm),permute(ht,perm),permute(x,perm),lambda i:permute(f[:,i],perm))
    geri=np.argsort(perm,axis=1)
    perm_karar=np.take_along_axis(vp.argmax(-1),geri[:,None],axis=2).astype('i1')
    perm_fark=np.abs(y-np.take_along_axis(yp,geri[:,None,:,None],axis=2)).max(axis=(2,3))
    tek=np.zeros((16,11),bool);uzak=np.zeros((16,11))
    for i in range(16):
        for g,idx in [(h,(0,1,2,3,4,5,7,8)),(ht,(6,))]:
            m.mem=VerimliNet()
            for olay in g[i]:m.yaz(olay)
            for j in idx:
                r=x[i,j,0].reshape(14,2).astype('d')
                out=m.calis(x[i,j],(lambda:f[i,j-7]) if j>=7 else None)
                def karsilastir(t,eylem,yer):
                    tek[i,t]=(karar[i,t]!=out[eylem]).any()
                    uzak[i,t]=np.abs(y[i,t]-(out[yer]-r)).max()
                karsilastir(j,'ilk','yer')
                if j>=7:karsilastir(j+2,'son','son_yer')
    return dict(puan=v,karar=karar,yer=y,son_tek=son_tek,ilkgun=ilkgun,tek_olay=tek_olay,
                perm_karar=perm_karar,perm_fark=perm_fark,tek=tek,uzak=uzak)
def main():
    if Path.cwd()!=K:raise ValueError('M28 dizininden çalıştırın')
    kilit()
    from sinav_veri import dunya
    out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
    veri={ad:dunya(ad) for ad in 'AB'}
    meta=runpy.run_path('uzman/21.py')['kontrol'](veri['A'],veri['B'])
    meta['bellek']=0
    for ad,d in veri.items():
        h,ht=tur(d['h']),tur(d['ht'])
        meta['bellek']+=len(h)+len(ht)
        for s in SEEDS:
            ham=sinav(s,h,ht,d['x'],d['f'],d['perm'])
            np.savez_compressed(out/f'{ad}{s}.npz',**ham,**{k:d[k] for k in ('d','a','y')})
            print(ad,s,'kaydedildi',flush=True)
    (out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    kilit()
if __name__=='__main__':main()
