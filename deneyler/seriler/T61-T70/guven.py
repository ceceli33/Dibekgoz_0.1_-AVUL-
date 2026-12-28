"""T70 decision engine. The original locked T60 engine remains available separately."""
import time,math,ctypes as ct,json
from copy import deepcopy
from motor import H,h,np,dumps,L,new,key,correct,train,vote,SRC

def glimpse(a,sg):
    return a['main'] if a['w']*sg>0 else a['other']

def preview(s,c,v,p,base):
    # Both predictions are frozen BEFORE the outcome, including the ordinary side score.
    for a in s['archive']:
        if not a['left']:continue
        ch=glimpse(a,a['dir'])
        assert ch is not None
        factors=[1.,2*c[0]-1,*v]
        u=h.prod([0.,0.,*factors[1:]])[a['id']]
        r=h.x.sigmoid(h.t33.logistic(base)+ch['w']*u)
        if s['variant']!='plain':r=correct(ch,u,factors,r,False)[0]
        alpha=h.x.sigmoid(a['odds'])
        if s['variant']=='constant':alpha=.75
        if s['variant'] in ('mute','hold') or alpha<.40:alpha=0.
        return p+alpha*(r-p),(a,p,r,alpha)
    return p,None

def feedback(s,trial,y,greedy_change):
    if trial is None:return
    a,p,r,alpha=trial
    delta=(p-y)**2-(r-y)**2
    tick=s['tick']+1
    assert tick>a['start'] and tick<=a['start']+48
    # The difference in observed losses updates log odds for the NEXT decision.
    # Keep a bounded trace across previews for each sign of this connection.
    sign=str(a['dir'])
    a['reliability'][sign]=max(-3.,min(3.,.97*a['reliability'].get(sign,0.)+2.5*delta))
    a['odds']=max(-4.,min(4.,.96*a['odds']+3.5*delta))
    a['left']-=1
    if not a['left']:a['wait']=tick+16
    return [tick,int(alpha>0),int(greedy_change),delta,alpha]

def trigger(s,a):
    # Only stored directions may offer a temporary prediction.
    if a['left'] or s['tick']<a['wait'] or a['trial'] is not None:return
    if len(a['blocks'])<2 or any(b['left'] for b in s['archive']):return
    x,y=a['blocks'][-2:]
    if x*y<=0 or abs(x+y)<8.:return
    sg=1 if x+y>0 else -1
    if glimpse(a,sg) is None:return
    prior=a['reliability'].get(str(sg),0.)
    if s['variant']=='forget':prior=0.
    a.update(start=s['tick'],left=48,dir=sg,odds=math.log(3)+.5*prior)
    s['starts']+=1

