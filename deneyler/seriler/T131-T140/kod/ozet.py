"""Yerelde üretilen kayıtları ayıklar. Çıktı yalnız toplu sayılardır."""
from pathlib import Path
from collections import Counter
import json

def ozetler(root):
    def oku(k):
        return json.loads((root/(k+'.json')).read_text(encoding='utf-8'))
    g=oku('guven')
    q=g['kor']['toplam']
    d={}
    for n in (132,133):
        b={t:{a:{k:x for k,x in r.items() if k!='araliklar'} for a,r in s.items()}
           for t,s in q.items() if (t=='duragan_son512')==(n==132)}
        d[n]=dict(ayri_baslangic=16,olcum=b,kosullar={k:v for k,v in g['kosullar'].items()
                   if k.startswith('T'+str(n))},gecti=g['T'+str(n)])
    d[132]['denetim']={k:g['denetim'][k] for k in ('bayt','bozuk_red','gecersiz_girdi_red','devam')}
    o=oku('ortak')['sinama']
    d[134]=dict(ayri_baslangic=16,olcum=o['T134'],degisim=o['degisim'],gecti=o['gecti134'])
    d[135]=dict(ayri_baslangic=16,olcum={t:{k:v for k,v in z.items() if k!='farklar'}
                     for t,z in o['T135'].items()},gecti=o['gecti135'])
    ge=oku('gecici')
    d[136]=dict(olcum=ge['t136'])
    d[137]=dict(olcum={k:v for k,v in ge['t137'].items() if k!='tohum'},
                ek_rekabet=ge['ek_rekabet']['alternatif_yuva'])
    for n in (138,139,140):
        x=oku('t'+str(n))
        d[n]={k:x[k] for k in ['toplam','kosul','boy_min','boy_max','reset_testi','gecis','uygun']}
        d[n]['baslangic']=len(x['kokler'])
        d[n]['ogrenme']=sum(r['ogrenme'] for r in x['kokler'])
    d[140]['ek_sure']=oku('sure')['toplam']
    d[140]['ek_ikiz']=oku('ikiz')['son']
    d[140]['capraz']={k:oku('capraz')[k] for k in ('satir','toplam')}
    d[140]['sabit_cevap']=oku('capraz')['turlar']['140']['esli']['ilk_kayit_dogru']
    for n,v in d.items():v['stage']=n
    return d

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    for n,d in ozetler(here/'sonuc').items():
        p=here.parent/'sonuclar'/f'T{n}.json'
        if d!=json.loads(p.read_bytes()):raise ValueError(f'T{n} ayrıştı')
        print(f'T{n} toplu sonuçları eşleşti.')
