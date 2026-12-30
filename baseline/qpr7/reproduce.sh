set -eu
export OPENBLAS_NUM_THREADS=1
bash build.sh
python experiment.py "$1" > measurements.txt
python report.py > summary.txt
python control.py "$1" > control.txt
python compare.py > comparison.txt
bash check.sh
