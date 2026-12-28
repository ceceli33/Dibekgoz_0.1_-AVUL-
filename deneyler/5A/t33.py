import t32 as t32,t31 as t31,t28 as p,t27 as a,t25 as t
from t28 import np,deepcopy,math,time,dumps,read_state,save_state,BASE,SEEDS,x,pairs
from concurrent.futures import ProcessPoolExecutor
import json,shutil,resource,sys
P=BASE/'T33'; ENV32=t32.env
ARMS=('grow','parent','t32soft','ungated','signed','softsigned','fixedsignedctx','dense','linear','ctxbase','nogrowctx','ctxdyn','densecue')
CONDS=t32.CONDS+('cueflip',)
NEW=('grow','nogrowctx','ctxdyn','densecue')
# hazard, fast selected-bin forgetting, switching amplitude forgetting.
CONFIGS={'A':(.02,.92,.98),'B':(.04,.86,.98),'C':(.02,.96,.995)}
CHOSEN='B'
prod=t32.prod; loglik=t32.loglik; typ=t31.typ
def targetpair(i):
 old={j for j,w in read_state(BASE/'T32'/f'accepted{8701+i}.json.gz')['s28']['bank']}
 J=[j for j,(aa,b) in enumerate(pairs) if aa>=3 and b>=3 and j not in old];assert J
 return J[i%len(J)]
