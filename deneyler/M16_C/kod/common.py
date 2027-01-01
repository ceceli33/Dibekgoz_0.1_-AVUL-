from pathlib import Path
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np, hashlib,time,json,sys,importlib,subprocess
names=['m16','once16','always16','g4','m14','transform','m15']
seeds=[111,222,333]
jobs=[(n,s) for n in names for s in seeds]
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def dump(x,f):
    p=Path(f);q=p.with_suffix('.tmp')
    q.write_text(json.dumps(x,ensure_ascii=False,indent=1,allow_nan=False,default=lambda a:a.tolist()))
    q.replace(p)
def load(f):return json.loads(Path(f).read_text())
def data(f):return [json.loads(l) for l in Path(f).read_text().splitlines()]
def arr(f):
    with np.load(f,allow_pickle=False) as z:return dict(z)
def model(n,s,which='runs'):
    return importlib.import_module(n),arr(f'{which}/{n}_{s}/final.npz')
def command(args):
    o=subprocess.run([sys.executable,'-B',*map(str,args)],capture_output=True,text=True)
    if o.returncode:raise RuntimeError(o.stdout+o.stderr)
    return o.stdout.strip()
