"""Locked candidate vs fixed/linear-interaction controls on independent seed block."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t25 as t
from concurrent.futures import ProcessPoolExecutor
ARMS=('grow','parent','fixedmatch','poly','ablate')
def one(i):
 k=8701+i;candidate=t.read_state(t.P/f'candidate{k}.json.gz');bank=t.read_state(t.P/f'bank{k}.json.gz');origin=t.read_state(t.BASE/'T24'/f'accepted{k}.json.gz')
 assert candidate['model25']==bank['models']['grow'];assert candidate['cells']==origin['cells'];assert t.Agent.restore(candidate).state()==candidate
 assert (t.P/f'accepted{k}.json.gz').read_bytes()==(t.BASE/'T24'/f'accepted{k}.json.gz').read_bytes()
 out={}
 for arm in ARMS:
  m=bank['models'][arm];out[arm]={}
  for j,kind in enumerate(t.CONDS):
   a,z=t.run(candidate,m,i,92230001+i+j*100,kind,2048)
   if arm=='grow' and kind=='novel':
    assert t.np.array_equal(a,t.run(candidate,m,i,92230001+i+j*100,kind,2048,cut=True)[0]);assert t.np.array_equal(a,t.run(candidate,m,i,92230001+i+j*100,kind,2048,mirror=True)[0]);assert t.np.array_equal(a,t.run(candidate,m,i,92230001+i+j*100,kind,2048,change=a[:,0].astype(int))[0])
   out[arm][kind]=z
 return out
if __name__=='__main__':
 indices=list(map(int,sys.argv[1:])) or list(range(8))
 with ProcessPoolExecutor(min(4,len(indices))) as pool:r=list(pool.map(one,indices))
 for i,d in zip(indices,r):(t.P/f'audit{i+8701}.json').write_text(t.dumps(d))
 print('verified',indices,flush=True)
