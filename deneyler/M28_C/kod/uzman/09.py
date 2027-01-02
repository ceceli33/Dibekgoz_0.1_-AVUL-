"""M28-C · Dünya başına bir eşli farkın %95 güven aralığı."""
import numpy as np

def paired(x):
    """Dünyaları iadeli örnekle. Sırasıyla ortalama, alt ve üst sınır."""
    x=np.asarray(x)
    if x.ndim!=1 or x.size==0 or x.dtype.kind not in 'iuf':
        raise ValueError('Bir boyutlu, boş olmayan gerçek sayı dizisi gerekli.')
    x=x.astype(np.float64,copy=False)
    if not np.isfinite(x).all():
        raise ValueError('Her dünya için sonlu bir fark gerekli.')
    rng=np.random.default_rng(280103)
    means=np.empty(10_000)
    chunk=max(1,32768//x.size)
    for i in range(0,means.size,chunk):
        n=min(chunk,means.size-i)
        ids=rng.integers(0,x.size,(n,x.size))
        means[i:i+n]=x[ids].mean(axis=1)
    lo,hi=np.quantile(means,[.025,.975])
    return [float(x.mean()),float(lo),float(hi)]

if __name__=='__main__':
    assert paired([1.5])==[1.5]*3
    assert paired(np.full(512,-.125))==[-.125]*3
    a=np.arange(17,dtype=np.float64)**2-30
    result=paired(a)
    direct=np.random.default_rng(280103).choice(a,size=(10_000,len(a))).mean(axis=1)
    assert result==[a.mean(),*np.percentile(direct,[2.5,97.5])]==paired(a)
    assert all(type(y) is float for y in result)
    for invalid in ([],1.,[[3]],['3'],[True],[1j],[np.nan],[np.inf],[-np.inf]):
        try:paired(invalid)
        except ValueError:continue
        raise AssertionError(invalid)
    print('Eşli örnekleme doğrulandı.',result)
