import numpy as np, json, hashlib, sys, struct, zlib, ctypes as ct, os
def blocks():
 yield ['model.embed_tokens.weight']
 for i in range(28):
  for names in [['mlp.up','mlp.down','mlp.gate'],['self_attn.k','self_attn.q'],['self_attn.v','self_attn.o']]:
   yield [f'model.layers.{i}.{n}_proj.weight' for n in names]
lib=ct.CDLL('./codec.so');lib.init()
lib.run.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]+[ct.c_void_p]*5+[ct.c_long,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_int]
lib.run.restype=ct.c_long
dt=np.dtype([('i','<u2'),('w','i1')])
def code(pkt,x,start,n,dec,choice=None,adj=None,kind=0):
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
 length=lib.run(dec,x.ctypes.data,start,n,m,c.ctypes.data,s.ctypes.data,cnt.ctypes.data,refs.ctypes.data,buf.ctypes.data,buf.size,choice.ctypes.data,cost.ctypes.data,adj.ctypes.data if adj is not None else None,kind)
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

import io,lzma
def frame(a):return struct.pack('<I',len(a))+a
def framed(f):return f.read(int.from_bytes(f.read(4),'little'))
def search(x,start,n,c,p):
 # Only prefix columns and earlier rows are eligible. Integer dot products
 # remain exactly representable in float32 even for 128 * 255**2.
 y=(x[max(0,start-16384):start+n,:p].astype('u4')<<16).view('f4')
 y/=np.exp2(np.frombuffer(c,'b',p).astype('f')/16)
 y/=np.sqrt((y*y).sum(1,keepdims=True)+1e-30)
 y=np.rint(y*512).clip(-255,255)
 base=len(y)-n
 idx=np.zeros(n,'<u2')
 for t in range(base,len(y),256):
  stop=min(t+256,len(y))
  dots=np.abs(y[t:stop]@y[:stop].T)
  dots[:,t:]=np.tril(dots[:,t:],-1)
  best=dots.argmax(1)
  val=dots[np.arange(stop-t),best]
  threshold=.47 if p==64 else .35
  idx[t-base:stop-base]=np.where(val>threshold*512**2,np.arange(t,stop)-best,0)
 return idx
def runpart(x,start,n,c,scales,ch,adj,p,idx,stream=None):
 cnt=(idx>0).astype('B')
 refs=np.zeros(cnt.sum(),dt);refs['i']=idx[cnt>0]
 meta=frame(zlib.compress(c+scales+cnt.tobytes()+refs.tobytes(),0))
 if stream is None:return code(meta,x,start,n,0,ch,adj,p)[len(meta):]
 code(ch.tobytes()+meta+stream,x,start,n,1,adj=adj,kind=p)
f=open(sys.argv[1],'rb')
import io,lzma
def framed(file):return file.read(int.from_bytes(file.read(4),'little'))
magic=f.read(4)
assert magic==b'QPR7'
if magic==b'QPR7':
 aux=io.BytesIO(lzma.decompress(framed(f)))
 prefix_len=f.read(1)[0];assert prefix_len in (64,128)
 streams=[io.BytesIO(framed(aux)) for _ in range(4)]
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
p=prefix_len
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
   if magic==b'QPR7':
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
    split=int.from_bytes(pkt[:4],'little')
    ch=np.frombuffer(ch,'B')
    runpart(x,start+b,nr,c,scales,ch,adj,-p,np.zeros(nr,'u2'),pkt[4:4+split])
    idx=search(x,start+b,nr,c,p)
    runpart(x,start+b,nr,c,scales,ch,adj,p,idx,pkt[4+split:])
   if magic==b'QPR7' and mode in (1,2,3):
    x[start+b+perm.astype(int)]=x[start+b:start+b+nr].copy()
  a=x[start:start+n]
  recon[k]=np.ascontiguousarray(a.T) if 'down_proj' in k or 'o_proj' in k else a
  start+=n
assert not f.read(1)
if magic==b'QPR7':assert not any(t.read(1) for t in streams)
recon['lm_head.weight']=recon['model.embed_tokens.weight']
for i,(h,d) in enumerate(heads):
 path=f'model-{3-i:05d}-of-00003.safetensors'
 sha=hashlib.sha256()
 with open(path if '--write' in sys.argv else os.devnull,'xb' if '--write' in sys.argv else 'wb') as out:
  out.write(h);sha.update(h)
  for k in sorted(d,key=lambda k:d[k]['data_offsets'][0]):
   sha.update(recon[k]);out.write(recon[k])
 print(path,sha.hexdigest())
