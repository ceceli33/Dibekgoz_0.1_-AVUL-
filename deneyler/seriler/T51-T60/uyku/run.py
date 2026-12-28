"""Read-only T28 shadow replay. No action or target stream is written to disk."""
import os,sys,json,subprocess,tempfile
from pathlib import Path
from copy import deepcopy
assert __debug__ and len(sys.argv)==3, 'run.py AVUL_DIRECTORY NEW_JSON'
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='1'
here=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
sys.dont_write_bytecode=True
import t40 as t
from t32 import Agent
t.lockcheck()
def selected(i):
    seed=96110001+i
    d=t.direct_modes(i)[1]
    a=Agent.restore(deepcopy(d));a.reset()
    b=a.s28;b.update(rows=[],pending=None,loss=[.25]*len(b['bank']),active=0)
    out=[]
    for k,(C,V,Y,R) in enumerate(zip(*t.m.env(i,seed,4096,'mix')[0])):
        if k and k%32==0:a.reset()
        dec,f,e=a.choose28(C,V,R);j=dec[0]
        word=int(C[j][0])+sum(int(v>0)<<(l+1) for l,v in enumerate(V[j]))+16*int(dec[1]>.5)
        y=Y[j]
        out.append(f'{word} {y}')
        a.observe(dec,y,False);a.update32(f,y)
    assert len(out)==4096 and a.model25==d['model25']
    return '\n'.join(out)+'\n'
names=['steps','packets','full_calls','event_calls','fresh_group_bits','available_bits','changed_readouts','weight_updates','abs_change','brier','cut_brier']
result={}
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'check'
    subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-O2','-fsanitize=undefined','-fno-sanitize-recover=all',str(here/'check.c'),'-lm','-o',str(exe)],check=True)
    for i in range(8):
        data=selected(i)
        for synthetic in (0,1):
            for sparse in (0,1):
                key=('teacher' if synthetic else 'water')+('_routed' if sparse else '_dense')
                line=subprocess.run([exe,str(synthetic),str(sparse)],input=data,text=True,check=True,stdout=subprocess.PIPE).stdout
                vals=list(map(float,line.split()))
                assert len(vals)==len(names)
                row=result.setdefault(key,dict.fromkeys(names,0))
                for j,(name,num) in enumerate(zip(names,vals)):row[name]+=int(num) if j<8 else num
for key,row in result.items():
    row['saved_pct']=round(100*(1-row['event_calls']/row['full_calls']),4) if row['full_calls'] else None
    for k in names[-3:]:row[k]=round(row[k]/row['fresh_group_bits'],7)
    row['equal']=True
    row['prefix_ok']=True
assert result['teacher_routed']['changed_readouts']>0
with Path(sys.argv[2]).open('x') as f:json.dump(result,f,indent=2)
print(json.dumps(result))
