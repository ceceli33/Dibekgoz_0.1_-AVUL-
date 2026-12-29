"""T113–119 bağımsız galeriler. Test zamanı girdisine dosya adı ve etiket verilmez."""
import os, csv, time, random, json, hashlib, statistics
from pathlib import Path
from collections import Counter,defaultdict
from sklearn.datasets import load_digits
from duyu import *
from hat import Hat,adres
from avul import ozet
from web_veri import resimler
from fsdd import recordings
from sinir import Ag
from yeni_ses import iz
BASE=Path(__file__).resolve().parent
OUT=BASE/'sonuc'
OUT.mkdir(exist_ok=True)
R=range(10)
SOZ='sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()
T=list(map(metin,SOZ))
C=list(map(metin,['sabah','akşam']))
def yaz(no,z):
    (OUT/f't{no}.json').write_text(json.dumps(z,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')

def reddet(fn):
    try:fn()
    except (ValueError,TypeError, OSError, SyntaxError):return 1
    return 0

# Bağlarca BAG-0008 tepe/hazirla.py içindeki iki işlem.
def spectrum(x):
    assert x.shape[-1]<=16384
    magnitude=abs(np.fft.rfft(x,n=16384,axis=-1)[...,2::2])
    return magnitude.reshape(*x.shape[:-1],16,256)
def nonuniform(m):
    z=m.reshape(*m.shape[:-2],4096)
    return np.concatenate([np.repeat(z[...,:1024],2,axis=-1),z[...,1024:2048],
           z[...,2048:].reshape(*z.shape[:-1],1024,2).max(-1)],-1).reshape(m.shape)

def aktarim(d,web):
    # 160 olayın ses adreslerini iki yöntemle baştan üret. İz arşivi gerekmez.
    rows = [f'{j}_{p}_{i}.wav' for j in range(10) for p in ('lucas','yweweler') for i in range(15,23)]
    def ayni(x):
        return ses(x)==nonuniform(spectrum(x)).argmax(1).astype('u1').tobytes()
    k=sum(ayni(wav(d/n)) for n in rows)
    p=paket(SES,ses(wav(d/rows[0])),339,7)
    hatali=[p[:i] for i in range(32)]+[p[:i]+bytes([p[i]^(1<<b)])+p[i+1:] for i in range(32) for b in range(8)]
    red=sum(reddet(lambda:ac(q)) for q in hatali)
    a=sum(reddet(q) for q in [lambda:pcm(b'xx'),lambda:pcm(bytes(640)),lambda:kare(bytes(3),1,1),
                                 lambda:kare(bytes(8*8*3),8,8),lambda:metin('  ')])
    png_red=sum(reddet(lambda:png(x[:-q])) for x in web for q in (1,4,8,12,16))
    return dict(eski_iz=k,n=len(rows),olay_bayt=len(p),iz_bayt=len(ac(p)[1]),bozuk_red=red,bozuk=len(hatali),
                eksik_bos_red=a,eksik_bos=5,png_red=png_red,png_toplam=len(web)*5,
                uygun=(k==len(rows)==160 and red==len(hatali) and a==5 and png_red==len(web)*5))

def degistir(x,r,s,ofset=0):
    return np.clip(np.rint(x*.88+15+r.normal(0,s,x.shape)+ofset),0,255).astype('u1')

def kamera(x,r,j):
    # Kayıtlı pikselleri ham 32×32 satırlara aç. Birbirini izleyen üç taşıma biçimi.
    y=degistir(np.repeat(np.repeat(x,4,axis=0),4,axis=1),r,6)
    if j%3==0:return kare(np.repeat(y[:,:,None],3,axis=2).tobytes(),32,32)
    if j%3==1:return kare(y.tobytes(),32,32,'GRAY')
    return kare(np.stack((y,np.full_like(y,128)),axis=2).tobytes(),32,32,'YUYV')

def setler(i,data,w,wn,klasor):
    rng=np.random.default_rng(221100+i)
    xs=[wav(klasor/f'{j}_lucas_{7+i}.wav') for j in R]
    im=[a[i] for a in data]
    gs=[list(map(ses,xs)),list(map(piksel,im)),list(map(piksel,w)),T]
    p=[rng.permutation(10) for _ in range(4)]
    bank=[[g[j] for j in ix] for g,ix in zip(gs,p)]+[[iz(xs[j]) for j in p[0]]]
    h=Hat(bank,411+i)
    # Üç eşli dış sunum. Galerideki örneğin ölçek ve konumu değişir.
    # Aynı asıl kayıt kullanıldığı için bunlar bağımsız tanık sayılamaz.
    for a in range(3):
        for j0 in rng.permutation(10):
            j=int(j0)
            vv=[ses(np.pad(xs[j]*(1+a/12),(a*5,0))),piksel(im[j]),piksel(w[j]),T[j]]
            k=[paket(t+1,b,a*100+j+1,a) for t,b in enumerate(vv)]
            assert h.gozlem(*k) and not h.gozlem(*k)
    assert h.b.bekleyen==90 and h.oku(paket(SES,gs[0][0],19,0)) is None
    h.b.sleep()
    assert not h.b.bekleyen
    # İki bağlamın eylemleri birbirinin tersi. Ödül öğrenmeye, etiket puanlamaya gider.
    u=[int(a) for a in rng.permutation([0,1]*5)]
    ag0=Ag()
    tablo={}
    for a in range(32):
        for jj in rng.permutation(20):
            j,c=divmod(int(jj),2)
            q=h.oku(paket(MET,T[j],a,744))
            if q is None:continue
            # Aynı geri bildirim hakkı. İkili ödülde yanlışsa öteki kol.
            e=tablo.get((q,C[c]),0)
            tablo[q,C[c]]=e if e==(u[j]^c) else 1-e
            for m,b in [(h.net,C[c]),(ag0,C[0])]:
                y=m.predict(q,b)
                if y is None:y=0
                m.learn(q,b,y,int(y==(u[j]^c)))
    def pp(t,b):
        return paket(t,b,int(rng.integers(0,2**31)),int(rng.integers(0,2**31)))
    eski=[]; yeni=[]; boz=[]; cift=[]
    for j in R:
        x=xs[j]
        for a in range(5):
            # −14 dB göreli genliğe kadar ayrı beyaz gürültü. Başına sıfır ekle.
            y=np.pad((x+rng.normal(0,[.01,.025,.05,.1,.20][a],len(x)))*.74,(a*29,0))
            z=[ses(y),piksel(degistir(im[j],rng,4)),piksel(degistir(w[j],rng,4)),
                metin(' '+SOZ[j].translate(str.maketrans('iı','İI')).upper()+' '),kamera(im[j],rng,a)]
            ps=[pp(t+1,b) for t,b in enumerate(z)]
            eski.extend((p,j,a) for p in ps)
            v=(j+a+1)%10
            ters=pp(KAM,kamera(im[v],rng,a))
            diger=pp(SES,ses(xs[v]))
            # Yanlış eş ve her iki girişin de tutarlı ama hatalı olduğu ayrı sahne.
            cift.extend([('uyum',ps[0],ps[-1],j),('yanlis_es',ps[0],ters,j),('ortak_sapma',diger,ters,j)])
        for ad,kon in [('ayni_kisi','lucas'),('yeni_kisi','jackson')]:
            y=wav(klasor/f'{j}_{kon}_{23+i}.wav')
            yeni.append((ad,pp(SES,ses(y)),j,iz(y)))
        yeni.append(('yeni_el_yazisi',pp(GOR,piksel(data[j][i+70])),j,None))
        yeni.append(('yeni_web',pp(WEB,piksel(wn[j])),j,None))
        # Ek zorlayıcı kontroller. Aynı yazıyı bir piksel yana kaydır, sesi hızlandır.
        t=im[j]
        boz.append(('saga_bir',pp(GOR,piksel(np.pad(t[:,:-1],((0,0),(1,0))))),j))
        boz.append(('hiz_yuzde_bir',pp(SES,ses(np.interp(np.linspace(0,len(x)-1,round(len(x)*.99)),np.arange(len(x)),x))),j))
        boz.append(('yazi_farkli',pp(MET,metin(SOZ[j]+'!')),j))
    rng.shuffle(eski)
    # Eşlenmiş alım düzeneği aynı olayın iki paketine ortak olay kimliği verir.
    # Gerçek uyuşmayı bilmez. Çelişen ve ortak yanlı çiftlere aynı işlem uygulanır.
    def esle(ad,p,v,j):
        t,x,_,_=ac(v)
        _,_,s,n=ac(p)
        return ad,p,paket(t,x,s,n),j
    return h,u,ag0,eski,yeni,boz,[esle(*z) for z in cift],tablo

def say(c,j,q):
    c['n']+=1
    c['dogru']+=int(q==T[j])
    c['cekimser']+=int(q is None)
    c['yanlis']+=int(q is not None and q!=T[j])
    c['kabul']+=int(q is not None)

def zehir(h):
    # Eski galerinin ses->sözcük kenarını değiştir, orijinal kopyaya dokunma.
    m=Hat.restore(h.dump())
    keys=[adres(SES,x) for x in m.g[SES]]
    t=[m.b.recall(k) for k in keys]
    assert len(set(t))==10 and None not in t
    y={}
    def yokla(ad):
        y[ad]=sum(m.b.recall(k)==v for k,v in zip(keys,t))
    for a,k in enumerate(keys):
        assert m.b.add(k,t[(a+1)%10],10000+a)
        assert not m.b.add(k,t[(a+1)%10],10000+a)
    m.b.sleep()
    yokla('tek_ve_kopya_sonrasi_saglam')
    for a,k in enumerate(keys):m.b.add(k,t[(a+1)%10],11000+a)
    m.b.sleep()
    yokla('ortak_sapma_sonrasi_saglam')
    for a,k in enumerate(keys):
        for n in (12000,13000):m.b.add(k,t[a],n+a)
    m.b.sleep()
    yokla('duzeltme_sonrasi_saglam')
    y['silinen']=sum(m.b.recall(k) is None for k in keys)
    y['n']=10
    return y

def main():
    if not __debug__:raise ValueError('Python -O desteklenmiyor')
    d=recordings()
    b,c=resimler(indir=True)
    w,wn=list(map(png,b)),list(map(png,c))
    yaz(113,aktarim(d,b+c))
    ds=load_digits()
    data=[np.rint(ds.images[ds.target==j]*255/16).astype('u1') for j in R]
    old=defaultdict(Counter);new=defaultdict(Counter);extra=defaultdict(Counter);pairs=defaultdict(Counter)
    toplam=Counter();sizes=[]; times=[]; hedef=[];ilk=[]; baz=[]; kay=[];again=[]; detay=[];basit=0;gec=0
    for i in range(8):
        h,u,ag0,oldq,newq,zor,cift,tablo=setler(i,data,w,wn,d)
        toplam.update(zehir(h))
        raw=h.dump()
        hh=Hat.restore(raw)
        assert raw==hh.dump()
        ss={k:len(v) for k,v in h.alanlar().items()}
        ss.update(kapsayici=28,toplam=len(raw),gecici=h.b.bekleyen)
        ss['red']=sum(reddet(lambda:Hat.restore(raw[:j]+bytes([raw[j]^1])+raw[j+1:])) for j in range(len(raw)))
        sizes.append(ss)
        assert h.net.predict(T[1],metin('kış')) is None
        bas=time.process_time_ns()
        yanit=[h.karar(p,C[0]) for p,j,a in oldq]
        times.append((time.process_time_ns()-bas)/len(yanit)/1000)
        for p,j,a in oldq:
            t,x,_,_=ac(p)
            q=h.oku(p)
            say(old[TUR[t]],j,q)
            assert h.oku(paket(t,x,0,0))==q
            qk=h.oku(p,karistir=True)
            for ctx in [0,1]:
                y=u[j]^ctx
                r=h.net.predict(q,C[ctx]) if q is not None else None
                r0=ag0.predict(q,C[0]) if q is not None else None
                rk=h.net.predict(qk,C[ctx]) if qk is not None else None
                basit+=int(tablo.get((q,C[ctx]))==y)
                hedef.append(y);ilk.append(r);baz.append(r0);kay.append(rk)
                again.append(hh.karar(p,C[ctx]))
                detay.append([i,TUR[t],j,a,ctx,T.index(q) if q in T else -1,y,r,r0,rk])
        for ad,p,j,ek in newq:
            say(new[ad+'_kapili'],j,h.oku(p))
            say(new[ad+'_zorunlu'],j,h.oku(p,serbest=True))
            if ek is not None:say(new[ad+'_enerji'],j,h.oku(p,ek_ses=ek))
        for ad,p,j in zor:say(extra[ad],j,h.oku(p))
        for ad,p,v,j in cift:
            q,y=h.cift(p,v,C[0])
            t,k,s,n=ac(v)
            gec+=int(h.cift(p,paket(t,k,s,n^1),C[0])==(None,None))
            say(pairs[ad],j,q)
            pairs[ad]['eylem_dogru']+=int(y==u[j])
        assert h.dump()==raw
        print(i+1,'/ 8',len(raw),'bayt',flush=True)
    with (OUT/'kararlar.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow('kok kanal hedef tekrar baglam okunan istenen ilk baglamsiz karisik'.split());wr.writerows(detay)
    yaz(114,dict(kollar=old,ek_zorluk=extra,uygun=all(c['dogru']>=.90*c['n'] for c in old.values())))
    ana=['ayni_kisi_enerji','yeni_kisi_enerji','yeni_el_yazisi_zorunlu','yeni_web_zorunlu']
    yaz(115,dict(kollar=new,genelleme=all(new[k]['dogru']>=.7*new[k]['n'] for k in ana),
                 yenilik=all(c['kabul']<=.05*c['n'] for k,c in new.items() if k.endswith('kapili'))))
    yaz(116,dict(toplam=toplam,uygun=toplam['ortak_sapma_sonrasi_saglam']>=.95*toplam['n']))
    ilk0=ozet(hedef,ilk,baz)
    ilkk=ozet(hedef,ilk,kay)
    yaz(117,dict(ek_tablo_dogru=basit,baglamsiz=ilk0,bag_kaydirma=ilkk,uygun=ilk0['secim']['ilk_isabet']>=.9 and
          min(ilk0['esli']['tum_net'],ilkk['esli']['tum_net'])>=.20*len(ilk)))
    yaz(118,dict(kollar=pairs,ek_farkli_sira_red=gec,uygun=pairs['uyum']['dogru']>=.90*pairs['uyum']['n'] and
                  pairs['yanlis_es']['kabul']<=.05*pairs['yanlis_es']['n']))
    yaz(119,dict(alanlar=sizes,cpu_us=times,ortanca_us=statistics.median(times),karar=len(ilk),
                 ayni=sum(a==b for a,b in zip(ilk,again)),uygun=ilk==again and
                 all(s['red']==s['toplam']<=8192 and not s['gecici'] for s in sizes)))

if __name__=='__main__':main()
