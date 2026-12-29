"""T158–160. Altı eski ortam. İki ilave dünya, tanı ve ikiz sınaması içindir."""
import sys,random,math,csv,json
from pathlib import Path
from collections import Counter,defaultdict
from ag04 import Sinir,Duyu,kaydet,yukle,ILK,en,isaret
from kopru import hazirla_kopru
from t151 import P,ORT,hazirla,evren
from sorgu import beklenti
from deney import S
OUT=P/'sonuc'
B=hazirla_kopru()
def baslat(n):
    h,gt,data,ok=hazirla(n)
    p=beklenti(h.net,S,8)
    puan=[[2*a-1 for a in p[m]] for m in S]
    return gt,data,puan
def dunya(n,ad,gt):
    ev=evren(n,ad if ad not in ('ikiz','rol','tersrol') else ('tam' if ad=='ikiz' else 'olagan'),gt)
    if ad=='ikiz':
        r=random.Random(n*1009);r.sample(range(10),5)
        alt={i:(i+r.randrange(1,10))%10 for i in range(10)}
        ev=[(t,k,c,1-m,alt[k] if not m and 33<=t<=48 else k,ids,od,yo) for t,k,c,m,y,ids,od,yo in ev]
    if ad in ('rol','tersrol'):
        # Önce yarısı değişir, sonra öteki yarısı. Gerçek değişimle birlikte tutarlı yeni girdiler.
        r=random.Random(n*87+8)
        alt=[(i+r.randrange(1,10))%10 for i in range(10)]
        out=[]
        for t,k,c,m,y,ids,od,yo in ev:
            a=bool(m)^(ad=='tersrol')
            dep=(17<=t<=32 and a) or (41<=t<=56 and not a)
            yeni=alt[k] if dep else k
            ids=[n if n!=y else yeni for n in ids]
            od=[None if q is None else q^gt[y][j]^gt[yeni][j] for j,q in enumerate(od)]
            out.append((t,k,c,int(dep),yeni,ids,od,yo))
        ev=out
    return ev

def akis(n,ad,bilgi,aglar,ornek=False,ara=False):
    gt,data,p=bilgi
    d=Duyu(B,p)
    ev=dunya(n,ad,gt)
    istekler=defaultdict(list)
    olcu={ad:Counter() for ad in aglar}
    kayip=defaultdict(set);orta=defaultdict(dict); iz=[];blob=None
    for no,(t,k,c,m,y,ids,od,yol) in enumerate(ev,1):
        for num,geri in istekler.pop(no,()):
            for isim,u in aglar.items():
                e=u.bek[num][4]
                u.al(num,None if geri is None else int(e==geri))
        kan=[]
        def oku(i):
            assert i not in kan and len(kan)<3
            kan.append(i)
            return data[i][ids[i]]
        sec,v,j,uz,a,l=d.algila(k,c,oku)
        assert kan==[0,1,a] and d.t==no
        # Bütün eylemler görünür sonuç alınmadan önce kilitlenir.
        yan={isim:u.karar(k,j) for isim,u in aglar.items()}
        g=None if od[j] is None else 2*od[j]-1
        if l>=0:
            dur,var,hata,kopya=yol[l]
            # İlk geribildirim yoksa onun kopyası da gelmez.
            gec=None if not var else (g if kopya else 2*(gt[y][j]^hata)-1)
            istekler[no+dur].append((no,gec))
        d.gozle(c,sec,j,g)
        gercek=2*gt[y][j]-1
        for isim,u in list(aglar.items()):
            z=olcu[isim]
            e=yan[isim];eski=u.hatirla(k)
            r=None if g is None else int(g==e)
            if t>16:
                z['n']+=1;z['dogru']+=e==gercek
                z['sekiz']+=sum((v1>=0)==bool(v2) for v1,v2 in zip(u.w[k],gt[y]))
                z['degisen_eylem']+=e!=p[k][j]
                z['kazanc']+=e!=p[k][j] and e==gercek
                z['karsi']+=e!=p[k][j] and e!=gercek
                z['once']+=eski==y
                z['baski' if 33<=t<=48 else 'diger']+=e==gercek
                if ad in ('rol','tersrol'):z['erken' if t<=40 else 'gec']+=e==gercek
            u.gor(no,k,j,v,uz,e,r,l)
            son=u.hatirla(k)
            if t>16:
                z['son']+=son==y
                if not m and son!=k:kayip[isim].add(k)
                if m and t==48:orta[isim][k]=son==y
                if m and t==64:z['iki_yon']+=son==y and orta[isim].get(k,False)
            if ara and isim=='canli' and no in (160,320,355,400,480,640):
                buf=kaydet(u,d)
                z['ornek_boy']=max(z['ornek_boy'],len(buf))
                if ornek and no in (355,400):
                    if no==355:blob=buf
                    aglar[isim],d=yukle(buf)
                    assert kaydet(aglar[isim],d)==buf
        if ara:
            u=aglar['canli']
            iz.append((n,ad,no,t,k,m,y,j,gercek,a,l,v,u.hatirla(k),d.cam,d.ek,*yan.values()))
    for isim,u in aglar.items():
        z=olcu[isim]
        z.update(hasar=len(kayip[isim]),cam=d.cam,istek=d.ek,alt=u.alt,ust=u.ust,
              w_son=sum(abs(i-h)>1e-7 for r,b in zip(u.w,p) for i,h in zip(r,b)))
        assert z['n']==480 and z['kazanc']+z['karsi']==z['degisen_eylem']
    return olcu,iz,blob,d
def topla(l):
    a=Counter()
    for r in l:a.update(r)
    return dict(a)
def yaz(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def egit():
    # Bir ömürden ötekine yalnız D adet üst parametre geçer.
    q=ILK;log=[]
    for n in range(15800,15816):
        b=baslat(n)
        s=0
        tur=list(ORT)
        random.Random(n*7).shuffle(tur)
        for ad in tur:
            u=Sinir(b[2],theta=q)
            z,_,_,_=akis(n,ad,b,{'canli':u})
            q=u.q;s+=z['canli']['dogru']
        log.append(dict(n=n,eylem=s,theta=q))
    # Hızlar başka dünyalarda taranır.
    tum=defaultdict(list)
    for n in range(15816,15824):
        b=baslat(n)
        for ad in ORT:
            ag={f'{tip}_{a}':Sinir(b[2],tip,sabit=a) for tip in ('sabit','gec') for a in (.02,.05,.1,.15,.2,.25,.3,.4,.5,.6,.75,.9)}
            ag.update(donuk=Sinir(b[2],'donuk'),canli=Sinir(b[2],theta=q))
            vals=akis(n,ad,b,ag)[0]
            for k,z in vals.items():tum[k].append(z)
    sk={k:topla(l) for k,l in tum.items()}
    def sec(t):return float(max((k for k in sk if k.startswith(t+'_')),key=lambda k:sk[k]['dogru']).split('_')[1])
    yaz('t158.json',dict(theta=q,kayit=log,tarama=sk,sabit=sec('sabit'),gec=sec('gec')))
    print(sec('sabit'),sec('gec'),{n:t['dogru'] for n,t in sk.items()})
if __name__=='__main__':
    if not __debug__:raise SystemExit('Denetimler kapalı')
    egit()
