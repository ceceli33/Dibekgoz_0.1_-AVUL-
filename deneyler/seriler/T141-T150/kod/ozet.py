"""Yerel tekrarı, yayımlanan toplu ölçümlerle karşılaştırır."""
import json
from pathlib import Path

def derle(dizin):
    def oku(k):
        return json.loads((dizin/(k+'.json')).read_bytes())
    son={141:oku('t141')}
    k=oku('kanit')
    a=k['sinama']['ayri']
    son[142]=dict(dunya=a['dunya'],secimler=a['basvuruda_secim'],gecti=k['T142'])
    son[143]=dict(dunya=a['dunya'],kollar=a['kollar'],gecti=k['T143'])
    son[144]=dict(ortamlar={ad:x['kollar']['kosullu'] for ad,x in k['sinama'].items()},
                  ek_ters_yol=k['ek_ters_yol']['kollar']['kosullu'],gecti=k['T144'])
    kor=oku('koruma')['ayri']
    for n in range(145,148):
        tablo={}
        for ad,x in kor.items():
            if x['tur']!=n:continue
            tablo[ad]=dict(cift=x['cift'],ayni_girdi=x['ayni_girdi'],ek_yanit=x['ek_yanit'],
                temkin=x['kol']['temkin'],kontrol={m:{k:v[k] for k in
                ('sabit_bozulan','iki_yon','tum_kapsama','baski_yarim_maliyet','gecti')}
                for m,v in x['kol'].items() if m!='temkin'})
        son[n]=dict(ortamlar=tablo,gecis=sum(x['temkin']['gecti'] for x in tablo.values()))
    for n in range(148,151):
        a=oku(f't{n}')
        son[n]={k:a[k] for k in ('baslangic','karar','toplam','kosullar','gecti','boy_min','boy_max')}
        son[n]['ikiz_sayisi']=len(a['ikiz'])
    son[150]['ek']=oku('ek')['toplam']
    return {n:{'stage':n,**x} for n,x in son.items()}

if __name__=='__main__':
    kod=Path(__file__).resolve().parent
    for n,v in derle(kod/'sonuc').items():
        if v!=json.loads((kod.parent/'sonuclar'/f'T{n}.json').read_bytes()):
            raise SystemExit(f'T{n} yerel sonuçları farklı.')
        print(f'T{n} eşleşti.')
