from common import *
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
