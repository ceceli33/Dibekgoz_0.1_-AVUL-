"""Shape, rollback and 16-bit support audit. No rollout or test seeds."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t19 as t
from collections import Counter
from copy import deepcopy
import numpy as np
def merge(src):
 pool=deepcopy(src);counts=[1]*len(pool)
 while True:
  pairs=[((a[0]^b[0]).bit_count(),i,j) for i,a in enumerate(pool) for j,b in enumerate(pool) if i<j and (a[0]^b[0]).bit_count()<=3 and a[3]*b[3]>0]
  if not pairs:break
  _,i,j=min(pairs)
  a=pool[i];b=pool.pop(j);counts[i]+=counts.pop(j)
  a[1]=list(map(sum,zip(a[1],b[1])))
  for idx,n in enumerate(a[1]):
   if n>0:a[0]|=1<<idx
   elif n<0:a[0]&=~(1<<idx)
  for k in (2,3):a[k]+=b[k]
 return pool,counts
def fc(m):
 return sum(map(len,m['w']))+len(m['v'])+1
def size(d):return len(t.dumps(d).encode())
def one(s):
 def read(k):return t.read_state(t.BASE/f'T{k:02d}/accepted{s}.json.gz')
 first=t.read_state(t.BASE/f'T00/seed{s}.json.gz')['dynamic']
 a=read(19);b=read(16);bank=t.read_state(t.P/f'bank{s}.json.gz')
 assert b==read(17)==read(18) and a==bank['grow'] and t.Agent.restore(a).state()==a
 old=a['cells'][:a['orig']];new=a['cells'][a['orig']:]
 assert b['cells']==old==bank['parent']['cells']
 assert first['core']==a['base']['baby']['core']==t.CORE_SHA
 before,after=a['back17'];joined,counts=merge(before)
 assert joined==after and len(before)-len(joined)==a['merge17']
 assert not Counter(map(t.dumps,new))-Counter(map(t.dumps,after))
 assert sum(c[2] for c in before)==sum(c[2] for c in after)
 def multiplicity(cells):
  d=np.array([q[0] for q in cells])
  D=pops[d[:,None]^allbits]
  return (D<=2).any(0),D.argmin(0)
 m,_=multiplicity(old);n,k=multiplicity(new)
 assert set(k[n&~m])==set(range(len(new)))
 a15=sum(bool(q) for q in a['w15'])
 total=fc(a['base']['baby']['model'])+sum(len(w)+1 for w,v in a['nodes'])+sum(len(a[k]) for k in ('links','route','coef','store','w16'))+1+sum(bool(q) for q in a['w12'])+a15+17*len(a['cells'])
 assert total==a['params'] and a['params']-17*len(new)==b['params']
 selected=[counts[after.index(row)] for row in new]
 return [s,fc(first['model']),size(first),len(old),len(before),a['merge17'],len(after)-len(new),len(new),sum(z>1 for z in selected),sum(z-1 for z in selected),m.sum(),n.sum(),(m&n).sum(),total,a15,size(a),(t.P/f'accepted{s}.json.gz').stat().st_size]
if __name__=='__main__':
 assert __debug__ and t.x.prev.sha(t.CORE)==t.CORE_SHA
 pops=np.array([j.bit_count() for j in range(65536)]);allbits=np.arange(65536)
 A=np.array([one(i) for i in range(8701,8709)])
 print("id p0 bytes0 old raw merge discard new keptMerged linksSaved oldSupport newSupport overlap p19 bypass15 bytes19 gz19")
 for r in A:print(*r)
 print("sum",*A.sum(0))
