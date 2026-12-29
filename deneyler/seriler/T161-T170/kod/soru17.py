"""T166–167. Her olayda üç kapalı kaynaktan yalnız birini seç.
Çalıştırma: python -B soru17.py . Python 3.11+, NumPy 2.x.
"""
from pathlib import Path
import json, sys
import numpy as np

P = Path(__file__).parent
ORT = ("sabit", "yerel_devir", "ortak_odul", "kilit")
KOL = ("ag", "rastgele", "sabit_0", "ters", "donuk", "tek_baglam", "hucre", "yalin")
A, B = len(ORT), len(KOL)
L = 240
H = 6
def sig(x):
    return 1 / (1 + np.exp(-np.clip(x, -20, 20)))

class Secici:
    """Girdi başına yalnız bağlam ve geçmiş. Ek kanallar, ödül ve etiket görünmez."""
    def __init__(self, bas, kollar):
        self.rol = kollar
        self.N = len(kollar)
        self.i = np.arange(self.N)
        self.V = bas[:,:5*H].reshape(-1,5,H).copy()
        self.W = bas[:,5*H:].copy()
        self.iz = np.zeros((self.N,2,3,4),np.float32)
        self.b = np.zeros((self.N,2,3),np.float32)
        self.q = {}
        self.ogren = (kollar!=4).astype(np.float32)
        self.sayi = 0

    def sor(self, no, baglam, gum):
        c = np.where(self.rol==5, 0, baglam)
        x = np.ones((self.N,3,5), np.float32)
        x[:,:,1:] = self.iz[self.i,c]
        h = np.tanh(x @ self.V)
        z = (h*self.W[:,None,:H]).sum(-1) + self.W[:,H,None]
        z[self.rol==6] = 0.
        v = sig(z+self.b[self.i,c])
        deger = v.copy()
        deger[self.rol==1] = 0.
        deger[self.rol==3] *= -1.
        a = np.argmax(deger + .095*gum, 1)
        a[self.rol==2] = 0
        assert no not in self.q and len(self.q)<5
        self.q[no] = c, a, x[self.i,a], h[self.i,a], v[self.i,a], self.W[:,:H].copy()
        return a

    def al(self, no, uyum, odul):
        # Yalnız sorulan kanalla ilk duyunun uyuşması ve görülen ikili ödül.
        c,a,x,h,p,w = self.q.pop(no)
        e = (odul-p)*self.ogren
        dh = e*(self.rol!=6)
        self.V += .045 * x[:,:,None] * (dh[:,None]*w*(1-h*h))[:,None,:]
        self.W[:,:H] += .09*dh[:,None]*h
        self.W[:,H] += .09*dh
        self.b[self.i,c,a] += .42*e*(self.rol!=7)
        d = self.iz[self.i,c,a]
        r = np.stack([odul, odul, uyum, uyum],axis=1)
        self.iz[self.i,c,a] += np.array([.28,.055,.28,.055],np.float32) * (2*r-1-d)
        self.sayi += 1

def sonuc(d, n):
    # d her koşul ve tekrar için toplamlar. Önce tekrar içinde puanla.
    oran = d['isabet'] / np.maximum(1, d['n'])
    yanit = {}
    for j,k in enumerate(KOL):
        v = {s:round(float(np.sum(x[:,j])/max(1,np.sum(d['n'][:,j]))),6)
             for s,x in d.items() if s not in ('n','secim')}
        v['n'] = int(np.sum(d['n'][:,j]))
        v['dogru'] = int(np.sum(d['isabet'][:,j]))
        v['bos_kaynak'] = int((d['secim'][:,j,:]==0).sum())
        v['secim'] = d['secim'][:,j,:].sum(axis=0).astype(int).tolist()
        fark = oran[:,0]-oran[:,j]
        v['ag_eksi_kol'] = round(float(fark.mean()),6)
        v['ci95'] = [round(float(fark.mean()+a*fark.std(ddof=1)/np.sqrt(n)),6) for a in (-1.96,1.96)]
        yanit[k] = v
    return yanit

