set -eu
mv model.qpc4 mixed.qpc4
python best.py "$1" > best.txt
sha256sum model.qpc4 > best.sha256
python decode4.py model.qpc4 > bestdecoded.txt
diff bestdecoded.txt verified.txt
