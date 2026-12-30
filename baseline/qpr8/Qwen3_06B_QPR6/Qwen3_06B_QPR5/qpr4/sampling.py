from common import *
from fit import *
from pathlib import Path
import time
for i,t in enumerate(tasks()):
 if i not in (0,69,137,196,202,214):continue
 keys,b,e,_=t;n=e-b;tag=keys[-1]+str(b)
 raw=src(keys,b,e);start=len(raw)-n
 for mode in [1,2,3,4]:
  file=Path('variants/'+str(mode)+'_'+tag)
  while not file.exists():time.sleep(2)
  time.sleep(.15)
  pkt=file.read_bytes();x=raw.copy();x[start:]=0
  perm=np.arange(n)
  if mode==1:perm=perm[::-1]
  if mode==2:perm=np.frombuffer(pkt,'<u2',n);pkt=pkt[2*n:]
  if mode==3:
   bits=np.unpackbits(np.frombuffer(pkt,'B',n//4)).reshape(n,2)
   perm=np.argsort(2*bits[:,0]+bits[:,1],kind='stable');pkt=pkt[n//4:]
  code(pkt,x,start,n,1)
  assert np.array_equal(x[start:],raw[start:][perm])
  print(mode,keys[-1],b,n,'PASS',flush=True)
