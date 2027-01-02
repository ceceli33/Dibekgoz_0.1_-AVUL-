"""Ham tahminlerden önceden belirlenen on iki maddeye. Ayrı sayım denetimi ayrıca gerekir."""
import numpy as np,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
def rd(f):return json.loads((root/f).read_text())
def pct(a):return float(100*np.mean(a))
def ci(x):
    x=np.asarray(x,dtype=float).reshape(512,-1).mean(1)
    r=np.random.default_rng(25012703)
    q=np.concatenate([x[r.integers(0,512,(500,512))].mean(1) for i in range(20)])
    return [pct(x),*np.percentile(q*100,[2.5,97.5]).tolist()]
def score(r,s,meta):
    a=r['d_a'];req=r['d_req'];need=req!=3;f=np.arange(8)%2
    v=r['d_label']
    early=(r['d_first'][:,np.arange(8),f].argmax(-1)==v)
    final=(r['d_end'][:,np.arange(8),f].argmax(-1)==v)
    rand=(r['d_rand']==v[:,:,None]).mean(2)
    net=final-.08*(a!=3)
    base=np.where(a!=3,rand-.08,early)
    d=dict(d_tam=pct((req==a).all(1)),d_gerekli=pct(a[need]==req[need]),d_gereksiz=pct(a[~need]!=3),
        d_onceki=pct(r['prev'][~need]!=3),
        d_azalma=ci((r['prev'][~need]!=3).astype(float)-(a[~need]!=3)),
        d_ilk=pct(early),d_son=pct(final),d_okuma=pct(a!=3),d_net=pct(net),d_rastgele=pct(base),
        d_fark=ci(net-early),d_rfark=ci(net-base),dur_pahali=pct(r['d_high']==3),dur_aykiri=pct(r['irr']==3),dur_temiz=pct(r['clean']==3))
    for k in ('n','nb','extra'):
        u=r[k+'_need'];act=r[k+'_act'];want=r[k+'_want']
        d[k]=dict(gerekli=pct(act[u]==want[u]),gereksiz=pct(act[~u]!=3),
            ilk=pct(r[k+'_before'].argmax(1)==r[k+'_y']),son=pct(r[k+'_end'].argmax(1)==r[k+'_y']))
    e=r['e_a'];want=r['e_req']
    fixed=np.repeat(e[:,::2],2,axis=1)
    d.update(e_tam=pct((e==want).all(1)),e_tek=pct(e==want),e_sabit=pct(fixed==want),
        e_oynama=float(max(abs(r[k][:,::2]-r[k][:,1::2]).max() for k in ('e_first','d_first'))))
    d.update(u=[pct(x) for x in r['u_hit'].T],u_tam=pct(r['u_hit'].all(1)))
    for k,m in [('G2',2),('G4',4)]:
        q=r[k+'_q']; ix=r[k+'_members']
        mass=np.take_along_axis(q,ix,axis=1)
        full=(np.sort(np.argsort(-q,axis=1)[:,:m],axis=1)==ix).all(1)
        d[k]=dict(kume=pct(full),kutle=float(mass.sum(1).mean()),birlikte=pct(full&(mass.sum(1)>=.9)&(mass.min(1)>=.6/m)),ikinci=pct(r[k+'_hit2']))
    for k in ['T','T3']:
        d[k]=dict(cift=pct(r[k+'_hit'].all(1)),tek=pct(r[k+'_hit']),sabit=pct(r[k+'_fixed']))
    audit=meta[str(s)]['tek']; size=rd('uzman/18.json')['seed'][str(s)]['toplam_bayt']
    d.update(bayt=size,oynama=float(r['perm'][...,0].max()),degisim=float(100*r['perm'][...,1].max()/512),
        tekli=sum(t['n'] for t in audit),dur=sum(t['dur'] for t in audit),ters=sum(t['ters'] for t in audit),tek_ok=all(t['ok'] for t in audit))
    u=[size<=1000000,
       d['tek_ok'] and d['ters']==4096 and meta['cakisma']['ok'] and rd('uzman/16.json')['ok'],
       min(d['u'])>=95 and d['u_tam']>=90,
       all(d[k]['birlikte']>=90 and d[k]['ikinci']>=95 for k in ['G2','G4']),
       d['T']['cift']>=90 and d['T']['cift']-d['T']['sabit']>=60 and d['T3']['cift']>=75,
       d['d_tam']>=80 and d['d_gerekli']>=90 and d['d_gereksiz']<=10 and d['d_azalma'][0]>=50 and d['d_azalma'][1]>0,
       d['e_tam']>=85 and d['e_tek']-d['e_sabit']>=30 and d['e_oynama']<=1e-5,
       d['dur_pahali']>=95 and min(d['dur_aykiri'],d['dur_temiz'])>=90 and d['tek_ok'] and d['dur']>0,
       min(d[x][0] for x in ('d_fark','d_rfark'))>=10 and min(d[x][1] for x in ('d_fark','d_rfark'))>0 and d['d_son']>=95,
       all(d[k]['gerekli']>=90 and d[k]['gereksiz']<=10 and d[k]['son']>=95 for k in ['n','nb']),
       d['degisim']<=1 and d['oynama']<=.0001 and d['tek_ok'] and d['tekli']==4096 and r['hidden'].all(),
       meta['kayit']==11*512 and rd('uzman/12.json')['ok'] and all(x['esit'] for x in rd('TEKRAR.json').values())]
    d['kosul']=[bool(z) for z in u]
    return d
def evaluate(out):
    meta=json.loads((out/'meta.json').read_text())
    result={}
    for s in [111,222,333]:
        with np.load(out/f'ham{s}.npz',allow_pickle=False) as a:result[str(s)]=score(dict(a),s,meta)
    return result
if __name__=='__main__':
    out=Path(sys.argv[1]);tab=evaluate(out)
    (out/'olcum.json').write_text(json.dumps(tab,indent=2,allow_nan=False))
    for s,d in tab.items():print(s,sum(d['kosul']),d['kosul'])
