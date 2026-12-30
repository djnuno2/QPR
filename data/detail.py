from fit import *
import csv
x=matrix('model.embed_tokens.weight')
rng=np.random.default_rng(20261221)
with open('detail.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['start','rows','unique','comparison','pairs','identical','at_least_half_identical','lsb_equal','lsb_equal_excluding_identical_rows','lsb_equal_excluding_half_or_more_identical_rows'])
 for b in range(0,len(x),8192):
  a=x[b:b+8192]
  for label,idx in [('up',np.arange(len(a)-1)),('shuffle',rng.permutation(len(a)-1))]:
   d=a[1:]^a[idx]
   eq=(d==0).sum(axis=1)
   ok=(d&1)==0
   w.writerow([b,len(a),len(set(map(bytes,a))),label,len(eq),sum(eq==1024),sum(eq>=512),ok.mean(),ok[eq<1024].mean(),ok[eq<512].mean()])
