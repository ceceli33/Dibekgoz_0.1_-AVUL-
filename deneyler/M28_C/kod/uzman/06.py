"""M28-C Bağlarca 9 ile kayıt, sıralama ve bozulma denetimi."""
import hashlib,json,sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
K=Path(__file__).resolve().parents[1]
REFERANS={'motor/bag.py':'d3dfb05beb1593e8599aed11743d90be486e1197d4c622935bd55d39c7956a46',
           'bellek.py':'de09b7f5ff94d86619389c7dd6e6aa70de7fc1782d111b407ad9f4678fd05791'}
def kontrol():
    ozet={ad:hashlib.sha256((K/ad).read_bytes()).hexdigest() for ad in REFERANS}
    if ozet!=REFERANS:raise ValueError('M27 kaynaklarıyla fark var')
    sys.path.insert(0,str(K))
    from bellek import tur
    from motor.bag import Net
    h=np.random.default_rng(2806).integers(-128,128,(32,8,5,28),dtype=np.int8)
    h[:,0,0,:2]=(-128,127)
    h[:,6]=h[:,0]
    h[1::2]=h[::2,::-1]
    np.testing.assert_array_equal(tur(h.copy()),h,strict=True)
    m=Net()
    for e in h[0]:m.learn(e)
    with TemporaryDirectory() as dizin:
        p=Path(dizin)/'net.bin'
        m.save(p)
        np.testing.assert_array_equal(Net.load(p).rows(),h[0],strict=True)
        raw=bytearray(p.read_bytes())
        raw[len(raw)//2]^=1
        p.write_bytes(raw)
        try:Net.load(p)
        except ValueError as ex:
            if 'integrity' not in str(ex):raise
        else:raise AssertionError('Tek bit hatası kabul edildi')
    return dict(ok=True,sha256=ozet,dunya=len(h),olay=len(h)*8,uc_degerler=[int(h.min()),int(h.max())],sira_ve_tekrar=True,bayt=len(raw),tek_bit_reddi=True)
if __name__=='__main__':
    try:sonuc=kontrol()
    except Exception as ex:sonuc=dict(ok=False,hata=str(ex))
    metin=json.dumps(sonuc,ensure_ascii=False,indent=2)
    Path(__file__).with_suffix('.json').write_text(metin+'\n',encoding='utf-8')
    print(metin)
    sys.exit(int(not sonuc['ok']))
