"""Kilitli sınav. İlk seçim yapılınca yalnız seçilen gözlem gerçek karar yoluna girer."""
from EGIT import root,check,digest,seeds,np,json,sys,Path,ProcessPoolExecutor
from motor.ag import forward,recall
from runpy import run_path
from itertools import permutations
import bellek,yeni,kopru
from motor.bag import Net
N=512;I=np.arange(N)
tek=run_path(str(root/'uzman/19.py'))['tek']
def bvec(f,c=.08):
    goal=np.zeros((N,3));goal[I,f]=1;goal[:,2]=c
    return goal
def trial(p,h,x,o,g,true):
    q,y,v,a=forward(p,h,x,o,g)
    yes=np.flatnonzero(a<3)
    ans=y.copy()
    if len(yes):
        z=x[yes].copy();z[np.arange(len(yes)),a[yes]]=true[yes,a[yes]]
        ans[yes]=recall(p,h[yes],z,o[yes])[1]
    return q,y,v,a,ans
def single(p,b,h,x,g,ans,a,y):
    return tek(p,h,x,b['opts'],g,b['true'],a,ans[:,y].argmax(-1))
def forced(p,h,x,o,true,f):
    out=[]
    for j in range(3):
        z=x.copy();z[:,j]=true[:,j];out.append(recall(p,h,z,o)[1][:,f].argmax(-1))
    return np.stack(out,1)
def permute(p,h,x,o,g,old):
    q,y,v,a=old
    def compare(n,q1,y1,v1,a1):
        return n,[float(max(abs(q-q1).max(),abs(y-y1).max(),abs(v-v1).max())),int((a!=a1).sum())]
    out=[]
    for pp in list(permutations(range(3)))[1:]:
        ix=np.array([*pp,3]);qq,yy,vv,aa=forward(p,h[:,:,[*pp,3,4]],x[:,pp],o,g)
        out.append(compare('kanal'+''.join(map(str,pp)),qq,yy,vv[:,ix.argsort()],ix[aa]))
    for f in [0,1]:
        oo=o.copy();oo[:,f]=oo[:,f,::-1].copy()
        qq,yy,vv,aa=forward(p,h,x,oo,g);yy[:,f]=yy[:,f,::-1].copy()
        out.append(compare('aday'+str(f),qq,yy,vv,aa))
    qq,yy,vv,aa=forward(p,h[:,:,[0,1,2,4,3]],x,o[:,::-1],g[:,[1,0,2]])
    out.append(compare('sonuc',qq,yy[:,::-1],vv,aa))
    hh=h.copy();hh[:,:8]=h[:,7::-1]
    qq,yy,vv,aa=forward(p,hh,x,o,g)
    out.append(compare('sira',qq[:,::-1],yy,vv,aa))
    return dict(out)
def make():
    b=kopru.uret();new=yeni.uret()
    # N ifadesinin iki okumasını da ölç. İkincide aynı kanal iki sonucu birlikte belirler.
    another={k:a.copy() for k,a in new['N'].items()}
    f=another['f']
    for u in (0,1):
        rows=I[f==u];h=another['h'];o=another['o']
        bits=(h[rows,:8,3+u]==o[rows,u,1][:,None]).all(2).astype(int)
        bits ^= (rows%3==0)[:,None]
        h[rows,:8,3+1-u]=o[rows[:,None],1-u,bits]
        another['y'][rows,1-u]=bits[np.arange(len(rows)),another['i'][rows]]
    new['NB']=another
    r=np.random.default_rng([25012702,999])
    z=r.normal(size=(N,4,5,28))
    z=np.rint(z*120/np.linalg.norm(z,axis=3,keepdims=True)).astype('i1')
    for j in (0,1):b['h'+str(j)]=np.concatenate([b['h'+str(j)],np.repeat(z,2,axis=1)],1)
    return dict(D=b,**new)
def syms(worlds):
    s=set()
    for d in worlds.values():
        for a in d.values():
            if isinstance(a,np.ndarray) and a.dtype==np.int8 and a.shape[-1]==28:
                s.update(np.ascontiguousarray(a).reshape(-1,28).view('V28').ravel().tolist())
    return s-{bytes(28)}
