"""T169 ikinci geliştirme. Koruma maliyeti asimetrik eğitim. Gizli gerçek erişilemez."""
from birles17 import *
from concurrent.futures import ProcessPoolExecutor
def train(k):
    ag,loss,err=egit(veri,risk=k)
    return dict(risk=k,ag=ag,loss=loss,hata=err)
def calis():
    global veri
    u=al('t168.json')
    veri=dizi([ak(n,a,u['soru'])[:2] for n in range(16800,16812) for a in ORT])
    import multiprocessing
    # Ortak salt okunur eğitim verisi.
    with ProcessPoolExecutor(4,mp_context=multiprocessing.get_context('fork')) as ex:
        c=list(ex.map(train,[3.,8.,16.,32.]))
    p=alver(range(16900,16906),ORT,u['soru'])
    l=[]
    for i,w in enumerate(c):
        for n in ('32','64','96','128'):
            for b in (.01,.1,.4,1.2):
                h=ozet(olc(p,list(map(np.array,w['ag'][n])),b)[0])
                l.append(dict(i=i,adim=n,beta=b,**h))
                print(i,n,b,len(h['gecis']),*[h['toplam'][a] for a in ('hasar','iki_yon','son','sekiz')],flush=True)
    sec=max(range(len(l)),key=lambda i:(len(l[i]['gecis']),l[i]['toplam']['son'],l[i]['toplam']['sekiz']))
    x=l[sec]
    t=list(map(np.array,c[x['i']]['ag'][x['adim']]))
    sabit={}
    for mod,vals in [('sabit_aktar',[(a,r) for a in (.05,.1,.2,.35,.5,.7,.9) for r in (0.,.05,.2,.4,.75)]),
                     ('oynatma_sabit',[(a,) for a in (0.,.05,.1,.2,.4,.6,.8,1.)]),
                     ('karar_hizi',[(a,) for a in (.05,.1,.2,.35,.5,.7,.9)])]:
        grup=[dict(oran=v,**ozet(olc(p,t,x['beta'],mod,v)[0])) for v in vals]
        g=max(grup,key=lambda j:(len(j['gecis']),j['toplam']['son'],j['toplam']['sekiz']))
        sabit[mod]={'sec':g['oran'],'deneme':grup}
    kay('t169b.json',dict(sec=sec,adaylar=l,egitim=c,sabit=sabit))
    print('Sec',sec,x['gecis'],x['toplam'])
if __name__=='__main__':calis()

