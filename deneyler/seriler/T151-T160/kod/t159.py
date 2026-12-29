from deney04 import *
import concurrent.futures as cf
def ilk(tur):
    uzun,beta=tur
    q=ILK; log=[]
    for n in range(15800,15816):
        b=baslat(n)
        s=0
        tur=list(ORT)
        random.Random(n*7).shuffle(tur)
        for ad in tur:
            u=Sinir(b[2],theta=q,uzun=uzun,beta=beta)
            z,_,_,_=akis(n,ad,b,{'canli':u})
            q=u.q;s+=z['canli']['dogru']
        log.append(s)
    return dict(theta=q,uzun=uzun,beta=beta,log=log)
def modeller(p,h,t):
    soz=dict(theta=h['theta'],uzun=h['uzun'],beta=h['beta'])
    return {'canli':Sinir(p,**soz),'aktar':Sinir(p,'aktar',**soz),
            'sifirdan':Sinir(p,'sifirdan',beta=h['beta'],uzun=h['uzun']),
            'ters':Sinir(p,'ters',**soz),'ilk':Sinir(p,'ilk'),
            'donuk':Sinir(p,'donuk'),'sabit':Sinir(p,'sabit',sabit=t['sabit']),
            'gec':Sinir(p,'gec',sabit=t['gec'])}
def dene():
    t=json.loads((OUT/'t158.json').read_text())
    with cf.ProcessPoolExecutor(3) as havuz:
        h=list(havuz.map(ilk,[(False,.08),(True,.08),(True,.25)]))
    h.append(dict(theta=t['theta'],uzun=False,beta=.25,log=[g['eylem'] for g in t['kayit']]))
    f=defaultdict(list); a=defaultdict(list)
    for n in range(15900,15906):
        b=baslat(n)
        for ad in (*ORT,'rol','tersrol'):
            ag={str(i):Sinir(b[2],theta=x['theta'],uzun=x['uzun'],beta=x['beta']) for i,x in enumerate(h)}
            ag.update({k:v for k,v in modeller(b[2],h[-1],t).items() if k in ('sabit','gec','donuk')})
            z=akis(n,ad,b,ag)[0]
            for m,u in z.items():(f if ad in ORT else a)[m].append(u)
    sk={k:topla(list(l)) for k,l in f.items()}
    sec=max(range(len(h)),key=lambda i:sk[str(i)]['dogru'])
    yaz('t159.json',dict(ayar=h,sec=sec,tarama=sk,roller={k:topla(l) for k,l in a.items()}))
    print('T159',sec)
if __name__=='__main__':dene()
