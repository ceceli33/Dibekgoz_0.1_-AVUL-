"""T56 sonrası ek kontrol. Aynı dünyada, gerçek saklama anının tam durumunu bellekte karşılaştır."""
import os,sys,json,copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import motor as m
def check(row):
    i=row['i'];seed=row['seed'];assert seed==117600001+i
    a=m.H.world(i,seed,'reverse',8192)
    b=m.H.world(i,seed+100,'returnworld',8192)
    tape=tuple(list(x)+list(y[3072:]) for x,y in zip(a,b))
    target=m.h.targetpair(i)
    old=m.nap;history=[];stored={}
    def monitor(s,*args):
        n=len(s['sleeps']);k=len(s['wakes'])
        delta=old(s,*args)
        for t,j,w,r,*_ in s['sleeps'][n:]:
            item=next(a for a in s['archive'] if a['id']==j and a['sleep_tick']==t)
            stored[m.key(j,w)]=(t,r,copy.deepcopy(item['main']))
            if j==target:history.append([t,'sleep',int(w>0),None])
        for t,j,w,r,st,when,recalled,num in s['wakes'][k:]:
            name=m.key(j,w);saved=None
            if recalled:
                saved,route,ch=stored[name]
                assert ch==s['children'][name] and ch['w']==w and num==ch['n'] and r==route
            if j==target:history.append([t,'recall' if recalled else 'new',int(w>0),saved])
        return delta
    m.nap=monitor
    try:z,A,O=m.run(i,tape,'strict')
    finally:m.nap=old
    prev=row['v']['strict']
    for name in ['water','brier','motion','child_reloads','updates','sidehits']:assert z[name]==prev[name]
    valid=any(t>10240 and kind=='recall' and pos and 3072<saved<=5120 and
         any(5120<r[0]<=8192 and r[1]=='new' and not r[2] for r in history) and
         not any(r[0]>t and r[1]=='sleep' for r in history) for t,kind,pos,saved in history)
    return dict(i=i,timeline=history,initial_child_after_second_change=bool(valid),identity_gate=prev['triple'])
if __name__=='__main__':
    if not __debug__:raise SystemExit('No -O')
    rows=json.loads((Path(sys.argv[1])/'T56.json').read_text())['data']
    assert len(rows)==8
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as ex:
        data=list(ex.map(check,rows))
    with Path(sys.argv[2]).open('x') as f:json.dump(data,f,indent=1)
