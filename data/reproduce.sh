set -eu
export OPENBLAS_NUM_THREADS=1
test "$(find -L project_sources -maxdepth 1 -name '*.safetensors' | wc -l)" = 3
python - <<'PY'
from pathlib import Path
import hashlib
expected=dict(line.split() for line in open('original.sha256'))
for f,name in zip(sorted(Path('project_sources').glob('*.safetensors')),expected):
 assert f.name.endswith(name), (f,name)
 with f.open('rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()==expected[name]
PY
if test $# = 0; then
 bash baseline.sh > restore.log
 set -- v8/model.qpr8
fi
test "$(sha256sum "$1" | cut -d' ' -f1)" = "$(cut -d' ' -f1 archive.sha256)"
bash build.sh
python pairs.py > pairs.txt
python duplicates.py
python detail.py
python near.py > near.txt
bash check.sh "$1"
bash run10.sh "$1"
bash run11.sh "$1"
python smoke.py
python report.py