def env(i,seed,n,kind):
 if kind not in ('cueflip','additive'):return ENV32(i,seed,n,kind)
 (c,v,y,r),cuts,phase=ENV32(i,seed,n,'null')
 rng=np.random.default_rng(np.random.SeedSequence([seed,4471]))
 cc=np.array(c)[:,:,0];assert ((cc==0)|(cc==1)).all()
 if kind=='cueflip':prob=.2+.6*(cc^((np.arange(n)//64)%2)[:,None])
 else:
  j,k=pairs[targetpair(i)];V=rng.choice([-1,1],(n,2,3));v=V.tolist()
  prob=.5+.18*(2*cc-1)+.24*V[:,:,j-3]*V[:,:,k-3]
 assert (prob>=0).all() and (prob<=1).all()
 y=(rng.random((n,2))<prob).astype(int).tolist()
 return (c,v,y,r),cuts,phase
def logistic(q):
 q=min(1.-1e-9,max(1e-9,float(q)));return math.log(q/(1.-q))
def fixedshare(w,ps,y,eta=.5,share=.05):
 val=[b*(q if y else 1.-q)**eta for b,q in zip(w,ps)];assert len(w)==len(ps)
 z=sum(val);assert z>0
 return [(1-share)*b/z+share/len(w) for b in val]
def cue(s,cb):
 # No phase/step input; sign orientation latent, amplitude learned from chosen history.
 counts=s['ctx_counts'];a,b=counts[0][cb];fast=a/(a+b);a,b=counts[1][cb];slow=a/(a+b)
 h,_,_=s['config'];pos=h+(1-2*h)*s['sign_post']
 aa,bb=s['amp'];amp=min(.995,max(.501,aa/(aa+bb)))
 qp=amp if cb else 1-amp;qn=1-qp
 sw=pos*qp+(1-pos)*qn
 ps=[fast,slow,sw]
 return sum(w*q for w,q in zip(s['cue_w'],ps)),ps,(pos,qp,qn)
def update_cue(s,cb,y,ps,swinfo):
 h,fastlam,amplam=s['config']
 for k,lam in enumerate((fastlam,.99)):
  aa,b=s['ctx_counts'][k][cb]
  s['ctx_counts'][k][cb]=[1+lam*(aa-1)+y,1+lam*(b-1)+(1-y)]
 pos,qp,qn=swinfo;ap=pos*(qp if y else 1-qp);an=(1-pos)*(qn if y else 1-qn)
 post=ap/(ap+an);s['sign_post']=post
 hit=post if y==cb else 1-post
 aa,bb=s['amp'];s['amp']=[2+amplam*(aa-2)+hit,1+amplam*(bb-1)+1-hit]
 s['cue_w']=fixedshare(s['cue_w'],ps,y,eta=1.,share=.05)
def shared_bank_preds(h,z,u,s,extra=None):
 # Exact cache by additive base and interaction delta.
 cache={};ps=[]
 bank=s['bank'];routes=s['routes']
 if extra is not None:bank=bank+[[extra['id'],extra['w']]];routes=routes+[extra['route']]
 for (j,w),rt in zip(bank,routes):
  b=h if rt=='L' else z;v=u[j]*w;key=(b,v)
  if key not in cache:cache[key]=x.sigmoid(b+v)
  ps.append(cache[key])
 return ps
def can_mix(s):return s['kind']=='grow' and s['pending'] is not None and s['pending']['eligible']
def previsible(s,v,include_pending=False):
 cb=int(v[2]>0);assert v[2] in (-1,1)
 qc,cps,sw=cue(s,cb);z=logistic(qc)
 if s['kind']=='ctxdyn':return qc,cb,qc,cps,sw,None,None,None,None,None
 u=prod(v);h=x.dot(s['base'],v)
 if s['kind']=='densecue':
  return x.sigmoid(z+x.dot(s['dense_resid'],u)),cb,qc,cps,sw,h,z,u,None,None
 pp=shared_bank_preds(h,z,u,s,s['pending'] if include_pending and can_mix(s) else None)
 ps=pp[:len(s['bank'])]
 q=sum(w*b for w,b in zip(s['mix_w'],ps+[qc]));assert len(s['mix_w'])==len(ps)+1
 prob=.75*q+.25*pp[-1] if len(pp)>len(ps) else q
 return prob,cb,qc,cps,sw,h,z,u,ps,q
def init(i,arm,config=None):
 assert (BASE/'T32'/f'accepted{8701+i}.json.gz').read_bytes()==(BASE/'T28'/f'accepted{8701+i}.json.gz').read_bytes()
 if arm not in NEW:return t32.init(i,'grow' if arm=='t32soft' else arm)
 ag=Agent.restore(read_state(BASE/'T32'/f'accepted{8701+i}.json.gz'));ag.reset()
 old=ag.s28;bank=deepcopy(old['bank']);n=len(bank)+1
 cfg=CONFIGS[CHOSEN if config is None else config]
 ag.s33=dict(kind=arm,config=list(cfg),base=old['base'][:],bank=bank,routes=['L']*len(bank),mix_w=[1/n]*n,
  ctx_counts=[[[1.,1.],[1.,1.]],[[1.,1.],[1.,1.]]],amp=[2.,1.],sign_post=.5,cue_w=[1/3]*3,
  active=0,tick=0,tries=0,births=[],rejects=[],aborts=[],eligible_age=[],rows=[],pending=None,work=0,
  temporary_steps=0,decision_divergence=0,ctx_mass=0.,main_mass=0.,c_route_mass=0.,switches=0,dense_resid=[0.]*9)
 return ag.state()
def propose(s):
 A=np.asarray([r[0] for r in s['rows']]);Y=np.asarray([r[1] for r in s['rows']]);U=np.asarray([prod(v.tolist()) for v in A])
 H=np.asarray([[r[2],r[3]] for r in s['rows']]);R=np.asarray([r[4] for r in s['rows']]);ref=float(np.mean((R-Y[:,None])**2,axis=0).min())
 # Independent scalar residual fit over each previsible history of two bases.
 candidates=[]
 for k,rt in enumerate(('L','C')):
  Z=H[:,k];W=np.zeros(9)
  for _ in range(10):
   Q=t.sig(Z[:,None]+U*W);dw=(np.sum((Q-Y[:,None])*U,axis=0)+2*W)/(np.sum(Q*(1-Q)*U*U,axis=0)+2);W-=dw
   if np.max(np.abs(dw))<1e-8:break
  loss=np.mean((t.sig(Z[:,None]+U*W)-Y[:,None])**2,axis=0)
  for j,w in enumerate(W):
   if sum(typ(j)==typ(b) for b,z in s['bank'])>=(4 if typ(j)==0 else 3):continue
   if any(b==j and z*w>0 and r==rt for (b,z),r in zip(s['bank'],s['routes'])):continue
   candidates.append((ref-float(loss[j]),j,float(w),rt))
 if not candidates:return
 gain,j,w,rt=max(candidates)
 if gain<=.012:return
 s['tries']+=1;s['pending']=dict(id=j,w=w,route=rt,gains=[],ll=0.,ys=0,eligible=False,ctx=[[0,0],[0,0]],bank_ll=[0.]*(len(s['bank'])+5))
def gate(s,refs,h,z,u,cb,y):
 pend=s['pending']
 if can_mix(s):s['temporary_steps']+=1
 q=x.sigmoid((h if pend['route']=='L' else z)+u[pend['id']]*pend['w']);s['work']+=1
 assert len(pend['bank_ll'])==len(refs)
 pend['gains'].append([(p0-y)**2-(q-y)**2 for p0 in refs]);pend['ll']+=loglik(y,q);pend['ys']+=y
 pend['bank_ll']=[ll+loglik(y,p0) for ll,p0 in zip(pend['bank_ll'],refs)];pend['ctx'][cb][0]+=y;pend['ctx'][cb][1]+=1
 n=len(pend['gains'])
 if n%16:return
 le=t31.loge(pend);gain=t31.paired(pend)
 pend['eligible']=bool(le>=math.log(8) and gain>.01)
 if pend['eligible']:s['eligible_age'].append(n)
 if 32<=n<96 and t31.paired(pend,32)<=0:
  s['aborts'].append([s['tick'],pend['id'],pend['w'],n,le,gain,pend['route']]);s['pending']=None
 elif n==96:
  g=np.asarray(pend['gains']);ok=bool(le>=math.log(20*s['tries']*(s['tries']+1)) and g.mean(0).min()>.006 and g.reshape(2,48,-1).mean(1).min()>0)
  rec=[s['tick'],pend['id'],pend['w'],le,gain,pend['route']]
  if ok:
   s['bank'].append([pend['id'],pend['w']]);s['routes'].append(pend['route'])
   w=[.85*b for b in s['mix_w']];w.insert(len(s['bank'])-1,.15);s['mix_w']=w
   assert sum(j<6 for j,w in s['bank'])<=4 and sum(j>=6 for j,w in s['bank'])<=3
   s['births'].append(rec);s['rows']=[] # ref vector dimension changed; no stale mixture history.
  else:s['rejects'].append(rec)
  s['pending']=None
class Agent(t32.Agent):
 def score(self,j,w,c):
  if hasattr(self,'ctx25') and hasattr(self,'s33'):
   q,f,z=t.prev19.Agent.score(self,j,w,c);v=a.vfeat(q,c,self.ctx25[j]);return previsible(self.s33,v,True)[0],f,z
  return super().score(j,w,c)
 def update33(self,v,y):
  s=self.s33;s['tick']+=1;k=s['kind']
  pr,cb,qc,cps,sw,h,z,u,ps,q=previsible(s,v)
  s['work']+=10 # local cue summary, not total flops
  if k=='ctxdyn':
   s['ctx_mass']+=1.;update_cue(s,cb,y,cps,sw);return
  if k=='densecue':
   s['dense_resid']=[w+.08*((y-pr)*b-.0005*w) for w,b in zip(s['dense_resid'],u)];s['ctx_mass']+=1.;s['work']+=len(u)
   update_cue(s,cb,y,cps,sw);return
  # All references are pre-y and pending-free. q is actual permanent mixture.
  refs=ps+cps+[qc,q];w=s['mix_w'];s['ctx_mass']+=w[-1]
  s['main_mass']+=sum(b for b,(j,_) in zip(w,s['bank']) if typ(j))
  s['c_route_mass']+=sum(b for b,r in zip(w,s['routes']) if r=='C')
  old=s['active'];s['mix_w']=fixedshare(w,ps+[qc],y);s['work']+=6+len(ps)*2
  if k=='grow':
   s['rows']=(s['rows']+[[v,y,h,z,refs]])[-48:]
   if s['pending'] is not None:gate(s,refs,h,z,u,cb,y)
   elif len(s['bank'])<7 and len(s['rows'])==48 and s['tick']%16==0:propose(s)
  update_cue(s,cb,y,cps,sw)
  w=s['mix_w'];s['active']=max(range(len(w)),key=lambda j:(w[j],-j));s['switches']+=int(old!=s['active'])
def rollout(d,i,seed,n,kind,cut=False,mirror=False,change=None):
 if 's33' not in d:
  prior=t32.env;t32.env=env
  try:return t32.rollout(d,i,seed,n,kind,cut,mirror,change)
  finally:t32.env=prior
 ag=Agent.restore(deepcopy(d));ag.reset();s=ag.s33
 s['rows']=[];s['pending']=None;s['active']=0;s['mix_w']=[1./len(s['mix_w'])]*len(s['mix_w'])
 B=len(s['births']);T=s['temporary_steps'];W=s['work'];A0=len(s['aborts']);E0=len(s['eligible_age']);D0=s['decision_divergence'];C0=s['ctx_mass'];M0=s['main_mass'];R0=s['c_route_mass'];out=[];probe=0.;tm=time.process_time()
 (c,v,y,r),cuts,phase=env(i,seed,n,kind)
 if change is not None:
  for k,j in enumerate(change):y[k][1-int(j)]^=1
 for k,(C,V,Y,R) in enumerate(zip(c,v,y,r)):
  if k and k%32==0:ag.reset()
  if cut and k in (117,611,1709):ag=Agent.restore(json.loads(dumps(ag.state())));s=ag.s33
  if mirror:C=C[::-1];V=V[::-1];Y=Y[::-1];R=(R[0],1-R[1])
  j0=s['active'];kid=-2 if j0>=len(s['bank']) or s['kind'] in ('ctxdyn','densecue') else s['bank'][j0][0]
  nlinks=3 if s['kind']=='ctxdyn' else 12 if s['kind']=='densecue' else len(s['bank'])+3+int(s['pending'] is not None)
  j_alt=None
  if can_mix(s):
   kid=-1;tp=time.process_time();copy=Agent.restore(deepcopy(ag.state()));copy.s33['pending']['eligible']=False
   j_alt=copy.choose28(C,V,R)[0][0];probe+=time.process_time()-tp
  dec,f,e=ag.choose28(C,V,R);j=dec[0]
  if j_alt is not None:s['decision_divergence']+=int(j_alt!=j)
  z=ag.observe(dec,Y[j],False);ag.update33(f,Y[j]);out.append([j^int(mirror),z[1],z[2],z[3],e,kid,nlinks])
 A=np.asarray(out);assert (A[:,4].reshape(-1,16).sum(1)==1).all();assert Agent.restore(ag.state()).state()==ag.state()
 assert ag.model25==d['model25'] and ag.s28==d['s28'] and getattr(ag,'s31',None)==d.get('s31') and getattr(ag,'s32',None)==d.get('s32')
 # 8 count scalars +2 amplitude +1 sign posterior +3 cue weights =14, plus fixed config hyperparameters separately.
 params=14 if s['kind']=='ctxdyn' else 23 if s['kind']=='densecue' else 14+6+len(s['bank'])+len(s['mix_w'])
 scores=dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),cpu=time.process_time()-tm,births=len(s['births'])-B,links=float(A[:,6].mean()),work=(s['work']-W)/n,params=params,bytes=len(dumps(ag.state()).encode()),temp_steps=s['temporary_steps']-T,aborts=len(s['aborts'])-A0,eligible_count=len(s['eligible_age'])-E0,decision_divergences=s['decision_divergence']-D0,probe_cpu=probe,ctx_mass=(s['ctx_mass']-C0)/n,main_mass=(s['main_mass']-M0)/n,c_route_mass=(s['c_route_mass']-R0)/n,cue_state_scalars=14,mixture_weights=len(s['mix_w']))
 scores['cpu_without_decision_probe']=scores['cpu']-probe
 if kind=='mix':
  l,h=cuts[3:5];scores['novel_water']=float(A[l:h,2].mean());l,h=cuts[2:4];scores['return']=bool(np.mean(A[l+64:h,5]==d['model25']['ids'][0])>=.75)
 return ag.state(),A,scores
def worker(i):
 k=8701+i;states={};scores={};train={};p0=init(i,'grow')
 for arm in ARMS:
  d,A,z=rollout(init(i,arm),i,92601001+i,3072,'train');train[arm]=z;states[arm]=d
  if arm=='grow':b,B,_=rollout(p0,i,92601001+i,3072,'train',cut=True);assert d==b and np.array_equal(A,B)
 null={}
 for j,kind in enumerate(('null','biased','lowbias','ctxaction','cueflip')):
  _,_,z=rollout(p0,i,92602001+i+100*j,2048,kind);null[kind]=z
 for phase,b in [('main',92610001),('audit',92620001)]:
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
 g=states['grow'];ag=Agent.restore(g);ag.reset();g=ag.state();orig=read_state(BASE/'T32'/f'accepted{k}.json.gz');assert g['model25']==orig['model25'] and g['cells']==orig['cells'] and g['base']['baby']['model']==orig['base']['baby']['model'] and g['s28']==orig['s28'] and g.get('s30')==orig.get('s30') and g.get('s31')==orig.get('s31') and g.get('s32')==orig.get('s32')
 import t20
 for s in t20.conditions:
  data=t20.blind(i,s);assert np.array_equal(t.roll(ag,data),t.roll(p.Agent.restore(orig),data))
 # Separate additive training, independent heldout, weights not carried to candidate.
 addstates={};addtrain={};addtest={};target=targetpair(i)
 for arm in ARMS:
  st,_,z=rollout(init(i,arm),i,92608001+i,3072,'additive');addstates[arm]=st;addtrain[arm]=z
 for phase,b in [('main',92613001),('audit',92623001)]:
  addtest[phase]={}
  for arm,st in addstates.items():
   _,_,z=rollout(st,i,b+i,2048,'additive');addtest[phase][arm]=z
 addg=addstates['grow']['s33'];add_target=any(j==target and w>0 for j,w in addg['bank'])
 add_c_target=any(j==target and w>0 and rt=='C' for (j,w),rt in zip(addg['bank'],addg['routes']))
 save_state(P/f'additive_bank{k}.json.gz',dict(models=addstates))
 save_state(P/f'candidate{k}.json.gz',g);save_state(P/f'bank{k}.json.gz',dict(models=states))
 row=dict(seed=k,scores=scores,train=train,null=null,old_exact=True,train_bank=len(g['s33']['bank']),train_ids=g['s33']['bank'],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,train_routes=g['s33']['routes'],addtrain=addtrain,addtest=addtest,add_target=add_target,add_c_target=add_c_target,add_bank=addg['bank'],add_routes=addg['routes'],target=target)
 (P/f'row{k}.json').write_text(dumps(row));print(k,'bank',row['train_ids'],'null births',[z['births'] for z in null.values()],flush=True);return row

def decide(rows):
 res={}
 for phase in ('main','audit'):
  M={k:{s:np.array([r['scores'][phase][k][s]['water'] for r in rows]) for s in CONDS} for k in ARMS};g=M['grow'];diff={k:g['mix']-v['mix'] for k,v in M.items()};best=max(ARMS[1:],key=lambda k:M[k]['mix'].mean());better=lambda k:bool(diff[k].mean()>=.02 and (diff[k]>0).sum()>=7)
  L={k:float(np.mean([r['scores'][phase][k]['mix']['links'] for r in rows])) for k in ARMS};efficient=bool(best!='parent' and diff[best].mean()>=-.005 and (diff[best]>=-.01).sum()>=7 and L['grow']<=.7*L[best]);novel={k:float(np.mean([r['scores'][phase][k]['mix']['novel_water'] for r in rows])) for k in ARMS};recall=sum(r['scores'][phase]['grow']['mix']['return'] for r in rows)
  checks=dict(parent=better('parent'),strong=better(best) or efficient,stable=float((g['stable']-M['parent']['stable']).mean())>=-.01,prior=float((g['prior']-M['parent']['prior']).mean())>=-.01,context=float((g['ctxaction']-M['ctxbase']['ctxaction']).mean())>=-.02,linear=float((g['linearworld']-M['parent']['linearworld']).mean())>=.03,lead=bool(diff['parent'][0]>=0),null=bool(abs(g['null'].mean()-.5)<=.03),novel=novel['grow']-novel['parent']>=.02,recall=recall>=6)
  add={k:float(np.mean([r['addtest'][phase][k]['water'] for r in rows])) for k in ARMS}
  addbrier={k:float(np.mean([r['addtest'][phase][k]['brier'] for r in rows])) for k in ARMS}
  checks.update(additive_nogrowth=add['grow']-add['nogrowctx']>=.03,additive_dense=add['grow']-max(add['dense'],add['densecue'])>=-.015)
  res[phase]=dict(additive=add,additive_brier=addbrier,checks=checks,best=best,efficient=efficient,means={k:{s:float(v[s].mean()*100) for s in CONDS} for k,v in M.items()},deltas={k:[float(v.mean()*100),int((v>0).sum())] for k,v in diff.items()},novel=novel,links=L,recall=recall,cpu={k:float(np.mean([r['scores'][phase][k]['mix']['cpu'] for r in rows])) for k in ARMS})
 checks=dict(additive_target=sum(r['add_target'] for r in rows)>=6,noise=all(sum(r['null'][k]['births']>0 for r in rows)<=1 for k in ('null','biased','lowbias','ctxaction','cueflip')),temp_null=float(np.mean([r['null']['null']['temp_steps'] for r in rows]))/2048<=.05,growth=sum(any(j>=6 for j,w in r['train_ids']) for r in rows)>=6,old=all(r['old_exact'] for r in rows))
 return dict(accept=all(checks.values()) and all(all(v['checks'].values()) for v in res.values()),checks=checks,phases=res)
if __name__=='__main__':
 todo=[i for i in range(8) if not (P/f'row{8701+i}.json').exists()]
 if todo:
  with ProcessPoolExecutor(min(6,len(todo))) as pool:list(pool.map(worker,todo))
 rows=[json.loads((P/f'row{k}.json').read_text()) for k in SEEDS];d=decide(rows);(P/'results.json').write_text(dumps(dict(rows=rows,decision=d)))
 for k in SEEDS:shutil.copyfile(P/f'candidate{k}.json.gz' if d['accept'] else BASE/'T32'/f'accepted{k}.json.gz',P/f'accepted{k}.json.gz')
 print(json.dumps(d,indent=2),flush=True)
