import json,sys,hashlib
from pathlib import Path
from statistics import mean,median
def load(root,j):
 return json.loads((root/f'S{j:02}.json').read_text())['data']
def stats(root):
 size=0
 for k in range(3,11):
  if k==5 or not (root/f'S{k:02}.json').exists():continue
  r=load(root,k)
  for g,task in dict.fromkeys((z.get('group','dev'),z['task']) for z in r):
   group=[z for z in r if z.get('group','dev')==g and z['task']==task]
   assert len(group)==8
   size+=sum(z['n']*len(z['v']) for z in group)
   print('S%02d %s %s'%(k,g,task))
   for a in group[0]['v']:
    m=[z['v'][a] for z in group]
    field=['water','active'] if k<5 else ['water','first32','first64','first128','late']
    print(' ',a,*(str(e)+'='+str(round(100*mean(z[e] for z in m),3)) for e in field if e in m[0]),
     *[e+'='+str(sum(z[e] for z in m)) for e in ('born','asleep','full','matched','updates','premature','after') if e in m[0]],
     *[e+'='+str(median([z[e] for z in m if z[e]!=None] or [None])) for e in ('latency','direct_delay') if e in m[0]])
   if task=='mix' and k>=6:
    for a in ('base','fixed'):
     d=[100*(z['v']['fusion']['water']-z['v'][a]['water']) for z in group]
     print(' vs',a,round(mean(d),4),sum(x>0 for x in d))
 print('Ana karşılaştırmalardaki karar sayısı',size)
def verify(root):
 prev=None
 for i in range(1,11):
  p=root/f'S{i:02}.json';d=json.loads(p.read_bytes());assert d['stage']==i and d['previous']==prev and d['t28_unchanged']
  prev=hashlib.sha256(p.read_bytes()).hexdigest()
 print('Zincir sonu',prev)
if __name__=='__main__':
 root=Path(sys.argv[1] if len(sys.argv)>1 else 'results')
 if (root/'S10.json').exists():verify(root)
 stats(root)
