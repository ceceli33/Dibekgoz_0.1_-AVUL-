"""AVUL 0.3. Ham duyular, korunan yerel ağlar ve yetki alanı ayrılmış T90."""
import os,sys,hashlib,json,gzip
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
HOME=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
if not os.environ.get('AVUL_T90'):
    raise RuntimeError('AVUL_T90 ile kendi AVUL02 tekrar çıktınızın AVUL02 alt dizinini belirtin.')
BASE=Path(os.environ['AVUL_T90']).resolve()
sys.path.insert(1,str(BASE))
from copy import deepcopy
import avul02 as old
import numpy as np
from uyku.links import Links
from denetim.gate import Gate
from duyu.sense import raw,encode,dist
if not __debug__:raise RuntimeError('Denetimler gerekli')
N=32
def code(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sig(data):return hashlib.sha256(data).hexdigest()
def dump(p,s):
    data=gzip.compress(code(s),compresslevel=4,mtime=0)
    with Path(p).open('xb') as f:f.write(data)
    assert read(p)==s
    return sig(data)
def read(p):
    s=json.loads(gzip.decompress(Path(p).read_bytes()))
    assert s['version']=='AVUL-0.3' and 0<=s['i']<8
    return s
def start(i):
    classic=old.load(BASE/f'seri/M90/{i}.json.gz')
    return dict(version='AVUL-0.3',i=i,classic=classic,specialist=deepcopy(classic),phase=100,
                gallery=None,links=None,gate=None,policy=None,threshold=None)
def gallery(sc):
    # Simülatörün iki ayrı temiz kayıt havuzu. Anahtarların kendisi belleğe girmez.
    return {k:encode(raw(sc,np.arange(N),k,'clean',np.random.default_rng(42)),k)[0] for k in 'av'}
def store_gallery(g):
    assert all(t.dtype==np.uint8 and t.shape==(N,8) for t in g.values())
    return {k:t.tobytes().hex() for k,t in g.items()}
def open_gallery(s):
    return {k:np.frombuffer(bytes.fromhex(v),dtype=np.uint8).reshape(N,8) for k,v in s.items()}
def match(samples,bank,k,weighted=True):
    q,w=encode(samples,k)
    scores=dist(q,bank[k],w if weighted and k=='a' else None)
    return scores.argmin(1),scores,w
def seq(sc):
    r=np.random.default_rng([sc,73])
    a=r.permutation(N);b=a.copy();sub=r.permutation(N)[:16];b[sub]=np.roll(a[sub],1)
    return a,b
def read_pairs(sc,bank,seed):
    # Görsel ve işitsel havuzlar bağımsız. Sadece birlikte gözlenmiş, ayırt edilebilen izler.
    out={}
    r=np.random.default_rng([seed,13])
    for name,perm in zip('AB',seq(sc)):
        ids=r.permutation(N)
        a,da,_=match(raw(sc,ids,'a','clean',r),bank,'a')
        v,dv,_=match(raw(sc,perm[ids],'v','clean',r),bank,'v')
        assert np.all((da==0).sum(1)==1) and np.all((dv==0).sum(1)==1)
        out[name]=list(zip(map(int,a),map(int,v)))
    return out
def streams(i):return 7900000+i
def linkset(i):return {k:Links(seed=9711+2*i+j,n=N) for j,k in enumerate('av')}
def unlinks(s):return {k:Links.restore(v) for k,v in s.items()}
def pack(ln):return {k:l.state() for k,l in ln.items()}
def view(ln):return np.array([ln.predict(j) for j in range(N)],dtype=np.int8)
def learn(ln,a,v):
    ln['a'].observe(a,v);ln['v'].observe(v,a)
def inputs(ac,bank,weighted=True):
    j,d,w=match(ac,bank,'a',weighted)
    q=np.sort(d,axis=1)
    # 12 ölçü. Kayıt numarası, gürültü türü, doğru adres ve zaman kullanılmaz.
    x=np.column_stack((q[:,0],q[:,1],q[:,1]-q[:,0],q[:,2]-q[:,0],
        d.mean(1),d.std(1),w.mean(1),w.std(1),w.min(1),w.max(1),
        np.mean(w<.35,axis=1),(q[:,0]+.01)/(q[:,1]+.01)))
    return j,x
def visual(vc,bank):
    a,d,_=match(vc,bank,'v')
    lo=np.partition(d,1,axis=1)[:,:2]
    return np.where((lo[:,0]<.22)&(lo[:,0]<lo[:,1]),a,-1)
def voltage(p,x):
    # Asıl T90 modeli yalnız 4 gözlenebilir bit alır. Her eylem için işaretler karşılıklı.
    return ((p[:,0]>p[:,2]).astype(int)+2*(x[:,0]<.265)+4*(x[:,2]>.05)+8*(p[:,1]<.15))
def stimuli(idx):
    b=[int(idx>>n&1) for n in range(4)]
    return [(b[0],71),(1-b[0],137)],[[2*j-1 for j in b[1:]],[1-2*j for j in b[1:]]]
def policy(model):
    # Sabit uzmanı 16 giriş için önceden çağır. Çıktıdan sonra durumu at.
    return [int(old.Model(model).choose(*stimuli(k),[.9999,.3141])[0]==0) for k in range(16)]
def update_core(state,p,x,y,seed):
    m=old.Model(state);r=np.random.default_rng(seed);right=0
    for key,lab in zip(voltage(p,x),y):
        j,_,_=m.choose(*stimuli(int(key)),r.random(2).tolist())
        # 0 = doğru hatırlama, 1 = yanlış adres (iki seçime de ödül yok), 2 = yeni
        win=int((j==0 and lab==0) or (j==1 and lab==2))
        m.feedback(win);right+=win
    return m.state(),right
class Brain:
    def __init__(self,s):
        self.s=s
        self.budget=list(s.get("budget",[0,0]))
        self.bank=open_gallery(s['gallery'])
        self.ln=unlinks(s['links'])
        self.gate=Gate.restore(s['gate'])
        self.table=np.array(s['policy'],dtype=bool)
        self.threshold=s['threshold']
        self.refresh()
    def refresh(self):
        self.av=view(self.ln['a']);self.va=view(self.ln['v'])
    def state(self):
        return dict(self.s,links=pack(self.ln),gate=self.gate.state(),budget=self.budget.copy())
    def observe(self,pcm,pix,source='measured'):
        if source!='measured':raise ValueError('Tahmin dış gözlem değildir')
        a,x=inputs(pcm,self.bank);v=visual(pix,self.bank)
        if len(a)!=len(v):raise ValueError('Aynı anda ölçülmüş çift gerekli')
        writes=0
        for aa,vv,xx in zip(a,v,x):
            if vv>=0 and xx[0]<.265 and xx[2]>0:
                learn(self.ln,int(aa),int(vv));writes+=1
        self.refresh()
        return writes
    def decide(self,pcm,look,mode='full',budget=None,detail=False):
        # look yalnız seçilen satırlar için gerçek ikinci ölçüm sağlayan callback.
        # Akışta her 4. sorguda 1 hak. İlk üç sorgu görüntü alamaz.
        j,x=inputs(pcm,self.bank,mode!='uniform')
        n=len(j); proposal=self.av[j].astype(int)
        if mode in ('light','uniform'):
            pred=np.where((x[:,0]<.265)&(x[:,2]>0),proposal,-1)
            return (pred,0) if not detail else (pred,0,dict(top=proposal,used=0,diff=0))
        p,g=self.gate.scores(x)
        base=(p[:,0]>p[:,2])
        uncertain=np.abs(p[:,0]-p[:,2])<.35
        advisor=self.table[voltage(p,x)]
        accept=np.where(uncertain,advisor,base) if mode!='nocore' else base
        ans=np.where(accept,proposal,-1)
        if mode=='all':ids=np.arange(n)
        elif mode=='solo':ids=np.empty(0,dtype=int)
        elif mode in ('full','nocore','periodic'):
            if budget is None:budget=self.budget
            take=[]
            for t,val in enumerate(g):
                budget[0]+=1
                if budget[1]<budget[0]//4 and (mode=='periodic' or val>self.threshold):
                    take.append(t);budget[1]+=1
            ids=np.asarray(take,dtype=int)
        else:raise ValueError('Bilinmeyen yol')
        if len(ids):
            obs=visual(look(ids),self.bank)
            assert len(obs)==len(ids)
            ans[ids]=obs
        if detail:
            used=uncertain.copy()
            used[ids]=False
            if mode=='nocore':used[:]=False
            return ans,len(ids),dict(top=proposal,used=int(used.sum()),diff=int((used&(base!=advisor)).sum()))
        return ans,len(ids)
