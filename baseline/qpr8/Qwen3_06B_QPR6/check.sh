set -eu
bash build.sh
python train.py "$1" > measures.txt
for k in zero sign; do
 python decode6.py "$k.qps6" > "$k.sha256"
 diff original.sha256 "$k.sha256"
done
sha256sum zero.qps6 sign.qps6 > archives.sha256
