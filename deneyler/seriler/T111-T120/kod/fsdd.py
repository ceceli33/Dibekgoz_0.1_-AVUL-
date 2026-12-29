"""Jakobovski ve katkıcıları, FSDD v1.0.10 (CC BY-SA 4.0).
https://github.com/Jakobovski/free-spoken-digit-dataset
https://creativecommons.org/licenses/by-sa/4.0/
"""
import hashlib, os, tempfile, urllib.request, zipfile
from pathlib import Path

REV = 'd6938f9bf1545aa66d8489fc9f1385a7abd64282'
URL = 'https://codeload.github.com/Jakobovski/free-spoken-digit-dataset/zip/' + REV
# Kamuya açık sürümdeki 1.920 WAV için sıralı "ad,Git nesnesi" listesinin özeti.
EXPECTED = '781a9fc4ffd69e07a683d23766b014736b63bd2fbf63dd1b644d443a6e7b4a0a'

def git_blob(data):
    return hashlib.sha1(b'blob %d\x00'%len(data)+data).hexdigest()

def sources():
    names = []
    for p in ('george','jackson','lucas','nicolas','theo','yweweler'):
        start = [7,39]
        if p not in ('george','nicolas'): start += [15,23]
        if p not in ('jackson','theo'): start += [31]
        names += [f'{j}_{p}_{i}.wav' for j in range(10) for a in start for i in range(a,a+8)]
    return sorted(names)

def verify(dest,names):
    pairs = []
    for name in names:
        p = dest/name
        if not p.is_file() or p.stat().st_size > 1048576:
            raise ValueError('FSDD dosyası eksik veya boyut sınırını aşıyor '+name)
        pairs.append(name+','+git_blob(p.read_bytes()))
    if hashlib.sha256('\n'.join(pairs).encode()).hexdigest() != EXPECTED:
        raise ValueError('FSDD kaynağı sabit sürümle eşleşmiyor')

def recordings():
    source = os.environ.get('FSDD_RECORDINGS')
    dest = (Path(source).expanduser() if source else Path.home()/'.cache'/'baglarca'/REV/'recordings').resolve()
    names = sources()
    if not source and any(not (dest/name).is_file() for name in names):
        print('FSDD v1.0.10 (CC BY-SA 4.0) kaynağı GitHub üzerinden alınıyor.',flush=True)
        with tempfile.TemporaryFile() as f, tempfile.TemporaryDirectory() as tmp:
            with urllib.request.urlopen(URL,timeout=120) as stream:
                while block:=stream.read(1024*1024):
                    if f.tell()+len(block)>128*1024*1024:raise ValueError('Arşiv boyutu')
                    f.write(block)
            f.seek(0)
            with zipfile.ZipFile(f) as z:
                for name in names:
                    item=z.getinfo('free-spoken-digit-dataset-'+REV+'/recordings/'+name)
                    if item.file_size>1048576:raise ValueError('WAV boyutu')
                    (Path(tmp)/name).write_bytes(z.read(item))
            verify(Path(tmp),names)
            dest.mkdir(parents=True,exist_ok=True)
            for name in names:
                if not (dest/name).exists():
                    with (dest/name).open('xb') as out:
                        out.write((Path(tmp)/name).read_bytes())
    verify(dest,names)
    return dest

if __name__=='__main__':print('1.920 WAV doğrulandı' if recordings() else '')
