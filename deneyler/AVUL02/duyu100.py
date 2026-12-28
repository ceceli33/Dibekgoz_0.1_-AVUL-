"""Three visual classes and three sound events. Ground truth stays in the simulator."""
from agent100 import np
from gorme100 import vision as eye
from ses100 import hearing as ear
from ihtiyac100 import needs
from time import process_time
SLICES=[slice(7,13),slice(0,3),slice(3,7)]
AUDIO=[k for k in range(20) if k!=18]
def rng(seed):return np.random.default_rng(seed)
def key(g):return int(g.integers(2**62))
def camera(g,s,c,n,hard=False):
    return eye.decode(eye.encode(eye.render(int(s),int(c),int(n),key(g),hard)))
def sound(g,t,n,hard=False):
    return ear.decode(ear.encode(ear.render(int(t),int(n),key(g),hard)))
def book(x,y):
    return [x[y==k].mean(axis=0).tolist() for k in range(int(y.max())+1)]
def nearest(x,b):return int(((np.asarray(b)-x)**2).sum(axis=1).argmin())
def see(p,rgb):
    z=eye.feature(rgb)
    return tuple(nearest(z[sl],b) for sl,b in zip(SLICES,p['eyes'],strict=True))
def hear(p,wav):return nearest(ear.feature(wav)[AUDIO],p['ears'])
def grid(n=10):return [[s,c,b] for s in range(3) for c in range(3) for b in range(2)]*n
def tones(n=30):return [[a,b] for a in range(3) for b in range(2)]*n
def calibrate(seed):
    g=rng(seed);u=grid();v=tones();g.shuffle(u);g.shuffle(v)
    x=np.stack([eye.feature(camera(g,*t)) for t in u])
    z=np.stack([ear.feature(sound(g,*t))[AUDIO] for t in v])
    p=dict(eyes=[book(x[:,sl],np.array(u)[:,j]) for j,sl in enumerate(SLICES)],
           ears=book(z,np.array(v)[:,0]),needs=needs.init())
    # Disjoint draws. Models cannot see the labels in evaluation.
    vx=np.asarray([see(p,camera(g,*t,True)) for t in u])==u
    ax=np.array([hear(p,sound(g,*t,True)) for t in v])==np.asarray(v)[:,0]
    return p,dict(train_each=len(u),hard_each=len(v),correct=vx.sum(0).tolist(),
                  joint=int(vx.all(axis=1).sum()),sound=int(ax.sum()))
def law(i):
    # The environment uses a one-to-one sound rule. The learner sees no mapping or delay.
    return rng(51489+i).permutation(3).tolist(),1+i%3
def bind(shapes,sounds):
    # Four hypotheses. Same number of observations for each lag.
    counts=np.zeros((4,3,3),dtype=int)
    history=[]
    for s,a in zip(shapes,sounds,strict=True):
        history=[s]+history[:3]
        if len(history)==4:
            for lag,x in enumerate(history):counts[lag,a,x]+=1
    quality=counts.max(2).sum(1)
    lag=int(quality.argmax())
    return dict(counts=counts.tolist(),lag=lag,match=counts[lag].argmax(1).tolist(),
                immediate=counts[0].argmax(1).tolist(),quality=quality.tolist())
def associate(p,i,seed,n=216):
    g=rng(seed);rule,delay=law(i)
    shapes=g.integers(3,size=n+delay).tolist()
    stream=[see(p,camera(g,s,g.integers(3),g.integers(2)))[0] for s in shapes[delay:]]
    waves=[hear(p,sound(g,rule[s],g.integers(2))) for s in shapes[:n]]
    p['binding']=b=bind(stream,waves)
    fake=bind(stream,g.permutation(waves))
    test=g.integers(3,size=180).tolist()
    heard=[hear(p,sound(g,rule[s],g.integers(2),True)) for s in test]
    def score(mapping):return sum(int(mapping[a]==t) for a,t in zip(heard,test))
    return dict(n=n,test=len(test),delay=delay,found=b['lag'],right=score(b['match']),
                instant=score(b['immediate']),shuffled=score(fake['match']),quality=b['quality'])
def translate(p,views,a,ids):
    wanted=None if a is None else p['binding']['match'][a]
    c=[(int(s==wanted),int(h)) for (s,_,_),h in zip(views,ids,strict=True)]
    v=[[2*int(col==0)-1,2*d-1,2*int(s==0)-1] for s,col,d in views]
    return c,v
def scene_rng(i,seed):
    g=rng(seed);rule,_=law(i)
    while True:
        shapes=g.choice(3,2,replace=False).tolist();target=int(g.integers(2))
        labels=[(s,int(g.integers(3)),int(g.integers(2))) for s in shapes]
        a=rule[shapes[target]]
        ids=g.integers(131072,size=2).tolist()
        r=g.random(2).tolist()
        y=[int(g.random()<(.88 if j==target else .12)) for j in (0,1)]
        yield labels,a,ids,r,y,target
def scenes(p,i,seed,n,hard):
    # Environment, sensor noise, feedback and ordering generated independently of actions.
    g=rng(seed+18000000);source=scene_rng(i,seed);rows=[];render=extract=0.
    for k in range(n):
        labels,a,ids,r,y,target=next(source)
        start=process_time()
        rgb=[camera(g,*x,hard) for x in labels];pcm=sound(g,a,labels[target][2],hard)
        middle=process_time()
        views=[see(p,x) for x in rgb];heard=hear(p,pcm)
        end=process_time();render+=middle-start;extract+=end-middle
        rows.append((views,heard,ids,r,y,target))
    return rows,dict(n=n,render=render,extract=extract)
def trials(p,rows,mode,seed):
    assert mode in ('aligned','shuffled','silent')
    audio=[t[1] for t in rows]
    if mode=='shuffled':rng(seed+33400000).shuffle(audio)
    if mode=='silent':audio=[None]*len(rows)
    for (views,_,ids,r,y,target),a in zip(rows,audio,strict=True):
        c,v=translate(p,views,a,ids)
        yield c,v,y,r,target
def feeding(m,i,seed,n=768):
    p=m.perception;b=p['needs'];g=rng(seed+8500000)
    rows,z=scenes(p,i,seed,n,False);hits=rewards=active=tries=0;gain=0.;energy=[]
    for c,v,y,r,target in trials(p,rows,'aligned',seed):
        energy.append(b['energy']);act=needs.choose(b,float(g.random()));result=None
        if act:
            m.g['need']=1.-b['energy']
            j,_,w=m.choose(c,v,r);result=y[j];m.feedback(result)
            tries+=1;hits+=int(j==target);rewards+=result;active+=w
        gain+=needs.feedback(b,act,result)
    return dict(**z,tries=tries,hits=hits,rewards=rewards,wakes=active,gain=gain,
                mean_energy=sum(energy)/n,low=sum(x<.2 for x in energy),
                seek=[needs.probability(dict(b,energy=e)) for e in (.15,.85)])
