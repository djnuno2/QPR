# Measures exact BF16 row repeats, including across block boundaries.
from fit import *
import hashlib,csv
with open('duplicates.csv','w') as f:
 w=csv.writer(f);w.writerow(['matrix','row','first'])
 for keys in blocks():
  for k in keys:
   x=matrix(k)
   seen={}
   for i,r in enumerate(x):
    h=hashlib.sha256(r.tobytes()).digest()
    j=seen.setdefault(h,i)
    if i!=j:
     assert np.array_equal(x[j],r)
     w.writerow([k,i,j])
