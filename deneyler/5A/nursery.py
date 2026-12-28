"""AVUL 5A T00 continuity experiment. NumPy and stdlib only. No language input.
Each candidate gets an egocentric observation with its heading. Outcomes live
only in Tape. No ability to query an unchosen outcome, reset or change label.
"""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import sys, json, math, time, gzip, hashlib, statistics
from collections import deque
import numpy as np
from core import FrozenCore, CORE_SHA
from plastic import Plastic
BASE=Path(__file__).resolve().parent
CORE=BASE/'son.npz'
SEEDS=list(range(8701,8709))
ARMS=('dynamic','fixed','no_titan','no_core','recent8','direct_titan','core','chance')
LEARN=ARMS[:4]
TEST=('stable','transient','persistent','coin')
DIM=12
VERSION='T00-1'
def dumps(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':'))
def save_state(path,state):
    path=Path(path)
    tmp=path.with_suffix('.part')
    tmp.write_bytes(gzip.compress(dumps(state).encode(),compresslevel=6,mtime=0))
    if json.loads(gzip.decompress(tmp.read_bytes()))!=state: raise ValueError("roundtrip")
    tmp.replace(path)
def read_state(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))
def compute_views():
    # A frozen deterministic response, memoized for ALL possible pre-action
    # states of this restricted room. No outcome, action quality, or target sent.
    c=FrozenCore(CORE)
    obs=np.zeros((18,1345),dtype='f')
    a=obs[:,:1323].reshape(18,7,9,21)
    a[:,:,:,2]=1
    for col in (3,5):
        a[:,3,col,2]=0
        a[:,3,col,3]=1
    obs[:,1335:1339]=[.9,.9,.1,.9]
    obs[:,1337]=(np.arange(18)//2)/10
    obs[::2,1339]=1
    obs[1::2,1340]=1
    obs[:,1343]=1
    out=c.forward(obs)
    z=out['logits'].astype(float)
    gap=z[:,5]-np.max(np.delete(z,5,axis=1),axis=1)
    views=np.column_stack((np.tanh(gap/6), np.tanh(out['value']/8),
                           np.tanh(out['risk']/3))).reshape(9,2,4)
    return views.tolist()
class Tape:
    """Synthetic environment, independent random numbers for each action.
    After drawing, the only observation is the change in the water gauge.
    """
    def __init__(self,seed,scene,n):
        r=np.random.default_rng(seed)
        first=int(r.integers(2))
        self.flip=int(r.integers(n//3,n//2+1))
        self.lure=int(r.integers(4,13))
        fav=np.full(n,first,dtype=int)
        if scene=='train':
            i=0
            while i<n:
                length=int(r.integers(44,158))
                fav[i:i+length]=int(r.integers(2))
                j=i+int(r.integers(15,38))
                if r.random()<.6:
                    fav[j:j+int(r.integers(3,13))]^=1
                i+=length
        elif scene=='persistent':
            fav[self.flip:]^=1
        elif scene=='transient':
            fav[self.flip:self.flip+self.lure]^=1
        elif scene not in ('stable','coin'):
            raise ValueError(scene)
        p=np.where(fav[:,None]==np.arange(2),.84,.16)
        if scene=='coin':p[:]=.5
        self._tap=r.random((n,2))<p
        self._fav=fav
    def apply(self,t,action,water):
        assert 0<=water<=8
        return min(9,water+2*int(self._tap[t,action]))

class Trace:
    def __init__(self):
        self.a=self.p=.5
        self.fast=self.slow=.25
        self.stale=0.
        self.last=[]
        self.age=0
    def see(self,y,error):
        q=math.exp(-.6)
        self.a,self.p=q*self.a+(1-q)*y, q*self.p+.6*q*self.a+(1-1.6*q)*y
        self.fast=.75*self.fast+.25*error
        self.slow=.965*self.slow+.035*error
        progress=max(0.,min(1.,4*(self.slow-self.fast)))
        self.stale=min(80.,(self.stale+1)*(1-progress))
        self.last=(self.last+[y])[-8:]
        self.age=0
    def bored(self):
        z=.6*self.stale
        return 1-(1+z)*math.exp(-z)

class Baby:
    def __init__(self,seed,arm):
        assert arm in ARMS
        self.arm=arm
        self.model=Plastic(DIM,seed,adaptive=arm!='fixed') if arm in LEARN else None
        self.seed=seed
        self.reset()
    def reset(self):
        self.memory=[Trace(),Trace()]
        self.water=5
    def state(self):
        return dict(version=VERSION,core=CORE_SHA,seed=self.seed,arm=self.arm,
            model=self.model.state() if self.model else None,
            water=self.water,memory=[dict(vars(m),last=m.last[:]) for m in self.memory])
    @classmethod
    def restore(cls,d):
        assert d['version']==VERSION and d['core']==CORE_SHA
        b=cls(d['seed'],d['arm'])
        if b.model:b.model=Plastic.restore(d['model'])
        b.water=d['water']
        for m,s in zip(b.memory,d['memory']):
            vars(m).update(s)
        return b
    def features(self,a,water,features):
        m=self.memory[a]
        core=features[a] if self.arm!='no_core' else [0.]*4
        traces=[2*m.a-1,2*m.p-1] if self.arm!='no_titan' else [0.,0.]
        return [*core,2*a-1,water/4-1,*traces,
                *[2*m.last[-i]-1 if len(m.last)>=i else 0. for i in (1,2,3)],
                math.tanh(m.age/8)]
    def predict(self,a,x):
        m=self.memory[a]
        if self.model:return self.model.predict(x)
        if self.arm=='direct_titan':return m.p
        if self.arm=='recent8':return (sum(m.last)+1)/(len(m.last)+2)
        if self.arm=='core':return .5+.45*x[0]
        return .5
    def choose(self,views,lottery):
        water=max(self.water-1,0)
        x=[self.features(a,water,views[water]) for a in (0,1)]
        pred=[self.predict(a,x[a]) for a in (0,1)]
        # Same policy and random numbers. Realized exploration may differ.
        # Only the predicted outcome score changes across arms.
        spare=water/8
        search=.04+.18*spare*sum(m.bored() for m in self.memory)/2
        explore,choice=lottery
        if explore<search or pred[0]==pred[1]:a=int(choice<.5)
        else:a=int(pred[1]>pred[0])
        return a,pred[a],x[a],water
    def observe(self,d,after,learn):
        a,p,x,w=d
        y=int(after>w)
        loss=(p-y)**2
        if learn and self.model:
            pre=self.model.update(x,y)
            if abs(pre-p)>=1e-12: raise RuntimeError('prequential mismatch')
        self.memory[1-a].age+=1
        self.memory[a].see(y,loss)
        self.water=after
        return y,loss

def rollout(b,views,seed,scene,n,learn=False,snap=None):
    world=Tape(seed,scene,n)
    lottery=np.random.default_rng(seed+300000).random((n,2)).tolist()
    rows=[]
    changes=[]
    for t in range(n):
        if t==snap:
            b=Baby.restore(json.loads(dumps(b.state())))
        d=b.choose(views,lottery[t])
        act,prob,_,before=d
        after=world.apply(t,act,before)
        y,loss=b.observe(d,after,learn)
        rows.append((act,prob,y,loss,after,int(after==0)))
        if learn and b.model and b.model.last_edit and b.model.last_edit[0]==b.model.n:
            changes.append([*b.model.last_edit,len(b.model.v)])
    a=np.asarray(rows)
    result=dict(water_rise=float(a[:,2].mean()),dry=float(a[:,5].mean()),
                brier=float(a[:,3].mean()),mean_water=float(a[:,4].mean()),
                first16=float(a[world.flip:world.flip+16,2].mean()),
                first64=float(a[world.flip:world.flip+64,2].mean()),
                left=float((a[:,0]==0).mean()),n=n)
    if scene!='coin':
        result['better_choice']=float(np.mean(a[:,0]==world._fav))
    return b,result,a,changes

def test(b,views,seed):
    scores={}
    copies={}
    for scene in TEST:
        clone=Baby.restore(b.state())
        clone.reset()
        start=dumps(clone.model.state()) if clone.model else None
        clone,rec,log,_=rollout(clone,views,seed,scene,512)
        if clone.model:assert start==dumps(clone.model.state())
        scores[scene]=rec
        copies[scene]=log
    world=Tape(seed,'transient',512)
    stop=world.flip+world.lure
    assert np.array_equal(copies['persistent'][:stop],copies['transient'][:stop])
    assert np.array_equal(copies['stable'][:world.flip],copies['transient'][:world.flip])
    return scores

def trial(seed,views):
    row={}
    archive={}
    for arm in ARMS:
        b=Baby(seed,arm)
        t=time.perf_counter()
        b,r,log,changes=rollout(b,views,seed+10000,'train',4096,True)
        elapsed=time.perf_counter()-t
        if arm=='dynamic':
            repeated,_,other,_=rollout(Baby(seed,arm),views,seed+10000,'train',4096,True,snap=1554)
            assert np.array_equal(log,other) and dumps(repeated.state())==dumps(b.state())
        record=dict(train=r,elapsed=elapsed,topology=b.model.stats() if b.model else None,
                    changes=changes,test=test(b,views,seed+20000))
        row[arm]=record
        if arm in LEARN:archive[arm]=b.state()
    return row,archive

def summary(rows):
    means={}
    score={}
    for arm in ARMS:
        records=[r[arm] for r in rows]
        means[arm]={}
        for scene in TEST:
            means[arm][scene]={k:statistics.mean(t['test'][scene][k] for t in records)
                               for k in ('water_rise','dry','brier','mean_water','first16','first64')}
        score[arm]=np.array([statistics.mean(r['test'][c]['water_rise'] for c in TEST[:3])
                             for r in records])
        means[arm]['primary']=float(score[arm].mean())
        means[arm]['train_seconds']=sum(t['elapsed'] for t in records)
        if arm in LEARN:
            means[arm]['topology']={k:sum(t['topology'][k] for t in records)
                               for k in ('grown','merged','pruned','units','params','proposed')}
    delta={}
    for arm in ARMS[1:]:
        d=score['dynamic']-score[arm]
        delta[arm]=dict(pp=100*float(d.mean()),wins=int((d>0).sum()),
                        paired_pp=(100*d).tolist())
    accept=bool(all(delta[k]['pp']>=2 and delta[k]['wins']>=7
                         for k in ('fixed','recent8','direct_titan'))
                and abs(means['dynamic']['coin']['water_rise']-.5)<=.04)
    return dict(means=means,delta=delta,superiority=accept)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O for audited trials')
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'T00'
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'results.json').exists():raise FileExistsError('Use a new directory.')
    views=compute_views()
    rows=[]
    for seed in SEEDS:
        row,archive=trial(seed,views)
        save_state(dest/f'seed{seed}.json.gz',archive)
        rows.append(row)
        print(seed,row['dynamic']['topology'],flush=True)
    s=summary(rows)
    report=dict(version=VERSION,core=CORE_SHA,numpy=np.__version__,seeds=SEEDS,
                summaries=s,results=rows,views=views)
    (dest/'results.json').write_text(dumps(report))
    for arm,z in s['means'].items():print(arm, z['primary'], z['coin']['water_rise'],z.get('topology'))
    print('Pilot superiority',s['superiority'])
