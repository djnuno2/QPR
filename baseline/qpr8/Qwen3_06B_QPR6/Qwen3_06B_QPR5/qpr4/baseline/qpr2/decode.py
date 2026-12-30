import numpy as np, json, hashlib, sys, struct, zlib, ctypes as ct, os
def blocks():
 yield ['model.embed_tokens.weight']
 for i in range(28):
  for names in [['mlp.up','mlp.down','mlp.gate'],['self_attn.k','self_attn.q'],['self_attn.v','self_attn.o']]:
   yield [f'model.layers.{i}.{n}_proj.weight' for n in names]
lib=ct.CDLL('./codec.so');lib.init()
lib.run.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]+[ct.c_void_p]*5+[ct.c_long]
lib.run.restype=ct.c_long
dt=np.dtype([('i','<u2'),('w','i1')])
def code(pkt,x,start,n,dec):
 m=x.shape[1];size=struct.unpack('<I',pkt[:4])[0]+4
 meta=zlib.decompress(pkt[4:size])
 c=np.frombuffer(meta,'b',m);s=np.frombuffer(meta,'<i2',n,m);cnt=np.frombuffer(meta,'B',n,m+2*n)
 refs=np.zeros((n,16),dt);refs[np.arange(16)<cnt[:,None]]=np.frombuffer(meta,dt,offset=m+3*n)
 assert np.all((refs["i"]>0)==(np.arange(16)<cnt[:,None])) and np.all(refs["i"]<=start+np.arange(n)[:,None])
 buf=np.frombuffer(pkt,'<u4',offset=size) if dec else np.empty(n*m*2+10,'<u4')
 length=lib.run(dec,x.ctypes.data,start,n,m,c.ctypes.data,s.ctypes.data,cnt.ctypes.data,refs.ctypes.data,buf.ctypes.data,buf.size)
 if not dec:return pkt+buf[:length].tobytes()
f=open(sys.argv[1],'rb')
assert f.read(4)==b'QPR2'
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
   code(pkt,x,start+b,min(n-b,8192),1)
  a=x[start:start+n]
  recon[k]=np.ascontiguousarray(a.T) if 'down_proj' in k or 'o_proj' in k else a
  start+=n
assert not f.read(1)
recon['lm_head.weight']=recon['model.embed_tokens.weight']
for i,(h,d) in enumerate(heads):
 path=f'model-{3-i:05d}-of-00003.safetensors'
 sha=hashlib.sha256()
 with open(path if '--write' in sys.argv else os.devnull,'xb' if '--write' in sys.argv else 'wb') as out:
  out.write(h);sha.update(h)
  for k in sorted(d,key=lambda k:d[k]['data_offsets'][0]):
   sha.update(recon[k]);out.write(recon[k])
 print(path,sha.hexdigest())
