"""Reproduce the CPU experiment series in an empty, separate directory.

No private checkpoints, accounts, API keys, or Drive access are required.
The only external asset is the already-public Dibekgoz kernel, pinned by SHA256.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path,
                        help="New directory for all generated files")
    parser.add_argument("--core", type=Path,
                        help="Optional already-downloaded public son.npz")
    parser.add_argument("--full-check", action="store_true",
                        help="Repeat every available persisted-state check")
    parser.add_argument("--through", type=int, choices=(20, 40), default=20,
                        help="Last stage (default 20 for the original first series)")
    parser.add_argument("--audit", action="store_true",
                        help="Include separate T21–T40 control runs (requires --through 40)")
    args = parser.parse_args()
    if args.audit and args.through != 40:
        parser.error("--audit requires --through 40")
    if not __debug__:
        parser.error("Do not disable assertions with -O.")
    out = args.out.resolve()
    if out.exists():
        parser.error("Output directory must not exist.")
    out.mkdir(parents=True)
    for path in ROOT.glob("*.py"):
        shutil.copyfile(path, out/path.name)
    (out / ".gitignore").write_text("*\n", encoding="utf-8")
    shutil.copyfile(ROOT / "olcumler.json", out / "olcumler.json")
    for stage in range(1, args.through + 1):
        name = f"T{stage:02d}"
        (out/name).mkdir()
        for path in (ROOT/name).iterdir():
            if path.name.endswith("PLAN.md") or path.suffix == ".py":
                shutil.copyfile(path, out/name/path.name)
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONDONTWRITEBYTECODE="1")
    env.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")

    def run(*cmd):
        print(">>", *cmd, flush=True)
        subprocess.run([sys.executable, "-B", *cmd], check=True, cwd=out, env=env)
    source = ["--source", str(args.core.resolve())] if args.core else []
    run("fetch_core.py", "son.npz", *source)
    run("test_core.py")
    run("test_plastic.py")
    run("nursery.py", "T00")
    run("t01.py", "T01")
    run("t02.py", "T02")
    run("check01.py", *(["--full"] if args.full_check else []))
    run("check02.py", *(["--full"] if args.full_check else []))
    for stage in range(3,21):
        name = f"t{stage:02d}.py"
        run(name)
        run(name, "--check", *(["--full"] if args.full_check else []))
    run("final20.py")
    run("T20/audit.py")
    run("T20/structure.py")
    run("dogrula.py", "--through", "20")
    if args.through == 40:
        for stage in range(21, 41):
            run(f"t{stage}.py")
            if stage <= 24:
                run(f"t{stage}.py", "--check", *(["--full"] if args.full_check else []))
        run("dogrula.py")
        run("T40/RESEARCH_OLD.py")
        if args.audit:
            for stage in range(21, 41):
                folder = f"T{stage}"
                if stage <= 25:
                    run(f"{folder}/audit.py")
                elif stage <= 29:
                    run(f"{folder}/red{stage}.py")
                else:
                    engine = min(stage, 39)  # T40 tests the locked T39 engine.
                    digest = hashlib.sha256((out / f"t{engine}.py").read_bytes()).hexdigest()
                    if stage <= 34:
                        run(f"{folder}/red{stage}_independent.py", digest)
                    else:
                        run(f"{folder}/AUDIT_run.py", digest)
                        run(f"{folder}/AUDIT_summary.py")
            run("T40/AUDIT_matched.py")
            run("T40/AUDIT_tables.py")
            run("dogrula.py")
    print("Completed. Generated states/results remain local in", out)
if __name__ == "__main__":
    main()
