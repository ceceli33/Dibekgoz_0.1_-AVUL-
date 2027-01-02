"""AVUL M25-C · Hiçbir model dosyası indirmeden tek dizinde yerel tekrar."""
from pathlib import Path
import argparse
import json
import hashlib
import os
import sys
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1')
def call(where,*args,quiet=False):
    print('→',where.name,*args,flush=True)
    subprocess.run([sys.executable,'-B',*args],cwd=where,check=True,
                   stdout=subprocess.DEVNULL if quiet else None)
def read(f):
    return json.loads(f.read_text(encoding='utf-8'))
def same(a,b):
    if read(a)!=read(b): raise ValueError(f'Özgün sayım ile fark var. {a.name}')
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument('dizin',type=Path,help='Yeni ve boş bir çalışma dizininin adı')
    opt.add_argument('--ornek',action='store_true',help='Yalnız M25-C eğitimi ve iki örnek karar')
    args=opt.parse_args()
    if not __debug__:raise SystemExit('Python -O etkin olmamalı')
    if (HERE/'SHA256SUMS').exists():call(HERE,'sayim.py')
    work=args.dizin.resolve()
    if work.exists():raise SystemExit('Yeni bir dizin adı verin. Mevcut dosyalara dokunulmadı.')
    if any(x in work.parents for x in (HERE/'kod',HERE/'temel',HERE/'sonuc')):
        raise SystemExit('Çıktı dizinini kaynak klasörlerinin dışında oluşturun.')
    work.mkdir(parents=True)
    dst=work/'M25'
    shutil.copytree(HERE/'kod',dst)
    ref=HERE/'sonuc'
    keys=read(ref/'kayit.json')
    if not args.ornek:
        for name in ('m22','m24'):
            stage=work/name
            shutil.copytree(HERE/'temel'/name,stage)
            shutil.copyfile(HERE/'temel/hazirla.py',stage/'hazirla.py')
            (stage/'motor').mkdir()
            for k in ('bag.py','__init__.py'):
                shutil.copyfile(dst/'eski'/k,stage/'motor'/k)
            if name=='m22':
                shutil.move(stage/'ag.py',stage/'motor/ag.py')
            else:
                for k in ('ag.py','sahne.py'):
                    shutil.copyfile(dst/'eski'/k,stage/('motor' if k=='ag.py' else '.')/k)
                (stage/'ref').mkdir()
                for s in (111,222,333):
                    f='V%d.npz'%s
                    if sha(work/'m22'/f)!=keys['M22/egitim/'+f]:
                        raise SystemExit('M22-V özeti farklı. Python ve NumPy sürümünü, CPU ve BLAS ortamını inceleyin.')
                    shutil.copyfile(work/'m22'/f,stage/'ref'/f)
            call(stage,'hazirla.py')
        for s in (111,222,333):
            f='C%d.npz'%s
            shutil.copyfile(work/'m24'/f,dst/'eski'/f)
        call(dst,'EGIT.py','egitim')
    else:
        # Bu yolda kıyas ağırlıkları yok. Özgün train() fonksiyonu yalnız C111 için çalışır.
        call(dst,'-c',"import EGIT as e; s=e.init(111)\nfor t in range(1,101): s=e.train(t,s)[0]\ne.np.savez('motor/agirlik.npz',**s[0])")
        call(dst,'ornek.py')
        print('Örnek tamam. Bu kısa yol resmî sınavı çalıştırmaz.')
        return
    shutil.copyfile(dst/'egitim/C111.npz',dst/'motor/agirlik.npz')
    call(dst,'ornek.py')
    call(dst,'tekrar.py','--kaydet')
    for k in [12,16,18,21]:
        call(dst,f'uzman/{k}.py',quiet=True)
    call(dst,'SINAV.py','sonuc')
    call(dst,'PUAN.py','sonuc')
    for k in [22,23,24,25,27,28,29]:
        call(dst,f'uzman/{k}.py',quiet=True)
        same(dst/f'uzman/{k}.json',ref/f'{k}.json')
    call(dst,'KARAR.py',quiet=True)
    call(dst,'DOGRULA.py')
    same(dst/'KARAR.json',ref/'KARAR.json')
    same(dst/'sonuc/olcum.json',ref/'olcum.json')
    for k,h in keys.items():
        if k.startswith('M25/') and sha(work/k)!=h:
            raise ValueError('Özgün kayıtla bayt farkı '+k)
    print('Ağırlıklar, 100 turluk zincir, ham tahminler, ek tanılar ve özetler doğrulandı.')
if __name__=='__main__': main()
