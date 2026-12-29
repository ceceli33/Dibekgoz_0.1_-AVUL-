"""T110 sonrası işlem hattı. Yalnız adayları belirsiz seslerde ek kayma ölçümü."""
from zihin import *
from ortam import scene
from hizalama import slide
from time import process_time_ns
from statistics import median
import argparse

def batch(b,x,v,mode):
    j,X=inputs(x,b.bank)
    # İlk ölçümleri sakla. Yalnız seçilen sesleri yeniden kodla.
    ids=np.arange(len(x)) if mode=='three' else np.where((X[:,0]>.18)&(X[:,0]<.35))[0]
    if mode=='plain':ids=np.empty(0,dtype=int)
    if len(ids):
        q=x[ids]
        u,Y=inputs(np.concatenate([slide(q,-32),slide(q,32)]),b.bank)
        k=np.arange(len(ids))
        take=k+len(ids)*(Y[k+len(ids),0]<Y[k,0])
        ok=(Y[take,0]<.235)&(X[ids,0]-Y[take,0]>.05)
        X[ids[ok]]=Y[take[ok]]
        j[ids[ok]]=u[take[ok]]
    p,g=b.gate.scores(X)
    accept=np.where(abs(p[:,0]-p[:,2])<.35,b.table[voltage(p,X)],p[:,0]>p[:,2])
    out=np.where(accept,b.av[j],-1)
    request=[]
    for t,score in enumerate(g):
        if len(request)<(t+1)//4 and score>b.threshold:request.append(t)
    if request:out[request]=visual(v[request],b.bank)
    return out,len(request),len(ids)

def go(f):
    rows=[]
    methods=['plain','three','select']
    for i in range(8):
        b=Brain(read(f/'M110'/f'{i}.json.gz'))
        fixed=code(b.state())
        a,v,y,_=scene(streams(i),5026135+i,512)
        r=np.random.default_rng(92431380+i)
        shifts=r.integers(-48,49,len(a))
        x=a.copy()
        for d in np.unique(shifts):
            m=shifts==d
            x[m]=slide(a[m],d)
        row={}
        for mode in methods:
            out,n,h=batch(b,x,v,mode)
            if mode=='plain':
                answer,count=b.decide(x,lambda ii:v[ii],budget=[0,0])
                assert np.array_equal(answer,out) and count==n
            if mode=='three':
                from hizalama import align
                answer,count=b.decide(align(x,b.bank),lambda ii:v[ii],budget=[0,0])
                assert np.array_equal(answer,out) and count==n
            row[mode]=dict(n=len(a),hit=int(((y>=0)&(out==y)).sum()),correct=int((y==out).sum()),
                false=int(((y<0)&(out>=0)).sum()),extra=n,align=h)
        samples={m:[] for m in methods}
        for j in range(6):
            for m in methods[::1 if (i+j)%2==0 else -1]:
                t=process_time_ns()
                batch(b,x,v,m)
                samples[m].append((process_time_ns()-t)/512000)
        for m in methods:row[m]['cpu_us']=median(samples[m])
        assert fixed==code(b.state())
        rows.append(row)
    total={m:{k:(median if k=='cpu_us' else sum)(r[m][k] for r in rows) for k in rows[0][m]} for m in methods}
    return dict(total=total,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    result=go(a.folder)
    print(result['total'])
    with a.output.open('x') as file:json.dump(result,file,indent=2)
