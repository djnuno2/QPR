set -eu
mkdir -p verification
cp model.qpc4 codec.so decode4.py verification/
cd verification
python decode4.py model.qpc4 --write > ../verified.txt
for f in ../project_sources/*safetensors; do cmp "$f" "model-${f##*model-}"; done
sha256sum model.qpc4 > ../archive.sha256
echo PASS
