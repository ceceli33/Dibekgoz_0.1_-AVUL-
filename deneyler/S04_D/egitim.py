"""Eğitim dosyalarını yerel ve yeni bir dizine yazar. Sınav ayrı süreçtedir."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import sys,json,hashlib,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from ogren import train,SEEDS,ARMS

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def one(args):
    d,seed,arm=args
    start=time.process_time()
    p,kind,stats=train(seed,arm)
    name=f'{arm}_{seed}'
    file=d/(name+'.npz')
    np.savez(file,**p)
    stats.update(seed=seed,arm=arm,kind=kind,cpu_s=round(time.process_time()-start,3),sha256=sha(file))
    (d/(name+'.json')).write_text(json.dumps(stats,ensure_ascii=False))
    return name

if __name__=='__main__':
    d=Path(sys.argv[1])
    d.mkdir(parents=True,exist_ok=False)
    files=['merkez.py','dunya.py','ogren.py','egitim.py','PLAN.md']
    (d/'kilit.json').write_text(json.dumps({f:sha(Path(__file__).with_name(f)) for f in files},indent=2))
    with ProcessPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv)>2 else 2) as pool:
        for name in pool.map(one,[(d,s,a) for a in ARMS for s in SEEDS]):
            print(name,'bitti',flush=True)
