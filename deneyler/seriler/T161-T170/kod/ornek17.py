"""Yerelde üretilen örneği yükler ve toplu sayımı gösterir."""
from t170 import yukle, OUT

veri = (OUT / 'ornek.ag17').read_bytes()
_, ag, _ = yukle(veri)
print('Yerelde üretilen örnek', len(veri), 'bayt')
ayni = (ag[3].argmax(axis=1) == ag[4].argmax(axis=1)).sum()
print('Hızlı ve kalıcı katmanları aynı yanıtı veren adres', int(ayni))
