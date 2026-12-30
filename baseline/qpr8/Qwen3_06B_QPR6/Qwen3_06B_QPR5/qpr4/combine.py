from fit import *
from pathlib import Path
import zlib,struct,lzma,sys,collections
def frame(a):return struct.pack('<I',len(a))+a
base=Path(sys.argv[1])
with base.open('rb') as f:
 assert f.read(4)==b'QPR3'
 f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(0)
 header=f.read(end)
 loc=[]
 for t in tasks():
  l=int.from_bytes(f.read(4),'little');loc.append((f.tell(),l));f.seek(l,1)
 assert f.tell()==base.stat().st_size
def split(pkt,n):
 m=int.from_bytes(pkt[12:16],'little')
 d=zlib.decompress(pkt[16:16+m]);r=d[1024+3*n:]
 return [pkt[:12],d[:1024],d[1024:1024+2*n:2],d[1025:1024+2*n:2],d[1024+2*n:1024+3*n],r[::3],r[1::3],r[2::3]],pkt[16+m:]
def load(i,t,mode):
 keys,b,e,_=t;n=e-b;tag=keys[-1]+str(b)
 if mode==0:
  with base.open('rb') as f:
   pos,l=loc[i];f.seek(pos);a=f.read(l)
 else:a=Path('variants/'+str(mode)+'_'+tag).read_bytes()
 p={2:n*2,3:n//4}.get(mode,0)
 meta,payload=split(a[p:],n)
 return meta,payload,a[:p],len(a)
def measure(modes,write=False):
 parts=[bytearray() for _ in range(8)]
 side=bytearray();size=0
 if write:out=open('model.qpc4','wb')
 for i,(t,mode) in enumerate(zip(tasks(),modes)):
  meta,payload,perm,_=load(i,t,mode)
  for buf,s in zip(parts,meta):buf.extend(s)
  size+=4+len(payload)
  side.append(mode);side.extend(perm)
 packed=lzma.compress(b''.join(frame(s) for s in parts),preset=6)
 if all(m==0 for m in modes):side=b''
 if write:
  assert side
  out.write(b'QPC4'+frame(packed)+header[4:])
  offset=0
  for i,(t,mode) in enumerate(zip(tasks(),modes)):
   meta,payload,perm,_=load(i,t,mode)
   out.write(frame(bytes([mode])+perm+payload))
  out.close()
 return size,len(packed),len(side),len(header)+4+len(packed)+size+len(side)
if __name__=='__main__':
 ts=list(tasks());modes=[]
 with open('packet_sizes.tsv','w') as log:
  for i,t in enumerate(ts):
   choices=[]
   for mode in range(5):
    meta,payload,perm,l=load(i,t,mode)
    choices.append(l)
   w=int(np.argmin(choices));modes.append(w)
   print(t[0][-1],t[1],t[2]-t[1],*choices,w,sep='\t',file=log)
 print('counts',collections.Counter(modes),flush=True)
 for name,ids in [('mixed',modes)]+[(str(j),[j]*len(ts)) for j in [0,4,1,2,3]]:
  vals=measure(ids,name=='mixed')
  print(name,*vals,vals[-1]*8/596049920,flush=True)
