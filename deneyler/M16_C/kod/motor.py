"""M15-C. Each row communicates through four groups of a single recurrent cell.
Test interventions are available only through the experiment interface.
"""
import numpy as np
def init(seed):
    rng=np.random.default_rng(seed)
    p={}
    for k,a,b,g in [('a',3,57,1.5),('k',57,16,1.15),('e',5,64,1.4),('h',64,40,1.),('w',40,16,.90),('u',56,72,1.),('v',72,40,.60),('r',40,120,1.),('o',120,1,.65),('gate',40,8,.65)]:
        p[k]=(rng.standard_normal((a,b))*(g/np.sqrt(a))).astype('f')
        p[k+'_b']=np.zeros(b,'f')
    p['c']=(rng.standard_normal((2,4,16))*.13).astype('f')
    p['m']=np.array([.4],'f')
    return p
def act(x):
    s=np.tanh(.5*x)*.5+.5
    return x*s, s*(1.+x*(1.-s))
def cell(p,x,train,mode='learned',probe=None):
    if probe is not None and train:raise ValueError('Interventions only on a diagnostic forward copy')
    n=len(x)
    def dense(k,t):return t@p[k]+p[k+'_b']
    flat=x.reshape(-1,5)
    ca,dca=act(dense('a',flat[:,:3]))
    base=np.tanh(dense('k',ca)).reshape(n,9,16)
    tc=np.tanh(p['c'])
    scale=np.exp(2.*tc)
    K=base[:,None,None]*scale[None,:,:,None]
    A=K@K[:,:,:,:8].swapaxes(3,4)
    S=1./(np.abs(A[:,:,:,:8]).sum(-1,keepdims=True)+.05)
    maps=A*(S.swapaxes(3,4)*np.exp(p['m'][0]))
    R0=maps[:,0];D=maps[:,1]-R0
    e,de=act(dense('e',flat));h=dense('h',e)
    prev=None;hist=[]
    for t in range(12):
        hn=np.tanh(h)
        src=hn.reshape(n,9,40)[:,:8].reshape(-1,40)
        v=dense('w',src).reshape(n,8,4,4).swapaxes(1,2)
        if t==0 or mode!='fixed':
            z=(.5*np.tanh(.5*dense('gate',src))+.5).reshape(n,8,2,4)
            rate=z[:,:,1,:]
            q=.5*(z[:,:,0,:]+rate)
            if t==0 or mode=='renew':a=q
            else:
                if probe is not None and probe.get('shift',False):rate=np.roll(rate,1,axis=1)
                a=prev+rate*(q-prev)
            R=R0+D*a.swapaxes(1,2)[:,:,None,:]
        else:a=prev
        if probe is not None:
            if 'mute' in probe:v[np.arange(n),:,probe['mute'],:]=0
            if 'trace' in probe:probe['trace'].append((a.copy(),rate.copy()))
        read=(R@v).swapaxes(1,2).reshape(-1,16)
        cat=np.concatenate((hn,read),axis=1)
        u,du=act(dense('u',cat));h=h+dense('v',u)
        if train:hist.append((hn,src,v,z,q,prev,a,R,cat,u,du))
        if t==5 and probe is not None and 'mid' in probe:
            probe['mid']=dense('o',act(dense('r',h.reshape(n,9,40)[:,-1]))[0])
        prev=a
    last=h.reshape(n,9,40)[:,-1].copy()
    out,do=act(dense('r',last))
    return dense('o',out),((mode,flat,ca,dca,base,tc,scale,K,A,S,maps,D,e,de,hist,last,out,do) if train else None)
def backward(p,cache,dy):
    mode,flat,ca,dca,base,tc,scale,K,A,S,maps,D,e,de,hist,last,out,do=cache
    n=len(dy)
    g={k:np.zeros_like(w) for k,w in p.items()}
    def linear(k,x,d):
        g[k]+=x.T@d;g[k+'_b']+=d.sum(0)
        return d@p[k].T
    dh=np.zeros((n,9,40),dtype=dy.dtype)
    dh[:,-1]=linear('r',last,linear('o',out,dy)*do)
    dh=dh.reshape(-1,40);dmaps=np.zeros_like(maps);da=0.
    for hn,src,v,z,q,prev,a,R,cat,u,du in reversed(hist):
        dc=linear('u',cat,linear('v',u,dh)*du)
        dr=dc[:,40:].reshape(n,9,4,4).swapaxes(1,2)
        dv=R.swapaxes(2,3)@dr
        dn=linear('w',src,dv.swapaxes(1,2).reshape(-1,16))
        dR=dr@v.swapaxes(2,3)
        part=dR*a.swapaxes(1,2)[:,:,None,:]
        dmaps[:,0]+=dR-part;dmaps[:,1]+=part
        da=da+(dR*D).sum(2).swapaxes(1,2)
        if prev is None or mode!='fixed':
            if prev is None or mode=='renew':dq=da;dupd=0.;da=0.
            else:
                rate=z[:,:,1,:]
                dq=da*rate;dupd=da*(q-prev);da=da*(1.-rate)
            dz=np.empty_like(z)
            dz[:,:,0,:]=.5*dq
            dz[:,:,1,:]=.5*dq+dupd
            dn+=linear('gate',src,(dz*z*(1.-z)).reshape(-1,8))
        hn_grad=dc[:,:40]
        hn_grad.reshape(n,9,40)[:,:8]+=dn.reshape(n,8,40)
        dh+=hn_grad*(1.-hn*hn)
    linear('e',flat,linear('h',e,dh)*de)
    g['m'][0]=(dmaps*maps).sum()
    dA=dmaps*(S.swapaxes(3,4)*np.exp(p['m'][0]))
    dA[:,:,:,:8]-=(dmaps*maps).sum(3)[...,None]*S*np.sign(A[:,:,:,:8])
    dK=dA@K[:,:,:,:8]
    dK[:,:,:,:8]+=dA.swapaxes(3,4)@K
    g['c']=(dK*K).sum((0,3))*2.*(1.-tc*tc)
    db=(dK*scale[None,:,:,None]).sum((1,2))
    linear('a',flat[:,:3],linear('k',ca,(db*(1.-base*base)).reshape(-1,16))*dca)
    return g
