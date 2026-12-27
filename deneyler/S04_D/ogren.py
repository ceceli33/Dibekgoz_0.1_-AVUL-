"""Küçük CPU deneyi. Test üreticisinin sonuçlarına veya dosyalarına erişmez."""
import numpy as np
from merkez import init,run,update
from dunya import batch

SEEDS=(137,211,359,443,563,641,787,883)
ARMS=('mixed','long','short','single','linear','static','reverse','shuffled','feedback')
STEPS=1400
BATCH=48
LR=.02

def train(seed,arm,steps=STEPS):
    if arm not in ARMS: raise ValueError(arm)
    kind=arm if arm in ('single','linear','static','feedback') else 'full'
    p=init(seed,kind)
    opt={}
    g=np.random.default_rng(104729+seed)
    ng=np.random.default_rng(102557+seed)
    stats=[]
    rate={'long':0.,'short':1.}.get(arm,.5)
    counts=0
    for i in range(1,steps+1):
        stream,q,y=batch(g,BATCH,short=rate,reverse=(arm=='reverse'))
        counts+=int((q<0).sum())
        if arm=='shuffled':
            y=ng.permutation(y)
        loss,gr=run(p,stream,q,kind,target=y)
        if not np.isfinite(loss): raise ValueError("Sonlu olmayan kayıp")
        if i==1 or i%200==0:
            stats.append([i,float(loss)])
        update(p,opt,gr,i,LR)
    return p,kind,dict(tek=counts,cift=steps*BATCH-counts,kayip=stats,
                       parametre=sum(a.size for a in p.values()))
