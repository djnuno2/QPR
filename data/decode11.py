import numpy as np, json, hashlib, sys, struct, zlib, ctypes as ct, os
def blocks():
 yield ['model.embed_tokens.weight']
 for i in range(28):
  for names in [['mlp.up','mlp.down','mlp.gate'],['self_attn.k','self_attn.q'],['self_attn.v','self_attn.o']]:
   yield [f'model.layers.{i}.{n}_proj.weight' for n in names]
lib=ct.CDLL('./near.so');lib.init()
lib.run.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]+[ct.c_void_p]*5+[ct.c_long,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p]
lib.run.restype=ct.c_long
dt=np.dtype([('i','<u2'),('w','i1')])
def code(pkt,x,start,n,dec,choice=None,adj=None,kind=0,past=None,weights=None,role=0,diag=None,copy=None):
 if dec==1:
  choice=np.frombuffer(pkt,'B',12)
  pkt=pkt[12:]
 if choice is None:choice=np.zeros(12,'B')
 cost=np.zeros((12,7),'d')
 m=x.shape[1];size=struct.unpack('<I',pkt[:4])[0]+4
 meta=zlib.decompress(pkt[4:size])
 c=np.frombuffer(meta,'b',m);s=np.frombuffer(meta,'<i2',n,m);cnt=np.frombuffer(meta,'B',n,m+2*n)
 refs=np.zeros((n,16),dt);refs[np.arange(16)<cnt[:,None]]=np.frombuffer(meta,dt,offset=m+3*n)
 assert np.all((refs["i"]>0)==(np.arange(16)<cnt[:,None])) and np.all(refs["i"]<=start+np.arange(n)[:,None])
 buf=np.frombuffer(pkt,'<u4',offset=size) if dec==1 else np.empty(n*m*2+10,'<u4')
 length=lib.run(dec,x.ctypes.data,start,n,m,c.ctypes.data,s.ctypes.data,cnt.ctypes.data,refs.ctypes.data,buf.ctypes.data,buf.size,choice.ctypes.data,cost.ctypes.data,adj.ctypes.data if adj is not None else None,kind,past.ctypes.data if past is not None else None,weights.ctypes.data if weights is not None else None,role,diag.ctypes.data if diag is not None else None,copy.ctypes.data if copy is not None else None)
 if dec==2:return cost
 if not dec:return pkt+buf[:length].tobytes()

def reconstruct(blob,n):
 k=blob[0]
 if not k:return None
 w=np.frombuffer(blob,'<f4',k,1)
 signs=np.unpackbits(np.frombuffer(blob,'B',offset=1+4*k)).reshape(k,n+1024).astype('f')*2-1
 # Use a fixed sum order for identical reconstruction across thread counts.
 out=np.zeros((n,1024),'f')
 for v,a in zip(signs,w):
  out+=(v[:n,None]*a)*v[None,n:]
 return out
