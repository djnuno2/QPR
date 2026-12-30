set -eu
bash build.sh
python experiment.py "$1" > results.txt
python verify.py "$1" > verified.txt
python decode.py model.qpr8 > decoded.txt
diff original.sha256 decoded.txt
sha256sum model.qpr8 > archive.sha256
