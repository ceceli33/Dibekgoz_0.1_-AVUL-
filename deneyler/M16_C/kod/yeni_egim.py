"""Exploratory supplement after freeze. Never used by the motor or the verdict.
36 unseen slope directions with a coefficient of magnitude 4. Magnitudes shift."""
from common import *
import inference,itertools,math
def normalize(a):
    v=a.astype(np.int64)-int(a[len(a)//2])
    k=np.flatnonzero(v)
    if not len(k):return None
    return ((v//np.gcd.reduce(abs(v)))*np.sign(v[k[0]])).astype('<i2').tobytes()
def generate():
    z=arr('audit_bank.npz');grid=z['G'].astype(int);bank=z['bank'].astype(int)
    assert np.array_equal(grid[665],np.zeros(3))
    old={normalize(v) for v in bank}
    r=np.random.default_rng(16017240)
    # Balance the axis and sign of the repeated offset, and retain only primitive, new directions.
    rows=[];functions=[]
    for axis in range(3):
        pool=[a for a in itertools.product((-4,-2,-1,1,2,4),repeat=3)
                if abs(a[axis])==4 and sum(abs(x)==4 for x in a)==1 and math.gcd(*a)==1]
        count=0
        for j in r.permutation(len(pool)):
            a=pool[j];h=(-4,4)[count%2];v=grid@a+h;key=normalize(v)
            if key in old:continue
            old.add(key);functions.append((a,h,v));count+=1
            if count==12:break
        assert count==12
    allz=np.vstack([bank]+[v for _,_,v in functions])
    for no,(a,h,v) in enumerate(functions):
        for trial in range(10000):
            idx=r.choice(len(grid),80,replace=False);aa=[idx[:8],idx[8:16]];q=idx[16:]
            if all((((allz[:,u]!=v[u]).sum(1))<3).sum()==1 for u in aa):break
        else:raise ValueError(no)
        for j,u in enumerate(aa):
            obs=np.c_[grid[u],v[u]];bad=obs.copy()
            bad[r.integers(8),3]+=r.choice([-10,10])
            rows.append(dict(rule=no,view=j,coeff=list(a)+[h],obs=obs.tolist(),bad=bad.tolist(),
              q=grid[q].tolist(),gold=v[q].tolist()))
    return rows
def run():
    Path('extra').mkdir(exist_ok=False)
    rows=generate()
    dump(rows,'extra/egim.json')
    target=np.array([v['gold'] for v in rows])
    out={};raw={}
    for n in names:
        out[n]={}
        for mode in ['obs','bad']:
            x=inference.batch(rows,mode);ys=[]
            for s in seeds:
                net,p=model(n,s)
                y=np.concatenate([net.forward(p,x[i:i+256])[0] for i in range(0,len(x),256)]).reshape(-1,64)*12.
                assert np.isfinite(y).all()
                ys.append(y)
            results=np.stack(ys);raw[n+'_'+mode]=results
            z=np.rint(results)==target
            out[n][mode]=dict(correct=z.sum(),N=z.size,pct=z.mean()*100,full=z.all(2).sum())
    np.savez_compressed('extra/egim.npz',**raw)
    dump(out,'extra/sonuc.json')
if __name__=='__main__':run()
