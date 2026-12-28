"""Independent locked T32 red challenge; no official or accepted writes."""
import sys, json, hashlib, time, pathlib, copy
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import t32 as m
import numpy as np
BASE=pathlib.Path(__file__).resolve().parents[1]; P=BASE/'T32'
orig_env=m.env
NULLS=('redfair','redlow','redhigh','redposition','redcontext','redctxaction','redactioncue','redothercue','reddrift','redcueflip')
FASTS=('redfast','redlure','prior')
SYNTH=('redadd','redraw','redsyntcue','redaddflip')
# The named available strong comparators are fixed before red output.
ARMS=tuple(a for a in m.ARMS if a in ('grow','parent','dense','softsigned','ctxbase','ctxdense','ctx_dense','nogrow','nogrowctx','no_growth','softnoctx','noctx','ungated','fixedshare','sharefixed','fixedsignedctx'))
assert set(('grow','parent','dense','softsigned','ctxbase'))<=set(ARMS)
CTX_ARMS=tuple(a for a in ARMS if a in ('ctxbase','ctxdense','ctx_dense','nogrow','nogrowctx','no_growth','dense','fixedsignedctx'))
SIM_ARMS=tuple(a for a in ARMS if a in ('grow','parent','dense','ctxbase','ctxdense','ctx_dense','nogrow','nogrowctx','no_growth','softsigned','softnoctx','noctx','fixedsignedctx'))
def parstate(i):
    return m.read_state(BASE/'T31'/f'accepted{8701+i}.json.gz')
def targetpair(i):
    import t26
    g=parstate(i)
    old={j for j,w in g['s28']['bank']}
    known=g['model25']['ids'][0]
    allraw=[j for j,(a,b) in enumerate(t26.pairs) if a>=3 and b>=3]
    J=[j for j in allraw if j not in old] or [j for j in allraw if j!=known]
    q=J[i%len(J)]
    assert q!=known and q in allraw
    return q,t26.pairs[q],q in old
