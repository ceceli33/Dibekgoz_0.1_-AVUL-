"""T170 ek • Soru ve yazım anında güncel örneği kullanır."""
from duyu17 import *
class Esnek:
    def __init__(self,p,q,seed,mod):
        self.ref=list(range(10));self.p=p;self.q=q;self.mod=mod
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
        k,v,j,l,ilk,ilkref=self.bek.pop(no)
        if y is None:return
        a=self.p[v][j]*y
        d=self.p[v][j]!=self.p[ilkref][j]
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
            a,b=self.p[self.ref[k]][j],self.p[v][j]
            fx.append([1.,a*b,s(z),a*b*s(z),float(self.son[k]==j)])
        uni=self.r.randrange(8)
        j=uni if self.mod=='rast' else buyuk([ic(row,self.q) for row in fx])
        self.son[k]=j
        l=-1
        # Aynı harcama düzeni. Aktif nöron sekiz sorudan birini belirler.
        if self.ek<self.t//4 and (v!=self.ref[k] or self.t%11==0):
            l=self.ses[k]%3;self.ses[k]+=1;self.ek+=1
        assert max(self.kamera,self.ek)<=self.t//4
        return aa,v,uz,i,j,l,fx[j]
    def isle(self,k,c,ad,v,uz,j,l,y):
        g=self.kanal[c]
        z=self.varlik[c]
        z[j]=.96*z[j]+.56*(float(y is not None)-s(z[j]))
        if y is not None:
            for i,u in ad.items():g[i]+=.1*(int(self.p[u][j]==y)-g[i])
        if l>=0:self.bek[self.t]=(k,v,j,l,y,self.ref[k])
        once=self.iz[k] or [self.ref[k],0.,0.,0.]
        tekrar=once[0]==v
        a=self.p[v][j]*(y or 0)
        d=int(self.p[v][j]!=self.p[self.ref[k]][j])
        tarih=self.gec[k];self.gec[k]=None
        pv,b,di=tarih or (self.ref[k],0,False)
        ayni=pv==v
        destek=[min(1.,t/2.) for t in self.ara[k]]
        oy=[math.tanh(t) for t in self.oy[k]]
        x=[1.,float(v==self.ref[k]),uz/3.,d,a,a*d,float(tekrar),once[1],once[2],once[3],
            float(ayni),b,b*int(di),b*int(ayni),float(pv==self.ref[k]),*oy,*destek]
        assert len(x)==D
        self.iz[k]=[v,.76*once[1]+.24*a*d,.76*once[2]+.24*float(v==self.ref[k]),.76*once[3]+.24*float(tekrar)]
        for r in (self.ara[k],self.oy[k]):
            for h in range(3):r[h]*=.94
        return x

