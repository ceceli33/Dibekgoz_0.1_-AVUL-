"""Ana pilotta öne çıkan daha küçük ağ için ayrı CPU tekrarı.
Yönü ters çevrilen koşulda sadece deneyimin son gözlemi değişir.
"""
from sinav import *
from ogren import LR,STEPS,BATCH,update
from dunya import batch
from ek import matched

FRESH=(1009,1103,1201,1307,1409,1511,1601,1709)
NEW=2910541

def fit(args):
    d,seed,mode=args
    p=init(seed,'linear')
    rng=np.random.default_rng(71011+seed)
    ng=np.random.default_rng(seed)
    opt={}
    data=hashlib.sha256()
    for i in range(1,STEPS+1):
        if mode in ('paired_long','random_present'):
            x,q,y=matched(rng,ng,mode)
        else:
            x,q,y=batch(rng,BATCH,short=.5,reverse=(mode=='reverse'))
        data.update(x.tobytes())
        data.update(q.tobytes())
        loss,gr=run(p,x,q,'linear',target=y)
        if not np.isfinite(loss):raise ValueError()
        update(p,opt,gr,i,LR)
    path=d/f'{mode}_{seed}.npz'
    np.savez(path,**p)
    return mode,seed,data.hexdigest(),sha(path)

def check(args):
    d,seed,mode=args
    if mode=='initial':p=init(seed,'linear')
    else:
        with np.load(d/f'{mode}_{seed}.npz',allow_pickle=False) as f:p=dict(f)
    for v in p.values():v.flags.writeable=False
    before=digest(p)
    arr=test_set(make(NEW,8))
    results={'kol':mode,'tohum':seed,'ana':panel(p,'linear',arr)[0]}
    if mode in ('mixed','reverse'):
        results['genis']=panel(p,'linear',test_set(make(NEW+1,16)))[0]
        results['filtresiz']=panel(p,'linear',test_set(make(NEW+2,8,False)))[0]
        # Aynı hareket ve aynı başlangıç konumu. Kopyanın planını dışarıdan değiştirme.
        for slot in [0,1]:
            z=make(NEW+9,8,False)
            x,xp,q,y,yp=edits(z,slot,np.random.default_rng(NEW+slot))
            if mode=='reverse':
                # Soru içindeki iki hareketi ters sun. Fizik ters olduğundan
                # aynı çevresel olay için beklenen son gözlem yine y ve yp.
                for row in q.reshape(-1,3):
                    mask=np.isin(row,SYMBOLS[32:])
                    row[mask]=row[mask][::-1]
            a=predict(p,'linear',x,q)
            b=predict(p,'linear',xp,q)
            both=(a==y)&(b==yp)
            results[f'bag{slot+1}']=[int(both[:,:2].sum()),int(both[:,2].sum())]
    if mode=='mixed':
        plain=dict(p,A=np.zeros_like(p['A']))
        results['merkez_sabit']=panel(plain,'linear',arr)[0]
        flat=dict(p,F=np.zeros_like(p['F']))
        results['yazma_esit']=panel(flat,'linear',arr)[0]
        # Bağ belleğinde okunan değerler yarım akış kaydırılır. Eğitim yapılmaz.
        x,q,y=arr
        def lesion(p,x,q):
            # Orijinal doğrusal merkez korunur. Değişiklik yalnız değer yolunda.
            import merkez,inspect,types
            scope={}
            src=inspect.getsource(merkez).replace("if kind=='misbind':","if kind=='linear':")
            exec(compile(src,'yerel_kaydirma','exec'),scope)
            return np.concatenate([scope['run'](p,np.repeat(x[i:i+16],6,0),q[i:i+16].reshape(-1,3),'linear').argmax(1).reshape(-1,6)
                                   for i in range(0,len(x),16)])
        results['deger_kaydir_tam']=int((lesion(p,x,q)==y).all(1).sum())
    assert digest(p)==before
    return results

if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(exist_ok=False)
    arms=('mixed','reverse','paired_long','random_present')
    h=sha(Path(__file__))
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        records=list(pool.map(fit,[(d,s,m)for m in arms for s in FRESH]))
    info={(m,s):key for m,s,key,_ in records}
    assert all(info['mixed',s]==info['reverse',s]==info['random_present',s] for s in FRESH)
    assert all(sha(d/f'{m}_{s}.npz')==v for m,s,k,v in records)
    assert h==sha(Path(__file__))
    with (d/'kayit.json').open('x') as f:json.dump(records,f)
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        results=list(pool.map(check,[(d,s,m)for m in arms+('initial',) for s in FRESH]))
    with open(sys.argv[3],'x') as f:json.dump(dict(kaynak=h,esli=True,olcum=results),f,indent=1)
