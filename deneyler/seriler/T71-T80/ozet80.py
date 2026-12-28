from plan80 import *
from statistics import mean
def rows(k,t,group=None):
    return [x['v'] for x in read(d,k) if x['task']==t and (not group or x['group']==group)]
def avg(rr,a,m):return mean(x[a][m] for x in rr)
def inc(rr,a,m):return mean(100*(x['full'][m]-x[a][m]) for x in rr)
def stats(rr,a,m='water'):
    deltas=[(x['full'][m]-x[a][m])*100 for x in rr]
    paired=[mean(deltas[i::8]) for i in range(8)]
    return round(mean(paired),4),sum(x>0 for x in paired),sum(x==0 for x in paired),[round(x,3) for x in paired]
d=HERE/'sonuclar'
if __name__=='__main__':
    if len(sys.argv)>1:d=Path(sys.argv[1])
    for k in range(74,80):
        if not (d/f'T{k}.json').exists():break
        for t in tests[k]:
            rr=rows(k,t)
            print(k,t,len(rr))
            for a in tests[k][t].split():
                keys='water brier flips cpu changed'.split()
                if t=='window':keys+='before_rate after_rate after_expected postwater first_probe'.split()
                if t in ('returnworld','flash','never','reverse'):keys+='first128 expected128 early after late'.split()
                print(a,' '.join(k+'='+str(round(avg(rr,a,k),5)) for k in keys if k in rr[0][a]))
                if k==79 and t in ('mix','window'):print(stats(rr,a,'water' if t=='mix' else 'after_expected'))
