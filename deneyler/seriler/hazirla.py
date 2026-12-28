"""T41–T80 için yerel, ayrı çalışma kopyaları oluşturur. Kaynaklara yazmaz."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FIRST = "AVUL_QHM_10_Asama"
BLOCKS = {41: "T41-T50", 51: "T51-T60", 61: "T61-T70", 71: "T71-T80"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_input(src, dst):
    check(src.is_file() and not src.is_symlink(), f"Eksik veya bağlantılı girdi {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open("rb") as source, dst.open("xb") as target:
        shutil.copyfileobj(source, target)
    check(digest(src) == digest(dst), f"Kopyalama hatası {src.name}")


def verify_snapshot(first):
    # Public S01 omits hashes of private training states. S02–S10 link to the public S01.
    previous = None
    for k in range(1, 11):
        path = first / "results" / f"S{k:02}.json"
        record = json.loads(path.read_bytes())
        check(record["stage"] == k and record["t28_unchanged"] and record["previous"] == previous,
              f"Kaynak kayıt sırası bozuk {path.name}")
        previous = digest(path)
        if k == 1:
            for rel, h in record["data"]["inputs"].items():
                if rel.startswith(("avul/", "QHM110/")):
                    p = first / rel
                    check(p.resolve().is_relative_to(first) and digest(p) == h,
                          f"Kaynak özeti farklı {rel}")
    subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=first, check=True)
    subprocess.run(["sha256sum", "--quiet", "-c", "lock110"], cwd=first / "QHM110", check=True)


def prepare(input_dir, out):
    check(not out.exists(), "Çalışma klasörü önceden var. Yeni ad seçin.")
    check(not out.is_relative_to(ROOT) and not out.is_relative_to(input_dir),
          "Çalışma klasörü girdilerin dışında olmalı.")
    check((input_dir / "t40.py").is_file(), "5A için --through 40 çıktısını seçin.")
    out.mkdir(parents=True)
    (out / ".gitignore").write_text("*\n", encoding="utf-8")
    work = {k: out / name for k, name in BLOCKS.items()}
    for k, path in work.items():
        shutil.copytree(ROOT / BLOCKS[k], path, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=path, check=True)
    first = work[41]
    avul = first / "avul"
    # Copy only tracked public Python sources. Only the rollout data is local.
    source = ROOT.parent / "5A"
    for k in range(1, 41):
        name = f"t{k:02}.py"
        check(digest(input_dir / name) == digest(source / name), f"5A sürümü farklı {name}")
    for p in source.glob("*.py"):
        copy_input(p, avul / p.name)
    for i in range(8701, 8709):
        name = f"accepted{i}.json.gz"
        base = digest(input_dir / "T28" / name)
        for stage in range(20, 41):
            rel = Path(f"T{stage}") / name
            copy_input(input_dir / rel, avul / rel)
            if stage >= 28:
                check(digest(avul / rel) == base, f"T28 koruması doğrulanamadı T{stage}")
        rel = Path("T40") / f"row{i}.json"
        copy_input(input_dir / rel, avul / rel)
    verify_snapshot(first)
    origins = json.loads((first / "KAYNAK.json").read_bytes())
    old_ref = json.loads((work[51] / "sonuclar/T51.json").read_bytes())["data"]["previous_s10"]
    check(digest(first / "results/S10.json") == origins["public_s10"] and
          old_ref == origins["original_s10"], "S10 kaynak eşlemesi tutarsız")
    for k in (51, 61):
        shutil.copytree(first, work[k] / FIRST)
        verify_snapshot(work[k] / FIRST)
    check(digest(work[51] / "sonuclar/T60.json") == digest(work[61] / "T60.json"),
          "T60 başvuru kayıtları farklı")
    return work


def run(work, selection, jobs):
    # Later blocks intentionally read the archived inputs, not a fresh timing-dependent digest.
    commands = {
        41: (["main.py", "yeni"], ["say.py", "yeni"]),
        51: (["zincir.py", "yeni", str(jobs)], ["karar.py", "yeni"]),
        61: (["zincir70.py", "yeni", str(jobs)], ["karar70.py", "yeni"]),
        71: (["chain80.py", "yeni", str(jobs)], ["plan80.py", "yeni"]),
    }
    env = dict(os.environ, T70=str(work[61]), PYTHONUNBUFFERED="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    for k, pair in commands.items():
        if selection in ("tumu", str(k)):
            for args in pair:
                print(BLOCKS[k], *args, flush=True)
                subprocess.run([sys.executable, "-B", *args], cwd=work[k], env=env, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("girdi", type=Path, help="5A reproduce.py --through 40 çıktısı")
    parser.add_argument("hedef", type=Path, help="Yeni yerel çalışma klasörü")
    parser.add_argument("--calistir", choices=["41", "51", "61", "71", "tumu"],
                        help="Bu numarayla başlayan on deneyi veya tüm blokları çalıştır")
    parser.add_argument("--isci", type=int, choices=range(1, 9), default=4,
                        help="T51 ve sonrasında eşzamanlı CPU işçisi sayısı")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Python denetimlerini kapatmayın.")
    os.umask(0o077)
    runs = prepare(args.girdi.resolve(), args.hedef.resolve())
    print("Dört yerel kopya hazır. Öğrenci kayıtları içeren klasörü paylaşmayın.", flush=True)
    if args.calistir:
        run(runs, args.calistir, args.isci)
