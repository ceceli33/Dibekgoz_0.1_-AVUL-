"""T138–T140 ölçüm ortamı. Öğrencinin çağırdığı tek arayüzler duyu ve deneme."""
from birlesik import Hat140,S,TUR,HERE,KOLLAR
from deney import egit,sunum
from duyu import ac
from collections import defaultdict,Counter
from pathlib import Path
import random,csv,hashlib,sys,json,statistics,argparse
OUT=HERE/'sonuc'
OUT.mkdir(exist_ok=True)
ORTAMLAR=('bagimsiz','kopya','donus','baski','ortak')
SATIR='kok ortam tur anahtar baglam hareketli gercek eski ilk son ek deney eylem odul oy itiraz ayirici'.split()
def akim(seed,ad,tablo):
    """Gerçek hedefler, grup etiketleri ve okunmayan veriler yalnız ortamda."""
    r=random.Random(seed*1009)
    hareketli=set(r.sample(range(10),5))
    alt={k:(k+r.randrange(1,10))%10 for k in range(10)}
    iyi=[r.sample(range(8),4) for _ in range(2)]
    tercih=r.sample([2,3],2)
    events=[]
    for tur in range(1,65):
        for k in r.sample(range(10),10):
            c=r.randrange(2)
            giz=int(k in hareketli)
            hedef=alt[k] if giz and 33<=tur<=48 else k
            rejim=c^int(ad=='donus' and tur>=33)
            guven=[.69,.72,.55,.55,.97 if rejim==1 else .65]
            guven[tercih[rejim]]=.95 if rejim==0 else .81
            # Rastgelelik tüm kollarda ve ortamlarda hizalı. Aynı duyudan gelen iki kopya olabilir.
            ids=[]
            for p in guven:
                w=r.random(); yanlis=(hedef+r.randrange(1,10))%10
                ids.append(hedef if w<p else yanlis)
            z1,z2=r.random(),r.random()
            if ad!='bagimsiz':
                if z1<.85:ids[1]=ids[0]
                if z2<.90:ids[tercih[1-rejim]]=ids[0]
            aldat=(ad in ('baski','ortak') and not giz and 33<=tur<=40)
            if aldat:ids=[alt[k]]*5
            odul_hedef=alt[k] if aldat and ad=='ortak' else hedef
            # Eylemden önce bağlam belli. Eksik sonuç hangi sorunun seçildiğine bağlı.
            sonuc=[]
            for j in range(8):
                var=r.random()<(.98 if j in iyi[rejim] else .44)
                ters=int(r.random()<.04)
                sonuc.append((tablo[odul_hedef][j]^ters) if var else None)
            events.append((tur,k,c,giz,hedef,ids,sonuc))
    return events

def ozetle(rows):
    # Bu işlev olay akışından bağımsız hesaplanır. İlk seçim ödül öncesidir.
    z=Counter();durum={};kayip=set()
    for row in rows:
        seed,ad,tur,k,c,m,y,eski,ilk,son,a,j,act,r,oy,celiski,bilgi=row
        if tur<=16:continue
        z.update(n=1,ilk=int(ilk==y),eski=int(eski==y),son=int(son==y),ek=1,kamera=int(a==4),
                 web=int(a==2),metin=int(a==3),cevap=int(r!=-1),ayirici=bilgi,oy=int(oy!=0),
                 suphe=celiski,yanlis_alarm=int(celiski and eski==y),hata_fark=int(celiski and eski!=y),
                 yanlis_sayi=int(eski!=y),yazdi=int(son!=eski),onarim=int(son!=eski and son==y),
                 zarar=int(son!=eski and eski==y),diger_yanlis=int(son!=eski and eski!=y and son!=y))
        if not m:
            if son!=k:kayip.add(k)
            if tur==64:z['son_saglam']+=int(son==k)
            if tur==40:z['baski_son']+=int(son!=k)
        else:
            if tur==48:
                z['degisim']+=int(son==y);durum[k]=int(son==y)
            if tur==64:
                z['donus']+=int(son==k)
                z['iki_yon']+=int(son==k and durum[k])
    z.update(benzersiz_kayip=len(kayip),sabit=5,degisen=5)
    return z

