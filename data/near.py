from fit import *
import lzma,struct
x=matrix('model.embed_tokens.weight')
# Select two prototype rows from the observed clusters. Send both inside the archive.
refs=x[[131072+7308,147456+4224]].copy()
matches=np.stack([(x==ref).sum(1) for ref in refs],axis=1)
idx=np.flatnonzero(matches.max(1)>=512).astype('<i4')
group=np.argmax(matches[idx],axis=1).astype('B')
delta=(x[idx]-refs[group]).view('<i2').astype('i4')
z=((delta<<1)^(delta>>31)).astype('<u2')
def pack(b):return struct.pack('<I',len(b))+b
def blob(k):
 arr=[z,z.T][k%2].copy()
 if k>=2:arr=arr.view('B').reshape(-1,2).T
 return lzma.compress(struct.pack('<IB',len(idx),k)+refs.tobytes()+idx.tobytes()+group.tobytes()+arr.tobytes())
variants=[blob(k) for k in range(4)]
print('selected',len(idx),np.bincount(group),'sizes',list(map(len,variants)))
print('exactly equal to template',sum(matches.max(1)==1024))
print('different weights',np.count_nonzero(z),'of',z.size)
print('absolute differences 1..5, >5',np.histogram(abs(delta[delta!=0]),[1,2,3,4,5,6,65536])[0])
open('near.bin','wb').write(pack(min(variants,key=len)))
