"""Fixed before the series. No dependency on the learner for auditing."""
from pathlib import Path
import json,hashlib,sys
from statistics import mean
HERE=Path(__file__).resolve().parent
TRAIN={82:('mix',2048,'base02'),83:('returnworld',8192,'static'),84:('window',2048,'full'),85:('reverse',8192,'full'),86:('triple',2048,'deep'),87:('mix',2048,'full')}
TASKS={'mix':2048,'stable':1024,'prior':1024,'window':2048,'returnworld':8192,'null':1024,'flash':8192,'reverse':8192,'triple':2048}
ELIGIBLE=('full','deep','fixed','nomotive','simple')
DEV=('mix','window','stable','triple')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def code():
    paths=[HERE/s for s in ('plan90.py','avul02.py','qhm_live.c','run90.py','hiz90/fast90.py','hip90/hip90.json','ag90/ablation80.json','T80.json')]
    for sub in ('qhm100','core','t80','yedek'):
        paths.extend(sorted(f for f in (HERE/sub).rglob('*') if f.is_file() and f.suffix in ('.h','.py','.gz','.c')))
    return hashlib.sha256(''.join(str(f.relative_to(HERE))+sha(f) for f in paths).encode()).hexdigest()
def seed(k,i,t,g=0):return 289100001+k*100000+g*10000+100*list(TASKS).index(t)+i
def read(d,k):return json.loads((d/f'T{k}.json').read_text())['data']
def choose_dev(rows):
    # Only these modes are eligible; every one retains the T28 and T70 memory paths.
    def score(a):
        r=[x['v'][a] for x in rows]
        return mean(z['water']-.12*z['brier'] for z in r)
    scores={a:score(a) for a in ELIGIBLE}
    return dict(mode=max(ELIGIBLE,key=score),scores=scores)
def arms(k,t,m):
    if k==88:return list(ELIGIBLE)+['noaddress','noneural','static']
    a=['chosen','legacy_max','legacy','full']
    if t in ('mix','prior','stable'):a+=['T28']
    if t in ('mix','window','triple'):a+=['cold','simple','noaddress','noneural']
    if t=='mix':a+=['fixed','deep']
    return a
def groups(k):
    if k==88:return [(0,t) for t in DEV]
    return [(g,t) for g in (1,2) for t in TASKS if g==1 or t not in ('flash','reverse')]
def rows(d,k):return read(d,k)['rows']
def evaluate(rr):
    g={}
    def check(key,x,target):g[key]=dict(value=x,target=target,ok=x>=target)
    for group in (1,2):
        def pull(t):return [x['v'] for x in rr if x['group']==group and x['task']==t]
        def delta(t,a,m='water'):return 100*mean(v['chosen'][m]-v[a][m] for v in pull(t))
        label='AB'[group-1]+'_'
        check(label+'mix_vs_T28',delta('mix','T28'),1.)
        check(label+'wins_vs_T28',sum(v['chosen']['water']>v['T28']['water'] for v in pull('mix')),6)
        for t in ('prior','stable'):check(label+t+'_vs_T28',delta(t,'T28'),-1.)
        for t in ('mix','window','triple'):check(label+t+'_vs_max',delta(t,'legacy_max'),-1.)
        check(label+'return_vs_max',delta('returnworld','legacy_max','early'),-1.5)
        check(label+'return_long_vs_max',delta('returnworld','legacy_max','late'),-1.)
        check(label+'null',-abs(100*mean(v['chosen']['water'] for v in pull('null'))-50),-3.)
        check(label+'brier_vs_max',-delta('mix','legacy_max','brier')/100,-.005)
    # Do not rewrite weights to chase these checks. Performance is a separate line.
    return dict(gates=g,passed=sum(x['ok'] for x in g.values()),total=len(g),qualified=all(x['ok'] for x in g.values()))
def audit(d):
    assert __debug__
    chain=sha(HERE/'T80.json');assert chain=='c946fc7c8937448c22485ce70110fb80352b5781716ebdbd507df08757160721'
    codehash=code();count=0;steps=0
    for k in range(81,91):
        p=d/f'T{k}.json';r=json.loads(p.read_text())
        assert r['stage']==k and r['previous']==chain and r['code']==codehash and r['backup_ok']
        chain=sha(p);data=r['data']
        if k==81:
            assert len(data['checks'])==8 and all(all(x.values()) for x in data['checks'])
            prev=data['out']
        elif k in TRAIN:
            assert data['in']==prev and data['task']==TRAIN[k][0]
            prev=data['out'];count+=8;steps+=TRAIN[k][1]*8
            for i,z in enumerate(data['train']):
                assert z['seed']==seed(k,i,TRAIN[k][0]) and z['ticks']==sum(n for j,(t,n,a) in TRAIN.items() if j<=k)
        elif k in (88,89):
            assert data['in']==prev
            expect=[(g,t,i) for g,t in groups(k) for i in range(8)]
            for x,(grp,t,i) in zip(data['rows'],expect,strict=True):
                assert (x['group'],x['task'],x['i'])==(grp,t,i) and x['seed']==seed(k,i,t,grp)
                assert sorted(x['v'])==sorted(arms(k,t,data['mode']))
                for z in x['v'].values():assert 0<=z['water']<=1 and 0<=z['brier']<=1 and z['cpu']>0
                count+=x['runs'];steps+=x['runs']*TASKS[t]
            if k==88:
                pick=choose_dev(data['rows']);assert pick['mode']==data['mode'] and pick['scores']==data['scores']
            else:assert data['mode']==pick['mode']
        else:
            assert data['in']==prev and data['mode']==pick['mode'] and data['decision']==evaluate(rows(d,89))
            assert data['resume']==8
        if 'out' in data:
            assert len(data['out'])==8
            for i,z in enumerate(data['out']):assert sha(d/f'M{k}'/f'{i}.json.gz')==z
    print('T81–90 OK',steps,count,chain,data['mode'],data['decision']['passed'],data['decision']['total'])
if __name__=='__main__':audit(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'seri')
