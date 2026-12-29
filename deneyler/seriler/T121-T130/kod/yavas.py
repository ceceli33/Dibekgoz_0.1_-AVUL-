"""Keşif kolu. Tekrarlanan bir yanlışın doğrudan ana cevaba geçmesini yavaşlatır."""
from deney import *
import zlib,struct

class Bekle:
    def __init__(self,y,esik=6):
        if esik not in (1,6):raise ValueError('Eşik')
        self.y,self.esik,self.puan,self.son=y,esik,{},{}
    def sor(self,p,olay,dene):
        k=self.y.h.oku(p)
        if k is None:return None,0
        if not 0<olay<2**32:raise ValueError('Olay')
        if self.son.get(k,0)>=olay:return self.y.b.oku(k),0
        if self.y.sayac>2**32-8:raise OverflowError('Sayaç')
        eski=self.y.b.oku(k)
        tmp=Koru.restore(self.y.b.dump())
        v,alarm,ters,aday,iz=karar(self.y.t,tmp,k,dene,'etkin',self.y.sayac)
        self.y.sayac+=6
        self.son[k]=olay
        a,n=self.puan.get(k,(None,0))
        if v!=eski and (n==0 or a==v):
            n+=1
            a=v
        else:n=max(0,n-1)
        if n>=self.esik:
            self.y.b=tmp
            n=0
        if n:self.puan[k]=(a,n)
        else:self.puan.pop(k,None)
        return self.y.b.oku(k),len(iz)
    def dump(self):
        raw=self.y.dump()
        head=struct.pack('<4sBH',b'BK13',self.esik,len(raw))
        row=bytearray()
        for k in sorted(self.y.t):
            a,n=self.puan.get(k,(bytes(16),0))
            row.extend(struct.pack('<I16sB',self.son.get(k,0),a,n))
        data=head+raw+bytes(row)
        return data+struct.pack('<I',zlib.crc32(data))
    @classmethod
    def restore(cls,raw):
        if len(raw)<221 or zlib.crc32(raw[:-4])!=int.from_bytes(raw[-4:],'little'):raise ValueError('Hasar')
        m,esik,n=struct.unpack('<4sBH',raw[:7])
        if m!=b'BK13' or len(raw)!=n+221:raise ValueError('Biçim')
        b=cls(Hat130.restore(raw[7:7+n]),esik)
        for k,(s,a,z) in zip(sorted(b.y.t),struct.iter_unpack('<I16sB',raw[7+n:-4]),strict=True):
            if z>=esik or (z and (a not in b.y.t or a==b.y.b.oku(k))) or (not z and a!=bytes(16)):
                raise ValueError('Puan')
            if z:b.puan[k]=(a,z)
            if s:b.son[k]=s
        return b

def test():
    OUT.mkdir(parents=True,exist_ok=True)
    kayit=defaultdict(Counter);sure=defaultdict(list)
    for seed in range(13500,13508):
        y,g,_=egit(seed,8)
        ilk=y.dump()
        pp=sunum(y.h)
        if seed==13500:
            demo=Bekle(y).dump()
            assert Bekle.restore(demo).dump()==demo
        for boy in (1,4,64):
            for deg in (False,True):
                for esik in (1,6):
                    b=Bekle(Hat130.restore(ilk),esik)
                    ad=f"{boy}_{int(deg)}_{esik}"
                    z=kayit[ad]
                    for j,k in enumerate(S):
                        diger=S[(j+3)%10]
                        r=random.Random(95000+seed*20+j)
                        ters=[r.random()<.15 for _ in range(64//boy)]
                        hata=False;ilk_donus=None
                        for i in range(64):
                            dogru,yanlis=(diger,k) if deg and i>=32 else (k,diger)
                            o=Dunya(g,dogru,yanlis,'ortak' if ters[i//boy] else 'temiz',{})
                            p=pp[k][i%5]
                            v,n=b.sor(p,1+i,o.dene)
                            assert n<=12
                            assert b.sor(p,1+i,o.dene)==(v,0)
                            if not deg or i<32:hata|=v!=k
                            if deg and not hata and i>=32 and v==diger and ilk_donus is None:ilk_donus=i-31
                            z.update(dict(deneme=1,eylem=n,yanlis_an=int(v!=dogru)))
                            if i in (2,31,63):
                                raw=b.dump()
                                z['orneklendi_bayt']=max(z['orneklendi_bayt'],len(raw))
                                b=Bekle.restore(raw)
                                assert b.dump()==raw and b.y.oku(p)==v
                        z.update(dict(n=1,erken_hata=int(hata),son_dogru=int(v==dogru),
                                 temiz_gecis=int(ilk_donus is not None)))
                        if ilk_donus is not None:sure[ad].append(ilk_donus)
                    for k in S:
                        if b.y.b.oku(k)!=k:
                            z['eski_sakli']+=int(b.y.h.oku(pp[k][0])==k)
                            z['etkin_farkli']+=1
                    assert z['eski_sakli']==z['etkin_farkli']
    for ad,z in kayit.items():
        z['ortanca']=statistics.median(sure[ad]) if sure[ad] else None
        print(ad,z['erken_hata'],z['temiz_gecis'],z['ortanca'],z['son_dogru'],z['orneklendi_bayt'])
    (OUT/'yavas.json').write_text(json.dumps(kayit,indent=2)+'\n')

if __name__=='__main__':
    if not __debug__:raise ValueError('Denetim gerekli')
    test()
