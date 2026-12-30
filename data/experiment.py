from common import *
from fit import tasks,src,matrix,ThreadPoolExecutor
from indices import process
from pathlib import Path
import io,lzma
def frame(a):return struct.pack('<I',len(a))+a
def framed(f):return f.read(int.from_bytes(f.read(4),'little'))
def items(f):
 assert f.read(4)==b'QPR8'
 aux=io.BytesIO(lzma.decompress(framed(f)))
 method=f.read(1)[0]
 parts=[framed(aux) for _ in range(5)]
 refs=process(method,parts[4],stream=framed(f))
 assert f.read(1)==b'\x02'
 parts.extend([refs.astype('B').tobytes(),(refs>>8).astype('B').tobytes()])
 streams=[io.BytesIO(p) for p in parts]
 f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(4)
 yield f.read(end-4)
 for t,(keys,b,e,old) in enumerate(tasks()):
  pkt=framed(f);n=e-b;local=pkt[0]
  off=5+int.from_bytes(pkt[1:5],'little')
  mode=pkt[off];off+=1;perm=np.arange(n)
  if mode==1:perm=perm[::-1]
  if mode==2:perm=np.frombuffer(pkt,'<u2',n,off);off+=2*n
  if mode==3:
   bits=np.unpackbits(np.frombuffer(pkt,'B',n//4,off)).reshape(n,2)
   perm=np.argsort(2*bits[:,0]+bits[:,1],kind='stable');off+=n//4
  ch=streams[0].read(12);c=streams[1].read(1024)
  scales=bytearray(n*2)
  for h in range(2):scales[h::2]=streams[h+2].read(n)
  count=streams[4].read(n);l=sum(count)
  refs=bytearray(l*3)
  for h in range(2):refs[h::3]=streams[h+5].read(l)
  signs=f.read((l+7)//8) if local else b''
  if local:refs[2::3]=np.where(np.unpackbits(np.frombuffer(signs,'B'))[:l],255,1).astype('B').tobytes()
  meta=frame(zlib.compress(c+scales+count+refs,0))
  yield keys,b,e,old,perm,pkt[:off],np.frombuffer(ch,'B'),meta,signs,len(pkt)-off,t
 assert not f.read(1)
def change(t):
 keys,b,e,old,perm,head,ch,meta,signs,sz,num=t
 k=keys[-1];n=e-b;raw=src(keys,b,e);start=len(raw)-n
 raw[start:]=raw[start:][perm]
 adj=expand(head[5:5+int.from_bytes(head[1:5],'little')],n)
 past=None
 if old:
  layer=int(k.split('.')[2]);past=np.ascontiguousarray(matrix(k.replace(f'.{layer}.',f'.{layer-1}.'))[perm])
 role=num%7 if num<196 else 7
 diag=np.zeros((2,2101,2) if weights is None else (2,7),'d')
 pkt=code(meta,raw,start,n,2 if weights is None else 0,ch,adj,head[0],past,weights,role,diag)
 if weights is None:return diag
 data=pkt[len(meta):]
 print(num,k,b,sz-len(data),*diag.ravel(),flush=True)
 return frame(head+data)+signs,diag
def fit(d):
 a=d[0,:,0];v=d[0,:,1]
 w=np.zeros(len(a))
 for lo,hi,group,amp in [(0,896,0,.60),(896,1792,8,1.),(1792,1974,0,.32),(1974,2101,0,.20)]:
  r=a[lo:hi].copy();h=v[lo:hi]
  if group:
   r-=np.repeat(r.reshape(-1,group).sum(1)/(h.reshape(-1,group).sum(1)+1),group)*h
  w[lo:hi]=amp*np.where(abs(r)>2.8*np.sqrt(h),r/(h+10000),0)
 return np.rint(w.clip(-.15,.15)*32768).astype('<i2')
if __name__=="__main__":
 weights=None
 path=Path(sys.argv[1])
 control='--control' in sys.argv
 name='without' if control else 'model'
 with ThreadPoolExecutor(5) as pool:
  with path.open('rb') as f:
   it=items(f);header=next(it);est=np.load('estimate.npy') if control else sum(pool.map(change,it))
  if not control:np.save('estimate.npy',est)
  weights=fit(est)
  if control:weights[896:1792]=0
  wh=frame(zlib.compress(weights.tobytes(),9))
  print('HEADER',len(wh),np.count_nonzero(weights),flush=True)
  with path.open('rb') as f,open(name+'.qpr9','wb') as out:
   it=items(f);assert next(it)==header
   out.write(b'QPR9'+wh+header)
   gains=np.zeros((2,7))
   for data,g in pool.map(change,it):out.write(data);gains+=g
 np.savetxt('without.csv' if control else 'gain_bits.csv',gains,delimiter=',')
 print('TOTAL',path.stat().st_size,Path(name+'.qpr9').stat().st_size,gains.sum()/8)
