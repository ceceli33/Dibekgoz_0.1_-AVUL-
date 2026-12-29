"""AVUL 0.3. Sayısal duyu benzetimi ve 8 baytlık işaretler. Yalnız NumPy."""
from functools import lru_cache
import numpy as np

# Görüntüde 12 pikseli 8 eş alanlı hücreye topla.
_x = np.arange(12)
_y = np.arange(8)[:, None] * 1.5
_AREA = (np.minimum(_y+1.5, _x+1) - np.maximum(_y, _x)).clip(0)/1.5
_GRID = np.mgrid[-5.5:6,-5.5:6]
# Ses üretecinin süzgeçleri ölçerin 1 kHz kutularından farklı, 9 bölgedir.
_FREQ = np.fft.rfftfreq(1024, 1/16000)
_BANDS = np.diff(np.linspace(0, 8000, 10))[0]
_FILTER = np.maximum(0, 1-np.abs(_FREQ[None,:]/_BANDS-(np.arange(9)[:,None]+.5)))
_EDGE = ((_FREQ >= 55)&(_FREQ <= 780))|((_FREQ >= 7100)&(_FREQ <= 7940))
# Parçalı doğrusal enerji zarfı. On düğümden zaman içinde geç.
_ENV = np.maximum(0, 1-np.abs(np.linspace(0,9,1024)[None,:]-np.arange(10)[:,None]))
_BITS = np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1).sum(1).astype(np.uint8)
_NOISES = ('clean','normal','edge','hard','white')

@lru_cache(maxsize=512)
def _source(seed,index,kind):
    # Kaynak benzetimi. Ölçen tarafın bu üretece veya anahtarına erişimi yok.
    r=np.random.default_rng([seed,index, 3203 if kind=='v' else 9119])
    if kind=='v':
        angle=r.integers(4)*np.pi/4
        y,x=_GRID
        ridge=np.exp(-.5*((x*np.cos(angle)+y*np.sin(angle)-r.uniform(-3,3))/1.12)**2)
        # Yönü paylaşan fakat aydınlık örüntüleri farklı kayıtlar.
        z=r.normal(size=(12,12))
        z+=.34*(np.roll(z,-1,0)+np.roll(z,1,0)+np.roll(z,-1,1)+np.roll(z,1,1))
        return (128+z*22+(ridge-ridge.mean())*56).astype(np.float32)
    gains=np.exp(r.normal(0,.82,(9,10))).clip(.12,5)
    gains[r.integers(9)]*=1.7
    channels=np.fft.irfft(np.fft.rfft(r.normal(size=1024))*_FILTER, n=1024,axis=-1)
    wave=(channels*(gains@_ENV)).sum(0)
    return (wave*(3400/wave.std())).astype(np.float32)

