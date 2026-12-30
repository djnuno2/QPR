from common import *
from fit import *
from pathlib import Path
srcfile=Path(sys.argv[1])
root=Path('output')
root.mkdir(exist_ok=True)
def ident(t):return t[0][-1]+str(t[1])
with srcfile.open('rb') as f:
 assert f.read(4)==b'QPR2'
 f.read(4);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(0)
 header=b'QPR3'+f.read(end)[4:]
 offsets={}
 for t in tasks():
  length=int.from_bytes(f.read(4),'little')
  offsets[ident(t)]=(f.tell(),length)
  f.seek(length,1)
 assert f.tell()==srcfile.stat().st_size
def run(t):
 keys,b,e,old=t;n=e-b;x=src(keys,b,e);start=len(x)-n
 pos,length=offsets[ident(t)]
 with srcfile.open('rb') as f:
  f.seek(pos);meta=f.read(4);meta+=f.read(int.from_bytes(meta,'little'))
 cost=code(meta,x,start,n,2)
 allctx=cost.argmin(1).astype('B')
 per=np.full(12,cost.sum(0).argmin(),'B')
 sizes=[]
 for ch in [np.zeros(12,'B'),per,allctx]:
  packet=code(meta,x,start,n,0,ch)
  sizes.append(len(packet)+4)
 pkt=allctx.tobytes()+packet
 (root/ident(t)).write_bytes(struct.pack('<I',len(pkt))+pkt)
 print(keys[-1],b,n*1024,length+4,sizes[0],sizes[1]+1,sizes[2]+12,int(per[0]),allctx.tobytes().hex(),flush=True)
with ThreadPoolExecutor(5) as pool:list(pool.map(run,tasks()))
with open('model.qpr3','wb') as f:
 f.write(header)
 for t in tasks():f.write((root/ident(t)).read_bytes())
print('extra',0,65536,*([len(header)]*4),0,'-')
