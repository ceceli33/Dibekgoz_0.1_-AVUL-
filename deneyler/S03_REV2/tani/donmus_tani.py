"""AVUL S03 REV2. İki okuma yolu için donmuş ağırlık denetimi. Eğitim yapmaz.
Kullanım: python donmus_tani.py S03_kosu_dizini Avul_S03_REV2.zip > olcum.json
Python 3.10+ ve NumPy. Sadece kendi doğrulanmış S03 koşunuzla kullanın.
"""
import sys, os, io, json, zipfile, hashlib, types
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
root=Path(sys.argv[1])
def sha(b): return hashlib.sha256(b).hexdigest()
def need(test):
    if not test: raise ValueError('Sürüm, kapsam ya da bütünlük uyuşmazlığı')
manifest=json.loads((root/'TAMAM.json').read_bytes())
need('dosyalar' in manifest)
def read(name):
    buf=(root/name).read_bytes()
    need(sha(buf)==manifest['dosyalar'][name])
    return json.loads(buf) if name.endswith('.json') else dict(np.load(io.BytesIO(buf),allow_pickle=False))
def module(src,name):
    m=types.ModuleType(name)
    exec(compile(src,name,'exec'),m.__dict__)
    return m
with zipfile.ZipFile(sys.argv[2]) as z:
    model=z.read('avul_s03/model.py')
    ops=z.read('avul_s03/ops_np.py')
need(sha(model)=='85020b9f8de5962241a542c64561c9bdf05e4f503d6fb90e3e15bc21c2230f4c')
need(sha(ops)=='e3ee953fb76096ff7f0ba51225f9fd23b915b19e91d8c1181f8aeb2eef62b405')
B=module(ops,'ops_np')
M=module(model,'model')
# Merkez ve komşuların okuduğu yönlü bağ üçlülerine iki ayrı anahtar.
# 'es' dizisi yalnız eş dünyayı gösterir. Bu müdahale puan artırmak için kullanılmaz.
src=model.decode('utf8')
target='bag = (K_, V_, A_)'
need(src.count(target)==1)
src=src.replace(target,target+'''
        es = mud.get('es')
        diger = tuple(B.dilim(x, es) for x in bag) if es is not None else bag
        dogrudan = diger if mud.get('degis_m') else bag
        if mud.get('degis_k'): bag = diger
        if mud.get('kes_m'): dogrudan = None
        if mud.get('kes_k'): bag = None''')
pos=src.index('        if bag is not None:\n            # Merkez yalnız')
src=src[:pos]+src[pos:].replace('if bag is not None:', 'if dogrudan is not None:',1).replace('bag[','dogrudan[')
MM=module(src,'model_intervention')
seeds=(104729,104743,104759,104773)
cand=np.array(read('sinav/aday_kok_ek.json'))
need(np.array_equal(cand,np.arange(3,4099)))
arms={'tam':{},'yalniz_komsu':{'kes_m':True},'yalniz_merkez':{'kes_k':True},'iki_bag_okumasi_kapali':{'kes_m':True,'kes_k':True},'tum_komsu_mesajlari_kapali':{'bolge_bolge_kes':True}}
swap={'merkez_es':{'degis_m':True},'komsu_es':{'degis_k':True},'iki_yol_es':{'degis_m':True,'degis_k':True}}
def infer(p,cfg,rows,arm):
    # Sadece girdi dizileri ve hangi kopyanın sınandığı ile çalışır.
    model=M if arm=='tam' else MM
    yy=[]
    for x in range(0,len(rows),48):
        block=rows[x:x+48]
        ll=np.array(list(map(len,block)))
        ids=np.zeros((len(block),int(ll.max())),np.int64)
        for j,s in enumerate(block): ids[j,:len(s)]=s
        mud=arms.get(arm)
        if arm in swap: mud=dict(swap[arm],es=np.roll(np.arange(len(block)).reshape(-1,3),-1,1).ravel())
        y=model.ileri(B,p,ids,ll,cfg,mud=mud)[0]
        yy.append(B.np_(y))
    return np.concatenate(yy)
