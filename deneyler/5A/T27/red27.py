import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t27 as a,t26 as m
import numpy as np
import math,json
from concurrent.futures import ProcessPoolExecutor

def data(i,seed,kind):
 ag=a.init(i,'parent'); g=ag.model25; (c,v,y,r),_,_=a.env(i,seed,2048,'null' if kind in ('null','biased') else 'stable');v=np.asarray(v)
 if kind=='new':v=np.roll(v,1,axis=-1)
 if kind=='biased':y=(np.random.default_rng(seed+8371).random((2048,2))<.8).astype(int).tolist()
 out=[]
 for k,(C,V,Y,R) in enumerate(zip(c,v.tolist(),y,r)):
  if k and k%32==0:ag.reset()
  d,f,e=ag.choose27(C,V,R);j=d[0];ag.observe(d,Y[j],False);out.append(f+[Y[j]])
 return g,np.asarray(out)

def tests(g,A):
 X,Y=A[:,:6],A[:,6];old=g['ids'][0];p=m.pred(g,X);res=[]
 for k,s in enumerate(range(64,len(X)-63,64),1):
  train=slice(s-64,s);test=slice(s,s+64);e=Y[train]-p[train];f=max([j for j in range(6) if j!=old],key=lambda j:abs(float(np.mean(e*X[train,m.pairs[j][0]]*X[train,m.pairs[j][1]]))))
  if abs(float(np.mean(e*X[train,m.pairs[f][0]]*X[train,m.pairs[f][1]])))<=.08:continue
  q0=m.pred(m.fit(X[train],Y[train],[]),X[test]);prior=p[test];yy=Y[test];row=dict(step=s+64,id=f)
  for name,model in [('fit',m.fit(X[train],Y[train],[f])),('transfer',dict(kind='bilinear',b=g['b'],ids=[f]))]:
   q=m.pred(model,X[test]);delta=np.column_stack(((prior-yy)**2-(q-yy)**2,(q0-yy)**2-(q-yy)**2));gate=bool(delta.mean(0).min()>.012 and delta.reshape(2,32,2).mean(1).min()>0)
   loge=float(np.log(np.clip(np.where(yy,2*q,2*(1-q)),1e-12,None)).sum());row[name]=[gate,gate and loge>=math.log(20*k*(k+1)),loge,float(delta.mean(0).min())]
  res.append(row)
 return res

def one(i):
 out={}
 for j,k in enumerate(('null','biased','new')):
  g,A=data(i,92330001+i+100*j,k);out[k]=tests(g,A)
 old=g['ids'][0];pair=m.pairs[old];new=tuple(sorted(3+(p-3+1)%3 for p in pair));out['true_id']=m.pairs.index(new)
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(4) as p:r=list(p.map(one,range(8)))
 (a.P/'red_result.json').write_text(a.dumps(r));
 for k in ('null','biased','new'):
  for name in ('fit','transfer'):
   for e in (0,1):
    z=[[q['step'] for q in v[k] if q[name][e] and (k!='new' or q['id']==v['true_id'])] for v in r];print(k,name,'guard' if e else 'Brier',sum(bool(q) for q in z),sum(map(len,z)),[q[0] if q else None for q in z])
