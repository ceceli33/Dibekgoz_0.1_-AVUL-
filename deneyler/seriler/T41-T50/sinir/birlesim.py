"""Read-only S07 child-layer audit.
python -B birlesim.py PATH_TO_EXPERIMENT > birlesim.json
PATH_TO_EXPERIMENT contains hybrid.py and avul/ or supply the AVUL path as second argument.
"""
import sys,math,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
folder=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(folder),str(Path(sys.argv[2]).resolve() if len(sys.argv)>2 else folder/'avul')]
import hybrid as h
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
assert __debug__
def test(i):
    seed=95170001+i
    F,L=h.forward,h.learn
    recent=[]
    ds=[]
    gs=[]
    seen=[0,0,0]
    def score(ch,x,p,flat):
        out=F(ch,x,p,flat)
        q,(u,a,r,v)=out
        assert not flat and u in [-1,1]
        scaled=[math.tanh(ch['a'])*b for b in ch['b']]
        qp=h.h.x.sigmoid(h.h.t33.logistic(p)+u*sum(b*f for b,f in zip(scaled,v)))
        ds.append(abs(q-qp))
        recent.append((out,p,x))
        del recent[:-2]
        return out
    def update(s,cache,y):
        ch=s['child']
        _,p,x=next(r for r in recent if r[0] is cache)
        old=deepcopy(ch)
        q,(u,a,r,v)=cache
        check=ch['n'] in (1,16,127)
        if check:
            def loss(child):
                p0=F(child,x,p,False)[0]
                return -math.log(p0 if y else 1-p0)
            g=[]
            for k in range(6):
                plus=deepcopy(old);minus=deepcopy(old)
                if k==0:
                    plus['a']+=1.e-5;minus['a']-=1.e-5
                else:
                    plus['b'][k-1]+=1.e-5;minus['b'][k-1]-=1.e-5
                g.append((loss(plus)-loss(minus))/2.e-5)
        L(s,cache,y)
        assert old['parent']==ch['parent'] and [ch['id'],ch['parent']] in s['bank']
        seen[0]+=1
        seen[1]+=int(ch['a']!=old['a'])
        seen[2]+=int(ch['b']!=old['b'])
        if check:
            expected=[max(-3,min(3,old['a']-.045*g[0]))]+[max(-2,min(2,.999*b-.045*d)) for b,d in zip(old['b'],g[1:])]
            gs.extend(abs(l-r) for l,r in zip(expected,[ch['a'],*ch['b']]))
    h.forward=score;h.learn=update
    try:
        tape=h.world(i,seed,'returnworld',8192)
        z,*_=h.run(i,tape,'fusion')
    finally:
        h.forward=F;h.learn=L
    assert max(gs,default=0.)<1.e-7 and max(ds,default=0.)<1.e-12
    assert seen[0]==z['updates'] and len(ds)==2*seen[0]
    return dict(seed=seed,updates=seen[0],hidden=seen[1],output=seen[2],predictions=len(ds),
                collapsed_max=max(ds,default=None),coordinates=len(gs),step_max=max(gs,default=None),water=z['water'])
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2,mp_context=get_context('fork')) as pool:
        rows=list(pool.map(test,range(8)))
    assert any(r['hidden'] and r['output'] and r['coordinates'] for r in rows)
    print(json.dumps(dict(sha256=hashlib.sha256((folder/'hybrid.py').read_bytes()).hexdigest(),rows=rows),indent=2))