def norm(x): return x/np.sqrt((x*x).sum(-1,keepdims=True)+1e-8)
def calc(seed,task):
    name=f'S03_ANA_{seed}'
    pre='agirlik/'+name+'.npz'
    saved=read(pre)
    P={k:B.sabit(a) for k,a in saved.items()}
    cfg=read(f'egitim/{name}.json')['cfg']
    archive=read(f'tahmin/{name}_{task}.npz')
    rows=read(f'sinav/{task}_kok_ek.json')
    key=read(f'anahtar/{task}_kok_ek.json')
    keys=[key[r['id']] for r in rows]
    rel=task=='D_sinav'
    if rel:
        # Kayıtlı D2 testinin tüm grupları. Tam kapsama göre ayırma sadece puanlamada.
        idx=np.array(sorted((i for i,k in enumerate(keys) if k['aile']=='D2'),key=lambda i:(keys[i]['grup'],keys[i]['dunya'])))
        need(len(idx)==768)
        need(all(len(set(keys[j]['grup'] for j in g))==1 for g in idx.reshape(-1,3)))
    else: idx=np.arange(len(rows))
    inputs=[rows[i]['s'] for i in idx]
    results={a:infer(P,cfg,inputs,a) for a in (list(arms)+(list(swap) if rel else []))}
    need(sha((root/pre).read_bytes())==manifest['dosyalar'][pre])
    E=norm(saved['E'][cand])
    truth=np.array([keys[j]['cevap_id' if rel else 'hedef'] for j in idx])
    valid=np.array([keys[j]['bilinmeyen']==0 for j in idx]) & np.isin(truth,cand)
    keep=valid.reshape(-1,3).all(1).repeat(3) if rel else valid
    if rel: need(keep.sum()==228)
    byarm={}
    for a,y in results.items():
        score=norm(y) @ E.T
        top=cand[score.argmax(1)]
        r={}
        if a=='tam':
            base=top.copy()
            r['arsiv_ilk_uyum']=int((top==archive['ilk'][idx]).sum())
            r['azami_vektor_farki']=float(abs(y-archive['y'][idx]).max())
            r['n']=len(idx)
        r['ilk_dogru']=int(((top==truth)&keep).sum())
        r['degisen_ilk']=int((top[keep]!=base[keep]).sum())
        r['kapsam']=int(keep.sum())
        if rel:
            other=np.roll(base.reshape(-1,3),-1,1).ravel()
            target=np.roll(truth.reshape(-1,3),-1,1).ravel()
            r['es_yanit_eslesmesi']=int((top[keep]==other[keep]).sum())
            r['es_dogrusu']=int((top[keep]==target[keep]).sum())
            r['grupta_farkli_yanit']=int(np.any(top[keep].reshape(-1,3)!=other_world(top[keep]),axis=1).sum())
            r['gruptaki_bir_nesne']=int((top[keep].reshape(-1,3,1)==truth[keep].reshape(-1,1,3)).any(-1).sum())
            r['tum_gruplarda_farkli_yanit']=int(np.any(top.reshape(-1,3)!=other_world(top),axis=1).sum())
        else:
            s=score[keep]*16.
            col=truth[keep]-3
            z=s[np.arange(len(col)),col]
            r['ortalama_eksi_log_olasilik']=float((np.logaddexp.reduce(s.astype('f8'),axis=1)-z).mean())
            r['ilk_10']=int((((s>z[:,None]).sum(1))<10).sum())
            r['kazanilan']=int(((top==truth)&(base!=truth)&keep).sum())
            r['kaybedilen']=int(((top!=truth)&(base==truth)&keep).sum())
        byarm[a]=r
    return byarm
def other_world(x):return np.roll(x.reshape(-1,3),-1,1)
if __name__=='__main__':
    out={'numpy':np.__version__,'denetimler':{}}
    for task in ['D_sinav','anlam_ezber','anlam_sinav']:
        out['denetimler'][task]={}
        for seed in seeds:
            res=calc(seed,task)
            print(task,seed,res['tam'],file=sys.stderr,flush=True)
            out['denetimler'][task][seed]=res
    print(json.dumps(out,indent=2,ensure_ascii=False))
