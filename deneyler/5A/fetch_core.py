"""Dibekgoz modelini sabitlenmiş herkese açık kaynaktan al veya kopyayı doğrula.

Kullanım: python fetch_core.py son.npz [--source önceden_indirilen_dosya]
GitHub bağlantısı kısıtlı ortamlarda ceceli33/Dibekgoz bağlayıcısından
okul/006B/son.npz dosyasını base64 olarak alıp çözün. --source ile doğrulayın.
Kullanıcının mevcut dosyasının üstüne yazılmaz.
"""
from pathlib import Path
import argparse
import urllib.request
import hashlib

try:
    from .core import CORE_SHA
except ImportError:
    from core import CORE_SHA

REF = 'b959c1bfda4035effb2ceca5090be2506e3905ae'
URL = f'https://raw.githubusercontent.com/ceceli33/Dibekgoz/{REF}/okul/006B/son.npz'


def get(path, source=None):
    dst = Path(path)
    if dst.exists():
        raw = dst.read_bytes()
    elif source:
        raw = Path(source).read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=45) as response:
            raw = response.read(1_000_000)
    if hashlib.sha256(raw).hexdigest() != CORE_SHA:
        raise ValueError('Hatalı çekirdek özeti. Üzerine yazılmadı.')
    if not dst.exists():
        with dst.open('xb') as f:
            f.write(raw)
    return dst


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('destination', nargs='?', default='son.npz')
    cli.add_argument('--source')
    args = cli.parse_args()
    print(get(args.destination, args.source), CORE_SHA)
