"""M28-C. Bağlarca 9'un iki okuyucusunu aynı kayıtlarla karşılaştır."""
import json,sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motor.bag import Net,SIZE
from motor.hafiza import VerimliNet

def kontrol():
    h=np.random.default_rng(280115).integers(-128,128,(64,8,5,28),dtype=np.int8)
    h[:,0,0,:2]=[-128,127]
    h[:,5]=h[:,0]
    h[::4,1]=-128
    h[::4,3]=127
    h[1::2]=h[::2,::-1]
    red=0
    siniflar=(Net,VerimliNet)
    with TemporaryDirectory() as dizin:
        dosya=Path(dizin)/'kayit.bin'
        for i,gecmis in enumerate(h):
            kopyalar=[]
            for sinif in siniflar:
                ag=sinif()
                for olay in gecmis:ag.learn(olay.copy())
                np.testing.assert_array_equal(ag.rows(),gecmis,strict=True)
                ag.save(dosya)
                ham=dosya.read_bytes()
                if len(ham)!=SIZE:raise ValueError('Kayıt boyutu değişti')
                kopyalar.append(ham)
                for okuyucu in siniflar:
                    yeni=okuyucu.load(dosya)
                    if type(yeni) is not okuyucu:raise TypeError('Okuyucu sınıfı değişti')
                    np.testing.assert_array_equal(yeni.rows(),gecmis,strict=True)
                    if yeni.dump()!=ham:raise ValueError('Yüklenen kaydın baytları değişti')
            if kopyalar[0]!=kopyalar[1]:raise ValueError('Kayıtlar farklı')
            bozuk=bytearray(ham)
            bozuk[i*(SIZE-1)//63]^=1<<(i%8)
            dosya.write_bytes(bozuk)
            for okuyucu in siniflar:
                try:okuyucu.load(dosya)
                except ValueError as hata:
                    if 'integrity' not in str(hata):raise
                    red+=1
                else:raise AssertionError('Bozuk kayıt kabul edildi')
    return dict(ok=True,dunya=len(h),olay=len(h)*8,uc_degerler=[int(h.min()),int(h.max())],
                bayt=SIZE,ayni_kayit=len(h),capraz_yukleme=4*len(h),sira_ve_tekrar=True,tek_bit_reddi=red)

if __name__=='__main__':
    try:sonuc=kontrol()
    except Exception as hata:sonuc=dict(ok=False,hata=str(hata))
    metin=json.dumps(sonuc,ensure_ascii=False,indent=2)
    Path(__file__).with_suffix('.json').write_text(metin+'\n',encoding='utf-8')
    print(metin)
    sys.exit(int(not sonuc['ok']))
