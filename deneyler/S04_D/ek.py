"""Ana eğitim başlatıldıktan sonra, sınavdan önce eklenen iki eşli kontrol."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import json,sys,copy,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from ogren import SEEDS,BATCH,STEPS,LR,init,update,run,batch
from egitim import sha

EXTRA=('paired_long','random_present')

def matched(g,ng,arm):
    # Her iki kopya da mixed ile aynı dünyaları aynı sırada görür.
    prev=copy.deepcopy(g)
    x,q,y=batch(g,BATCH,short=.5)
    if arm=='paired_long':
        xx,q,y=batch(prev,BATCH,short=0.)
        assert np.array_equal(x,xx)
    elif arm=='random_present':
        # Her kaynak, dört hareketten dolayı tam dört kez geçer.
        y=x[:,::3][np.arange(BATCH),ng.integers(x.shape[1]//3,size=BATCH)]
    else:
        raise ValueError(arm)
    return x,q,y

def one_extra(args):
    d,seed,arm=args
    p=init(seed)
    g=np.random.default_rng(104729+seed)
    ng=np.random.default_rng(102557+seed)
    opt={}
    counts=0
    losses=[]
    start=time.process_time()
    for i in range(1,STEPS+1):
        x,q,y=matched(g,ng,arm)
        counts+=int((q<0).sum())
        loss,gr=run(p,x,q,target=y)
        if not np.isfinite(loss): raise ValueError("Sonlu olmayan kayıp")
        if i==1 or i%200==0:losses.append([i,float(loss)])
        update(p,opt,gr,i,LR)
    name=f'{arm}_{seed}'
    file=d/(name+'.npz')
    if file.exists(): raise FileExistsError(file)
    np.savez(file,**p)
    info=dict(tek=counts,cift=STEPS*BATCH-counts,kayip=losses,parametre=sum(a.size for a in p.values()),
              seed=seed,arm=arm,kind='full',cpu_s=round(time.process_time()-start,3),sha256=sha(file))
    (d/(name+'.json')).write_text(json.dumps(info))
    return name

if __name__=='__main__':
    d=Path(sys.argv[1])
    with (d/'ek_kilit.json').open('x') as f:
        json.dump({'ek.py':sha(Path(__file__))},f)
    with ProcessPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv)>2 else 2) as pool:
        for name in pool.map(one_extra,[(d,s,a) for a in EXTRA for s in SEEDS]):
            print(name,'bitti',flush=True)
