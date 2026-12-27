import unittest
import numpy as np
from dunya import batch
from birliktelik import start,forward

class TestEk(unittest.TestCase):
    def test_gradient(self):
        x,q,y=batch(np.random.default_rng(2327),23,short=.5)
        p=start(940)
        self.assertEqual(sum(v.size for v in p.values()),279)
        _,gr=forward(p,x,q,target=y)
        for name in p:
            idx=np.unravel_index(np.argmax(abs(gr[name])),gr[name].shape)
            h=.00001
            p[name][idx]+=h
            up=forward(p,x,q,target=y)[0]
            p[name][idx]-=2*h
            down=forward(p,x,q,target=y)[0]
            p[name][idx]+=h
            self.assertAlmostEqual((up-down)/(2*h),gr[name][idx],places=5)

    def test_shuffle_ids(self):
        r=np.random.default_rng(405)
        x,q,_=batch(r,60)
        p=start(902)
        perm=r.permutation(36)
        score=forward(p,x,q)
        other=forward(p,perm[x],perm[q])
        self.assertTrue(np.allclose(score,other[:,perm]))

    def test_esli(self):
        from cesitlilik import KOLLAR,data
        rows=[data(np.random.default_rng(129),np.random.default_rng(530),a) for a in KOLLAR]
        x,q,y=rows[1]
        for xx,qq,_ in rows:
            self.assertTrue(np.array_equal(q,qq))
            self.assertTrue(np.array_equal(x.reshape(-1,3)[:,:2],xx.reshape(-1,3)[:,:2]))
        for xx,_,_ in rows[2:]:self.assertTrue(np.array_equal(x,xx))
        short=(q<0).any(1)
        self.assertTrue(np.array_equal(rows[2][2][short],y[short]))
        self.assertTrue(np.any(rows[2][2][~short]!=y[~short]))

    def test_eksik(self):
        from eksik import fresh
        for n in (8,12):
            _,full,(xs,qs,ys),seen=fresh(n)
            self.assertEqual(xs.shape[1]*4,full[0].shape[1]*3)
            for x,q,y,hit in zip(xs,qs,ys,seen):
                table={(a,b):c for a,b,c in x.reshape(-1,3)}
                complete=True
                # Sorgu 0 ve 3, iki farklı yöne kaynak ilk sıradayken bakar.
                for j in [0,3]:
                    s,a,b=q[j]
                    if (s,a) not in table or (table[s,a],b) not in table:
                        complete=False
                    else:self.assertEqual(table[table[s,a],b],y[j])
                self.assertEqual(complete,hit)

if __name__=='__main__':unittest.main()
