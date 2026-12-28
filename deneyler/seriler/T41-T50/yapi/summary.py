import csv, statistics as st
from math import sqrt
rr=list(csv.DictReader(open('results.csv')))
assert len(rr)==5120
for label,seeds in [('A',range(731001,731065)),('B',range(743001,743065)),('AB',list(range(731001,731065))+list(range(743001,743065)))]:
 rows=[r for r in rr if int(r['seed']) in seeds]
 print(label,len(seeds))
 print('arm total A_return_first128 child child_return unrelated3 A_off A_recall child_64muted child_recall checks cpu_seconds')
 totals={}
 for arm in ('net','no_parent','no_wake','collapsed','math_all'):
  a=[r for r in rows if r['arm']==arm]
  def vals(k,j):
   return [int(r[k]) for r in a if int(r['phase'])==j]
  totals[arm]=[100*sum(int(r['hits']) for r in a if int(r['seed'])==s)/4096 for s in seeds]
  print(arm,'%.3f'%st.mean(totals[arm]),'%.3f'%(st.mean(vals('first128',2))*100/128),*['%.3f'%(st.mean(vals('hits',j))*100/512) for j in [3,5,6]],sum(vals('off',1)),sum(vals('restored',2)),vals('mutes',3).count(64),sum(vals('restored',5)),sum(int(r['checks']) for r in a),'%.6f'%sum(float(r['cpu_s']) for r in a))
 for arm in ['collapsed','math_all']:
  gap=[v-z for v,z in zip(totals['net'],totals[arm])]
  d=st.mean(gap);half=1.96*st.stdev(gap)/sqrt(len(seeds))
  print('net minus',arm,'%.3f [%.3f, %.3f]'%(d,d-half,d+half))
 print('distinct child masks',len({r['target'] for r in rows if r['arm']=='net' and int(r['phase'])==3 and int(r['mutes'])==64}))
