import common,common10,common11
from common import *
rng=np.random.default_rng(42)
n=40
x=rng.integers(13400,15700,(n,1024),dtype='u2')
x|=rng.integers(0,2,(n,1024),dtype='u2')<<15
x[0,:6]=[0,32768,1,32769,5,33100]
x[7]=x[3]
cnt=np.minimum(np.arange(n),16).astype('B')
refs=np.zeros(cnt.sum(),dt);refs['i']=np.concatenate([np.arange(1,k+1) for k in cnt]);refs['w']=rng.choice([-1,1],int(cnt.sum()))
ch=np.zeros(12,'B')
adj=rng.normal(size=x.shape).astype('f')*.02
for module in (common,common10,common11):
 for kind in [0,1]:
  a=zlib.compress(bytes(1024)+np.full(n,-88,'<i2').tobytes()+cnt.tobytes()+refs.tobytes())
  meta=struct.pack('<I',len(a))+a
  w=rng.integers(-1000,1000,2101,dtype='i2')
  kw=dict(adj=adj,kind=kind,past=x.copy(),weights=w,role=7,diag=np.zeros(14))
  y=np.zeros_like(x)
  if module!=common:
   copies=np.full(n,-1,'i4');copies[7]=3
   kw['copy']=copies
   if module==common11:copies[4]=-2;y[4]=x[4]
  pkt=module.code(meta,x,0,n,0,ch,**kw)
  module.code(ch.tobytes()+pkt,y,0,n,1,**kw)
  assert np.array_equal(x,y)
  print(module.__name__,kind,'ok')
