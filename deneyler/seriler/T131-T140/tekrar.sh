#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B dogrula.py
if [ ! -f ../T111-T120/kod/ilk.bgt ]; then
    echo 'Önce T111-T120/kod/ornek_uret.py ile açık veriden galeri üretin.'
    exit 1
fi
cd kod
if [ -e sonuc ] || [ -e ornek.av14 ]; then
    echo 'Yerel sonuçlar var. Yeni bir çalışma kopyası kullanın.'
    exit 1
fi
mkdir sonuc
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B guven.py
python3 -B ortak.py > sonuc/ortak.json
python3 -B gecici.py > sonuc/gecici.json
for tur in 138 139 140
do
    python3 -B akis.py "$tur"
done
python3 -B capraz140.py >sonuc/capraz.json
python3 -B ikiz.py >sonuc/ikiz.json
python3 -B sure.py >sonuc/sure.json
python3 -B ozet.py
