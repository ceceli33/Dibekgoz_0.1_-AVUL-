#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B dogrula.py
if [ ! -f ../T111-T120/kod/ilk.bgt ]; then
    echo 'Önce T111-T120/kod/ornek_uret.py ile açık veriden galeri üretin.'
    exit 1
fi
cd kod
if [ -e sonuc ] || [ -e ornek.av15 ]; then
    echo 'Yerel sonuçlar var. Yeni bir çalışma kopyası kullanın.'
    exit 1
fi
umask 077
mkdir sonuc
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B kontrol141.py
python3 -B kanit.py
python3 -B koruma.py > sonuc/koruma.json
for tur in 148 149 150
do
    python3 -B seri150.py "$tur"
done
python3 -B ek150.py
python3 -B denetle150.py
python3 -B ozet.py