def oldexam(p,s,b):
    res=dict(prev=kopru.eski(s,dict(b,h0=b['h0'][:,:8],h1=b['h1'][:,:8])));lst={};sing=[];per=[]
    def add(k,v):lst.setdefault(k,[]).append(v)
    o=b['opts'];true=b['true']
    for m in ['0','1']:
        h=b['h'+m];jmap=b['j'+m];yy=b['y'+m]
        for j in range(2):
            x=true.copy();col=jmap[:,j];x[I,col]=b['allnew'][I,col]
            for f in range(2):
                g=bvec(f)
                q,y,v,a,ans=trial(p,h,x,o,g,true)
                add('d_req',col if f==j else np.full(N,3))
                add('d_a',a);add('d_v',v);add('d_first',y);add('d_end',ans);add('d_label',yy[:,f])
                add('d_high',forward(p,h,x,o,bvec(f,1.20))[3])
                add('d_rand',forced(p,h,x,o,true,f))
                # Aynı görünür işaret ve geçmiş, farklı gizli dünya.
                alt=true.copy();alt[I,col]=h[I,0,col]
                # Karşı dünyada eksik işaretin öteki mümkün değerini bul.
                diff=(h[:,:8,:3]!=true[:,None]).any(3)
                pick=diff[I,:,col].argmax(1);alt[I,col]=h[I,pick,col]
                assert np.all((alt[I,col]!=true[I,col]).any(-1))
                assert np.all((h[I,pick,3+j]==o[I,j,1-yy[:,j]]).all(-1))
                counter=trial(p,h,x,o,g,alt)
                add('hidden',np.logical_and.reduce([(a==counter[3]),(v==counter[2]).all(1),
                    (q==counter[0]).all(1),(y==counter[1]).all((1,2))]))
                per.append(permute(p,h,x,o,g,(q,y,v,a)))
                sing.append(single(p,b,h,x,g,ans,a,f))
        irrelevant=true.copy();co=3-jmap.sum(1)
        irrelevant[I,co]=b['allnew'][I,co]
        for f in range(2):
            a=forward(p,h,b['x'],o,bvec(f))
            add('e_a',a[3]);add('e_req',jmap[:,f]);add('e_first',a[1])
            add('irr',forward(p,h,irrelevant,o,bvec(f))[3])
            add('clean',forward(p,h,true,o,bvec(f))[3])
    res.update({k:np.stack(v,1) for k,v in lst.items()})
    res['perm']=np.array([list(d.values()) for d in per])
    return res,dict(tek=sing,perm=list(per[0]))
def newexam(p,w):
    r={}
    def hit(d,score):
        # Tam 140 bayt, yalnız sınıf değil.
        h=d['h'];return (h[I,score.argmax(1)]==h[I,d['i']]).all((1,2))
    def read(d,x):
        return recall(p,d['h'],x,d['o'])[0]
    d=w['U'];r['u_q']=np.stack([read(d,d['x'][:,j]) for j in range(3)],1)
    r['u_hit']=np.stack([hit(d,r['u_q'][:,j]) for j in range(3)],1)
    for name in ['G2','G4']:
        d=w[name];q=read(d,d['x']);q2=read(d,d['x2'])
        r[name+'_q']=q;r[name+'_q2']=q2;r[name+'_hit2']=hit(d,q2)
        r[name+'_members']=d['members']
    for key in ('T','T3'):
        a,b=w[key+'0'],w[key+'1']
        assert np.array_equal(a['h'][:,:8],b['h'][:,:8])
        for k in ('x','o'):assert np.array_equal(a[k],b[k])
        assert (a['i']!=b['i']).all()
        qa=read(a,a['x']);qb=read(b,b['x'])
        r[key+'_q']=np.stack([qa,qb],1)
        r[key+'_hit']=np.stack([hit(a,qa),hit(b,qb)],1)
        r[key+'_fixed']=hit(a,qa)&hit(b,qa)
    for pref,src in [('n','x'),('nb','x'),('extra','extra')]:
        d=w['NB' if pref=='nb' else 'N']
        f=d['f'];q,y,v,a,ans=trial(p,d['h'],d[src],d['o'],bvec(f),d['true'])
        for k,u in dict(act=a,val=v,before=y[I,f],end=ans[I,f],y=d['y'][I,f],want=d['j'],need=d['need']).items():
            r[pref+'_'+k]=u
    return r
def machine(seed,w):
    with np.load(root/f'egitim/C{seed}.npz',allow_pickle=False) as fp:p=dict(fp)
    r,note=oldexam(p,seed,w['D'])
    r.update(newexam(p,w))
    for v in r.values():assert np.isfinite(v).all()
    return r,note
def run(out):
    for file in ['KILIT.sha256','BASLANGIC.sha256','DONDU.sha256','SORU.sha256']:check(file)
    out.mkdir(exist_ok=False)
    w=make();meta={}
    items=[('D','h0'),('D','h1')]+[(k,'h') for k in w if k!='D']
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(5) as pool:
        shield=pool.submit(intersection,syms(w))
        jobs={i:pool.submit(bellek.tur,w[i[0]][i[1]]) for i in items}
        for (d,k),job in jobs.items():w[d][k]=job.result()
        meta['kayit']=len(items)*N
        meta['cakisma']=shield.result()
        print('Bağlarca',meta,flush=True)
        np.savez_compressed(out/'dunyalar.npz',**{a+'_'+b:z for a,d in w.items() for b,z in d.items()})
        results={s:pool.submit(machine,s,w) for s in seeds}
        for s,v in results.items():
            r,m=v.result()
            np.savez_compressed(out/f'ham{s}.npz',**r)
            meta[str(s)]=m
            print(s,'tamam',flush=True)
    (out/'meta.json').write_text(json.dumps(meta,indent=2))
def intersection(s):return run_path(str(root/'uzman/14.py'))['kontrol'](s)
if __name__=='__main__':run(Path(sys.argv[1]))
