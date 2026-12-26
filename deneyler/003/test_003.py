"""AVUL 003 · Panel dışı yazılım denetimleri. Yalnız geliştirme tohumları."""
from collections import Counter
import json
from pathlib import Path
import unittest

import avul003 as av


class Test003(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=av.world(av.DEV[0])
        cls.codec=av.Codec(av.DEV[0])

    def test_panels_and_rates(self):
        self.assertEqual(len(set(av.DEV+av.SCAN+av.TEST)),18)
        self.assertEqual(len(self.data),64)
        self.assertEqual(sum(len(z[2]) for z in self.data),640)
        for r in av.RATES:
            changed=0
            for _,_,base,branches,_ in self.data:
                target,cues=branches[r]
                self.assertEqual(len(base),len(target))
                self.assertEqual(len(cues),6)
                self.assertTrue(all(len(c-target)<=1 for c in cues))
                changed+=len(base-target)
            self.assertEqual(changed*100,r*640)

    def test_codec(self):
        g=frozenset((0,1,12,35,61,63))
        for mode in ('maske','liste','butce_liste','birlesik','d1024'):
            p=self.codec.write(4,g,mode,30)
            self.assertEqual(self.codec.decode(4,p)[0],g)
            self.assertEqual(av.age(p,31),1)
            self.assertEqual(len(p),4+(8 if p[0]==0 else 5 if p[0]==1
                                       else (av.DIMS[p[0]-2]+7)//8))
        self.assertNotEqual(self.codec.decode(4,p,True)[0],g)
        for d in av.DIMS:
            q=self.codec.write(4,g,"d"+str(d),30)
            self.assertEqual(av.DIMS[q[0]-2],d)
            self.assertEqual(len(q),4+(d+7)//8)

    def test_variable_width_is_first_passing_prefix(self):
        for i,(_,_,g,_,_) in enumerate(self.data):
            p=self.codec.write(i,g,'birlesik',11)
            for d in av.DIMS:
                cand=self.codec.write(i,g,'d'+str(d),11)
                detected,scores=self.codec.decode(i,cand)
                vals=sorted(scores,reverse=True)
                if detected==g and vals[len(g)-1]-vals[len(g)]>=.03:
                    break
            self.assertEqual(cand,p)

    def test_capacity_and_forgetting(self):
        groups=[frozenset(range(i,i+6)) for i in range(0,48,7)]
        for mode,limit in [('birlesik',6),('uc_yuva',3),('alti_yuva',6),('butce_hd',6)]:
            b=av.Archive(self.codec,3,mode)
            for g in groups:
                for _ in range(10):
                    b.learn(g)
                    self.assertLessEqual(len(b.entries),limit)
                    if mode=='butce_hd':
                        self.assertLessEqual(sum(map(len,b.entries)),av.LIMIT)
            before=b.freeze()
            self.assertGreater(len(before),1)
            self.assertTrue(all(isinstance(v,bytes) for v in before))
            for _ in range(av.TTL+12):
                b.learn(groups[-1])
            self.assertEqual(len(b.entries),limit if mode in ('uc_yuva','alti_yuva') else 1)

    def test_return_protection(self):
        a,b,c=(frozenset(range(i,i+5)) for i in (0,10,20))
        for mode,n in [('iz_koru',2),('birlesik',1)]:
            bank=av.Archive(self.codec,0,mode)
            for g,t in ((a,12),(b,12),(a,12),(c,70)):
                for _ in range(t):
                    bank.learn(g)
            self.assertEqual(len(bank.entries),n)
            self.assertEqual(a in [self.codec.decode(0,p)[0] for p in bank.entries],n==2)

    def test_causal_branch_isolation(self):
        hist,_,_,branches,_=self.data[0]
        bank=av.Archive(self.codec,0,'birlesik')
        for seg in hist:
            for obs in seg:
                bank.learn(obs)
        snap=bank.freeze()
        view=av.recall(self.codec,0,snap,'birlesik')
        ref={r:av.predict(view,branches[r][1],'birlesik') for r in av.RATES}
        for r in reversed(av.RATES):
            cues=branches[r][1]
            for n in range(1,7):
                self.assertEqual(av.predict(view,cues[:n],'birlesik'),ref[r][:n])
            self.assertEqual(av.predict([],cues,'okuma_yok')[0],(cues[0],False))
        self.assertEqual(snap,bank.freeze())

    def test_scramble_preserves_marginals(self):
        snap=tuple(self.codec.write(0,frozenset(range(i,i+6)),"birlesik",8)
                   for i in (0,3,6,15))
        a,b=([g for g,_ in av.recall(self.codec,0,snap,m)] for m in ('cozulmus','karisik'))
        self.assertNotEqual(a,b)
        self.assertEqual(list(map(len,a)),list(map(len,b)))
        self.assertEqual(Counter(j for g in a for j in g),Counter(j for g in b for j in g))

    def test_notebook(self):
        root=Path(__file__).parent
        core=(root/'avul003.py').read_text(encoding='utf-8').split('if __name__ == "__main__":')[0]
        nb=json.loads((root/'AVUL_003.ipynb').read_text(encoding='utf-8'))
        code,=[c for c in nb['cells'] if c['cell_type']=='code']
        self.assertEqual(code['outputs'],[])
        cell=''.join(code['source'])
        self.assertIn(core.strip(),cell)
        compile(cell,'AVUL_003.ipynb','exec')


if __name__=='__main__':
    unittest.main()
