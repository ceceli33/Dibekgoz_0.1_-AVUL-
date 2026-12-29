"""Offline consistency checks. Never starts training."""
from pathlib import Path
import sys, subprocess, json, hashlib
HERE = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Python -O kullanmayın.")
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def read(name):
    return json.loads((HERE/name).read_bytes())
for block,cmd in [
        ('T41-T50','say.py results'),('T51-T60','karar.py sonuclar'),
        ('T61-T70','karar70.py sonuclar'),('T71-T80','plan80.py sonuclar'),
        ('T81-T90','dogrula.py'),('T91-T100','dogrula.py'),
        ('T101-T110','dogrula.py'),('T111-T120','dogrula.py'),
        ('T121-T130','dogrula.py'),('T131-T140','dogrula.py'),
        ('T141-T150','dogrula.py'),('T151-T160','dogrula.py'),
        ('T161-T170','dogrula.py')]:
    folder=HERE/block
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1)
        file=(folder/name).resolve()
        assert file.is_relative_to(folder) and sha(file)==digest, name
    proc=subprocess.run([sys.executable,'-B',*cmd.split()],cwd=folder,check=True,stdout=subprocess.PIPE)
    print(block,'doğrulandı')
info=read('T41-T50/KAYNAK.json')
assert info['same_S02_to_S10_data']
assert info['original_s10']==read('T51-T60/sonuclar/T51.json')['data']['previous_s10']
assert info['public_s10']==sha(HERE/'T41-T50/results/S10.json')
assert sha(HERE/'T51-T60/sonuclar/T60.json')==sha(HERE/'T61-T70/T60.json')
assert sha(HERE/'T61-T70/sonuclar/T70.json')==read('T71-T80/sonuclar/T71.json')['previous']
assert sha(HERE/'T71-T80/sonuclar/T80.json')==sha(HERE.parent/'AVUL02/AVUL02/T80.json')
print('S10, T60, T70 ve T80 bağlantıları doğrulandı.')
