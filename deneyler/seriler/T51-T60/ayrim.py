"""Karar değişmez. T59 ters akışlarında hangi parça fark yarattı?"""
import sys,json
from pathlib import Path
from zincir import job,ProcessPoolExecutor,get_context
def extra(ref):
    i=ref['i'];g=ref['group']
    r=job((59,'DAB'.index(g),i,'reverse',['strict','one','noside','off','sum']))
    assert r['seed']==ref['seed']
    for k,v in ref['v']['strict'].items():
        if k!='cpu':assert v==r['v']['strict'][k]
    return dict(i=i,group=g,seed=r['seed'],late={a:z['late'] for a,z in r['v'].items()})
if __name__=='__main__':
    rows=json.loads((Path(sys.argv[1])/'T59.json').read_text())['data']
    with ProcessPoolExecutor(7,mp_context=get_context('fork')) as pool:
        out=list(pool.map(extra,[r for r in rows if r['task']=='reverse']))
    with Path(sys.argv[2]).open('x') as f:json.dump(out,f,indent=1)
    for a in out[0]['late']:
        print(a,100*sum(r['late'][a] for r in out)/16)
