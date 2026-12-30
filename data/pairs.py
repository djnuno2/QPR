from fit import *
import csv
rng=np.random.default_rng(42)
def counts(a,b):
 x=np.bitwise_xor(a,b)
 return [len(a)*1024,np.count_nonzero(x==0)]+[np.count_nonzero(x&(1<<k)) for k in range(7)]
tot=np.zeros((3,9),dtype=np.int64)
with open('pairs.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['matrix','start','comparison','pairs','equal_word']+['different_bit_'+str(k) for k in range(7)])
 for keys,b,e,old in tasks():
  k=keys[-1]
  x=np.ascontiguousarray(matrix(k)[b:e]);assert x.shape[1]==1024
  y=None
  if old:
   i=int(k.split('.')[2]);y=matrix(k.replace(f'.{i}.',f'.{i-1}.'))
  for j,(group,a,z) in enumerate([('up',x[1:],x[:-1]),('random',x[1:],x[:-1][rng.permutation(len(x)-1)]),('layer',x,y)]):
   if z is None:continue
   c=counts(a,z);w.writerow([k,b,group]+c);tot[j]+=c
  if 'embed' in k:
   print(b, 'unique',len(set(map(bytes,x))), 'up/random LSB mismatch', *[round(np.mean((x[1:]^z)&1),6) for z in [x[:-1],x[:-1][rng.permutation(len(x)-1)]]],flush=True)
print(tot)
print('lsb mismatch',tot[:,2]/tot[:,0])
print('set fraction',sum(np.count_nonzero(matrix(k)&1) for g in blocks() for k in g)/595984384)
