"""Online conditional execution for AVUL 0.2. A gate sees only pre-action observations."""
import sys,math,gzip,json,hashlib
from copy import deepcopy
from pathlib import Path
if not __debug__:raise RuntimeError('Please enable Python assertions')
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
P=ROOT/'AVUL02'
sys.path.insert(0,str(P))
import avul02 as old
from avul02 import np,dumps,sha
from run90 import world
from plan90 import read
# Timings vary on each fresh run. Check original uncompressed model digests
# before accepting the new local chain and audit all its predecessor files.
from plan90 import audit as audit90
def t90_anchor():
    audit90(P/'seri')
    wanted=['be7ede27f48ba3f095a9d7464fef1f378bb66519d9774a287e3b657f55b80a31', 'b82f46346ab488691140bf8b8e1c4da475ad93e384cfb39688d583fc8c7f64e5', '73a1b4451aab786941f2df5b409ddc4224c22f5831cbde5e1ffcb8f6d55d3e02', '26eb8ac144dae7138d61a76dface70ca85564eed6c72d5ea250701c67d190ca7', '8858c122b1f2494992ce01bec471b131be656c77a25f1b3d6685d6d9de383bd6', '218dc81d7bbc374043e5e3e73afabb4370558eb6eb01c994b5ba81b9bd8dbd4c', 'b6a77a5022d35c7b78cfcd9771183889846a5950bd598f865f540f704db10abf', 'fddfd58e2b72d06eed00842446186bd1b7ef3fa30b0c0335ebd24b4bd9d086d9']
    for i,h in enumerate(wanted):
        path=P/f'seri/M90/{i}.json.gz'
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==h, path
    return sha(P/'seri/T90.json')
T90=t90_anchor()

POLICIES=('learn','always','memory','random','rule','frozen','coin','global')
COST=.012
def roots():
    assert sha(P/'seri/T90.json')==T90 and sys.byteorder=='little'
    assert (old.Q.bytes90(),old.g.L.nbytes())==(15568,152)
    p=read(P/'seri',90)['out'];assert p==[sha(P/f'seri/M90/{i}.json.gz') for i in range(8)]
    return old.backup()+p
def initial(i):
    assert 0<=i<8
    p=P/f'seri/M90/{i}.json.gz';assert sha(p)==read(P/'seri',90)['out'][i]
    model=old.load(p);assert model['mode']=='deep' and model['i']==i
    gate=dict(clock=0,active=0,weights=[[0.]*10 for _ in range(2)],freq=.5,loss=.20,slow=.20,
              last=[-1]*16,random=19309651+701*i,need=.5,short=[.5]*16)
    return dict(version='AVUL-0.2-T100',model=model,gate=gate,perception=None)
def save(path,s):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(gzip.compress(dumps(s).encode(),5,mtime=0))
    assert load(path)==s
def load(path):
    o=json.loads(gzip.decompress(Path(path).read_bytes()))
    assert o['version']=='AVUL-0.2-T100' and o['model']['mode']=='deep'
    return o
def address(c,v):
    return int(c[0])|((v[0]>0)<<1)|((v[1]>0)<<2)|((v[2]>0)<<3)
def estimate(row):
    ok,n,fast,vis=row
    return .7*((ok+1.)/(n+2.))+.3*(fast if vis else .5)
def dot(w,x):return sum(a*b for a,b in zip(w,x))
def update(row,y):
    ok,n,fast,vis=row
    return [.96*ok+y,.96*n+1,.76*fast+.24*y,vis+1]
class Student:
    """Two payoff estimates. Learning uses only the selected policy and selected outcome."""
    def __init__(self,s,policy='learn',rate=.5):
        assert policy in POLICIES and 0<=rate<=1
        self.policy=policy;self.rate=rate;self.model=old.Model(s['model'])
        self.g=deepcopy(s['gate']);self.perception=deepcopy(s.get('perception'))
        self.pending=None;self.last_p=None;self.memo=None
        assert self.model.s['tick']==24576+self.g['active']
    def state(self):
        assert self.pending is None
        assert self.model.s['tick']==24576+self.g['active']
        return dict(version='AVUL-0.2-T100',model=self.model.state(),gate=deepcopy(self.g),perception=deepcopy(self.perception))
    def choose(self,c,v,r):
        assert self.pending is None
        a,b=address(c[0],v[0]),address(c[1],v[1])
        table=self.model.v['table']
        g=self.g
        pa,pb=estimate(table[a]),estimate(table[b])
        j=int(r[1]<.5) if pa==pb else int(pb>pa)
        h,l=(b,a) if j else (a,b)
        top=max(pa,pb);gap=abs(pa-pb)
        age=max(0,g['clock']-g['last'][l])
        stale=min(1.,age/32.)
        surprise=min(1.,max(-1.,6*(g['loss']-g['slow'])))
        x=[1.,2*top-1,min(1.,gap*2.5),stale-.5,
           min(1.,5*abs(top-g['short'][h])),surprise,
           min(1.,5*abs(min(pa,pb)-g['short'][l])),g['need']-.5,
           float(a==b),min(1.,min(table[a][1],table[b][1])/15.)-.5]
        if self.policy=='global':x=[1.]+[0.]*9
        w=g['weights']
        margin=dot(w[1],x)-dot(w[0],x)
        # Sampled computation budget. No forced cycle and no task label.
        p=.05+.90*old.sig(margin/.045)
        if self.policy=='always':p=1.
        elif self.policy=='memory':p=0.
        elif self.policy=='random':p=self.rate
        elif self.policy=='coin':p=.5
        elif self.policy=='rule':p=float(gap<.12 or surprise>.32 or stale>.92)
        g['random']=(6364136223846793005*g['random']+1442695040888963407)&((1<<64)-1)
        wake=int((g['random']>>11)/9007199254740992.<p)
        self.last_p=p;self.memo=(j,top,margin,stale,surprise)
        if wake:
            j,pred,_=self.model.choose(c,v,r)
        else:pred=top
        slot=b if j else a
        self.pending=(slot,wake,pred,x,top)
        return j,pred,wake
    def feedback(self,y):
        assert self.pending is not None and y in (0,1)
        y=int(y);slot,wake,pred,x,base=self.pending;g=self.g
        loss=(pred-y)**2;table=self.model.v['table']
        if wake:
            _,brier=self.model.feedback(y)
            assert abs(loss-brier)<1e-10
            g['active']+=1
        else:
            # The active path already writes the shared table once. During sleep
            # only this slot and external short memory advance. No deferred replay.
            table[slot]=update(table[slot],y)
        if self.policy in ('learn','global'):
            w=g['weights'][wake]
            utility=(y-base)-.25*(loss-.20)-COST*wake
            error=utility-dot(w,x)
            rate=.019/(1.+.35*dot(x,x))
            g['weights'][wake]=[max(-.45,min(.45,.9997*v+rate*error*z)) for v,z in zip(w,x)]
        g['short'][slot]+=.50*(y-g['short'][slot])
        g['last'][slot]=g['clock']
        g['loss']+=.13*(loss-g['loss']);g['slow']+=.015*(loss-g['slow'])
        g['need']=min(1.,max(0.,g['need']+.045-.080*y))
        g['freq']+=.025*(wake-g['freq']);g['clock']+=1
        self.pending=None
        return loss
