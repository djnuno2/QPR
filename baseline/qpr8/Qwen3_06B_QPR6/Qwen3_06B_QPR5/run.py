from common import *
from fit import *
import io,lzma
from pathlib import Path
def framed(f):return f.read(int.from_bytes(f.read(4),'little'))
def frame(d):return struct.pack('<I',len(d))+d
def items(f):
 assert f.read(4)==b'QPC4'
 aux=io.BytesIO(lzma.decompress(framed(f)))
 streams=[io.BytesIO(framed(aux)) for _ in range(8)]
 f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(0)
 yield b'QPC5'+f.read(end)[4:]
 for keys,b,e,_ in tasks():
  pkt=framed(f);mode=pkt[0];nr=e-b
  perm=np.arange(nr);off=1
  if mode==1:perm=perm[::-1]
  if mode==2:perm=np.frombuffer(pkt,'<u2',nr,1);off+=2*nr
  if mode==3:
   bits=np.unpackbits(np.frombuffer(pkt,'B',nr//4,1)).reshape(nr,2)
   perm=np.argsort(2*bits[:,0]+bits[:,1],kind='stable');off+=nr//4
  ch=streams[0].read(12);c=streams[1].read(1024)
  scales=bytearray(nr*2)
  for h in range(2):scales[h::2]=streams[h+2].read(nr)
  count=streams[4].read(nr);l=sum(count)
  refs=bytearray(l*3)
  for h in range(3):refs[h::3]=streams[h+5].read(l)
  meta=frame(zlib.compress(c+scales+count+refs,0))
  yield keys,b,e,perm,pkt,off,np.frombuffer(ch,'B'),meta
 assert not f.read(1)
def sign(x):return np.where(x>=0,np.float32(1),np.float32(-1))
def lowrank(R,seed):
 n,m=R.shape;rand=np.random.default_rng(seed)
 V=rand.standard_normal((m,40),dtype='f')
 for i in range(4):V=np.linalg.qr(R.T@(R@V))[0]
 _,sv,W=np.linalg.svd(R@V,full_matrices=False)
 B=V@W.T
 # binary rank one refinement with sequential deflation
 A=[];C=[];gain=[];weights=[]
 for j in range(32):
  y=B[:,j]
  for _ in range(4):
   x=sign(R@y);y=sign(R.T@x)
  w=(x@(R@y))/(n*m)
  A.append(x);C.append(y);weights.append(w)
  R-=(x[:,None]*w)*y[None,:]
  gain.append(.5/np.log(2)*n*m*w*w/8-(n+m)/8-4)
 return np.column_stack((A,C)),np.asarray(weights,'<f4'),np.cumsum(gain),sv
def test(t):
 keys,b,e,perm,pkt,off,ch,meta=t;n=e-b
 raw=src(keys,b,e);start=len(raw)-n
 raw[start:]=raw[start:][perm]
 R=np.empty((n,1024),'f')
 code(meta,raw,start,n,3,ch,R)
 vectors,w,g,sv=lowrank(R,b+len(keys))
 rank=int(g.argmax()+1)
 best=b'\0'+pkt;sel=0
 candidates=sorted(set([1,rank,32]))
 sizes=[]
 for k in candidates:
  blob=bytes([k])+w[:k].tobytes()+np.packbits(vectors[:k]>0).tobytes()
  adj=reconstruct(blob,n)
  new=blob+pkt[:off]+code(meta,raw,start,n,0,ch,adj)[len(meta):]
  sizes.append(str(k)+'='+str(len(new)-len(pkt)))
  if len(new)<len(best):best=new;sel=k
 print(keys[-1],b,n,len(pkt),len(best),sel,round(float(sv[0]),2),round(float(g.max()),1),','.join(sizes),flush=True)
 return frame(best)
if __name__=='__main__':
 with open(sys.argv[1],'rb') as f,open(sys.argv[2],'wb') as out,ThreadPoolExecutor(4) as pool:
  it=items(f);out.write(next(it))
  for d in pool.map(test,it):out.write(d)
