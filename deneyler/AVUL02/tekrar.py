"""Prepare a fresh offline research run. Only copy 5A code from this checkout."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FIVE = HERE.parent / '5A'
SCRIPTS = ('seri100.py', 'toplam100.py', 'agent100.py', 'scheduler100.py',
           'duyu100.py', 'ilk100.py', 'nerede100.py', 'zaman100.py', 'bag100/gecikme.py', 'gorme100/vision.py', 'ses100/hearing.py', 'ihtiyac100/needs.py')
INPUTS = ('T80.json', 'ag90/ablation80.json', 'hip90/hip90.json')
ENGINE = HERE / 'AVUL02'
EXPECTED = 'c946fc7c8937448c22485ce70110fb80352b5781716ebdbd507df08757160721'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def clone_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open('xb') as f:
        f.write(src.read_bytes())

def verified_states(directory):
    pins = json.loads((HERE / 'giris.json').read_text(encoding='utf-8'))
    records = {}
    for stage in range(20, 40):
        for i, expected in enumerate(pins[f'T{min(stage, 28)}']):
            file = Path(f'T{stage}/accepted{8701+i}.json.gz')
            packed = (directory / file).read_bytes()
            if digest(gzip.decompress(packed)) != expected:
                raise ValueError(f'5A içeriği beklenen tekrarla uyuşmuyor — {file}')
            if stage >= 29 and packed != records[Path('T28') / file.name]:
                raise ValueError(f'T28 geri alımı uyuşmuyor — {file}')
            records[file] = packed
    if len(records) != 160:
        raise ValueError('160 ara kayıt bekleniyor')
    return records

def prepare(directory, out):
    if out.exists():
        raise FileExistsError('Yeni bir çıktı klasörü seçin')
    if not (FIVE / 't40.py').is_file():
        raise FileNotFoundError('Aynı depodaki deneyler/5A klasörü gerekli')
    if digest((ENGINE / 'T80.json').read_bytes()) != EXPECTED:
        raise ValueError('T80 kararı doğrulanamadı. Satır sonlarını da kontrol edin.')
    records = verified_states(directory)
    out.mkdir(parents=True)
    (out / '.gitignore').write_text('*\n', encoding='utf-8')
    work = out / 'AVUL02'
    for file in SCRIPTS:
        clone_file(HERE / file, out / file)
    for src in ENGINE.rglob('*'):
        relative = src.relative_to(ENGINE)
        if src.is_file() and (src.suffix in ('.py', '.c', '.h') or relative.as_posix() in INPUTS):
            clone_file(src, work / relative)
    avul = work / 'core' / 'AVUL_QHM_10_Asama' / 'avul'
    for src in FIVE.glob('*.py'):
        clone_file(src, avul / src.name)
    # The digest checks cover the decompressed content, not gzip metadata.
    # No input directory script is executed or imported.
    for file, raw in records.items():
        target = avul / file
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write(raw)
        if file.parent.name == 'T28':
            clone_file(target, work / 'yedek' / file)
    print('5A • 160 içerik ve T80 kararı doğrulandı', flush=True)

def main():
    ap = argparse.ArgumentParser(description='5A çıktısından T81–T100 yerel tekrarı')
    ap.add_argument('--durum', type=Path, required=True, help='5A reproduce.py --through 40 çıktısı')
    ap.add_argument('--cikti', type=Path, required=True, help='Henüz var olmayan çalışma klasörü')
    ap.add_argument('--isci', default=6, type=int, choices=range(1, 17))
    ap.add_argument('--kur', action='store_true', help='Kurulumu sınar, eğitim başlatmaz')
    a = ap.parse_args()
    if not __debug__ or sys.byteorder != 'little':
        ap.error('Küçük bayt sırası ve etkin Python doğrulamaları gerekir')
    if not shutil.which('gcc'):
        ap.error('GCC bulunamadı')
    out = a.cikti.resolve()
    if out.is_relative_to(HERE) or out.is_relative_to(FIVE) or out.is_relative_to(a.durum.resolve()):
        ap.error('Çıktı klasörünü kaynak ve giriş klasörlerinin dışında seçin')
    prepare(a.durum.resolve(), out)
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
    def run(where, *args):
        subprocess.run([sys.executable, '-B', *args], cwd=where, env=env, check=True)
    work = out / 'AVUL02'
    if a.kur:
        run(work, '-c', 'import avul02 as a; a.backup(); assert all(a.fresh(i)["i"]==i for i in range(8))')
        print('Sekiz başlangıç hazır. Eğitim başlatılmadı.')
        return
    run(work, 'run90.py', 'seri', str(a.isci))
    files = sorted(p for p in work.rglob('*') if p.is_file())
    with (work / 'SHA256SUMS').open('x', encoding='utf-8', newline='\n') as f:
        for p in files:
            f.write(f'{digest(p.read_bytes())}  {p.relative_to(work)}\n')
    run(out, 'seri100.py', 'seri', str(a.isci))
    with (out / 'ozet.json').open('x', encoding='utf-8') as f:
        subprocess.run([sys.executable, '-B', 'toplam100.py'], cwd=out, env=env, check=True, stdout=f)
    print('T81–T100 tamamlandı. Yerel özet', out / 'ozet.json')

if __name__ == '__main__':
    main()
