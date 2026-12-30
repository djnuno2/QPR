set -eu
export OPENBLAS_NUM_THREADS=1
bash build.sh
cd qpr4
bash build.sh
python - <<'PY'
s=open('order.py').read().replace('def trial(task):',"""modes={r[0]+r[1]:int(np.argmin(list(map(int,r[4:8]))))+1 for r in map(str.split,open('packet_sizes.tsv'))}
def trial(task):""").replace("[(1,np.arange","[(4,np.arange(n),b''),(1,np.arange").replace('  idx=np.arange(len(raw))','  if mode!=modes[tag]:continue\n  idx=np.arange(len(raw))')
open('chosen.py','w').write(s)
s=open('combine.py').read()
s=s[:s.index('base=')]+"""raw=b''.join(a.tobytes() for a in D.values() if a.ndim==1)
header=b'QPR3'+struct.pack('<I',len(raw))+zlib.compress(b''.join(H)+raw)
"""+s[s.index('def split'):]
open('chosencombine.py','w').write(s)
PY
python chosen.py > chosen.log
sed 's/from combine/from chosencombine/' best.py > chosenbest.py
python chosenbest.py
sha256sum model.qpc4
cd ..
python run.py qpr4/model.qpc4 model.qpc5 > rerun.log
python sparse.py qpr4/model.qpc4 model.qpc5 sparse.qps5 > sparse.log
sha256sum model.qpc5 sparse.qps5
