import glob,json,numpy as np,hashlib
D={};H=[]
for p in sorted(glob.glob('project_sources/*safetensors')):
 f=open(p,'rb');h=f.read(8);h+=f.read(int.from_bytes(h,'little'));H.append(h);d=json.loads(h[8:]);d.pop('__metadata__')
 for k,v in d.items():
  assert v['dtype']=='BF16'
  D[k]=np.memmap(p,'<u2','r',len(h)+v['data_offsets'][0],tuple(v['shape']))
if __name__=='__main__':
 print(sum(a.size for a in D.values()),sum(map(len,H)))
 for k in ['lm_head.weight','model.embed_tokens.weight']:print(k,hashlib.sha256(D[k]).hexdigest())
 print([k for k in D if '.0.' in k])
