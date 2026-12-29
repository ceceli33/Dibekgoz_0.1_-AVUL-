"""Birleşik ağda yerel üst öğrenme. Her adres kendi izini tutar, başka dünyayla birleşmez."""
from ogren17 import *
def alver(seeds,ort,q,kim='ag',uret=None):
    d=[];tanim=[];istat=[]
    for n in seeds:
        for ad in ort:
            p,rows,_,stats,ornek=ak(n,ad,q,kim,kayit=True,dis=uret(n,ad) if uret else None)
            d.append((p,rows));tanim.append((n,ad));istat.append((stats,ornek))
    x,v,p,g=dizi(d)
    z=np.array([[[a[0],a[1],a[2],a[3],*a[6:]] for a in rows] for _,rows in d],dtype=np.int32)
    z=z.reshape(len(d),64,10,-1)
    z=np.take_along_axis(z,z[:,:,:,1:2].argsort(axis=2),axis=2).transpose(1,0,2,3).reshape(64,-1,z.shape[-1])
    assert np.all(z[:,:,1]==np.arange(10*len(d))%10)
    # Açık alanlar ile zaman. G'nin henüz gelmeyen kısmı yerel üst güncellemede MASKELİ.
    g=g.copy()
    g[:-1,:,0]*=z[:-1,:,12]<=z[1:,:,6]
    g[-1]=0
    return (x,v,p,g),z,np.array([t[0] for t in d],float),tanim,istat
