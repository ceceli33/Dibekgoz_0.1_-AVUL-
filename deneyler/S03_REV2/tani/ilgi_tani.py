"""Aynı takas, farklı soru. Eğitim yapmaz, anahtarı modele vermez.
python ilgi_tani.py S03_kosu_dizini Avul_S03_REV2.zip > ilgi.json
"""
from donmus_tani import *
from itertools import combinations
words=read('agirlik/sozcuk_kok_ek.json')
rows=read('sinav/D_sinav_kok_ek.json')
key=read('anahtar/D_sinav_kok_ek.json')
keys=[key[x['id']] for x in rows]
all_ix=np.array(sorted((i for i,k in enumerate(keys) if k['aile']=='D2'),key=lambda i:(keys[i]['grup'],keys[i]['dunya']))).reshape(-1,3)
ok=np.array([k['bilinmeyen']==0 and k['cevap_id'] in cand for k in keys])
ix=all_ix[ok[all_ix].all(1)].ravel()
need(len(ix)==228)
# Yalnız deney düzeneği sorudaki kapların rolünü bilir. Üç dış kabı da
# sırayla sor. Aynı iki cümle üzerinde aynı takası yap. İki soruda ilgili,
# bir soruda ilgisiz olmalı. Model yalnız metnin 40 biriminin kimliğini alır.
inputs=[]; target=[]; orig=[]; order=[]
for i in ix:
    x=np.array(rows[i]['s'])
    need(len(x)==40)
    w=[words[j] for j in x]
    outer=[j-1 for j in range(33) if w[j] in ('dolap','sandık')]
    inner=[j-1 for j in range(33) if w[j] in ('sepet','çekmece') and w[j+1] in ('+de','+te')]
    need(len(outer)==len(inner)==3)
    probes=list(x[outer])
    need(len(set(probes))==3)
    orig.append(probes.index(x[33]))
    tasks=[x.copy()]
    for locations in (outer,inner):
        for a,b in combinations(locations,2):
            t=x.copy()
            t[a+3],t[b+3]=x[b+3],x[a+3]
            need((t!=x).sum()==2 and sorted(t)==sorted(x))
            tasks.append(t)
    for t in tasks:
        paths={t[j]:t[j+3] for j in outer}
        objects={t[j]:t[j+3] for j in inner}
        for q in probes:
            u=t.copy()
            u[33]=q
            inputs.append(tuple(u))
            target.append(objects[paths[q]])
            order.append(i)
truth=np.array(target).reshape(len(ix),7,3)
need(np.all(truth[np.arange(len(ix)),0,orig]==[keys[j]['cevap_id'] for j in ix]))
rel=truth[:,1:]!=truth[:,0:1]
need(np.all(rel.sum(-1)==2))
unique,inv=np.unique(np.array(inputs),axis=0,return_inverse=True)
pred=[]
for seed in seeds:
    name=f'S03_ANA_{seed}'
    path=f'agirlik/{name}.npz'
    saved=read(path)
    P={k:B.sabit(a) for k,a in saved.items()}
    cfg=read(f'egitim/{name}.json')['cfg']
    y=infer(P,cfg,unique,'tam')
    E=norm(saved['E'][cand])
    top=np.concatenate([cand[(norm(y[j:j+96])@E.T).argmax(1)] for j in range(0,len(y),96)])
    v=top[inv].reshape(truth.shape)
    archive=read(f'tahmin/{name}_D_sinav.npz')
    need(np.array_equal(v[np.arange(len(ix)),0,orig],archive['ilk'][ix]))
    need(sha((root/path).read_bytes())==manifest['dosyalar'][path])
    pred.append(v)
    print(seed,'arşiv 228/228',file=sys.stderr,flush=True)
pred=np.array(pred)
change=pred[:,:,1:]!=pred[:,:,:1]
hit=pred[:,:,1:]==truth[None,:,1:]
def measure(stage,fixed):
    sl=slice(stage*3,stage*3+3)
    r=rel[:,sl].copy()
    q=change[:,:,sl]
    correct=hit[:,:,sl]
    mask=np.ones_like(r)
    if fixed: mask=(np.arange(3)[None,None,:]==np.array(orig)[:,None,None])&mask
    out={}; g=[]
    for name,m in [('ilgili',mask&r),('ilgisiz',mask&~r)]:
        d=(q*m[None]).sum((2,3))
        count=m.sum((1,2))
        g.append((d/count[None,:]).reshape(4,76,3).mean((0,2)))
        out[name]={'n':int(m.sum()*4),'degisim':int(d.sum()),'dogru':int((correct*m[None]).sum()),'yuzde':float(d.sum()*25/m.sum())}
    diff=100*(g[0]-g[1])
    rng=np.random.default_rng(3030)
    interval=np.quantile(diff[rng.integers(0,76,(10000,76))].mean(1),[.025,.975])
    out['fark_puan']=float(diff.mean())
    out['grup_95']=interval.tolist()
    return out
summary={'n_grup':76,'farkli_girdi':int(len(unique)),'soru_degisti_ilk_ayni':int(np.all(pred[:,:,0,:]==pred[:,:,0,:1],axis=-1).sum()),'soru_deneme_sayisi':int(4*len(ix))}
for fixed in [True,False]:
    summary['ozgun_soru' if fixed else 'uc_soruda_ayni_takas']={label:measure(i,fixed) for i,label in enumerate(['dis_ic','ic_nesne'])}
print(json.dumps(summary,ensure_ascii=False,indent=2))
