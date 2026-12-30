set -eu
export OPENBLAS_NUM_THREADS=1
if [ "$#" -eq 0 ]; then
 mkdir v5
 (cd v5
 unzip -q ../Qwen3_06B_QPR5.zip
 ln -s ../project_sources .
 ln -s ../../project_sources qpr4/project_sources
 mkdir -p qpr4/cand
 (cd qpr4 && python graph.py > graph.log)
 bash ../reconstruct.sh
 sha256sum -c archives.sha256)
 set -- v5/sparse.qps5
fi
bash check.sh "$1"
python smoke.py
python report.py > report.txt
python mix.py > mix.txt
python decode_all.py mix.qps6 --write > mix.sha256
diff original.sha256 mix.sha256
for p in project_sources/*safetensors; do cmp "$p" "model-${p##*model-}"; done
sha256sum zero.qps6 sign.qps6 mix.qps6 > archives.sha256
