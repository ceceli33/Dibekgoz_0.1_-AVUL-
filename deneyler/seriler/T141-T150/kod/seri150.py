"""T148–T150. Gerçek adres, bozulan ölçer ve okunmayan çıktılar yalnız simülatörde."""
from ogrenci import P,Ogrenci,MOD
from akis import egit,sunum,S,ac,ozetle,SATIR
from sure import ortam
from collections import Counter,defaultdict
import csv,json,hashlib,sys,random,statistics,concurrent.futures
OUT=P/'sonuc'
ORT=('olagan','sekiz','onalti','bir_kopya','seyrek','tam')
def hazirla(seed):
    ag,gt,ok=egit(seed,8);gal=sunum(ag.h)
    data=[[ac(gal[x][i])[1] for x in S] for i in range(5)]
    return ag.h,[gt[x] for x in S],data,ok

def evren(seed,ad,gt):
    sure={'olagan':0,'sekiz':8}.get(ad,16)
    ev=ortam(seed,sure,gt)
    r=random.Random(seed*811+29)
    ortak=r.randrange(3)
    olay=[]
    for t,k,c,m,y,ids,od in ev:
        # İkiz koşulda iki grubun değişim dönemindeki gözlemleri tam olarak eşlenir.
        if ad=='tam' and 33<=t<=48 and m:ids=[y]*5
        yollar=[]
        for l in range(3):
            bekle=r.randint(1,6);var=r.random()<(.35 if ad=='seyrek' else .96)
            hata=int(r.random()<.04)
            kopya=(ad=='tam' or (ad=='bir_kopya' and l==ortak))
            yollar.append((bekle,var,hata,kopya))
        olay.append((t,k,c,m,y,ids,od,yollar))
    return olay

def kos(seed,ad,mod,bilgi,ev,kes=False):
    h,gt,data,ok=bilgi
    ogr=Ogrenci(h,seed,mod);ak=defaultdict(list)
    sat=[];kay=[];ilk={};ekstra=Counter();boy=[];duzen=[]
    for no,(t,k,c,m,y,ids,od,yollar) in enumerate(ev,1):
        for kimlik,sonuc in ak.pop(no,[]):
            if ogr.al(kimlik,sonuc):ekstra['islenen']+=1
            if sonuc is not None:ekstra['gelen']+=1
        kanallar=[];soru=[]
        def oku(i):
            assert i not in kanallar and len(kanallar)<3
            kanallar.append(i)
            return data[i][ids[i]]
        def dene(j,a):
            assert len(kanallar)==3 and not soru
            soru.append(j)
            return None if od[j] is None else int(od[j]==a)
        cevap,istek=ogr.adim(k,c,oku,dene)
        eski,v,son,i,j,a,r,oy,sup,ay=cevap
        assert kanallar==[0,1,i] and soru==[j] and ogr.a.kamera<=no//4 and ogr.ek<=no//4
        if istek is not None:
            kimlik,l=istek
            assert kimlik==no and r==1 and oy==1 and eski!=v
            bekle,var,hata,kopya=yollar[l]
            # İstek, eylemle aynı anda üretilen sonraki etkiyi okur. Kopya doğrudan ilk sonucu geri yollar.
            sonraki=None if not var else (r if kopya or mod=='ayni' else int(a==(gt[y][j]^hata)))
            ak[no+bekle].append((kimlik,sonraki))
            ekstra['istenen']+=1
            if t>16:ekstra['puanli_istek']+=1
        if m and 33<=t<=48 and y==son:ilk.setdefault(k,t-32)
        sat.append([seed,ad,t,k,c,m,y,*cevap])
        if mod=='uc':
            kay.append(sat[-1]+[-1 if istek is None else istek[1],ogr.ek,ogr.a.kamera])
            if no in (160,320,355,360,400,480,640):
                buf=ogr.dump()
                boy.append(len(buf))
                if kes and no in (355,400):
                    ogr=Ogrenci.restore(buf)
                    assert ogr.dump()==buf
    z=ozetle(sat)
    z.update(ekstra)
    z['tum_kamera']=ogr.a.kamera
    z['ilk_kayit']=sum(t>16 and k==y for t,k,c,m,y,*_ in ev)
    z['adres16']=sum(1 for m in ilk)
    z['gecikme17']=sum(ilk.values())+17*(5-len(ilk))
    assert z['istenen']==ogr.ek and z['ilk_kayit']==400
    return z,kay,boy,ogr,sorted(ilk.values())+[17]*(5-len(ilk))

