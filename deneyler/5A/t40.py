"""T40 independent replication, using immutable T39 mechanism; no tuning."""
import t39 as m
from t39 import BASE,SEEDS,ARMS,CONDS,np,deepcopy,math,time,dumps,read_state,save_state,init,rollout,Agent,known,targetpair,target_present
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json,shutil,resource,sys,hashlib
p=m.p;t=m.t
P=BASE/'T40'
LOCKS={'t37.py':'27c5766773b74a9d35d123594e5f892d29e9d34fb8ee4eba2cfab901440c8de3','t38.py':'29bd13d8965333582c7d0cb04b49e03ab0749f4818315075d4bea7a2f66c6171','t39.py':'4c76264650ca0d8918980beb5abff5309001881e63c141dacce8bc3a54b69b83'}
MODES=('accepted_adaptive','fixed_structure','fixed_outer_selector')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def lockcheck():
 for name,hash_ in LOCKS.items():assert sha(BASE/name)==hash_,name
 for k in SEEDS:
  q=BASE/'T39'/f'accepted{k}.json.gz'
  assert q.read_bytes()==(BASE/'T28'/q.name).read_bytes()
  # Exact checkpoint restore, no candidate committed.
  s=read_state(q);assert Agent.restore(s).state()==s
def direct_modes(i):
 """Only disposable accepted checkpoint copies. Static controls alter policy flag, never weight."""
 q=BASE/'T39'/f'accepted{8701+i}.json.gz';origin=read_state(q)
 assert 's39' not in origin and origin['s28']['kind']=='grow'
 modes={k:deepcopy(origin) for k in MODES}
 # Retain original two+ bank coefficients and learned core. Fixed structure still selects
 # via outcome EMA; no structural learning in this branch. Fixed_outer_selector freezes
 # outer selector to the default first expert after ordinary world reset. Inner sensory/
 # policy episode dynamics continue per inherited agent: not global frozen no-feedback.
 modes['fixed_structure']['s28']['kind']='fixedbank'
 modes['fixed_outer_selector']['s28']['kind']='parent'
 return q,origin,modes
