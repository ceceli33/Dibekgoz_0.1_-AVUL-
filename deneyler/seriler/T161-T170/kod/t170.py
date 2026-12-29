"""T170 değerlendirme. Sabitlenmiş ağ ve denetimler."""
from birles17 import *
import zlib,struct,csv,concurrent.futures as cf
from t160 import H as H16,A as A16,modeller,akis
from kopru import Kopru
S=range(17000,17024)
TR=al('t168.json')
A=al('t169.json');C=al('t169b.json');h=C['adaylar'][C['sec']]
T=list(map(np.array,C['egitim'][h['i']]['ag'][h['adim']]))
beta=h['beta'];q=TR['soru']
YOL=['canli','kilit','ters_ust','oynatma_yok','oynatma_sabit','sabit_aktar','karar_hizi','tek','donuk','esit_maliyet','rast']
def dene(paket,mod):
    if mod=='esit_maliyet':
        a=A['adaylar'][A['sec']]
        return olc(paket,list(map(np.array,TR['ag'][a['egitim']])),a['beta'])
    return olc(paket,T,beta,mod,C['sabit'].get(mod,{}).get('sec'))
def eski(n):
    b=taban(n)
    rows=[]
    for ad in ORT:
        ag=modeller(b[2],H16,A16)['canli']
        z=akis(n,ad,b,{'canli':ag})[0]['canli']
        r=dict(n=n,ad=ad,**{k:z[j] for k,j in zip(('sekiz','son','hasar','iki_yon','istenen','kamera'),('sekiz','son','hasar','iki_yon','istek','cam'))})
        rows.append(r)
    return rows

def dis(n,ad):
    gt,_,_=taban(n)
    ev=dunya(n,'olagan',gt)
    r=random.Random(27*n+779)
    alt=[(k+r.randrange(1,10))%10 for k in range(10)]
    out=[]
    for t,k,c,m,y,ids,od,yo in ev:
        # 9'dan beri ikinci eşleşme. 33–48'de ilk ilişkiyi geri bildiren birincil yanıltma.
        yeni=alt[k] if m and t>=9 else k
        yanlis=m and 33<=t<=48 and ad=='eskiye'
        teklif=k if yanlis else yeni
        newids=[k]*5 if yanlis else [yeni if i==y else i for i in ids]
        od=[None if a is None else a^gt[y][j]^gt[teklif][j] for j,a in enumerate(od)]
        out.append((t,k,c,m,yeni,newids,od,yo))
    return out
