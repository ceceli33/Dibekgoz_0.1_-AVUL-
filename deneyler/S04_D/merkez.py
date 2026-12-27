"""S04-D • Üç çevrimli küçük bir denetleyici ve çarpımsal geçici bellek.
Girdi dizilerinin tamamı aynı sembol uzayında. Ayrı eylem ve nesne tabloları yok.
"""
import numpy as np

D=36
H=32
R=3
S=3
DT=np.float64
I=np.eye(D,dtype=DT)

def soft(x):
    w=np.exp(x-x.max(-1,keepdims=True))
    return w/w.sum(-1,keepdims=True)

def dsoft(p,g):
    return p*(g-(g*p).sum(-1,keepdims=True))

def init(seed,kind="full"):
    g=np.random.default_rng(seed)
    def rn(*s,scale=.25):return g.normal(0,scale,s)
    if kind=="linear":
        return dict(F=rn(3,3,scale=.025),A=rn(R,S*D,2*(S+1)+1,scale=.02),
                    bias=rn(R,2*(S+1)+1,scale=.05))
    p=dict(F=rn(3,3,scale=.025),W=rn(S*D,H,scale=.02),T=rn(R,H),U=rn(H,2*(S+1)+1,scale=.18),
                b=rn(2*(S+1)+1,scale=.05))
    if kind=="feedback":
        p["C"]=rn(S+2,H,scale=.02)
    return p

def features(Q,h):
    return np.column_stack([np.einsum('bid,bd->bi',Q,h),h.sum(-1),(h*h).sum(-1)])

def run(p,stream,query,kind='full',target=None,trace=False):
    """stream [B,T], query [B,3]. target yalnız eğitim kaybını hesaplar."""
    # Akış üzerinde her konumdan başlayan pencereler. Olay sınırı verilmez.
    events=np.lib.stride_tricks.sliding_window_view(stream,3,axis=1)
    b=len(query)
    X=I[events]
    Q=I[query]*(query>=0)[:,:,None]
    F=soft(p['F'])
    K,L,V=np.einsum('ij,bnjd->ibnd',F,X)
    if kind=='misbind':
        if target is not None: raise ValueError("Sadece tanıda kullanılabilir")
        V=np.roll(V,V.shape[1]//2,axis=1)
    flat=Q.reshape(b,-1)
    if kind=='static': flat=np.zeros_like(flat)
    if kind!='linear':
        z=flat@p['W']
    h=np.zeros((b,D),DT)
    saved=[]
    for t in range(R):
        if kind=='linear':
            c=None
            a=flat@p['A'][t]+p['bias'][t]
        else:
            base=z+p['T'][t]
            if kind=='feedback':
                base=base+features(Q,h)@p["C"]
            c=np.tanh(base)
            a=c@p['U']+p['b']
        mix=soft(a[:,:-1].reshape(b,2,S+1))
        gate=1/(1+np.exp(-a[:,-1:]))
        if kind=='single': gate=gate if t==R-1 else gate*0
        mem=np.concatenate([Q,h[:,None,:]],axis=1)
        # Her turda iki okuma vektörü, sorgu ile önceki durumdan öğrenilmiş karışımlar.
        u,v=np.swapaxes(mix@mem,0,1)
        x=np.einsum('bnd,bd->bn',K,u)
        y=np.einsum('bnd,bd->bn',L,v)
        # Çarpımsal kesişim. Kelime eşitliği, doğru yol ve konum maskesi yok.
        w=x*y
        m=np.einsum('bn,bnd->bd',w,V)
        raw=(1-gate)*h+gate*m
        scale=np.sqrt((raw**2).sum(-1,keepdims=True)+.0004)
        nxt=raw/scale
        if target is not None or trace:
            saved.append((c,mix,gate,mem,h,u,v,x,y,w,m,scale,nxt))
        h=nxt
    scores=10*h
    if target is None:
        return (scores,saved) if trace else scores
    pr=soft(scores)
    loss=-np.log(pr[np.arange(b),target]).mean()
    pr[np.arange(b),target]-=1
    dh=pr*(10/b)
    grad={k:np.zeros_like(v) for k,v in p.items()}
    dK,dL,dV=[np.zeros_like(V) for _ in range(3)]
    for t in reversed(range(R)):
        c,mix,gate,mem,old,u,v,x,y,w,m,scale,nxt=saved[t]
        dr=(dh-(dh*nxt).sum(-1,keepdims=True)*nxt)/scale
        dg=(dr*(m-old)).sum(-1,keepdims=True)*gate*(1-gate)
        dm=dr*gate
        dh=dr*(1-gate)
        dw=np.einsum('bd,bnd->bn',dm,V)
        dV+=w[:,:,None]*dm[:,None,:]
        dx=dw*y
        dy=dw*x
        dK+=dx[:,:,None]*u[:,None,:]
        dL+=dy[:,:,None]*v[:,None,:]
        dUV=np.stack([np.einsum('bn,bnd->bd',dx,K),np.einsum('bn,bnd->bd',dy,L)],axis=1)
        dh+=np.einsum('bi,bid->bd',mix[:,:,-1],dUV)
        da=dsoft(mix,dUV@mem.transpose(0,2,1)).reshape(b,-1)
        da=np.concatenate([da,dg],axis=1)
        if kind=='linear':
            grad['A'][t]=flat.T@da
            grad['bias'][t]=da.sum(0)
            continue
        grad['U']+=c.T@da
        grad['b']+=da.sum(0)
        dz=(da@p['U'].T)*(1-c*c)
        if kind=='feedback':
            grad['C']+=features(Q,old).T@dz
            df=dz@p['C'].T
            dh+=np.einsum('bi,bid->bd',df[:,:S],Q)+df[:,S:S+1]+2*old*df[:,S+1:]
        grad['T'][t]=dz.sum(0)
        grad['W']+=flat.T@dz
    grad['F']=dsoft(F,np.einsum('ibnd,bnjd->ij',np.stack([dK,dL,dV]),X))
    return loss,grad

def update(p,opt,gr,i,lr):
    norm=sum(np.sum(x*x) for x in gr.values())**.5
    for k,g in gr.items():
        g=g/max(norm/2,1)
        ma,va=opt.setdefault(k,(np.zeros_like(g),np.zeros_like(g)))
        ma*=.9
        ma+=.1*g
        va*=.999
        va+=.001*g*g
        p[k]-=lr*(ma/(1-.9**i))/(np.sqrt(va/(1-.999**i))+1e-8)
