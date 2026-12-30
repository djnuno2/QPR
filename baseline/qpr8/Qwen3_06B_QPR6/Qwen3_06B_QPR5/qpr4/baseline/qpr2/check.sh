set -eu
python decode.py packets/model.qpr --write > decoded.txt
for p in project_sources/*safetensors; do cmp "$p" "model-${p##*model-}"; done
sha256sum packets/model.qpr > archive2.sha256
python stats.py > totals2.txt
cat totals2.txt
