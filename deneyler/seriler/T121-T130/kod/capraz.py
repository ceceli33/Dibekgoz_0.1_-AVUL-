"""T129–130 karar denetimi. Duyuları ve kayıt işlemlerini çalıştırmaz.
Bağımsız NumPy ağı ile ödülleri ve kararları tohumdan yeniden hesaplar.
İki eylem için doğru bit, eylem ve ödül ikilisinden çıkarılabilir.
"""
import csv, json, random, hashlib, zlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
import os
base = Path(os.environ.get('AVUL130_OUT', root / 'sonuc'))
worlds = ('temiz','gurultu','ters','hedef','ortak')
rules = ('dondur','dogrudan','refsiz','dort','sabit4','ayni','etkin','gec')
names = 'sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()
words = [hashlib.blake2b(v.encode(),digest_size=16,person=b'BAG-metin-01').digest() for v in names]


def references():
    # İlk BGT1 galerisinden yalnız dördüncü kanalın sunum sırası okunur.
    raw = (root.parents[1]/'T111-T120'/'kod'/'ilk.bgt').read_bytes()
    assert raw[:4] == b'BGT1' and int.from_bytes(raw[4:8],'little') == 800
    assert int.from_bytes(raw[-4:],'little') == zlib.crc32(raw[:-4])
    start = 24 + 3*160
    order = [words.index(raw[j:j+16]) for j in range(start,start+160,16)]
    assert sorted(order) == list(range(10))
    return order


def train(seed,n):
    rand=random.Random(seed*31+29)
    oracle=np.array([rand.sample([0,1]*5,10) for i in range(n)])
    x=np.asarray([[(x>>b & 1)*2-1 for x in w for b in range(8)] for w in words])
    if n==4:
        h=(sum(np.roll(x,-j,axis=1) for j in range(5))>0).astype(int)*2-1
        x=np.hstack((x,h))
    x=np.column_stack((np.ones(10,int),x))
    w=np.zeros((n,2,x.shape[1]),int)
    for _ in range(32):
        for m in rand.sample(range(n*10),n*10):
            j,i=divmod(m,10)
            scores=w[j]@x[i]
            choice=scores.argmax()
            direction=1 if choice==oracle[j,i] else -1
            if scores[choice]*direction < x.shape[1]//2:
                w[j,choice]=np.clip(w[j,choice]+x[i]*direction,-127,127)
    pred=(w@x.T).argmax(axis=1)
    return pred.tolist(),(pred==oracle).sum()


def recalc(perm,guess,env,old,new,wrong,world,rule,noise):
    bits=guess[4 if rule=='dort' else 8]
    calls=Counter()
    n=4 if rule=='dort' else 8
    def label(src,j):
        fast=src in {'ara','anlik'}
        target=wrong if (world=='ortak' or world=='hedef' and fast) else new
        turn=calls[src,j]
        calls[src,j]+=1
        glitch=noise[src][j][turn] if world=='gurultu' else int(world=='ters' and fast)
        return env[j][target]^glitch
    flip=False
    warn=False
    offer=None
    decision=old
    if rule in {'dort','sabit4','etkin','ayni'}:
        refs=[x for x in perm if x!=old][:3]
        mistakes=sum((bits[i][ref]!=env[i][ref])^(noise['ref'][i][0] if world=='gurultu' else world=='ters') for i,ref in enumerate(refs))
        flip=mistakes>=2
        calls['ref',0]=3
    pool=set(range(10))
    available=set(range(n))
    for turn in range(0 if rule=='dondur' else 4):
        if len(pool)<=1: break
        splits={j:{d for d in pool if bits[j][d]} for j in available}
        j=turn if rule=='sabit4' else max(available,key=lambda i:(len(splits[i])*len(pool-splits[i]),-i))
        if rule!='sabit4' and len(splits[j]) in (0,len(pool)): break
        available.remove(j)
        expected=label('gec_ara' if rule=='gec' else 'ara',j)^int(flip)
        if bits[j][old]!=expected:warn=True
        pool=splits[j] if expected else pool-splits[j]
    if len(pool)==1 and old not in pool:
        offer=next(iter(pool))
        if rule=='dogrudan': decision=offer
        else:
            diff=[j for j in range(n) if bits[j][offer]!=bits[j][old]]
            path='anlik' if rule in ('ayni','refsiz') else 'gec'
            up=0
            for i in range(5):
                j=diff[i%len(diff)]
                winner=label(path,j)^int(path=='anlik' and flip)
                up+=int(winner==bits[j][offer])
                if up==3: decision=offer;break
                if i+1-up==3:break
    return int(warn),int(flip),int(offer is not None),decision,calls.total(),sum(v for (p,j),v in calls.items() if p.startswith('gec'))


