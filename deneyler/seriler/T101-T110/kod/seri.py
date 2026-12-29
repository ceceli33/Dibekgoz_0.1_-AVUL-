"""AVUL 0.3. Aşamalar tüm öğrencileri kaydettikten sonra topluca ilerler."""
from ortam import *
from koru import roots,regression
from donus import change
from hat.zemin import profile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from statistics import median
import time,argparse,resource
def path(folder,k,i):return folder/f'M{k}'/f'{i}.json.gz'
def logpath(folder,k):return folder/f'T{k}.json'
def sha(path):return sig(Path(path).read_bytes())
def wr(path,obj):
    data=json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'
    with path.open('x') as fp:fp.write(data)
    return sha(path)
def measures(sc,bg,i):
    ans={}
    for j,name in enumerate(NOISES):
        a,v,y,ids=scene(sc,9020300+10*i+j,256,name)
        ok=ids<N
        row={}
        for label,z,w in [('uniform',a,False),('weighted',a,True),('gain',transform(a,'gain'),True),('shift',transform(a,'shift'),True)]:
            pred,x=inputs(z,bg,w)
            yes=(x[:,0]<.265)&(x[:,2]>0)
            row[label]=dict(n=128,top=int((pred==ids).sum()),accepted=int(((pred==ids)&yes).sum()),false=int((yes&~ok).sum()))
        ans[name]=row
    return ans
def testgrid(b,ds,hold=False):
    modes=['full','solo','light','uniform','periodic','all','nocore']
    score={};rows={}
    for m in modes:
        score[m],rows[m]=trial(b,ds,m)
    y=ds[2]
    score['gain'],_=trial(b,ds,'full','gain')
    score['shift'],_=trial(b,ds,'full','shift')
    score['core_diff']=int((rows['full']!=rows['nocore']).sum())
    score['fixed']=int(((rows['full']==y)&(rows['solo']!=y)).sum())
    score['spoiled']=int(((rows['full']!=y)&(rows['solo']==y)).sum())
    score['decision_sha256']=sig(rows['full'].astype('<i2').tobytes())
    assert score['full']['flip']==score['core_diff']
    assert score['full']['ok']==score['solo']['ok']+score['fixed']-score['spoiled']
    if not hold:
        a,v,y,ids=ds
        shuffled=Brain(b.state())
        shuffled.av=np.roll(shuffled.av,1)
        score['shuffled_link']=trial(shuffled,ds)[0]
        score['shuffled_image']=trial(b,(a,np.roll(v,1,axis=0),y,ids))[0]
        # Arşivde iki tanıdık ancak birlikte görülmemiş parça. Kabul edilen her adres yanlış.
        bad=seq(streams(b.s['i']))[0][(ids[y>=0]+1)%N]
        w=raw(streams(b.s['i']),bad,'v','normal',np.random.default_rng(720380+b.s['i']))
        neg=(a[y>=0],w,np.full(len(bad),-1),ids[y>=0])
        score['wrong_pair']=trial(b,neg)[0]
    if hold:
        a,v,_,_=ds
        # Birer gözlemle, ara durdurma ve kaldığı yerden devam.
        tiny=Brain(b.state());seen=[]
        def runone(t):
            return int(tiny.decide(a[t:t+1],lambda ix:v[t:t+1][ix])[0][0])
        for t in range(96):
            if t==43:tiny=Brain(json.loads(code(tiny.state())))
            seen.append(runone(t))
        score['resume']=bool(np.array_equal(seen,rows['full'][:96]))
        score['restart_budget']=tiny.budget
        frozen=code(tiny.state())
        try:tiny.observe(a[:1],v[:1],'predicted')
        except ValueError:pass
        else:raise AssertionError('Internal guess became observation')
        assert frozen==code(tiny.state())
        score['no_fake']=True
        assert policy(b.s['specialist'])==b.s['policy']
        # Akışın sonunu değiştirince öndeki cevaplar değişmemeli.
        alt=a.copy();alt[80:]=0
        head=b.decide(alt,lambda ix:v[ix],budget=[0,0])[0]
        assert np.array_equal(head[:80],rows['full'][:80])
        score['causal']=True
    return score
