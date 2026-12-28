"""T37 removal + QHM-inspired selected-outcome retrieval + trainable reuse.
All transitions see past data only. Hidden labels and cuts live in evaluation().
"""
import math,time,json,hashlib
from copy import deepcopy
from statistics import mean
import numpy as np
import t40 as t, t37 as h
from t28 import pairs, dumps
original=h.dormancy
def restore_only(s, z,u,cb,y,ps,q,q0,qc,qjoint,prew,used):
    # Reuse T37 group ablation & confidence bound unmodified. Disarm only
    # its original wake path. No archived signal participates in scoring.
    old=s['archive'];s['archive']=[]
    dt=original(s,z,u,cb,y,ps,q,q0,qc,qjoint,prew,used)
    slept=s['archive'];s['archive']=old+slept
    if s['variant']=='erase':
        s['archive']=[];return dt
    candidates=[]
    for a in old:
        j,w=a['id'],a['w']
        val=u[j]*(1 if w>0 else -1)
        p=h.x.sigmoid(z+u[j]*w)
        # QHM signed binary agreement, 32 outcomes. Compare with current
        # baseline residual AND retrospective rate. Fixed 16-step stride.
        win=a.setdefault('win',[])
        win.append([val*(2*y-1),2*val*(y-q),y,(p-y)**2,(q-y)**2])
        if len(win)>32:del win[0]
        s['reads']+=1
        if len(win)<32 or (s['tick']-a['sleep_tick'])%16:continue
        sign,res,ones,loss,ref=map(sum,zip(*win))
        gain=min(ones*(32-ones)/32,ref)-loss
        if sign>=16 and res>=10 and gain>=.64:
            candidates.append((gain,j,w,a['route'],a))
    if candidates:
        gain,j,w,route,a=max(candidates,key=lambda b:b[:2])
        assert not any(v[0]==j for v in s['old_bank']+s['bank'])
        assert [a['sleep_tick'],j,w,route] in [r[:4] for r in s['sleeps']]
        s['bank'].append([j,w]);s['routes'].append(route);s['archive'].remove(a)
        s['wakes'].append([s['tick'],j,w,route,a['sleep_tick'],gain])
        s['mix_w']=[.2,.8];h.cancel_topology(s)
        if s['variant'] in ('fusion','flat'):
            # Preserve archive coefficients. Train a separate descendant.
            s['child']={'id':j,'parent':w,'a':max(-1.5,min(1.5,w)),
                        'b':[0.]*5,'n':0,'born':s['tick']}
    s['max_archive']=max(s['max_archive'],len(s['archive']))
    return dt
def forward(ch,x,p,flat):
    # First group consumes the restored pair. The second directly reads it
    # and can form new products with any of four observed signs.
    u=h.prod(x)[ch['id']]
    a=u if flat else math.tanh(ch['a']*u)
    v=[1.,*x[2:6]]
    r=sum(b*f for b,f in zip(ch['b'],v))
    z=h.t33.logistic(p)+a*r
    return h.x.sigmoid(z),(u,a,r,v)
def learn(s,cache,y):
    ch=s['child']
    if ch is None:return
    p,(u,a,r,v)=cache;err=y-p;lr=.045
    da=err*r*u*(1-a*a)
    if s['variant']!='flat':
        ch['a']=max(-3.,min(3.,ch['a']+lr*da))
    for k in range(5):
        ch['b'][k]=max(-2.,min(2.,.999*ch['b'][k]+lr*err*a*v[k]))
    ch['n']+=1;s['updates']+=1;s['hidden_motion']+=abs(lr*da)
def bind(ag):
    score=ag.score;stored=[None,None]
    def wrapped(j,w,c):
        p,f,z=score(j,w,c)
        if hasattr(ag,'ctx25') and ag.s37['child'] is not None:
            ch=ag.s37['child']
            v=[0.,0.,2*c[0]-1,*ag.ctx25[j]]
            stored[j]=forward(ch,v,p,ag.s37['variant']=='flat')
            p=stored[j][0]
        return p,f,z
    ag.score=wrapped
    return stored
