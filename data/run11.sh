set -eu
export OPENBLAS_NUM_THREADS=1
python addnear.py
g++ -std=c++20 -O3 -march=native -ffp-contract=off -fPIC -shared near.cpp -o near.so
python nearrun.py "$1" > near.log
sha256sum model.qpr11 > archive11.sha256
mkdir independent11
cp decode11.py near.so rank.so read.py indices.py unpack.py independent11/
(cd independent11 && python decode11.py ../model.qpr11 --write > ../decoded11.txt)
diff original.sha256 decoded11.txt
for f in project_sources/*safetensors; do cmp "$f" "independent11/model-${f##*model-}"; done
echo PASS
