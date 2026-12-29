"""Örneği sabit eğitim verisinden yeniden kurup doğrular. Eski kaydın üstüne yazmaz."""
from kos import *
from ornek import parcala
def main():
    if not __debug__:raise ValueError('Denetimler kapalı')
    d=recordings()
    a,b=resimler(indir=True)
    w,wn=list(map(png,a)),list(map(png,b))
    ds=load_digits()
    data=[np.rint(ds.images[ds.target==j]*255/16).astype('u1') for j in R]
    h,u,*_=setler(0,data,w,wn,d)
    path=BASE/'ilk.bgt'
    if not path.exists():
        with path.open('xb') as f:f.write(h.dump())
    if path.read_bytes()!=h.dump():raise ValueError('Örnek durum farkı')
    # Fiziksel WAV, galeri el yazısının gerçek piksel değerleri, PNG ve metin.
    for j in R:
        gr=data[j][0]
        y=np.stack([gr,np.full_like(gr,128)],axis=2)
        gs=[parcala((d/f'{j}_lucas_7.wav').read_bytes(),'WAV'),
            parcala(gr.tobytes(),'GRAY',8,8),parcala(y.tobytes(),'YUYV',8,8),
            parcala(np.repeat(gr[:,:,None],3,axis=2).tobytes(),'RGB',8,8),
            paket(WEB,piksel(w[j]),1,1),paket(MET,T[j],1,1)]
        assert all(h.oku(x)==T[j] and h.karar(x,C[0])==u[j] and h.karar(x,C[1])==1-u[j] for x in gs)
    print('60 akış ve 120 karar aynı',len(path.read_bytes()),'bayt')
if __name__=='__main__':main()
