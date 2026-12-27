"""Ek keşif paneli. Ağırlıkları değiştirmez. Ana kararın parçası değildir."""
from sinav import *

def extra(args):
    d,seed,arm=args
    p,kind,_=load(d,seed,arm)
    before=digest(p)
    z=make(981157,9,False)
    ids,w,s,c,o=z
    g=np.random.default_rng(981158)
    original,q,y=test_set(z)
    # Bazı kaynakların aynı hedefe gitmesine izin ver.
    free=(ids,g.integers(9,size=w.shape),s,c,o)
    # Dört tanıdık eylemin adlarını her dünyada kendi aralarında değiştir.
    # Simgeleri dünya içinde tutarlı takas et. Her satırda sıfırdan bellektir.
    sub=np.tile(np.arange(D),(N,1))
    for k in range(N):
        sub[k,SYMBOLS[32:]]=g.permutation(SYMBOLS[32:])
    ix=np.arange(N)
    renamed=(sub[ix[:,None],original],sub[ix[:,None,None],q],y)
    # Her gözlem arasına rastgele bir nesne sesi kat. Özgün gözlem korunur.
    filler=ids[ix[:,None],g.integers(9,size=(N,36))]
    more=np.concatenate([original.reshape(N,36,3),filler[:,:,None]],2).reshape(N,-1)
    # Aynı anlamlı olayları hedef, hareket, kaynak düzeninde yaz.
    mirrored=original.reshape(N,36,3)[:,:,::-1].reshape(N,-1)
    # Her iki komutun da icrasını görmemiş bir simgeye taşı.
    # Sınavda 16 eski ve 16 yeni nesne kimliğinden yalnız dokuzu nesne olarak var.
    # Bu yüzden kullanılmayan iki yeni kimlik, iki hareket adının yerini alabilir.
    r=np.tile(np.arange(D),(N,1))
    for k in range(N):
        idle=np.setdiff1d(SYMBOLS[16:32],ids[k])
        r[k,SYMBOLS[32+c[k]]]=g.choice(idle,2,replace=False)
    alien=(r[ix[:,None],original],r[ix[:,None,None],q],y)
    out={'kol':arm,'tohum':seed}
    for k,arr in [('standart',(original,q,y)),('coktan_bire',test_set(free)),('yeniden_ad',renamed),
                  ('ek_ses',(more,q,y)),('ters_yazim',(mirrored,q,y)),('yeni_komut_adlari',alien)]:
        out[k]=panel(p,kind,arr)[0]
    assert digest(p)==before
    return out

if __name__=='__main__':
    d=Path(sys.argv[1])
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        rows=list(pool.map(extra,[(d,s,a) for a in ('mixed','linear','feedback') for s in SEEDS]))
    with open(sys.argv[3],'x') as f:json.dump(rows,f,indent=1)
