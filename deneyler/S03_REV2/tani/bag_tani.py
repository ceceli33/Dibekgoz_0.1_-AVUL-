"""Aynı dizide yön ve uzaklık korunarak bağ ucu takası. Eğitim yapılmaz.
python bag_tani.py S03_kosu_dizini Avul_S03_REV2.zip > bag.json
"""
from donmus_tani import *
# Aynı uzaklıktaki geçerli değerleri birer sıra döndür. Tek değer varsa sabit.
# Birlikte döndürme hem adresi hem anahtarı hem değeri aynı tutan sahte işlem.
addon="""
        t=np.broadcast_to(np.arange(T)[None,:],(b,T))
        lengths=msk_np[...,0].sum(-1).astype(int)[:,None]
        rotate=[]
        for j,dl in enumerate(_uzakliklar(cfg)):
            lo=max(0,-dl)
            hi=lengths-max(0,dl)
            nxt=np.where(t+1<hi,t+1,lo)
            rotate.append(j*T+np.where((t>=lo)&(t<hi),nxt,t))
        perm=np.concatenate(rotate,1)
        if not np.all(np.sort(perm,1)==np.arange(ns*T)[None,:]): raise ValueError("eksik sıra")
        def tas(x):
            return B.sabit(np.take_along_axis(B.np_(x),perm[...,None],axis=1))
        if mud['tip']=='birlikte':
            bag=tuple(tas(x) for x in bag)
        else:
            bag=(K_,tas(V_),A_)
"""
testmodel=module(model.decode().replace(target,target+addon),'bag_denetim')
def run(task,seed):
    name=f'S03_ANA_{seed}'
    path=f'agirlik/{name}.npz'
    saved=read(path)
    E=norm(saved['E'][cand])
    P={k:B.sabit(a) for k,a in saved.items()}
    cfg=read(f'egitim/{name}.json')['cfg']
    archive=read(f'tahmin/{name}_{task}.npz')
    rows=read(f'sinav/{task}_kok_ek.json')
    key=read(f'anahtar/{task}_kok_ek.json')
    keys=[key[r['id']] for r in rows]
    out={}
    for tip in ['birlikte','sadece_deger']:
        ys=[]
        for offset in range(0,len(rows),48):
            ss=[row['s'] for row in rows[offset:offset+48]]
            ls=np.array(list(map(len,ss)))
            x=np.zeros((len(ls),int(ls.max())),int)
            for j,s in enumerate(ss): x[j,:len(s)]=s
            y=testmodel.ileri(B,P,x,ls,cfg,mud={'tip':tip})[0]
            ys.append(B.np_(y))
        ys=np.concatenate(ys)
        top=cand[(norm(ys)@E.T).argmax(1)]
        target_id=np.array([k['hedef'] for k in keys])
        ok=np.array([not k['bilinmeyen'] for k in keys]) & np.isin(target_id,cand)
        n=np.array([len(r['s']) for r in rows])
        out[tip]={'ilk':int(((top==target_id)&ok).sum()),'n':len(rows),'ilk_degisimi':int((top!=archive['ilk']).sum()),'n_en_az_3':int((ok&(n>=3)).sum()),'ilk_en_az_3':int(((top==target_id)&ok&(n>=3)).sum()),'arsiv_en_az_3':int(((archive['ilk']==target_id)&ok&(n>=3)).sum()),'maks_fark':float(abs(ys-archive['y']).max())}
    need(sha((root/path).read_bytes())==manifest['dosyalar'][path])
    return out
results={}
for task in ['anlam_ezber','anlam_sinav']:
    results[task]={}
    for seed in seeds:
        results[task][seed]=run(task,seed)
        print(task,seed,results[task][seed],file=sys.stderr,flush=True)
print(json.dumps(results,indent=2,ensure_ascii=False))
