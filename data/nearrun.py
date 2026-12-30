from experiment import items,framed,frame,ThreadPoolExecutor,matrix
from common11 import *
from pathlib import Path
def pack(t):
 keys,b,e,old,perm,head,ch,meta,signs,sz,num=t
 n=e-b
 raw=embedding[max(0,b-16384):e].copy()
 start=len(raw)-n
 raw[start:]=raw[start:][perm]
 adj=expand(head[5:5+int.from_bytes(head[1:5],'little')],n)
 pkt=code(meta,raw,start,n,0,ch,adj,head[0],None,weights,7,np.zeros(14),copies[b:e][perm].copy())
 return frame(head+pkt[len(meta):])+signs
embedding=matrix('model.embed_tokens.weight')
copies=np.full(len(embedding),-1,'<i4')
seen={}
with open(sys.argv[1],'rb') as f:
 it=items(f);header=next(it);tasks=list(it)
from unpack import unpack
with open('near.bin','rb') as g:ids,values=unpack(g)
assert np.array_equal(embedding[ids],values)
copies[ids]=-2
extra=Path('near.bin').read_bytes()
print('selected',len(ids),'overhead',len(extra),flush=True)
with open('model.qpr9','rb') as f,open('model.qpr11','wb') as out,ThreadPoolExecutor(5) as pool:
 assert f.read(4)==b'QPR9'
 tab=framed(f);weights=np.frombuffer(zlib.decompress(tab),'<i2')
 assert f.read(len(header))==header
 out.write(b'QPRY'+extra+frame(tab)+header)
 for t in tasks[:196]:
  data=framed(f);out.write(frame(data)+f.read(len(t[8])))
 def recode(t):
  if np.any(copies[t[1]:t[2]]==-2):return pack(t)
 for t,repacked in zip(tasks[196:],pool.map(recode,tasks[196:])):
  orig=frame(framed(f))+f.read(len(t[8]))
  print(t[1],(copies[t[1]:t[2]]==-2).sum(),len(orig)-len(repacked or orig),flush=True)
  out.write(repacked or orig)
 assert not f.read(1)
print('size',Path('model.qpr11').stat().st_size)
