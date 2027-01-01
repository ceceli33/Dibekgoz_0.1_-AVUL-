"""CPU üzerinde bağımsız tekrar. Sabit arşiv yerine yeni bir dizine yazar."""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sayim import ROOT, RECORD, F, SEEDS, digest, group, require, verify_files

CODE = ROOT / 'kod'
sys.path.insert(0, str(CODE))
import numpy as np
import common
import fit
import inference
import kontrol


def prepare():
    import bankcheck, independent, oldcheck, uret
    print('Eğitim ve sınav verisi hazırlanıyor…', flush=True)
    uret.main()
    for file, sha in RECORD['data_sha256'].items():
        require(digest(Path(file)) == sha, file)
    with np.load('audit_bank.npz', allow_pickle=False) as z:
        family = independent.verify(z['Z'], z['G'])
    bank = bankcheck.verify16()
    overlap = oldcheck.check()
    common.dump(dict(family=family, bank=bank, overlap=overlap), 'veri_kontrol.json')
    print(f"{bank['train']} eğitim işlevi, {bank['rules']} sınav işlevi, "
          f"{bank['checked_gold']} yanıt. En küçük ayrım {bank['min_gap']}.", flush=True)


def train_one(job):
    name, seed = job
    subprocess.run([sys.executable, '-B', str(CODE/'fit.py'), name, str(seed)], check=True)
    last = common.data(f'runs/{name}_{seed}/steps.jsonl')[-1]
    require(last['step'] == 4000 and last['sha256'] == RECORD['fixed_stream_sha256'][str(seed)], job)


def evaluate(jobs, kind='fixed'):
    records = common.data('yeni.jsonl')
    gold = np.asarray([r['gold'] for r in records])
    groups = np.asarray([r['g'] for r in records])
    require(np.array_equal(groups, np.repeat(list(F), 72)), 'family order')
    Path('tahmin').mkdir()
    total = changed = 0
    with open('tekrar.csv', 'x', newline='', encoding='utf8') as stream:
        w = csv.writer(stream)
        w.writerow(['budget','model','seed','input','family','hits','queries','percent',
                    'perfect','tasks','best','mae','max_error_le_1e-4_tasks','hit_delta'])
        for name, seed in jobs:
            pred = inference.compute(kind, name, seed, records)
            np.savez_compressed(f'tahmin/{name}_{seed}.npz', **pred)
            for k, values in pred.items():
                hit = np.rint(values) == gold
                error = abs(values.astype(float) - gold)
                for family in ['ALL', *F]:
                    take = groups == family if family != 'ALL' else np.ones(len(groups),bool)
                    z, e = hit[take], error[take]
                    delta=int(z.sum())-int(group(name,k,family,kind)['hits'][SEEDS.index(seed)])
                    if family != 'ALL':
                        total += 1
                        changed += int(delta != 0)
                    w.writerow([kind,name,seed,k,family,z.sum(),z.size,100*z.mean(),z.all(1).sum(),
                                len(z),z.sum(1).max(),e.mean(),(e<=1e-4).all(1).sum(),delta])
            print(name, seed, 'temiz doğru', int((np.rint(pred['obs'])==gold).sum()), '/', gold.size, flush=True)
    print('Doğru sayısı arşivden farklı olan aile satırları', changed, '/', total, flush=True)
    if changed:
        print('Bu çalıştırma arşivle birebir eşleşmedi. Süreli eğitimde fark beklenir.')


def export():
    dst = Path('motor')
    dst.mkdir()
    for source, target in [(CODE/'cell16.py','cell16.py'), (CODE/'deploy.py','predict.py'),
                           (CODE/'m16.py','network.py'), (Path('runs/m16_111/final.npz'),'weights.npz')]:
        shutil.copyfile(source, dst/target)
    size = sum(f.stat().st_size for f in dst.iterdir())
    require(size <= 1000000, 'model size')
    row = common.data('yeni.jsonl')[0]
    prompt = {k:row[k] for k in ('obs','q')}
    common.dump(prompt, 'ornek.json')
    out = subprocess.check_output([sys.executable,'-B','predict.py'], cwd=dst,
                                  text=True, input=json.dumps(prompt))
    ans = json.loads(out)
    require(len(ans['raw']) == 64, 'shape')
    if Path('tahmin/m16_111.npz').exists():
        ref = common.arr('tahmin/m16_111.npz')['obs'][0]
        require(np.max(abs(ans['raw'] - ref)) < .003, 'standalone')
    common.dump(ans, 'yanit.json')
    print('Tek motor', size, 'bayt. İlk dört tahmin', ans['integer'][:4], flush=True)


def extras(speed):
    import history, yeni_egim
    gradients = kontrol.finite()
    err = {n:kontrol.invariance(n) for n in common.names}
    require(max(x for m in err.values() for v in m.values() for x in v.values()) < .003, 'stability')
    common.dump(dict(gradients=gradients, invariance=err, old_B=history.oldB()), 'kontrol.json')
    yeni_egim.run()
    if speed:
        import hiz_64, hiz_ek
        timing = dict(primary=kontrol.bench(), views=kontrol.bench(mix=True),
                      distinct=hiz_64.run64(), no_derivatives=hiz_ek.check()['timing'])
        common.dump(timing, 'hiz.json')
        for n, row in timing['primary'].items():
            print(n, 'medyan ve p95 (ms)', row['median'], row['p95'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--kisa', action='store_true', help='32 adımlık kurulum testi (varsayılan)')
    group.add_argument('--tek', action='store_true', help='M16-C, 111, 4.000 adım')
    group.add_argument('--tam', action='store_true', help='7 model × 3 tohum × 4.000 adım')
    group.add_argument('--sure', action='store_true', help='7 model × 3 tohum × 30 CPU saniyesi')
    p.add_argument('--cikti', type=Path, default=Path('deneme'), help='Yeni dizinin adı')
    p.add_argument('--is', dest='workers', type=int, default=1, help='Sabit adımda paralel süreç sayısı')
    p.add_argument('--hiz', action='store_true', help='--tam sonrası Linux hız ölçümü')
    args = p.parse_args()
    if not __debug__:
        p.error('Denetimler için Python optimizasyonunu kapatın.')
    if args.hiz and (not args.tam or not hasattr(os,'sched_setaffinity')):
        p.error('--hiz, Linux üzerinde --tam ile kullanılabilir.')
    if not 1 <= args.workers <= 21:
        p.error('1–21 süreç seçin.')
    verify_files()
    out = args.cikti.resolve()
    if out.exists():
        p.error('Çıktı dizini zaten var. Yeni bir ad seçin.')
    out.mkdir(parents=True)
    os.chdir(out)
    prepare()
    if args.sure:
        print('21 süreli eğitim başlıyor. En az 630 CPU saniyesi.', flush=True)
        subprocess.run([sys.executable, '-B', str(CODE/'timed_train.py')], check=True)
        evaluate(common.jobs,'timed')
    elif args.tek or args.tam:
        jobs = common.jobs if args.tam else [('m16',111)]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(train_one, jobs))
        evaluate(jobs)
        export()
        if args.tam:
            extras(args.hiz)
    else:
        fit.train('m16',111,steps=32)
        export()
        print('Kurulum testi geçti. Bu 32 adım deney sonucu olarak kullanılamaz.')
    print('Yerel çıktı dizini', out)


if __name__ == '__main__':
    main()
