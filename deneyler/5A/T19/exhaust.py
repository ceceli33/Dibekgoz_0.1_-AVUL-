import sys
sys.path.insert(0,'.')
from t19 import *
for i in range(8):
 a=Agent.restore(read_state(P/f'candidate{i+8701}.json.gz'));b=base(i,18,pre16.Agent)
 assert a.cells[:a.orig]==b.cells
 n=0
 for v in range(65536):
  j,u=b.lookup((1,v+65536))
  if j is not None:
   assert a.lookup((1,v+65536))==(j,u);n+=1
 assert merge(a.back17[0])==(a.back17[1],a.merge17)
 print(i,n,a.merge17,len(a.cells)-a.orig)
