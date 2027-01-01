"""Extra CPU control. Seven independently initialized models, alternating on one logical core.
The Adam schedule follows the fraction of the same 30s budget spent, not the step count.
Only training uses a clock. No model has access to time.
"""
from common import *
import math,time,fit
class Trial:
    def __init__(self,n,s):
        self.net=importlib.import_module(n); self.p=self.net.init(s)
        self.z={k:np.zeros_like(w) for k,w in self.p.items()}
        self.v={k:np.zeros_like(w) for k,w in self.p.items()}
        self.samples=fit.samples(s);self.t=0;self.cpu=0.
        self.sha=hashlib.sha256();self.checks={}
        self.root=Path('time30')/f'{n}_{s}'
        self.root.mkdir(parents=True,exist_ok=True)
    def chunk(self,limit):
        start=time.process_time()
        while self.cpu+time.process_time()-start<limit:
            self.t+=1;t=self.t
            x,y=next(self.samples)
            self.sha.update(x.tobytes());self.sha.update(y.tobytes())
            if t%200==0:self.checks[t]=self.sha.hexdigest()
            a,c=self.net.forward(self.p,x,True)
            grad=self.net.backward(self.p,c,(a-y)*(2./64.))
            norm=math.sqrt(sum(float((u*u).sum()) for u in grad.values()))
            if not math.isfinite(norm):raise ValueError('diverged')
            clip=1./max(1.,norm)
            f=min(1.,(self.cpu+time.process_time()-start)/30)
            lr=.0015*min(1.,8*f)*(.08+.92*.5*(1+math.cos(math.pi*f)))
            rate=lr*math.sqrt(1-.999**t)/(1-.9**t)
            for k,w in self.p.items():
                d=grad[k]*clip
                self.z[k]*=.9;self.z[k]+=.1*d
                self.v[k]*=.999;self.v[k]+=.001*d*d
                w-=rate*self.z[k]/(np.sqrt(self.v[k])+1e-8*math.sqrt(1-.999**t))
        self.cpu+=time.process_time()-start
    def save(self):
        assert self.cpu<30.5
        np.savez(self.root/'final.npz',**self.p)
        info=dict(cpu=self.cpu,t=self.t,checks=self.checks,sha256=self.sha.hexdigest())
        dump(info,self.root/'log.json');print(self.root,self.t,self.cpu,flush=True)

if __name__=='__main__':
    if hasattr(os,'sched_setaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    for j,s in enumerate(seeds):
        if len(sys.argv)>1 and s!=int(sys.argv[1]):continue
        trials=[Trial(n,s) for n in names]
        for i in range(1,31):
            k=(i+j)%len(names)
            for m in trials[k:]+trials[:k]:m.chunk(i)
        for m in trials:
            for other in trials:
                assert all(m.checks[k]==other.checks[k] for k in m.checks.keys()&other.checks.keys())
            m.save()
