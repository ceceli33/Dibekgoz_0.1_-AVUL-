#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B dogrula.py
if [ ! -f ../T111-T120/kod/ilk.bgt ] || [ ! -f ../T141-T150/kod/sonuc/t150.csv ]; then
    echo 'Önce T111-T120/kod/ornek_uret.py ile galeriyi, ardından T141-T150/tekrar.sh ile karşılaştırma kayıtlarını üretin.'
    exit 1
fi
cd kod
if [ -e sonuc ]; then
    echo 'Yerel sonuçlar var. Yeni bir çalışma kopyası kullanın.'
    exit 1
fi
umask 077
mkdir sonuc
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B t151.py > sonuc/t151.json
python3 -B kopru.py
python3 -B usta.py
python3 -B deney04.py
python3 -B t159.py
python3 -B t160.py
python3 -B ek04.py
python3 -B denetle04.py > sonuc/denetim.json
python3 -B ozet.py