def run(i,tape,arm,mirror=False,cut=False,flips=None):
    st=h.init(i,'noprune' if arm=='keep' else 'grow')
    ag=h.Agent.restore(deepcopy(st));ag.reset();s=ag.s37
    h.reset_weights(s)
    s.update(variant=arm,child=None,reads=0,updates=0,hidden_motion=0.)
    h.dormancy=original if arm in ('t37','keep') else restore_only
    stored=bind(ag);trace=[];dormant=[];fired=[];peak=0
    start=time.process_time()
    try:
        for k,(C,V,Y,R) in enumerate(zip(*tape)):
            if k and not k%32:ag.reset()
            if cut and k in (117,611,3555,5101,5377,6893):
                del ag.score
                ag=h.Agent.restore(json.loads(dumps(ag.state())));s=ag.s37
                stored=bind(ag)
            if mirror:C,V,Y,R=C[::-1],V[::-1],Y[::-1],(R[0],1-R[1])
            stored[0]=stored[1]=None
            dec,x,e=ag.choose28(C,V,R);j=dec[0]
            if flips is not None:
                Y=list(Y);Y[1-int(flips[k])]^=1
            y=Y[j]
            if s['child'] is not None:
                assert stored[j] is not None
                learn(s,stored[j],y)
            z=ag.observe(dec,y,False)
            ag.update37(x,y)
            ch=s['child']
            if ch is not None and [ch['id'],ch['parent']] not in s['bank']:
                s['child']=None
            if arm not in ('t37','keep'):
                assert h.revive(s) is None
                assert all(a['id'] not in [j for j,w in s['bank']] for a in s['archive'])
            # Diagnostics only, never made available as features
            rv=h.revive(s)
            dormant.append(tuple((a['id'],a['w'],a['route'],a['sleep_tick']) for a in s['archive'] if a is not rv))
            fired.append(tuple((j,w) for j,w in s['bank']))
            trace.append((j^int(mirror),z[2],z[3],e))
            peak=max(peak,len(s['archive']))
    finally:
        h.dormancy=original
    cpu=time.process_time()-start
    del ag.score
    obj=ag.state()
    assert ag.s28==st['s28'] and ag.model25==st['model25'] and obj['base']['baby']['model']==st['base']['baby']['model']
    a=np.asarray(trace)
    assert (a[:,3].reshape(-1,16).sum(axis=1)==1).all()
    # Serialized full-state plus logs. This is not RAM or peak memory.
    result=dict(water=float(a[:,1].mean()),brier=float(a[:,2].mean()),cpu=cpu,
                bytes=len(dumps(obj).encode()),births=[[*e[:3],e[5]] for e in s['births']],
                sleeps=[e[:4] for e in s['sleeps']],wakes=[e[:4] for e in s['wakes']],
                peak_archive=peak,reads=s['reads'],updates=s['updates'],motion=s['hidden_motion'])
    return result,a,dormant,fired,obj
def world(i,seed,kind,n):
    if kind not in ('reverse','never','transfer'):
        return h.env(i,seed,n,kind)[0]
    # Only simulator knows the rule. Strictly paired prefix, fresh final segment.
    C,V,Y,R=h.env(i,seed,n,'returnworld')[0]
    rng=np.random.default_rng(np.random.SeedSequence([seed,18244]))
    j,k=pairs[h.targetpair(i)]
    cc=np.asarray(C)[5120:,:,0];u=np.asarray(V)[5120:]
    pair=u[:,:,j-3]*u[:,:,k-3]
    raw={'never':0,'reverse':-pair,'transfer':np.prod(u,axis=2)}[kind]
    prob=.5+.18*(2*cc-1)+.24*raw
    Y[5120:]=(rng.random(prob.shape)<prob).astype(int).tolist()
    return C,V,Y,R
