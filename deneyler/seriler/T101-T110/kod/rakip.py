"""İki yönlü bağlantı için yerel tam sayı kontrolü. Girdi modeline yazmaz."""
from random import Random
from uyku.links import Links

class _Slots:
    """32 satır. Her satır 2 adres, 1 geçici seçim ve 8 oy baytı."""
    def __init__(self):
        self.data=bytearray([255,255,0]+[255]*8)*32
    def predict(self,a):
        pos=11*a
        v=self.data[pos+self.data[pos+2]]
        return -1 if v==255 else v
    def stable(self,a):
        v=self.data[11*a]
        return -1 if v==255 else v
    def observe(self,a,v):
        b=self.data
        j=11*a
        b[j+3:j+10]=b[j+4:j+11]
        b[j+10]=v
        b[j+2]=0
        if b[j]==v:
            return
        if b.count(v,j+3,j+11) >= (3 if b[j]==255 else 6):
            b[j+1],b[j]=b[j],v
            b[j+3:j+11]=bytes([255])*8
        elif b[j+1]==v:
            b[j+2]=1

def check(brain,sc,i):
    from zihin import seq
    original={k:brain.ln[k].state() for k in 'av'}
    models=[Links.restore(original[k]) for k in 'av']
    stats=[m.stats() for m in models]
    tabs=[_Slots(),_Slots()]
    # Tabloya ağın okuması veya ağırlıkları verilmez. Aynı başlangıç çiftleri sunulur.
    a,b=([int(v) for v in p] for p in seq(sc))
    for period in (a,b,a):
        for _ in range(12):
            for src,dest in enumerate(period):
                tabs[0].observe(src,dest)
                tabs[1].observe(dest,src)
    entry=sum(m.predict(x)==t.predict(x) for m,t in zip(models,tabs) for x in range(32))
    r=Random(9910471+int(i))
    # Her iki yönde, B'nin kısmen değiştiği yeni bir döngü ve yanıltıcı çiftler.
    mask=r.sample(range(32),16)
    c=a.copy()
    for x,y in zip(mask,mask[1:]+mask[:1]):
        c[x]=a[y]
    n=same=after=hits=refhits=lures=0
    for epoch in range(12):
        order=list(range(32))
        r.shuffle(order)
        latent=c if epoch<8 else a
        inv={v:j for j,v in enumerate(latent)}
        for src in order:
            dest=latent[src]
            observed=dest
            if r.randrange(8)==0:
                observed=(dest+1+r.randrange(31))%32
                lures+=1
            for d,x,y,target in ((0,src,observed,dest),(1,observed,src,inv[observed])):
                model,table=models[d],tabs[d]
                p,q=model.predict(x),table.predict(x)
                n+=1
                same+=int(p==q)
                hits+=int(p==target)
                refhits+=int(q==target)
                model.observe(x,y)
                table.observe(x,y)
                after+=int(model.stable(x)==table.stable(x) and model.predict(x)==table.predict(x))
    assert all(brain.ln[k].state()==original[k] for k in 'av')
    return dict(n=n,same=same,after=after,entry_same=entry,lures=lures,
                net_hits=hits,table_hits=refhits,table_bytes=sum(len(t.data) for t in tabs),
                num_params=sum(s['parameters'] for s in stats),
                param_bytes=sum(s['weight_bytes'] for s in stats),
                net_aux_bytes_min=2*32*9,net_state_json_bytes=sum(s['bytes'] for s in stats),
                param_bytes_after=sum(m.stats()['weight_bytes'] for m in models))

if __name__=='__main__':
    from types import SimpleNamespace
    from zihin import linkset,seq,learn,streams
    for i in range(8):
        sc=streams(i)
        a,b=seq(sc)
        ln=linkset(i)
        for p in (a,b,a):
            for _ in range(12):
                for x,y in enumerate(p):
                    learn(ln,x,int(y))
        z=check(SimpleNamespace(ln=ln),sc,i)
        assert z['entry_same']==64 and z['table_bytes']==704
        assert z['same']==z['after']==z['n']==768 and z['net_hits']==z['table_hits']
        print(i,z)
