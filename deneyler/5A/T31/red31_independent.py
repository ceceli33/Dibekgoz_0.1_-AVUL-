"""Independent red runner for locked T31. No official or accepted state writes."""
import sys, json, hashlib, time, pathlib, copy
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import t31 as m
import numpy as np
BASE=pathlib.Path(__file__).resolve().parents[1]
P=BASE/'T31'
orig_env=m.env
NULLS=('redfair','redlow','redhigh','redposition','redcontext','redctxaction','redactioncue','redothercue','reddrift')
ARMS=('grow','parent','dense','softsigned','ungated','ctxbase')
FASTS=('redfast','redlure','prior')
def world(i,seed,n,kind):
    if kind not in NULLS+('redfast','redlure'):return orig_env(i,seed,n,kind)
    if kind in NULLS:
        (c,v,y,r),cuts,phase=orig_env(i,seed,n,'null')
        rng=np.random.default_rng(np.random.SeedSequence([seed,3029]))
        if kind=='redfair':p=np.full((n,2),.5)
        elif kind=='redlow':p=np.full((n,2),.2)
        elif kind=='redhigh':p=np.full((n,2),.8)
        elif kind=='redposition':p=np.broadcast_to(np.array([.2,.8]),(n,2))
        elif kind=='reddrift':p=np.repeat((.2+.6*((np.arange(n)//32)%2))[:,None],2,axis=1)
        else:
            cc=np.array(c)[:,:,0]
            if kind=='redcontext':p=np.repeat((.2+.6*cc[:,0])[:,None],2,axis=1)
            elif kind=='redactioncue':p=.2+.6*(cc^np.array([0,1]))
            elif kind=='redothercue':p=.2+.6*cc[:,::-1]
            else:p=.2+.6*cc
        y=(rng.random((n,2))<p).astype(int).tolist()
        return (c,v,y,r),cuts,phase
    # Analogous T29 environment transformation, but hidden regimes only 48 decisions
    # or temporary 8/64 lure. No labels/cuts transmitted to agent.
    import t26
    c,v,y,r=t26.world(i,seed,n,'novel')
    rng=np.random.default_rng(np.random.SeedSequence([seed,3048]))
    par=m.read_state(BASE/'T30'/f'accepted{8701+i}.json.gz')
    old=par['model25']['ids'][0];j,k=t26.pairs[old];j-=3;k-=3
    V=np.asarray(v);parity=V[:,:,j]*V[:,:,k]
    ts=np.arange(n)
    if kind=='redfast':lab=np.array([0,1,0,2])[ts//48%4]
    else:lab=np.where((ts%64>=24)&(ts%64<32),1,0)
    for b in (1,2):
        mask=lab==b;V[mask]=rng.choice([-1,1],(mask.sum(),2,3))
        V[mask,:,(i+b)%3]=parity[mask]*(1 if b==1 else -1)
    cuts=[0]+(np.flatnonzero(lab[1:]!=lab[:-1])+1).tolist()+[n]
    phase=[int(lab[k]) for k in cuts[:-1]]
    return (c,V.tolist(),y,r),cuts,phase
m.env=world

def worker(i):
    k=8701+i;data={'seed':k,'null':{},'null_ctxbase':{},'fast':{},'train':{}}
    # Fresh initial models; no official train/holdout bank used.
    for j,kind in enumerate(NULLS):
        _,_,z=m.rollout(m.init(i,'grow'),i,92531001+i+100*j,2048,kind)
        data['null'][kind]=z
        if kind in ('redctxaction','redactioncue','redothercue','redcontext'):
            _,_,q=m.rollout(m.init(i,'ctxbase'),i,92531001+i+100*j,2048,kind)
            data['null_ctxbase'][kind]=q
    print('RED',k,'null births', [z['births'] for z in data['null'].values()],flush=True)
    st={}
    for arm in ARMS:
        d,_,z=m.rollout(m.init(i,arm),i,92530001+i,3072,'train')
        st[arm]=d;data['train'][arm]=z
    for j,kind in enumerate(FASTS):
        data['fast'][kind]={}
        for arm,d in st.items():
            _,_,z=m.rollout(d,i,92533001+i+100*j,1024,kind)
            data['fast'][kind][arm]=z
    if i==0:
        d=st['grow'];s,A,z=m.rollout(d,i,92534001,1024,'mix')
        checks={}
        ss,B,_=m.rollout(d,i,92534001,1024,'mix',cut=True)
        checks['restore']=bool(np.array_equal(A,B) and s==ss)
        ss,B,_=m.rollout(d,i,92534001,1024,'mix',mirror=True)
        checks['mirror']=bool(np.array_equal(A,B))
        ss,B,_=m.rollout(d,i,92534001,1024,'mix',change=A[:,0])
        checks['unselected']=bool(np.array_equal(A,B) and s==ss)
        data['checks']=checks
        # Local same-state action divergence probe. Clone via canonical state;
        # disabling temporary eligibility only, shared RNG, no outcome seen.
        # Separate from CPU timing on ordinary rollout.
        real=m.Agent.choose28
        effects={}
        for k0,seed0,start in (('redfair',92535001,m.init(i,'grow')),
                               ('redcontext',92535101,m.init(i,'grow')),
                               ('redfast',92535201,d)):
            cc={'eligible':0,'action_divergence':0}
            def wrapped(self,c,v,r):
                p=self.s31.get('pending') if hasattr(self,'s31') else None
                if p is None or not p['eligible']:return real(self,c,v,r)
                cc['eligible']+=1
                clone=m.Agent.restore(copy.deepcopy(self.state()))
                clone.s31['pending']['eligible']=False
                d0,_,_=real(clone,c,v,r)
                z=real(self,c,v,r)
                cc['action_divergence']+=int(d0[0]!=z[0][0])
                return z
            try:
                m.Agent.choose28=wrapped
                _,_,z=m.rollout(start,i,seed0,2048,k0)
            finally:m.Agent.choose28=real
            cc['reported_effective_temp']=z['temp_steps']
            assert cc['action_divergence']<=cc['eligible']
            effects[k0]=cc
        data['same_state_effects']=effects
    return data

def run():
    expected=sys.argv[1]
    sha=lambda:hashlib.sha256((BASE/'t31.py').read_bytes()).hexdigest()
    assert sha()==expected,('wrong lock',sha(),expected)
    t=time.monotonic()
    rows=[]
    with ProcessPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(worker,i):i for i in range(8)}
        for f in as_completed(futures):
            d=f.result();rows.append(d);print('RED done',d['seed'],'checks',d.get('checks'),flush=True)
    rows.sort(key=lambda z:z['seed'])
    assert sha()==expected,'code changed during red'
    out={'code_sha256':expected,'rows':rows,'cpu_wall_clock':time.monotonic()-t}
    (P/'red_bagimsiz_result.json').write_text(json.dumps(out,indent=2))
    for kind in NULLS:
        q=[r['null'][kind] for r in rows]
        print(kind,'roots with birth',sum(z['births']>0 for z in q),'births',sum(z['births'] for z in q),'temp',np.mean([z['temp_steps'] for z in q]),'water',np.mean([z['water'] for z in q]),flush=True)
    for kind in ('redctxaction','redactioncue','redothercue','redcontext'):
        z=[r['null_ctxbase'][kind] for r in rows];print('ctxbase',kind,'water',np.mean([q['water'] for q in z]),'brier',np.mean([q['brier'] for q in z]),flush=True)
    for kind in FASTS:
        for arm in ARMS:
            q=[r['fast'][kind][arm] for r in rows]
            print(kind,arm,'water',np.mean([z['water'] for z in q]),'brier',np.mean([z['brier'] for z in q]),'cpu',np.mean([z['cpu'] for z in q]),'bytes',np.mean([z['bytes'] for z in q]),flush=True)
    print('RED finished',round(out['cpu_wall_clock'],3),'sec',flush=True)
if __name__=='__main__':run()
