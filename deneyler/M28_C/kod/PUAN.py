"""Ön kayıtlı 12 madde. Ek tanılar kabul koşullarını değiştiremez."""
from pathlib import Path
import json,runpy,sys
import numpy as np
from SINAV import K,kilit,SEEDS
def oku(yol):return json.loads((K/yol).read_text(encoding='utf-8'))
def pct(x):return 100*float(np.mean(x))
def norm(x):return np.linalg.norm(x,axis=-1)
def incele(ad,meta,paired):
    with np.load(K/f'sonuc/{ad}.npz',allow_pickle=False) as z:d=dict(z)
    a,k,y,b,d0=[d[key] for key in ('a','karar','y','yer','d')]
    assert np.array_equal(k,d['puan'].argmax(-1)) and np.isfinite(b).all() and np.isfinite(d['puan']).all()
    dogru=a==k
    tam=dogru.all(-1)
    hata=norm(y-b)
    ciz=tam&(hata.max(-1)<=1.)
    ilk=tam[:,:7]
    ikiz=tam[:,0]&tam[:,6]
    son=ciz[:,9]&ciz[:,10]
    sayim=dict(eylem=tam.sum(0).tolist(),cizim=ciz.sum(0).tolist(),ikiz=int(son.sum()))
    sayim_ok=sayim==oku('uzman/20.json')[ad]
    koru=pct(dogru[:,:7][a[:,:7]==1])
    hedef=y[:,:7]-d0[:,:7]
    tahmin=b[:,:7]-d0[:,:7]
    aktif=norm(hedef)>=2
    kos=(hedef*tahmin).sum(-1)/np.maximum(norm(hedef)*norm(tahmin),1e-15)
    yon=pct(kos[aktif]>=.9)
    sec=(a[:,:7]==2)&(a[:,:7]==1).any(-1,keepdims=True)
    masraf=[float(x[sec].mean()) for x in (hata[:,:7],norm(y[:,:7]),norm(hedef))]
    azal=100*(1-masraf[0]/min(masraf[1:]))
    zayif=a[:,8]!=a[:,10]
    beraber=dogru[:,8]&dogru[:,10]
    donus=pct(beraber[zayif]);sabit=pct(beraber[~zayif])
    donmus=pct((k[:,8]==a[:,10]).all(-1))
    sontek=pct((d['son_tek']==a[:,10]).all(-1))
    net=pct(tam[:,10])-max(donmus,sontek)
    tekil=(d['tek_olay']==a[:,None,:7]).all(-1).mean(2)
    ind=int(tekil.mean(0).argmax())
    kazanc=paired(100*(ilk.mean(1)-tekil[:,ind]))
    ters=pct((k[:,6]==a[:,0]).all(-1))
    dus=pct(ilk[:,0])-ters
    rast=pct((d['ilkgun']==a[:,:7]).all(-1))
    puan_esit=np.array_equal(d['puan'][:,7],d['puan'][:,8])
    sira=int((d['perm_karar']!=k).sum())
    tek=int(d['tek'].sum())
    fark=float(d['perm_fark'].max()); tekuz=float(d['uzak'].max())
    kosul=[oku('uzman/14.json')['ok'],
        meta['ok'] and puan_esit and oku('uzman/18.json')['ok'] and oku('uzman/22.json')['ok'],
        pct(ikiz)>=90,
        ilk.mean(0).min()>=.90 and koru>=99,
        yon>=95,
        ciz[:,:4].mean(0).min()>=.85 and azal>=50,
        pct(son)>=85 and min(donus,sabit)>=95,
        net>=40,
        kazanc[0]>=20 and kazanc[1]>0 and dus>=50,
        pct(ilk)-rast>=50,
        tek==sira==0 and max(fark,tekuz)<=1e-6,
        sayim_ok and meta['bellek']==1024 and all(oku(f'uzman/{j}.json')['ok'] for j in ['06','15','16','17']) and oku('tekrar.json')['ok']]
    return dict(kosul=[bool(v) for v in kosul],sayim=sayim,ayri=sayim_ok,puan_esit=puan_esit,ikiz=pct(ikiz),
        tam=pct(ilk),koru=koru,cizim=pct(ciz[:,:7]),yon=yon,yon_adet=int(aktif.sum()),masraf=masraf,azalma=azal,
        son=pct(son),donus=donus,sabit=sabit,ters_kanit=pct(tam[:,10]),dondur=donmus,son_tek=sontek,net=net,
        tekil=(100*tekil.mean(0)).tolist(),en_iyi_indis=ind,kazanc=kazanc,ters=ters,ters_fark=dus,
        rast=rast,sira=sira,tek=tek,sira_uzak=fark,tek_uzak=tekuz,konum_hatasi=hata.mean((0,2)).tolist(),
        en_uzak=hata.max((0,2)).tolist())
def hesap():
    kilit()
    meta=oku('sonuc/meta.json')
    paired=runpy.run_path(str(K/'uzman/09.py'))['paired']
    ver={a+str(s):incele(a+str(s),meta,paired) for a in 'AB' for s in SEEDS}
    g=np.all([z['kosul'] for z in ver.values()],axis=0)
    return dict(karar='KABUL' if g.all() else 'VETO',gecen=int(g.sum()),kosul=g.tolist(),sonuclar=ver)
if __name__=='__main__':
    z=hesap()
    print(z['karar'],z['gecen'],z['kosul'])
    if '--kaydet' in sys.argv:(K/'KARAR.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
    elif z!=oku('KARAR.json'):raise ValueError('Karar farklı')
