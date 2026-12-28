"""Reproduce the CPU experiment series in an empty, separate directory.

No private checkpoints, accounts, API keys, or Drive access are required.
The only external asset is the already-public Dibekgoz kernel, pinned by SHA256.
"""
import argparse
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
    args = parser.parse_args()
    if not __debug__:
        parser.error("Do not disable assertions with -O.")
    out = args.out.resolve()
    if out.exists():
        parser.error("Output directory must not exist.")
    out.mkdir(parents=True)
    for path in ROOT.glob("*.py"):
        shutil.copyfile(path, out/path.name)
    for stage in range(1,21):
        name = f"T{stage:02d}"
        (out/name).mkdir()
        for path in (ROOT/name).iterdir():
            if path.name == "PLAN.md" or path.suffix == ".py":
                shutil.copyfile(path, out/name/path.name)
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONDONTWRITEBYTECODE="1")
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
    print("Completed. Generated states/results remain local in", out)
if __name__ == "__main__":
    main()
