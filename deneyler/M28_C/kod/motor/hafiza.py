"""Bağlarca 9. Aynı iz açılımı, 32×32 bölgeler için sırayla hesaplanır."""
import numpy as np
from .bag import Net,M,D,K,support

class VerimliNet(Net):
    def layers(self):
        if self._cache is not None:return self._cache
        B=np.zeros((M,D,D),'d')
        z=np.zeros((M,D,141),'d')
        counts=self.g.trace(axis1=1,axis2=2)
        allh=[]; alls=[]
        for u in np.flatnonzero(counts):
            g=self.g[u].astype('d')
            B[u]=np.linalg.pinv(g,hermitian=True,rcond=1e-12)
            data=np.concatenate([self.w[u],100.*self.b[u,:,None]],axis=1)
            z[u]=B[u]@data
            for _ in range(2):z[u]+=B[u]@(data-g@z[u])
            h,s=support(g,B[u])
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
