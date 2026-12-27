"""S02 AvulAlan sınıfının değiştirilmemiş kopyası (Avul_S02_CPU_Denetim.zip · S02/kod/model.py)
ve S02 egit.py eğitim kuralının S03 veri biçimine uyarlanmış hali. PyTorch ile.
T4 defteri önce s02_port ile eşliğini sınar.
"""
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


class AvulAlan(nn.Module):
    def __init__(self,E):
        super().__init__()
        d=E.size(1)
        self.E=nn.Embedding.from_pretrained(E,freeze=False,sparse=True)
        self.olcek=nn.LayerNorm(d)
        self.adres=nn.Linear(d,3)
        self.sira=nn.Linear(3*d,d)
        self.iz=nn.Linear(2*d,d,bias=False)
        self.yaz=nn.Linear(d,32)
        self.komsu=nn.Linear(32,6)
        self.yon=nn.Parameter(torch.empty(6,32))
        nn.init.normal_(self.yon,0,.25)
        self.yerel=nn.Linear(32,32,bias=False)
        self.denge=nn.Linear(d,32,bias=False)
        self.gecit=nn.Linear(64,32)
        self.oku=nn.Linear(32,d,bias=False)
        self.merkez=nn.LayerNorm(d)
        self.cikis=nn.Linear(d,d,bias=False)
        k=torch.arange(64)
        xyz=torch.stack((k//16,(k//4)%4,k%4),-1)
        yon=torch.cat([torch.eye(3,dtype=torch.long),-torch.eye(3,dtype=torch.long)])
        off=xyz[:,None,:]+yon[None,:,:]
        valid=((off>=0)&(off<4)).all(-1)
        a=torch.tensor([16,4,1])
        self.register_buffer("ek",torch.cartesian_prod(*[torch.arange(2)]*3),persistent=False)
        self.register_buffer("adim",a,persistent=False)
        self.register_buffer("yakin",torch.where(valid,off@a,64),persistent=False)
        p=torch.randperm(64,generator=torch.Generator().manual_seed(57917))
        self.register_buffer("bozuk",p,persistent=False)

    def konum(self,e):
        return 3*torch.sigmoid(self.adres(self.olcek(e)))
    def forward(self,ids,uz,kip="tam",gozlem=False):
        assert kip in ("tam","karisik","kapali")
        b,t=ids.shape
        g=self.E(ids)
        x=self.olcek(g)
        maske=(torch.arange(t,device=ids.device)[None,:]<uz[:,None]).unsqueeze(-1)
        x=x*maske
        # Öğrenilen yönlü yerel bağlam. Sınır dolgusunun katkısı sıfır.
        pad=F.pad(x,(0,0,1,1))
        # Uzak geçmiş ve devam için iki ayrı geçici iz. Her satırın izi ayrıdır.
        j=torch.arange(t,device=x.device)[None,:,None]
        sol=(x.cumsum(1)-x)/j.clamp_min(1).sqrt()
        sag=(x.flip(1).cumsum(1).flip(1)-x)/(uz[:,None,None]-1-j).clamp_min(1).sqrt()
        yakin=self.sira(torch.cat([pad[:,:-2],x,pad[:,2:]],-1))
        z=torch.tanh(yakin+self.iz(torch.cat([sol,sag],-1)))*maske
        c=z.sum(1)/uz[:,None]
        # Aynı kelimenin sayısal ağırlıkları değiştikçe üç boyutlu konumu da değişir.
        r=3*torch.sigmoid(self.adres(x))
        low=r.floor().long().clamp(0,2)
        dr=(r-low)[:,:,None,:]
        idx=((low[:,:,None,:]+self.ek)*self.adim).sum(-1)
        if kip=='karisik':idx=self.bozuk[idx]
        w=torch.where(self.ek.bool(),dr,1-dr).prod(-1)*maske
        # Her sözcük en yakın sekiz köşeye payıyla yazılır.
        deger=torch.cat([torch.tanh(self.yaz(z)),torch.ones_like(w[:,:,:1])],-1)
        writes=(deger[:,:,None,:]*w[:,:,:,None]).reshape(b,-1,33)
        kutu=x.new_zeros(b,64,33).scatter_add(1,idx.reshape(b,-1,1).expand(-1,-1,33),writes)
        yuk=kutu[:,:,32:]
        h=kutu[:,:,:32]/(1+yuk)
        aktif=(yuk>0).float()
        # Dört yanal ve iki dikey komşu. Sınırdan sarmalama yok.
        for _ in range(2):
            yakin=F.pad(h,(0,0,0,1))[:,self.yakin,:]
            agir=torch.sigmoid(self.komsu(h))
            hareket=(yakin*agir[:,:,:,None]*self.yon).sum(2)
            hedef=torch.tanh(self.yerel(h)+hareket+self.denge(c)[:,None,:])
            kapi=torch.sigmoid(self.gecit(torch.cat([h,hedef],-1)))
            h=(h+kapi*(hedef-h))*aktif
        geri=(h*yuk).sum(1)/uz[:,None]
        sinyal=self.oku(geri)
        if kip=='kapali':sinyal=torch.zeros_like(sinyal)
        q=F.normalize(self.cikis(self.merkez(c+sinyal)),dim=-1)
        if gozlem:
            return q,aktif.squeeze(-1).sum(1),sinyal.norm(dim=-1)
        return q



def durum_port(m):
    """Özgün sınıfın ağırlıklarını s02_port adlarıyla NumPy sözlüğüne çevirir."""
    d = {k: v.detach().float().cpu().numpy() for k, v in m.state_dict().items()}
    d["E"] = d.pop("E.weight")
    return d


def egit(rows, E0, tohum, tur_sayisi=8, grup=128, cihaz="cuda", kayitci=None, durum=None):
    """S02 egit.py run() ile aynı: AdamW 0,002 + SparseAdam 0,018, iki yönlü grup içi
    karşılaştırmalı kayıp, aynı tekrar maskesi, aynı paket sırası kuralı."""
    torch.manual_seed(tohum + 1)
    m = AvulAlan(torch.from_numpy(np.array(E0, np.float32))).to(cihaz)
    ortak = [p for p in m.parameters() if p is not m.E.weight]
    a = torch.optim.AdamW(ortak, lr=.002, weight_decay=.0001)
    b = torch.optim.SparseAdam([m.E.weight], lr=.018)
    y = torch.tensor([j for j, _ in rows], device=cihaz)
    ln = np.array([len(r) for _, r in rows])
    X = np.zeros((len(y), ln.max()), dtype=np.int64)
    for i, (_, r) in enumerate(rows):
        X[i, :len(r)] = r
    bas_tur, bas_paket = 1, 0
    iz = []
    if durum is not None:
        m.load_state_dict(durum["m"]); a.load_state_dict(durum["a"]); b.load_state_dict(durum["b"])
        torch.set_rng_state(durum["rng"]); bas_tur, bas_paket, iz = durum["tur"], durum["paket"], durum["iz"]
    for ep in range(bas_tur, tur_sayisi + 1):
        rng = np.random.default_rng(tohum + 111007 + ep)
        s = rng.permutation(len(y))
        chunks = []
        for j in range(0, len(s), 8 * grup):
            f = s[j:j + 8 * grup]
            chunks.append(f[np.argsort(ln[f], kind="stable")])
        perm = np.concatenate(chunks)
        parts = [perm[i:i + grup] for i in range(0, len(perm), grup)]
        rng.shuffle(parts)
        for pi, p in enumerate(parts):
            if ep == bas_tur and pi < bas_paket:
                continue
            x = torch.from_numpy(X[p, :ln[p].max()].copy()).to(cihaz)
            u = torch.from_numpy(ln[p]).to(cihaz)
            ys = y[p] + 3   # S03 sözlüğünde başlıklar 3'ten başlar
            a.zero_grad(set_to_none=True); b.zero_grad(set_to_none=True)
            q = m(x, u)
            mat = 16 * (q @ F.normalize(m.E(ys), dim=-1).T)
            tekrar = ys[:, None].eq(ys[None, :]); tekrar.fill_diagonal_(False)
            mat = mat.masked_fill(tekrar, -1e5)
            dogru = torch.arange(len(p), device=cihaz)
            loss = .5 * (F.cross_entropy(mat, dogru) + F.cross_entropy(mat.T, dogru))
            loss.backward()
            if not torch.isfinite(nn.utils.clip_grad_norm_(ortak, 1.)) or not torch.isfinite(m.E.weight.grad.coalesce().values()).all():
                raise FloatingPointError("S02 gradyanı sonlu değil")
            a.step(); b.step()
            with torch.no_grad():
                m.E.weight[:2] = 0   # S03 dolgu ve bilinmeyen satırları sıfır kalır
            iz.append(dict(tur=ep, paket=pi, baslik=float(loss.detach())))
            if kayitci:
                kayitci(dict(m=m.state_dict(), a=a.state_dict(), b=b.state_dict(), rng=torch.get_rng_state(), tur=ep, paket=pi + 1, iz=iz), "paket")
        if kayitci:
            kayitci(dict(m=m.state_dict(), a=a.state_dict(), b=b.state_dict(), rng=torch.get_rng_state(), tur=ep+1, paket=0, iz=iz), "tur")
    return m, iz