def raw(seed,ids,kind,noise,rng):
    """Olay kodu yalnız benzetim içindir. Her satır yeni bir ölçümdür."""
    ids=np.asarray(ids)
    if kind not in ('a','v') or noise not in _NOISES:
        raise ValueError('Duyu veya ölçüm koşulu tanınmadı')
    if ids.ndim!=1 or (ids.size and (ids.dtype.kind not in 'iu' or ids.min()<0)):
        raise ValueError('ids bir boyutlu pozitif veya sıfır tam sayılar olmalı')
    if not ids.size:
        return np.empty((0,1024),'<i2') if kind=='a' else np.empty((0,12,12),'u1')
    if len(ids)>1024:
        return np.concatenate([raw(seed,ids[i:i+1024],kind,noise,rng) for i in range(0,len(ids),1024)])
    x=np.stack([_source(int(seed),int(i),kind) for i in ids])
    n=len(x)
    if kind=='v':
        if noise!='clean':
            x*=rng.uniform(.82,1.17,(n,1,1)).astype(np.float32)
            x+=rng.uniform(-14,14,(n,1,1)).astype(np.float32)
            if noise=='hard':
                sx,sy=rng.integers(-1,2,(2,n,1,1))
                yy=(np.arange(12)[None,:,None]+sy).clip(0,11)
                xx=(np.arange(12)[None,None,:]+sx).clip(0,11)
                x=x[np.arange(n)[:,None,None],yy,xx]
            if noise=='edge':
                x[:,[0,1,10,11]]+=rng.uniform(-75,75,(n,4,1)).astype(np.float32)
            sigma=dict(normal=10,hard=21,white=37,edge=10)[noise]
            x+=rng.standard_normal(x.shape,dtype=np.float32)*sigma
        return np.rint(x).clip(0,255).astype(np.uint8)
    if noise!='clean':
        x*=rng.uniform(.80,1.15,(n,1)).astype(np.float32)
        z=rng.standard_normal(x.shape,dtype=np.float32)
        if noise=='edge':
            band=np.fft.irfft(np.fft.rfft(z)*_EDGE,n=1024)
            x+=band*(4500/band.std(axis=1,keepdims=True))
            x+=rng.standard_normal(x.shape,dtype=np.float32)*1050
        else:
            x+=z*dict(normal=1650,hard=4750,white=3400)[noise]
    return np.rint(x).clip(-32768,32767).astype('<i2')

def encode(raw_array,kind):
    """Her satırda 8 bayt kalıcı iz ve okuma anında kullanılan 8 geçici güven ağırlığı."""
    data=np.asarray(raw_array)
    if kind=='v' and data.ndim==3 and data.shape[1:]==(12,12):
        z=_AREA@data@_AREA.T
        bit=z>z.mean(axis=(1,2),keepdims=True)
        w=np.ones((len(data),8),np.float32)
    elif kind=='a' and data.ndim==2 and data.shape[1:]==(1024,):
        # 8 ms pencereler, DC hariç 125 Hz çözünürlük. Her 1 kHz bantta 8 katsayı.
        f=np.fft.rfft(data.reshape(-1,8,128).astype(np.float32),axis=-1)[:,:,1:]
        p=(abs(f)**2).reshape(-1,8,8,8).mean(axis=3).transpose(0,2,1)
        z=np.log1p(p)
        bit=z>z.mean(axis=2,keepdims=True)
        # Yüksek ve sürekli enerji tabanı ile zaman içinde az değişen banda düşük güven.
        floor=np.partition(z,1,axis=2)[:,:,1]
        excess=(floor-np.median(floor,axis=1,keepdims=True)-.6).clip(0,4)
        w=(z.std(axis=2).clip(.22,1.5)*np.exp(-excess)).clip(.08,1.5)
    else:
        raise ValueError('Görsel (N,12,12) veya ses (N,1024) bekleniyor')
    return np.packbits(bit,axis=2).reshape(len(data),8),w.astype(np.float32)

def dist(codes,gallery,weights=None):
    """Paketli izlerde 0–1 Hamming uzaklığı. Bir sorgunun tüm adaylarına aynı ağırlık verilir."""
    a,b=np.asarray(codes),np.asarray(gallery)
    if a.ndim!=2 or b.ndim!=2 or a.shape[1:]!=(8,) or b.shape[1:]!=(8,) or a.dtype!=np.uint8 or b.dtype!=np.uint8:
        raise ValueError('Her dizi uint8 türünde (N,8) olmalı')
    xor=_BITS[np.bitwise_xor(a[:,None,:],b[None,:,:])]
    if weights is None:
        return xor.sum(axis=2)/64.
    w=np.asarray(weights,dtype=np.float64)
    if w.shape!=a.shape or not np.isfinite(w).all() or (w<0).any() or not (w.sum(1)>0).all():
        raise ValueError('Her sorgu için toplamı pozitif 8 sonlu ve negatif olmayan ağırlık gerekir')
    return (np.einsum('ijk,ik->ij',xor,w)/(8*w.sum(axis=1)[:,None])).clip(0.,1.)
