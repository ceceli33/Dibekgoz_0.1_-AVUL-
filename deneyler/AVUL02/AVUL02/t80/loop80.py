"""Six bounded, interacting drives. No medical interpretation. Pure functions."""
from math import exp
LABELS=('need','boredom','curiosity','focus','confidence','fatigue')
RATE=(.30,.18,.22,.25,.11,.085)
W=((0,0,.06,0,0,.15),
   (-.13,0,0,-.15,.23,-.12),
   (-.20,.35,0,-.05,-.10,-.19),
   (.31,-.17,-.13,0,.18,.08),
   (0,0,-.11,.11,0,-.07),
   (.08,0,.16,-.06,0,0))
BASE=(-1.95,-.85,.85,1.25,-.65,-.55,-1.25)
def clip(x):return max(0.,min(1.,x))
def step(x,u,linked=True):
    a=[v-.5 for v in x]
    return [(1-r)*v+r*clip(h+(sum(k*y for k,y in zip(row,a)) if linked else 0.))
            for v,h,row,r in zip(x,u,W,RATE)]
def init():
    return dict(x=[.5]*5+[0.],b=list(BASE),fast=.25,slow=.25,last=0,reward=.5)
def drive(s,water,gap,stale,age):
    # Signed learning progress. High surprise by itself earns no bonus.
    trend=clip(.5+3*(s['slow']-s['fast']))
    return [1-water/8,stale,.5*age+.5*trend,clip(2*gap+.4*trend),
            clip(.5+1.8*(.25-s['slow'])+.5*gap),float(s['last'])]
def choose(s,u,gap,age,mode):
    x=s['x']=step(s['x'],u,mode!='independent')
    features=[1.]+[v-.5 for v in x]
    logit=sum(k*z for k,z in zip(s['b'],features))-11*gap+.75*(age-.5)
    p=1/(1+exp(-logit))
    return p,features
def learn(s,features,p,flip,y,pred,mode):
    if mode!='frozen':
        scale=.055*(y-s['reward'])*(int(flip)-p)
        s['b']=[anchor+max(-1.5,min(1.5,.9995*(b-anchor)+scale*f))
                for anchor,b,f in zip(BASE,s['b'],features)]
    err=(y-pred)**2
    s['fast']+=.15*(err-s['fast'])
    s['slow']+=.022*(err-s['slow'])
    s['reward']+=.055*(y-s['reward'])
    s['last']=int(flip)
