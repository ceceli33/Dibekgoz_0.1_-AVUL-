"""A cheap cue, optional episodic address read, optional full AVUL 0.2.
Everything before a decision is based on current cues, internal state and past outcomes.
"""
from agent100 import Student,initial,old,deepcopy,dot,COST
READ_COST=.003
ARMS=('learn','always','memory','direct','inner','matched','frozen','rule')
def start(i):
    s=initial(i)
    s['selector']=dict(reads=0,cue=[.5,.5],weights=[[0.]*7 for _ in range(2)],
                       random=3623081+121*i,loss=.20,slow=.20)
    return s
class Navigator(Student):
    def __init__(self,s,arm='learn'):
        assert arm in ARMS
        self.arm=arm
        super().__init__(s,{'direct':'memory','matched':'random','inner':'learn'}.get(arm,arm))
        self.outer=deepcopy(s['selector'])
        self.route=None;self.forced=None
    def state(self):
        assert self.route is None and self.forced is None
        return dict(super().state(),selector=deepcopy(self.outer))
    def choose(self,c,v,r):
        assert self.route is None
        o=self.outer;g=self.g;a,b=c[0][0],c[1][0]
        qa,qb=o['cue'][a],o['cue'][b]
        j=int(r[1]<.5) if qa==qb else int(qb>qa)
        top=max(qa,qb);gap=abs(qa-qb)
        x=[1.,top-.5,gap,float(a==b),g['need']-.5,
           max(-1.,min(1.,6*(o['loss']-o['slow']))),float(v[0]==v[1])]
        w=o['weights'];p=.05+.90*old.sig((dot(w[1],x)-dot(w[0],x))/.045)
        if self.arm in ('always','memory','inner'):p=1.
        if self.arm=='direct':p=0.
        if self.arm=='rule':p=float(gap<.22 or x[5]>.18)
        if self.arm=='matched':
            assert self.forced in (0,1,2)
            p=float(self.forced>0);self.rate=float(self.forced==2);self.forced=None
        o['random']=(6364136223846793005*o['random']+1442695040888963407)&((1<<64)-1)
        self.read_p=p
        read=int((o['random']>>11)/9007199254740992.<p)
        if read:
            j,pred,wake=super().choose(c,v,r)
        else:
            pred=top;wake=0;self.last_p=None
        self.route=(read,wake,x,top,c[j][0],pred)
        return j,pred,wake
    def feedback(self,y):
        assert self.route is not None and y in (0,1)
        read,wake,x,base,slot,pred=self.route;o=self.outer;g=self.g
        if read:
            loss=super().feedback(y);o['reads']+=1
        else:
            loss=(pred-y)**2
            g['clock']+=1
            g['need']=min(1.,max(0.,g['need']+.045-.080*y))
        if self.arm=='learn':
            w=o['weights'][read]
            value=(y-base)-.25*(loss-.20)-READ_COST*read-COST*wake
            err=value-dot(w,x)
            rate=.019/(1.+.35*dot(x,x))
            o['weights'][read]=[max(-.45,min(.45,.9997*v+rate*err*z)) for v,z in zip(w,x)]
        o['cue'][slot]+=.06*(y-o['cue'][slot])
        o['loss']+=.13*(loss-o['loss']);o['slow']+=.015*(loss-o['slow'])
        self.route=None
        return loss
