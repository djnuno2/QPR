import numpy as np
from collections import Counter
old={(k,b):int(v) for k,b,n,a,m,v,h in map(str.split,open('full.txt'))}
rows=list(map(str.split,open('sizes.txt')))
for typ in ['total','proj','embed','mlp','self_attn']:
 r=[x for x in rows if typ=='total' or typ in x[0]]
 if not r:continue
 n,a,b,c,d,_,h,w,p=np.array([x[2:] for x in r],dtype='i8').sum(0)
 base=sum(old[x[0],x[1]] for x in r)
 print(typ,len(r),n,base,a,b,c,d,h,w,p,'delta',base-d,'bpw',*[round(8*x/n,8) for x in [a,b,c,d]],Counter(x[7] for x in r))
