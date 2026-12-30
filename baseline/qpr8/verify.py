from indices import *
from read import load
import sys
old,expected=load(sys.argv[1])
with open(sys.argv[1],'rb') as f,open('model.qpr8','rb') as g:
 assert g.read(4)==b'QPR8'
 aux=io.BytesIO(lzma.decompress(read(g)))
 parts=[read(aux) for _ in range(5)]
 method=g.read(1)[0]
 ranks=read(g)
 refs=process(method,parts[4],stream=ranks)
 parts.extend([refs.astype('B').tobytes(),(refs>>8).astype('B').tobytes()])
 assert parts==expected
 f.seek(8+len(old))
 while True:
  block=f.read(1048576)
  assert block==g.read(1048576)
  if not block:break
print('Seven metadata streams and all payload bytes match QPR6')
