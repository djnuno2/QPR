from common import *
from fit import *
from pathlib import Path
import io,lzma
def frame(a):return struct.pack('<I',len(a))+a
def framed(f):return f.read(int.from_bytes(f.read(4),'little'))
def items(f):
 assert f.read(4)==b'QPS5'
 old=framed(f);aux=io.BytesIO(lzma.decompress(old))
 parts=[framed(aux) for _ in range(8)]
 streams=[io.BytesIO(p) for p in parts]
 packed=lzma.compress(b''.join(frame(p) for p in parts[:7]),preset=6)
 print('META',len(old),len(packed),len(parts[7]),flush=True)
 start=f.tell();f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(start)
 yield b'QPS6'+frame(packed),f.read(end-start)
 for keys,b,e,_ in tasks():
  pkt=framed(f);nr=e-b
  size=int.from_bytes(pkt[:4],'little')
  off=4+size;mode=pkt[off];off+=1
  perm=np.arange(nr)
  if mode==1:perm=perm[::-1]
  if mode==2:perm=np.frombuffer(pkt,'<u2',nr,off);off+=2*nr
  if mode==3:
   bits=np.unpackbits(np.frombuffer(pkt,'B',nr//4,off)).reshape(nr,2)
   perm=np.argsort(2*bits[:,0]+bits[:,1],kind='stable');off+=nr//4
  ch=streams[0].read(12);c=streams[1].read(1024)
  scales=bytearray(nr*2)
  for h in range(2):scales[h::2]=streams[h+2].read(nr)
  count=streams[4].read(nr);l=sum(count)
  refs=bytearray(l*3)
  for h in range(2):refs[h::3]=streams[h+5].read(l)
  signs=np.packbits(np.frombuffer(streams[7].read(l),'b')<0).tobytes()
  yield keys,b,e,perm,pkt,off,np.frombuffer(ch,'B'),c+scales+count,refs,signs
 assert not f.read(1) and not any(s.read(1) for s in streams)
def train(t):
 keys,b,e,perm,pkt,off,ch,prefix,refs,signs=t;n=e-b
 raw=src(keys,b,e);start=len(raw)-n;raw[start:]=raw[start:][perm]
 adj=expand(pkt[4:4+int.from_bytes(pkt[:4],'little')],n)
 variants=[]
 for kind in (0,1):
  if kind:refs[2::3]=np.where(np.unpackbits(np.frombuffer(signs,'B'))[:len(refs)//3],255,1).astype('B').tobytes()
  meta=frame(zlib.compress(prefix+refs,0))
  stream=code(meta,raw,start,n,0,ch,adj,kind)[len(meta):]
  variants.append(frame(pkt[:off]+stream)+(signs if kind else b''))
 print(keys[-1],b,n,len(refs)//3,len(pkt)+4,*map(len,variants),len(signs),flush=True)
 return variants
if __name__=='__main__':
 with open(sys.argv[1],'rb') as f,open('zero.qps6','wb') as a,open('sign.qps6','wb') as b,ThreadPoolExecutor(5) as pool:
  it=items(f);header,tail=next(it)
  for i,s in enumerate([a,b]):s.write(header+bytes([i])+tail)
  for x,y in pool.map(train,it):a.write(x);b.write(y)
