def unpack(f):
 import struct,lzma,numpy as np
 data=lzma.decompress(f.read(int.from_bytes(f.read(4),'little')))
 n,k=struct.unpack_from('<IB',data)
 refs=np.frombuffer(data,'<u2',2048,5).reshape(2,1024)
 idx=np.frombuffer(data,'<i4',n,4101)
 group=np.frombuffer(data,'B',n,4101+4*n)
 arr=np.frombuffer(data,'B',offset=4101+5*n)
 if k>=2:arr=arr.reshape(2,-1).T.copy()
 z=arr.ravel().view('<u2').astype('i4')
 if k%2:z=z.reshape(1024,n).T
 else:z=z.reshape(n,1024)
 return idx,(refs[group]+((z>>1)^-(z&1))).astype('<u2')
