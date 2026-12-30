from indices import *
from read import load
import sys,shutil
path=Path(sys.argv[1])
z,p=load(path)
base=lzma.compress(b''.join(map(frame,p[:5])))
refs=np.frombuffer(p[5],'B').astype('u2')+np.frombuffer(p[6],'B').astype('u2')*256
print('baseline',path.stat().st_size,len(z),len(base),len(z)-len(base),flush=True)
best=None
for mode in [0,1,2,3,4,5,6,7,8,10,12,13,14,15,16,18,20,21,22,23]:
 stream,stats=process(mode,p[4],refs)
 assert np.array_equal(refs,process(mode,p[4],stream=stream))
 np.savetxt(f'ranks{mode}.csv',stats,delimiter=',',fmt='%d')
 header=b'QPR8'+frame(base)+bytes([mode])+frame(stream)
 size=path.stat().st_size-len(z)-8+len(header)
 print(mode,len(stream),size,size*8/596049920,path.stat().st_size-size,stats[:,1].sum(),stats[:,1:17].sum(),stats[:,1:].sum(),flush=True)
 if best is None or size<best[0]:best=size,header,mode
with path.open('rb') as f,open('model.qpr8','wb') as out:
 f.seek(8+len(z));out.write(best[1]);shutil.copyfileobj(f,out)
print('winner',best[2])
