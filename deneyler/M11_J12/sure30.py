"""Ek deney. Beş eşzamanlı eğitim, tohumlar sırayla. 200 adımlık son kesit."""
import argparse
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tekrar import ROOT, PYTHON, MODELS, SEEDS, stage, validate, sha, jobdir, runtime, evaluate
from sayim import save, GROUPS
import numpy as np


def short(run,m,seed):
    from tekrar import MODULE
    subprocess.run(PYTHON+["kisa.py",MODULE[m],str(seed)],cwd=run/m,check=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cikti",type=Path,default=Path("sure30"))
    run=parser.parse_args().cikti.resolve()
    validate()
    run.mkdir(parents=True,exist_ok=False)
    stage(run,False)
    for m in MODELS:
        code=(run/m/"fit.py").read_text()
        line="                if t%2000==0:"
        assert code.count(line)==1
        (run/m/"kisa.py").write_text(code.replace(line,"                if cpu>30: return\n"+line))
    expected=json.loads((ROOT/"akis.json").read_text())
    meta={}
    with ThreadPoolExecutor(5) as pool:
        for seed in SEEDS:
            jobs=[pool.submit(short,run,m,seed) for m in MODELS]
            for job in jobs:job.result()
            for m in MODELS:
                path=jobdir(run,m,seed)
                logs=list(map(json.loads,(path/"steps.jsonl").read_text().splitlines()))
                if len(logs)<2 or logs[-1]["cpu_s"]<=30:
                    raise RuntimeError("Bu makinede 30 saniye kesiti için yeterli aralık yok.")
                assert logs[-2]["cpu_s"]<=30
                assert [x["sha256"] for x in logs]==expected[str(seed)][:len(logs)]
                shutil.copyfile(path/"at30.npz",path/"final.npz")
                files=runtime(run,m,seed)
                meta[m,seed]=dict(at30=None,step=logs[-2]["step"],cpu_s=logs[-2]["cpu_s"],
                                  sha256={k:sha(f) for k,f in files.items()})
    cases=list(map(json.loads,(run/"veri"/"exam.jsonl").read_text().splitlines()))
    g=np.array([c["g"] for c in cases])
    target=np.array([c["gold"] for c in cases])
    wire="".join(json.dumps([c["obs"],c["q"]],separators=(",",":"))+"\n" for c in cases).encode()
    (run/"tahmin").mkdir()
    # Only clean predictions are scored in this supplementary run.
    with ThreadPoolExecutor(5) as pool:
        jobs=[pool.submit(evaluate,run,m,s,wire,meta[m,s]) for s in SEEDS for m in MODELS]
        for job in jobs:job.result()
    result=[]
    for m in MODELS:
        for zone in ("core","domain","novel","stress","all"):
            mask=np.isin(g,list(GROUPS[zone]))
            for seed in SEEDS:
                r=meta[m,seed]
                with np.load(run/"tahmin"/f"{m}_{seed}.npz",allow_pickle=False) as data:
                    h=np.rint(data["final"][mask])==target[mask]
                result.append(dict(model=m,zone=zone,seed=seed,step=r["step"],cpu_s=r["cpu_s"],
                                   correct=int(h.sum()),n=h.size,accuracy=100*float(h.mean()),
                                   exact=int(h.all(-1).sum()),tasks=len(h)))
    save(run/"kisa_sure.csv",result)
    print(run/"kisa_sure.csv")

if __name__=="__main__":
    main()
