"""T34 independent red, exact final engine SHA before execution. No official/remote writes."""
import sys,json,hashlib,time,pathlib,copy
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import t34 as m
import numpy as np
P=pathlib.Path(__file__).resolve().parent;BASE=P.parent;orig_env=m.env
NULLS=('redfair','redirregular','redctx')
PULSES=('redbait','redburst')
WEAKS=('red08','red12','red18')
FIXED='t33fixed';PARENT='parent';GROW='grow'
DENSE='densecue' if 'densecue' in m.ARMS else 'dense'
NOGROW='nogrowctx' if 'nogrowctx' in m.ARMS else 'nogrow'
CORE=(GROW,FIXED,PARENT,DENSE);assert all(a in m.ARMS for a in CORE+(NOGROW,))
def parent(i):return m.read_state(BASE/'T33'/f'accepted{8701+i}.json.gz')
def target(i):
 import t26
 g=parent(i);old={j for j,w in g['s28']['bank']}
 J=[j for j,(a,b) in enumerate(t26.pairs) if a>=3 and b>=3 and j not in old];assert J
 j=J[i%len(J)];return j,t26.pairs[j]
def sign_tape(rng,n):
 s=np.empty(n,dtype=int);pos=0;v=int(rng.choice([-1,1]))
 while pos<n:
  end=min(n,pos+int(rng.choice([48,96,128])));s[pos:end]=v;v=-v;pos=end
 return s
