set -eu
export OPENBLAS_NUM_THREADS=1
for p in 64 128; do
 mkdir -p test$p
 cp codec.so decode.py test$p/
 (cd test$p && python decode.py ../p$p.qpr7 --write > ../sha$p.txt && diff ../original.sha256 ../sha$p.txt && for f in ../project_sources/*safetensors; do cmp "$f" "model-${f##*model-}" || exit 1; done)
 echo PASS "$p"
done
sha256sum p*.qpr7 > archives.sha256
