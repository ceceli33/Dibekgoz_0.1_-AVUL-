"""Offline audit, no private inputs."""
from statistics import mean
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def code():
    src='guven.py motor.py gate.c red70.py yaniltma.py zincir70.py karar70.py PLAN70.md T60.json'
    return hashlib.sha256(''.join(sha(root/p) for p in src.split()).encode()).hexdigest()
def read(d,k):return json.loads((d/f'T{k}.json').read_text())['data']
def decide(d):
    decisions={}
    def gate(n,x,ok):decisions[n]={'value':x,'pass':bool(ok)}
    def rows(g,t):
        r=[z['v'] for z in read(d,67 if g=='D' else 69) if z['group']==g and z['task']==t]
        assert len(r)==8
        return r
    def delta(r,b,k):return mean(100*(x['trust'][k]-x[b][k]) for x in r)
    for task in ('prior','stable'):
        v=delta(rows('D',task),'base','water');gate(task,v,v>=-1)
    for g in 'AB':
        r=rows(g,'returnworld')
        for a in ('strict','constant','fusion','keep'):
            v=delta(r,a,'first128');gate(g+'_first_'+a,v,v>0 if a=='constant' else v>=(1 if a=='strict' else -1))
        v=sum(x['trust']['early'] for x in r);gate(g+'_early',v,v>=6)
        r=rows(g,'never')
        v=sum(x['trust']['opened']>0 for x in r);gate(g+'_absent',v,v<=1)
        v=100*mean(x['trust']['rank_gap']/5120 for x in r)
        gate(g+'_temporary_pct',v,v<=1)
        v-=100*mean(x['constant']['rank_gap']/5120 for x in r)
        gate(g+'_vs_constant',v,v<0)
        for t in ('flash','shortreverse'):
            r=rows(g,t);v=sum(x['trust']['after']>0 for x in r);gate(g+'_'+t,v,v<=1)
            v=delta(r,'strict','tail');gate(g+'_'+t+'_tail',v,v>=-1)
        for a in ('strict','fusion'):
            v=delta(rows(g,'reverse'),a,'late');gate(g+'_reverse_'+a,v,v>=(-1 if a=='strict' else 2))
        r=rows(g,'mix')
        v=sum(x['trust']['water']+.01>=max(x[a]['water'] for a in ['base','fixed']) for x in r)
        gate(g+'_mix',v,v>=7)
        v=mean(x['trust']['cpu'] for x in r)/mean(x['strict']['cpu'] for x in r)
        gate(g+'_cpu',v,v<=1.20)
    return dict(checks=decisions,passed=sum(g['pass'] for g in decisions.values()),total=len(decisions),accepted='T28')
def audit(d):
    if not __debug__:raise RuntimeError('enable assertions')
    prev=sha(root/'T60.json')
    count=steps=0
    for k in range(61,71):
        p=d/f'T{k}.json';r=json.loads(p.read_text())
        assert r['previous']==prev and r['code']==code() and r['stage']==k and r['t28_ok']
        prev=sha(p)
        if k in range(63,70):
            for g,t in sorted({(x['group'],x['task']) for x in r['data']}):
                records=[x for x in r['data'] if (x['group'],x['task'])==(g,t)]
                assert sorted(x['i'] for x in records)==list(range(8))
                idx=dict(mix=2,prior=3,stable=4,biased=5,weakadditive=6).get(t,0)
                for x in records:
                    assert x['seed']==126000001+k*100000+10000*'DAB'.index(g)+100*idx+x['i']
                    assert x['v'].keys()==records[0]['v'].keys()
                    for m in x['v'].values():
                        assert 0<=m['water']<=1 and 0<=m['brier']<=1 and m['cpu']>0
                        if 'rank_gap' in m:assert 0<=m['rank_gap']<=m['offer_gap']<=5120
                        count+=1;steps+=x['n']
    result=decide(d);assert r['data']==result
    print(count,steps,prev);print(json.dumps(result,indent=1))
if __name__=='__main__':audit(Path(sys.argv[1]) if len(sys.argv)>1 else root/'sonuclar')
