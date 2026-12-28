"""Online T37 branch. No access to the world name, seed, phase or unobserved reward."""
import math, time, ctypes as ct, tempfile, subprocess, sys, json
from pathlib import Path
from copy import deepcopy
HERE=Path(__file__).resolve().parent
SRC=HERE/'AVUL_QHM_10_Asama'
sys.path[:0]=[str(SRC),str(SRC/'avul')]
import hybrid as H
from hybrid import h,np,dumps
Q=SRC/'QHM110'
# S04's constant reward control. Never change the original bridge.
code=(Q/'bridge.c').read_text()
for a,b in [('int pos,','int ones[5]; int pos,'),('s->loss[r]=0;', 's->ones[r]=0;s->loss[r]=0;'),('s->loss[r]+=','s->ones[r]+=y;s->loss[r]+='),('s->path=-1;int best=0;','int n1=0;for(int i=0;i<5;i++)n1+=s->ones[i];double flat=n1*(80-n1)/80.;if(loss>flat)loss=flat; s->path=-1;int best=0;')]:
    assert code.count(a)==1
    code=code.replace(a,b)
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'g.so'
    subprocess.run(['gcc','-I',str(Q),'-std=c11','-Wall','-Werror','-O2','-shared','-fPIC','-o',str(f),'-xc','-'],input=code+'\n'+(HERE/'gate.c').read_text(),text=True,check=True)
    L=ct.CDLL(str(f))
I,D,P=ct.c_int,ct.c_double,ct.c_void_p
for f,a,b in [(L.score,[P,I,D],D),(L.learn,[P,I,I,D],None),(L.init,[P,I],None),(L.majority,[I],I),(L.route,[P],I)]:
    f.argtypes=a;f.restype=b
assert L.test_neuron()==1024
def new(j,w):
    return dict(id=j,w=w,a=[.5*w,.25],b=[0.]*5,n=0)
def key(j,w):
    return str(j)+('+' if w>0 else '-')
def correct(ch,u,v,p,linear):
    # The second input changes continuously with the upstream confidence.
    x=2*p-1
    a=u if linear else math.tanh(ch['a'][0]*u+ch['a'][1]*x)
    r=sum(b*k for b,k in zip(ch['b'],v))
    return h.x.sigmoid(h.t33.logistic(p)+a*r),(a,u,x,r,v)
def train(ch,rec,y,p,linear):
    a,u,x,r,v=rec
    e=.022*(y-p)
    if not linear:
        for k,t in enumerate((u,x)):
            ch['a'][k]=max(-3.,min(3.,ch['a'][k]+e*r*(1-a*a)*t))
    for k,t in enumerate(v):
        ch['b'][k]=max(-1.,min(1.,.999*ch['b'][k]+e*a*t))
    ch['n']+=1

def bind(ag,buf,cache):
    orig=ag.score;s=ag.s37
    def score(j,w,c):
        p,f,z=orig(j,w,c)
        if not hasattr(ag,'ctx25'):return p,f,z
        v=ag.ctx25[j]
        x=int(c[0])|((v[0]>0)<<1)|((v[1]>0)<<2)|((v[2]>0)<<3)
        base=p
        k=s['focus'];rec=None
        if k and s['variant']!='off':
            ch=s['children'][k]
            factors=[1.,2*c[0]-1,*v]
            u=h.prod([0.,0.,*factors[1:]])[ch['id']]
            p,rec=correct(ch,u,factors,p,s['variant']=='linear')
        before=p
        if s['variant']!='noside':p=L.score(buf,x,p)
        cache[j]=(x,before,rec,p!=before,base)
        return p,f,z
    ag.score=score

def vote(s,block,sign):
    mask=0
    for i,x in enumerate(block):
        if sign*x>0:mask|=1<<i
    s['votes']+=1
    return bool(L.majority(mask)) or s['variant']=='sum'

