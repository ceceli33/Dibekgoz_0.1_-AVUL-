"""Yayındaki dosya ve özet denetimi. Yalnız Python standart kitaplığı."""
from hashlib import sha256
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def kontrol(ok,ad):
    if not ok:raise ValueError('Denetim başarısız. '+ad)
def oku(ad):
    return json.loads((ROOT/'sonuc'/ad).read_text(encoding='utf-8'))
def main():
    liste=(ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for satir in liste:
        h,ad=satir.split('  ',1)
        f=(ROOT/ad).resolve()
        kontrol(f.is_relative_to(ROOT) and sha256(f.read_bytes()).hexdigest()==h,ad)
    print(len(liste),'dosya doğrulandı.')
    sonuc=oku('KARAR.json')
    ayri=oku('20.json')
    meta=oku('meta.json')
    kontrol(meta['ok'] and meta['cakisma']==meta['egitimde_2_6_9']==0,'eğitim ve sınav ayrımı')
    kontrol(sonuc['karar']=='KABUL' and sonuc['gecen']==12 and len(sonuc['kosul'])==12 and all(sonuc['kosul']),'kabul')
    kaynak=sum(f.stat().st_size for f in (ROOT/'kod/motor').glob('*.py'))
    boyut=oku('14.json')['tohumlar']
    for s in ('111','222','333'):
        model='C'+s
        sayilar=[]
        for k in 'AB':
            v=sonuc['sonuclar'][k+s]
            t=ayri[k+s]
            kontrol(t==v['sayim'] and len(v['kosul'])==12 and all(v['kosul']),k+s)
            kontrol(t['eylem']==[256]*11 and t['cizim'][:7]==[256]*7,k+s+' açık sahneler')
            sayilar.append(t)
        b=boyut[model]
        toplam=kaynak+b['agirlik_bayt']+b['durum_bayt']
        kontrol(toplam==b['toplam_bayt']==74630 and b['parametre']==506,'boyut')
        ilk=sum(t['cizim'][0] for t in sayilar)
        cift=sum(t['ikiz'] for t in sayilar)
        olcek=oku('25.json')['sonuc']['0.5'][model]['cizim']
        yon=oku('27.json')['sonuc'][model]['yon_uyum']
        kontrol((ilk,cift,olcek,yon)==(512,512 if s=='222' else 511,0,440),model)
        print(f'{model}  4+2 {ilk}/512 | iki son çizim {cift}/512 | yarım ölçek {olcek}/128 | yön {yon}/440')
    print('Özetler tutarlı. Sıfırdan tekrar için python -B cpu.py tam')
if __name__=='__main__':main()
