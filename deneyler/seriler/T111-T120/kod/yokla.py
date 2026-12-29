"""Eylem sonucundan aday elemek için gerçek ikili ödül gerektiren deneme düzeneği."""
from kos import *
from hat import adres
from collections import Counter

def politika(ag,aday,baglam):
    return {k:tuple(ag.predict(k,c) for c in baglam) for k in aday}

def sinama(tablo,ilk,dene,tekrar=1):
    """Doğru kimlik bu işleve girmez. dene(bağlam sırası,eylem) yalnızca 0 veya 1 döner."""
    if ilk not in tablo:return None,False,0
    if tekrar not in (1,3):raise ValueError('deneme')
    kalan=list(tablo)
    sec=list(range(len(tablo[ilk])))
    n=0
    while len(kalan)>1 and sec:
        def ayir(i):
            return abs(2*sum(tablo[k][i] for k in kalan)-len(kalan))
        j=min(sec,key=ayir)
        if ayir(j)==len(kalan):break
        sec.remove(j)
        act=tablo[ilk][j]
        odul=sum(dene(j,act) for _ in range(tekrar))
        n+=tekrar
        kabul=odul*2>tekrar
        kalan=[k for k in kalan if (tablo[k][j]==act)==kabul]
    return kalan[0] if len(kalan)==1 else None,ilk not in kalan,n

def egit(i,h):
    h.net=Ag()
    ctx=[metin('deneme '+str(j)) for j in range(4)]
    r=random.Random(72002+i)
    gizli=[r.sample([0,1]*5,10) for _ in ctx]
    for _ in range(32):
        for j in r.sample(range(40),40):
            c,d=divmod(j,10)
            a=h.net.predict(T[d],ctx[c])
            if a is None:a=0
            h.net.learn(T[d],ctx[c],a,int(gizli[c][d]==a))
    tab=politika(h.net,h.g[MET],ctx)
    ok=sum(tab[T[j]][c]==gizli[c][j] for c in range(4) for j in R)
    return gizli,tab,ok

def deney():
    w,wn=[list(map(png,x)) for x in resimler()]
    ds=load_digits()
    data=[np.rint(ds.images[ds.target==j]*255/16).astype('u1') for j in R]
    d=recordings()
    sonuc=defaultdict(Counter)
    aktar=defaultdict(Counter)
    ogrenme=[];boyut=[]
    for i in range(8):
        h,u,ag0,oldq,newq,zor,cift,tablo=setler(i,data,w,wn,d)
        gizli,tab,ok=egit(i,h)
        ogrenme.append(ok);boyut.append(len(h.dump()))
        # Tam ses ve ham kamera yolunda gürültüsüz bilinen doğru ve tutarlı yanlış çift.
        ornek=[(ad,h.cift(p,v,metin('deneme 0'))[0],j) for ad,p,v,j in cift if ad=='ortak_sapma']
        for j in R:
            aks=h.b.recall(adres(MET,T[j]))
            v=next(g for gi,g in enumerate(h.g[GOR]) if h.g[SES][h.l.predict(gi)]==aks)
            a=h.cift(paket(SES,aks,0,0),paket(KAM,v,0,0),metin('deneme 0'))[0]
            ornek.extend([('uyum',a,j)]*5)
        assert len(ornek)==100 and all((k==T[j])==(ad=='uyum') for ad,k,j in ornek)
        for mode in ('temiz','gurultu','ortak'):
            for tekrar in (1,3):
                for ix,(ad,k,j) in enumerate(ornek):
                    r=random.Random(810000+i*10000+ix)
                    ters=[[int(r.random()<.10) for _ in range(3)] for _ in range(4)]
                    def cevap(c,a):
                        nesne=T.index(k) if mode=='ortak' else j
                        return int(gizli[c][nesne]==a)^(ters[c].pop() if mode=='gurultu' else 0)
                    v,f,n=sinama(tab,k,cevap,tekrar)
                    z=sonuc[f'{mode}_{tekrar}_{ad}']
                    z.update(dict(n=1,ilk_dogru=int(k==T[j]),fark=int(f),yanit=int(v!=None),dogru=int(v==T[j]),
                             yanlis=int(v!=None and v!=T[j]),cekimser=int(v==None),eylem=n))
                # Kalıcı düzeltme. Gerçek ses kodunda yanlış sözcük, hedef yalnız ortamda.
                m=Hat.restore(h.dump())
                duy=[m.b.recall(adres(MET,t)) for t in T]
                for j,x in enumerate(duy):
                    if j%2==0:
                        for a in [3000,4000]:m.b.add(adres(SES,x),T[(j+1)%10],a+j)
                m.b.sleep()
                once=[m.oku(paket(SES,x,0,0)) for x in duy]
                assert sum(k==T[j] for j,k in enumerate(once))==5
                for j,(x,k) in enumerate(zip(duy,once)):
                    oy=[]
                    for a in [5000,6000]:
                        r=random.Random(910000+i*10000+j+a)
                        ters=[[int(r.random()<.10) for _ in range(3)] for _ in range(4)]
                        def yanit(c,act):
                            hedef=T.index(k) if mode=='ortak' else j
                            return int(gizli[c][hedef]==act)^(ters[c].pop() if mode=='gurultu' else 0)
                        oy.append(sinama(tab,k,yanit,tekrar)[0])
                    if oy[0]==oy[1] and oy[0] is not None and oy[0]!=k:
                        for a in [5000,6000]:m.b.add(adres(SES,x),oy[0],a+j)
                m.b.sleep()
                m=Hat.restore(m.dump())
                for j,x in enumerate(duy):
                    v=m.oku(paket(SES,x,0,0))
                    once_ok=once[j]==T[j]
                    sonra_ok=v==T[j]
                    aktar[f'{mode}_{tekrar}'].update(dict(n=1,ilk_yanlis=int(not once_ok),
                      duzelen=int(not once_ok and sonra_ok),bozulan=int(once_ok and not sonra_ok),
                      silinen=int(v==None),kalan_yanlis=int(not sonra_ok)))
    z=dict(kalici=aktar,yoklama=sonuc,egitim_40_uzerinden=ogrenme,bayt=boyut)
    (OUT/'yoklama.json').write_text(json.dumps(z,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(ogrenme,boyut)
if __name__=='__main__':deney()
