import unittest
import numpy as np
import avul002 as a


class Tests(unittest.TestCase):
    def test_dynamic(self):
        n=a.Local("uyarla")
        for _ in range(3):
            n.update({1,2,3})
        self.assertEqual(n.live,{1,2,3})
        for _ in range(3):
            n.update({1})
        self.assertEqual(n.live,{1})
        n.update({1,2,3})
        self.assertEqual(n.update({1,2,3}),{2,3})

    def test_group(self):
        n=a.Local("birlik")
        for _ in range(9):
            n.update({1,2,3})
        for _ in range(8):
            n.update({4,5,6})
        self.assertEqual(n.update({1,2,3}),{1,2,3})

    def test_no_label_access(self):
        stream=a.stream(1973)
        changed=[(p,tuple(frozenset() for _ in t),b) for p,t,b in stream]
        for m in ("uyarla","birlik","basit"):
            x,y=[],[]
            z=a.arm(1973,m,stream,x)
            q=a.arm(1973,m,changed,y)
            self.assertEqual(x,y)
            for p in a.PHASES:
                for i,j in zip(z[p]["trace"],q[p]["trace"]):
                    self.assertEqual(i[3:7],j[3:7])
                    self.assertEqual(i[9],j[9])

    def test_world(self):
        data=a.topology(1973)
        self.assertEqual(data[0],data[-1])
        for g,d in zip(data,(6,6,2,6,4,6)):
            self.assertTrue(all(len(row)==d and i not in row for i,row in enumerate(g)))

    def test_budget(self):
        q=a.stream(1973)
        sizes=[]
        m=a.arm(1973,"uyarla",q,sizes)
        r=a.arm(1973,"rastgele",q,sizes)
        for p in a.PHASES:
            self.assertEqual(m[p]["work"],r[p]["work"])

    def test_dimensions(self):
        for d,k,b,h,n in a.dimensions(1973):
            self.assertEqual(b,(d+7)//8)
            self.assertTrue(0<=h<=n and n==64*k)


if __name__=="__main__":
    unittest.main()
