"""Sadece sınama/eğitim düzeneği. Piksel ve ses üretimi, hedefler ve sayımlar burada."""
from zihin import *
NOISES=['normal','edge','white','hard']
def scene(sc,seed,n,kind='mix',world=0):
    assert n%2==0
    r=np.random.default_rng(seed)
    known=r.integers(0,N,size=n//2)
    unseen=r.integers(N,2*N,size=n//2)
    ids=np.r_[known,unseen];r.shuffle(ids)
    perm=seq(sc)[world]
    vid=np.where(ids<N,perm[ids%N],N+np.roll(perm,1)[ids%N])
    truth=np.where(ids<N,vid,-1)
    label=r.integers(0,4,n) if kind=='mix' else np.full(n,NOISES.index(kind))
    ac=np.empty((n,1024),'<i2');vc=np.empty((n,12,12),'u1')
    for j,no in enumerate(NOISES):
        k=np.where(label==j)[0]
        ac[k]=raw(sc,ids[k],'a',no,r)
        # Yeni dış görüntü. Doğrudan ağın ürettiği beklenti kullanılmaz.
        vc[k]=raw(sc,vid[k],'v','normal' if no!='hard' else 'white',r)
    return ac,vc,truth,ids
def transform(ac,name):
    if name=='normal':return ac
    if name=='gain':return np.rint(ac*10**.1).clip(-32768,32767).astype('<i2')
    if name=='shift':
        b=np.zeros_like(ac);b[:,32:]=ac[:,:-32];return b
    raise ValueError(name)
def count(ans,y,num,details):
    return dict(n=len(y),old=int((y>=0).sum()),seen_hit=int(((ans==y)&(y>=0)).sum()),
        top=int(((details['top']==y)&(y>=0)).sum()),false=int(((ans>=0)&(y<0)).sum()),
        wrong=int(((ans>=0)&(ans!=y)&(y>=0)).sum()),ok=int((ans==y).sum()),
        extra=int(num),consult=details['used'],flip=details['diff'])
def trial(b,data,mode='full',variant='normal'):
    a,v,y,_=data
    calls=[]
    def look(ix):
        calls.extend(ix.tolist());return v[ix]
    ans,num,z=b.decide(transform(a,variant),look,mode,budget=[0,0],detail=True)
    assert len(calls)==num==len(set(calls))
    if mode!='all':assert all((pos+1)//4>=i for i,pos in enumerate(calls,1))
    return count(ans,y,num,z),ans
def fit_data(i,part,n):
    data=[]
    for k in range(n):
        sc=96100000+i*1000+part*100+k
        bg=gallery(sc)
        a,v,y,ids=scene(sc,sc+431001,256)
        j,x=inputs(a,bg)
        cls=np.where(y<0,2,np.where(j==ids,0,1))
        better=visual(v,bg)==y
        data.append((x,cls,better))
    return tuple(np.concatenate(z) for z in zip(*data))
def training(s):
    i=s['i'];x,y,good=fit_data(i,1,6)
    g=Gate(88121+i).fit(x,y,np.zeros(len(y)))
    x,y,good=fit_data(i,2,8);p,_=g.scores(x)
    baseline=np.where(p[:,0]>p[:,2],0,2)==y
    g=Gate(87121+i).fit(x,y,good.astype(int)-baseline.astype(int))
    x,y,good=fit_data(i,3,2);p,m=g.scores(x)
    before=policy(s['specialist'])
    s['specialist'],hits=update_core(s['specialist'],p,x,y,1510+i)
    s['policy']=policy(s['specialist'])
    s['gate']=g.state()
    x,y,good=fit_data(i,4,3);p,m=g.scores(x)
    s['threshold']=max(0.,float(np.quantile(m,.77)))
    return dict(initial=1536,train=2048,core=512,reward=hits,changed=sum(a!=b for a,b in zip(before,s['policy'])),calibration=len(y),threshold=s['threshold'])
