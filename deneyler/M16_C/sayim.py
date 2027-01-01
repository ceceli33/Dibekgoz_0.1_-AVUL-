"""Offline verification of the published, aggregate counts."""
import os
for key in ('OPENBLAS','MKL','OMP','BLIS'):
    os.environ[key+'_NUM_THREADS']='1'
import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'sonuc'
F='ABCDUO'
NAMES=('m16','once16','always16','g4','m14','transform','m15')
SEEDS=(111,222,333)
MODES=('obs','bad','distractor')
RECORD=json.loads((OUT/'kayit.json').read_text(encoding='utf8'))

def require(ok,where):
    if not ok:
        raise ValueError(where)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verify_files():
    rows=(ROOT/'SHA256SUMS').read_text(encoding='utf8').splitlines()
    require(len(rows)>10,'manifest')
    for row in rows:
        sha,name=row.split('  ',1)
        require(sha==digest(ROOT/name),name)
    require(digest(ROOT/'KABUL.md')==RECORD['archive_commitments']['acceptance_sha256'],'protocol')
    print(len(rows),'dosya doğrulandı.')

@lru_cache(None)
def blocks():
    result={}
    with (OUT/'blok.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            key=tuple(row[a] for a in ['budget','model','input','family'])
            kind,n,k,g=key
            m=18 if g=='O' else 36
            require(kind in ('fixed','timed') and n in NAMES and g in F and
                    k in (MODES if kind=='fixed' else MODES[:2]) and key not in result,key)
            sums=np.array([int(x) for x in row['hits_per_block'].split()])
            def seeds(col):
                return np.array([int(row[col+'_'+str(x)]) for x in SEEDS])
            correct,perfect,best=seeds('hits'),seeds('perfect'),int(row['best'])
            require(len(sums)==m and min(sums)>=0 and max(sums)<=13824//m,key)
            require(sum(correct)==sum(sums) and min(correct)>=0 and max(correct)<=72*best,key)
            require(0<=best<=64 and min(perfect)>=0 and np.all(perfect*64<=correct)
                    and (best==64)==bool(sum(perfect)),key)
            result[key]=(correct,perfect,best,sums)
    require(len(result)==210,'210 subgroups')
    return result

@lru_cache(None)
def group(n,k='obs',f='ALL',kind='fixed'):
    rows=[blocks()[kind,n,k,g] for g in (F if f=='ALL' else f)]
    return dict(hits=sum(r[0] for r in rows),perfect=sum(r[1] for r in rows),
                best=max(r[2] for r in rows),tasks=216*len(rows),queries=13824*len(rows))

def total(n,k='obs',f='ALL',kind='fixed'):
    return int(group(n,k,f,kind)['hits'].sum())

def pct(n,k='obs',f='ALL',kind='fixed'):
    return 100*total(n,k,f,kind)/group(n,k,f,kind)['queries']

@lru_cache(None)
def draws(f):
    groups=F if f=='ALL' else f
    rng=np.random.default_rng(161617+sum(map(ord,groups)))
    counts=[18 if g=='O' else 36 for g in groups]
    return [rng.multinomial(m,np.full(m,1/m),size=20000).astype(float) for m in counts]

@lru_cache(None)
def paired(n,k='obs',f='ALL',kind='fixed'):
    # Resample sums of groups. Individual answers are never required.
    groups=F if f=='ALL' else f
    values=np.zeros(20000)
    for j,g in enumerate(groups):
        sums=blocks()[kind,'m16',k,g][3]-blocks()[kind,n,k,g][3]
        values+=draws(f)[j]@sums
    return pct('m16',k,f,kind)-pct(n,k,f,kind),*np.percentile(values*100/(13824*len(groups)),[2.5,97.5])

def summaries():
    with (OUT/'sayim.csv').open(encoding='utf8') as stream:
        rows=list(csv.DictReader(stream))
    require(len(rows)==245 and len({(r['budget'],r['model'],r['input'],r['family']) for r in rows})==245,'row count')
    for r in rows:
        a=group(r['model'],r['input'],r['family'],r['budget'])
        require([a['hits'].sum(),a['queries'],a['perfect'].sum(),a['tasks'],a['best']]==
                [int(r[j]) for j in ['hits','queries','perfect','tasks','best']],r)
        require(abs(100*a['hits'].sum()/a['queries']-float(r['percent']))<=5.01e-7,r)
    print('245 satırdaki sayılar, oranlar ve tam görevler doğrulandı.')

def timing():
    result={}
    with (OUT/'sure.csv').open(encoding='utf8') as stream:
        for r in csv.DictReader(stream):
            key=(r['series'],r['model'])
            v=result.setdefault(key,[])
            require(int(r['trial'])==len(v)+1 and int(r['seed'])==SEEDS[len(v)%3],key)
            v.append(float(r['cpu_ms']))
    require(all(len(v)==120 and min(v)>0 and np.isfinite(v).all() for v in result.values()),'120 times')
    return {k:np.percentile(v,[50,95]) for k,v in result.items()}

def audit():
    summaries()
    t=timing()
    print('4.000 adım         temiz %   ±10 %    B %    tam görev    medyan ms     p95 ms')
    for n in NAMES:
        a=group(n)
        med,p95=t['primary',n]
        print(f'{n:16s} {pct(n):8.3f} {pct(n,"bad"):8.3f} {pct(n,f="B"):7.3f}   {a["perfect"].sum()}/1296    {med:10.4f}  {p95:10.4f}')
    for n in ('g4','m15','once16','always16','m14','transform'):
        for f in ('B','ALL'):
            delta,lo,hi=paired(n,f=f)
            print(f'M16-C − {n:10s} {f:4s} {delta:+.3f} pp [{lo:+.3f}, {hi:+.3f}]')
    counts=RECORD['B_totals']
    a,c=counts['m16'],counts['g4']
    require(0<counts['common_clean']<=min(total(n,f='B') for n in ('m16','g4')),'overlap')
    for n in ('m16','g4'):
        z=counts[n]
        require(0<=z['common_retained']<=min(counts['common_clean'],z['retained'])
                and z['retained']<=min(total(n,k,'B') for k in ('obs','bad'))
                and 0<=2*z['both_views']<=total(n,f='B'),n)
    def seed_B(n):
        return group(n,f='B')['hits']/4608
    def reach(n,k,f,lower):
        delta,lo,_=paired(n,k,f)
        return delta>=0 and lo>lower
    x=paired('m15',f='B')
    # Gate 1 includes an external source review. The public script cannot certify it.
    gates=[
        reach('g4','obs','B',-1) and 100*(seed_B('m16')-seed_B('g4')).min()>=-2,
        x[0]>=5 and x[1]>0,
        all(reach('g4',k,'B',-1) for k in MODES[1:]),
        all(reach('g4',k,'ALL',-.5) for k in MODES),
        all(paired('g4',f=f)[0]>=-1 for f in F if f!='B'),
        np.all(t['primary','m16']<=t['primary','m14']),
        all(total('m16',k,f,'timed')>=total(n,k,f,'timed')
            for n in ('g4','m14','transform') for k,f in [('obs','ALL'),('bad','ALL'),('obs','B')]),
        min(paired('once16')[:2])>0 and paired('always16')[0]>=-.5 and t['primary','m16'][0]<t['primary','always16'][0],
        a['both_views']>=c['both_views'],
        a['retained']/total('m16',f='B')>=c['retained']/total('g4',f='B') and a['common_retained']>=c['common_retained'],
        all(group('m16',f=f)['perfect'].min()/72>=.9 for f in F)]
    require(list(map(bool,gates))==RECORD['gates'][1:],'gates 2–12')
    gap=total('g4',f='B')-total('m15',f='B')
    gain=total('m16',f='B')-total('m15',f='B')
    print(f'B telafisi {gain}/{gap} = %{100*gain/gap:.3f}')
    print('2–12 içinde geçenler',*[j for j,v in enumerate(gates,2) if v])
    print('1. madde özgün incelemeden aktarıldı. Kaydedilen karar',RECORD['decision'])
    require(('ADAY' if all([RECORD['gates'][0],*gates]) else 'VETO')==RECORD['decision'],'decision')

if __name__=='__main__':
    verify_files()
    audit()
