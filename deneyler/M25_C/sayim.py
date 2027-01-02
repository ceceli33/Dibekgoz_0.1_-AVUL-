"""Yayındaki özetleri yeniden sayar. Modeli çalıştırmaz. Yalnız standart kitaplık."""
from hashlib import sha256
import json
from pathlib import Path
from math import isclose

ROOT = Path(__file__).resolve().parent

def oku(ad):
    return json.loads((ROOT/'sonuc'/ad).read_text(encoding='utf-8'))

def dogrula(uygun, aciklama):
    if not uygun:
        raise ValueError(aciklama)

def main():
    liste=(ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for row in liste:
        h, path = row.split('  ',1)
        f=(ROOT/path).resolve()
        dogrula(f.is_relative_to(ROOT) and sha256(f.read_bytes()).hexdigest()==h,path)
    print(f'{len(liste)} dosyanın içeriği doğrulandı.')
    karar=oku('KARAR.json')
    eski=oku('27.json')['seed']
    olcum=oku('olcum.json')
    eylem,olay=oku('22.json'),oku('23.json')
    gizli=oku('25.json')['seed']
    for seed in ('111','222','333'):
        a=eylem[seed]
        b=olay[seed]
        d=olcum[seed]
        dogrula({**a,**b}==karar['sayimlar'][seed],seed+' sayım')
        bakis=2048+a['d_gereksiz']
        dogrula(a['d_gerekli']==2048,seed+' doğru kanal')
        net=100*(a['d_son']-.08*bakis)/4096
        diger=eski[seed]['sayim']
        net0=100*(diger['d_son'][0]-.08*diger['d_okuma'][0])/4096
        dogrula(isclose(net,d['d_net']) and isclose(net0,eski[seed]['d_net']),seed+' net')
        dogrula(b['T3']==round(d['T3']['cift']*5.12),seed+' T3')
        dogrula(len(d['kosul'])==12 and all(d['kosul']),seed+' ölçütler')
        yf=gizli[seed]['ikame']['yanlis_dur']
        dogrula(yf==512 and gizli[seed]['temiz_es']['yanlis_dur']==0,seed+' ikame')
        print(f"C{seed}   M24-C → M25-C   {diger['d_okuma'][0]} → {bakis} ölçüm   {net0:.0f} → {net:.0f} net   T3 {b['T3']}/512   ikamede {yf}/512 yanlış durma")
    dogrula(karar['gecen']==12 and karar['karar']=='KABUL','yerel karar')
    print('Kaydedilen özetler uyumlu. Eğitimi ve sınavları tekrarlamak için cpu.py kullanın.')

if __name__=='__main__':main()
