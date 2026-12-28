"""Independent probe of the isolated update. All forcings shared between initial states.
Usage: python3 -B loop_audit.py /path/to/loop80.py >loop_audit.json
"""
import os,sys,random,json,itertools,math,hashlib
from pathlib import Path
assert __debug__
for t in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[t]='1'
file=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(file.parent))
import loop80 as src
assert Path(src.__file__).resolve()==file
d=len(src.W)
assert d==6
rate=[float(a) for a in src.RATE]
rowl1=[sum(abs(w) for w in r) for r in src.W]
assert all(0<a<=1 for a in rate)
assert max(rowl1)<1
q=max(1-a+a*n for a,n in zip(rate,rowl1))
def advance(x,u):
    y=list(src.step(x[:],u[:],linked=True))
    assert len(y)==d and all(0<=v<=1 for v in y)
    return y
def dist(x,y): return max(abs(a-b) for a,b in zip(x,y))
def relax(x,u,n):
    for _ in range(n):x=advance(x,u)
    return x
def main():
    rng=random.Random(11803054)
    def rnd():return [rng.random() for _ in range(d)]
    zero=[0.]*d;one=[1.]*d;mid=[.5]*d
    peak=0;touches=0
    for k in range(4096):
        x=rnd();z=rnd();u=rnd()
        y=advance(x,u);v=advance(z,u)
        assert dist(y,v)<=q*dist(x,z)+1e-13
        peak=max(peak,dist(y,v)/dist(x,z))
        touches+=sum(abs(yi-xi*(1-a))<1e-13 or abs(yi-xi*(1-a)-a)<1e-13 for xi,yi,a in zip(x,y,rate))
    settled=math.ceil(math.log(1e-10)/math.log(q))
    base=mid
    fixed=relax(zero,base,settled)
    assert dist(fixed,advance(fixed,base))<1.05e-10
    step_count=math.ceil(math.log(.01)/math.log(q))
    approach=0.;worst=0;cross=0;maxdeparture=0;cases=0;maxovershoot=0;cross_cases=0;example=None
    for u in itertools.product((0.,1.),repeat=d):
        u=list(u)
        a=relax(zero,u,step_count);b=relax(one,u,step_count)
        approach=max(approach,dist(a,b))
        assert dist(a,b)<.01000001
        for n in (1,12,64):
            x=relax(fixed,u,n);cases+=1
            start=dist(x,fixed);maxdeparture=max(maxdeparture,start)
            t=0;direction=[s-r for s,r in zip(x,fixed)];over=False
            while dist(x,fixed)>.01:
                y=advance(x,base)
                assert dist(y,fixed)<=q*dist(x,fixed)+1.05e-10
                cross+=sum((yi-fi)*di < -1e-10 and (xi-fi)*di>=0 for xi,yi,fi,di in zip(x,y,fixed,direction))
                for i,(yi,fi,di) in enumerate(zip(y,fixed,direction)):
                    if abs(di)>1e-5 and (yi-fi)*di<0 and abs(yi-fi)>1e-5:
                        over=True
                        if abs(yi-fi)>maxovershoot:
                            maxovershoot=abs(yi-fi)
                            example=[u,n,i,di,t+1,yi]
                x=y;t+=1;assert t<=step_count+1
            cross_cases+=int(over)
            worst=max(worst,t)
    print(json.dumps(dict(scope='isolated linked step under fixed shared forcing, no policy or neural feedback',source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),row_l1=rowl1,rate=rate,q=q,max_random_ratio=peak,n_random=4096,clamped_targets=touches,n_targets=4096*d,base=base,equilibrium=fixed,step_count_for_absolute_001=step_count,max_difference_after_bound=approach,corner_inputs=2**d,impulse_lengths=[1,12,64],cases=cases,max_departure=maxdeparture,max_recovery_steps_to_absolute_001=worst,component_crossings=cross,cases_with_crossings=cross_cases,max_abs_overshoot=maxovershoot,example_input_n_index_initialerror_time_value=example),indent=1))
if __name__=='__main__':main()