def bind(ag,buf,cache):
    orig=ag.score;s=ag.s37
    def score(j,w,c):
        p,f,z=orig(j,w,c)
        if not hasattr(ag,'ctx25'):return p,f,z
        v=ag.ctx25[j]
        x=int(c[0])|((v[0]>0)<<1)|((v[1]>0)<<2)|((v[2]>0)<<3)
        base=p
        k=s['focus'];rec=None
        if k:
            ch=s['children'][k]
            factors=[1.,2*c[0]-1,*v]
            u=h.prod([0.,0.,*factors[1:]])[ch['id']]
            p,rec=correct(ch,u,factors,p,False)
        before=p
        p=L.score(buf,x,p)
        normal=p
        if s['archive']:p,trial=preview(s,c,v,p,base)
        else:trial=None
        cache[j]=(x,before,rec,normal!=before,base,normal,trial,p)
        return p,f,z
    ag.score=score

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
        a.update(main=child,other=prev,blocks=[],trial=None,cnt=0,sig=0.,
                 wait=t+16,left=0,reliability=s['ledger'].pop(str(j),{}))
        s['stored']+=int(child['n']>0)
    # Each dormant feature receives only a signed residual from the selected outcome.
    # Temporary predictions are permitted before permanent reinstatement.
    for a in old:
        j=a['id'];d=2*u[j]*(y-q)
        a['sig']+=d;a['cnt']+=1;s['ticks_sleep']+=1
        if a['cnt']!=8:continue
        a['blocks']=(a['blocks']+[a['sig']])[-(5 if a['trial'] is None else 8):];a['sig']=0.;a['cnt']=0
        trigger(s,a)
        if a['trial'] is None:
            if len(a['blocks'])<5:continue
            total=sum(a['blocks']);sg=1 if total>0 else -1
            if abs(total)>=13.6 and vote(s,a['blocks'],sg):
                a['trial']=[t,sg,total];a['blocks']=[];s['alarms']+=1
            continue
        when,sg,total=a['trial']
        n=8
        if len(a['blocks'])<n:continue
        assert t-when>=8*n and len(a['blocks'])==n
        chk=sg*sum(a['blocks'])
        split=min(sg*sum(a['blocks'][:4]),sg*sum(a['blocks'][4:]))
        a['trial']=None;a['blocks']=[]
        if chk<18:continue
        if s['variant'] not in ('loose','hold') and glimpse(a,sg) is None and (chk<21 or split<6):
            s['veto']+=1
            continue
        s['ledger'][str(j)]=a['reliability']
        same=sg*a['w']>0
        stored=a['main'] if same else a['other']
        if not same:s['reserve'][str(j)]=a['main']
        elif a['other'] is not None:s['reserve'][str(j)]=a['other']
        if stored is None:
            # New opposite sign is estimated from the alarm history; it is not a recall.
            w=sg*max(.5,min(2.,2.4*abs(total)/40))
        else:w=stored['w']
        k=key(j,w)
        ch=deepcopy(stored) if stored else new(j,w)
        if stored:
            assert ch==stored and ch['id']==j and sg*w>0
            s['child_reloads']+=int(ch['n']>0)
        assert j not in [r[0] for r in s['bank']+s['old_bank']]
        s['bank'].append([j,w]);s['routes'].append(a['route']);s['archive'].remove(a)
        s['children'][k]=ch;s['focus']=k
        s['wakes'].append([t,j,w,a['route'],a['sleep_tick'],when,stored is not None,ch['n']])
        s['mix_w']=[.2,.8];h.cancel_topology(s)
        break
    return dt

def run(i,tape,arm='trust',cut=False,mirror=False):
    assert arm in ('trust','constant','mute','plain','forget','loose','hold')
    st=h.init(i,'grow');ag=h.Agent.restore(deepcopy(st));ag.reset();s=ag.s37;h.reset_weights(s)
    s.update(variant=arm,starts=0,veto=0,ledger={},focus=None,children={},reserve={},stored=0,child_reloads=0,alarms=0,votes=0,ticks_sleep=0,extra_calls=0)
    buf=ct.create_string_buffer(L.nbytes());L.init(buf,1)
    cache=[None,None];bind(ag,buf,cache)
    trials=[];trace=[];updates=sidehits=used=0;motions=0.;peak=0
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
            val,before,rec,_,base,normal,trial,final=cache[j]
            if trial is not None:
                def best(k):
                    x,y=cache[0][k],cache[1][k]
                    return int(R[1]<.5) if x==y else int(y>x)
                trials.append(feedback(s,trial,y,best(5)!=best(7)))
            sidehits+=int(cache[0][3] or cache[1][3])
            L.learn(buf,val,y,before)
            if rec is not None:
                ch=s['children'][s['focus']];prev=ch['a'][:]
                train(ch,rec,y,before,False)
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
    stats=dict(tests=trials,starts=s['starts'],veto=s['veto'],water=float(A[:,1].mean()),brier=float(A[:,2].mean()),cpu=cpu,bytes=len(dumps(obj).encode()),
        sidebytes=L.nbytes(),sidehits=sidehits,updates=updates,used=used,motion=motions,peak=peak,
        births=[[*e[:3],e[5]] for e in s['births']],sleeps=[e[:4] for e in s['sleeps']],wakes=[e[:4] for e in s['wakes']],
        **{a:s[a] for a in ['stored','child_reloads','alarms','votes','ticks_sleep','extra_calls']})
    return stats,A,obj
