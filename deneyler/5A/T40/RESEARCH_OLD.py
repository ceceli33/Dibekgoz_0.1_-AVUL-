"""Fresh T40 frozen old-task audit. No writes outside T40/RESEARCH*."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from nursery import Baby,Tape,TEST,SEEDS,compute_views,read_state,dumps,CORE,CORE_SHA
from core import FrozenCore
import t19,t28
import numpy as np,json,gzip,hashlib,math,time
MODES=('T00','T19','CURRENT_T28','TITAN')
N=512
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def nrng(seed,tag):return np.random.default_rng(np.random.SeedSequence([seed,tag]))
def get(mode,k):
 if mode=='T00':a=Baby.restore(read_state(ROOT/f'T00/seed{k}.json.gz')['dynamic'])
 elif mode=='T19':a=t19.Agent.restore(read_state(ROOT/f'T19/accepted{k}.json.gz'))
 elif mode=='CURRENT_T28':
  p=ROOT/f'T39/accepted{k}.json.gz';assert p.read_bytes()==(ROOT/f'T28/accepted{k}.json.gz').read_bytes()
  a=t28.Agent.restore(read_state(p))
 else:a=Baby(k,'direct_titan')
 a.reset();return a
def one(mode,k,v,seed,scene,assay,water):
 a=get(mode,k);initial=dumps(a.state())
 baby=mode in ('T00','TITAN')
 tape=Tape(seed,scene,N);lottery=nrng(seed,41).random((N,2));forced=nrng(seed,42).integers(0,2,N)
 rows=[];st=time.process_time()
 for t,w in enumerate(water):
  w=int(w)
  if baby:a.water=w+1
  else:a.b.water=w+1
  if assay=='policy':
   d=a.choose(v,lottery[t]) if baby else a.choose([None,None],lottery[t])
  elif baby:
   j=int(forced[t]);x=a.features(j,w,v[w]);p=a.predict(j,x);d=(j,p,x,w)
  else:
   j=int(forced[t]);p,x,z=a.score(j,w,None);d=(j,p,x,w,z,None)
  j=int(d[0]);p=float(d[1]);assert d[3]==w
  post=tape.apply(t,j,w);y=int(post>w)
  if baby:o=a.observe(d,post,False);assert o[0]==y
  else:o=a.observe(d,y,False);assert o[2]==y
  rows.append([j,p,y,(p-y)**2,-math.log(max(1e-12,p if y else 1-p))])
 cpu=time.process_time()-st;a.reset();assert dumps(a.state())==initial,(mode,k,seed,scene,assay)
 return np.array(rows),cpu
def size(k,mode):
 if mode=='T00':d=read_state(ROOT/f'T00/seed{k}.json.gz')['dynamic'];m=d['model'];b=len(m['v']);params=sum(len(x) for x in m['w'])+len(m['v'])+1; bank=None; path=None
 elif mode in ('T19','CURRENT_T28'):
  p=ROOT/f'{"T19" if mode=="T19" else "T39"}/accepted{k}.json.gz';d=read_state(p);m=d['base']['baby']['model'];b=len(m['v']);params=d['params'];bank=(len(d['s28']['base'])+len(d['s28']['bank'])) if 's28' in d else None;path=p
 else:d=get(mode,k).state();params=0;b=0;bank=None;path=None
 x=dumps(d).encode();return dict(raw_bytes=len(x),gzip_bytes=len(gzip.compress(x,compresslevel=6,mtime=0)),actual_file_bytes=path.stat().st_size if path else None,params_proxy=params,tanh_units=b,s28_base_bank_scalars=bank)
def statuses():
 rows=[]
 for n in range(41):
  t=f'T{n:02}';p=ROOT/t/'results.json';d=json.loads(p.read_text())
  if n==0:val='SETUP_NOT_ACCEPTED'
  elif n==1:val='ACCEPT' if d['accept'] else 'REJECT'
  elif n==2:val='ACCEPT' if d['accepted'] else 'REJECT'
  else:val='ACCEPT' if d['decision']['accept'] else 'REJECT'
  rows.append(dict(round=t,decision=val,source_sha256=h(p)))
 return rows
def main():
 assert h(CORE)==CORE_SHA
 core=FrozenCore(CORE);views=compute_views();out={'core':dict(params=core.param_count,bytes=CORE.stat().st_size,sha=CORE_SHA),'roots':[],'statuses':statuses()}
 for i,k in enumerate(SEEDS):
  r={'root':k,'sizes':{m:size(k,m) for m in MODES},'cases':{}}
  for name,seed,wat in [('fixed',94050001+i,np.full(N,4)),('varied',94051001+i,nrng(94051001+i,43).integers(0,9,N))]:
   res={};r['cases'][name]=res
   for assay in ('policy','common'):
    rr={};res[assay]=rr
    for scene in TEST:
     rd={};ar={};rr[scene]=rd
     for mode in MODES:
      a,dt=one(mode,k,views,seed,scene,assay,wat);ar[mode]=a
      rd[mode]=dict(brier=float(a[:,3].mean()),logloss=float(a[:,4].mean()),reward=float(a[:,2].mean()) if assay=='policy' else None,
         cpu=dt,trace=hashlib.sha256(a.tobytes()).hexdigest())
     assert np.array_equal(ar['T19'],ar['CURRENT_T28']), (k,name,assay,scene)
     if assay=='common':assert all(np.array_equal(ar['T00'][:,[0,2]],b[:,[0,2]]) for b in ar.values())
   print(k,name,'done',flush=True)
  out['roots'].append(r)
 (P/'RESEARCH_OLD_RAW.json').write_text(json.dumps(out,indent=2))
 for name in ('fixed','varied'):
  for assay in ('policy','common'):
   print(name,assay)
   for m in MODES:
    root=[r['cases'][name][assay] for r in out['roots']]
    fields=('reward','brier','logloss','cpu') if assay=='policy' else ('brier','logloss','cpu')
    print(m,{f:round(float(np.mean([s[scene][m][f] for s in root for scene in TEST[:3]])),6) for f in fields},
      'coin',np.mean([s['coin'][m]['brier'] for s in root]),'scene',[(scene,round(float(np.mean([s[scene][m]['reward' if assay=='policy' else 'brier'] for s in root])),6)) for scene in TEST])
 print('sizes',{m:{key:round(float(np.mean([r['sizes'][m][key] for r in out['roots'] if r['sizes'][m][key] is not None])),2) for key in ['raw_bytes','gzip_bytes','params_proxy','tanh_units']} for m in MODES})
 print('decisions',[(x['round'],x['decision']) for x in out['statuses']])
if __name__=='__main__':main()
