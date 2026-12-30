from train import *
rng=np.random.default_rng(42)
n=40
x=rng.integers(13400,15700,(n,1024),dtype='u2')
x|=rng.integers(0,2,(n,1024),dtype='u2')<<15
x[0,:6]=[0,32768,1,32769,5,33100]
cnt=np.minimum(np.arange(n),16).astype('B')
refs=np.zeros(cnt.sum(),dt);refs['i']=np.concatenate([np.arange(1,k+1) for k in cnt]);refs['w']=rng.choice([-1,1],int(cnt.sum()))
ch=np.zeros(12,'B')
adj=rng.normal(size=x.shape).astype('f')*.02
for kind in [0,1]:
 if kind==0:w=refs.copy();w['w']=0
 else:w=refs
 meta=frame(zlib.compress(bytes(1024)+np.full(n,-88,'<i2').tobytes()+cnt.tobytes()+w.tobytes()))
 pkt=code(meta,x,0,n,0,ch,adj,kind)
 out=np.zeros_like(x);code(ch.tobytes()+pkt,out,0,n,1,adj=adj,kind=kind)
 assert np.array_equal(x,out)
 print('OK',kind,len(pkt))
