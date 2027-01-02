"""Eğitim ve sınav işlemlerini geçici alanda doğrula. Arşivi değiştirmez."""
import sys
if not __debug__:raise SystemExit('Doğrulamayı -O olmadan çalıştırın.')
from EGIT import check,root,np,Path,json,sys,seeds
from KARAR import karar,independent
from PUAN import evaluate
from tempfile import TemporaryDirectory
from tekrar import run_test

def main():
    if (root/'DOSYALAR.sha256').exists():check('DOSYALAR.sha256')
    ref=root/'sonuc'
    result=karar(ref)
    assert result==json.loads((root/'KARAR.json').read_text())
    print('Ayrı sayımlar ve kilitler doğrulandı.',result['karar'],result['gecen'],'/12',flush=True)
    if '--tam' not in sys.argv:return
    from SINAV import run
    a=run_test()
    assert a==json.loads((root/'TEKRAR.json').read_text())
    with TemporaryDirectory() as td:
        path=Path(td)/'sinav'
        run(path)
        for k in ['dunyalar',*[f'ham{s}' for s in seeds]]:
            with np.load(path/(k+'.npz'),allow_pickle=False) as x,np.load(ref/(k+'.npz'),allow_pickle=False) as y:
                assert set(x.files)==set(y.files)
                for j in x.files:np.testing.assert_array_equal(x[j],y[j],strict=True,err_msg=k+' '+j)
        assert (path/'meta.json').read_bytes()==(ref/'meta.json').read_bytes()
        assert evaluate(path)==json.loads((ref/'olcum.json').read_text())
        assert result['sayimlar']==independent(path)
        print('Tam tekrar geçti. Tüm durumlar, ilk ve son çıktılar, tekli denetimler ve ölçümler eşleşti.')
if __name__=='__main__':main()
