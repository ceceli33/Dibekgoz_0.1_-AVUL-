"""Kilitli son koşu. Ana karşılaştırmalar aynı duyular, yoklamalar ve sonuçlarla yapılır."""
from t159 import *
from t151 import kos
A=json.loads((OUT/'t158.json').read_bytes())
C=json.loads((OUT/'t159.json').read_bytes())
H=C['ayar'][C['sec']]
ADLAR=list(modeller([[1]*8 for _ in range(10)],H,A))
def calis(n):
    bilgi=hazirla(n)
    h,gt,data,_=bilgi
    m=beklenti(h.net,S,8)
    p=[[2*a-1 for a in m[k]] for k in S]
    b=gt,data,p
    stats=[];log=[];ornek=None
    for ad in (*ORT,'ikiz','rol','tersrol'):
        ag=modeller(p,H,A)
        if ad=='ikiz':ag={'canli':ag['canli']}
        kes=n==16000 and ad in ORT
        z,sat,raw,d=akis(n,ad,b,ag,ornek=kes,ara=True)
        o=ag['canli']
        paket=kaydet(o,d)
        if ad=='tam':
            ayni=paket
            iz=[t[9:16] for t in sat]
        if ad=='ikiz':
            assert ayni==paket and iz==[t[9:16] for t in sat]
            stats.append(dict(n=n,ortam=ad,z=z,ozdes=True))
            continue
        if kes:
            yeni=modeller(p,H,A)
            zz,ss,_,dd=akis(n,ad,b,yeni,ara=True)
            assert zz==z and ss==sat and paket==kaydet(yeni['canli'],dd)
            if ad=='bir_kopya':ornek=raw
        old=None
        if ad in ORT:
            # T150'de soruyu ve kanalı kendi politikası belirler. Bellek ve
            # tüm bağlamların yoklaması dışında eylem kıyası yapılmaz.
            r,eski,_,_,_=kos(n,ad,'uc',bilgi,evren(n,ad,gt))
            kontrol=0
            for t in eski:
                if t[2]>16:
                    kontrol+=sum((x>=0)==bool(y) for x,y in zip(p[t[7]],gt[t[6]]))
            old=dict(sekiz=kontrol,son=r['son'],hasar=r['benzersiz_kayip'],iki_yon=r['iki_yon'],istek=r['istenen'],cam=r['tum_kamera'])
        assert len({(t['istek'],t['cam']) for t in z.values()})==1
        # Son katsayıları kaydetmeden, başlangıca göre değişimi burada ölç.
        stats.append(dict(n=n,ortam=ad,z=z,ust_degisti=o.q!=H['theta'],
                          t150=old,kayit=len(paket),yeniden=kes))
        log.extend(sat)
    return stats,log,ornek

def fark(a,b):
    f=[x-y for x,y in zip(a,b)]
    r=random.Random(290416)
    s=sorted(sum(r.choices(f,k=len(f))) for i in range(10000))
    return dict(fark=sum(f),aralik=[s[249],s[9749]],arti=sum(d>0 for d in f),eksi=sum(d<0 for d in f),cift=f)

def sonuc():
    tum=[]
    with (OUT/'t160.csv').open('w',newline='') as f,cf.ProcessPoolExecutor(4) as havuz:
        yazici=csv.writer(f)
        yazici.writerow('kok ortam olay tur adres hareket gercek soru yanit kanal istek_yolu aday bellek kamera_toplam istek_toplam'.split()+ADLAR)
        for k,v,s in havuz.map(calis,range(16000,16024)):
            tum+=k;yazici.writerows(v)
            if s is not None:(OUT/'ornek.av04').write_bytes(s)
    main=[t for t in tum if t['ortam'] in ORT]
    assert len(main)==144
    def grup(l):return {m:topla(t['z'][m] for t in l) for m in ADLAR}
    genel=grup(main)
    ortam={a:grup([t for t in tum if t['ortam']==a]) for a in (*ORT,'rol','tersrol')}
    ref=topla(t['t150'] for t in main)
    detay={a:topla(t['t150'] for t in main if t['ortam']==a) for a in ORT}
    def seed(m,key='dogru'):
        return [sum((t['z'][m] if m!='t150' else t['t150'])[key] for t in main if t['n']==n) for n in range(16000,16024)]
    farklar={m:fark(seed('canli'),seed(m)) for m in ADLAR[1:]}
    farklar['sekiz_t150']=fark(seed('canli','sekiz'),seed('t150','sekiz'))
    farklar['son_t150']=fark(seed('canli','son'),seed('t150','son'))
    boy=max(t['z']['canli']['ornek_boy'] for t in main)
    for tablo in [genel,*ortam.values()]:
        for m,g in tablo.items():g.pop('ornek_boy',None)
    gecti={a:q['canli']['hasar']<=6 and q['canli']['iki_yon']>=84 for a,q in ortam.items() if a in ORT}
    assert all(t['z']['canli']['w_son']>0 for t in main)
    out=dict(ayar=H,adlar=ADLAR,ana=genel,ortam=ortam,t150=ref,t150_ayri=detay,
         farklar=farklar,boy=boy,gecis=gecti,ust_degisimi=sum(t['z']['canli']['ust']>0 for t in main),
         ikiz=sum(t.get('ozdes',False) for t in tum),ayrinti=tum)
    yaz('t160.json',out)
    print('T160', genel['canli']['dogru'],gecti)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Denetimler kapalı')
    sonuc()