def transfer():
    data=alver(S,('yeni','eskiye'),q,uret=dis)
    z=data[1];grup=z[47,:,5].astype(bool)
    bul={}
    for mod in ('canli','kilit','esit_maliyet','sabit_aktar','donuk'):
        an=dene(data,mod)[1][2]
        for a,ad in enumerate(('yeni','eskiye')):
            ix=grup&((np.arange(len(grup))//10)%2==a)
            uyum=an[:,ix]==z[:,ix,4]
            bul.setdefault(ad,{})[mod]=dict(ogrendi=int(uyum[31].sum()),korudu=int(uyum[31:48].all(0).sum()),
                     baski=int(uyum[47].sum()),son=int(uyum[-1].sum()),n=int(ix.sum()))
    return bul
def kaydet(son,i,obs):
    # Ömür sonu öğrenci. Ortam ve sonraki yaşamın türevleri dahil edilmez.
    r=slice(i*10,(i+1)*10)
    parts=[*T,np.array(q),*[a[r] for a in son[:3]]]
    b=b''.join(np.asarray(a,dtype='<f8').tobytes() for a in parts)
    w=b'AG17'+B.dump()+zlib.compress(b+json.dumps(obs,separators=(',',':'),allow_nan=False).encode(),9)
    return w+zlib.crc32(w).to_bytes(4,'little')
def yukle(blob):
    if not(1136<len(blob)<65536 and blob[:4]==b'AG17' and zlib.crc32(blob[:-4])==int.from_bytes(blob[-4:],'little')):
        raise ValueError('Hasarlı ağ')
    b=Kopru.restore(blob[4:1132])
    d=zlib.decompressobj()
    buf=d.decompress(blob[1132:-4],65536)
    if d.unused_data or d.unconsumed_tail or not d.eof:raise ValueError('Kayıt boyu')
    par=[]
    for shape in ((D,9),(9,4),(5,),(10,10),(10,10),(10,4)):
        n=math.prod(shape)*8
        w=np.frombuffer(buf[:n],dtype='<f8').reshape(shape)
        assert np.isfinite(w).all()
        par.append(w)
        buf=buf[n:]
    return b,par,json.loads(buf)
def fark(ilk,ikinci,kol):
    a=[sum(t[kol] for t in ilk if t['n']==n)-sum(t[kol] for t in ikinci if t['n']==n) for n in S]
    r=random.Random(17029)
    x=sorted(sum(r.choices(a,k=24)) for i in range(10000))
    return dict(net=sum(a),aralik=[x[249],x[9749]],arti=sum(z>0 for z in a),eksi=sum(z<0 for z in a),dizi=a)
def calis():
    with cf.ProcessPoolExecutor(3) as ex:
        old=ex.map(eski,S)
        p=alver(S,ORT,q)
        def kos():
            return [row for s in old for row in s]
        baz=kos()
    iz={};boy=[];sin=[];bag={};tape={}
    for mod in YOL:
        b=p if mod!='rast' else alver(S,ORT,q,'rast')
        o,(ac,gd,an,gates,ff,mm,son)=dene(b,mod)
        iz[mod]=o
        tape[mod]=an
        if mod!='canli':continue
        z=b[1]
        for i,((n,ad),(_,obs)) in enumerate(zip(b[3],b[4])):
            buf=kaydet(son,i,obs)
            bb,w,ok=yukle(buf)
            assert ok==obs and bb.dump()==B.dump()
            assert all(np.array_equal(w[j+3],son[j][10*i:10*i+10]) for j in range(3))
            assert np.array_equal(w[0],T[0]) and np.array_equal(w[1],T[1]) and np.array_equal(w[2],q)
            boy.append(len(buf))
            if i==3:(OUT/'ornek.ag17').write_bytes(buf)
            if ad=='tam':bag[n]=(buf,an[:,10*i:10*i+10].copy(),ac[:,10*i:10*i+10].copy())
        with (OUT/'t170.csv').open('w',newline='') as f:
            csvw=csv.writer(f)
            csvw.writerow('kok ortam olay tur adres hareket dogru aday kanal soru yol kamera istek isaret eylem anlik once son hizli sekiz onerme hiz aktarim tekrar'.split())
            for i,(n,ad) in enumerate(b[3]):
                for t in range(64):
                    for k in sorted(range(10),key=lambda k:z[t,i*10+k,6]):
                        j=i*10+k
                        _,_,v,soru,y,m,no,kan,l,ek,kam,g,dt=z[t,j]
                        syk=np.count_nonzero((ff[t,j]@p[2][i]>=0)==np.array(taban(n)[0][y],bool))
                        csvw.writerow([n,ad,no,t+1,k,m,y,v,kan,soru,l,kam,ek,gd[t,j],ac[t,j],g,mm[t,j].argmax(),an[t,j],ff[t,j].argmax(),syk,*[round(float(x),6) for x in gates[t,j]]])
        for ad in ORT:
            idx=np.repeat([x[1]==ad for x in p[3]],10)
            sin.append([ad,*gates[:,idx].mean((0,1)).tolist()])
    iz['t160']=baz
    twin=alver(S,('ikiz',),q)
    _,(ac,_,an,_,_,_,son)=dene(twin,'canli')
    for i,((n,ad),(_,obs)) in enumerate(zip(twin[3],twin[4])):
        buf,an0,ac0=bag[n]
        assert buf==kaydet(son,i,obs) and np.array_equal(an0,an[:,10*i:10*i+10]) and np.array_equal(ac0,ac[:,10*i:10*i+10])
    rap={k:ozet(l) for k,l in iz.items()}
    for a,v in rap.items():print(a,v['gecis'],v['toplam'],flush=True)
    farklar={m:{k:fark(iz['canli'],l,k) for k in ('sekiz','son','hasar','iki_yon')} for m,l in iz.items() if m!='canli'}
    extra=transfer()
    print(extra)
    kay('t170.json',dict(sayim=rap,ayrinti=iz,fark=farklar,kapilar=sin,ikinci=extra,
          boy=boy,ikiz=len(bag),secim=C['sec'],ust_kosu=sum(r['ust']>0 for r in iz['canli'])))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Denetimler kapalı')
    calis()

