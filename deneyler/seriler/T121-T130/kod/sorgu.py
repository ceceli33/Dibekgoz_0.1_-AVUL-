"""T129. Algı, beklenti ve geri alınabilir karar. Ortamın doğru cevabını görmez."""
from pathlib import Path
import sys, struct, zlib
ROOT=Path(__file__).resolve().parent
TABAN=ROOT.parents[1]/'T111-T120'/'kod'
sys.path.insert(0,str(TABAN))
from hat import Hat
from duyu import SES, MET, paket, metin
from koru import Koru

def kosullar(n):
    return [metin('deneme '+str(i)) for i in range(n)]

def beklenti(ag,adaylar,n):
    t={k:tuple(ag.predict(k,c) for c in kosullar(n)) for k in adaylar}
    if any(a is None for row in t.values() for a in row):raise ValueError('Öğrenilmemiş bağlam')
    return t

def sorgula(t,k,eski,dene,kol):
    """dene(tür, referans veya None, bağlam, eylem) sadece ödül bitini döndürür."""
    if kol=='dondur':return None,False,False,()
    secici=kol!='sabit4'
    duzelt=kol in ('dort','sabit4','etkin','ayni')
    gec_basla=kol=='gec'
    n=len(t[eski])
    gecmis=[]
    def al(yol,ref,j,a):
        y=dene(yol,ref,j,a)
        if y not in (0,1):raise ValueError('İkili sonuç gerekli')
        gecmis.append((yol,j,a,y))
        return y
    ters=False
    if duzelt:
        refs=[q for q in t if q!=k][:3]
        # Üç sabit tanıdık referans. Bunlarda da hata olursa yön bilgisi bozulabilir.
        ters=sum(al('ref',q,j,t[q][j]) for j,q in enumerate(refs))<=1
    kalan=list(t)
    sec=list(range(n))
    suphe=False
    for i in range(4):
        if len(kalan)<=1:break
        if secici:
            def denge(j):return abs(2*sum(t[q][j] for q in kalan)-len(kalan))
            j=min(sec,key=denge)
            if denge(j)==len(kalan):break
        else:j=i
        sec.remove(j)
        a=t[eski][j]
        sonuc=al('gec_ara' if gec_basla else 'ara',None,j,a)^int(ters)
        suphe|=not sonuc
        kalan=[q for q in kalan if (t[q][j]==a)==bool(sonuc)]
    aday=kalan[0] if len(kalan)==1 and kalan[0]!=eski else None
    return aday,suphe,ters,tuple(gecmis)

def karar(t,b,k,dene,kol,ilk=1):
    """Bir sorguda nihai yanıta ulaş. Üç kabul gelmeden ana kayıt değişmez."""
    eski=b.oku(k)
    aday,suphe,ters,iz=sorgula(t,k,eski,dene,kol)
    iz=list(iz)
    if aday is None:return eski,suphe,ters,False,iz
    if kol=='dogrudan':return aday,suphe,ters,True,iz
    if not b.oner(k,aday,ilk):raise RuntimeError('Yeni adayın olay numarası geçersiz')
    ayiran=[j for j in range(len(t[eski])) if t[eski][j]!=t[aday][j]]
    if not ayiran:raise AssertionError('Ayrılamayan aday önerildi')
    for i in range(5):
        j=ayiran[i%len(ayiran)]
        a=t[aday][j] if i%2==0 else t[eski][j]
        yol='anlik' if kol in ('ayni','refsiz') else 'gec'
        val=dene(yol,None,j,a)
        if val not in (0,1):raise ValueError('İkili sonuç gerekli')
        iz.append((yol,j,a,val))
        dogru=val^int(yol=='anlik' and ters)
        oy=1 if bool(dogru)==(a==t[aday][j]) else -1
        if not b.kanit(k,aday,ilk+1+i,oy):raise RuntimeError('Tekrarlanan kanıt')
        if not b.durum(k)['acik']:break
    if b.durum(k)['acik']:raise AssertionError('Açık kalan karar')
    return b.oku(k),suphe,ters,True,iz

class Hat130:
    """Eski algı yolu ve güvenli geri dönüşü olan sözcük belleği."""
    def __init__(self,h,n=8):
        self.h=h
        self.n=n
        self.t=beklenti(h.net,h.g[MET],n)
        self.b=Koru()
        self.sayac=1
        for k in self.t:self.b.basla(k,k)
    def oku(self,p):
        k=self.h.oku(p)
        return None if k is None else self.b.oku(k)
    def yokla(self,p,dene,kol='etkin'):
        k=self.h.oku(p)
        if k is None:return None,False,False,False,[]
        if kol not in ('etkin','gec','ayni','refsiz','sabit4','dort'):raise ValueError('kalıcı kol')
        if self.sayac>2**32-8:raise OverflowError('Yeni kimlik alanı gerekli')
        no=self.sayac
        self.sayac+=6
        return karar(self.t,self.b,k,dene,kol,no)
    def dump(self):
        h=self.h.dump()
        b=self.b.dump()
        body=struct.pack('<4sBIII',b'AV13',self.n,self.sayac,len(h),len(b))+zlib.compress(h+b,9)
        return body+struct.pack('<I',zlib.crc32(body))
    @classmethod
    def restore(cls,raw):
        if not 21<len(raw)<65536 or zlib.crc32(raw[:-4])!=int.from_bytes(raw[-4:],'little'):
            raise ValueError('Kayıt kontrolü')
        m,n,seq,u,v=struct.unpack('<4sBIII',raw[:17])
        if m!=b'AV13' or n not in (4,8) or seq<1 or u+v>65536:raise ValueError('Sürüm')
        dec=zlib.decompressobj()
        try:r=dec.decompress(raw[17:-4],u+v+1)
        except zlib.error as e:raise ValueError('İçerik') from e
        if not dec.eof or dec.unused_data or len(r)!=u+v:raise ValueError('Eksik ya da fazla veri')
        y=cls(Hat.restore(r[:u]),n)
        y.b=Koru.restore(r[u:])
        y.sayac=seq
        for k in y.t:
            if y.b.oku(k) not in y.t:raise ValueError('Yabancı sözcük')
        return y
