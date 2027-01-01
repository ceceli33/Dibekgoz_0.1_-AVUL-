"""One shared cell. A sample never reads another sample. Only the learned
projections can decide the sign or size of a row-specific gain adjustment."""
import numpy as np
import avul
def init(seed):
    q=avul.init(seed)
    p={k:v for k,v in q.items() if k.split('_')[0] in ('a','k','w')}
    p['a']=p['a'][:,:57].copy();p['a_b']=p['a_b'][:57].copy()
    p['k']=(p['k'][:57]*np.sqrt(64/57)).astype('f')
    p['m']=np.full(1,.4,'f')
    p['gate']=np.zeros((56,4),'f')
    p['gate_b']=np.zeros(4,'f')
    return p
def read(p,x,h,state,t,train,shared=False,replace=None):
    n=len(x)
    if state is None:
        coords=x[:,:,:3].reshape(-1,3)
        a,da=avul.act(coords@p['a']+p['a_b'])
        K=np.tanh(a@p['k']+p['k_b']).reshape(n,9,16)
        A=K@K[:,:8].swapaxes(1,2)
        S=1./(abs(A[:,:8]).sum(2,keepdims=True)+.05)
        R=A*S.swapaxes(1,2)*np.exp(p['m'][0])
        mask=1-np.eye(8,dtype=h.dtype)
        P=R[:,:8]*mask
        state=(K,A,S,R,mask,P)
    else:
        K,A,S,R,mask,P=state
        coords=a=da=None
    norm=np.tanh(h[:,:8]).reshape(-1,40)
    V=(norm@p['w']+p['w_b']).reshape(n,8,16)
    diff=V-P@V
    b=np.concatenate([norm,diff.reshape(-1,16)],axis=1)
    z=np.tanh(b@p['gate']+p['gate_b']).reshape(n,8,4)
    gain=1.+(z.mean(1,keepdims=True) if shared else z)
    if replace is not None:
        loc,values=replace
        gain[np.arange(n),loc]=values[:,t]
    msg=(V.reshape(n,8,4,4)*gain[...,None]).reshape(n,8,16)
    out=R@msg
    return out,state,((coords,a,da,state,norm,V,b,z,gain,msg,shared) if train else None)
def backward(p,cache,dr,dstate):
    coords,a,da,state,norm,V,b,z,gain,msg,shared=cache
    K,A,S,R,mask,P=state
    n=len(V)
    J={k:np.zeros_like(t) for k,t in p.items()}
    def back(k,x,d):
        J[k]=x.T@d;J[k+'_b']=d.sum(0)
        return d@p[k].T
    dm=(R.swapaxes(1,2)@dr).reshape(n,8,4,4)
    dz=(dm*V.reshape(n,8,4,4)).sum(-1)
    if shared:dz=dz.mean(1,keepdims=True)
    db=back('gate',b,(dz*(1-z*z)).reshape(-1,4))
    dd=db[:,40:].reshape(n,8,16)
    dv=(dm*gain[...,None]).reshape(n,8,16)+dd-P.swapaxes(1,2)@dd
    dn=back('w',norm,dv.reshape(-1,16))+db[:,:40]
    dh=np.zeros((n,9,40),dtype=dr.dtype)
    dh[:,:8]=(dn*(1.-norm*norm)).reshape(n,8,40)
    dR=dr@msg.swapaxes(1,2)
    dR[:,:8]-=(dd@V.swapaxes(1,2))*mask
    if dstate is not None:dR+=dstate
    if coords is None:return dh,dR,J
    J['m'][0]=(dR*R).sum()
    dA=dR*S.swapaxes(1,2)*np.exp(p['m'][0])
    dA[:,:8]-=(dR*R).sum(1)[:,:,None]*S*np.sign(A[:,:8])
    dK=dA@K[:,:8]
    dK[:,:8]+=dA.swapaxes(1,2)@K
    back('a',coords,back('k',a,(dK*(1-K*K)).reshape(-1,16))*da)
    return dh,None,J
