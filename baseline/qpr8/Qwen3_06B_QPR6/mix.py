from pathlib import Path
import struct,zlib,sys
def frame(a):return struct.pack('<I',len(a))+a
def read(f):return f.read(int.from_bytes(f.read(4),'little'))
def head(f):
 assert f.read(4)==b'QPS6'
 meta=read(f);kind=f.read(1);pos=f.tell();f.read(4)
 z=zlib.decompressobj();z.decompress(f.read(200000));assert z.eof
 end=f.tell()-len(z.unused_data);f.seek(pos)
 return meta,f.read(end-pos)
rows={(k,int(b)):(int(v),int(w),int(s)) for k,b,n,l,o,v,w,s in [line.split() for line in open('measures.txt').readlines()[1:]]}
assert len(rows)==215
from fit import tasks
with open('zero.qps6','rb') as a,open('sign.qps6','rb') as b,open('mix.qps6','wb') as out:
 meta,tail=head(a);assert (meta,tail)==head(b)
 out.write(b'QPS6'+frame(meta)+bytes([2])+tail)
 for keys,start,stop,_ in tasks():
  v,w,s=rows[keys[-1],start];p=read(a);q=read(b);signs=b.read(s)
  assert len(p)+4==v and len(q)+4+s==w
  if w<v:
   out.write(frame(b'\1'+q)+signs)
  else:out.write(frame(b'\0'+p))
 assert not a.read(1) and not b.read(1)
n=Path('mix.qps6').stat().st_size
print(n,8*n/596049920,769888989-n,sum(w<v for v,w,s in rows.values()))
