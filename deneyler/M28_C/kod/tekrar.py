"""Özgün dizine yazmadan 99'dan ve sıfırdan tam tekrar."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys
import EGIT as eg

def dogrula():
    for dosya in ('KILIT','BASLANGIC','DONDU'):eg.check(dosya+'.sha256')
    ref=eg.ROOT/'egitim'
    out={}
    for bas in (99,0):
        with TemporaryDirectory() as tmp:
            klasor=Path(tmp)/'yeni'
            eg.run(klasor,ref if bas else None)
            adlar=[f'T{t}_{s}.npz' for s in eg.SEEDS for t in eg.SAVE if t>bas]+[f'C{s}.npz' for s in eg.SEEDS]
            for ad in adlar:
                if (ref/ad).read_bytes()!=(klasor/ad).read_bytes():raise ValueError(ad)
            if (ref/'turlar.jsonl').read_bytes().splitlines()[bas:]!=(klasor/'turlar.jsonl').read_bytes().splitlines():raise ValueError('zincir')
            out[str(bas)]=dict(kontrol=len(adlar),tur=100-bas)
    out['ok']=True
    return out
if __name__=='__main__':
    r=dogrula()
    print(r)
    if '--kaydet' in sys.argv:(eg.ROOT/'tekrar.json').write_text(json.dumps(r,indent=2)+'\n')