def nap(s,z,u,cb,y,ps,q,q0,qc,qjoint,prew,used):
    # T37 controls sleep. Hidden archives are never given a vote in T37 scoring.
    old=s['archive'];s['archive']=[]
    dt=H.original(s,z,u,cb,y,ps,q,q0,qc,qjoint,prew,used)
    slept=s['archive'];s['archive']=old+slept
    t=s['tick']
    for a in slept:
        j,w=a['id'],a['w'];k=key(j,w)
        child=s['children'].pop(k,None)
        assert child is not None
        if s['focus']==k:s['focus']=None
        prev=s['reserve'].pop(str(j),None)
        a.update(main=child,other=prev,blocks=[],trial=None,cnt=0,sig=0.)
        s['stored']+=int(child['n']>0)
    # Each dormant feature receives only a signed residual from the selected outcome.
    # No evaluation of its previous neural path until a non-overlapping block confirms.
    for a in old:
        j=a['id'];d=2*u[j]*(y-q)
        a['sig']+=d;a['cnt']+=1;s['ticks_sleep']+=1
        if s['variant']=='dense':
            # Control. Evaluate the dormant neuron but do not let it affect decisions.
            h.x.sigmoid(z+u[j]*a['w']);s['extra_calls']+=1
        if a['cnt']!=8:continue
        a['blocks']=(a['blocks']+[a['sig']])[-(5 if a['trial'] is None else 8):];a['sig']=0.;a['cnt']=0
        if a['trial'] is None:
            if len(a['blocks'])<5:continue
            total=sum(a['blocks']);sg=1 if total>0 else -1
            if abs(total)>=13.6 and vote(s,a['blocks'],sg):
                a['trial']=[t,sg,total];a['blocks']=[];s['alarms']+=1
            continue
        when,sg,total=a['trial']
        n=3 if s['variant']=='joint' else 8
        if len(a['blocks'])<n:continue
        assert t-when>=8*n and len(a['blocks'])==n
        chk=sg*sum(a['blocks'])
        a['trial']=None;a['blocks']=[]
        if chk<(6 if n==3 else 18):continue
        if sg*a['w']<0 and s['variant']=='one':continue
        same=sg*a['w']>0
        stored=a['main'] if same else a['other']
        if not same:s['reserve'][str(j)]=a['main']
        elif a['other'] is not None:s['reserve'][str(j)]=a['other']
        if stored is None:
            # New opposite sign is estimated from the alarm history; it is not a recall.
            w=sg*max(.5,min(2.,2.4*abs(total)/40))
        else:w=stored['w']
        k=key(j,w)
        ch=deepcopy(stored) if stored and s['variant']!='reset' else new(j,w)
        if stored and s['variant']!='reset':
            assert ch==stored and ch['id']==j and sg*w>0
            s['child_reloads']+=int(ch['n']>0)
        assert j not in [r[0] for r in s['bank']+s['old_bank']]
        s['bank'].append([j,w]);s['routes'].append(a['route']);s['archive'].remove(a)
        s['children'][k]=ch;s['focus']=k
        s['wakes'].append([t,j,w,a['route'],a['sleep_tick'],when,stored is not None,ch['n']])
        s['mix_w']=[.2,.8];h.cancel_topology(s)
        break
    return dt

def run(i,tape,arm='joint',cut=False,mirror=False):
    assert arm in ('strict','joint','dense','reset','off','linear','one','noside','sum')
    st=h.init(i,'grow');ag=h.Agent.restore(deepcopy(st));ag.reset();s=ag.s37;h.reset_weights(s)
    s.update(variant=arm,focus=None,children={},reserve={},stored=0,child_reloads=0,alarms=0,votes=0,ticks_sleep=0,extra_calls=0)
    buf=ct.create_string_buffer(L.nbytes());L.init(buf,int(arm!='sum'))
    cache=[None,None];bind(ag,buf,cache)
    trace=[];updates=sidehits=used=0;motions=0.;peak=0
    saved=h.dormancy;h.dormancy=nap
    start=time.process_time()
    try:
        for k,(C,V,Y,R) in enumerate(zip(*tape)):
            if k and k%32==0:ag.reset()
            if cut and k in (117,611,3511,4913,5127,5191,6807,10251):
                del ag.score
                snapshot=json.loads(dumps([ag.state(),buf.raw.hex()]))
                ag=h.Agent.restore(snapshot[0]);s=ag.s37
                buf=ct.create_string_buffer(bytes.fromhex(snapshot[1]),L.nbytes())
                bind(ag,buf,cache)
            if mirror:C,V,Y,R=C[::-1],V[::-1],Y[::-1],(R[0],1-R[1])
            cache[0]=cache[1]=None
            dec,x,e=ag.choose28(C,V,R);j=dec[0]
            y=Y[j]
            val,before,rec,_,base=cache[j]
            sidehits+=int(cache[0][3] or cache[1][3])
            if arm!='noside':L.learn(buf,val,y,before)
            if rec is not None:
                ch=s['children'][s['focus']];prev=ch['a'][:]
                train(ch,rec,y,before,arm=='linear')
                motions+=sum(abs(x-y) for x,y in zip(prev,ch['a']))
                updates+=1;used+=int(abs(before-base)>1e-12)
            z=ag.observe(dec,y,False);ag.update37(x,y)
            for id_,w in s['bank']:
                name=key(id_,w)
                if name not in s['children']:
                    s['children'][name]=new(id_,w);s['focus']=name
            if not s['focus'] and s['children']:s['focus']=next(iter(s['children']))
            assert len(s['children'])==len(s['bank'])
            assert all(not a.get('proof') for a in s['archive'])
            peak=max(peak,len(s['children'])+len(s['reserve'])+sum(1+int(a['other'] is not None) for a in s['archive']))
            trace.append([j^int(mirror),z[2],z[3],e])
    finally:h.dormancy=saved
    cpu=time.process_time()-start
    del ag.score
    obj=ag.state();obj['side_hex']=buf.raw.hex()
    assert ag.s28==st['s28'] and ag.model25==st['model25'] and obj['base']['baby']['model']==st['base']['baby']['model']
    A=np.asarray(trace)
    assert (A[:,3].reshape(-1,16).sum(1)==1).all()
    stats=dict(water=float(A[:,1].mean()),brier=float(A[:,2].mean()),cpu=cpu,bytes=len(dumps(obj).encode()),
        sidebytes=L.nbytes(),sidehits=sidehits,updates=updates,used=used,motion=motions,peak=peak,
        births=[[*e[:3],e[5]] for e in s['births']],sleeps=[e[:4] for e in s['sleeps']],wakes=[e[:4] for e in s['wakes']],
        **{a:s[a] for a in ['stored','child_reloads','alarms','votes','ticks_sleep','extra_calls']})
    return stats,A,obj