def bir(islem):
    tur,seed,ilk=islem
    bilgi=hazirla(seed); kayit=[];rows=[];kontrol=[]
    for ad in (ORT[:3] if tur==148 else ORT):
        ev=evren(seed,ad,bilgi[1])
        for mod in (MOD[:4] if tur==148 else MOD):
            z,iz,boy,ogr,zaman=kos(seed,ad,mod,bilgi,ev,kes=ilk)
            if mod=='uc':
                rows.extend(iz)
                if ilk:
                    d,s,b,o,w=kos(seed,ad,mod,bilgi,ev,kes=False)
                    assert d==z and iz==s and b==boy and zaman==w and o.dump()==ogr.dump()
                    if tur==150 and ad=='sekiz':
                        f=P/'ornek.av15'
                        if f.exists():assert f.read_bytes()==ogr.dump()
                        else:
                            with f.open('xb') as y:y.write(ogr.dump())
                if ad=='tam':
                    # Gerçeği ve sabit adresleri değiştir. Girdi, ilk ödül ve tam kopyalar aynı.
                    r=random.Random(seed*1009);r.sample(range(10),5)
                    alt={i:(i+r.randrange(1,10))%10 for i in range(10)}
                    ikiz=[(t,k,c,1-m,alt[k] if 33<=t<=48 and not m else k,ids,od,yol) for t,k,c,m,y,ids,od,yol in ev]
                    d,s,b,o,w=kos(seed,ad,mod,bilgi,ikiz,kes=False)
                    assert all(a[:5]+a[7:]==q[:5]+q[7:] for a,q in zip(iz,s)) and o.dump()==ogr.dump()
                    assert z['degisim']<=d['benzersiz_kayip'] and d['degisim']<=z['benzersiz_kayip']
                    kontrol.append(dict(kok=seed,karar=640,kayit_ayni=True,ikinci_degisim=d['degisim'],
                                     ikinci_kayip=d['benzersiz_kayip'],ilk_degisim=z['degisim'],ilk_kayip=z['benzersiz_kayip']))
            kayit.append(dict(kok=seed,ortam=ad,kol=mod,ozet=dict(z),ogrenme=bilgi[-1],boy=boy,ilk_dogru=zaman))
    return kayit,rows,kontrol

def kriter(z,bb):
    n=z['degisen']
    return dict(koruma=z['benzersiz_kayip']*20<=n,degisim=10*z['degisim']>=7*n,donus=10*z['donus']>=7*n,
       iki_yon=10*z['iki_yon']>=7*n,kota=max(z['tum_kamera'],z.get('istenen',0))<=32*n,boy=bb<=8192)
def calis(tur):
    assert tur in [148,149,150]
    nn=24 if tur==150 else 4
    kosular=[(tur,100*tur+i,i==0) for i in range(nn)]
    sonuc=[];denet=[];top=defaultdict(lambda:defaultdict(Counter));sure=defaultdict(lambda:defaultdict(list));boy=defaultdict(list)
    with (OUT/f't{tur}.csv').open('w',newline='') as f, concurrent.futures.ProcessPoolExecutor(max_workers=3) as havuz:
        w=csv.writer(f)
        w.writerow(SATIR+['yol','birikmis_istek','birikmis_kamera'])
        for kayit,rows,kk in havuz.map(bir,kosular):
            sonuc.extend(kayit);denet.extend(kk);w.writerows(rows)
            for d in kayit:
                ad=d['ortam'];m=d['kol']
                top[ad][m].update(d['ozet']);sure[ad][m].extend(d['ilk_dogru']);boy[ad].extend(d['boy'])
            print(tur,kayit[0]['kok'],'tamam',flush=True)
    gates={ad:kriter(z['uc'],max(boy[ad])) for ad,z in top.items()}
    for ad,v in top.items():
        for k,z in v.items():z['ortanca']=statistics.median(sure[ad][k])
        print(ad,gates[ad])
        for k in ('uc','t140','iki'):
            print(k,*[v[k].get(i,0) for i in ['benzersiz_kayip','degisim','donus','iki_yon','istenen','ortanca','son']])
    cevap=dict(tur=tur,baslangic=nn,karar=sum(a['uc']['n'] for a in top.values()),toplam=top,kosullar=gates,
               gecti=sum(all(x.values()) for x in gates.values()),boy_max=max(map(max,boy.values())),
               boy_min=min(map(min,boy.values())),ikiz=denet,kayit=sonuc)
    (OUT/f't{tur}.json').write_text(json.dumps(cevap,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Python -O ile çalıştırmayın')
    calis(int(sys.argv[1]))
