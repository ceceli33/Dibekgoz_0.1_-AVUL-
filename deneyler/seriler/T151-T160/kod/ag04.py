"""Yaşayan karar katmanı. Etiket, dünya türü ve değişim takvimine erişmez."""
from math import exp,isfinite
import json,zlib
from kopru import Kopru,en

D=10
ILK=(-1.7,)+(0.,)*(D-1)
def kis(x,b=5.):return min(b,max(-b,x))
def sicak(i):return [float(i==j) for j in range(10)]
def kay(a,b,r):return [x+r*(y-x) for x,y in zip(a,b)]
def isaret(x):return 1 if x>=0 else -1

class Duyu:
    """Dalları ortak, sabit koda çözer. Her kol aynı algı ve yoklama planını kullanır."""
    def __init__(self,b,p):
        self.b=b
        self.p=p
        self.t=self.cam=self.ek=0
        self.seviye=[[.75]*5 for _ in range(2)]
        self.sira=[0]*10
        self.gecis=[0]*10
    def algila(self,k,c,oku):
        self.t+=1
        g=self.seviye[c]
        ad={i:self.b.tahmin({i:oku(i)}) for i in (0,1)}
        sec=(2,3,4) if self.cam<self.t//4 else (2,3)
        a=sec[(self.t//5)%len(sec)] if self.t%5==0 else max(sec,key=lambda i:g[i])
        self.cam+=int(a==4)
        ad[a]=self.b.tahmin({a:oku(a)})
        oy=[0.]*10
        for i,v in ad.items():oy[v]+=max(.02,2*g[i]-1)*(.58 if i<2 and ad[0]==ad[1] else 1.)
        v=en(oy)
        diff=[j for j in range(8) if self.p[k][j]!=self.p[v][j]]
        js=diff or list(range(8))
        self.gecis[k]+=1
        j=js[self.gecis[k]%len(js)]
        yol=-1
        if self.ek<self.t//4 and (k!=v or self.t%11==0):
            yol=self.sira[k]%3
            self.sira[k]+=1
            self.ek+=1
        assert max(self.ek,self.cam)<=self.t//4
        return ad,v,j,sum(z==v for z in ad.values()),a,yol
    def gozle(self,c,ad,j,y):
        if y is None:return
        g=self.seviye[c]
        for i,v in ad.items():g[i]+=.10*(int(self.p[v][j]==y)-g[i])

class Sinir:
    """Üst nöron, karar ağırlıkları ve geri çağırma bağlantıları. Kayıt evreni dışarıdadır."""
    def __init__(self,p,mod='canli',theta=ILK,sabit=.2,beta=.25,uzun=False):
        self.mod=mod
        self.uzun=uzun
        self.sabit=sabit
        self.beta=beta
        self.p=[list(r) for r in p]
        self.w=[r[:] for r in self.p]  # 10 x 8 eylem
        self.m=[sicak(i) for i in range(10)] # 10 x 10 kavram
        self.q=list(theta)
        self.iz=[None]*10
        self.gecmis=[[10,0,0] for i in range(10)]
        self.bek={}
        self.ust=self.alt=0
    def karar(self,k,j):
        return isaret(self.w[k][j])
    def hatirla(self,k):return en(self.m[k])
    def yaz(self,k,v,uz,gec,y,j):
        # Bu hedef sadece seçilen eylemin görülebilen sonucundan türetilir.
        # Bir gözlem iki bağa da uyuyorsa yeni adaya yazılmaz.
        if y is None or self.mod=='donuk':return
        f=self.p[v][j]==y
        d=self.p[k][j]!=self.p[v][j]
        if v!=k and not d:return
        if v==k and not f:return
        hedef=v if f else k
        h=self.gecmis[k]
        if h[0]!=v:h[:]=[v,0,0]
        a=h[1]/3.
        b=h[2]/3.
        x=(1.,float(v==k),float(gec),float(f),uz/3.,a,b,float(hedef==k),
           float(gec and not f),float(uz==3 and v!=k))
        h[1+int(gec)]=kis(h[1+int(gec)]+(1 if f else -1),3)
        if self.mod=='gec' and v!=k and not gec:return
        if self.mod in ('sabit','gec'):r=self.sabit
        else:r=1/(1+exp(-sum(u*t for u,t in zip(x,self.q))))
        before=self.w[k]
        hedefw=self.p[hedef]
        self.w[k]=kay(before,hedefw,r)
        self.m[k]=kay(self.m[k],sicak(hedef),r)
        if before!=self.w[k]:self.alt+=1
        # Son adımın türevini, gelecekte görülürse kullanılmak üzere sakla.
        if self.uzun:
            # Azalan uygunluk izi. Eski duyarlılığı yeni adımın taşıdığı ölçüde koru.
            iz=self.iz[k] or [[0.]*D for _ in range(8)]
            egim=[r*(1.-r)*u for u in x]
            self.iz[k]=[[round((1-r)*b+(yeni-eski)*g,3) for b,g in zip(row,egim)]
                        for row,eski,yeni in zip(iz,before,hedefw)]
        else:
            self.iz[k]=([c-o for o,c in zip(before,hedefw)],[r*(1.-r)*u for u in x])
    def gor(self,no,k,j,v,uz,eylem,odul,yol):
        # İsteğin öngörüsü ve türevi bu olayın ödülünden önceki ağırlıklara aittir.
        if yol>=0:
            grad=None
            if self.iz[k] is not None:
                if self.uzun:grad=self.iz[k][j]
                else:
                    fark,t=self.iz[k]
                    grad=[fark[j]*a for a in t]
            self.bek[no]=[k,j,v,uz,eylem,self.w[k][j],grad]
        y=None if odul is None else (eylem if odul else -eylem)
        self.yaz(k,v,uz,False,y,j)
    def al(self,no,odul):
        k,j,v,uz,eylem,once,grad=self.bek.pop(no)
        if odul is None:return
        y=eylem if odul else -eylem
        if self.mod in ('canli','ters','sifirdan') and grad is not None:
            s=(-1 if self.mod=='ters' else 1)*self.beta*(y-once)
            q=[kis(t+s*g) for t,g in zip(self.q,grad)]
            self.ust+=int(q!=self.q)
            self.q=q
        self.yaz(k,v,uz,True,y,j)

def kaydet(beyin,duyu):
    # Sıkıştırılmış ağ, köprü, sayaçlar ve öğrenci tarafındaki bekleyen istekler.
    a=dict(vars(duyu))
    a.pop('b');a.pop('p')
    data=json.dumps([vars(beyin),a],allow_nan=False,separators=(',',':')).encode()
    r=b'AV04'+duyu.b.dump()+zlib.compress(data,9)
    return r+zlib.crc32(r).to_bytes(4,'little')

def yukle(r):
    if not (1136<len(r)<65536 and r[:4]==b'AV04' and zlib.crc32(r[:-4])==int.from_bytes(r[-4:],'little')):
        raise ValueError('Hasarlı AV04')
    b=Kopru.restore(r[4:1132])
    u=zlib.decompressobj()
    buf=u.decompress(r[1132:-4],65536)
    if not u.eof or u.unused_data or u.unconsumed_tail:raise ValueError('Sıkıştırma')
    x,d=json.loads(buf)
    obj=Sinir(x['p'])
    duyu=Duyu(b,obj.p)
    if set(x)!=set(vars(obj)) or set(d)!=set(vars(duyu))-{'b','p'}:raise ValueError('Biçim')
    x['bek']={int(k):v for k,v in x['bek'].items()}
    obj.__dict__.update(x)
    duyu.__dict__.update(d)
    if (len(obj.q)!=D or not all(isfinite(a) for a in obj.q)
       or not all(len(o)==10 and all(len(y)==n for y in o) for o,n in [(obj.w,8),(obj.m,10),(obj.p,8)])
       or max(duyu.cam,duyu.ek)>duyu.t//4 or len(obj.bek)>6):raise ValueError('Alan')
    return obj,duyu