def direct_accepted(i):
 q,origin,modes=direct_modes(i);digest=sha(q);clone=dumps(origin);out={}
 for phase,b in [('main',94010001),('audit',94020001)]:
  out[phase]={}
  for name,d in modes.items():
   out[phase][name]={};check=dumps(d)
   for j,kind in enumerate(CONDS):
    n=2048 if kind=='mix' else 1024;seed=b+i+100*j
    st,A,z=rollout(d,i,seed,n,kind)
    assert st['model25']==origin['model25'] and st['s28']['base']==origin['s28']['base']
    if name!='accepted_adaptive':assert st['s28']['bank']==origin['s28']['bank'] and z['births']==0
    if name=='accepted_adaptive' and kind=='mix':
     st2,B,_=rollout(d,i,seed,n,kind,cut=True);assert st==st2 and np.array_equal(A,B)
    out[phase][name][kind]=z
   for tag,offset,kind in [('additive',3000,'additive'),('weakadditive',3100,'weakadditive')]:
    st,_,z=rollout(d,i,b+i+offset,2048,kind)
    if name!='accepted_adaptive':assert st['s28']['bank']==origin['s28']['bank'] and z['births']==0
    out[phase][name][tag]=z
   assert check==dumps(d)
 assert clone==dumps(origin) and sha(q)==digest
 return dict(sha256=digest,saved_kind=origin['s28']['kind'],saved_bank=origin['s28']['bank'],saved_bytes=len(q.read_bytes()),saved_json_bytes=len(clone.encode()),restore_exact=True,phases=out)
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,94001001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,94001001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,94002001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',94010001),('audit',94020001)]:
  scores[phase]={}
  for arm,d in states.items():
   scores[phase][arm]={}
   for j,kind in enumerate(CONDS):
    n=2048 if kind=='mix' else 1024;seed=b+i+100*j;st,A,z=rollout(d,i,seed,n,kind)
    if arm=='grow' and kind=='mix':
     for args in [dict(cut=True),dict(mirror=True),dict(change=A[:,0])]:
      st2,B,_=rollout(d,i,seed,n,kind,**args);assert np.array_equal(A,B)
      if not args.get('mirror'):assert st==st2
    scores[phase][arm][kind]=z
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T39'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32') and g.get('s33')==orig.get('s33') and g.get('s34')==orig.get('s34') and g.get('s35')==orig.get('s35') and g.get('s36')==orig.get('s36') and g.get('s37')==orig.get('s37') and g.get('s38')==orig.get('s38')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,94008001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',94013001),('audit',94023001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s39'];add_target=target_present(addstates['grow'],target);add_active_target=target_present(addstates['grow'],target,True)
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 # Separate weak additive copies (no inheritance from strong or main branches).
 weakstates={};weaktrain={};weaktest={}
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,94008101+i,3072,'weakadditive');weakstates[arm]=st;weaktrain[arm]=z
 for phase,b in [('main',94013101),('audit',94023101)]:
  weaktest[phase]={}
  for arm,st in weakstates.items():
   _,_,z=rollout(st,i,b+i,2048,'weakadditive');weaktest[phase][arm]=z
 wg=weakstates['grow']['s39'];weak_target=target_present(weakstates['grow'],target);weak_active_target=target_present(weakstates['grow'],target,True)
 weak_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(wg['bank'],wg['routes']))
 # Continuous separate return/recovery path; no scripted prebirth.
 retmodels={};rettest={}
 for arm in ARMS:
  st,A,z=rollout(init(i,arm),i,94009001+i,8192,'returnworld');retmodels[arm]=st
  z.update(learn_water=float(A[:3072,2].mean()),absence_water=float(A[3072:5120,2].mean()),return_water=float(A[5120:,2].mean()),first128_water=float(A[5120:5248,2].mean()))
  if arm=='grow':
   zz=st['s39'];ss=[e for e in zz['sleeps'] if 3072<e[0]<=5120 and e[1]==target and e[2]>0]
   ww=[e for e in zz['wakes'] if 5120<e[0]<=8192 and e[1]==target and e[2]>0]
   born=[e for e in zz['births'] if e[0]<=3072 and e[1]==target and e[2]>0]
   matched=[(a,b,c) for a in born for b in ss for c in ww if a[2]==b[2]==c[2] and a[5]==b[3]==c[3] and A[5119,9]==1 and not any(b[0]<w[0]<=5120 and w[1:4]==b[1:4] for w in zz['wakes'])]
   z.update(target_dormant=bool(born and ss and A[5119,9]==1),target_woke=bool(matched),sleep_latency=min([e[0]-3072 for e in ss],default=None),wake_latency=min([c[0]-5120 for _,_,c in matched],default=None),sleep_events=zz['sleeps'],wake_events=zz['wakes'],birth_events=zz['births'])
  rettest[arm]=z
 save_state(P/f'return_bank{k}.json.gz',dict(models=retmodels))
 save_state(P/f'weak_bank{k}.json.gz',dict(models=weakstates))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s39']['bank']),train_ids=known(g['s39']),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s39']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target,weaktrain=weaktrain,weaktest=weaktest,weak_target=weak_target,weak_c_target=weak_c_target,weak_bank=wg['bank'],weak_routes=wg['routes'],add_active_target=add_active_target,weak_active_target=weak_active_target,returntest=rettest)
 row['accepted_direct']=direct_accepted(i)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row


def decide(rows):
 """T39 unchanged gates, plus irrevocable ancestry policy and direct report."""
 d=m.decide(rows);d['formal_qualified']=d['accept'];d['accept']=False
 d['accept_reason']='T39 previously RET; no replacement on a single final blind repetition; accepted T39/T28 bytes retained'
 direct={}
 for phase in ('main','audit'):
  direct[phase]={}
  for mode in MODES:
   direct[phase][mode]={}
   for kind in CONDS+('additive','weakadditive'):
    vals=[r['accepted_direct']['phases'][phase][mode][kind] for r in rows]
    direct[phase][mode][kind]={v:float(np.mean([a[v] for a in vals])) for v in ('water','brier','cpu','births','links','params','bytes','temp_steps')}
 d['accepted_direct']=direct;d['accepted_checkpoint_exact']=all(r['accepted_direct']['restore_exact'] for r in rows)
 return d
if __name__=='__main__':
 lockcheck();assert m.CHOSEN=='B'
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS]
 d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:
  q=BASE/'T39'/f'accepted{k}.json.gz';dst=P/q.name;shutil.copyfile(q,dst)
  assert dst.read_bytes()==q.read_bytes()
  s=read_state(dst);assert Agent.restore(s).state()==s
  c=read_state(P/f'candidate{k}.json.gz');assert Agent.restore(c).state()==c
 lockcheck();print(json.dumps(d,indent=2),flush=True)
