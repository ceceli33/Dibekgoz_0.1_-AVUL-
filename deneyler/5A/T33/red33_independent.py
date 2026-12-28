"""T33 independent targeted red; final engine SHA required. No official state/results writes."""
import sys,json,hashlib,time,pathlib,copy
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import t33 as m
import numpy as np
BASE=pathlib.Path(__file__).resolve().parents[1];P=BASE/'T33'
orig_env=m.env
NULLS=('redfair','redctx','redirregular','redfatigue','redslotcue','redother')
REAL=('redweak','redstrong','redrawdrift')
def choose(names):
 return next((a for a in names if a in m.ARMS),None)
NOGROW=choose(('nogrowctx','nogrow','dynnogrow','nogrowdyn','ctxnogrow','nonstruct','nogrowadd'))
DENSE=choose(('dense','ctxdense','adddense','ctx_dense','densedyn'))
CTX=choose(('ctxbase','ctx','cuebase','dynctx'))
assert NOGROW is not None and DENSE is not None and CTX is not None, m.ARMS
DENSECUE=choose(('densecue','ctxdense','adddense','ctx_dense','densedyn'))
CTXDYN=choose(('ctxdyn','dynctx','cuebase'))
ARMS=tuple(dict.fromkeys(a for a in ('grow','parent',DENSE,NOGROW,DENSECUE) if a))
CONTROL=tuple(dict.fromkeys(a for a in (DENSE,NOGROW,CTXDYN) if a))
def parstate(i):return m.read_state(BASE/'T32'/f'accepted{8701+i}.json.gz')
def pair_target(i):
 import t26
 g=parstate(i);old={j for j,w in g['s28']['bank']}
 J=[j for j,(u,v) in enumerate(t26.pairs) if u>=3 and v>=3 and j not in old]
 assert J,(i,old)
 j=J[i%len(J)]
 return j,t26.pairs[j]
def switches(rng,n):
 s=np.empty(n,dtype=int);pos=0;v=int(rng.choice([-1,1]))
 while pos<n:
  end=min(n,pos+int(rng.choice([48,96,128])))
  s[pos:end]=v;v=-v;pos=end
 return s
def world(i,seed,n,kind):
 if kind not in NULLS+REAL:return orig_env(i,seed,n,kind)
 (c,v,y,r),cuts,phase=orig_env(i,seed,n,'null')
 # Keep reward randomness and hidden switch schedule independent of raw.
 rng=np.random.default_rng(np.random.SeedSequence([seed,3303]))
 rs=np.random.default_rng(np.random.SeedSequence([seed,3304]))
 cc=np.array(c)[:,:,0]
 assert ((cc==0)|(cc==1)).all()
 cue=2*cc-1
 V=rng.choice([-1,1],(n,2,3));v=V.tolist()
 sig=switches(rs,n)[:,None]
 if kind=='redfair':p=np.full((n,2),.5)
 elif kind=='redctx':p=.5+.30*cue
 elif kind=='redirregular':p=.5+.30*cue*sig
 elif kind=='redfatigue':
  t=(np.arange(n)+int(rs.integers(0,176)))%176
  amp=.04+.26*(1.-np.abs(t-88)/88)
  p=.5+cue*amp[:,None]*int(rs.choice([-1,1]))
 elif kind=='redslotcue':p=.5+.30*cue*sig*np.array([1,-1])
 elif kind=='redother':p=.5+.30*cue[:,::-1]
 else:
  _,(j,k)=pair_target(i);raw=V[:,:,j-3]*V[:,:,k-3]
  assert set(np.unique(raw))=={-1,1}
  if kind=='redrawdrift':raw=raw*switches(rs,n)[:,None]
  a=.12 if kind=='redweak' else .24
  p=.5+.18*cue*sig+a*raw
 assert np.min(p)>=0 and np.max(p)<=1,(kind,np.min(p),np.max(p))
 y=(rng.random((n,2))<p).astype(int).tolist()
 return (c,v,y,r),[0,n],[0]
m.env=world
def current_state(d):return d.get('s33',d.get('s32',d['s28']))
def metric_state(d,j):
 S=current_state(d);B=S.get('bank',[])
 # Bank keys may represent old/frozen and new residuals; separate observed dictionaries.
 possible={}
 for k in ('bank','routes','residuals','resid','new_bank','links','new_links','raw','new'):
  if k in S and isinstance(S[k],(list,dict)):possible[k]=S[k]
 target=[]
 for e in B:
  if isinstance(e,(tuple,list)) and len(e)>=2 and e[0]==j and isinstance(e[1],(int,float)):target.append(e[1])
 for k in ('residuals','resid','new_bank','new_links'):
  zz=S.get(k,[])
  if isinstance(zz,list):
   for e in zz:
    if isinstance(e,(tuple,list)) and len(e)>=2 and e[0]==j and isinstance(e[1],(int,float)):target.append(e[1])
    elif isinstance(e,dict) and e.get('id')==j and isinstance(e.get('w'),(int,float)):target.append(e['w'])
 return {'target_present':any(w>0 for w in target),'target_signed_weights':target,'struct':possible,'birth_records':S.get('births',[])}
