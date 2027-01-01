"""Claude M12-A. Dört bağımsız adres ölçüsü. Tavan parametresi ve tüm tavan işlemleri çıkarıldı. Her okuma iki evre. """
import numpy as np
import avul
H,G=57,4
W=16//G
def init(seed):
    q=avul.init(seed)
    p={k:v for k,v in q.items() if k.split('_')[0] in ('a','k','w')}
    p['a']=p['a'][:,:H].copy();p['a_b']=p['a_b'][:H].copy();p['k']=(p['k'][:H]*np.sqrt(64/H)).astype('f')
    p['m']=np.full(1,.4,'f');p['c']=np.zeros((2,G,16),'f')
    return p
def olcu(p,M):
    e=(M*M).sum(3)/W;o=e.mean(2,keepdims=True)+1e-4
    r=e/o+.01;q=np.tanh(.5*(np.log(r)*p['c'][1]+p['c'][0]))
    return np.exp(2*q),(e,o,r,q)
def read(p,x,h,state,t,train):
    n=len(x)
    if state is None:
        coords=x[:,:,:3].reshape(-1,3)
        a,da=avul.act(coords@p['a']+p['a_b']);k0=np.tanh(a@p['k']+p['k_b']).reshape(n,1,9,16);M=None
    else: M,k0=state;coords=a=da=None
    norm=np.tanh(h[:,:8]).reshape(-1,40)
    v=(norm@p['w']+p['w_b']).reshape(n,8,16)
    V=v.reshape(n,8,G,W).swapaxes(1,2);eta=np.exp(p['m'][0]);ev=[]
    for _ in range(2):
        if M is None: g=q=None;k=k0
        else: g,q=olcu(p,M);k=k0*g[:,:,None]
        ko=k[:,:,:8];A=ko@ko.swapaxes(2,3);s=1/(np.abs(A).sum(3,keepdims=True)+.05)
        C=V*(s*eta);M0=M;M=ko.swapaxes(2,3)@C;ev.append((M0,g,q,k,A,s,C,M))
    R=(k@M).swapaxes(1,2).reshape(n,9,16)
    return R,(M,k0),((coords,a,da,k0,norm,ev) if train else None)
def backward(p,cache,dr,dstate):
    coords,a,da,k0,norm,ev=cache;n=len(k0);J={x:np.zeros_like(p[x]) for x in p};eta=np.exp(p['m'][0])
    k,M=ev[-1][3],ev[-1][7];d=dr.reshape(n,9,G,W).swapaxes(1,2)
    dM=k.swapaxes(2,3)@d;dk=d@M.swapaxes(2,3);dk0=np.zeros_like(k0);dV=0
    if dstate is not None: dM=dM+dstate[0];dk0+=dstate[1]
    for M0,g,q,k,A,s,C,M in ev[::-1]:
        ko=k[:,:,:8];dC=ko@dM;dko=C@dM.swapaxes(2,3)
        J['m'][0]+=(dC*C).sum();u=s*eta;dV=dV+dC*u
        dA=-(dC*C).sum(3,keepdims=True)*s*np.sign(A);dko+=(dA+dA.swapaxes(2,3))@ko
        if dk is None: dk=np.zeros((n,G,9,16),dtype=dr.dtype)
        dk[:,:,:8]+=dko
        if g is None: dk0+=dk.sum(1,keepdims=True);dM=None
        else:
            dk0+=(dk*g[:,:,None]).sum(1,keepdims=True);e,o,r,t=q
            dq=(dk*k0).sum(2)*g*(1-t*t)
            J['c'][0]+=dq.sum(0);J['c'][1]+=(dq*np.log(r)).sum(0)
            y=dq*p['c'][1]/r;de=y/o-(y*e).sum(2,keepdims=True)/(o*o)/16
            dM=de[:,:,:,None]*M0*(2/W)
        dk=None
    def back(key,x,d): J[key]+=x.T@d;J[key+'_b']+=d.sum(0);return d@p[key].T
    dh=np.zeros((n,9,40),dtype=dr.dtype)
    dv=dV.swapaxes(1,2).reshape(n,8,16)
    dh[:,:8]=(back('w',norm,dv.reshape(-1,16))*(1-norm*norm)).reshape(-1,8,40)
    if coords is None: return dh,(dM,dk0),J
    back('a',coords,back('k',a,(dk0*(1-k0*k0)).reshape(-1,16))*da)
    return dh,None,J
