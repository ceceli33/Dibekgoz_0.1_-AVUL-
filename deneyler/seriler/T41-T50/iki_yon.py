"""Optional post hoc paired red-team test, outside the locked progression.
Holding one opposite sign in a separate reserve costs extra memory.
"""
from ek import h,alg,json,hashlib,ProcessPoolExecutor,get_context
from copy import deepcopy
def parked(s,*args):
    prev=len(s.get('release_log',[]))
    archive=deepcopy(s['archive']) if s['archive'] else []
    dt=alg['release'](s,*args)
    for tick,j,w in s.get('release_log',[])[prev:]:
        rec=next(a for a in archive if a['id']==j and a['w']==w)
        old=s.get('reserve')
        s['reserve']=[j,w,rec['route']]
        if old and old[0]==j and old[1]*w<0 and j not in {k for k,b in s['bank']}:
            assert any(row[1:4]==old for row in s['sleeps'])
            s['bank'].append(old[:2]);s['routes'].append(old[2]);s['mix_w']=[.2,.8]
            s.setdefault('recover',[]).append([tick]+old)
            h.h.cancel_topology(s)
    return dt
def run(i):
    seed=98911001+i
    before=h.world(i,seed,'reverse',8192)
    last=h.world(i,seed+100,'returnworld',8192)
    tape=tuple(v+b[3072:] for v,b in zip(before,last))
    assert all(len(v)==13312 for v in tape)
    target=h.h.targetpair(i)
    rows=[]
    for arm,fn in [('vacate',alg['release']),('reserve',parked)]:
        h.restore_only=fn
        z,x,d,a,obj=h.run(i,tape,'fusion')
        if arm=='vacate':ref=x.copy()
        s=obj['s37'];match=s.get('recover',[])
        # The first different action may occur ONLY after using a backup.
        limit=match[0][0] if match else len(x)
        assert h.np.array_equal(x[:limit],ref[:limit])
        original=next((bd[1:] for bd in z['births'] if bd[1]==target and bd[2]>0 and bd[0]<=3072),None)
        valid=[k[0]-10240 for k in match if k[1:]==original and k[0]>10240 and
               all(tuple(k[1:3]) in ss for ss in a[k[0]-1:])]
        rows.append(dict(seed=seed,arm=arm,first128=float(x[10240:10368,1].mean()),late=float(x[10240:,1].mean()),
                back=valid,events=match,births=z['births'],sleeps=z['sleeps'],cleared=s.get('release_log',[])))
    return rows
if __name__=='__main__':
    h.t.lockcheck()
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as p:rows=[v for vs in p.map(run,range(8)) for v in vs]
    h.t.lockcheck()
    print(json.dumps(rows,indent=1))
