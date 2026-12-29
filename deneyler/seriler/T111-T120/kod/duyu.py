"""Çevrimdışı girişler. Donanımı kendiliğinden açmaz. 1 olay = 32 bayt."""
from pathlib import Path
import struct, wave, hashlib, io, unicodedata, zlib
import numpy as np
from PIL import Image

SES, GOR, WEB, MET, KAM = range(1,6)
TUR = {SES:'ses', GOR:'el_yazisi', WEB:'web_png', MET:'metin', KAM:'kamera'}
_HEADER = struct.Struct('<BBBBII16s')

def paket(tur,iz,kaynak,sira):
    if tur not in TUR or type(iz)!=bytes or len(iz)!=16: raise ValueError('iz')
    raw=_HEADER.pack(1,tur,0,0,kaynak,sira,iz)
    return raw+struct.pack('<I',zlib.crc32(raw))

def ac(b):
    if len(b)!=32 or zlib.crc32(b[:28])!=int.from_bytes(b[28:],'little'):
        raise ValueError('paket')
    v,t,a,r,src,sira,x=_HEADER.unpack(b[:-4])
    if v!=1 or t not in TUR or a or r: raise ValueError('sürüm')
    return t,x,src,sira

def pcm(veri):
    if not 512<=len(veri)<=32768 or len(veri)%2: raise ValueError('örnek sayısı')
    x=np.frombuffer(veri,dtype='<i2').astype('f8')
    if np.ptp(x)<2: raise ValueError('sessiz')
    return x/np.sqrt(np.mean(x*x))

def wav(yol):
    with wave.open(str(yol),'rb') as w:
        if (w.getnchannels(),w.getframerate(),w.getsampwidth())!=(1,8000,2):
            raise ValueError('8 kHz tek kanal PCM16 gerekli')
        if w.getnframes()>16384: raise ValueError('pencere')
        b=w.readframes(w.getnframes())
        if len(b)!=2*w.getnframes(): raise ValueError('eksik')
        return pcm(b)

def ses(x):
    # BAG-0008, tepe/hazirla.py, spectrum ve nonuniform.
    x=np.asarray(x,dtype='f8')
    if x.ndim!=1 or not 256<=len(x)<=16384 or not np.isfinite(x).all() or np.ptp(x)<1e-8:
        raise ValueError('kullanılabilir dalga yok')
    z=abs(np.fft.rfft(x,n=16384)[2::2])
    y=np.r_[np.repeat(z[:1024],2),z[1024:2048],z[2048:].reshape(1024,2).max(1)]
    return y.reshape(16,256).argmax(1).astype('u1').tobytes()

def piksel(x):
    # Her 8x8 nokta iki bit. Sınır kutusu dışında işlemsiz ham alan yok.
    x=np.asarray(x)
    if x.dtype!=np.uint8 or x.ndim!=2 or min(x.shape)<8 or x.size>4096*4096:
        raise ValueError('8 bit parlaklık düzlemi gerekli')
    if int(np.ptp(x))<16: raise ValueError('kontrastsız')
    y=np.asarray(Image.fromarray(x).resize((8,8),Image.Resampling.BOX),dtype=float)
    if np.ptp(y)<8: raise ValueError('uzamsal ayrıntı yok')
    d=np.rint(3*(y-y.min())/np.ptp(y)).astype('u1')
    return (d.reshape(16,4)@np.array([1,4,16,64],'u1')).tobytes()

def kare(raw,w,h,fmt='RGB'):
    if fmt not in ('RGB','GRAY','YUYV') or min(w,h)<8 or w*h>4096*4096:
        raise ValueError('biçim')
    if len(raw)!=w*h*{'RGB':3,'GRAY':1,'YUYV':2}[fmt] or (fmt=='YUYV' and w%2):
        raise ValueError('tam kare değil')
    buf=np.frombuffer(raw,'u1')
    if fmt=='RGB': y=np.asarray(Image.frombytes('RGB',(w,h),raw).convert('L'))
    else: y=buf[::2 if fmt=='YUYV' else 1].reshape(h,w)
    return piksel(y)

def png(raw):
    if len(raw)>1048576: raise ValueError('dosya büyük')
    if not raw.startswith(bytes.fromhex('89504e470d0a1a0a')) or not raw.endswith(bytes.fromhex('0000000049454e44ae426082')):
        raise ValueError('PNG sınırı eksik')
    with Image.open(io.BytesIO(raw),formats=['PNG']) as check:
        if check.width*check.height>1024*1024:raise ValueError('boyut')
        check.verify()
    with Image.open(io.BytesIO(raw),formats=['PNG']) as im:
        if im.width*im.height>1024*1024 or im.n_frames!=1: raise ValueError('boyut')
        im=im.convert('RGBA')
        out=Image.new('RGBA',im.size,'white')
        out.alpha_composite(im)
        return np.asarray(out.convert('L'))

def metin(x):
    if not isinstance(x,str) or len(x)>4096: raise ValueError('metin')
    d=unicodedata.normalize('NFC',' '.join(x.split())).translate(str.maketrans('Iİ','ıi')).lower()
    if not d: raise ValueError('boş')
    return hashlib.blake2b(d.encode(),digest_size=16,person=b'BAG-metin-01').digest()

def acik_piksel(b):
    return ((np.frombuffer(b,'u1')[:,None]>>np.arange(0,8,2))&3).ravel()

def yakin(t,x,galeri,serbest=False):
    if not galeri:return None
    if t==MET:return galeri.index(x) if x in galeri and (serbest or galeri.count(x)==1) else None
    if t==SES:
        q=np.frombuffer(x,'u1').astype(int)
        d=[int((np.abs(np.frombuffer(b,'u1')-q)>2).sum()) for b in galeri]
        sinir=10
    else:
        q=acik_piksel(x)
        d=[int(np.abs(acik_piksel(b)-q).sum()) for b in galeri]
        sinir=17
    j=int(np.argmin(d))
    if not serbest and (d[j]>sinir or d.count(d[j])>1):return None
    return j