def stage(k,i,s):
    sc=streams(i)
    if k==101:return regression(i,s['classic'],101)
    if k==102:
        bg=gallery(sc);s['gallery']=store_gallery(bg)
        assert all(np.array_equal(t,open_gallery(s['gallery'])[key]) for key,t in bg.items())
        return dict(events=N,bytes=sum(t.nbytes for t in bg.values()),unique=[len(np.unique(t,axis=0)) for t in bg.values()])
    bg=open_gallery(s['gallery'])
    if k==103:return measures(sc,bg,i)
    if k==104:
        pairs=read_pairs(sc,bg,729090+i)['A']
        ln=linkset(i)
        for _ in range(12):
            for a,v in pairs:learn(ln,a,v)
        s['links']=pack(ln)
        a,v=map(np.array,zip(*pairs))
        hit=int((view(ln['a'])[a]==v).sum()+(view(ln['v'])[v]==a).sum())
        fake=np.random.default_rng(329221+i).permutation(N)
        shuffled=int((view(ln['a'])[a[fake]]==v).sum()+(view(ln['v'])[v[fake]]==a).sum())
        return dict(correct=hit,n=64,shuffled=shuffled,stats={k:m.stats() for k,m in ln.items()})
    if k==105:return training(s)
    if k in (106,107):
        ln=unlinks(s['links'])
        z=change(k,i,ln,read_pairs(sc,bg,729090+i))
        s['links']=pack(ln)
        return z
    b=Brain(s)
    if k==108:
        return testgrid(b,scene(sc,1080150+i,512))
    if k==109:
        from rakip import check
        rawset=scene(sc,1097210+i,128);a,v=rawset[:2]
        def query(n,mode):
            # Tekil ölçümde dördüncü karardaki kullanılabilir hak. Tekrarlarda aynı bağlam.
            return b.decide(a[:n],lambda ix:v[ix],mode,budget=[3,0] if n==1 else [0,0])
        z=profile(b.av.tolist(),query)
        # Zamanlamaya veri üretimi ve eğitim dahil edilmez.
        t0=time.process_time_ns();got=policy(s['specialist']);t1=time.process_time_ns()
        assert got==s['policy']
        sizes={key:len(code(s[key])) for key in ('specialist','classic','gate','links')}
        return dict(speed=z,base=regression(i,s['classic'],109),compact=check(b,sc,i),
                    policy_build_us=(t1-t0)/1000,size=sizes,stored_json=len(code(s)),link_view_bytes=b.av.nbytes+b.va.nbytes)
    if k==110:
        z=testgrid(b,scene(sc,11083001+i,1024),True)
        z['classes']={}
        for j,name in enumerate(NOISES):
            z['classes'][name]=trial(b,scene(sc,11090001+10*i+j,256,name))[0]
        # Yeni ses kaynağı kimlikleri, eğitimde ve önceki sınamalarda yok.
        r=np.random.default_rng(1123334+i);idx=np.arange(2900,3028)
        a=raw(sc,idx,'a','white',r);v=raw(sc,idx,'v','normal',r)
        zz,nn=b.decide(a,lambda ix:v[ix],budget=[0,0])
        z['novel']=dict(n=len(idx),false=int((zz>=0).sum()),extra=int(nn))
        return z
    raise ValueError(k)
