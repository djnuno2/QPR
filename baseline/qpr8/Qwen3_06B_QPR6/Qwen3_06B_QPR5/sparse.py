from run import *
from functools import lru_cache
from sparse_common import expand
@lru_cache(None)
def penalties(n):
 i=np.arange(1,n+1,dtype=float);p=i/n
 return i, i-n*(p*np.log2(p)+(1-p)*np.log2(np.maximum(1e-20,1-p)))
def select(z,energy):
 a=abs(z);idx=np.argsort(a)[::-1]
 count,cost=penalties(len(a))
 score=np.cumsum(a[idx],dtype=float)**2/(count*max(energy,1e-15)*2*np.log(2))-cost
 j=score.argmax()
 out=np.zeros_like(z)
 out[idx[:j+1]]=sign(z[idx[:j+1]])
 return out
def fit_sparse(R,seed):
 n,m=R.shape;rand=np.random.default_rng(seed)
 V=rand.standard_normal((m,40),dtype='f')
 for i in range(4):V=np.linalg.qr(R.T@(R@V))[0]
 _,sv,W=np.linalg.svd(R@V,full_matrices=False)
 B=V@W.T;A=[];C=[];gain=[];weights=[]
 for j in range(32):
  y=B[:,j]
  for _ in range(3):
   x=select(R@y,y@y)
   y=select(R.T@x,x@x)
  w=(x@(R@y))/((x@x)*(y@y))
  A.append(x);C.append(y);weights.append(w)
  R-=(x[:,None]*w)*y[None,:]
  gain.append(.5/np.log(2)*(x@x)*(y@y)*w*w/8-4)
 return np.column_stack((A,C)),np.asarray(weights,'<f4'),np.cumsum(gain)
def pack_sparse(v,w,k):
 mask=v[:k]!=0
 data=np.packbits(mask).tobytes()+np.packbits(v[:k][mask]>0).tobytes()
 return bytes([128+k])+w[:k].tobytes()+zlib.compress(data,3)
def test2(arg):
 t,old=arg
 keys,b,e,perm,pkt,off,ch,meta=t;n=e-b
 raw=src(keys,b,e);start=len(raw)-n;raw[start:]=raw[start:][perm]
 R=np.empty((n,1024),'f')
 code(meta,raw,start,n,3,ch,R)
 vectors,w,g=fit_sparse(R,b+len(keys))
 choices=[1,2,4,8,12,16,24,32]
 blobs=[pack_sparse(vectors,w,k) for k in choices]
 est=[g[k-1]+4*k-len(blob) for k,blob in zip(choices,blobs)]
 idx=int(np.argmax(est));blob=blobs[idx]
 adj=expand(blob,n)
 new=blob+pkt[:off]+code(meta,raw,start,n,0,ch,adj)[len(meta):]
 if len(new)<len(old):best=new;length=len(blob)
 else:best=old;length=1+old[0]*(4+(n+1024)//8)
 print(keys[-1],b,n,len(pkt),len(best)+4,best[0],len(old),len(new),length,choices[idx],flush=True)
 return frame(struct.pack('<I',length)+best)
def pairs(it,old):
 for t in it:yield t,framed(old)
with open(sys.argv[1],'rb') as f,open(sys.argv[2],'rb') as old,open(sys.argv[3],'wb') as out,ThreadPoolExecutor(4) as pool:
 it=items(f);header=next(it);assert old.read(len(header))==header
 out.write(b'QPS5'+header[4:])
 for d in pool.map(test2,pairs(it,old)):out.write(d)
 assert not old.read(1)
