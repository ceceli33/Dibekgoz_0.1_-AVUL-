"""Voluntary parity check, after the main experiment, never an input to decide()."""
from kontrol import *
import avul
def reduced(x):
    s=np.tanh(.5*x)*.5+.5
    return x*s,None
def check():
    original=avul.act
    x=inference.batch(data('yeni.jsonl')[::36],'obs')
    nets=[model(n,s) for n in ['g4','m14'] for s in seeds]
    prior=[net.forward(p,x)[0] for net,p in nets]
    try:
        avul.act=reduced
        errors=[float(abs(net.forward(p,x)[0]-ref).max()) for (net,p),ref in zip(nets,prior)]
        assert max(errors)==0
        return dict(error=errors,queries=len(x),timing=bench(group=['m16','g4','m14']))
    finally:avul.act=original