def sinir(veri,t,beta,mod='canli',sabit=None):
    X,V,P,G=veri
    h,_=ileri(X,t)
    hz=h@t[1]
    if mod=='kilit':beta=0.
    temel=np.tile(E,(X.shape[1]//10,1));f=temel.copy();m=temel.copy()
    w=np.zeros((len(f),4));dF=np.zeros((len(f),10,4));dM=dF.copy()
    sin=[];say=np.zeros((len(f),3),dtype=int)
    dq=np.zeros_like(w)
    for i in range(64):
        # Önceki olayın gecikmiş sonucu şimdi ulaşmışsa eski tahmini değerlendir.
        once=w
        w=np.clip(w+beta*dq,-5,5)
        o=sig(hz[i]+w)
        u,a,b,r=[o[:,j:j+1] for j in range(4)]
        if mod=='oynatma_yok':r=r*0.
        elif mod=='oynatma_ters':r=1-r
        elif mod=='sabit_aktar':b=b*0+sabit[0];r=r*0+sabit[1]
        elif mod=='tek':b=b*0+1;r=r*0
        elif mod=='donuk':a=a*0;b=b*0;r=r*0
        elif mod=='ters_ust':pass
        elif mod=='aktarim_yok':b=b*0
        elif mod=='karar_hizi':a=a*0+sabit[0]
        elif mod=='oynatma_sabit':r=r*0+sabit[0]
        # Geri bildirimden önceki hıza ait tahmin. Bu gradyan bir sonraki ziyarete saklanır.
        vf=((f*P[i]).sum(1,keepdims=True)-G[i])*abs(G[i])
        vm=((m*P[i]).sum(1,keepdims=True)-G[i])*abs(G[i])
        dq=-(vf*np.einsum('ijk,ij->ik',dF,P[i])+1.5*vm*np.einsum('ijk,ij->ik',dM,P[i]))
        if mod=='ters_ust':dq=-dq
        z=temel+u*(V[i]-temel)
        nf=f+a*(z-f)
        gec=m+r*(f-m)
        nm=gec+b*(nf-gec)
        dF.fill(0.)
        dF[:,:,0]=a*u*(1-u)*(V[i]-temel)
        dF[:,:,1]=a*(1-a)*(z-f)
        if mod=='karar_hizi':dF[:,:,1]=0.
        dM=dF*b[:,:,None]
        if mod!='sabit_aktar':dM[:,:,2]=b*(1-b)*(nf-gec)
        if mod not in ('sabit_aktar','oynatma_sabit'):
            dM[:,:,3]=(1-b)*r*(1-r)*(f-m)*(-1 if mod=='oynatma_ters' else 1)
        say+=np.column_stack([np.any(nf!=f,1),np.any(nm!=m,1),np.any(w!=once,1)])
        sin.append((f,m,nm,np.hstack([u,a,b,r])))
        f,m=nf,nm
    return tuple(np.stack(x) for x in zip(*sin)),(f,m,w,say)
def olc(paket,t,beta,mod='canli',sabit=None):
    veri,z,p,tanim,istat=paket
    (f,m,nm,gates),son=sinir(veri,t,beta,mod,sabit)
    # Yalnız değerlendirici gerçek eylemi ve değişim takvimini alır.
    hedef=z[:,:,4];yeni=z[:,:,5].astype(bool)
    tablo=np.array([taban(n)[0] for n,ad in tanim])
    guc=(f.reshape(64,-1,10,10)@p).reshape(64,-1,8)
    y=tablo[np.arange(len(tanim)*10)//10,hedef]
    dog=2*y-1
    eyl=np.where(guc>=0,1,-1)
    ac=np.take_along_axis(eyl,z[:,:,3,None],2)[:,:,0]
    gd=np.take_along_axis(dog,z[:,:,3,None],2)[:,:,0]
    an=nm.argmax(2)
    hareket=yeni[47]
    def toplu(x):return x.reshape(-1,len(tanim),10).sum((0,2))
    sabit=~hareket
    s=slice(16,None)
    uy=an==hedef
    hasar=(~uy[s]).any(0)&sabit
    ses=dict(eylem=toplu(ac[s]==gd[s]),sekiz=toplu((dog[s]==eyl[s]).sum(2)),
             hizli=toplu(f[s].argmax(2)==hedef[s]),once=toplu(m[s].argmax(2)==hedef[s]),
             son=toplu(uy[s]),hasar=toplu(hasar),sonunda=toplu(sabit&(~uy[-1])),
             degisim=toplu(hareket&uy[47]),donus=toplu(hareket&uy[-1]),
             iki_yon=toplu(hareket&uy[-1]&uy[47]),yanlis=toplu(sabit&(~uy[s])),
             odul=toplu(ac[s]==z[s,:,11]),mevcut=toplu(z[s,:,11]!=0),
             hizli_yaz=toplu(son[-1][:,0]),yavas_yaz=toplu(son[-1][:,1]),ust=toplu(son[-1][:,2]))
    detay=[dict(n=n,ad=ad,**{k:int(x[i]) for k,x in ses.items()},**istat[i][0]) for i,(n,ad) in enumerate(tanim)]
    return detay,(ac,gd,an,gates,f,m,son)
def top(s):
    h=Counter()
    for d in s:h.update({k:v for k,v in d.items() if k not in ('n','ad')})
    return dict(h)
def ozet(d):
    ort={a:top([x for x in d if x['ad']==a]) for a in dict.fromkeys(x['ad'] for x in d)}
    k=len(set(x['n'] for x in d))*5
    gec=[a for a,r in ort.items() if r['hasar']*20<=k and r['iki_yon']*10>=7*k]
    return dict(toplam=top(d),ortam=ort,gecis=gec)
def calis():
    u=al('t168.json')
    p=alver(range(16900,16906),ORT,u['soru'])
    log=[]
    for n in ('32','64','96','128'):
        t=list(map(np.array,u['ag'][n]))
        for b in (.01,.1,.4,1.2):
            x=ozet(olc(p,t,b)[0])
            log.append(dict(egitim=n,beta=b,**x))
            print(n,b,len(x['gecis']),*(x['toplam'][k] for k in ('hasar','iki_yon','son','sekiz')),flush=True)
    # İlk öncelik iki ölçütün birlikte geçilmesi. Sıralama puanı yalnız gelişim verisinden seçilir.
    sec=max(range(len(log)),key=lambda i:(len(log[i]['gecis']),log[i]['toplam']['son'],log[i]['toplam']['sekiz']))
    h=log[sec];t=list(map(np.array,u['ag'][h['egitim']]))
    sabit={}
    for mod,vals in [('sabit_aktar',[(a,r) for a in (.05,.1,.2,.35,.5,.7,.9) for r in (0.,.05,.2,.4,.75)]),
                     ('oynatma_sabit',[(a,) for a in (0.,.05,.1,.2,.4,.6,.8,1.)]),
                     ('karar_hizi',[(a,) for a in (.05,.1,.2,.35,.5,.7,.9)])]:
        grup=[dict(oran=v,**ozet(olc(p,t,h['beta'],mod,v)[0])) for v in vals]
        g=max(grup,key=lambda x:(len(x['gecis']),x['toplam']['son'],x['toplam']['sekiz']))
        sabit[mod]={'sec':g['oran'],'deneme':grup}
    kay('t169.json',dict(sec=sec,adaylar=log,sabit=sabit))
    print(sec,h['ortam'])
if __name__=='__main__':calis()

