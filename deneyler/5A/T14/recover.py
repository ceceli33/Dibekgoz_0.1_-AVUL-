import sys
sys.path.insert(0,'.')
from t14 import *
for i in range(8):
 b=read_state(P/f'bank{8701+i}.json.gz')
 a=Agent.restore(b['grow']);u=Agent.restore(b['unpruned'])
 z=iter(a.cells);a.cells=[next(z) if j in a.keep14 else v for j,v in enumerate(u.cells)]
 a.params=u.params;a.arm13=u.arm13
 assert a.state()==u.state()
 data=scene(i,14190001+i,8)
 assert np.array_equal(roll(a,data),roll(u,data))
 print(i,len(a.keep14),len(a.cells))
