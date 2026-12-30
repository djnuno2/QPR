from pathlib import Path
s=Path('copy.cpp').read_text().replace(' if(copy && copy[i]>=0){',' if(copy && copy[i]==-2)continue;\n if(copy && copy[i]>=0){')
Path('near.cpp').write_text(s)
Path('common11.py').write_text(Path('common10.py').read_text().replace('copy.so','near.so'))
s=Path('decode10.py').read_text().replace('copy.so','near.so').replace('QPRX','QPRY')
a=s.index('copies=');b=s.index('weights=np.frombuffer',a)
s=s[:a]+'''from unpack import unpack
idx,values=unpack(f)
copies=np.full(151936,-1,'<i4')
copies[idx]=-2
'''+s[b:]
s=s.replace('   code(pkt,x,start+b','''   if role==7:
    mask=(idx>=b)&(idx<b+nr)
    rows=idx[mask]-b
    x[b+np.argsort(perm)[rows]]=values[mask]
    selected=copies[b:b+nr][perm].copy()
   code(pkt,x,start+b''').replace('copy=copies[b:b+nr] if','copy=selected if')
Path('decode11.py').write_text(s)
s=Path('copyrun.py').read_text().replace('common10','common11').replace('QPRX','QPRY').replace('model.qpr10','model.qpr11')
a=s.index('for keys,b,e,old,perm,*_');b=s.index("with open('model.qpr9'",a)
s=s[:a]+'''from unpack import unpack
with open('near.bin','rb') as g:ids,values=unpack(g)
assert np.array_equal(embedding[ids],values)
copies[ids]=-2
extra=Path('near.bin').read_bytes()
print('selected',len(ids),'overhead',len(extra),flush=True)
'''+s[b:]
s=s.replace('np.zeros(14),copies[b:e])','np.zeros(14),copies[b:e][perm].copy())').replace(']]>=0',']]==-2')
Path('nearrun.py').write_text(s)
