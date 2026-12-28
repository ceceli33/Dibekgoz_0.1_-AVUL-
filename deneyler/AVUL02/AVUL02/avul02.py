"""AVUL 0.2. Persistent, single-observation learner. CPU; no external services."""
import os,sys,json,gzip,math,time,tempfile,subprocess,hashlib,ctypes as ct,types
from pathlib import Path
from copy import deepcopy
from math import tanh,exp
if not __debug__:raise RuntimeError('Assertions are required')
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
os.environ['T70']=str(ROOT/'core')
sys.path[:0]=[str(ROOT/'t80'),str(ROOT/'core'/'AVUL_QHM_10_Asama'/'sinir')]
import adapter80 as prev, denetle, t39
from adapter80 import H,h,g,np,sha
from hiz90 import fast90 as l
from chain80 import make
from guven import dumps
with tempfile.TemporaryDirectory() as temp:
    so=Path(temp)/'q.so'
    subprocess.run(['gcc','-std=c11','-O2','-Wall','-Werror','-shared','-fPIC',str(ROOT/'qhm_live.c'),'-o',str(so),'-lm'],check=True)
    Q=ct.CDLL(str(so))
I,D,P=ct.c_int,ct.c_double,ct.c_void_p
for name,args,ret in [('bytes90',[],I),('start90',[P],I),('read90',[P,I,D],D),('learn90',[P,I,I],I),('stat90',[P,I],I)]:
    f=getattr(Q,name);f.argtypes=args;f.restype=ret
# Bind T70 sleep locally. Never replace the historical global or other agents' methods.
f=h.Agent.update37
update=types.FunctionType(f.__code__,{**f.__globals__,'dormancy':g.nap},f.__name__,f.__defaults__,f.__closure__)
def sig(x):return 1/(1+exp(-max(-30.,min(30.,x))))
def logit(x):return math.log(max(1e-9,x)/max(1e-9,1-x))
def clamp(v,a,b):return max(a,min(b,v))
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def blob(raw,size):
    v=bytes.fromhex(raw);assert len(v)==size
    return ct.create_string_buffer(v,size)
def backup():
    H.t.lockcheck()
    files=sorted((ROOT/'yedek'/'T28').glob('accepted*.json.gz'))
    assert len(files)==8
    for p in files:assert sha(p)==sha(g.SRC/'avul'/'T28'/p.name)
    return [sha(p) for p in files]
def digest(o):return hashlib.sha256(dumps(o).encode()).hexdigest()
def save(path,state):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    data=gzip.compress(dumps(state).encode(),compresslevel=5,mtime=0)
    with path.open('xb') as f:f.write(data)
    assert load(path)==state
def load(path):
    o=json.loads(gzip.decompress(Path(path).read_bytes()));assert o['version']=='AVUL-0.2'
    return o
NAMES=['t70','net25','pair11','qhm100','compose','anchor','local','address']
PRIOR=[.48,.055,.07,.035,.055,.045,.06,.20]
# T80 exact reproduction, AVUL 0.2 before the added T83+ routes, and removals.
MODES=('legacy','legacy_max','base02','full','simple','deep','noaddress','noneural','fixed','nomotive','bare','static')
def fresh(i):
    st=h.init(i,'grow');a=h.Agent.restore(deepcopy(st));a.reset();s=a.s37;h.reset_weights(s)
    s.update(variant='trust',starts=0,veto=0,ledger={},focus=None,children={},reserve={},stored=0,child_reloads=0,alarms=0,votes=0,ticks_sleep=0,extra_calls=0)
    side=ct.create_string_buffer(g.L.nbytes());g.L.init(side,1)
    buf=ct.create_string_buffer(Q.bytes90());assert Q.start90(buf)
    state=dict(net=denetle.Net(774401+i).p.tolist(),pair=[0.]*11,loss=[.25]*8,
      table=[[0.,0.,.5,0] for _ in range(16)],chain=[[float(w),0.,0.,0.,0.] for _,w in s['old_bank']],
      anchor=[.25]*len(s['old_bank']),cross=[.35,-.17],elig=[0.,0.,0.],
      learned=0,blocks=0,hold=.5,hidden=[.06,-.03,.09,.03,-.02,.04,-.07,.03,0.,.2])
    return dict(version='AVUL-0.2',mode='base02',i=i,agent=a.state(),side=side.raw.hex(),q100=buf.raw.hex(),extra=state)
