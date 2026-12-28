"""Post-hoc inspection of sensory skill preservation. No writes to students."""
from seri100 import *
def variant(i):
    seed_=827691750+i
    early=load(path(ROOT/'seri',96,i));late=load(path(ROOT/'seri',100,i))
    assert early['perception']==late['perception']
    t=early['model']['extra']['table']
    states={'before':early,'after':late}
    for name in ('cue','table','cue_table','gates','gates_cue_table','deep_and_table'):
        s=deepcopy(late)
        if name.startswith('gates'):
            for field in ('selector','gate'):s[field]['weights']=deepcopy(early[field]['weights'])
        if 'cue' in name:s['selector']['cue']=early['selector']['cue'][:]
        if 'table' in name:s['model']['extra']['table']=deepcopy(t)
        if name=='deep_and_table':
            s['model']=deepcopy(early['model'])
            s['gate']['active']=early['gate']['active']
        states[name]=s
    p=late['perception']
    rows,_=sense.scenes(p,i,seed_,192,True)
    test=list(sense.trials(p,rows,'aligned',seed_))
    results={}
    for name,s in states.items():
        hits=0;by_route=[[0,0] for _ in range(3)]
        gen=sense.rng(seed_+240000)
        for c,v,_,r,target in test:
            m=Navigator(s)
            m.g['random']=int(gen.integers(2**63))
            m.outer['random']=int(gen.integers(2**63))
            j,pr,w=m.choose(c,v,r)
            slot=by_route[m.route[0]+w]
            slot[0]+=int(j==target);slot[1]+=1
            hits+=int(j==target)
        results[name]=dict(hits=hits,by_route=by_route)
    # Identical trials, but now decisions can adapt after receiving each selected reward.
    tape=list(zip(*test))
    for name in ('before','after'):
        _,A,_=play(states[name],tape[:4])
        results[name]['online_32']=(A[:,0]==tape[4]).reshape(-1,32).sum(1).tolist()
    return dict(seed=seed_,i=i,n=len(test),results=results,perception_unchanged=True)
if __name__=='__main__':
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as pool:
        rr=list(pool.map(variant,range(8)))
        diag=json.loads((ROOT/'ilk100.json').read_text())
        for i,x in enumerate(rr):assert x['results']['after']['hits']==diag[i]['aligned']['learn']['hits']
        print(json.dumps(rr,sort_keys=True,indent=1))
