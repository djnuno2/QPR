import io,lzma,struct,sys,numpy as np
def frame(a):return struct.pack('<I',len(a))+a
def read(f):return f.read(int.from_bytes(f.read(4),'little'))
def load(path):
 with open(path,'rb') as f:
  assert f.read(4)==b'QPS6'
  z=read(f);s=io.BytesIO(lzma.decompress(z))
  parts=[read(s) for _ in range(7)]
  assert not s.read(1)
 return z,parts
if __name__=='__main__':
 from collections import Counter
 z,p=load(sys.argv[1])
 print(len(z),[len(x) for x in p],len(lzma.compress(b''.join(map(frame,p[:5])))))
 cnt=np.frombuffer(p[4],'B');refs=np.frombuffer(p[5],'B').astype('u2')+np.frombuffer(p[6],'B').astype('u2')*256
 print(Counter(cnt));print(Counter(refs).most_common(25))
 for k in range(0,7):
  mask=np.repeat(np.arange(len(cnt)),cnt)
  a=np.cumsum(cnt)-cnt
  v=refs[(np.arange(len(refs))-a[mask])==k]
  print(k,len(v),Counter(v).most_common(6))