def kos(n=96, seed=166000):
    # Tekrara özgü dünyalar, aynı tekrar için koşullar ve kollar arasında hizalı.
    R = np.random.default_rng(seed)
    Q = np.random.default_rng(seed+1)
    def yay(x):
        return np.repeat(x[:,None],A*B,axis=1).reshape((n*A*B,)+x.shape[1:])
    k = np.tile(np.arange(B),n*A)
    yeni = yay(R.normal(0,.21,(n,6*H+1)).astype(np.float32))
    ag = Secici(yeni,k)
    ilk = R.integers(0,3,n)
    yon = R.choice([-1,1],n)
    iyi = np.column_stack([ilk, (ilk+yon)%3])
    don = np.where(np.arange(n)%2,yon,-yon)
    # Her kökte her bağlamda farklı kart. Devirde yalnız bağlam 0 döner.
    rap = {o:{} for o in ORT}
    gec = {}
    sure = []
    def teslim(t):
        for sn,u,r in gec.pop(t,[]):
            ag.al(sn,u,r)
    def bos():
        d = {s:np.zeros((n,A,B),np.int32) for s in ('n','isabet','odul','iyi_yol','kopya','uyum')}
        d['secim'] = np.zeros((n,A,B,3),np.int32)
        return d
    for bolum in range(3):
        olc = {s:bos() for s in ('tum','yerel','diger','yerel_ilk','yerel_son')}
        for j in range(L):
            t = bolum*L+j
            teslim(t)
            c = R.integers(0,2,n)
            gercek = R.integers(0,2,n)
            ana = gercek ^ (R.random(n)<.39)
            dis = gercek ^ (R.random(n)<.04)
            poz = np.broadcast_to(iyi[np.arange(n),c,None],(n,A)).copy()
            if bolum==1:poz[:,1] = (poz[:,1]+(c==0)*don)%3
            kopya = (poz+yon[:,None])%3
            # Hareket edince eski iyi yol kopya olmalı.
            if bolum==1:kopya[:,1] = np.where(c==0,iyi[:,0],kopya[:,1])
            guclu = gercek ^ (R.random(n)<.05)
            zayif = gercek ^ (R.random(n)<.32)
            havuz = np.broadcast_to(zayif[:,None,None],(n,A,3)).copy()
            i,m = np.indices((n,A))
            havuz[i,m,poz] = guclu[:,None]
            havuz[i,m,kopya] = ana[:,None]
            havuz[:,3,:] = ana[:,None]
            beklenen = np.broadcast_to(dis[:,None],(n,A)).copy()
            if bolum==1:beklenen[:,2] = ana
            # Öğrenci eylemi, görünmeyen tablolar sadece ortam tarafından kullanılır.
            a = ag.sor(t, yay(c), yay(Q.gumbel(size=(n,3)).astype(np.float32)))
            a = a.reshape(n,A,B)
            cevap = np.take_along_axis(havuz,a,axis=2)
            r = cevap==beklenen[:,:,None]
            u = cevap==ana[:,None,None]
            delta = int(R.integers(1,6))
            sure.append(delta)
            gec.setdefault(t+delta,[]).append((t,u.ravel().astype(np.float32),r.ravel().astype(np.float32)))
            for s in ('tum','yerel','diger','yerel_ilk','yerel_son'):
                if (s=='yerel_ilk' and j>=L//4) or (s=='yerel_son' and j<3*L//4):continue
                mask = (np.ones(n,bool) if s=='tum' else (c==(1 if s=='diger' else 0)))[:,None,None]
                d = olc[s]
                d['n'] += mask
                d['isabet'] += mask & (cevap==gercek[:,None,None])
                d['odul'] += mask & r
                d['uyum'] += mask & u
                iyi_bul = a==poz[:,:,None]
                kopya_bul = a==kopya[:,:,None]
                iyi_bul[:,3] = False
                kopya_bul[:,3] = True
                d['iyi_yol'] += mask & iyi_bul
                d['kopya'] += mask & kopya_bul
                d['secim'] += mask[:,:,:,None] & (a[:,:,:,None]==np.arange(3))
        for m,o in enumerate(ORT):
            rap[o][str(bolum+1)] = {}
            for s,d in olc.items():
                assert (d['secim'].sum(axis=3)==d['n']).all()
                assert (d['n']==d['n'][:,:,:1]).all()
                rap[o][str(bolum+1)][s] = sonuc({z:x[:,m] for z,x in d.items()},n)
                if o=='kilit':
                    for v in rap[o][str(bolum+1)][s].values():
                        assert v['kopya']==1. and v['iyi_yol']==0.
                        assert v['ag_eksi_kol']==0.
    for t in range(3*L,3*L+5):teslim(t)
    assert not gec and not ag.q and ag.sayi==3*L
    degisti = (ag.V!=yeni[:,:5*H].reshape(-1,5,H)).any((1,2)) & (ag.W!=yeni[:,5*H:]).any(1)
    assert not degisti[k==4].any() and degisti[k==0].all()
    assert (ag.b[k==4]==0).all() and not degisti[k==6].any()
    assert (ag.b[k==7]==0).all()
    assert rap['sabit']['1']==rap['yerel_devir']['1']==rap['ortak_odul']['1']
    return dict(baslangic=seed, sayaclar=dict(ag=43,hucre=6),tekrar=n,bolum_uzunluk=L,olay=ag.sayi,gecikme_sayilari=np.bincount(sure).tolist(),
                degisen_ag_sayisi=int(degisti[k==0].sum()),sonuclar=rap)

if __name__=="__main__":
    gelistirme = '--dene' in sys.argv
    d = kos(16,165100) if gelistirme else kos()
    if not gelistirme:
        (P/'sonuc'/'soru17.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    for o in ORT:
        print(o)
        for b,z in d['sonuclar'][o].items():
            print(b,' '.join('%s=%.3f'%(s,x['isabet']) for s,x in z['tum'].items()),
                  'iyi alan',*(round(z[par]['ag']['iyi_yol'],3) for par in ('yerel_ilk','yerel_son')))
