set -eu
export OPENBLAS_NUM_THREADS=1
bash build.sh
python run.py "$1" model.qpc5 > results.txt
python decode5.py model.qpc5 > decoded.txt
diff bestdecoded.txt decoded.txt
python sparse.py "$1" model.qpc5 sparse.qps5 > sparse.txt
python decode_sparse.py sparse.qps5 > decoded_sparse.txt
diff bestdecoded.txt decoded_sparse.txt
python analyze.py > report.txt
sha256sum model.qpc5 sparse.qps5 > archives.sha256
