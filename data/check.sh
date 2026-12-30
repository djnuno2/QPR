set -eu
export OPENBLAS_NUM_THREADS=1
python experiment.py "$1" > run.log
mkdir independent
cp decode.py codec.so rank.so read.py indices.py independent/
(cd independent && python decode.py ../model.qpr9 --write > ../decoded.txt) &
pid=$!
python experiment.py "$1" --control > without.log
sha256sum model.qpr9 without.qpr9 > archive9.sha256
wait "$pid"
diff original.sha256 decoded.txt
for f in project_sources/*safetensors; do cmp "$f" "independent/model-${f##*model-}"; done

(cd independent && python decode.py ../without.qpr9 > ../decoded_control.txt)
diff original.sha256 decoded_control.txt
echo PASS
