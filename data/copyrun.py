from experiment import items,framed,frame,ThreadPoolExecutor,matrix
from common10 import *
from pathlib import Path
def pack(t):
 keys,b,e,old,perm,head,ch,meta,signs,sz,num=t
 n=e-b
 raw=embedding[max(0,b-16384):e].copy()
 start=len(raw)-n
 raw[start:]=raw[start:][perm]
 adj=expand(head[5:5+int.from_bytes(head[1:5],'little')],n)
 pkt=code(meta,raw,start,n,0,ch,adj,head[0],None,weights,7,np.zeros(14),copies[b:e])
 return frame(head+pkt[len(meta):])+signs
embedding=matrix('model.embed_tokens.weight')
copies=np.full(len(embedding),-1,'<i4')
seen={}
with open(sys.argv[1],'rb') as f:
 it=items(f);header=next(it);tasks=list(it)
for keys,b,e,old,perm,*_ in tasks[196:]:
 local={}
 perm=perm.astype(int)
 for i,p in enumerate(perm):
  h=hashlib.sha256(embedding[b+p]).digest()
  if h in seen:
   assert np.array_equal(embedding[b+p],embedding[seen[h]])
   copies[b+i]=seen[h]
  elif h in local:
   assert np.array_equal(embedding[b+p],embedding[b+perm[local[h]]])
   copies[b+i]=b+local[h]
  else:local[h]=i
 for h,i in local.items():seen[h]=b+perm[i]
ids=np.flatnonzero(copies>=0)
extra=frame(zlib.compress(np.stack([ids,copies[ids]],axis=1).astype('<i4').tobytes(),9))
print('repeats',len(ids),'overhead',len(extra),flush=True)
with open('model.qpr9','rb') as f,open('model.qpr10','wb') as out,ThreadPoolExecutor(5) as pool:
 assert f.read(4)==b'QPR9'
 tab=framed(f);weights=np.frombuffer(zlib.decompress(tab),'<i2')
 assert f.read(len(header))==header
 out.write(b'QPRX'+extra+frame(tab)+header)
 for t in tasks[:196]:
  data=framed(f);out.write(frame(data)+f.read(len(t[8])))
 def recode(t):
  if np.any(copies[t[1]:t[2]]>=0):return pack(t)
 for t,repacked in zip(tasks[196:],pool.map(recode,tasks[196:])):
  orig=frame(framed(f))+f.read(len(t[8]))
  print(t[1],(copies[t[1]:t[2]]>=0).sum(),len(orig)-len(repacked or orig),flush=True)
  out.write(repacked or orig)
 assert not f.read(1)
print('size',Path('model.qpr10').stat().st_size)
