import hashlib,json,sys
from pathlib import Path
from statistics import mean
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def sources():
    root=Path(__file__).resolve().parent
    files='PLAN.md motor.py gate.c zincir.py karar.py red60/test.py uyku/check.c uyku/run.py uyku/engine.h uyku/extra/stream100.h'.split()
    return hashlib.sha256(''.join(hashfile(root/f) for f in files).encode()).hexdigest()
def decide(out):
    read=lambda k:json.loads((out/f'T{k}.json').read_text())['data']
    gates={};metrics={}
    def rows(k,g,t):
        r=[x['v'] for x in read(k) if x['group']==g and x['task']==t]
        assert len(r)==8
        return r
    def test(name,x,ok):
        metrics[name]=x;gates[name]=bool(ok)
    def diff(r,a,b,m='water'):return mean((x[a][m]-x[b][m])*100 for x in r)
    for t in ('prior','stable'):
        x=diff(rows(58,'D',t),'strict','base');test(t,x,x>=-1)
    for g in 'AB':
        r=rows(59,g,'returnworld')
        x=sum(s['strict']['early'] for s in r);test(g+'_early',x,x>=6)
        for a in ('fusion','keep'):
            x=diff(r,'strict',a,'first128');test(g+'_first_'+a,x,x>=-1)
        x=sum(s['strict']['any_alarm']>0 for s in rows(59,g,'never'));test(g+'_false',x,x<=1)
        x=diff(rows(59,g,'reverse'),'strict','fusion','late');test(g+'_reverse',x,x>=2)
        r=rows(59,g,'mix')
        x=sum(s['strict']['water']+.01>=max(s[a]['water'] for a in ['base','fixed']) for s in r)
        test(g+'_mix',x,x>=7)
        x=mean(s['strict']['cpu'] for s in r)/mean(s['fusion']['cpu'] for s in r)
        test(g+'_cpu',x,x<=1.2)
    return dict(gates=gates,measured=metrics,all_pass=all(gates.values()),accepted='T28')
if __name__=='__main__':
    out=Path(sys.argv[1]);prev=None
    if not __debug__:raise SystemExit('No -O')
    for i in range(51,61):
        f=out/f'T{i}.json';x=json.loads(f.read_text())
        assert x['stage']==i and x['previous']==prev and x['t28_ok'] and x['code']==sources()
        prev=hashfile(f)
    assert x['data']==decide(out)
    print(json.dumps(x['data'],indent=1))