def audit(f,lo,hi):
    perm=references()
    out=json.loads((base/(f+'.json')).read_text())
    with (base/(f+'.csv')).open(encoding="utf-8",newline="") as handle:
        records=list(csv.reader(handle))[1:]
    assert len(out["kokler"])==hi-lo
    assert set(out["sonuclar"])==set(worlds)
    assert all(set(group)==set(rules) for group in out["sonuclar"].values())
    tables=defaultdict(Counter)
    it=iter(records)
    n=twins=kept=nchecks=0
    for seed in range(lo,hi):
        rr=random.Random(seed*31+29)
        bits=[rr.sample([0,1]*5,10) for i in range(8)]
        idx=seed-lo
        guess={}
        for num in [4,8]:
            guess[num],expected=train(seed,num)
            assert out['kokler'][idx][f'ogrenilen{num}']==expected
        for old in range(10):
            alt=(old+1)%10
            a=recalc(perm,guess,bits,old,alt,old,'temiz','etkin',None)
            b=recalc(perm,guess,bits,old,old,alt,'ortak','etkin',None)
            assert a==b
            twins+=int(a[3]==alt)
            kept+=int(b[3]==old)
        gen=random.Random(720000+seed)
        for old in range(10):
            for ix,chg in enumerate(gen.sample([False,True]*5,10)):
                other=gen.choice([v for v in range(10) if v!=old])
                truth,lie=(other,old) if chg else (old,other)
                noise={p:[[int(gen.random()<.1) for rep in range(5)] for j in range(8)] for p in ('ara','ref','gec_ara','anlik','gec')}
                for world in worlds:
                    for rule in rules:
                        warn,flip,offer,final,total,late=recalc(perm,guess,bits,old,truth,lie,world,rule,noise)
                        nchecks+=1
                        if rule=='etkin':
                            row=next(it)
                            actual=list(map(str,[seed,old,ix,world,int(chg),warn,offer,truth,final,total]))
                            assert row==actual,(row,actual)
                            n+=1
                        z=tables[world,rule]
                        z.update(dict(
                            n=1,degisim=int(chg),saglam=int(not chg),
                            fark=warn*chg,yanlis_alarm=warn*(not chg),aday=offer,ters=flip,
                            duzelen=int(chg and final==truth),bozulan=int(not chg and final!=old),
                            yanlistan_yanlisa=int(chg and final not in (old,truth)),
                            yanlis_kaldi=int(final!=truth),eylem=total,gecikmeli=late,
                            geri_donus=int(final!=old and rule!='dogrudan')))
                        z['en_cok']=max(z['en_cok'],total)
    assert n==len(records)
    assert out['ikiz']==dict(es=(hi-lo)*10,degisimi_ogrendi=twins,eskiyi_korudu=kept)
    for (world,rule),z in tables.items():
        z['gecti']=z['bozulan']/z['saglam']<=.05 and z['duzelen']/z['degisim']>=.70 and z['en_cok']<=12
        assert dict(z)==out['sonuclar'][world][rule], (world,rule,z,out['sonuclar'][world][rule])
    print(f, nchecks,'karar,',n,'CSV satırı,',len(tables),'tablo. İkizler',twins,'/',kept)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalı. Python -O kullanılamaz.")
    audit("t129",12900,12908)
    audit("kor_sinama",13000,13016)

