"""AVUL 001 • Yayılım F1 ve her yere yayıldı diyen kontrolün yeniden hesabı."""
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
import secici as s


def kontrol(seed):
    calls = []
    spread = s.spread
    def capture(x, g, hops):
        out = spread(x, g, hops)
        live = int(x.sum(axis=1)[0])
        reach = (out & ~x).sum() / (~x).sum()
        calls.append((live, hops, float(reach)))
        return out
    with patch.object(s, 'spread', capture):
        rows = s.spatial(seed)['f1']
    result = []
    # Her blokta üç aday, ardından beş gerçek dünya hesaplanır.
    assert len(calls)==32 and len(rows)==60
    for i in range(0,60,3):
        world, _, count, hops, _ = rows[i]
        n, h, p = calls[8*(i//15)+3+(i%15)//3]
        assert (n,h)==(count,hops)
        result.append([world,n,h,p,2*p/(1+p)])
    return rows,result


if __name__=='__main__':
    summary=json.loads(Path(__file__).with_name('sonuc.json').read_text(encoding='utf8'))
    for group,seeds in [('scan',s.SEEDS),('validation',s.TEST)]:
        raw=[kontrol(seed) for seed in seeds]
        for i,row in enumerate(summary[group]['f1']):
            assert all(r[0][i][:4]==row[:4] for r in raw)
            assert abs(np.mean([r[0][i][4] for r in raw])-row[4])<0.0000051
        print(group,'· 60 F1 ortalaması doğrulandı')
        print('Dünya / kaynak / tur / yayılım oranı / her yeri seçen kontrol F1')
        for i,v in enumerate(raw[0][1]):
            print(*v[:3],*np.round(np.mean([r[1][i][3:] for r in raw],0),5))
