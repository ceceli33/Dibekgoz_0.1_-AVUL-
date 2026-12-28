import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t26 as m
import t25 as t
import json
from concurrent.futures import ProcessPoolExecutor

def one(i):
 k=8701+i;bank=m.read_state(m.P/f'bank{k}.json.gz');a=m.read_state(m.P/f'accepted{k}.json.gz');g=bank['models']['grow'];s=92280001+i
 def shifted(i,seed,n,kind):
  c,v,y,r=m.world(i,seed,n,kind);return c,m.np.roll(m.np.array(v),1,axis=-1).tolist(),y,r
 t.world=m.world
 native,normal=t.run(a,g,i,s,'novel',n=1024)
 t.world=shifted
 _,shift=t.run(a,g,i,s,'novel',n=1024)
 t.world=m.world
 _,p=t.run(a,bank['pruned_model'],i,s+100,'linear',n=1024)
 _,f=t.run(a,bank['prune_full'],i,s+100,'linear',n=1024)
 assert m.np.array_equal(native,t.run(a,bank['prior'],i,s,'novel',n=1024)[0]);assert m.Agent.restore(a).state()==a
 return dict(normal=normal,shift=shift,pruned=p,full=f)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:r=list(p.map(one,range(8)))
 (m.P/'red_result.json').write_text(m.dumps(r));print({k:{v:sum(x[k][v] for x in r)/8 for v in ['water','brier']} for k in r[0]})
