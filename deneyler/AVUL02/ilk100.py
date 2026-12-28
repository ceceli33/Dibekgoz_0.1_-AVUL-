"""Post-course diagnostic. Independent frozen first decisions and sensor processing cost."""
from seri100 import *
def probe(i):
    seed_=827691750+i
    s=load(path(ROOT/'seri',100,i));p=s['perception']
    rows,z=sense.scenes(p,i,seed_,192,True)
    z['seed']=seed_;z['i']=i
    for mode in ('aligned','shuffled','silent'):
        t=list(sense.trials(p,rows,mode,seed_))
        scores={}
        for arm in ('learn','always','memory','direct','simple'):
            hits=0;u=0;w=0
            # Roll back to the original learner each time. Sample fresh random draws
            # for the stochastic gates, which are independent of hidden labels.
            gen=sense.rng(seed_+240000)
            for c,v,y,r,target in t:
                if arm=='simple':
                    j=int(r[1]<.5) if c[0][0]==c[1][0] else int(c[1][0]>c[0][0])
                else:
                    m=Navigator(s,arm)
                    m.g['random']=int(gen.integers(2**63))
                    m.outer['random']=int(gen.integers(2**63))
                    j,pred,a=m.choose(c,v,r);w+=a;u+=m.route[0]
                hits+=int(j==target)
            scores[arm]=dict(hits=hits,reads=u,wakes=w)
        z[mode]=scores
    # Measure all three forced paths and the learned policy on the same sensed sequence.
    t=list(zip(*sense.trials(p,rows,'aligned',seed_)))[:4]
    z['online']={a:play(s,t,a)[0] for a in ('learn','always','direct','memory')}
    assert s==load(path(ROOT/'seri',100,i))
    return z
if __name__=='__main__':
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as pool:
        print(json.dumps(list(pool.map(probe,range(8))),sort_keys=True,indent=1,allow_nan=False))
