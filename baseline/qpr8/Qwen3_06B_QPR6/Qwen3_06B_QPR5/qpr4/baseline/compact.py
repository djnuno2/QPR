from pathlib import Path
import zlib,struct,lzma
from collections import defaultdict
rows=[x.split() for x in open('measurements.txt') if x.split()[0]!='extra']
byname={k+b:int(n)//1024 for k,b,n,*_ in rows}
parts=[bytearray() for _ in range(8)]
sizes=[]
def read(f):return f.read(int.from_bytes(f.read(4),'little'))
def frame(d):return struct.pack('<I',len(d))+d
with open('model.qpr3','rb') as f,open('streams','wb') as out:
 f.read(8);z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(0)
 header=f.read(end)
 # recover packet order from the original directory layout
 from fit import tasks
 for keys,b,e,_ in tasks():
  n=e-b;assert n==byname[keys[-1]+str(b)]
  pkt=read(f);m=int.from_bytes(pkt[12:16],'little')
  d=zlib.decompress(pkt[16:16+m]);r=d[1024+3*n:]
  streams=[pkt[:12],d[:1024],d[1024:1024+2*n:2],d[1025:1024+2*n:2],d[1024+2*n:1024+3*n],r[::3],r[1::3],r[2::3]]
  for buf,s in zip(parts,streams):buf.extend(s)
  out.write(frame(pkt[16+m:]))
 assert not f.read(1)
raw=b''.join(frame(s) for s in parts)
packed=lzma.compress(raw,preset=6)
with open('model.qpc','wb') as out:
 out.write(b'QPC3'+frame(packed)+header[4:])
 with open('streams','rb') as f:
  import shutil
  shutil.copyfileobj(f,out)
print(len(raw),len(packed),Path('model.qpr3').stat().st_size,Path('model.qpc').stat().st_size)
