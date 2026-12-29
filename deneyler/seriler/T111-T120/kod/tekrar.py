"""T113–T119 ve T120 ek sınamasını tekrarla. Eski toplu sonuçlar değişmez."""
import os,sys
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name]='1'
import json,csv,subprocess
from pathlib import Path
from kos import main as kos,OUT
from yokla import deney
from ornek_uret import main as uret
from kanal import test
K=Path(__file__).resolve().parent

def veri(a):
    return json.loads(a.read_text(encoding='utf8'))

def calis():
    if not __debug__:raise RuntimeError('Denetimler açık olmalı')
    uret()
    kos()
    deney()
    for n in range(113,121):
        v=veri(K.parent/'sonuclar'/f'T{n}.json')
        assert v.pop('stage')==n
        if n==120:
            assert v['ek_sinama']==veri(OUT/'yoklama.json')
            continue
        t=veri(OUT/f't{n}.json')
        if n==113:assert v.pop('kanal')==test()
        if n==119:
            for g in (t,v):
                g.pop('ortanca_us')
                g.pop('cpu_us')
        assert t==v,n
    with (OUT/'kararlar.csv').open() as f:
        r=list(csv.DictReader(f))
    assert len(r)==len({tuple(x[k] for k in ('kok','kanal','hedef','tekrar','baglam')) for x in r})==4000
    for col,n in [('ilk',3994),('baglamsiz',1997),('karisik',1600)]:
        assert sum(x[col]==x['istenen'] for x in r)==n
    print('T113–T119, 4.000 karar ve T120 ek sınaması yeniden üretildi.')
    subprocess.run([sys.executable,'-B',str(K.parent/'dogrula.py')],check=True)

if __name__=='__main__':calis()
