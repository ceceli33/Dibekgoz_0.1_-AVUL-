"""Donmuş doğrusal modelin ara durumuna müdahale. Yalnız ölçüm.
Birinci bağı değiştirilen dünyanın iç durumunu asıl dünyaya verir.
Doğru ara simgeler hiçbir aşamada modelin girişine eklenmez.
"""
from sinav import *
from dogrula import FRESH
from merkez import I

def resume(p,x,q,h,t):
    # Hedef yok. Kalan turları doğrudan eşdeğer bir NumPy hesabıyla tamamla.
    v=I[np.lib.stride_tricks.sliding_window_view(x,3,axis=1)]
    k,l,vv=np.einsum('mn,btnd->mbtd',soft(p['F']),v)
    query=I[q]
    for j in range(t,3):
        params=query.reshape(len(x),-1)@p['A'][j]+p['bias'][j]
        a,b=(soft(params[:,:8].reshape(-1,2,4))@np.concatenate([query,h[:,None]],1)).transpose(1,0,2)
        joint=(k*a[:,None]).sum(2)*(l*b[:,None]).sum(2)
        message=(joint[:,:,None]*vv).sum(1)
        g=1/(1+np.exp(-params[:,8:]))
        h=(1-g)*h+g*message
        h=h/np.sqrt(np.sum(h*h,axis=1,keepdims=True)+.0004)
    return h.argmax(-1)

def trial(args):
    d,seed=args
    with np.load(d/f'mixed_{seed}.npz') as f:p=dict(f)
    before=digest(p)
    out={'tohum':seed}
    for slot in [0,1]:
        z=make(851000+slot,8,False)
        x,xp,q,y,alt=edits(z,slot,np.random.default_rng(852000+slot))
        x,xp=[np.repeat(a,3,axis=0) for a in (x,xp)]
        flat=q.reshape(-1,3)
        ys=[]
        gates=[]
        for i in range(0,len(x),48):
            sl=slice(i,i+48)
            v,base=run(p,x[sl],flat[sl],'linear',trace=True)
            u,donor=run(p,xp[sl],flat[sl],'linear',trace=True)
            vals=[v.argmax(1),u.argmax(1)]
            for t in [1,2]:
                assert np.array_equal(resume(p,x[sl],flat[sl],base[t-1][-1],t),v.argmax(1))
                vals.append(resume(p,x[sl],flat[sl],donor[t-1][-1],t))
            ys.append(np.stack(vals))
            gates.append(np.concatenate([f[2] for f in base],axis=1))
        b,a,u,v=np.concatenate(ys,1).reshape(4,N,3)
        out['bag'+str(slot+1)]={'taban_ve_es':int(((b==y)&(a==alt)).sum()),
            'kapilar':np.concatenate(gates).mean(0).round(5).tolist(),
            'es_hedefe_gecis':[int((r[:,:2]==alt[:,:2]).sum()) for r in (u,v)],
            'asil_hedef_korundu':[int((r[:,:2]==y[:,:2]).sum()) for r in (u,v)],
            'ilgisiz_korundu':[int((r[:,2]==y[:,2]).sum()) for r in (u,v)]}
    assert digest(p)==before
    return out

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        results=list(pool.map(trial,[(Path(sys.argv[1]),seed) for seed in FRESH]))
    with open(sys.argv[3],'x') as f:json.dump(results,f,indent=1)