class Reader(h.Agent):
    # Same raw T19 call and same T37 projection, once per candidate.
    def score(self,j,w,c):
        if not hasattr(self,'ctx25'):return super().score(j,w,c)
        s=self.s37
        s['raw_action_apps']+=len(s['bank'])+int(h.revive(s) is not None or h.can_mix(s))
        s['old_action_apps']+=len(s['old_bank'])
        q,f,z=h.t.prev19.Agent.score(self,j,w,c)
        v=h.a.vfeat(q,c,self.ctx25[j]);out=h.previsible(s,v,True)
        self.reading[j]=(v,out[6],out[7],out[5])
        return out[0],f,z
class Model:
    def __init__(self,state,mode=None):
        if mode is None:mode=state['mode']
        assert state['version']=='AVUL-0.2' and mode in MODES
        self.i=state['i'];self.mode=mode
        self.ag=Reader.restore(deepcopy(state['agent']));self.s=s=self.ag.s37
        self.buf=blob(state['side'],g.L.nbytes());self.q=blob(state['q100'],Q.bytes90())
        self.v=v=deepcopy(state['extra']);self.net=denetle.Net(0);self.net.p=np.array(v['net'])
        self.pair=denetle.Pair();self.pair.p=np.array(v['pair'])
        self.cache=[None,None];self.pending=None
        self.log=dict(directions=[0]*8,share=[0.]*8,trials=0,trial_changes=0,child_updates=0,
           child_motion=0.,qhm110=0,actions=0,flips=0,chose_other=0,pressure=0.)
        self.before=(len(s['births']),len(s['sleeps']),len(s['wakes']),s['child_reloads'])
        self.initial_net=self.net.p.copy()
        g.bind(self.ag,self.buf,self.cache)
        assert type(self.ag)==Reader
    def state(self):
        assert self.pending is None
        sc=self.ag.score;del self.ag.score
        try:obj=self.ag.state()
        finally:self.ag.score=sc
        v=deepcopy(self.v);v['net']=self.net.p.tolist();v['pair']=self.pair.p.tolist()
        return dict(version='AVUL-0.2',mode=self.mode,i=self.i,agent=obj,side=self.buf.raw.hex(),q100=self.q.raw.hex(),extra=v)
    def group(self,j,c,ctx):
        addr,before,rec,_,base,normal,trial,t70=self.cache[j]
        signs=(2*c[0]-1,*ctx);word=addr|((base>.5)<<4)
        net,record=self.net.project(signs,base)
        pair,pc=self.pair.project(signs,base)
        q100=Q.read90(self.q,word,base)
        v=self.v;s=self.s
        # Transfer: an old pair's actual tanh output drives a new unit with each free cue.
        features=[];score=0.;anchor=[]
        for (idx,w),params in zip(s['old_bank'],v['chain']):
            a,b=H.pairs[idx];u=signs[a-2]*signs[b-2]
            out=tanh(params[0]*u);features.append((u,out,a-2,b-2))
            score+=out*sum(params[k+1]*signs[k] for k in range(4) if k not in (a-2,b-2))
            anchor.append(self.ag.reading[j][1][len(anchor)])
        compose=sig(logit(base)+score)
        anchor_p=anchor[min(range(len(anchor)),key=v['anchor'].__getitem__)]
        # Two possible bases for a local relation, reusing T39's group reader.
        local=base
        if s['bank']:
            idx,w=s['bank'][0]
            delta=w*self.ag.reading[j][3][idx]
            local=t39.read_group(logit(base),logit(self.ag.reading[j][2]),delta,'C')
        win,n,fast,visits=v['table'][addr]
        address=.7*((win+2*base)/(n+2))+.3*(fast if visits else base)
        scores=[float(t70),float(net),float(pair),q100,compose,anchor_p,local,address]
        return scores,(signs,word,record,pc,features,anchor,addr)
    def weights(self):
        m=self.mode;v=self.v
        w=[p*exp(-clamp(24*(e-.2),-6,6)) for e,p in zip(v['loss'],PRIOR)]
        if m=='fixed':w=PRIOR[:]
        if m in ('base02','noaddress'):w[7]=0.
        if m=='noneural':w[1]=w[4]=0.
        if m=='simple':w=[float(i==min(range(8),key=v['loss'].__getitem__)) for i in range(8)]
        d=sum(w);return [x/d for x in w]
    def choose(self,C,V,R):
        assert self.pending is None
        a=self.ag;s=self.s;m=self.mode;v=self.v;tick=s['tick']
        if tick and tick%32==0:a.reset()
        w=max(0,a.b.water-1)
        a.ctx25=V;a.reading=[None,None]
        try:
            z=[a.score(j,w,C[j]) for j in (0,1)]
            old=[float(row[0]) for row in z]
            tie=int(R[1]<.5)
            def best(p):return tie if p[0]==p[1] else int(p[1]>p[0])
            raw=best(old)
            payload=None
            if m in ('legacy','legacy_max'):pred=old
            else:
                results=[self.group(j,C[j],V[j]) for j in (0,1)]
                experts=[x[0] for x in results]
                mix=self.weights();pred=[dot(t,mix) for t in experts]
                for t,r in enumerate(mix):
                    self.log['share'][t]+=r
                    self.log['directions'][t]+=int(best([x[t] for x in experts])!=raw)
                if m=='bare':pred=[float(self.cache[j][4]) for j in (0,1)]
                pred=[clamp(p,.000001,.999999) for p in pred]
                extra=[]
                for j in (0,1):
                    feat=[x-pred[j] for x in experts[j]]
                    h0=tanh(dot(v['hidden'][:8],feat)+v['hidden'][8])
                    alt=sig(logit(pred[j])+v['hidden'][9]*h0)
                    extra.append((feat,h0,alt))
                    if m=='deep':pred[j]=alt
                payload=(results,extra)
            k=best(pred);gap=abs(pred[0]-pred[1]);mem=a.b.memory[1-k]
            age=tanh(mem.age/8);s.setdefault('loop',l.init())
            loop=s['loop'];u=l.drive(loop,w,gap,a.b.memory[k].bored(),age)
            oldx=loop['x'];adj=m not in ('legacy','legacy_max','base02','static')
            if adj:
                u[2]+=(v['cross'][0]-.35)*(oldx[1]-.5)
                u[3]+=(v['cross'][1]+.17)*(oldx[1]-.5)
            prob,feat=l.choose(loop,u,gap,age,'full')
            if adj:
                # More agreement and more visits lower exploration. A surprise can reopen it.
                visits=0 if m=='noaddress' else v['table'][self.cache[1-k][0]][3]
                disagree=0. if m=='noaddress' else abs(experts[1-k][0]-experts[1-k][7])
                sat=min(1.,visits/24)*max(0.,1.-3*disagree)
                prob*=.12+.38*(1-sat)+.50*v['hold']
            if m in ('nomotive','legacy_max'):prob=0.
            e=int(R[0]<prob);j=k^e
            _,f,aux=z[j];dec=(j,pred[j],f,w,aux,C[j])
            x=a.reading[j][0]
        finally:del a.ctx25,a.reading
        self.log['actions']+=1;self.log['flips']+=e;self.log['chose_other']+=int(raw!=k);self.log['pressure']+=prob
        self.pending=(dec,x,e,feat,prob,payload,adj,oldx,tie)
        return j,float(pred[j]),e
    def feedback(self,y):
        assert self.pending is not None and y in (0,1)
        dec,x,e,feat,prob,payload,adj,oldx,tie=self.pending
        self.pending=None
        j=dec[0];y=int(y);a=self.ag;s=self.s;v=self.v;loop=s['loop']
        addr,before,rec,_,base,normal,trial,final=self.cache[j]
        if adj:
            # Credit to delayed reward is a bounded eligibility trace, not a causal oracle.
            reward=y-loop['reward'];c=v['cross'];elig=v['elig']
            for t,idx,nominal in [(0,2,.35),(1,3,-.17)]:
                local=(e-prob)*loop['b'][idx+1]*l.RATE[idx]*(oldx[1]-.5)
                elig[t]=.91*elig[t]+local
                c[t]=nominal+clamp(.999*(c[t]-nominal)+.18*reward*elig[t],-.07,.07)
            elig[2]=.90*elig[2]+(e-prob)
            loop['b'][0]=clamp(loop['b'][0]+.009*reward*elig[2],l.BASE[0]-1.5,l.BASE[0]+1.5)
            v['hold']=.91*v['hold']+.09*clamp(3*((y-dec[1])**2-.14),0.,1.)
        l.learn(loop,feat,prob,e,float(y),float(dec[1]),'full')
        if payload is not None:
            results,extras=payload
            scores,info=results[j];signs,word,nc,pc,features,aps,idx=info
            self.net.step(scores[1],nc,y,'neural');self.pair.step(scores[2],pc,y,'pair')
            v['blocks']+=Q.learn90(self.q,word,y)
            for k,(u,out,ia,ib) in enumerate(features):
                row=v['chain'][k];d=.036*(y-scores[4])
                t=sum(row[l0+1]*signs[l0] for l0 in range(4) if l0 not in (ia,ib))
                row[0]=clamp(row[0]+d*t*(1.-out*out)*u,-3.,3.)
                for z in range(4):
                    if z not in (ia,ib):row[z+1]=clamp(.9997*row[z+1]+d*out*signs[z],-2.,2.)
                v['anchor'][k]=.97*v['anchor'][k]+.03*(aps[k]-y)**2
            for k,val in enumerate(scores):v['loss'][k]+=.038*((val-y)**2-v['loss'][k])
            a0,n,f,visits=v['table'][idx]
            v['table'][idx]=[.96*a0+y,.96*n+1,.76*f+.24*y,visits+1]
            xx,hh,p=extras[j];row=v['hidden'];delta=.08*(y-p);d=delta*row[9]*(1-hh*hh)
            for i,a0 in enumerate(xx+[1.]):row[i]=clamp(row[i]+d*a0,-2.,2.)
            row[9]=clamp(row[9]+delta*hh,-2.,2.)
            v['learned']+=1
        if trial is not None:
            def best(k):
                left,right=self.cache[0][k],self.cache[1][k]
                return tie if left==right else int(right>left)
            changed=best(5)!=best(7)
            g.feedback(s,trial,y,changed);self.log['trials']+=1;self.log['trial_changes']+=int(changed)
        self.log['qhm110']+=int(self.cache[0][3] or self.cache[1][3])
        g.L.learn(self.buf,addr,y,before)
        if rec is not None:
            ch=s['children'][s['focus']];prior=ch['a'][:]
            g.train(ch,rec,y,before,False)
            self.log['child_updates']+=1
            self.log['child_motion']+=sum(abs(i-k) for i,k in zip(prior,ch['a']))
        z=a.observe(dec,y,False);update(a,x,y)
        for idx,w in s['bank']:
            key=g.key(idx,w)
            if key not in s['children']:s['children'][key]=g.new(idx,w);s['focus']=key
        if not s['focus'] and s['children']:s['focus']=next(iter(s['children']))
        assert len(s['children'])==len(s['bank']) and not any(a.get('proof') for a in s['archive'])
        return float(z[2]),float(z[3])
    def summary(self):
        d=deepcopy(self.log);v=self.v;s=self.s
        d.update(net_motion=float(np.abs(self.net.p-self.initial_net).sum()),ticks=s['tick'],
                 born=len(s['births'])-self.before[0],slept=len(s['sleeps'])-self.before[1],
                 woke=len(s['wakes'])-self.before[2],reloaded=s['child_reloads']-self.before[3],
                 cross=v['cross'][:],q100_total=[Q.stat90(self.q,k) for k in range(3)])
        return d

def roll(state,tape,mode='full',cut=(),mirror=False):
    learner=Model(state,mode);trace=[];start=time.process_time()
    for tick,(C,V,Y,R) in enumerate(zip(*tape,strict=True)):
        if tick in cut:
            old=learner; learner=Model(json.loads(dumps(old.state())),mode)
            learner.log=old.log;learner.before=old.before;learner.initial_net=old.initial_net
        if mirror:C,V,R=C[::-1],V[::-1],(R[0],1-R[1])
        j,p,e=learner.choose(C,V,R);j^=int(mirror)
        water,loss=learner.feedback(Y[j])
        trace.append((j,water,loss,e))
    cpu=time.process_time()-start
    A=np.asarray(trace);obj=learner.state();z=learner.summary()
    for k in ('model25','s28'):assert obj['agent'][k]==state['agent'][k]
    assert obj['agent']['base']['baby']['model']==state['agent']['base']['baby']['model']
    assert np.isfinite(A).all() and len(A)==z['actions']
    z.update(cpu=cpu,water=float(A[:,1].mean()),brier=float(A[:,2].mean()),bytes=len(dumps(obj).encode()))
    return z,A,obj
