"""M21 · Bağlarca 9. İşaretli ortak yazma ve izleri yazım sırasıyla açma."""
import hashlib
from pathlib import Path
import numpy as np

M,D,K=8,32,4
R=np.random.default_rng(808112).normal(size=(140,M+2*D))
T=np.triu_indices(D)
F=np.triu_indices(D,1)
E=np.triu_indices(K,1)
MAGIC=b'M21B9v1'
NW=M*D*140*11//8
SIZE=len(MAGIC)+NW+M*(2*D+len(T[0])+len(F[0])+1)+32

def pack(w):
    if w.min() < -1024 or w.max() > 1023:
        raise OverflowError("11 bit")
    a=w.ravel().astype('<u2').view('u1').reshape(-1,2)
    bits=np.unpackbits(a,axis=1,bitorder='little')[:,:11]
    return np.packbits(bits,bitorder='little').tobytes()

def unpack(raw):
    z=np.unpackbits(np.frombuffer(raw,'u1'),bitorder='little').reshape(-1,11)
    v=np.packbits(z,axis=1,bitorder='little').view('<u2').reshape(M,D,140)
    return ((v.astype('i2')^1024)-1024)

def _check(a,shape):
    if not isinstance(a,np.ndarray) or a.dtype!=np.int8 or a.shape!=shape:raise ValueError('int8, shape')

def support(g,pinv):
    # Üçgenleri yalnız yerel, işaretçe uyumlu komşulara genişlet.
    i,j=np.where(np.triu(g,1)!=0)
    col=np.arange(D)
    k0,k=np.where((col>j[:,None]) & (g[i]*g[j]==g[i,j,None]))
    i,j=i[k0],j[k0]
    l0,l=np.where((col>k[:,None]) & (g[i]*g[j]==g[i,j,None]) &
                  (g[i]*g[k]==g[i,k,None]))
    h=np.stack([i[l0],j[l0],k[l0],l],1)
    s=np.ones_like(h,dtype='f8')
    s[:,1:]=g[h[:,:1],h[:,1:]]
    # Gerçek bir etkinlik tam satır derecesinde kaldıraç değeri 1 taşır.
    z=(pinv[h]*s[:,:,None]).sum(1)
    leverage=(np.take_along_axis(z,h,axis=1)*s).sum(1)
    v=z@g
    np.add.at(v,(np.arange(len(v))[:,None],h),-s)
    ok=(np.abs(leverage-1)<1e-6)&(np.abs(v).max(1)<1e-6)
    return h[ok],s[ok]

