"""Sıfırdan ve 99'dan eğitim tekrarını ayrı geçici klasörlerde sına."""
from EGIT import *
from tempfile import TemporaryDirectory
def run_test():
    src=root/'egitim'
    check('DONDU.sha256')
    with TemporaryDirectory() as t:
        info={}
        for name,prev in [('son_tur',src),('sifirdan',None)]:
            d=Path(t)/name;run(d,prev)
            a=(src/'turlar.jsonl').read_bytes()
            if prev:a=a.splitlines(keepends=True)[-1]
            assert a==(d/'turlar.jsonl').read_bytes()
            files=sorted(d.glob('*.npz'))
            for f in files:assert f.read_bytes()==(src/f.name).read_bytes()
            info[name]=dict(esit=True,tur=len(a.splitlines()),dosya=len(files))
        print(info)
        return info
if __name__=='__main__':
    res=run_test()
    if '--kaydet' in sys.argv:(root/'TEKRAR.json').write_text(json.dumps(res,indent=2))
