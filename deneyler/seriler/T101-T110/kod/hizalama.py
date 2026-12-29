"""T110 sonrası ek ölçüm. Gerçek kaymayı düzeltici veya ağ görmez."""
from ortam import scene, count
from zihin import Brain, read, inputs, streams, code, np
import json, time, argparse
from pathlib import Path

def slide(x,d):
    y=np.zeros_like(x)
    if d>0:y[:,d:]=x[:,:-d]
    elif d<0:y[:,:d]=x[:,-d:]
    else:y[:]=x
    return y

def align(pcm,bank):
    # Yalnızca ses ve daha önce saklanmış ses izleri var.
    wave=[pcm,slide(pcm,-32),slide(pcm,32)]
    costs=np.stack([inputs(q,bank)[1][:,0] for q in wave])
    k=costs.argmin(0)
    best=costs.min(0)
    # Çoklu deneme yüzünden yabancı seslerin tanıdık çıkma riskini sınırla.
    k[(best>=.235)|(costs[0]-best<=.05)]=0
    return np.stack(wave)[k,np.arange(len(pcm))]

def run(b,x,v,adjust):
    if adjust:x=align(x,b.bank)
    used=np.zeros(len(x),bool)
    def see(ids):
        used[ids]=True
        return v[ids]
    a,n,z=b.decide(x,see,budget=[0,0],detail=True)
    assert used.sum()==n<=len(x)//4
    return a,z['top'],used

def totals(ans,top,used,y):
    num=count(ans,y,used.sum(),dict(top=top,used=0,diff=0))
    return {k:v for k,v in num.items() if k not in ('consult','flip')}

def main(folder):
    rows=[]
    modes=['full','align']
    for i in range(8):
        b=Brain(read(folder/'M110'/f'{i}.json.gz'))
        state=code(b.state())
        x,v,y,_=scene(streams(i),23907100+i,256)
        rng=np.random.default_rng(761420+i)
        true=np.zeros(len(y),int)
        for group in (y<0,y>=0):
            true[group]=rng.permutation(np.resize(np.roll(np.arange(-48,49,16),i),128))
        obs=x.copy()
        for delta in np.unique(true):
            ids=true==delta
            obs[ids]=slide(x[ids],delta)
        masks={'all':np.ones(len(x),bool),**{str(j):abs(true)==j for j in (0,16,32,48)}}
        measures={}
        for mode in modes:
            a,t,used=run(b,obs,v,mode=='align')
            measures[mode]={tag:totals(a[idx],t[idx],used[idx],y[idx]) for tag,idx in masks.items()}
        # Zamanlama ek veridir. İlk iki çağrı ısınma, sonraki beş dönüşümlü.
        samples={k:[] for k in modes}
        for cycle in range(5):
            for k in modes[::(-1)**(cycle+i)]:
                start=time.process_time_ns()
                run(b,obs,v,k=='align')
                samples[k].append((time.process_time_ns()-start)/256000)
        assert code(b.state())==state
        rows.append(dict(i=i,counts=measures,cpu_us={k:float(np.median(samples[k])) for k in modes}))
    sums={k:{tag:{key:sum(r['counts'][k][tag][key] for r in rows)
                 for key in rows[0]['counts'][k][tag]} for tag in masks} for k in modes}
    return dict(counts=sums,cpu_us={k:float(np.median([r['cpu_us'][k] for r in rows])) for k in modes},students=rows)

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('folder',type=Path)
    arg.add_argument('--output',type=Path,required=True)
    opts=arg.parse_args()
    data=main(opts.folder)
    with opts.output.open('x') as dest:
        json.dump(data,dest,ensure_ascii=False,allow_nan=False,indent=2)
        dest.write('\n')
    print(data['counts'],data['cpu_us'])
