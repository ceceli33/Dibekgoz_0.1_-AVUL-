"""Use the intact T70 reference. A process handles only one rollout at once."""
import os,sys,math,inspect,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
if not __debug__:raise SystemExit('Do not disable assertions')
sys.dont_write_bytecode=True
HOME=Path(__file__).resolve().parent
P=Path(os.environ.get('T70',HOME.parent/'sonum'/'AVUL_QHM_T61_T70')).resolve()
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert sha(P/'guven.py')=='daf72dbc032073a581bb2889ef3e39858cb11239e6099b23e9168d9bcef3e637'
sys.path.insert(0,str(P))
import guven as g,yaniltma,t08,zincir70,karar70
from guven import H,h,np
import loop80 as l
assert h.Agent.decision is t08.Agent.decision
src=inspect.getsource(g.run)
old='assert (A[:,3].reshape(-1,16).sum(1)==1).all()'
assert src.count(old)==src.count('y=Y[j]')==1
patched=src.replace(old,'assert np.isin(A[:,3],[0,1]).all()').replace('y=Y[j]','y=Y[j];after(ag,dec,e,y)')
def run(i,tape,mode,cut=False,mirror=False,rate=None):
    if mode=='T70':return (*g.run(i,tape,'trust',cut,mirror),None)
    assert mode in ('full','independent','frozen','greedy','gap','random','replica')
    prior=t08.Agent.decision
    data=[];pending=[]
    def act(a,c,r):
        if mode=='replica':return prior(a,c,r)
        w=max(0,a.b.water-1)
        z=[a.score(j,w,c[j]) for j in (0,1)]
        k=int(r[1]<.5) if z[0][0]==z[1][0] else int(z[1][0]>z[0][0])
        gap=float(z[k][0]-z[1-k][0])
        m=a.b.memory[1-k]
        age=math.tanh(m.age/8)
        state=None
        if mode=='greedy':p=0.
        elif mode=='gap':p=1/(1+math.exp(1.95+11*gap-.75*(age-.5)))
        elif mode=='random':p=rate
        else:
            if 'loop' not in a.s37:a.s37['loop']=l.init()
            state=a.s37['loop']
            u=l.drive(state,w,gap,a.b.memory[k].bored(),age)
            p,feat=l.choose(state,u,gap,age,mode)
            pending.append((feat,p))
        assert 0<=p<=1
        flip=r[0]<p
        j=k^int(flip)
        pred,f,aux=z[j]
        data.append([p,gap,w]+(state['x'] if state else []))
        return (j,pred,f,w,aux,c[j]),[],flip
    def after(a,dec,e,y):
        if pending:
            feat,p=pending.pop()
            l.learn(a.s37['loop'],feat,p,e,float(y),float(dec[1]),mode)
    ns=dict(vars(g),after=after)
    exec(patched,ns)
    t08.Agent.decision=act
    try:z,A,obj=ns['run'](i,tape,'trust',cut,mirror)
    finally:t08.Agent.decision=prior
    assert not pending
    if mode=='greedy':assert not A[:,3].any()
    return z,A,obj,np.asarray(data)
