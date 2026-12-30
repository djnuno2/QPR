from common import *
from fit import tasks,src,ThreadPoolExecutor
def items(f):
 assert f.read(4)==b'QPS6'
 old=framed(f);aux=io.BytesIO(lzma.decompress(old))
 parts=[framed(aux) for _ in range(7)]
 streams=[io.BytesIO(p) for p in parts]
 packed=lzma.compress(b''.join(frame(p) for p in parts[:4]),preset=6)
 print('META',len(old),len(packed),flush=True)
 assert f.read(1)==b'\x02'
 start=f.tell();f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(start)
 yield b'QPR7'+frame(packed),f.read(end-start)
 for keys,b,e,_ in tasks():
  data=framed(f);local=data[0];pkt=data[1:];nr=e-b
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
  refs=np.frombuffer(streams[5].read(l),'B').astype('u2')+256*np.frombuffer(streams[6].read(l),'B').astype('u2')
  signs=f.read((l+7)//8) if local else b''
  yield keys,b,e,perm,pkt,off,np.frombuffer(ch,'B'),c,scales,count,refs,len(signs)
 assert not f.read(1) and not any(s.read(1) for s in streams)
def encode(t):
 keys,b,e,perm,pkt,off,ch,c,scales,count,refs,signs=t;n=e-b
 raw=src(keys,b,e);start=len(raw)-n;raw[start:]=raw[start:][perm]
 adj=expand(pkt[4:4+int.from_bytes(pkt[:4],'little')],n)
 groups=np.repeat(np.arange(n),np.frombuffer(count,'B'))
 out=[];stats=[]
 for p in (64,128):
  prefix=runpart(raw,start,n,c,scales,ch,adj,-p,np.zeros(n,'u2'))
  idx=search(raw,start,n,c,p)
  suffix=runpart(raw,start,n,c,scales,ch,adj,p,idx)
  hits=np.count_nonzero(idx[groups]==refs)
  stats.extend([len(prefix),len(suffix),np.count_nonzero(idx),hits])
  out.append(frame(pkt[:off]+frame(prefix)+suffix))
 print(keys[-1],b,n,len(refs),len(pkt)-off,signs,*stats,flush=True)
 return out
if __name__=='__main__':
 with open(sys.argv[1],'rb') as f,open('p64.qpr7','wb') as a,open('p128.qpr7','wb') as b,ThreadPoolExecutor(5) as pool:
  it=items(f);header,tail=next(it)
  for p,s in [(64,a),(128,b)]:s.write(header+bytes([p])+tail)
  for x,y in pool.map(encode,it):a.write(x);b.write(y)
