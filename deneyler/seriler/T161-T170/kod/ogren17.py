"""T168. Ayrıcalıklı hedef almayan, zaman boyunca türevle eğitilen sinirsel aktarım."""
from duyu17 import *
E=np.eye(10)
def sig(x):return 1/(1+np.exp(-np.clip(x,-30,30)))
def dizi(loglar):
    """Yalnız görülebilir akışları aynı adrese göre sırala. Y ve M dışarıda kalır."""
    uzunluk=10*len(loglar)
    X=np.zeros((64,uzunluk,D));V=np.zeros((64,uzunluk,10))
    P=np.zeros_like(V);G=np.zeros((64,uzunluk,1))
    for i,(p,log) in enumerate(loglar):
        for t,k,v,j,x,g,*_ in log:
            s=t-1;b=i*10+k
            X[s,b]=x;V[s,b]=E[v]
            P[s,b]=[z[j] for z in p];G[s,b]=g
    return X,V,P,G
def ileri(X,t):
    a,b=t
    h=np.tanh(X@a)
    return h,sig(h@b)
def baslangic(seed):
    r=np.random.default_rng(seed)
    return [r.normal(0,.22,(D,9)),r.normal(0,.25,(9,4))]
def turev(t,veri,olcek,risk=1.):
    X,V,P,G=veri
    h,o=ileri(X,t)
    hazir=np.tile(E,(X.shape[1]//10,1));f=hazir;m=hazir
    ars=[];L=0.;pay=np.abs(G).sum()
    for i in range(64):
        u,a,b,r=[o[i,:,c:c+1] for c in range(4)]
        # G, önceki durumda tahmin edilen, bu olayın sonradan ulaşan ek cevabı.
        hf=((f*P[i]).sum(1,keepdims=True)-G[i])*abs(G[i])
        hm=((m*P[i]).sum(1,keepdims=True)-G[i])*abs(G[i])
        if risk!=1.:
            katsayi=1.+(risk-1.)*((hazir*P[i]).sum(1,keepdims=True)==G[i])
            L+=((hf*hf+olcek*katsayi*hm*hm).sum())*.5
            hm=hm*katsayi
        else:L+=((hf*hf+olcek*hm*hm).sum())*.5
        z=hazir+u*(V[i]-hazir)
        nxt=f+a*(z-f)
        gec=m+r*(f-m)
        nm=gec+b*(nxt-gec)
        ars.append((hf,hm,f,m,z,nxt,gec))
        f,m=nxt,nm
    d_f=np.zeros_like(f);d_m=np.zeros_like(m);do=np.zeros_like(o)
    for i in range(63,-1,-1):
        hf,hm,f,m,z,nxt,gec=ars[i]
        u,a,b,r=[o[i,:,c:c+1] for c in range(4)]
        db=(d_m*(nxt-gec)).sum(1)
        d_gec=d_m*(1-b)
        dr=(d_gec*(f-m)).sum(1)
        df=d_f+d_m*b
        da=(df*(z-f)).sum(1)
        du=(df*a*(V[i]-hazir)).sum(1)
        do[i]=np.stack([du,da,db,dr],axis=1)
        d_f=df*(1-a)+d_gec*r+P[i]*hf
        d_m=d_gec*(1-r)+olcek*P[i]*hm
    dz=do*o*(1-o)/pay
    dh=(dz@t[1].T)*(1-h*h)
    return L/pay,[X.reshape(-1,D).T@dh.reshape(-1,9),h.reshape(-1,9).T@dz.reshape(-1,4)]
def egit(veri,seed=173,adim=128,risk=1.):
    t=baslangic(seed)
    eski=[0.,0.];kare=[0.,0.];liste=[]
    # Sayısal türev kontrolü. Eğitim örneğinin sonuç etiketi yalnız ek gözlemden gelir.
    l,g=turev(t,veri,1.5,risk)
    err=[]
    for k,i,j in [(0,1,0),(0,4,3),(1,0,0),(1,2,1),(1,3,2),(1,7,3)]:
        tmp=t[k][i,j];a=1e-5
        t[k][i,j]=tmp+a;y=turev(t,veri,1.5,risk)[0]
        t[k][i,j]=tmp-a;x=turev(t,veri,1.5,risk)[0]
        t[k][i,j]=tmp;err.append(float(abs((y-x)/(2*a)-g[k][i,j])))
    assert max(err)<1.e-6
    dur={}
    for s in range(1,adim+1):
        loss,grad=turev(t,veri,1.5,risk)
        for k in range(2):
            eski[k]=.9*eski[k]+.1*grad[k];kare[k]=.999*kare[k]+.001*grad[k]**2
            t[k]-=.045*(eski[k]/(1-.9**s))/(1.e-8+np.sqrt(kare[k]/(1-.999**s)))
        if s in (1,16,32,64,96,128):
            liste.append([s,float(loss)])
            dur[str(s)]=[a.tolist() for a in t]
    return dur,liste,max(err)
def calis():
    q=ogret_soru()
    training=[];say=Counter()
    for n in range(16800,16812):
        for ad in ORT:
            p,l,_,stats,_=ak(n,ad,q)
            training.append((p,l));say.update(stats)
    veri=dizi(training)
    weights,metrics,e=egit(veri)
    kay('t168.json',dict(soru=q,ag=weights,kayip=metrics,gradyan_hata=e,akis=say))
    print(say,metrics,e)
if __name__=='__main__':calis()

