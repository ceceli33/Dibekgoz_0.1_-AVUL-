"""Test all tensors on synthetic inputs only. Not a model selection step."""
import numpy as np,time,sys,importlib
for name in sys.argv[1:]:
    mod=importlib.import_module(name)
    r=np.random.default_rng(22)
    p={k:a.astype('d') for k,a in mod.init(111).items()}
    if 'A_c' in p:p['A_c']+=r.normal(0,.05,p['A_c'].shape)
    if 'A_gate' in p:
        p['A_gate']+=r.normal(0,.06,p['A_gate'].shape)
    x=r.normal(size=(4,9,5));v=r.normal(size=(4,1))
    y,c=mod.forward(p,x,True)
    g=mod.backward(p,c,v)
    mx=0
    for k,t in p.items():
        w=r.normal(size=t.shape)
        w/=np.linalg.norm(w)
        h=1e-5
        p[k]=t+w*h;yp=mod.forward(p,x)[0]
        p[k]=t-w*h;ym=mod.forward(p,x)[0];p[k]=t
        exact=np.sum(g[k]*w)
        num=np.sum((yp-ym)*v)/(2*h)
        delta=abs(num-exact)/(1+abs(exact))
        if not np.isfinite(delta):raise ValueError(k)
        if delta>1e-5:print(k,delta,num,exact)
        mx=max(mx,delta)
    print(name,sum(a.size for a in p.values()),'max gradient discrepancy',mx)
    assert mx<1.e-5
    p=mod.init(111);x=r.normal(size=(96,9,5)).astype('f')
    t=time.process_time()
    for i in range(3):
        y,c=mod.forward(p,x,True); g=mod.backward(p,c,y)
    print('CPU ms per train step',1000*(time.process_time()-t)/3)
