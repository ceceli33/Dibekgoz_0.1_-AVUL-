"""Single shared recurrent cell. The address map is a differentiable function of
the hidden messages at the beginning of each stage, local to ONE query."""
import numpy as np
def init(seed):

    rng=np.random.default_rng(seed)
    p={}
    for name,n,d,gain in [('a',3,64,1.5),('k',64,16,1.15),('e',5,64,1.4),('h',64,40,1.),('w',40,16,.90),('u',56,88,1.),('v',88,40,.60),('r',40,92,1.),('o',92,1,.65)]:
        p[name]=(rng.standard_normal((n,d))*(gain/np.sqrt(n))).astype('f')
        p[name+'_b']=np.zeros(d,'f')
    p['a']=p['a'][:,:57].copy()
    p['a_b']=p['a_b'][:57].copy()
    p['k']=(p['k'][:57]*np.sqrt(64/57)).astype('f')
    p['m']=np.full(1,.4,'f')
    p['c']=np.zeros((2,4,16),'f')
    return {('A_' if k.split('_')[0] in ('a','k','w','m','c') else 'B_')+k:v for k,v in p.items()}
def act(x,train):
    a=np.tanh(.5*x)*.5+.5
    return x*a,(a*(1.+x*(1.-a)) if train else None)
def cell(p,x,train,span,trace=None):
    n=len(x)
    def dense(k,t):return t@p[k]+p[k+'_b']
    flat=x.reshape(-1,5)
    a,da=act(dense('A_a',flat[:,:3]),train)
    K=np.tanh(dense('A_k',a)).reshape(n,9,16)
    B=K[:,:8]
    H=B@B.swapaxes(1,2)
    L=1./(np.abs(H).sum(2,keepdims=True)+.05)
    eta=np.exp(p['A_m'][0])
    P=(B*(L*eta)).swapaxes(1,2)[:,None]
    e,de=act(dense('B_e',flat),train)
    h=dense('B_h',e)
    hist=[];c=p['A_c']
    for t in range(12):
        hn=np.tanh(h)
        src=hn.reshape(n,9,40)[:,:8].reshape(-1,40)
        v=dense('A_w',src).reshape(n,8,4,4).swapaxes(1,2)
        ctx=None
        if t%span==0:
            M=P@v
            E=(M*M).mean(-1);O=E.mean(-1,keepdims=True)+1e-4
            U=E/O+.01
            ln=np.log(U)
            q=np.tanh(.5*(ln*c[1]+c[0]))
            G=np.exp(2*q)
            k=K[:,None]*G[:,:,None,:]
            A=k@k[:,:,:8].swapaxes(2,3)
            S=1./(np.abs(A[:,:,:8]).sum(-1,keepdims=True)+.05)
            R=A*(S.swapaxes(2,3)*eta)
            if train:ctx=(M,E,O,U,ln,q,G,k,A,S)
            if trace is not None:trace.append((t,R.copy()))
        read=(R@v).swapaxes(1,2).reshape(-1,16)
        inp=np.concatenate((hn,read),axis=1)
        z,dz=act(dense('B_u',inp),train)
        h=h+dense('B_v',z)
        if train:hist.append((hn,src,v,ctx,R,inp,z,dz))
    last=h.reshape(n,9,40)[:,-1].copy()
    out,do=act(dense('B_r',last),train)
    return dense('B_o',out),((flat,a,da,K,B,H,L,eta,P,e,de,hist,last,out,do) if train else None)
def backward(p,cache,dy):
    flat,a,da,K,B,H,L,eta,P,e,de,hist,last,out,do=cache
    n=len(dy)
    g={k:np.zeros_like(v) for k,v in p.items()}
    def linear(k,x,d):
        g[k]+=x.T@d;g[k+'_b']+=d.sum(0)
        return d@p[k].T
    dh=np.zeros((n,9,40),dtype=dy.dtype)
    dh[:,-1]=linear('B_r',last,linear('B_o',out,dy)*do)
    dh=dh.reshape(-1,40)
    dR=0.;dP=0.;dK=np.zeros_like(K)
    for hn,src,v,ctx,R,inp,z,dz in reversed(hist):
        di=linear('B_u',inp,linear('B_v',z,dh)*dz)
        dr=di[:,40:].reshape(n,9,4,4).swapaxes(1,2)
        dv=R.swapaxes(2,3)@dr
        dR=dR+dr@v.swapaxes(2,3)
        if ctx is not None:
            M,E,O,U,ln,q,G,k,A,S=ctx
            g['A_m'][0]+=(dR*R).sum()
            dA=dR*(S.swapaxes(2,3)*eta)
            dA[:,:,:8]-=(dR*R).sum(2)[...,None]*S*np.sign(A[:,:,:8])
            dk=dA@k[:,:,:8]
            dk[:,:,:8]+=dA.swapaxes(2,3)@k
            dK+=(dk*G[:,:,None,:]).sum(1)
            dpre=(dk*k).sum(2)*(1.-q*q)
            g['A_c'][0]+=dpre.sum(0);g['A_c'][1]+=(dpre*ln).sum(0)
            dU=dpre*p['A_c'][1]/U
            dE=dU/O-(dU*E).sum(2,keepdims=True)/(16*O*O)
            dM=dE[...,None]*M*.5
            dv+=P.swapaxes(2,3)@dM
            dP=dP+(dM@v.swapaxes(2,3)).sum(1)
            dR=0.
        dn=linear('A_w',src,dv.swapaxes(1,2).reshape(-1,16))
        dhn=di[:,:40]
        dhn.reshape(n,9,40)[:,:8]+=dn.reshape(n,8,40)
        dh+=dhn*(1.-hn*hn)
    linear('B_e',flat,linear('B_h',e,dh)*de)
    g['A_m'][0]+=(dP*P[:,0]).sum()
    dH=-(dP*P[:,0]).sum(1)[:,:,None]*L*np.sign(H)
    dK[:,:8]+=dP.swapaxes(1,2)*(L*eta)+(dH+dH.swapaxes(1,2))@B
    linear('A_a',flat[:,:3],linear('A_k',a,(dK*(1.-K*K)).reshape(-1,16))*da)
    return g
