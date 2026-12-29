"""T110 sonrası ek uyuşmazlık kontrolü. Kayıtlar salt okunur."""
import argparse
import json
from pathlib import Path
from zihin import Brain, N, code, np, raw, read, seq, streams, visual
from ortam import NOISES

def make(i,seed):
    r=np.random.default_rng(seed)
    sc=streams(i)
    a,b=seq(sc)
    pcm=[]; pix=[]; kind=[]; target=[]
    for t,no in enumerate(NOISES):
        # Aynı ses örneğiyle doğru eşini ve başka bir kayıtlı görüntüyü sun.
        # Yanlış çift eski B dünyasında da hiç eşleşmemiş olmalı.
        base=np.arange(N)
        while True:
            swapped=r.permutation(a)
            if ((swapped!=a)&(swapped!=b)).all():break
        visno='white' if no=='hard' else 'normal'
        audio=raw(sc,base,'a',no,r)
        vid=raw(sc,a,'v',visno,r)
        reindex=np.argsort(a)[swapped]
        new=np.arange(6100+t*N,6100+(t+1)*N)
        pcm.extend([audio,audio,raw(sc,new,'a',no,r)])
        pix.extend([vid,vid[reindex],raw(sc,r.permutation(new),'v',visno,r)])
        kind.extend([np.zeros(N,int),np.ones(N,int),np.full(N,2,int)])
        target.extend([a,np.full(N,-1,int),np.full(N,-1,int)])
    order=r.permutation(3*N*len(NOISES))
    return tuple(np.concatenate(x)[order] for x in (pcm,pix,kind,target))

def counts(answer,which,y,used):
    known=which==0;wrong=which==1;new=which==2
    return dict(n=len(y),n_group=int(known.sum()),visual_reads=int(used.sum()),
        known_right=int(((answer==y)&known).sum()),
        known_rejected=int(((answer<0)&known).sum()),
        known_wrong=int(((answer>=0)&(answer!=y)&known).sum()),
        mismatch_accepted=int(((answer>=0)&wrong).sum()),
        novel_accepted=int(((answer>=0)&new).sum()),
        correct=int((answer==y).sum()))

def check(path,i):
    s=read(path/'M110'/f'{i}.json.gz')
    assert s['i']==i and s['phase']==110
    br=Brain(s);start=code(br.state())
    seed=43321930+i
    pcm,pix,kind,y=make(i,seed)
    mask=np.zeros(len(y),bool)
    def look(ids):
        mask[ids]=True
        return pix[ids]
    base,n=br.decide(pcm,look,mode='full',budget=[0,0])
    assert mask.sum()==n and n<=len(y)//4
    # İkinci okumada sesin kabul ettiği adresi silip görüntü adresini
    # koyma yerine iki sinyalin desteklediği aynı kaydı ara.
    alone,extra=br.decide(pcm,None,mode='solo',budget=[0,0])
    assert extra==0 and np.array_equal(alone[~mask],base[~mask])
    limited=alone.copy()
    limited[mask]=np.where(alone[mask]==base[mask],base[mask],-1)
    seen=visual(pix,br.bank)
    assert np.array_equal(base[mask],seen[mask])
    strict=np.where(alone==seen,seen,-1)
    assert np.array_equal(strict[mask],limited[mask]) and code(br.state())==start
    return {'i':i,'seed':seed,'full':counts(base,kind,y,mask),
            'selective_agreement':counts(limited,kind,y,mask),
            'always_agree':counts(strict,kind,y,np.ones(len(y),bool))}

def run(path):
    rows=[check(path,i) for i in range(8)]
    totals={m:{k:sum(r[m][k] for r in rows) for k in rows[0][m]} for m in
            ('full','selective_agreement','always_agree')}
    return dict(posthoc=True,students=rows,totals=totals)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path);p.add_argument('--output',required=True,type=Path)
    args=p.parse_args()
    obj=run(args.folder)
    with args.output.open('x',encoding='utf8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,sort_keys=True)
        f.write('\n')
    print(json.dumps(obj['totals'],indent=2))
