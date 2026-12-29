"""T168. Soru ağına yalnızca görülebilen işaretler girer. Dış simülasyon tapeyi üretir."""
import os,sys,json,math,random
from pathlib import Path
import numpy as np
from collections import defaultdict,Counter
from functools import lru_cache
K=Path(__file__).resolve().parent
OUT=K/'sonuc'
sys.path.insert(0,str(K.parents[1]/'T151-T160'/'kod'))
from deney04 import baslat,dunya,ORT,B
from ag04 import en
def kay(ad,z):
    (OUT/ad).write_text(json.dumps(z,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def al(ad):return json.loads((OUT/ad).read_text())
@lru_cache(maxsize=88)
def taban(n):return baslat(n)
def s(z):return 1./(1.+math.exp(-z))
def ic(a,b):return sum(x*y for x,y in zip(a,b))
def buyuk(x):return max(range(len(x)),key=x.__getitem__)
D=21
class Sor:
    def __init__(self,p,q,seed,mod):
        self.p=p;self.q=q;self.mod=mod
        self.r=random.Random(seed*379+12)
        self.kanal=[[.75]*5 for _ in range(2)]
        self.varlik=[[0.]*8 for _ in range(2)]
        self.son=[-1]*10
        self.ara=[[0.]*3 for _ in range(10)]
        self.oy=[[0.]*3 for _ in range(10)]
        self.kamera=self.ek=self.t=0
        self.ses=[0]*10
        self.iz=[None]*10
        self.bek={};self.gec=[None]*10
        self.guncel=0
    def al(self,no,y):
        k,v,j,l,ilk=self.bek.pop(no)
        if y is None:return
        a=self.p[v][j]*y
        d=self.p[v][j]!=self.p[k][j]
        if self.gec[k] is None or d:self.gec[k]=(v,a,d)
        if d:
            self.oy[k][l]=.76*self.oy[k][l]+a
            self.ara[k][l]=.8*self.ara[k][l]+1
        self.guncel+=1
    def sor(self,k,c,oku):
        self.t+=1
        g=self.kanal[c]
        aa={i:B.tahmin({i:oku(i)}) for i in (0,1)}
        sec=(2,3,4) if self.kamera<self.t//4 else (2,3)
        i=sec[(self.t//5)%len(sec)] if self.t%5==0 else max(sec,key=lambda i:g[i])
        self.kamera+=int(i==4)
        aa[i]=B.tahmin({i:oku(i)})
        w=[0.]*10
        for h,u in aa.items():w[u]+=max(.02,2*g[h]-1)*(.58 if h<2 and aa[0]==aa[1] else 1.)
        v=en(w)
        uz=sum(u==v for u in aa.values())
        fx=[]
        for j,z in enumerate(self.varlik[c]):
            a,b=self.p[k][j],self.p[v][j]
            fx.append([1.,a*b,s(z),a*b*s(z),float(self.son[k]==j)])
        uni=self.r.randrange(8)
        j=uni if self.mod=='rast' else buyuk([ic(row,self.q) for row in fx])
        self.son[k]=j
        l=-1
        # Aynı harcama düzeni. Aktif nöron sekiz sorudan birini belirler.
        if self.ek<self.t//4 and (v!=k or self.t%11==0):
            l=self.ses[k]%3;self.ses[k]+=1;self.ek+=1
        assert max(self.kamera,self.ek)<=self.t//4
        return aa,v,uz,i,j,l,fx[j]
    def isle(self,k,c,ad,v,uz,j,l,y):
        g=self.kanal[c]
        z=self.varlik[c]
        z[j]=.96*z[j]+.56*(float(y is not None)-s(z[j]))
        if y is not None:
            for i,u in ad.items():g[i]+=.1*(int(self.p[u][j]==y)-g[i])
        if l>=0:self.bek[self.t]=(k,v,j,l,y)
        once=self.iz[k] or [k,0.,0.,0.]
        tekrar=once[0]==v
        a=self.p[v][j]*(y or 0)
        d=int(self.p[v][j]!=self.p[k][j])
        tarih=self.gec[k];self.gec[k]=None
        pv,b,di=tarih or (k,0,False)
        ayni=pv==v
        destek=[min(1.,t/2.) for t in self.ara[k]]
        oy=[math.tanh(t) for t in self.oy[k]]
        x=[1.,float(v==k),uz/3.,d,a,a*d,float(tekrar),once[1],once[2],once[3],
            float(ayni),b,b*int(di),b*int(ayni),float(pv==k),*oy,*destek]
        assert len(x)==D
        self.iz[k]=[v,.76*once[1]+.24*a*d,.76*once[2]+.24*float(v==k),.76*once[3]+.24*float(tekrar)]
        for r in (self.ara[k],self.oy[k]):
            for h in range(3):r[h]*=.94
        return x

def ak(n,ad,q,mod='ag',kayit=False,dis=None):
    gt,data,p=taban(n)
    ev=dunya(n,ad,gt) if dis is None else dis
    u=Sor(p,q,n,mod)
    bek=defaultdict(list); log=[];stats=Counter();xar=[];ornek=None
    for no,(t,k,c,m,y,ids,od,yol) in enumerate(ev,1):
        for num,cev in bek.pop(no,[]):u.al(num,cev)
        kan=[]
        def oku(i):
            assert i not in kan and len(kan)<3
            kan.append(i)
            return data[i][ids[i]]
        sec,v,uz,i,j,l,fx=u.sor(k,c,oku)
        assert kan==[0,1,i]
        # İki işaretli eylemde seçilen eylem ve tek bitlik ödül bu işareti birebir belirler.
        g=None if od[j] is None else 2*od[j]-1
        gec=None
        if l>=0:
            dur,var,hata,kopya=yol[l]
            gec=None if not var else (g if kopya else 2*(gt[y][j]^hata)-1)
            if no+dur>len(ev):gec=None
            bek[no+dur].append((no,gec))
        x=u.isle(k,c,sec,v,uz,j,l,g)
        # Soru ağında istenen getiri: karşıt iki öneriyi sınayan ulaşılabilir sonuç.
        odeme=int(g is not None and u.p[v][j]!=u.p[k][j])
        xar.append((fx,odeme))
        stats.update(soru=1,ayiran=odeme,olasi=int(any(a!=b for a,b in zip(p[k],p[v]))),
                     gelen=int(gec is not None),istenen=int(l>=0),kamera=int(i==4))
        log.append((t,k,v,j,x,gec or 0,y,m,no,i,l,u.ek,u.kamera,g or 0,(no+dur) if l>=0 else 0))
        if kayit and no==640:
            ornek={h:r for h,r in vars(u).items() if h!='r'}
            ornek=json.loads(json.dumps(ornek))
    return p,log,xar,stats,ornek

def ogret_soru():
    d=[]
    for n in range(16780,16788):
        for a in ORT:d+=ak(n,a,[0]*5,'rast')[2]
    X=np.array([x for x,y in d]);y=np.array([y for x,y in d])
    q=np.zeros(5)
    for _ in range(320):
        z=1./(1+np.exp(-X@q))
        q+=1.4*(X.T@(y-z)/len(y)-.001*q)
    return q.tolist()

