"""Salt okunur T28/T90 koruması ve T101/T109 klasik karar yolu sınaması."""
from pathlib import Path
from copy import deepcopy
import hashlib, sys, json

import os
BASE = Path(os.environ['AVUL_T90']).resolve()
if not __debug__:
    raise RuntimeError("Python doğrulamaları gerekli")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    meta = BASE / 'seri' / 'T90.json'
    out = json.loads(meta.read_text(encoding='utf-8'))['data']['out']
    assert len(out) == 8
    return out


def roots():
    import avul02 as old
    from plan90 import audit
    assert old.ROOT == BASE and sys.byteorder == 'little'
    assert (old.Q.bytes90(),old.g.L.nbytes())==(15568,152)
    audit(BASE/'seri')
    t28=old.backup()
    t90=hashes()
    assert t90 == [sha(BASE/'seri'/'M90'/f'{i}.json.gz') for i in range(8)]
    return dict(ok=True,T28=t28,T90=t90)


def regression(i,classic,phase):
    """Her görev için iki taze kopya. CPU süreleri karşılaştırmaya dahil edilmez."""
    import avul02 as old
    from run90 import world
    assert old.ROOT==BASE and 0<=i<8 and phase in (101,109)
    source=BASE/'seri'/'M90'/f'{i}.json.gz'
    locked=hashes()[i]
    assert sha(source)==locked
    ref=old.load(source)
    assert ref['mode']=='deep' and ref['i']==i
    before=old.digest(classic)
    n=128 if phase==101 else 256
    cases=('mix',) if phase==101 else ('mix','returnworld','triple')
    result={}
    for j,task in enumerate(cases):
        seed=91000000+phase*1000+i*10+j
        # returnworld üreticisi tam 8192 ister. Yalnız ikinci geçişin
        # 128 öncesi ve 128 sonrası, önceki adımlarda eğitim yapılmadan sınanır.
        start=4992 if task=='returnworld' else 0
        # T29 karma ortam kesitleri ±16 kaydığı için 256 üretip T101’de ilk 128 alınır.
        stream=world(i,seed,task,8192 if start else 256)
        test=tuple(x[start:start+n] for x in stream)
        entries=[]
        for state in (ref,classic):
            obj,tape=deepcopy(state),deepcopy(test)
            stats,trace,end=old.roll(obj,tape,mode='deep')
            assert obj==state and tape==test and len(trace)==n
            stats.pop('cpu')
            entries.append((stats,trace,end))
        (s,x,z),(s1,y,z1)=entries
        same=bool(s==s1 and (x==y).all() and z==z1)
        result[task]=dict(seed=seed,start=start,n=n,ok=same,
            actions_diff=int((x[:,0]!=y[:,0]).sum()),
            reward_total=int(x[:,1].sum()),end=old.digest(z),end_classic=old.digest(z1))
    assert sha(source)==locked and old.digest(classic)==before and old.load(source)==ref
    return dict(ok=bool(ref==classic and all(v['ok'] for v in result.values())),n=n*len(cases),
                initial_equal=ref==classic,cases=result)
