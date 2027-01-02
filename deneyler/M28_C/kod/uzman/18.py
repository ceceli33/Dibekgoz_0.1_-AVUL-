"""M28-C · Karşıt ve eksik kanıtta ilk hesap, çağrı sırası ve bellek denetimi."""
from pathlib import Path
import json, sys
from unittest.mock import patch
import numpy as np

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
from motor import ag
from egitim_veri import uret


def ayni(a, b):
    return (a.shape == b.shape and a.dtype == b.dtype and
            np.isfinite(a).all() and a.tobytes() == b.tobytes())


def kontrol(s, h, x, f):
    hata = dict(sira=0, sayac=0, bellek=0, ilk=0, puan=0, yer=0, alan=0)
    fark = cagrilar = 0
    gercek = ag.basla
    for i in range(len(x)):
        m = ag.Motor(K / 'egitim' / f'C{s}.npz')
        for olay in h[i]:
            m.yaz(olay)
        once = m.mem.dump()
        cikti = []
        def izle(*args):
            sonuc = gercek(*args)
            iz.append('ilk')
            return sonuc
        with patch.object(ag, 'basla', izle):
            for yon in (0, 1, -1):
                iz = []
                def olc():
                    iz.append('ek')
                    return f[i] * yon
                a = m.calis(x[i], olc if yon else None)
                cagrilar += iz.count('ek')
                hata['sira'] += int(iz != (['ilk', 'ek'] if yon else ['ilk']))
                hata['sayac'] += int(iz.count('ek') != int(bool(yon)))
                hata['bellek'] += int(m.mem.dump() != once or not ayni(m.mem.rows(), h[i]))
                beklenen = {'ilk', 'puan', 'yer'}
                if yon:
                    beklenen.update(('son', 'son_puan', 'son_yer'))
                hata['alan'] += int(set(a) != beklenen)
                cikti.append({k: v.copy() for k, v in a.items()})
        for k in ('ilk', 'puan', 'yer'):
            hata[k] += sum(not ayni(cikti[0][k], t[k]) for t in cikti[1:])
        fark += int(not np.array_equal(cikti[1]['son'], cikti[2]['son']))
    return dict(ok=not any(hata.values()), dunya=len(x), motor_cagri=3*len(x),
                ek_cagri=cagrilar, son_eylemi_degisen_dunya=fark, hata=hata)


if __name__ == '__main__':
    veri, _ = uret(1, 0, n=32)
    sonuc = {f'C{s}': kontrol(s, *veri) for s in (111, 222, 333)}
    rapor = dict(ok=all(a['ok'] for a in sonuc.values()), kaynak='uret(1,0,n=32)',
                 kosul=['ek yok', 'F', '-F'], tohumlar=sonuc)
    Path(__file__).with_suffix('.json').write_text(json.dumps(rapor, indent=2) + '\n', encoding='utf-8')
    print(rapor)
    sys.exit(0 if rapor['ok'] else 1)