def expand(blob,n):
 if blob[0]<128:return reconstruct(blob,n)
 k=blob[0]-128
 w=np.frombuffer(blob,'<f4',k,1)
 data=zlib.decompress(blob[1+4*k:])
 masks=np.unpackbits(np.frombuffer(data,'B',k*(n+1024)//8)).reshape(k,n+1024)
 signs=np.unpackbits(np.frombuffer(data,'B',offset=masks.size//8))
 vals=np.zeros_like(masks,dtype='f')
 vals[masks!=0]=2*signs[:int(masks.sum())].astype('f')-1
 out=np.zeros((n,1024),'f')
 for v,a in zip(vals,w):out+=(v[:n,None]*a)*v[None,n:]
 return out

f=open(sys.argv[1],'rb')
import io,lzma
def framed(file):return file.read(int.from_bytes(file.read(4),'little'))
magic=f.read(4)
assert magic==b'QPRY'
packet=0
from unpack import unpack
idx,values=unpack(f)
copies=np.full(151936,-1,'<i4')
copies[idx]=-2
weights=np.frombuffer(zlib.decompress(framed(f)),'<i2')
assert weights.size==2101
if magic==b'QPRY':
 aux=io.BytesIO(lzma.decompress(framed(f)))
 kind=f.read(1)[0]
 from indices import process
 parts=[framed(aux) for _ in range(5)]
 method=kind
 ranks=framed(f)
 kind=f.read(1)[0]
 refs=process(method,parts[4],stream=ranks)
 parts.extend([refs.astype('B').tobytes(),(refs>>8).astype('B').tobytes()])
 streams=[io.BytesIO(p) for p in parts]
 assert not aux.read(1)
raw_size=int.from_bytes(f.read(4),"little")
de=zlib.decompressobj()
payload=de.decompress(f.read(200000))
assert de.eof
f.seek(-len(de.unused_data),1)
heads=[];D={};p=0
for _ in range(3):
 h=payload[p:p+8+int.from_bytes(payload[p:p+8],'little')];p+=len(h)
 d=json.loads(h[8:]);d.pop('__metadata__');heads.append((h,d));D.update(d)
recon={}
for k,v in D.items():
 if len(v['shape'])==1:
  recon[k]=np.frombuffer(payload,'<u2',v['shape'][0],p);p+=recon[k].nbytes
assert p==len(payload)
groups=list(blocks())
for keys in groups[1:]+groups[:1]:
 ns=[np.prod(D[k]['shape'])//1024 for k in keys]
 old=[]
 if 'embed' not in keys[0] and '.0.' not in keys[0]:
  layer=int(keys[0].split('.')[2])
  for k in keys:
   a=recon[k.replace(f'.{layer}.',f'.{layer-1}.')]
   old.append(a.T if 'down_proj' in k or 'o_proj' in k else a)
 start=sum(map(len,old))
 x=np.zeros((start+sum(ns),1024),'<u2')
 if old:x[:start]=np.vstack(old)
 for n,k in zip(ns,keys):
  for b in range(0,n,8192):
   pkt=f.read(int.from_bytes(f.read(4),'little'))
   if kind==2:local=pkt[0];pkt=pkt[1:]
   else:local=kind
   if magic==b'QPRY':
    nr=min(n-b,8192)
    length=int.from_bytes(pkt[:4],"little");pkt=pkt[4:]
    adj=expand(pkt[:length],nr)
    pkt=pkt[length:]
    mode=pkt[0];pkt=pkt[1:]
    assert mode in range(5)
    perm=np.arange(nr)
    if mode==1:perm=perm[::-1]
    if mode==2:
     perm=np.frombuffer(pkt,'<u2',nr);pkt=pkt[2*nr:]
    if mode==3:
     bits=np.unpackbits(np.frombuffer(pkt,'B',nr//4)).reshape(nr,2)
     perm=np.argsort(2*bits[:,0]+bits[:,1],kind='stable');pkt=pkt[nr//4:]
    assert np.array_equal(np.sort(perm),np.arange(nr))
    ch=streams[0].read(12);c=streams[1].read(1024)
    scales=bytearray(nr*2)
    for h in range(2):scales[h::2]=streams[h+2].read(nr)
    count=streams[4].read(nr);l=sum(count)
    refs=bytearray(l*3)
    for h in range(2):refs[h::3]=streams[h+5].read(l)
    if local:refs[2::3]=np.where(np.unpackbits(np.frombuffer(f.read((l+7)//8),"B"))[:l],255,1).astype("B").tobytes()
    meta=zlib.compress(c+scales+count+refs,0)
    pkt=ch+struct.pack('<I',len(meta))+meta+pkt
   role=packet%7 if packet<196 else 7
   past=np.ascontiguousarray(old[keys.index(k)][perm]) if old else None
   if role==7:
    mask=(idx>=b)&(idx<b+nr)
    rows=idx[mask]-b
    x[b+np.argsort(perm)[rows]]=values[mask]
    selected=copies[b:b+nr][perm].copy()
   code(pkt,x,start+b,min(n-b,8192),1,adj=adj,kind=local,past=past,weights=weights,role=role,diag=np.zeros(14),copy=selected if role==7 else None)
   packet+=1
   if magic==b'QPRY' and mode in (1,2,3):
    x[start+b+perm.astype(int)]=x[start+b:start+b+nr].copy()
  a=x[start:start+n]
  recon[k]=np.ascontiguousarray(a.T) if 'down_proj' in k or 'o_proj' in k else a.copy()
  start+=n
assert not f.read(1)
if magic==b'QPRY':assert not any(t.read(1) for t in streams)
recon['lm_head.weight']=recon['model.embed_tokens.weight']
for i,(h,d) in enumerate(heads):
 path=f'model-{3-i:05d}-of-00003.safetensors'
 sha=hashlib.sha256()
 with open(path if '--write' in sys.argv else os.devnull,'xb' if '--write' in sys.argv else 'wb') as out:
  out.write(h);sha.update(h)
  for k in sorted(d,key=lambda k:d[k]['data_offsets'][0]):
   sha.update(recon[k]);out.write(recon[k])
 print(path,sha.hexdigest())
