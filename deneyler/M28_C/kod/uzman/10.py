"""M28-C · Bağımsız geometrik hedef hesabı. Çıkarımda kullanılmaz."""
import numpy as np

def hedef(d,eylem):
    """0 sabit, 1 koru, 2 o dünyada korunan kaymaların ortalaması."""
    d=np.asarray(d,dtype=np.float64)
    eylem=np.asarray(eylem)
    if d.ndim!=3 or d.shape[1:]!=(14,2) or eylem.shape!=d.shape[:2]:
        raise ValueError("N × 14 × 2 kayma ve N × 14 eylem bekleniyor.")
    if not np.isfinite(d).all() or not np.isin(eylem,[0,1,2]).all():
        raise ValueError("Kaymalar sonlu, eylemler 0, 1 veya 2 olmalıdır.")
    y=np.zeros_like(d)
    for i in range(len(d)):
        sx=sy=0.
        adet=0
        for j in range(14):
            if eylem[i,j]==1:
                y[i,j]=d[i,j]
                sx+=d[i,j,0]
                sy+=d[i,j,1]
                adet+=1
        if adet:
            for j in range(14):
                if eylem[i,j]==2:
                    y[i,j]=(sx/adet,sy/adet)
    return y

if __name__=='__main__':
    d=np.full((4,14,2),-128,dtype=np.int8)
    d[0,:2]=[(127,3),(126,-5)]
    d[2,3]=[-8,6]
    a=np.zeros((4,14),dtype=np.int8)
    a[0,:3]=[1,1,2]
    a[1]=2
    a[2,3:]=1
    a[2,4:]=2
    a[3]=1
    beklenen=np.zeros(d.shape,dtype=np.float64)
    beklenen[0,:3]=[(127,3),(126,-5),(126.5,-1)]
    beklenen[2,3:]=[-8,6]
    beklenen[3]=-128
    np.testing.assert_array_equal(hedef(d,a),beklenen,strict=True)
    np.testing.assert_array_equal(hedef(d[:0],a[:0]),beklenen[:0],strict=True)
    print("Bağımsız hedef hesabı doğrulandı.")
