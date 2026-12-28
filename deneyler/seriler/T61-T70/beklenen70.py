"""Post-decision diagnostic. Replay first, compute simulator expectations last.
Uses chosen actions only. No latent probabilities enter any training or gate.
"""
import sys,json
from pathlib import Path
from statistics import mean
from zincir70 import motor,guven,H,np,ProcessPoolExecutor,get_context,decide
from karar70 import read,sha

def evaluate(row):
    i=row['i'];t=row['task']
    tape=H.world(i,row['seed'],t,8192)
    arms=['strict','constant','trust']
    selected={}
    probes=[]
    def trace(s,trial,y,change):
        # The action is already irrevocable. No feedback before selection.
        a,p,r,alpha=trial
        z=old(s,trial,y,change)
        probes.append((z[0],(p-y)**2,(.25*p+.75*r-y)**2,((1-alpha)*p+alpha*r-y)**2))
        return z
    for a in arms:
        old=guven.feedback
        if a=='trust':guven.feedback=trace
        try:z,A,O=(motor if a=='strict' else guven).run(i,tape,a)
        finally:guven.feedback=old
        ref=row['v'][a]
        assert z['water']==ref['water'] and z['brier']==ref['brier']
        assert A[5120:5248,1].mean()==ref['first128'] and A[5120:,1].mean()==ref['late']
        selected[a]=A[:,0].astype(int)
    # Only after all three replays have finished is the generating equation used.
    j,k=H.pairs[H.h.targetpair(i)]
    C,V,_,_=tape
    sl=np.arange(5120,5248) if t=='returnworld' else np.arange(3072,8192)
    estimates={}
    for a,act in selected.items():
        c=np.asarray(C)[sl,act[sl],0]
        v=np.asarray(V)[sl,act[sl],:]
        prob=.5+.18*(2*c-1)
        if t=='returnworld':prob+=.24*v[:,j-3]*v[:,k-3]
        assert prob.min()>0 and prob.max()<1
        estimates[a]=float(prob.mean())
    probe=[e for e in probes if sl[0]<e[0]<=sl[-1]+1]
    assert len(probe)==row['v']['trust']['trials_first' if t=='returnworld' else 'trials_gap']
    loss={name:sum(e[j] for e in probe) for j,name in enumerate(['no_vote','constant','trust'],1)}
    return dict(trials=len(probe),loss=loss,group=row['group'],i=i,task=t,expected=estimates)
def report(data):
    for t in ('returnworld','never'):
        rows=[r for r in data if r['task']==t]
        n=sum(r['trials'] for r in rows)
        print('same-choice Brier',t,n,{a:round(sum(r['loss'][a] for r in rows)/n,6) if n else None for a in ('no_vote','constant','trust')})
        for a in ('strict','constant','trust'):
            gaps=[100*mean(r['expected']['trust']-r['expected'][a] for r in rows if r['i']==i) for i in range(8)]
            print(t,a,round(100*mean(r['expected'][a] for r in rows),5),'trust gap',round(mean(gaps),5),sum(g>0 for g in gaps),sum(g<0 for g in gaps))
if __name__=='__main__':
    d=Path(sys.argv[1]);target=Path(sys.argv[2])
    assert decide(d)==read(d,70)
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as pool:
        data=list(pool.map(evaluate,[r for r in read(d,69) if r['task'] in ('returnworld','never')]))
    assert len(data)==32
    with target.open('x') as f:json.dump(dict(source=sha(d/'T70.json'),rows=data),f,indent=1)
    report(data)
