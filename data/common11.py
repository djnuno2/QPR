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

