"""T129 ve T130. Yanıtı saklayan ortam ile ağ ayrı nesnelerdir."""
from sorgu import *
from duyu import WEB,GOR,KAM
from sinir import Ag
from collections import Counter,defaultdict
import argparse,hashlib,json,random,statistics
import os
OUT=Path(os.environ.get("AVUL130_OUT", ROOT / "sonuc"))
def galeri():
    dosya=TABAN/"ilk.bgt"
    if not dosya.is_file():
        raise FileNotFoundError("Önce T111-T120 altında python3 -B kod/ornek_uret.py çalıştırın.")
    return dosya.read_bytes()
S=tuple(metin(a) for a in 'sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split())
KOLLAR=('dondur','dogrudan','refsiz','dort','sabit4','ayni','etkin','gec')
ORTAM=('temiz','gurultu','ters','hedef','ortak')

def egit(seed,n):
    h=Hat.restore(galeri())
    r=random.Random(seed*31+29)
    dunya=[r.sample([0,1]*5,10) for _ in range(n)]
    g={k:tuple(x[i] for x in dunya) for i,k in enumerate(S)}
    ctx=kosullar(n)
    ag=Ag(capacity=n,mode='ham' if n==8 else 'karma')
    tablo={}
    for _ in range(32):
        for m in r.sample(range(n*10),n*10):
            j,d=divmod(m,10)
            a=ag.predict(S[d],ctx[j])
            if a is None:a=0
            odul=int(a==dunya[j][d])
            ag.learn(S[d],ctx[j],a,odul)
            v=tablo.get((S[d],j),0)
            tablo[S[d],j]=v if v==dunya[j][d] else 1-v
    h.net=ag
    y=Hat130(h,n)
    es=sum(y.t[k][j]==tablo[k,j] for k in S for j in range(n))
    return y,g,es

def sunum(h):
    giris=defaultdict(list)
    for t in (SES,GOR,WEB,MET,KAM):
        for x in h.g[GOR if t==KAM else t]:
            p=paket(t,x,1,1)
            k=h.oku(p)
            if k is None:raise ValueError('Temel iz eksik')
            giris[k].append(p)
    assert set(giris)==set(S) and all(len(v)==5 for v in giris.values())
    return giris

class Dunya:
    def __init__(self,g,dogru,yalan,tip,noise):
        self.g=g
        self.dogru=dogru
        self.yalan=yalan
        self.tip=tip
        self.noise=noise
        self.c=Counter()
    def dene(self,yol,ref,j,a):
        # Yalnız ödül. Gerçek sözcük seçim kuralına verilmez.
        anlik=yol in ('ara','ref','anlik')
        k=ref if ref is not None else self.dogru
        if ref is None and (self.tip=='ortak' or (self.tip=='hedef' and anlik)):
            k=self.yalan
        ok=int(self.g[k][j]==a)
        if self.tip=='ters' and anlik:ok^=1
        if self.tip=='gurultu':
            key=(yol,j)
            ok^=self.noise[yol][j][self.c[key]]
            self.c[key]+=1
        return ok

def gecer(z):
    return z['bozulan']*20<=z['saglam'] and z['duzelen']*10>=7*z['degisim'] and z['en_cok']<=12

def satirlar(seed):
    env={n:egit(seed,n) for n in (4,8)}
    y,g,es=env[8]
    assert all(g[k][:4]==env[4][1][k] for k in g)
    paketler=sunum(y.h)
    bank={n:o.b.dump() for n,(o,_,_) in env.items()}
    bilgi=dict(tohum=seed,ogrenilen4=env[4][2],ogrenilen8=es,boy=len(y.dump()),
               ayrik4=len(set(env[4][0].t.values())),ayrik8=len(set(y.t.values())))
    c=defaultdict(Counter)
    maxcost=Counter()
    r=random.Random(720000+seed)
    rows=[]
    for j0,k0 in enumerate(S):
        et=r.sample([False,True]*5,10)
        for i,degisim in enumerate(et):
            p=paketler[k0][i%5]
            k=y.h.oku(p)
            assert k==k0
            diger=r.choice([x for x in S if x!=k])
            gercek,yanlis=(diger,k) if degisim else (k,diger)
            noise={z:[[int(r.random()<.1) for _ in range(5)] for j in range(8)]
                   for z in ('ara','ref','gec_ara','anlik','gec')}
            for tip in ORTAM:
                for kol in KOLLAR:
                    n=4 if kol=='dort' else 8
                    m=Koru.restore(bank[n])
                    world=Dunya(g,gercek,yanlis,tip,noise)
                    result,alarm,ters,aday,iz=karar(env[n][0].t,m,k,world.dene,kol)
                    assert len(iz)<=12
                    degisti=result!=k
                    if kol!='dogrudan':
                        m=Koru.restore(m.dump())
                        assert m.oku(k)==result
                        if degisti:assert m.geri_al(k) and m.oku(k)==k
                    key=(tip,kol)
                    z=c[key]
                    z.update(dict(n=1,degisim=int(degisim),saglam=int(not degisim),
                      fark=int(degisim and alarm),yanlis_alarm=int(not degisim and alarm),
                      aday=int(aday),ters=int(ters),duzelen=int(degisim and result==gercek),
                      bozulan=int(not degisim and degisti),yanlistan_yanlisa=int(degisim and degisti and result!=gercek),
                      yanlis_kaldi=int(result!=gercek),eylem=len(iz),gecikmeli=sum(a[0].startswith('gec') for a in iz),
                      geri_donus=int(degisti and kol!='dogrudan')))
                    maxcost[key]=max(maxcost[key],len(iz))
                    if kol=='etkin':rows.append([seed,j0,i,tip,int(degisim),int(alarm),int(aday),S.index(gercek),S.index(result),len(iz)])
    for key in c:c[key]['en_cok']=maxcost[key]
    return bilgi,c,rows

def ikiz(seed):
    y,g,_=egit(seed,8)
    h1=0;h2=0;ortak=0
    for j,k in enumerate(S):
        dig=S[(j+1)%10]
        r=[]
        for gercek,yanlis,tip in [(dig,k,'temiz'),(k,dig,'ortak')]:
            b=Koru.restore(y.b.dump())
            o=Dunya(g,gercek,yanlis,tip,{})
            z=karar(y.t,b,k,o.dene,'etkin')
            r.append((z,b.dump()))
        assert r[0]==r[1]
        ortak+=1;h1+=int(r[0][0][0]==dig);h2+=int(r[1][0][0]==k)
    return dict(es=ortak,degisimi_ogrendi=h1,eskiyi_korudu=h2)

def kayit(seed):
    # Dış bellek ağın duyusal yoluna gerçekten bağlı mı?
    y,g,_=egit(seed,8)
    pp=sunum(y.h)
    sonuc=Counter()
    raw=y.dump()
    for k in S:
        # Tekil kodlu bir hedef, yalnız tekrar ve kayıt yolu için, başarı puanına dahil edilmez.
        sec=next((x for x in S if x!=k and list(y.t.values()).count(y.t[x])==1),None)
        if sec is None:continue
        z=Dunya(g,sec,k,'temiz',{})
        q=y.yokla(pp[k][0],z.dene)
        sonuc['deneme']+=1
        if q[0]==sec:
            sonuc['degisim']+=1
            sonuc['bes_kanal']+=int(all(y.oku(p)==sec for p in pp[k]))
    kayit=y.dump()
    yy=Hat130.restore(kayit)
    assert all(y.oku(p)==yy.oku(p) for k in S for p in pp[k])
    assert len(kayit)<65536
    for k in S:
        if yy.b.geri_al(k):
            assert all(yy.oku(p)==k for p in pp[k])
            sonuc['geri_al']+=1
    a=Hat130.restore(raw)
    k,ad=S[0],S[1]
    assert a.b.oner(k,ad,1)
    a.sayac=7
    assert a.b.kanit(k,ad,2,1) and a.b.kanit(k,ad,3,1)
    b=Hat130.restore(a.dump())
    assert b.b.oku(k)==k and not b.b.kanit(k,ad,3,1)
    for m in (a,b):assert m.b.kanit(k,ad,4,1)
    assert a.dump()==b.dump() and b.b.oku(k)==ad
    for j in range(len(kayit)):
        try:Hat130.restore(kayit[:j]+bytes([kayit[j]^1])+kayit[j+1:])
        except ValueError:continue
        raise ValueError('Bozuk durum kabulü')
    sonuc.update(dict(baslangic=len(raw),son=len(kayit),bozuk_red=len(kayit),devam=1))
    return dict(sonuc)

def calistir(tur):
    import csv
    OUT.mkdir(parents=True,exist_ok=True)
    seeds=range(12900,12908) if tur==129 else range(13000,13016)
    totals=defaultdict(Counter)
    kok=[];ik=Counter();rows=[]
    for seed in seeds:
        b,c,r=satirlar(seed)
        rows+=r
        b['kosullar']={tip:dict(c[tip,'etkin']) for tip in ORTAM}
        kok.append(b)
        for q,v in c.items():
            x=max(totals[q]['en_cok'],v['en_cok'])
            totals[q].update(v);totals[q]['en_cok']=x
        ik.update(ikiz(seed))
        print(seed,b['ogrenilen8'],b['boy'],flush=True)
    o={a:{k:dict(totals[a,k],gecti=gecer(totals[a,k])) for k in KOLLAR} for a in ORTAM}
    kontrol=kayit(seeds[0])
    z=dict(tur=tur,sonuclar=o,ikiz=ik,kayit=kontrol,kokler=kok,
           boyut=max([b['boy'] for b in kok]+[kontrol['son']]),etkin_gecis=sum(o[a]['etkin']['gecti'] for a in ORTAM))
    z['uygun']=z['etkin_gecis']==len(ORTAM) and z['boyut']<=8192
    prefix='t129' if tur==129 else 'kor_sinama'
    (OUT/(prefix+'.json')).write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
    with (OUT/(prefix+'.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('kok eski tekrar ortam degisim suphe aday gercek son eylem'.split())
        w.writerows(rows)
    return z

if __name__=='__main__':
    if not __debug__:raise ValueError('Denetimler açık olmalı')
    p=argparse.ArgumentParser()
    p.add_argument('tur',type=int,choices=(129,130))
    tur=p.parse_args().tur
    z=calistir(tur)
    for a in ORTAM:print(a,z['sonuclar'][a]['etkin'])
    print(z['ikiz'],z['kayit'])
