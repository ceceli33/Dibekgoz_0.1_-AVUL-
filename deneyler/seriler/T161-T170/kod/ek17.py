"""İlk ilişki ile yavaş ağda etkinleşen ilişkiyi aynı olay akışında karşılaştır."""
from t170 import *
from duyu_ref import Esnek
from collections import defaultdict
def omur(n,ad,tip):
    gt,data,p=taban(n)
    ev=dis(n,ad) if ad in ('yeni','eskiye') else dunya(n,ad,gt)
    u=Esnek(p,q,n,'ag')
    f=E.copy();m=E.copy();w=np.zeros((10,4))
    fgrad=np.zeros((10,10,4));mgrad=fgrad.copy()
    bek=defaultdict(list);ilk=np.array(p);z=Counter();deg={};kayip=set();sag={};koru=set()
    parca={};son={};istem={}
    for no,(t,k,c,vary,y,ids,od,yol) in enumerate(ev,1):
        for num,ce in bek.pop(no,()):
            u.al(num,ce)
            ka,ef,em,df,dm=istem.pop(num)
            if ce is not None and son.get(ka)==num:
                parca[ka]=-((ef-ce)*df+1.5*(em-ce)*dm)
        if k in parca:w[k]=np.clip(w[k]+beta*parca.pop(k),-5,5)
        if tip=='esnek':u.ref[k]=int(m[k].argmax())
        r=u.ref[k]
        sec,v,uz,i,j,l,_=u.sor(k,c,lambda i:data[i][ids[i]])
        a=f[k]@ilk
        e=1 if a[j]>=0 else -1
        if t>16:
            z['sekiz']+=int(np.count_nonzero((a>=0)==gt[y]))
            z['eylem']+=int(e==2*gt[y][j]-1)
            z['degisen_referans']+=int(k!=r)
        g=None if od[j] is None else 2*od[j]-1
        if l>=0:
            dur,var,hata,kopya=yol[l]
            gec=None if not var else (g if kopya else 2*(gt[y][j]^hata)-1)
            bek[no+dur].append((no,gec))
            istem[no]=(k,a[j],m[k]@ilk[:,j],ilk[:,j]@fgrad[k],ilk[:,j]@mgrad[k])
        son[k]=no
        x=u.isle(k,c,sec,v,uz,j,l,g)
        u0,alfa,b,re=sig(np.tanh(x@T[0])@T[1]+w[k])
        y0=E[r]+u0*(E[v]-E[r])
        ff=f[k]+alfa*(y0-f[k]);g0=m[k]+re*(f[k]-m[k])
        mm=g0+b*(ff-g0)
        fgrad[k,:,0]=alfa*u0*(1-u0)*(E[v]-E[r])
        fgrad[k,:,1]=alfa*(1-alfa)*(y0-f[k])
        mgrad[k]=b*fgrad[k]
        mgrad[k,:,2]=b*(1-b)*(ff-g0)
        mgrad[k,:,3]=(1-b)*re*(1-re)*(f[k]-m[k])
        f[k]=ff;m[k]=mm
        ok=mm.argmax()==y
        if t<=16:continue
        z['son']+=int(ok)
        if not vary and not ok:kayip.add(k)
        if vary:
            if t==32:
                z['ogrendi']+=int(ok)
                if ok:koru.add(k)
            if 33<=t<=48 and not ok:koru.discard(k)
            if t==48:deg[k]=ok;z['baski']+=int(ok)
            if t==64:
                z['iki_yon']+=int(deg[k] and ok);z['bitis']+=int(ok)
    return dict(n=n,ad=ad,hasar=len(kayip),korudu=len(koru),istenen=u.ek,kamera=u.kamera,**z)
def tek(n):
    return {h:[omur(n,a,h) for a in (*ORT,'yeni','eskiye')] for h in ('ilk','esnek')}
def calis():
    with cf.ProcessPoolExecutor(4) as havuz:
        data=list(havuz.map(tek,range(27000,27024)))
    rap={}
    for k in ('ilk','esnek'):
        rows=[x for d in data for x in d[k]]
        ana=ozet([d for d in rows if d['ad'] in ORT])
        ek={a:top([d for d in rows if d['ad']==a]) for a in ('yeni','eskiye')}
        rap[k]=dict(ana=ana,ek=ek,kayit=rows)
        print(k,ana['gecis'],ana['toplam'],ek)
    kay('ek17.json',rap)
if __name__=='__main__':calis()

