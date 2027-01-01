"""YEDEK (J=1: iç döngü ve hata düzeltme yok; yalnız kalabalık payıyla tek yazma + adres güçlenmesi, 62 gizli birim). A kolu: çakışmasını ayıklayan ve kullandığı adresi güçlendiren geçici bellek.
Kalıcı ağırlıklar  a,k (adres ağı 3→62→16), w (mesaj 40→16), m (1×2 yazma adımı), c (2×16 adres güçlenme yasası)
Anlık iz           C [N,8,16] yazma payları, M = K_gözlemᵀ C [N,16,16]
Her okuma çağrısında 2 evre:
  g_d = exp(2·tanh((c0_d + c1_d·log(ε+ |M_d|²/ort|M|²))/2))      önceki M'de çok kullanılan adres yönü güçlenir (ilk evrede 1)
  K = K0·g ;  A = K_gözlem K_gözlemᵀ ;  p_i = 1/(Σ_j|A_ij|+0,05)      kalabalık adrese küçük pay
  J kez:  D ← η_j·p·(V − A C) + β_j·D ;  C ← C + D                   yalnız henüz bilinmeyen kısım yazılır
  R = K M
Satır sırasından bağımsız; görevler ve sorgular arasında durum taşınmaz. Yalnız NumPy."""
import numpy as np
import avul
H,J,FAZ=62,1,2
def init(seed):
    q=avul.init(seed)
    p={k:v for k,v in q.items() if k.split('_')[0] in ('a','k','w')}
    p['a']=p['a'][:,:H].copy();p['a_b']=p['a_b'][:H].copy();p['k']=(p['k'][:H]*np.sqrt(64/H)).astype('f')
    p['m']=np.tile(np.array([[.4,-1.]],'f'),(J,1));p['c']=np.zeros((2,16),'f')
    return p
def kazanc(p,M):
    e=np.einsum('nij,nij->ni',M,M)/16;o=e.mean(1,keepdims=True)+1e-4
    r=e/o+.01;q=np.tanh(.5*(np.log(r)*p['c'][1]+p['c'][0]))
    return np.exp(2*q),(e,o,r,q)
def yaz(p,ko,v):
    A=ko@ko.swapaxes(1,2);s=1/(np.abs(A).sum(2,keepdims=True)+.05)
    eta=np.exp(p['m'][:,0]);beta=.5+.5*np.tanh(.5*p['m'][:,1])
    C=np.zeros_like(v);D=C;iz=[]
    for j in range(J):
        E=v-A@C if j else v
        Y=E*(s*eta[j])+(D*beta[j] if j else 0)
        iz.append((E,C,D));D=Y;C=C+D
    return C,(A,s,eta,beta,iz)
def read(p,x,h,state,t,train):
    n=len(x)
    if state is None:
        coords=x[:,:,:3].reshape(-1,3)
        a,da=avul.act(coords@p['a']+p['a_b']);k0=np.tanh(a@p['k']+p['k_b']).reshape(n,9,16);M=None
    else: M,k0=state;coords=a=da=None
    norm=np.tanh(h[:,:8]).reshape(-1,40);v=(norm@p['w']+p['w_b']).reshape(n,8,16);ev=[]
    for _ in range(FAZ):
        if M is None: g=q=None;k=k0
        else: g,q=kazanc(p,M);k=k0*g[:,None]
        M0=M;C,z=yaz(p,k[:,:8],v);M=k[:,:8].swapaxes(1,2)@C;ev.append((M0,g,q,k,C,z,M))
    return k@M,(M,k0),((coords,a,da,k0,norm,ev) if train else None)
def backward(p,cache,dr,dstate):
    coords,a,da,k0,norm,ev=cache;n=len(k0);G={x:np.zeros_like(p[x]) for x in p}
    k,M=ev[-1][3],ev[-1][6]
    dM=k.swapaxes(1,2)@dr;dk=dr@M.swapaxes(1,2);dk0=np.zeros_like(k0);dv=0
    if dstate is not None: dM=dM+dstate[0];dk0+=dstate[1]
    for M0,g,q,k,C,(A,s,eta,beta,iz),M in ev[::-1]:
        ko=k[:,:8];dC=ko@dM;dk[:,:8]+=C@dM.swapaxes(1,2);dD=0;ds=0;Eb=[]
        for j in range(J-1,-1,-1):
            E,C0,D0=iz[j]
            dD=dC+(dD*beta[j+1] if j<J-1 else 0)
            u=(E*dD).sum(2,keepdims=True)
            G['m'][j,0]+=eta[j]*(u*s).sum();G['m'][j,1]+=(D0*dD).sum()*beta[j]*(1-beta[j])
            ds=ds+eta[j]*u;dE=dD*(s*eta[j]);dv=dv+dE
            if j:Eb.append((dE,C0));dC=dC-A@dE
        dA=(-np.concatenate([e for e,_ in Eb],2)@np.concatenate([c for _,c in Eb],2).swapaxes(1,2) if Eb else 0)-ds*s*s*np.sign(A)
        dk[:,:8]+=(dA+dA.swapaxes(1,2))@ko
        if g is None: dk0+=dk;dM=None
        else:
            dk0+=dk*g[:,None];e,o,r,qt=q
            dq=np.einsum('nij,nij->nj',dk,k0)*g*(1-qt*qt)
            G['c'][0]+=dq.sum(0);G['c'][1]+=(dq*np.log(r)).sum(0)
            y=dq*p['c'][1]/r;de=y/o-(y*e).sum(1,keepdims=True)/(o*o)/16
            dM=de[:,:,None]*M0*(2/16)
        dk=np.zeros_like(k0)
    def back(key,x,d): G[key]+=x.T@d;G[key+'_b']+=d.sum(0);return d@p[key].T
    dh=np.zeros((n,9,40),dtype=dr.dtype);dh[:,:8]=(back('w',norm,dv.reshape(-1,16))*(1-norm*norm)).reshape(-1,8,40)
    if coords is None: return dh,(dM,dk0),G
    back('a',coords,back('k',a,(dk0*(1-k0*k0)).reshape(-1,16))*da)
    return dh,None,G
