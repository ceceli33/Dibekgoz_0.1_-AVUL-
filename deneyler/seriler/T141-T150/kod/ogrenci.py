"""Öğrenciye gelenler adres, bağlam, üç içerik, bir işlem sonucu ve istenen geç yanıtlardır."""
from pathlib import Path
import struct,sys,zlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'T131-T140'/'kod'))
from birlesik import Hat140
from gecici import Gecici

MOD=('uc','t140','donuk','iki','tek','sirali','ayni','sabit')
BAS=struct.Struct('<4sBIH')
SAT=struct.Struct('<BB3bBI')
IST=struct.Struct('<IBBBB')
class Beklet(Gecici):
    def kanit(self,k,olay,yon):
        return super().kanit(k,olay,0) # Yazımı yalnız aşağıdaki denetim belirler.
    def etkinlestir(self,k,ad):
        d=self._d[k]
        d.yedek,d.etkin=d.etkin,ad

class Ogrenci:
    def __init__(self,h,seed,mod):
        self.mod=mod
        self.a=Hat140(h,seed*17+3,'guvensiz' if mod=='sabit' else 'ana')
        if mod!='t140':self.a.b=Beklet()
        self.a.basla()
        self.ek=0
        # aday, birincil destek, üç yolun net işareti, sonraki yol, adayın açılış olayı
        self.haf=[self.bos() for _ in range(10)]
        self.istenen={}
    @staticmethod
    def bos():return [255,0,0,0,0,0,0]
    def al(self,kimlik,r):
        if self.mod=='sirali' and self.istenen:kimlik=next(iter(self.istenen))
        q=self.istenen.pop(kimlik,None)
        if q is None or r is None:return False
        k,v,l,act=q
        s=self.haf[k]
        if s[0]!=v or kimlik<s[6]:return False
        # Sadece aday ve etkin cevap farklı bir eylem beklediğinde ölçüm istendi.
        s[2+l]=max(-4,min(4,s[2+l]+(1 if r else -1)))
        return True
    def adim(self,k,c,duyu,eylem):
        eski,v,son,ek,j,act,r,oy,sup,ay=self.a.isle(k,c,duyu,eylem)
        bas=(eski,v,son,ek,j,act,-1 if r is None else r,oy,sup,ay)
        if self.mod in ('donuk','t140'):return bas,None
        s=self.haf[k]
        t=self.a.t
        istek=None
        if oy==1 and eski!=v:
            if s[0]!=v:
                if s[1]>0:s[1]-=1
                if not s[1]:
                    s=self.haf[k]=[v,0,0,0,0,(t+k)%3,t]
            if s[0]==v:s[1]=min(10,s[1]+1)
        elif (oy==1 and eski==v) or (oy==-1 and v==s[0]):
            s[1]=max(0,s[1]-1)
            if not s[1]:s=self.haf[k]=self.bos()
        destek=sum(int(x>0) for x in s[2:5])
        izin=(max(s[2:5])>=3 if self.mod=='tek' else destek>=(2 if self.mod=='iki' else 3))
        if s[1]>=3 and izin and s[0]==v and oy==1:
            son=v
            self.a.b.etkinlestir(k,v)
            self.haf[k]=self.bos()
        elif s[1]>=2 and s[0]==v and oy==1 and eski!=v and self.ek<t//4:
            assert self.a.tahmin[eski][j]!=act
            bek={a[2] for a in self.istenen.values() if a[0]==k}
            yollar=[(s[5]+i)%3 for i in range(3)]
            if self.mod=='tek':yollar=[k%3]
            l=next((i for i in yollar if i not in bek and (s[2+i]<=0 or self.mod=='tek')),None)
            if l is not None:
                self.ek+=1
                s[5]=(l+1)%3
                self.istenen[t]=(k,v,l,act)
                istek=(t,l)
        assert self.ek<=t//4
        return (eski,v,son,*bas[3:]),istek
    def dump(self):
        raw=self.a.dump()
        parts=[BAS.pack(b'AV15',MOD.index(self.mod),self.ek,len(raw)),raw]
        if self.mod!='t140':
            parts.extend(SAT.pack(*s) for s in self.haf)
            parts.extend(IST.pack(i,*r) for i,r in self.istenen.items())
        b=b''.join(parts)
        return b+struct.pack('<I',zlib.crc32(b))
    @classmethod
    def restore(cls,raw):
        if not BAS.size+4<len(raw)<=65536 or zlib.crc32(raw[:-4])!=int.from_bytes(raw[-4:],'little'):
            raise ValueError('Hasarlı kayıt')
        m,mo,ek,L=BAS.unpack_from(raw)
        if m!=b'AV15' or mo>=len(MOD):raise ValueError('Biçim')
        obj=cls.__new__(cls); obj.mod=MOD[mo];obj.ek=ek; obj.istenen={}
        off=BAS.size
        obj.a=Hat140.restore(raw[off:off+L]);off+=L
        if obj.mod!='t140':
            obj.a.b.__class__=Beklet
            obj.haf=[]
            for _ in range(10):
                s=list(SAT.unpack_from(raw,off));off+=SAT.size
                if s[0] not in (*range(10),255) or s[1]>10 or s[5]>=3 or s[6]>obj.a.t:raise ValueError('Satır')
                obj.haf.append(s)
            while off+IST.size<=len(raw)-4:
                i,k,v,l,a=IST.unpack_from(raw,off);off+=IST.size
                if i>obj.a.t or i in obj.istenen or max(k,v)>9 or l>2 or a>1:raise ValueError('İstek')
                obj.istenen[i]=(k,v,l,a)
        if off!=len(raw)-4 or ek>obj.a.t//4:raise ValueError('Eksik kayıt')
        return obj