def worker(item):
    f,k,i,expected=item
    t=time.process_time_ns()
    if k==101:
        s=start(i)
        assert sha(BASE/f'seri/M90/{i}.json.gz')==expected
    else:
        inp=path(f,k-1,i)
        assert sha(inp)==expected
        s=read(inp)
    assert s['phase']==k-1 and s['i']==i
    z=stage(k,i,s)
    s['phase']=k;out=path(f,k,i)
    h=dump(out,s)
    assert read(out)['classic']==old.load(BASE/f'seri/M90/{i}.json.gz')
    return dict(i=i,test=z,sha=h,size=out.stat().st_size,worker_cpu=(time.process_time_ns()-t)/1e9,
                rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def result(f):
    def get(k):return [x['test'] for x in json.loads(logpath(f,k).read_text())['students']]
    def total(k,*keys):
        def at(x):
            for key in keys:x=x[key]
            return x
        return sum(map(at,get(k)))
    def pool(items):
        return {k:sum(x[k] for x in items) for k in items[0]}
    summaries={str(k):{m:pool([o[m] for o in get(k)]) for m in ('full','light','uniform','all','periodic','solo','nocore','gain','shift')} for k in [108,110]}
    t=summaries['110'];r=t['full']
    speed={n:{m:{q:median(z['speed'][n][m][q] for z in get(109)) for q in ['cpu_us','wall_us','peak_bytes']} for m in ['full','light','all']} for n in ['1','128']}
    x=speed['1']
    checks=dict(legacy=total(101,'ok')==total(109,'base','ok')==8,
        payload=total(102,'bytes')==4096,
        clean=total(104,'correct')==512,
        lure3=total(106,'false3')==0,
        restored=total(107,'restored')==8,
        accuracy=r['ok']>=.9*r['n'],hit=r['seen_hit']>=.85*r['old'],
        false=r['false']<=.05*(r['n']-r['old']),budget=r['extra']<=.25*r['n'],
        beats_simple=r['ok']>t['light']['ok'],beats_periodic=r['ok']>t['periodic']['ok'],
        gain=r['ok']-t['gain']['ok']<=.02*r['n'],shift=r['ok']-t['shift']['ok']<=.05*r['n'],
        cpu=x['full']['cpu_us']<x['all']['cpu_us'],resume=total(110,'resume')==8)
    return dict(tests=summaries,speed=speed,checks=checks,passed=sum(checks.values()),criteria=len(checks),
       decision='PASS' if all(checks.values()) else 'RESEARCH',novel=pool([o['novel'] for o in get(110)]),
       conditions={name:pool([o['classes'][name] for o in get(110)]) for name in NOISES},
       classic=total(101,'n')+total(109,'base','n'),reloaded=total(107,'local','wakes'),
       controls={k:total(110,k) for k in ['fixed','spoiled','core_diff','resume','no_fake','causal']})
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path);parser.add_argument('--jobs',type=int,default=4,choices=range(1,9))
    args=parser.parse_args()
    f=args.folder.resolve()
    if f.is_relative_to(BASE) or f.is_relative_to(HOME):
        parser.error('Kaynak ve T90 çalışma dizinlerinin dışında yeni bir klasör seçin.')
    f.mkdir(parents=True,exist_ok=False)
    (f/'.gitignore').write_text('*\n')
    base=roots();last=wr(f/'baslangic.json',dict(roots=base,plan=sha(HOME.parent/'PLAN.md')))
    expected=base['T90']
    with ProcessPoolExecutor(max_workers=args.jobs,mp_context=get_context('fork')) as ex:
        for k in range(101,111):
            print('T',k,'başladı',flush=True)
            (f/f'M{k}').mkdir()
            starttime=time.perf_counter()
            rows=list(ex.map(worker,[(f,k,i,expected[i]) for i in range(8)]))
            assert all(row['i']==i and sha(path(f,k,i))==row['sha'] for i,row in enumerate(rows))
            last=wr(logpath(f,k),dict(stage=k,prev=last,input=expected,students=rows,wall=time.perf_counter()-starttime))
            expected=[z['sha'] for z in rows]
            print('T',k,'sekiz kayıt doğrulandı',last[:14],flush=True)
    assert base==roots()
    z=result(f)
    wr(f/'ozet.json',dict(z,last=last))
    print(z['decision'],z['passed'],z['criteria'],flush=True)
if __name__=='__main__':main()