def worker(i):
 k=8701+i;j,pair=pair_target(i)
 data={'seed':k,'target':j,'pair':list(pair),'null':{},'null_control':{},'weak':{},'strong_train':{},'strong_eval':{},'stdprior':{},'stdtrain':{}}
 for h,kind in enumerate(NULLS):
  _,_,z=m.rollout(m.init(i,'grow'),i,92631001+i+100*h,1536,kind)
  data['null'][kind]=z
  lim=CONTROL if kind in ('redirregular','redfatigue') else (CTX,) if kind=='redctx' else ()
  if lim:
   data['null_control'][kind]={}
   for a in lim:
    _,_,q=m.rollout(m.init(i,a),i,92631001+i+100*h,1536,kind);data['null_control'][kind][a]=q
 print('RED',k,'null births',[z['births'] for z in data['null'].values()],'irreg',data['null']['redirregular']['water'],flush=True)
 for a in ARMS:
  d,_,z=m.rollout(m.init(i,a),i,92632001+i,2048,'redweak')
  data['weak'][a]={'scores':z,'state':metric_state(d,j)}
  # One new strong fit, reused solely for independent unseen tests.
  d,_,z=m.rollout(m.init(i,a),i,92632101+i,2048,'redstrong')
  data['strong_train'][a]={'scores':z,'state':metric_state(d,j)}
  data['strong_eval'][a]={}
  for h,(kind,n) in enumerate((('redstrong',1536),('redrawdrift',1536),('prior',1024))):
   z1,A,q=m.rollout(d,i,92634001+i+100*h,n,kind)
   data['strong_eval'][a][kind]={'scores':q,'state':metric_state(z1,j)}
  st,_,z=m.rollout(m.init(i,a),i,92635001+i,2048,'train')
  data['stdtrain'][a]=z
  d,_,q=m.rollout(st,i,92635101+i,1024,'prior');data['stdprior'][a]=q
  if i==0 and a=='grow':
   checks={};init=st;s,A,z=m.rollout(init,i,92636001,1024,'mix')
   ss,B,_=m.rollout(init,i,92636001,1024,'mix',cut=True);checks['restore']=bool(np.array_equal(A,B) and s==ss)
   ss,B,_=m.rollout(init,i,92636001,1024,'mix',mirror=True);checks['mirror']=bool(np.array_equal(A,B))
   ss,B,_=m.rollout(init,i,92636001,1024,'mix',change=A[:,0]);checks['unselected']=bool(np.array_equal(A,B) and s==ss)
   data['checks']=checks
   real=m.Agent.choose28;effects={}
   for kind,seed,start in (('redirregular',92636101,m.init(i,'grow')),('redstrong',92636201,m.init(i,'grow'))):
    C={'eligible':0,'action_divergence':0}
    def wrapped(self,c,v,r):
     x=getattr(self,'s33',None);p=x.get('pending') if x else None
     if p is None or not p.get('eligible',False):return real(self,c,v,r)
     C['eligible']+=1;cl=m.Agent.restore(copy.deepcopy(self.state()));cl.s33['pending']['eligible']=False
     a0,_,_=real(cl,c,v,r);z=real(self,c,v,r);C['action_divergence']+=int(a0[0]!=z[0][0]);return z
    try:
     m.Agent.choose28=wrapped;_,_,z=m.rollout(start,i,seed,1536,kind)
    finally:m.Agent.choose28=real
    C['engine_temp']=z.get('temp_steps');C['engine_divergence']=z.get('decision_divergences')
    assert C['action_divergence']<=C['eligible'];effects[kind]=C
   data['effects']=effects
 return data
def main():
 expected=sys.argv[1];sha=lambda:hashlib.sha256((BASE/'t33.py').read_bytes()).hexdigest();assert sha()==expected,('wrong lock',sha(),expected)
 print('red arms',ARMS,'context',CTX,'no-growth',NOGROW,'dense',DENSE,flush=True)
 t=time.monotonic();rows=[]
 with ProcessPoolExecutor(max_workers=2) as pool:
  fut={pool.submit(worker,i):i for i in range(8)}
  for f in as_completed(fut):
   d=f.result();rows.append(d)
   (P/f'red_row{d["seed"]}.json').write_text(json.dumps({'code_sha256':expected,'row':d},indent=2))
   print('RED done',d['seed'],'weak target',d['weak']['grow']['state']['target_present'],'strong',d['strong_train']['grow']['state']['target_present'],'checks',d.get('checks'),flush=True)
 rows.sort(key=lambda d:d['seed']);assert sha()==expected
 (P/'red_bagimsiz_result.json').write_text(json.dumps({'code_sha256':expected,'rows':rows,'cpu_wall_clock':time.monotonic()-t},indent=2))
 for k in NULLS:
  q=[r['null'][k] for r in rows]
  print('NULL',k,'root births',sum(z['births']>0 for z in q),'water',np.mean([z['water'] for z in q]),'temp',np.mean([z.get('temp_steps',0) for z in q]),'actual',np.mean([z.get('decision_divergences',0) for z in q]),flush=True)
 for a in ARMS:
  for k in ('weak','strong_train'):
   q=[r[k][a] for r in rows];print(k,a,'target',sum(z['state']['target_present'] for z in q),'water',np.mean([z['scores']['water'] for z in q]),'brier',np.mean([z['scores']['brier'] for z in q]),flush=True)
  for kind in ('redstrong','redrawdrift','prior'):
   q=[r['strong_eval'][a][kind] for r in rows];print('strong_eval',a,kind,'target',sum(z['state']['target_present'] for z in q),'water',np.mean([z['scores']['water'] for z in q]),'brier',np.mean([z['scores']['brier'] for z in q]),flush=True)
  q=[r['stdprior'][a] for r in rows];print('stdprior',a,'water',np.mean([z['water'] for z in q]),'brier',np.mean([z['brier'] for z in q]),flush=True)
 print('RED finished',round(time.monotonic()-t,3),flush=True)
if __name__=='__main__':main()
