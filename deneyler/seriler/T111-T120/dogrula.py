"""T111–T120 toplu sonuç denetimi. Eğitim ve veri indirme yapmaz."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def oku(j):
    d = json.loads((ROOT/'sonuclar'/f'T{j}.json').read_text(encoding='utf-8'))
    assert d['stage'] == j
    return d

def kontrol():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    d = {i:oku(i) for i in range(111,121)}
    u,v=d[111],d[112]
    assert u['ogrenci']==u['degismeyen_ogrenci']==8
    assert u['ozgun']['full']['mismatch_accepted']==955
    assert u['ozgun']['full']['n_group']==1024
    assert set(u['akislar'])==set(v['akislar']) and len(v['akislar'])==9
    for k,r in v['akislar'].items():
        ref=u['akislar'][k]
        assert set(r)=={'ses_onay','piksel4','piksel16','piksel32'}
        for col,x in r.items():
            n=x['n_group']
            assert n==1024 and x['n']==3*n
            assert x['known_right']+x['known_wrong']+x['known_rejected']==n
            assert x['correct']==x['known_right']+2*n-x['mismatch_accepted']-x['novel_accepted']
            assert x['visual_bytes']==144*x['visual_reads']+x['preview_bytes']
            assert x['olcut']==dict(eski_kayip_en_cok_5pp=100*(ref['known_right']-x['known_right'])<=5*n,
                                   yanlis_cift_en_az_yari=2*x['mismatch_accepted']<=ref['mismatch_accepted'],
                                   yeni_yuzde_5_alti=100*x['novel_accepted']<5*n,
                                   tam_kare_siniri=4*x['visual_reads']<=x['n'],
                                   bayt_siniri=x['visual_bytes']<=36*x['n'])
            assert x['gorsel_olay_siniri']==(4*x['visual_events']<=x['n'])
            assert x['bayt_ile_gecti']==all(x['olcut'].values())
            assert x['tumu_gecti']==(x['bayt_ile_gecti'] and x['gorsel_olay_siniri'])
    for col,say in v['gecis'].items():
        assert say['tumu_gecti']==0
        for test,n in say.items():
            assert sum(x[col][test] for x in v['akislar'].values())==n
    assert len(v['ek_bayt'])==6
    for x in v['ek_bayt'].values():
        p=x['piksel24']
        assert p['visual_bytes']<x['full']['visual_bytes']
        assert p['visual_events']==p['n'] and not x['tumu_gecti']
    z=d[113]
    assert z['bozuk_red']==z['bozuk']==288 and z['eski_iz']==z['n']==160
    assert z['iz_bayt']==16 and z['olay_bayt']==32
    assert sum(x['iki_parcaya_bolme'] for x in z['kanal']['bicimler'].values())==1447
    for j in (114,115,118):
        for row in d[j]['kollar'].values():
            assert row['n']==row['dogru']+row['yanlis']+row['cekimser']
            assert row['kabul']==row['n']-row['cekimser']
    assert sum(x['dogru'] for x in d[114]['kollar'].values())==1997
    a=d[115]['kollar']
    assert [a[tag]['dogru'] for tag in ('yeni_kisi_enerji','yeni_el_yazisi_zorunlu','yeni_web_zorunlu')]==[35,46,4]
    b=d[116]['toplam']
    assert b['tek_ve_kopya_sonrasi_saglam']==b['duzeltme_sonrasi_saglam']==b['n']==80
    assert b['ortak_sapma_sonrasi_saglam']==b['silinen']==0
    for name,n in [('baglamsiz',1997),('bag_kaydirma',1600)]:
        x=d[117][name]
        assert x['n']==4000 and x['secim']['dogru']==d[117]['ek_tablo_dogru']==3994
        assert x['baz']['dogru']==n and x['esli']['tum_net']==3994-n
    p=d[118]['kollar']
    assert p['yanlis_es']['kabul']==0 and p['ortak_sapma']['yanlis']==400
    assert d[118]['ek_farkli_sira_red']==1200
    for x in d[119]['alanlar']:
        assert sum(v for k,v in x.items() if k not in ('toplam','red','gecici'))==x['toplam']==x['red']<=8192
        assert not x['gecici']
    assert d[119]['karar']==d[119]['ayni']==4000
    e=d[120]['ek_sinama']
    for x in e['kalici'].values():
        assert x['ilk_yanlis']+x['bozulan']-x['duzelen']==x['kalan_yanlis']
    assert e['kalici']['temiz_1']['duzelen']==28 and e['kalici']['ortak_1']['duzelen']==0
    bek={111:u['cift_ayni'],112:all(x['ses_onay']['tumu_gecti'] for x in v['akislar'].values()),
         115:d[115]['genelleme'] and d[115]['yenilik']}
    bek.update({n:d[n]['uygun'] for n in (113,114,116,117,118,119)})
    assert {int(k[1:4]):v for k,v in d[120]['kosullar'].items()}==bek
    assert sum(bek.values())==d[120]['gecen']==6 and len(bek)==d[120]['adet']==9
    assert d[120]['karar']=='YENI_DOGRULAMA_GEREKLI'
    print('T111–T120 doğrulandı. 6/9 koşul. T112, T115 ve T116 açık.')

if __name__ == '__main__':
    kontrol()