def world(i,seed,n,kind):
    if kind not in NULLS+FASTS[:2]+SYNTH:return orig_env(i,seed,n,kind)
    if kind in NULLS+SYNTH:
        (c,v,y,r),cuts,phase=orig_env(i,seed,n,'null')
        rng=np.random.default_rng(np.random.SeedSequence([seed,3239]))
        cc=np.array(c)[:,:,0]
        assert ((cc==0)|(cc==1)).all()
        if kind=='redfair':p=np.full((n,2),.5)
        elif kind=='redlow':p=np.full((n,2),.2)
        elif kind=='redhigh':p=np.full((n,2),.8)
        elif kind=='redposition':p=np.broadcast_to(np.array([.2,.8]),(n,2))
        elif kind=='reddrift':p=np.repeat((.2+.6*((np.arange(n)//32)%2))[:,None],2,axis=1)
        elif kind=='redcontext':p=np.repeat((.2+.6*cc[:,0])[:,None],2,axis=1)
        elif kind=='redactioncue':p=.2+.6*(cc^np.array([0,1]))
        elif kind=='redothercue':p=.2+.6*cc[:,::-1]
        elif kind=='redcueflip':p=.2+.6*(cc^((np.arange(n)//64)%2)[:,None])
        elif kind=='redctxaction':p=.2+.6*cc
        else:
            jq,(j,k),initial=targetpair(i)
            V=rng.choice([-1,1],(n,2,3));v=V.tolist()
            raw=V[:,:,j-3]*V[:,:,k-3];cue=2*cc-1
            assert set(np.unique(raw))=={-1,1}
            if kind=='redraw':p=.5+.24*raw
            elif kind=='redsyntcue':p=.5+.18*cue
            else:
                sign=np.ones(n,dtype=int) if kind=='redadd' else 1-2*((np.arange(n)//64)%2)
                p=.5+.18*cue+.24*raw*sign[:,None]
        assert ((p>=0)&(p<=1)).all()
        y=(rng.random((n,2))<p).astype(int).tolist()
        return (c,v,y,r),cuts,phase
    import t26
    c,v,y,r=t26.world(i,seed,n,'novel')
    rng=np.random.default_rng(np.random.SeedSequence([seed,3248]))
    old=parstate(i)['model25']['ids'][0];j,k=t26.pairs[old];j-=3;k-=3
    V=np.asarray(v);parity=V[:,:,j]*V[:,:,k];ts=np.arange(n)
    if kind=='redfast':lab=np.array([0,1,0,2])[ts//48%4]
    else:lab=np.where((ts%64>=24)&(ts%64<32),1,0)
    for b in (1,2):
        mask=lab==b;V[mask]=rng.choice([-1,1],(mask.sum(),2,3))
        V[mask,:,(i+b)%3]=parity[mask]*(1 if b==1 else -1)
    cuts=[0]+(np.flatnonzero(lab[1:]!=lab[:-1])+1).tolist()+[n]
    phase=[int(lab[k]) for k in cuts[:-1]]
    return (c,V.tolist(),y,r),cuts,phase
m.env=world
def bank(d):return d.get('s32',d.get('s31',d['s28'])).get('bank',[])
def state_metric(d,j):
    # Do not infer learned birth merely from fixed signed dictionary.
    js=bank(d)
    return {'bank':js,'target_present':any(q==j and w>0 for q,w in js),'target_signed_weights':[w for q,w in js if q==j]}
def worker(i):
    k=8701+i;j,pair,initial=targetpair(i)
    data={'seed':k,'true_target':j,'pair':list(pair),'already_in_frozen_bank':initial,'null':{},'null_control':{},'fast':{},'train':{},'synth':{},'simtrain':{},'simeval':{}}
    for h,kind in enumerate(NULLS):
        _,_,z=m.rollout(m.init(i,'grow'),i,92581001+i+100*h,2048,kind)
        data['null'][kind]=z
        if kind in ('redctxaction','redactioncue','redothercue','redcontext','redcueflip'):
            data['null_control'][kind]={}
            for arm in CTX_ARMS:
                _,_,q=m.rollout(m.init(i,arm),i,92581001+i+100*h,2048,kind);data['null_control'][kind][arm]=q
    print('RED',k,'null births',[z['births'] for z in data['null'].values()],'cue reward',data['null']['redctxaction']['water'],flush=True)
    st={}
    for arm in ARMS:
        d,_,z=m.rollout(m.init(i,arm),i,92580001+i,3072,'train');st[arm]=d;data['train'][arm]=z
    for h,kind in enumerate(FASTS):
        data['fast'][kind]={}
        for arm,d in st.items():
            _,_,z=m.rollout(d,i,92584001+i+100*h,1024,kind);data['fast'][kind][arm]=z
    for h,kind in enumerate(SYNTH):
        data['synth'][kind]={}
        for arm,d in st.items():
            d1,_,z=m.rollout(d,i,92583001+i+100*h,2048,kind)
            data['synth'][kind][arm]={'scores':z,'state':state_metric(d1,j)}
    for arm in SIM_ARMS:
        d,_,z=m.rollout(m.init(i,arm),i,92586001+i,3072,'redadd')
        data['simtrain'][arm]={'scores':z,'state':state_metric(d,j)}
        data['simeval'][arm]={}
        for h,kind in enumerate(('redadd','redaddflip','prior')):
            z1,A,q=m.rollout(d,i,92586101+i+100*h,2048,kind)
            data['simeval'][arm][kind]={'scores':q,'state':state_metric(z1,j)}
    if i==0:
        d=st['grow'];s,A,z=m.rollout(d,i,92585001,1024,'mix')
        checks={};ss,B,_=m.rollout(d,i,92585001,1024,'mix',cut=True)
        checks['restore']=bool(np.array_equal(A,B) and s==ss)
        ss,B,_=m.rollout(d,i,92585001,1024,'mix',mirror=True);checks['mirror']=bool(np.array_equal(A,B))
        ss,B,_=m.rollout(d,i,92585001,1024,'mix',change=A[:,0]);checks['unselected']=bool(np.array_equal(A,B) and s==ss)
        data['checks']=checks
        real=m.Agent.choose28; effects={}
        for k0,seed0,start in (('redfair',92585101,m.init(i,'grow')),('redctxaction',92585201,m.init(i,'grow')),('redfast',92585301,d),('redadd',92585401,d)):
            cc={'eligible':0,'action_divergence':0}
            def wrapped(self,c,v,r):
                st=getattr(self,'s32',None)
                p=st.get('pending') if st else None
                if p is None or not p.get('eligible',False):return real(self,c,v,r)
                cc['eligible']+=1
                clone=m.Agent.restore(copy.deepcopy(self.state()));clone.s32['pending']['eligible']=False
                d0,_,_=real(clone,c,v,r);z=real(self,c,v,r)
                cc['action_divergence']+=int(d0[0]!=z[0][0])
                return z
            try:
                m.Agent.choose28=wrapped;_,_,z=m.rollout(start,i,seed0,2048,k0)
            finally:m.Agent.choose28=real
            cc['reported_effective_temp']=z.get('temp_steps')
            cc['engine_divergence']=z.get('decision_divergences')
            assert cc['action_divergence']<=cc['eligible']
            effects[k0]=cc
        data['same_state_effects']=effects
    return data
def run():
    expected=sys.argv[1];sha=lambda:hashlib.sha256((BASE/'t32.py').read_bytes()).hexdigest()
    assert sha()==expected,('wrong lock',sha(),expected)
    t=time.monotonic();rows=[]
    print('red arms',ARMS,'null controls',CTX_ARMS,'sim arms',SIM_ARMS,flush=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(worker,i):i for i in range(8)}
        for f in as_completed(futures):
            d=f.result();rows.append(d);print('RED done',d['seed'],'checks',d.get('checks'),flush=True)
    rows.sort(key=lambda z:z['seed']);assert sha()==expected,'code changed during red'
    out={'code_sha256':expected,'rows':rows,'cpu_wall_clock':time.monotonic()-t}
    (P/'red_bagimsiz_result.json').write_text(json.dumps(out,indent=2))
    for kind in NULLS:
        q=[r['null'][kind] for r in rows]
        print(kind,'roots born',sum(z['births']>0 for z in q),'births',sum(z['births'] for z in q),'temp',np.mean([z.get('temp_steps',0) for z in q]),'actual',np.mean([z.get('decision_divergences',0) for z in q]),'water',np.mean([z['water'] for z in q]),flush=True)
    for kind in rows[0]['null_control']:
        for a in CTX_ARMS:
            q=[r['null_control'][kind][a] for r in rows];print('null-control',kind,a,'water',np.mean([z['water'] for z in q]),'brier',np.mean([z['brier'] for z in q]),flush=True)
    for grp in ('fast','synth'):
        for kind in rows[0][grp]:
            for a in ARMS:
                q=[r[grp][kind][a] for r in rows]
                if grp=='synth':q=[z['scores'] for z in q]
                print(grp,kind,a,'water',np.mean([z['water'] for z in q]),'brier',np.mean([z['brier'] for z in q]),'cpu',np.mean([z['cpu'] for z in q]),'bytes',np.mean([z['bytes'] for z in q]),flush=True)
    for a in SIM_ARMS:
        q=[r['simtrain'][a] for r in rows]
        print('simtrain',a,'true target present',sum(z['state']['target_present'] for z in q),'water',np.mean([z['scores']['water'] for z in q]),flush=True)
        for k in ('redadd','redaddflip','prior'):
            q=[r['simeval'][a][k] for r in rows];print('simeval',a,k,'water',np.mean([z['scores']['water'] for z in q]),'brier',np.mean([z['scores']['brier'] for z in q]),'target',sum(z['state']['target_present'] for z in q),flush=True)
    print('RED finished',round(out['cpu_wall_clock'],3),'sec',flush=True)
if __name__=='__main__':run()
