set -eu
export OPENBLAS_NUM_THREADS=1
python addcopy.py
g++ -std=c++20 -O3 -march=native -ffp-contract=off -fPIC -shared copy.cpp -o copy.so
python copyrun.py "$1" > copy.log
sha256sum model.qpr10 > archive10.sha256
mkdir independent10
cp decode10.py copy.so rank.so read.py indices.py independent10/
(cd independent10 && python decode10.py ../model.qpr10 --write > ../decoded10.txt)
diff original.sha256 decoded10.txt
for f in project_sources/*safetensors; do cmp "$f" "independent10/model-${f##*model-}"; done
echo PASS
