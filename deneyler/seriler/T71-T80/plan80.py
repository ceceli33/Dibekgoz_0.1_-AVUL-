"""Fixed before the ten-stage run. Also verifies the delivered data without T70."""
import json,hashlib,sys
from pathlib import Path
from statistics import mean
HERE=Path(__file__).resolve().parent
T70HASH='754ed8d9a811426ce93051ec89d177e677bbd78995fbb44ad6da41fe15948353'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lock():return {p:sha(HERE/p) for p in 'loop80.py adapter80.py plan80.py chain80.py m71/loop_audit.py'.split()}
all7='T70 greedy gap independent frozen full random'
core='T70 greedy gap full'
short='T70 greedy full'
tests={74:{'mix':all7.replace(' random','')+' fixed base'},75:{t:short+' base' for t in ('prior','stable')},
       76:{'null':core,'biased':core,'window':all7},77:{'returnworld':core},
       78:{'never':short,'flash':short,'reverse':short},
       79:{'mix':all7+' base fixed','window':all7,'prior':short,'stable':short,'returnworld':core}}
shapes={'mix':(1,2048),'window':(2,2048),'null':(3,1024),'biased':(4,1024),'prior':(5,1024),'stable':(6,1024),
        'returnworld':(7,8192),'reverse':(7,8192),'never':(7,8192),'flash':(7,8192)}
def specs(k):
    for group in ('AB' if k==79 else 'D'):
        for t,a in tests[k].items():
            index,n=shapes[t]
            for i in range(8):
                seed=161000001+k*100000+'DAB'.index(group)*10000+index*100+i
                yield group,t,i,seed,n,a.split()
def read(d,k):return json.loads((d/f'T{k}.json').read_text())['data']
def decide(d):
    r=read(d,79);gates={}
    def check(key,x,target,minimum=True):
        gates[key]=dict(value=x,target=target,sign='>=' if minimum else '<=',ok=x>=target if minimum else x<=target)
    for group in 'AB':
        def vals(t,a,m):return [z['v'][a][m] for z in r if z['group']==group and z['task']==t]
        def delta(t,a,m):return 100*(mean(vals(t,'full',m))-mean(vals(t,a,m)))
        for t,m in [('mix','water'),('window','after_expected')]:
            for a in ('T70','greedy','gap','random','independent','frozen'):
                check(group+'_'+t+'_'+a,delta(t,a,m),.1 if a in ('independent','frozen') else .3)
            check(group+'_'+t+'_wins',sum(x>y for x,y in zip(vals(t,'full',m),vals(t,'greedy',m))),6)
        for a in ('base','fixed'):check(group+'_mix_'+a,delta('mix',a,'water'),-1.)
        for t in ('prior','stable'):check(group+'_'+t,delta(t,'T70','water'),-1.)
        check(group+'_return',delta('returnworld','T70','first128'),-1.)
        check(group+'_early',sum(vals('returnworld','full','early')),6)
        check(group+'_brier',delta('mix','greedy','brier')/100,.003,False)
        check(group+'_cpu',mean(vals('mix','full','cpu'))/mean(vals('mix','greedy','cpu')),1.25,False)
        check(group+'_cost',max(vals('mix','full','statebytes')),1024,False)
    for t in ['flash','never']:
        check(t,sum(x['v']['full']['after']>0 for x in read(d,78) if x['task']==t),1,False)
    n=sum(z['ok'] for z in gates.values())
    return dict(checks=gates,passed=n,total=len(gates),candidate=bool(n==len(gates)),accepted='T28')
def audit(d):
    assert __debug__
    prev=T70HASH;steps=cases=0
    for k in range(71,81):
        p=d/f'T{k}.json';r=json.loads(p.read_text());assert r['stage']==k and r['previous']==prev and r['code']==lock() and r['t28_ok']
        prev=sha(p)
        if k in tests:
            for (group,t,i,seed,n,arms),v in zip(specs(k),r['data'],strict=True):
                assert (group,t,i,seed,n)==tuple(v[a] for a in ('group','task','i','seed','n')) and sorted(arms)==sorted(v['v'])
                for a,z in v['v'].items():
                    assert 0<=z['water']<=1 and 0<=z['brier']<=1 and z['cpu']>0
                    if a=='greedy':assert not z['flips']
                    if a=='T70':assert z['flips']==n//16
                    if a=='random':assert abs(z['mean_p']-rate(d))<1e-10
                    steps+=n;cases+=1
    assert decide(d)==r['data']
    print('T71–T80 OK',steps,cases,prev,r['data']['passed'],r['data']['total'])
def rate(d):return mean(x['v']['full']['flips']/x['n'] for x in read(d,74))
if __name__=='__main__':audit(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'sonuclar')
