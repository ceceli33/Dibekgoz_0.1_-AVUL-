"""AVUL 0.3'ün Links ağı, yeni geçici bellek ve iki seçimli karar öğrenmesi."""
from duyu import SES, GOR, WEB, MET, KAM, ac, yakin
from hipokampus import Bellek
from sinir import Ag
from links import Links
from yeni_ses import bul
import hashlib, json, zlib, struct

def adres(t,x):
    return hashlib.blake2b(bytes([t])+x,digest_size=16,person=b'BAG-yuva-01').digest()

class Hat:
    """Dört ayrı, sırası bağımsız 10'lu galeri. Beşinci sıra ek ses görünümü."""
    def __init__(self, galeri, seed):
        if (len(galeri)!=5 or any(len(g)!=10 or len(set(g))!=10 for g in galeri)
            or any(type(k)!=bytes or len(k)!=16 for g in galeri for k in g)):
            raise ValueError('izler')
        self.g=[None]+[list(g) for g in galeri]
        self.b=Bellek()
        self.l=Links(seed=seed,n=32)
        self.net=Ag()
        self.son=[None]*10

    def gozlem(self,ses,gor,web,met):
        # Tekrarlar kayıtlı olaylar arasında aynı kaynakla verilirse sayılmaz.
        # Eğitim düzeneği her görsel anahtar için artan sayaç sağlar.
        olay=[ac(p) for p in (ses,gor,web,met)]
        if [t for t,_,_,_ in olay]!=[SES,GOR,WEB,MET] or len({(s,n) for _,_,s,n in olay})!=1:
            raise ValueError('eş zamanlı dört giriş gerekli')
        kaynak=olay[0][2]
        a,v,w,t=[yakin(t,x,self.g[t]) for t,x,_,_ in olay]
        if None in (a,v,w,t):return False
        if self.son[v] is not None and kaynak<=self.son[v]:return False
        aa,vv,ww,tt=self.g[SES][a],self.g[GOR][v],self.g[WEB][w],self.g[MET][t]
        # Aynı olaydaki üç yazı için önce bir kopyayı hazırla.
        tmp=Bellek.restore(self.b.dump())
        for kanal,k,h in [(SES,aa,tt),(WEB,ww,vv),(MET,tt,aa)]:
            if not tmp.add(adres(kanal,k),h,kaynak):return False
        self.l.observe(v,a)
        self.b=tmp
        self.son[v]=kaynak
        return True

    def oku(self,p,*,serbest=False,ek_ses=None,karistir=False):
        tur,x,_,_=ac(p)
        if tur==KAM:tur=GOR
        if ek_ses is not None:
            if tur!=SES:raise ValueError('kanal')
            j=bul(ek_ses,self.g[5])
        else:j=yakin(tur,x,self.g[tur],serbest)
        if j is None:return None
        if tur==WEB:
            v=self.b.recall(adres(WEB,self.g[WEB][j]))
            if v not in self.g[GOR]:return None
            j=self.g[GOR].index(v)
            tur=GOR
        if tur==GOR:
            j=self.l.predict(j)
            if not 0<=j<10:return None
        if tur==MET:
            aa=self.b.recall(adres(MET,self.g[MET][j]))
            if aa not in self.g[SES]:return None
            j=self.g[SES].index(aa)
        if karistir:j=(j+1)%10
        return self.b.recall(adres(SES,self.g[SES][j]))

    def karar(self,p,baglam,**opts):
        t=self.oku(p,**opts)
        return None if t is None else self.net.predict(t,baglam)

    def cift(self,p,q,baglam):
        a1,a2=ac(p),ac(q)
        if a1[0]!=SES or a2[0] not in (GOR,WEB,KAM): raise ValueError('iki ayrı kanal gerekli')
        if a1[2:]!=a2[2:]:return None,None
        a=self.oku(p)
        v=self.oku(q)
        if a is None or a!=v:return None,None
        return a,self.net.predict(a,baglam)

    def alanlar(self):
        gal=b''.join(x for g in self.g[1:] for x in g)
        say=b''.join(struct.pack('<BI',int(a is not None),a or 0) for a in self.son)
        ag=zlib.compress(json.dumps(self.l.state(),allow_nan=False,separators=(',',':')).encode(),9)
        return dict(galeri=gal,sayac=say,hipokampus=self.b.dump(),bag=ag,sinir=self.net.dump())

    def dump(self):
        a=self.alanlar()
        r=b'BGT1'+struct.pack('<5I',*(len(x) for x in a.values()))+b''.join(a.values())
        return r+struct.pack('<I',zlib.crc32(r))

    @classmethod
    def restore(cls,raw):
        if (type(raw)!=bytes or not 28<=len(raw)<=131072 or raw[:4]!=b'BGT1'
            or int.from_bytes(raw[-4:],'little')!=zlib.crc32(raw[:-4])):raise ValueError('BGT1 kontrol')
        sizes=struct.unpack('<5I',raw[4:24])
        if sizes[:2]!=(800,50) or sum(sizes)+28!=len(raw):raise ValueError('bölüm')
        p=24
        parts=[]
        for n in sizes:
            parts.append(raw[p:p+n])
            p+=n
        gal,say,h,ag,net=parts
        y=cls([[gal[j:j+16] for j in range(i,i+160,16)] for i in range(0,800,160)],1)
        for j,(ok,a) in enumerate(struct.iter_unpack('<BI',say)):
            if ok>1 or (not ok and a):raise ValueError('sayaç')
            y.son[j]=a if ok else None
        y.net=Ag.restore(net)
        y.b=Bellek.restore(h)
        de=zlib.decompressobj()
        u=de.decompress(ag,65536)
        if not de.eof or de.unused_data:raise ValueError('ağ')
        state=json.loads(u)
        if state['n']!=32:raise ValueError('adres')
        y.l=Links.restore(state)
        return y
