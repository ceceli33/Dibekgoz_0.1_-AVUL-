"""M28-C örneği. Aynı çizimde yalnız geçmiş sonuçlarını ve son kanıtı değiştirir."""
import numpy as np
from motor.ag import Motor

YON=np.array([[10,0],[-10,0],[0,10],[0,-10]])
AD=('sabit','koru','yeniden kur')

def gecmisler(rng):
    for j in rng.permutation([0,0,0,1,1,1,2,2]):
        d=np.tile(YON[rng.integers(4,size=7)],(2,1))
        e=np.zeros((3,14,2),int)
        e[j,:7],e[j,7:]=d[:7],-d[7:]
        z=d.copy()
        z[7:]=0
        s=rng.permutation(14)
        yield np.stack([d,*e,z])[:,s].reshape(5,28).astype('i1')

def goster(karar):
    for an,baslik in [('ilk','İlk'),('son','Son')]:
        sayi=np.flatnonzero(karar[an]==1)+1
        print(f'{baslik} bakışta korunan noktalar',*sayi)
    for i,guc in enumerate(('zayıf','güçlü','zayıf','güçlü')):
        a,b=AD[karar['ilk'][i]],AD[karar['son'][i]]
        u,v=('(' + ', '.join(f'{q:.2f}' for q in karar[t][i]) + ')' for t in ('yer','son_yer'))
        print(f'  {i+1}. nokta ({guc})  {a} {u} → {b} {v}')

def main():
    rng=np.random.default_rng(280119)
    h=np.stack(list(gecmisler(rng)))
    ters=h.copy()
    ters[:,4]=h[:,0]-h[:,4]
    r=rng.integers(-30,31,(14,2))
    d=np.zeros_like(r)
    d[:6]=YON[rng.integers(4,size=6)]
    d[1]=[-d[0,1],d[0,0]]
    # Üç ipucunun işaretleri. Bugünkü hedef veya karar verilmiyor.
    e=np.zeros((3,14,2),int)
    e[:,:6]=d[:6]*np.array([[1,1,-1,-1,-1,-1],[1,1,-1,-1,1,-1],[-1,1,1,-1,-1,-1]])[:,:,None]
    x=np.stack([r,r+d,*e]).reshape(5,28).astype('i1')
    print('14 noktadan altısı hareket etti. İlk ve ikinci geçmişte yalnız eski sonuçlar farklı.')
    for ad,olaylar in [('I',h),('II',ters)]:
        m=Motor()
        for olay in olaylar:m.yaz(olay)
        for k in (-2,2):
            def ek():
                f=np.zeros_like(e)
                f[0]=k*d
                return f.reshape(3,28).astype('i1')
            print(f'\nGeçmiş {ad} · ek kanıt {k:+d}D')
            goster(m.calis(x,ek))

if __name__=='__main__':main()
