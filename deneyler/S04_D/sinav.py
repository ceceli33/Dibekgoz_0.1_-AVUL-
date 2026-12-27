"""S04-D değerlendirmesi. Deney düzeneği cevapları saklar.
Tahmin işlevi yalnız akışı, üç simgeyi, sabit ağırlıkları ve mimariyi alır.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import json,sys,hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from merkez import run,init,soft,D
from dunya import HELD,SYMBOLS,worlds,observe,question,move
from ogren import ARMS,SEEDS
from ek import EXTRA
from egitim import sha

N=512
ROOT=813941
# İki farklı hareket aynı dünyada iki yönde soruluyor.
def make(seed,n=6,strict=True):
    g=np.random.default_rng(seed)
    keep=[]
    while len(keep)<N:
        ids,graph=worlds(g,N,n,True)
        start=g.integers(n,size=N)
        cmds=HELD[g.integers(len(HELD),size=N)]
        ends=np.column_stack([start,move(graph,start,cmds[:,:1]),move(graph,start,cmds[:,1:]),
                              move(graph,start,cmds),move(graph,start,cmds[:,::-1])])
        for i in range(N):
            if not strict or len(set(ends[i]))==5:
                keep.append((ids[i],graph[i],start[i],cmds[i]))
    return (*map(np.array,zip(*keep[:N])),g.random((N,n*4)).argsort(1))

def stream(z):
    ids,w,s,c,o=z
    return observe(ids,w,o).reshape(len(ids),-1)

def test_set(z):
    ids,w,s,c,o=z
    ix=np.arange(len(s))
    q=[];y=[]
    for pair in (c,c[:,::-1]):
        dest=ids[ix,move(w,s,pair)]
        for place in range(3):
            q.append(question(ids,s,pair,np.full(len(s),place)))
            y.append(dest)
    return stream(z),np.stack(q,axis=1),np.stack(y,axis=1)

def edits(z,slot,g):
    ids,w,_,c,o=z
    ix=np.arange(len(ids))
    # İki kaynakta aynı hareketin uçlarını takas et. Üçüncü kaynak etkilenmez.
    src=g.random((len(ids),w.shape[2])).argsort(1)[:,:3]
    rows=src[:,:2].copy()
    if slot:
        rows=w[ix[:,None],c[:,:1],rows]
    new=w.copy()
    new[ix[:,None],c[:,slot:slot+1],rows]=w[ix[:,None],c[:,slot:slot+1],rows[:,::-1]]
    q=[];y=[];alt=[]
    for s in src.T:
        q.append(question(ids,s,c,g.integers(3,size=len(s))))
        y.append(ids[ix,move(w,s,c)])
        alt.append(ids[ix,move(new,s,c)])
    x=stream(z)
    xp=stream((ids,new,None,None,o))
    q,y,alt=(np.stack(v,axis=1) for v in (q,y,alt))
    assert np.all((x!=xp).sum(1)==2)
    assert np.array_equal(np.sort(x),np.sort(xp))
    assert np.all(y[:,:2]!=alt[:,:2]) and np.all(y[:,2]==alt[:,2])
    return x,xp,q,y,alt

def predict(p,kind,x,q):
    out=[]
    for i in range(0,len(x),16):
        rows=x[i:i+16]
        questions=q[i:i+16]
        z=run(p,np.repeat(rows,q.shape[1],axis=0),questions.reshape(-1,3),kind)
        assert z.shape[1]==D and np.isfinite(z).all()
        out.append(z.argmax(-1).reshape(questions.shape[:2]))
    return np.concatenate(out)

def panel(p,kind,arr):
    x,q,y=arr
    pred=predict(p,kind,x,q)
    a=pred==y
    rev=pred==np.roll(y,3,axis=1)
    return dict(n=len(x),ilk=int(a.sum()),tam=int(a.all(1).sum()),
                ters_tam=int(rev.all(1).sum()),yon_degisti=int((pred[:,0]!=pred[:,3]).sum()),
                konum=a.reshape(len(a),2,3).sum((0,1)).tolist()),a.all(1)

def intervene(p,kind,z,slot):
    x,xp,q,y,alt=edits(z,slot,np.random.default_rng(ROOT+20+slot))
    a=predict(p,kind,x,q)
    b=predict(p,kind,xp,q)
    both=(a==y)&(b==alt)
    return dict(ilgili=int(both[:,:2].sum()),ilgisiz=int(both[:,2].sum()),
                degisti_ilgili=int((a[:,:2]!=b[:,:2]).sum()),degisti_ilgisiz=int((a[:,2]!=b[:,2]).sum()),
                tam=int(both.all(1).sum()))

def load(d,seed,arm):
    name=d/f'{arm}_{seed}'
    info=json.loads(name.with_suffix('.json').read_text())
    f=name.with_suffix('.npz')
    assert sha(f)==info['sha256'] and (seed,arm)==(info['seed'],info['arm'])
    with np.load(f,allow_pickle=False) as a:p=dict(a)
    for v in p.values():v.flags.writeable=False
    return p,info['kind'],info

def evaluate(args):
    d,seed,arm=args
    z=make(ROOT)
    main=test_set(z)
    if arm=='initial':p,kind,info=init(seed),'full',{}
    else:p,kind,info=load(d,seed,arm)
    h0=digest(p)
    stats,hit=panel(p,kind,main)
    out={'ana':stats,'tohum':seed,'kol':arm}
    if info:out['egitim']={k:info[k] for k in ['tek','cift','parametre','cpu_s','kayip']}
    if arm in ['mixed','paired_long','single','linear','feedback','static','reverse']:
        out['genis']=panel(p,kind,test_set(make(ROOT+1,12)))[0]
        out['filtresiz']=panel(p,kind,test_set(make(ROOT+2,6,False)))[0]
    if arm in ['mixed','linear','feedback','single','paired_long']:
        out['ilk_bag']=intervene(p,kind,z,0)
        out['ikinci_bag']=intervene(p,kind,z,1)
    if arm in ['mixed','feedback','linear']:
        ids,w,s,c,o=z
        og=np.random.default_rng(ROOT+12)
        out['sirala']=panel(p,kind,test_set((ids,w,s,c,og.random(o.shape).argsort(1))))[0]
        same=np.repeat(c[:,:1],2,axis=1)
        sx,sq,sy=test_set((ids,w,s,same,o))
        a=predict(p,kind,sx,sq[:,:3])==sy[:,:3]
        out['ayni_hareket']=dict(ilk=int(a.sum()),tam=int(a.all(1).sum()))
    if arm=='mixed':
        out['bozuk_bag']=panel(p,'misbind',main)[0]
        out['sabit_kapi']=panel(p,'static',main)[0]
        clean={k:v.copy() for k,v in p.items()}
        clean['W'].reshape(3,D,-1)[:,SYMBOLS[16:32]]=0
        out['yeni_satir_sifir']=panel(clean,kind,main)[0]
        out['yazma']=soft(p['F']).round(5).tolist()
    if arm=='feedback':
        copy=dict(p,C=np.zeros_like(p['C']))
        out['geri_besleme_kapali']=panel(copy,kind,main)[0]
    assert h0==digest(p)
    return out,hit

def digest(p):
    return hashlib.sha256(b''.join(a.tobytes() for a in p.values())).hexdigest()

if __name__=='__main__':
    d=Path(sys.argv[1])
    locks={}
    for fname in ['kilit.json','ek_kilit.json']:
        locks.update(json.loads((d/fname).read_text()))
    assert all(sha(Path(__file__).with_name(k))==v for k,v in locks.items())
    locks['sinav.py']=sha(Path(__file__))
    arms=ARMS+EXTRA+('initial',)
    scores=[];wins={}
    with ProcessPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv)>2 else 2) as pool:
        for ans,hit in pool.map(evaluate,[(d,s,a) for a in arms for s in SEEDS]):
            scores.append(ans)
            wins.setdefault(ans['kol'],[]).append(hit)
            print(ans['kol'],ans['tohum'],ans['ana']['tam'],flush=True)
    # Aynı başlangıçları ve dünyaları eşli olarak yeniden örnekle.
    g=np.random.default_rng(ROOT+30)
    def interval(x):
        z=[]
        for _ in range(40):
            a=g.integers(0,len(SEEDS),size=(100,len(SEEDS)))
            b=g.integers(0,N,size=(100,N))
            z.extend(x[a[:,:,None],b[:,None,:]].mean((1,2)).tolist())
        return (100*np.array([x.mean(),*np.quantile(z,[.025,.975])])).round(3).tolist()
    ci={k:interval(np.array(wins['mixed'],float)-np.array(v,float)) for k,v in wins.items()}
    summary={'surum':'S04-D-CPU-1','numpy':np.__version__,'kaynak':locks,'dunya':N,
             'baslangiclar':SEEDS,'ana_eksi_kol_puan':ci,'olcum':scores}
    with open(sys.argv[3],'x',encoding='utf8') as f:json.dump(summary,f,indent=1,ensure_ascii=False)
