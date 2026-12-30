"""Rechnet die Vorlagenauswahl und die Bytebilanz nach."""
import sys, hashlib, json, csv, lzma, struct
from pathlib import Path
import numpy as np
root=Path(sys.argv[1])
tensors={}
for line in Path('data/original.sha256').read_text().splitlines():
    name,sha=line.split()
    path,=root.glob('*'+name)
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==sha
        f.seek(0)
        h=json.loads(f.read(int.from_bytes(f.read(8),'little')))
        h.pop('__metadata__')
        for k,v in h.items():
            assert v['dtype']=='BF16'
            tensors[k]=np.memmap(path,'<u2','r',f.tell()+v['data_offsets'][0],tuple(v['shape']))
x=tensors['model.embed_tokens.weight']
assert np.array_equal(x,tensors.pop('lm_head.weight'))
N=sum(t.size for t in tensors.values())
print('N',N,'Tensoren',len(tensors))
refs=x[[138380,151680]]
hits=np.stack([(x==r).sum(1) for r in refs],axis=1)
for cut in (256,512,640,768,896,1024):
    print(cut,int((hits.max(1)>=cut).sum()))
ids=np.flatnonzero(hits.max(1)>=512).astype('<i4')
g=hits[ids].argmax(1).astype('B')
d=(x[ids]-refs[g]).view('<i2').astype('i4')
z=((d<<1)^(d>>31)).astype('<u2')
assert np.array_equal((refs[g]+((z>>1).astype('i4')^-(z.astype('i4')&1))).astype('<u2'),x[ids])
print('ungleich',np.count_nonzero(d),'Abstand 1',np.sum(abs(d)==1))
print('Beispiel',hex(refs[0,11]),hex(x[123806,11]))
for k in range(4):
    a=[z,z.T][k%2].copy()
    if k>=2:a=a.view('B').reshape(-1,2).T
    body=struct.pack('<IB',len(ids),k)+refs.tobytes()+ids.tobytes()+g.tobytes()+a.tobytes()
    print('Layout',k,len(lzma.compress(body)))
r=list(csv.DictReader(open('data/results.csv')))
size=[int(row['bytes']) for row in r]
assert size[2]-sum(int(l.split()[2]) for l in open('data/near.log') if l[0].isdigit())+373800==size[4]
for s in size:print(s,8*s/N)