def check(i):
    seed=95150001+i;n=8192 if i==0 else 1024
    task='returnworld' if i==0 else 'mix'
    tape=world(i,seed,task,n)
    z,A,d,b,obj=run(i,tape,'fusion')
    for params in [dict(mirror=True),dict(cut=True),dict(flips=A[:,0])]:
        _,B,D,F,w=run(i,tape,'fusion',**params)
        assert np.array_equal(A,B) and d==D and b==F
        if not params.get('mirror'): assert obj==w
    # Same original T37 closed loop and trace.
    _,L,_=h.rollout(h.init(i,'grow'),i,seed,n,task)
    _,X,_,_,_=run(i,tape,'t37')
    assert np.array_equal(X,L[:,[0,2,3,4]])
    return dict(i=i,seed=seed,n=n,task=task,reference=True,cut=True,unseen=True,mirror=True,hybrid=z)
def evaluate(job):
    step,g,i,idx,task,arms=job
    seed=(95100001+step*10000 if g=='dev' else 96100001 if g=='A' else 97100001)+100*idx+i
    ret=task in ('returnworld','reverse','never','transfer')
    n=8192 if ret else 2048 if task in ('mix','weakadditive') else 1024
    tape=world(i,seed,task,n);v={}
    # Rotate arms deterministically. All methods see the same tapes.
    off=(i+idx)%len(arms)
    for arm in arms[off:]+arms[:off]:
        if arm in ('fixed','base'):
            assert task not in ('reverse','never','transfer')
            st=t.direct_modes(i)[1] if arm=='base' else h.init(i,'fixedsignedctx')
            st,X,m=h.rollout(st,i,seed,n,task)
            z={k:m[k] for k in ('water','brier','cpu')}
            z['bytes']=len(dumps(st).encode());av=X[:,2]
        else:
            z,X,d,b,_=run(i,tape,arm)
            av=X[:,1]
            if ret:
                j=h.targetpair(i)
                born=[r for r in z['births'] if r[0]<=3072 and r[1]==j and r[2]>0]
                slept=[r for r in z['sleeps'] if 3072<r[0]<=5120 and r[1]==j and r[2]>0]
                valid=[];direct=[]
                for bd in born:
                    for sl in slept:
                        if bd[1:]!=sl[1:]:continue
                        mark=(*sl[1:],sl[0])
                        if mark not in d[5119]:continue
                        for w in z['wakes']:
                            if w[0]<=5120 or w[1:]!=sl[1:]:continue
                            if all(mark in v0 for v0 in d[sl[0]-1:5120]) and all(tuple(w[1:3]) in v0 for v0 in b[w[0]-1:]):
                                direct.append(w[0]-5120)
                            if all(mark in v0 for v0 in d[sl[0]-1:w[0]-1]) and all(tuple(w[1:3]) in v0 for v0 in b[w[0]-1:]):
                                valid.append(w[0]-5120)
                z.update(born=bool(born),asleep=bool(any(m[0]==j and m[1]>0 for m in d[5119])),
                         matched=bool(direct),direct_delay=min(direct,default=None),full=bool(valid),latency=min(valid,default=None),
                         premature=sum(3072<r[0]<=5120 and r[1]==j and r[2]>0 for r in z['wakes']),
                         after=sum(r[0]>5120 and r[1]==j and r[2]>0 for r in z['wakes']))
        if ret:
            z.update({f'first{l}':float(av[5120:5120+l].mean()) for l in (32,64,128)})
            z['late']=float(av[5120:].mean())
        v[arm]=z
    return dict(group=g,i=i,seed=seed,n=n,task=task,v=v)
def execute(work,write):
    write(5,work(check,range(8)))
    def stage(k,sets,groups=('dev',)):
        jobs=[(k,g,i,j,task,arms) for g in groups for j,(task,arms) in enumerate(sets) for i in range(8)]
        write(k,work(evaluate,jobs))
    stage(6,[('returnworld',['t37','fusion'])])
    stage(7,[('returnworld',['fusion','erase','keep','fast','flat'])])
    stage(8,[('reverse',['fusion','erase']),('never',['fusion','erase']),('transfer',['fusion','fast','flat'])])
    stage(9,[(k,['fusion','base','fixed']) for k in ['mix','prior','stable','biased','null','lowbias','weakadditive']])
    stage(10,[('mix',['base','fusion','fixed','t37']),('prior',['base','fusion','fixed']),
              ('stable',['base','fusion']),('returnworld',['fusion','t37','erase','keep','fast','flat']),
              ('weakadditive',['base','fusion','fixed'])],['A','B'])