class Net:
    def __init__(self):
        self.w=np.zeros((M,D,140),'i2')
        self.b=np.zeros((M,D),'i1')
        self.g=np.zeros((M,D,D),'i1')
        self.depth=np.zeros((M,D,D),'u1')
        self.age=np.zeros((M,D),'u1')
        self.mode=np.zeros(M,'u1')
        self._cache=None

    def dump(self):
        raw=(MAGIC+pack(self.w)+self.b.tobytes()+self.g[:,T[0],T[1]].tobytes()+
             self.depth[:,F[0],F[1]].tobytes()+self.age.tobytes()+self.mode.tobytes())
        return raw+hashlib.sha256(raw).digest()

    def save(self,path):
        Path(path).write_bytes(self.dump())

    @classmethod
    def load(cls,path):
        raw=Path(path).read_bytes()
        if len(raw)!=SIZE or not raw.startswith(MAGIC) or hashlib.sha256(raw[:-32]).digest()!=raw[-32:]:
            raise ValueError('M21B9 integrity')
        n=cls()
        start=len(MAGIC)
        n.w=unpack(raw[start:start+NW])
        off=start+NW
        for a,t in [(n.b,None),(n.g,T),(n.depth,F),(n.age,None),(n.mode,None)]:
            k=M*len(t[0]) if t is not None else a.size
            v=np.frombuffer(raw,a.dtype,k,off)
            if t is not None:
                a[:,t[0],t[1]]=v.reshape(M,-1)
                a[:,t[1],t[0]]=v.reshape(M,-1)
            else:a[:]=v.reshape(a.shape)
            off+=v.nbytes
        if off!=SIZE-32 or n.mode.max()>1:raise ValueError('M21B9 format')
        return n

    def learn(self,x):
        _check(x,(5,28))
        a=x.ravel()@R/270.
        load=self.g.trace(axis1=1,axis2=2)//K
        # Yük dengesi, tekrar eden kenarların ve zayıf derecenin engellenmesi.
        for u in np.argsort(3*load-a[:M],kind='stable'):
            if load[u]>=31:continue
            g=self.g[u]
            drive=a[M:M+D]-4*g.diagonal()
            drive[g.diagonal()>=7]=-np.inf
            cells=[]
            for _ in range(K):
                q=int(drive.argmax())
                if not np.isfinite(drive[q]):break
                cells.append(q)
                drive[g[q]!=0]=-np.inf
                drive[q]=-np.inf
            if len(cells)<K:continue
            s=np.where(a[M+D:][cells]>=0,1,-1).astype('i1')
            new=g.copy()
            new[np.ix_(cells,cells)]+=np.outer(s,s)
            if np.linalg.eigvalsh(new.astype('d'))[-(load[u]+1)]<1e-5:continue
            g[:]=new
            self.w[u,cells]+=s[:,None].astype('i2')*x.ravel()
            self.b[u,cells]+=s
            self.mode[u]=1
            # Yeni altı kenar başka bir yazımla paylaşılmaz. En çok 8×31 yazım var.
            cells=np.asarray(cells)
            i,j=cells[E[0]],cells[E[1]]
            self.depth[u,i,j]=self.depth[u,j,i]=1+int(load.sum())
            self.age[u,cells]=0
            self._cache=None
            return int(u)
        raise OverflowError('Uygun bağımsız dörtlü kalmadı')

    def layers(self):
        if self._cache is not None:return self._cache
        g=self.g.astype('d')
        B=np.linalg.pinv(g,hermitian=True,rcond=1e-12)
        data=np.concatenate([self.w,100.*self.b[...,None]],axis=2)
        z=B@data
        for _ in range(2):z+=B@(data-g@z)
        # Her yazma köşegen toplamını K artırır. Eksik çözümü döndürme.
        counts=self.g.trace(axis1=1,axis2=2)
        allh=[]; alls=[]
        for u in np.flatnonzero(counts):
            h,s=support(g[u],B[u])
            pol=(z[u,h,140]*s).sum(1)
            valid=np.abs(np.abs(pol)-100)<=5
            if K*np.count_nonzero(valid)!=counts[u]:
                raise ArithmeticError(f'{u}. bölgede iz sayısı doğrulanamadı')
            allh.append(h[valid]+u*D)
            alls.append(s[valid]*np.sign(pol[valid,None]))
        h=np.vstack(allh) if allh else np.empty((0,K),int)
        s=np.vstack(alls) if alls else np.empty((0,K))
        self._cache=(z[:,:,:140].reshape(M*D,5,28),h,s,B)
        return self._cache

    def rows(self):
        """Bütün izleri tekrarlarıyla, ilk yazımdan son yazıma doğru aç."""
        z,h,s,_=self.layers()
        u=h[:,:1]//D
        i,j=h[:,E[0]]%D,h[:,E[1]]%D
        labels=self.depth[u,i,j]
        times=labels[:,0]
        if (np.any(labels!=times[:,None]) or np.any(self.depth[u,j,i]!=labels)
                or np.count_nonzero(self.depth)!=2*labels.size):
            raise ArithmeticError('Kenar zamanları tutarsız')
        order=np.argsort(times)
        if not np.array_equal(times[order],np.arange(1,len(h)+1)):
            raise ArithmeticError('Yazım sıra numarası eksik veya tekrarlı')
        y=(z[h]*s[:,:,None,None]).sum(1)
        x=np.rint(y)
        if not (np.all(np.abs(y-x)<1e-5) and np.all((x>=-128)&(x<=127))):
            raise ArithmeticError('İzler int8 olarak geri kazanılamadı')
        return x[order].astype('i1')
