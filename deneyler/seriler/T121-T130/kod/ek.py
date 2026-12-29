"""Ana deneyden sonra seçilmiş ek sınama. T130 yargısını değiştirmez."""
from deney import *
import csv

def agirlik(t,b,k,dene):
    eski=b.oku(k)
    w={a:1 for a in t}
    iz=[];say=Counter()
    for adim in range(7):
        toplam=sum(w.values())
        def olcu(j):
            fark=abs(toplam-2*sum(w[a] for a in t if t[a][j]))
            return fark,say[j],j
        j=min(range(len(t[eski])),key=olcu)
        say[j]+=1
        act=t[eski][j]^(say[j]%2)
        odul=dene('gec_ara',None,j,act)
        iz.append(('gec_ara',j,act,odul))
        for a in t:
            if (t[a][j]==act)==bool(odul):w[a]*=5
    iyi=max(w.values())
    kalan=[a for a,v in w.items() if v==iyi]
    alarm=eski not in kalan
    if not alarm or len(kalan)!=1:return eski,alarm,False,False,iz
    aday=kalan[0]
    assert b.oner(k,aday,1)
    fark=[j for j in range(len(t[eski])) if t[eski][j]!=t[aday][j]]
    for i in range(5):
        j=fark[i%len(fark)]
        act=t[aday][j]^(i%2)
        odul=dene('gec',None,j,act)
        iz.append(('gec',j,act,odul))
        assert b.kanit(k,aday,2+i,1 if (act==t[aday][j])==bool(odul) else -1)
        if b.aday(k) is None:break
    return b.oku(k),alarm,False,True,iz

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    kollar=('etkin','gec','agirlik')
    toplam={tip:{kol:Counter() for kol in kollar} for tip in ORTAM}
    satir=[]
    for seed in range(13180,13196):
        y,g,es=egit(seed,8)
        r=random.Random(720000+seed)
        raw=y.b.dump()
        for j,k in enumerate(S):
            rr=r.sample([True,False]*5,10)
            for i,degisim in enumerate(rr):
                diger=r.choice([a for a in S if a!=k])
                gercek,yanlis=(diger,k) if degisim else (k,diger)
                noise={z:[[int(r.random()<.1) for _ in range(12)] for j in range(8)] for z in ('ara','ref','gec_ara','anlik','gec')}
                for tip in ORTAM:
                    sat=[seed,j,i,tip,int(degisim),S.index(gercek)]
                    for kol in kollar:
                        b=Koru.restore(raw)
                        o=Dunya(g,gercek,yanlis,tip,noise)
                        res=agirlik(y.t,b,k,o.dene) if kol=='agirlik' else karar(y.t,b,k,o.dene,kol)
                        v,f,_,aday,iz=res
                        b=Koru.restore(b.dump())
                        assert b.oku(k)==v and len(iz)<=12
                        if v!=k:assert b.geri_al(k) and b.oku(k)==k
                        z=toplam[tip][kol]
                        z.update(dict(n=1,degisim=int(degisim),saglam=int(not degisim),
                          aday=int(aday),duzelen=int(degisim and v==gercek),bozulan=int(not degisim and v!=k),
                          yanlistan_yanlisa=int(degisim and v!=k and v!=gercek),eylem=len(iz),
                          gecikmeli=sum(a[0].startswith('gec') for a in iz)))
                        z['en_cok']=max(z['en_cok'],len(iz))
                        sat+=[S.index(v),len(iz)]
                    satir.append(sat)
    for tip,gr in toplam.items():
        for kol,z in gr.items():z['gecti']=gecer(z)
        print(tip,[(k,z['duzelen'],z['bozulan'],z['yanlistan_yanlisa'],z['eylem'],z['gecikmeli']) for k,z in gr.items()])
    (OUT/'ek.json').write_text(json.dumps(toplam,indent=2)+'\n')
    with (OUT/'ek.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('kok eski tekrar ortam degisim gercek etkin deneme1 gec deneme2 agirlik deneme3'.split())
        w.writerows(satir)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimler açık olmalı')
    run()
