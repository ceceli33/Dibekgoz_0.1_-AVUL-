"""AVUL M11/J12. Create a new local run. The CLI never needs a network connection."""
import os
for key in ("OPENBLAS", "MKL", "OMP", "NUMEXPR", "BLIS"):
    os.environ[key + "_NUM_THREADS"] = "1"
import argparse
import concurrent.futures as futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from sayim import report, MODELS, SEEDS

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "kod"
MODULE = {"M11":"avul", "TR":"transform", "J1":"hybrid", "T12":"avul", "J12":"hybrid"}
PYTHON = [sys.executable, "-B"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    if not __debug__:
        raise ValueError("Python -O kullanmayın.")
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if sha(ROOT / name) != expected:
            raise ValueError(name + " değişmiş.")


def stage(run, quick):
    teacher = run / "veri"
    teacher.mkdir()
    shutil.copyfile(ROOT / "veri.py", teacher / "veri.py")
    subprocess.run(PYTHON + ["veri.py"], cwd=teacher, check=True)
    for m in MODELS:
        folder = run / m
        folder.mkdir()
        files = ["predict.py", "fit.py", "gradcheck.py"]
        if m.startswith("J"):
            files += ["avul.py","reader.py","reason.py","hybrid.py","network.py"]
        else:
            files.append(MODULE[m] + ".py")
        for f in files:
            b = (CODE / f).read_bytes()
            # Only one structural change for each long model. All weights remain shared.
            if m == "J12" and f == "reason.py":
                assert b.count(b"in range(3):") == 1
                b = b.replace(b"in range(3):", b"in range(12):")
            if m == "T12" and f == "avul.py":
                assert b.count(b"ROUNDS=3") == 1
                b = b.replace(b"ROUNDS=3", b"ROUNDS=12")
            if f == "fit.py" and quick:
                assert b.count(b"range(1,N+1)") == 1
                b = b.replace(b"range(1,N+1)", b"range(1,201)")
            (folder / f).write_bytes(b)
        shutil.copyfile(teacher / "trainpool.npz", folder / "trainpool.npz")
        subprocess.run(PYTHON + ["gradcheck.py", MODULE[m]], cwd=folder, check=True)


def jobdir(run, m, seed):
    return run / m / "runs" / (MODULE[m] + "_" + str(seed))


def train(run, m, seed):
    print("Eğitim", m, seed, flush=True)
    subprocess.run(PYTHON + ["fit.py", MODULE[m], str(seed)], cwd=run/m, check=True)


def runtime(run, m, seed):
    path = run/m
    if m.startswith("J"):
        names = ("network","hybrid","reader","reason","avul","predict")
        files = {k+".py":path/(k+".py") for k in names}
    else:
        files = {"network.py":path/(MODULE[m]+".py"), "predict.py":path/"predict.py"}
    files["weights.npz"] = jobdir(run,m,seed)/"final.npz"
    return files


def freeze(run, seeds, quick):
    # Hashes describe inputs and targets, not trained weights. A new run may differ numerically.
    expected = json.loads((ROOT/"akis.json").read_text())
    records = {}
    for seed in seeds:
        for m in MODELS:
            folder = jobdir(run,m,seed)
            rows = list(map(json.loads,(folder/"steps.jsonl").read_text().splitlines()))
            n = 1 if quick else 80
            assert [r["step"] for r in rows] == list(range(200,200*n+1,200))
            assert [r["sha256"] for r in rows] == expected[str(seed)][:n], (m,seed)
            files = runtime(run,m,seed)
            size = sum(p.stat().st_size for p in files.values())
            if size > 1000000:
                raise ValueError("Çalışma dosyaları 1 MB üzerinde")
            early = [r for r in rows if r["cpu_s"] <= 30]
            check = folder/"at30.npz"
            if early:
                files["at30.npz"] = check
            else:
                assert not check.exists()
            for path in files.values():
                if path.suffix == ".npz":
                    with np.load(path,allow_pickle=False) as p:
                        assert sum(x.size for x in p.values()) == (17371 if m.startswith("J") else 17377)
                        assert all(x.dtype == np.float32 and np.isfinite(x).all() for x in p.values())
            records[f"{m}_{seed}"] = {
                "bytes": size, "seconds": rows[-1]["cpu_s"], "steps": rows[-1]["step"],
                "at30": early[-1]["step"] if early else None,
                "sha256": {k:sha(v) for k,v in files.items()}
            }
    (run/"donmus.json").write_text(json.dumps(records,indent=2))
    return records


def evaluate(run, m, seed, wire, record):
    # A separate process gets just the model, an optional timed checkpoint and the numeric inputs.
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        files = runtime(run,m,seed)
        if record["at30"]:
            files["at30.npz"] = jobdir(run,m,seed)/"at30.npz"
        for name, f in files.items():
            shutil.copyfile(f,d/name)
            assert sha(d/name) == record["sha256"][name]
        shutil.copyfile(ROOT/"ogrenci.py",d/"ogrenci.py")
        env = {k:v for k,v in os.environ.items() if k.endswith("_NUM_THREADS") or k in ("LANG","PATH")}
        proc = subprocess.run(PYTHON+["ogrenci.py"], cwd=d, env=env,
                              input=wire, stdout=subprocess.PIPE, check=True)
        rows = list(map(json.loads,proc.stdout.splitlines()))
        assert len(rows) == 440
        np.savez_compressed(run/"tahmin"/f"{m}_{seed}.npz",
                            **{k:np.array([x[k] for x in rows]) for k in rows[0]})
    print("Ölçüm", m, seed, flush=True)


def measure(run, seeds, records, workers):
    cases = list(map(json.loads,(run/"veri"/"exam.jsonl").read_text().splitlines()))
    assert len(cases)==440 and all(len(x["obs"])==8 and len(x["q"])==64 for x in cases)
    wire = "".join(json.dumps([c["obs"],c["q"]],separators=(",",":"))+"\n" for c in cases).encode()
    (run/"tahmin").mkdir()
    with futures.ThreadPoolExecutor(workers) as pool:
        jobs = [pool.submit(evaluate,run,m,s,wire,records[f"{m}_{s}"]) for s in seeds for m in MODELS]
        for job in jobs:
            job.result()
    report(run, cases, seeds)


def main():
    opt = argparse.ArgumentParser()
    opt.add_argument("--kisa", action="store_true",help="Sadece altyapı kontrolü, her ağ için 200 adım.")
    opt.add_argument("--is",type=int,default=3,dest="workers",choices=range(1,16))
    opt.add_argument("--cikti",type=Path,default=Path("yerel"))
    args = opt.parse_args()
    validate()
    seeds = SEEDS[:1] if args.kisa else SEEDS
    run = args.cikti.resolve()
    run.mkdir(parents=True,exist_ok=False)
    stage(run, args.kisa)
    with futures.ThreadPoolExecutor(args.workers) as pool:
        jobs = [pool.submit(train,run,m,s) for m in ("J12","T12","J1","M11","TR") for s in seeds]
        for job in jobs:
            job.result()
    records = freeze(run,seeds,args.kisa)
    measure(run,seeds,records,args.workers)
    if args.kisa:
        print("KISA KONTROL. Bu çıktı ana deney puanı değildir.")

if __name__ == "__main__":
    main()
