from common import *
from predict import encode
def batch(d,k):return np.concatenate([encode(np.array(r[k]),np.array(r['q'])) for r in d])
def compute(kind,n,s,d):
    net,p=model(n,s,'time30' if kind=='timed' else 'runs')
    out={}
    for k in (['obs','bad'] if kind=='timed' else ['obs','bad','distractor']):
        x=batch(d,k)
        y=np.concatenate([net.forward(p,x[i:i+256])[0] for i in range(0,len(x),256)])
        assert np.isfinite(y).all() and y.shape==(len(x),1)
        out[k]=(y*12.).reshape(len(d),64)
    return out
def worker(kind,n,s):
    out=compute(kind,n,s,data('yeni.jsonl'))
    f=f'raw/{kind}_{n}_{s}.npz'
    np.savez_compressed(f,**out)
    return sha(f)
if __name__=='__main__':print(worker(sys.argv[1],sys.argv[2],int(sys.argv[3])))
