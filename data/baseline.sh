set -eu
export OPENBLAS_NUM_THREADS=1
unzip -q Qwen3_06B_QPR8.zip -d v8
cd v8
unzip -q Qwen3_06B_QPR6.zip -d v6
cd v6
ln -s ../../project_sources .
unzip -q Qwen3_06B_QPR5.zip -d v5
(cd v5; ln -s ../project_sources .; ln -s ../../project_sources qpr4/project_sources; cd qpr4; mkdir -p cand; python graph.py > graph.log)
(cd v5 && bash ../reconstruct.sh && sha256sum -c archives.sha256)
bash build.sh
python train.py v5/sparse.qps5 > measures.txt
python mix.py
cd ..
sha256sum v6/mix.qps6
bash build.sh
sed 's/^for mode in .*/for mode in [22]:/' experiment.py > winner.py
python winner.py v6/mix.qps6
sha256sum -c archive.sha256