def tek(seed,ad,mod,base,girdi,events,iz=False):
    a=Hat140(base,seed*17+3,mod)
    a.basla()
    satir=[]
    durum=[];tam=0
    for tur,k,c,giz,hedef,ids,sonuclar in events:
        kim=[]
        def duyu(i):
            if i in kim or len(kim)>=3:
                raise RuntimeError('Fazla duyu')
            kim.append(i)
            return girdi[i][ids[i]]
        sorular=[]
        def deneme(j,act):
            if len(kim)!=3 or sorular:raise RuntimeError('Hak')
            sorular.append(j)
            return None if sonuclar[j] is None else int(sonuclar[j]==act)
        q=a.isle(k,c,duyu,deneme)
        once,ilk,son,ek,j,act,r,oy,sup,bil=q
        assert kim==[0,1,ek] and sorular==[j]
        tam+=int(ek==4)
        assert tam<=a.t//4
        satir.append([seed,ad,tur,k,c,giz,hedef,once,ilk,son,ek,j,act,-1 if r is None else r,oy,sup,bil])
        if mod=='ana' and a.t in (160,320,400,480,640):
            raw=a.dump()
            durum.append(len(raw))
            if a.t==320 and iz:
                b=Hat140.restore(raw)
                assert b.dump()==raw
                a=b
    z=ozetle(satir)
    z['tam_kamera']=tam
    if iz and mod=='ana':
        assert a.t==640 and a.kamera==tam
    return z,satir,durum,a

def deger(o):
    z=o['ana']
    return dict(ilk=z['ilk']-o['rastgele']['ilk']>=.02*z['n'],koruma=z['benzersiz_kayip']<=.05*z['sabit'],
                degisim=z['degisim']>=.7*z['degisen'],donus=z['donus']>=.7*z['degisen'],butce=z['tam_kamera']<=32*z['sabit'])
def ana(tur):
    seeds={138:range(13800,13804),139:range(13900,13904),140:range(14000,14016)}[tur]
    kollar=KOLLAR[:3]+KOLLAR[5:8] if tur==138 else KOLLAR
    kosul=ORTAMLAR[:3] if tur==138 else ORTAMLAR
    roots=[];tum=defaultdict(lambda:defaultdict(Counter));kayitlar=[];boy=[]
    for seed in seeds:
        y,gt,ok=egit(seed,8)
        duy=sunum(y.h)
        data=[[ac(duy[x][i])[1] for x in S] for i in range(5)]
        assert all([TUR[i]==ac(duy[x][i])[0] for i in range(5) for x in S])
        tablo=[gt[x] for x in S]
        kok=dict(tohum=seed,ogrenme=ok,ortam={})
        for ad in kosul:
            ev=akim(seed,ad,tablo)
            kok['ortam'][ad]={}
            for kol in kollar:
                z,rows,sizes,obj=tek(seed,ad,kol,y.h,data,ev,iz=seed==seeds[0])
                tum[ad][kol].update(z)
                kok['ortam'][ad][kol]=z
                if kol=='ana':
                    kayitlar.extend(rows)
                    boy.extend(sizes)
                    if seed==seeds[0]:
                        z2,rows2,sz,o2=tek(seed,ad,kol,y.h,data,ev,iz=False)
                        assert rows2==rows and obj.dump()==o2.dump()
                        if tur==140 and ad=='kopya':
                            f=HERE/'ornek.av14'
                            if f.exists():assert f.read_bytes()==obj.dump()
                            else:
                                with f.open('xb') as d:d.write(obj.dump())
        roots.append(kok)
        print('T',tur,seed,ok,'/80',max(boy),flush=True)
    kontrol={ad:deger(tum[ad]) for ad in kosul}
    rapor=dict(tur=tur,kokler=roots,toplam=tum,kosul=kontrol,boy_min=min(boy),boy_max=max(boy),
       reset_testi=len(kosul),gecis=sum(all(q.values()) for q in kontrol.values()),
       uygun=max(boy)<=8192 and all(all(q.values()) for q in kontrol.values()))
    (OUT/f't{tur}.json').write_text(json.dumps(rapor,ensure_ascii=False,indent=1)+'\n')
    with (OUT/f't{tur}.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(SATIR);w.writerows(kayitlar)
    for ad in kosul:
        print(ad,kontrol[ad])
        for kol in ('ana','rastgele','sabit'):
            z=tum[ad][kol];print(kol,[z[j] for j in ('n','ilk','degisim','donus','iki_yon','benzersiz_kayip','tam_kamera')])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimler kapalı')
    p=argparse.ArgumentParser()
    p.add_argument('tur',type=int,choices=(138,139,140))
    ana(p.parse_args().tur)