def pulse_mask(kind,n):
 ts=np.arange(n)
 if kind=='redbait':return ((ts>=32)&(ts<104)).astype(int)
 return (ts%256<64)*(1-2*((ts//256)%2))
def world(i,seed,n,kind):
 if kind not in NULLS+PULSES+WEAKS:return orig_env(i,seed,n,kind)
 (c,v,y,r),_,_=orig_env(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,3401]))
 rs=np.random.default_rng(np.random.SeedSequence([seed,3402]))
 cc=np.array(c)[:,:,0];assert ((cc==0)|(cc==1)).all()
 cue=2*cc-1;sig=sign_tape(rs,n)[:,None]
 V=rng.choice([-1,1],(n,2,3));v=V.tolist()
 if kind=='redfair':p=np.full((n,2),.5)
 elif kind=='redirregular':p=.5+.30*cue*sig
 elif kind=='redctx':p=.5+.30*cue
 else:
  _,(j,k)=target(i);raw=V[:,:,j-3]*V[:,:,k-3]
  if kind in PULSES:p=.5+.16*cue*sig+.26*raw*pulse_mask(kind,n)[:,None]
  else:p=.5+.16*cue*sig+{'red08':.08,'red12':.12,'red18':.18}[kind]*raw
 assert np.min(p)>=0 and np.max(p)<=1
 y=(rng.random((n,2))<p).astype(int).tolist()
 return (c,v,y,r),[0,n],[0]
m.env=world
def state(d):return d.get('s34',d.get('s33',d.get('s32',d['s28'])))
def snap(d,j):
 S=state(d);B=S.get('bank',[]);weights=[w for q,w in B if q==j];routes=S.get('routes',[])
 p=S.get('pending')
 if p:
  pending={k:p[k] for k in ('id','w','n','eligible','route','ll') if k in p}
  if 'gains' in p:pending['n']=len(p['gains'])
 else:pending=None
 return {'bank':B,'routes':routes,'target_present':any(w>0 for w in weights),'target_weights':weights,'birth_records':S.get('births',[]),'try_count':S.get('tries',0),'pending':pending,'proof_endpoints':S.get('proof_endpoints',{}),'max_pending_n':S.get('max_pending_n')}
def trial(i,a,seed,n,kind,d=None):
 j,_=target(i);st,A,z=m.rollout(m.init(i,a) if d is None else d,i,seed,n,kind)
 rec={'scores':z,'state':snap(st,j)}
 if kind in PULSES:
  p=pulse_mask(kind,n)!=0
  rec['pulse_reward']=float(np.mean(A[p,2]));rec['off_reward']=float(np.mean(A[~p,2]))
  rec['birth_timing']=[]
  start_tick=state(m.init(i,a) if d is None else d).get('tick',0)
  for b in rec['state']['birth_records']:
   ti=int(b[0])-start_tick-1
   if 0<=ti<n:
    rec['birth_timing'].append({'time':ti,'target_id':b[1],'w':b[2],'on_pulse':bool(p[ti]),'age':b[-1] if isinstance(b[-1],int) and a=='grow' else 96 if a==FIXED else None})
 return st,A,rec
def worker(i):
 k=8701+i;j,xy=target(i)
 out={'seed':k,'target':j,'pair':list(xy),'null':{},'null_fixed':{},'pulse':{},'train':{},'eval':{},'specialprior':{},'stdprior':{},'stdtrain':{}}
 for a0,kind in enumerate(NULLS):
  _,_,z=trial(i,GROW,92681001+i+100*a0,2048,kind);out['null'][kind]=z
  if kind=='redirregular':
   _,_,q=trial(i,FIXED,92681001+i+100*a0,2048,kind);out['null_fixed'][kind]=q
 for h,kind in enumerate(PULSES):
  out['pulse'][kind]={}
  for a in (GROW,FIXED):
   _,_,q=trial(i,a,92681301+i+100*h,2048,kind);out['pulse'][kind][a]=q
 print('RED',k,'null births',[z['scores']['births'] for z in out['null'].values()],'pulse',[(p,x[GROW]['scores']['births']) for p,x in out['pulse'].items()],flush=True)
 for h,kind in enumerate(WEAKS):
  out['train'][kind]={};out['eval'][kind]={}
  arms=CORE+(NOGROW,) if kind=='red12' else CORE
  for a in arms:
   d,A,z=trial(i,a,92682001+i+100*h,3072,kind);out['train'][kind][a]=z
   if kind in ('red12','red18'):
    lab=0 if kind=='red12' else 1
    _,_,q=trial(i,a,92683001+i+100*lab,1536,kind,d);out['eval'][kind][a]=q
   if kind=='red12' and a in (GROW,FIXED,PARENT):
    _,_,q=trial(i,a,92683201+i,1024,'prior',d);out['specialprior'][a]=q
 for a in CORE:
  d,A,z=trial(i,a,92684001+i,2048,'train');out['stdtrain'][a]=z
  _,_,q=trial(i,a,92684101+i,1024,'prior',d);out['stdprior'][a]=q
  if i==0 and a==GROW:
   s,A,z=m.rollout(d,i,92685001,1024,'mix');checks={}
   ss,B,_=m.rollout(d,i,92685001,1024,'mix',cut=True);checks['restore']=bool(np.array_equal(A,B) and s==ss)
   ss,B,_=m.rollout(d,i,92685001,1024,'mix',mirror=True);checks['mirror']=bool(np.array_equal(A,B))
   ss,B,_=m.rollout(d,i,92685001,1024,'mix',change=A[:,0]);checks['unselected']=bool(np.array_equal(A,B) and s==ss)
   out['checks']=checks
   real=m.Agent.choose28;effects={}
   for kind,seed in (('redirregular',92685101),('red12',92685201)):
    C={'eligible':0,'action_divergence':0}
    def wrapped(self,c,v,r):
     s=getattr(self,'s34',None);p=s.get('pending') if s else None
     if p is None or not p.get('eligible',False):return real(self,c,v,r)
     C['eligible']+=1;cl=m.Agent.restore(copy.deepcopy(self.state()));cl.s34['pending']['eligible']=False
     a0,_,_=real(cl,c,v,r);z=real(self,c,v,r);C['action_divergence']+=int(a0[0]!=z[0][0]);return z
    try:
     m.Agent.choose28=wrapped;_,_,z=m.rollout(m.init(i,GROW),i,seed,1536,kind)
    finally:m.Agent.choose28=real
    C['engine_temp']=z.get('temp_steps');C['engine_divergence']=z.get('decision_divergences')
    assert C['action_divergence']<=C['eligible'];effects[kind]=C
   out['effects']=effects
 return out
def main():
 expected=sys.argv[1];sha=lambda:hashlib.sha256((BASE/'t34.py').read_bytes()).hexdigest();assert sha()==expected
 print('red core',CORE,'no-growth',NOGROW,flush=True)
 start=time.monotonic();rows=[]
 with ProcessPoolExecutor(max_workers=2) as pool:
  fut={pool.submit(worker,i):i for i in range(8)}
  for f in as_completed(fut):
   r=f.result();rows.append(r);(P/f'red_row{r["seed"]}.json').write_text(json.dumps({'code_sha256':expected,'row':r},indent=2))
   print('RED done',r['seed'],'grow true targets',[r['train'][w][GROW]['state']['target_present'] for w in WEAKS],'fixed',[r['train'][w][FIXED]['state']['target_present'] for w in WEAKS],flush=True)
 rows.sort(key=lambda r:r['seed']);assert sha()==expected
 (P/'red_bagimsiz_result.json').write_text(json.dumps({'code_sha256':expected,'rows':rows,'cpu_wall_clock':time.monotonic()-start},indent=2))
 def summary(qq):
  return [sum(x['state']['target_present'] for x in qq),np.mean([x['scores']['water'] for x in qq]),np.mean([x['scores']['brier'] for x in qq]),sum(x['scores']['births'] for x in qq)]
 for k in NULLS:
  q=[r['null'][k] for r in rows];print('NULL',k,summary(q),flush=True)
 for k in PULSES:
  for a in (GROW,FIXED):
   q=[r['pulse'][k][a] for r in rows];print('PULSE',k,a,summary(q),'on/off birth',[t['on_pulse'] for x in q for t in x['birth_timing']],flush=True)
 for k in WEAKS:
  for a in rows[0]['train'][k]:
   q=[r['train'][k][a] for r in rows];print('TRAIN',k,a,summary(q),'ages',[x['scores'].get('birth_ages') for x in q],flush=True)
   if k!='red08':
    q=[r['eval'][k][a] for r in rows];print('EVAL',k,a,summary(q),flush=True)
 for k in ('specialprior','stdprior'):
  for a in rows[0][k]:
   print(k,a,summary([r[k][a] for r in rows]),flush=True)
 print('RED finished',round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':main()
