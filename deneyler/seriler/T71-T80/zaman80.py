"""Post-hoc timing check of T79 only. No new data and no change to acceptance."""
from chain80 import make
from adapter80 import H,run,np,HOME
from plan80 import read
import json
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from statistics import mean,median
windows={'pre':(0,1024),'first32':(1024,1056),'next96':(1056,1152),'last896':(1152,2048),'allpost':(1024,2048)}
modes=['full','independent','greedy','gap','T70']
def job(r):
    tape=make(r['i'],r['seed'],'window',2048);slot=tape[0][0][0][0]
    out={}
    for a in modes:
        z,A,_,_=run(r['i'],tape,a)
        v=r['v'][a];assert v['water']==z['water'] and v['brier']==z['brier'] and v['flips']==A[:,3].sum()
        use=A[:,0]==slot;flip=A[:,3]==1
        assert use[1024:].mean()==v['after_rate']
        one=out[a]={'probe':v['first_probe']}
        for key,(l,h) in windows.items():
            fav=use[l:h] if l>=1024 else ~use[l:h]
            f=flip[l:h]
            one[key]={'rate':float(fav.mean()),'exp':float(.65+.25*fav.mean() if l>=1024 else .30+.35*fav.mean()),
              'down':int((f&~fav).sum()),'up':int((f&fav).sum()),'miss_primary':int((~f&~fav).sum()),'water':float(A[l:h,1].mean())}
    return dict(group=r['group'],i=r['i'],v=out)
if __name__=='__main__':
    R=[r for r in read(HOME/'sonuclar',79) if r['task']=='window']
    H.t.lockcheck()
    with ProcessPoolExecutor(6,mp_context=get_context('fork')) as pool:rows=list(pool.map(job,R))
    H.t.lockcheck()
    summary={}
    for a in modes:
        rs=[r['v'][a] for r in rows]
        v=summary[a]=dict(first=mean(r['probe'] for r in rs),median=median(r['probe'] for r in rs))
        for k in windows:
            v[k]={m:(sum if m in ('down','up','miss_primary') else mean)(r[k][m] for r in rs) for m in rs[0][k]}
    print(json.dumps(dict(summary=summary,rows=rows),indent=1))
