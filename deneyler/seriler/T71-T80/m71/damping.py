"""Unit checks for exogenous damping versus closed-loop switching. No AVUL results here."""
from fractions import Fraction
from math import exp
from json import dumps
def check():
    a=Fraction(1,4)
    def step(x,u):return (1-a)*x+a*u
    lo=(1-a)/(2-a); hi=1/(2-a)
    assert lo<Fraction(1,2)<hi
    assert step(lo,1)==hi and step(hi,0)==lo
    exo=[Fraction(0),Fraction(1)]
    for n in range(64):
        assert abs(exo[0]-exo[1])==(1-a)**n
        exo=[step(x,Fraction(1,2)) for x in exo]
    # User-provided scalar envelope, independent of the agent.
    def env(t,w=0.6):return (1+w*t)*exp(-w*t)
    seq=[env(t) for t in range(13)]
    assert all(0<b<c for c,b in zip(seq,seq[1:]))
    return dict(demo_only=True,exogenous_decay=float(1-a),period_two=[str(lo),str(hi)],damping=seq)
if __name__=='__main__':print(dumps(check(),indent=2))
