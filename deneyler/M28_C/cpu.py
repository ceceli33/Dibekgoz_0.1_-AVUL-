"""AVUL M28-C. Yerel CPU eğitimi ve ön kayıtlı deneyin tekrarı."""
import argparse,os,shutil,sys,subprocess,json
from hashlib import sha256
from pathlib import Path
from sayim import main as sayim,oku,ROOT,kontrol

def main():
    if not __debug__:raise SystemExit('Python -O kullanmayın.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dizin',type=Path,help='Yeni bir çıktı klasörünün adı')
    cli.add_argument('--ornek',action='store_true',help='Eğitim ve örnek, sınav yok')
    opt=cli.parse_args()
    sayim()
    work=opt.dizin.resolve()
    if work.exists() or any((ROOT/q) in work.parents for q in ('kod','sonuc')):
        raise SystemExit('Var olmayan yeni bir çıktı klasörü seçin. Hiçbir dosyanın üzerine yazılmadı.')
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    work.mkdir(parents=True)
    d=work/'M28'
    shutil.copytree(ROOT/'kod',d,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    def calis(*komut,sessiz=True):
        print('→',*komut,flush=True)
        subprocess.run([sys.executable,'-B',*komut],cwd=d,check=True,stdout=subprocess.DEVNULL if sessiz else None)
    calis('EGIT.py','egitim',sessiz=False)
    shutil.copyfile(d/'egitim/C111.npz',d/'motor/agirlik.npz')
    calis('ornek.py',sessiz=False)
    if opt.ornek:
        print('Örnek tamamlandı. Resmî sınav çalıştırılmadı.')
        return
    calis('tekrar.py','--kaydet')
    for j in (6,9,10,14,15,16,17,18,22):calis(f'uzman/{j:02d}.py')
    calis('SINAV.py','sonuc',sessiz=False)
    calis('uzman/20.py')
    calis('PUAN.py','--kaydet',sessiz=False)
    for j in (23,24,25,26,27,28,29):calis(f'uzman/{j}.py')
    calis('INCELE.py')
    calis('PUAN.py')
    for f in (ROOT/'sonuc').glob('*.json'):
        if f.name=='ham_ozet.json':continue
        hedef=oku(f.name)
        folder='uzman' if f.stem.isnumeric() else 'sonuc' if f.name=='meta.json' else ''
        yeni=json.loads((d/folder/f.name).read_text(encoding='utf-8'))
        if f.name=='14.json':
            for veri in (hedef,yeni):
                for kayit in veri['tohumlar'].values():
                    for kayit2 in kayit['ornekler']:
                        for k in list(kayit2):
                            if k.endswith(('_ms','_tepe_bayt')):del kayit2[k]
        kontrol(yeni==hedef,f.name)
    import numpy as np
    for name,ozetler in oku('ham_ozet.json').items():
        with np.load(d/'sonuc'/name,allow_pickle=False) as z:
            kontrol(set(z.files)==set(ozetler),name)
            for key,ref in ozetler.items():
                a=z[key]
                kontrol([a.dtype.str,list(a.shape),sha256(a.tobytes()).hexdigest()]==ref,name+' '+key)
    print('Tam tekrar geçti. Altı ham dosyanın dizileri, eğitim zinciri, ara kayıtlar, sayımlar, 12 koşul ve ek sınavlar eşleşti.')
if __name__=='__main__':main()
