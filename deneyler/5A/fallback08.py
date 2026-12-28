from t08 import *
def select(a,c,r):
 if c==[None,None] or c==(None,None):return a.choose(c,r)
 return a.decision(c,r)[0]
if __name__=='__main__':
 for i,k in enumerate(SEEDS):
  a=Agent.restore(read_state(P/f'accepted{k}.json.gz'));a.reset()
  b=x.Ring.restore(read_state(BASE/'T03'/f'accepted{k}.json.gz'));b.reset()
  for im,bits,v in zip(*tape(8089990+i,256,'slow')):
   d=select(a,[None,None],v);e=b.choose([None,None],v)
   assert d==e
   assert a.observe(d,bits[d[0]],False)==b.observe(e,bits[e[0]],False)
 print('2048 OK')
