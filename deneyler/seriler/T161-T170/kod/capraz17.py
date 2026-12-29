"""Sonraki kontrol • aynı ağ, aynı üst adım, farklı maliyet ile nedensel adres kontrolü."""
from t170 import *
def calis():
    p=alver(S,ORT,q)
    bas=al('t170.json')
    kont={}
    for aday in (16,1):
        t=T if aday==16 else list(map(np.array,TR['ag'][h['adim']]))
        for mod in ('canli','kilit'):
            d=olc(p,t,beta,mod)[0]
            if aday==16:assert d==bas['ayrinti'][mod]
            kont[f'{aday}_{mod}']=d
    # Önceki turun tüm olayları bu turdan daha eskidir. Aynı adres gecikme kontrolüdür.
    (X,V,P0,G),*z=p
    once=np.zeros_like(X);once[1:]=X[:-1];once[0,:,0]=1.
    for ad in ('kendi','baska'):
        x=once if ad=='kendi' else np.roll(once.reshape(64,-1,10,D),1,axis=2).reshape(once.shape)
        kont[ad]=olc(((x,V,P0,G),*z),T,0.,'kilit')[0]
    rap={a:ozet(l) for a,l in kont.items()}
    d={}
    for a,b in [('16_canli','1_canli'),('16_kilit','1_kilit'),('kendi','baska')]:
        d[a+'_'+b]={k:fark(kont[a],kont[b],k) for k in ('hasar','son','iki_yon','sekiz')}
    kay('capraz17.json',dict(ozet=rap,kayit=kont,fark=d))
    for a,l in rap.items():print(a,*[l['toplam'][k] for k in ('hasar','son','iki_yon','sekiz')])
if __name__=='__main__':calis()
