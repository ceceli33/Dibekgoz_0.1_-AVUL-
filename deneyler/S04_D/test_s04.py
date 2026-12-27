"""CPU birim testleri. Eğitim veya ağırlık güncellemesi yok."""
import unittest
import numpy as np
from merkez import run,init
from dunya import batch,TRAIN,HELD,SYMBOLS
from sinav import make,edits,test_set
from ek import matched

class TestCPU(unittest.TestCase):
    def test_dunya(self):
        self.assertFalse(set(map(tuple,TRAIN))&set(map(tuple,HELD)))
        x,q,y=test_set(make(193))
        self.assertTrue(np.all(y[:,0]!=y[:,3]))
        self.assertTrue(np.all(np.sort(q,2)==np.sort(q,2)[:,:1]))
        self.assertTrue(set(x.ravel()).isdisjoint(SYMBOLS[:16]))
        self.assertTrue(np.all(np.isin(y,SYMBOLS[16:32])))
        self.assertTrue(np.all(q>=0))

    def test_external_key(self):
        # Sadece cevap anahtarını bağımsız doğrulayan, kuralları bilen denetçi.
        # Merkez, üreticiyi ve bu denetçiyi içe aktarmaz.
        x,q,y=test_set(make(232))
        for row,queries,labels in zip(x,q,y):
            table={(s,c):t for s,c,t in row.reshape(-1,3)}
            for triple,answer in zip(queries,labels):
                s,=[t for t in triple if t not in SYMBOLS[32:]]
                for c in triple:
                    if c in SYMBOLS[32:]:
                        s=table[s,c]
                self.assertEqual(s,answer)

    def test_two_swaps(self):
        z=make(272)
        for i in [0,1]:
            x,xp,q,y,alt=edits(z,i,np.random.default_rng(i))
            self.assertTrue(np.all(np.sort(x,1)==np.sort(xp,1)))
            self.assertTrue(np.all((x!=xp).sum(1)==2))
            self.assertTrue(np.all((y!=alt).sum(1)==2))

    def test_matched(self):
        for arm in ('paired_long','random_present'):
            g=np.random.default_rng(17)
            p=np.random.default_rng(17)
            r=np.random.default_rng(9)
            for _ in range(5):
                x,q,y=batch(g,48,short=.5)
                a,u,v=matched(p,r,arm)
                self.assertTrue(np.array_equal(a,x))
                self.assertTrue(np.all((v[:,None]==x).any(1)))
                if arm=='random_present':self.assertTrue(np.array_equal(q,u))
                else:self.assertTrue(np.all(u>=0))

    def test_reverse(self):
        a=batch(np.random.default_rng(31),250,short=.5)
        b=batch(np.random.default_rng(31),250,short=.5,reverse=True)
        self.assertTrue(np.array_equal(a[0],b[0]) and np.array_equal(a[1],b[1]))
        short=(a[1]<0).any(1)
        self.assertTrue((a[2][short]==b[2][short]).all())
        self.assertTrue((a[2]!=b[2]).any())

    def test_grad(self):
        x,q,y=batch(np.random.default_rng(19),11,short=.5)
        for arm in ('full','linear','static','single','feedback'):
            p=init(12,arm)
            _,gr=run(p,x,q,arm,target=y)
            for k in p:
                j=np.unravel_index(np.argmax(abs(gr[k])),gr[k].shape)
                h=1e-5
                p[k][j]+=h
                l1=run(p,x,q,arm,target=y)[0]
                p[k][j]-=2*h
                l2=run(p,x,q,arm,target=y)[0]
                p[k][j]+=h
                self.assertAlmostEqual((l1-l2)/(2*h),gr[k][j],places=5)

    def test_frozen(self):
        p=init(12)
        saved={k:a.copy() for k,a in p.items()}
        x,q,y=batch(np.random.default_rng(30),15)
        score=run(p,x,q)
        self.assertEqual(score.shape,(15,36))
        order=np.arange(15)[::-1]
        self.assertTrue(np.allclose(score[order],run(p,x[order],q[order])))
        self.assertTrue(np.array_equal(score,run(p,x,q)))
        for k in p:self.assertTrue(np.array_equal(p[k],saved[k]))

if __name__=='__main__':
    unittest.main()
