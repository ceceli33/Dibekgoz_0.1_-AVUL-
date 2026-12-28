"""Automatic finite research chain. Run python -B main.py NEW_RESULTS from this directory."""
from pathlib import Path
import sys, os, hashlib, subprocess, tempfile, json, time, multiprocessing, platform
from concurrent.futures import ProcessPoolExecutor
from statistics import mean
assert __debug__
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
root=HERE/'avul'
out=Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=False)
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE/'QHM110'))
tmp=tempfile.TemporaryDirectory()
sys.argv=['run.py',str(root),str(Path(tmp.name)/'scratch')]
import run as q
from run import t,np,ct
normal=q.L
s=(q.HERE/'bridge.c').read_text()
for a,b in [('int pos,','int ones[5]; int pos,'),('s->loss[r]=0;', 's->ones[r]=0;s->loss[r]=0;'),('s->loss[r]+=','s->ones[r]+=y;s->loss[r]+='),('s->path=-1;int best=0;','int n1=0;for(int i=0;i<5;i++)n1+=s->ones[i];double flat=n1*(80-n1)/80.;if(loss>flat)loss=flat; s->path=-1;int best=0;')]:
 assert s.count(a)==1
 s=s.replace(a,b)
f=Path(tmp.name)/'guard.c';f.write_text(s)
subprocess.run(['gcc','-I',str(q.HERE),'-std=c11','-O2','-Wall','-Wextra','-Werror','-fPIC','-shared',str(f),'-o',str(f.with_suffix('.so'))],check=True)
guard=ct.CDLL(str(f.with_suffix('.so')))
for k in ['init','score','route','learn']:
 a=getattr(normal,k);b=getattr(guard,k);b.argtypes=a.argtypes;b.restype=a.restype
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 t.lockcheck()
 for i in range(8):
  assert len({hashfile(root/f'T{j}'/f'accepted{8701+i}.json.gz') for j in range(28,41)})==1
 return {str(p.relative_to(HERE)):hashfile(p) for p in [*sorted(root.glob('*.py')),*sorted(root.glob('T[234]?/accepted*.json.gz')),*sorted(root.glob('T40/row*.json')), *sorted((HERE/'QHM110').glob('*.*')), HERE/'PLAN.md', HERE/'main.py']}
def audit(i):return [q.original(i),q.audit(i)]
def pilot(args):
 st,j,task,i=args
 seed=95100001+10000*st+j*100+i;n=2048 if task in ('mix','weakadditive') else 1024
 tape=t.m.env(i,seed,n,task)[0];d=t.direct_modes(i)[1];v={}
 for a in (['base','vote','sum'] if st==3 else ['base','vote','guard']):
  q.L=guard if a=='guard' else normal
  X,_,_,z=q.play(d,tape,'vote' if a=='guard' else a)
  if a=='base':ref=X[:,0].copy()
  v[a]={**z,'changed':float(np.mean(ref!=X[:,0]))}
 q.L=normal
 return dict(seed=seed,i=i,task=task,n=n,v=v)
def work(fn,jobs):
 with ProcessPoolExecutor(6,mp_context=multiprocessing.get_context('fork')) as pool:return list(pool.map(fn,jobs))
def write(n,d):
 assert snap==check()
 if n>=5:assert frozen==hashfile(HERE/'hybrid.py')
 p=out/f'S{n:02}.json'
 prev=hashfile(out/f'S{n-1:02}.json') if n>1 else None
 data=dict(stage=n,previous=prev,t28_unchanged=True,elapsed_s=round(time.monotonic()-tick,3),data=d)
 p.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1)+'\n')
 print('AVUL',n,hashfile(p)[:12],data['elapsed_s'],flush=True)
if __name__=='__main__':
 tick=time.monotonic();snap=check()
 write(1,dict(inputs=snap,python=platform.python_version(),numpy=np.__version__,probe=q.probe(),guard_bytes=guard.nbytes()))
 write(2,work(audit,range(8)))
 for st,tasks in [(3,['mix']),(4,['biased','lowbias','null','weakadditive'])]:
  write(st,work(pilot,[(st,j,k,i) for j,k in enumerate(tasks) for i in range(8)]))
 # Freeze the second module before its first run. It cannot change during S05–S10.
 limit=time.monotonic()+1800
 while not (HERE/'hybrid.py').exists():
  assert time.monotonic()<limit
  time.sleep(1)
 frozen=hashfile(HERE/'hybrid.py')
 (out/'hybrid.sha256').write_text(frozen+'  hybrid.py\n')
 import hybrid
 hybrid.execute(work,write)
 assert check()==snap
 print('DONE',flush=True)
