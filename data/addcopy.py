from pathlib import Path
s=Path('codec.cpp').read_text().replace('double*diag){','double*diag,const int*copy){').replace(' // RLS',''' if(copy && copy[i]>=0){
  if(dec==1){
   assert(copy[i]<start+i);
   memcpy(row,data+long(copy[i])*m,m*sizeof(B));
  }
  continue;
 }
 // RLS''')
Path('copy.cpp').write_text(s)
for file in ['common','decode']:
 s=Path(file+'.py').read_text().replace('codec.so','copy.so').replace('ct.c_void_p]\nlib.run','ct.c_void_p,ct.c_void_p]\nlib.run').replace('diag=None):','diag=None,copy=None):').replace('diag.ctypes.data if diag is not None else None)','diag.ctypes.data if diag is not None else None,copy.ctypes.data if copy is not None else None)')
 if file=='decode':
  s=s.replace('QPR9','QPRX').replace('packet=0','''packet=0
copies=np.full(151936,-1,'<i4')
pairs=np.frombuffer(zlib.decompress(framed(f)),'<i4').reshape(-1,2)
assert np.all((pairs[:,0]<len(copies))&(pairs[:,0]>pairs[:,1])&(pairs[:,1]>=0))
copies[pairs[:,0]]=pairs[:,1]''').replace('diag=np.zeros(14))','diag=np.zeros(14),copy=copies[b:b+nr] if role==7 else None)')
 Path(file+'10.py').write_text(s)
