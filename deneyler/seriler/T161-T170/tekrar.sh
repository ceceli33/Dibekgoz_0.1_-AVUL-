#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B dogrula.py
for kaynak in ../T111-T120/kod/ilk.bgt ../T151-T160/kod/sonuc/t158.json ../T151-T160/kod/sonuc/t159.json ../T151-T160/kod/sonuc/t160.json ../T151-T160/kod/sonuc/t160.csv
do
    if [ ! -s "$kaynak" ]; then
        echo "Eksik dosya $kaynak. Önce T151-T160/tekrar.sh ve ön koşullarını tamamlayın." >&2
        exit 1
    fi
done
cd kod
if [ -e sonuc ]; then
    echo 'Yerel sonuçlar var. Yeni bir çalışma kopyası kullanın.' >&2
    exit 1
fi
umask 077
mkdir sonuc
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B t161.py > sonuc/t161.json
python3 -B koru17.py
python3 -B uyku17.py
python3 -B soru17.py
python3 -B ogren17.py
python3 -B birles17.py
python3 -B denge17.py
python3 -B t170.py
python3 -B capraz17.py
python3 -B ek17.py
python3 -B denetle17.py > sonuc/denetim.json
python3 -B ozet.py
