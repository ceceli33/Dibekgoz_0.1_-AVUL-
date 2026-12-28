"""Exploratory replay to separate timing of reads from timing of full calls."""
from seri100 import *
def effect(arg):
    i,t=arg;ss=61075030+list(TEST).index(t)*100+i;s=load(path(ROOT/'seri',100,i))
    seq=world(i,ss,t,TEST[t])
    z,A,_=play(s,seq)
    original=(A[:,3]+A[:,4]).astype(int);read=original>0
    out=dict(i=i,task=t,seed=ss,n=z['n'],reward=z['reward'],reads=z['reads'],wakes=z['wakes'],fixed_read=[],both_random=[])
    for k in range(3):
        g=sense.rng(ss+7777000*(k+1))
        b=original.copy()
        b[read]=g.permutation(b[read])
        for name,schedule in [('fixed_read',b),('both_random',g.permutation(original))]:
            q,_,_=play(s,seq,'matched',schedule.tolist())
            assert q['wakes']==z['wakes'] and q['reads']==z['reads']
            out[name].append(q['reward'])
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as pool:
        rr=list(pool.map(effect,[(i,t) for t in ('mix','window','triple','stable','returnworld') for i in range(8)]))
        print(json.dumps(rr,sort_keys=True,indent=1))
