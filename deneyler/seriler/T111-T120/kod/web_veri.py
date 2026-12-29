"""Yalnız sürümü kilitli 20 açık görsel. Varsayılan deney çevrimdışı."""
import json, os, re, urllib.request
from pathlib import Path
from fsdd import git_blob

HOME=Path(__file__).resolve().parent
WEB=Path(os.environ.get('NOTO_PNG',Path.home()/'.cache'/'avul-noto'))
def resimler(indir=False):
    w=json.loads((HOME/'web.json').read_text())
    assert re.fullmatch('[0-9a-f]{40}',w['rev'])
    arr=[]
    for ad,h in sorted(w['files'].items()):
        if not re.fullmatch(r'emoji_u003[0-9](_20e3)?[.]png',ad):raise ValueError(ad)
        p=WEB/ad
        if not p.is_file() and indir and 'NOTO_PNG' not in os.environ:
            url='https://raw.githubusercontent.com/googlefonts/noto-emoji/'+w['rev']+'/2D/png/128/'+ad
            with urllib.request.urlopen(url,timeout=45) as f: b=f.read(1048577)
            if git_blob(b)!=h:raise ValueError(ad)
            p.parent.mkdir(exist_ok=True,parents=True)
            with p.open('xb') as f:f.write(b)
        b=p.read_bytes()
        if git_blob(b)!=h:raise ValueError(ad)
        arr.append(b)
    if len(arr)!=20:raise ValueError('beklenen 20')
    return arr[::2],arr[1::2]
if __name__=='__main__':resimler(indir=True)
