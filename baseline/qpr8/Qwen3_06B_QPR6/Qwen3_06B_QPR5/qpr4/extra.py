from combine import measure,tasks
import lzma,numpy as np
from pathlib import Path
lines=[line.split() for line in open('packet_sizes.tsv')]
cost=np.array([r[3:8] for r in lines],int)
print('QPR3 plus order options',measure(cost[:,:4].argmin(1).tolist()))
print('QPR3 plus reverse',measure(cost[:,:2].argmin(1).tolist()))
print('control plus order options',measure((cost[:,1:].argmin(1)+1).tolist()))
for mode in [2,3]:
 side=b''.join(Path('variants/'+str(mode)+'_'+keys[-1]+str(b)).read_bytes()[:(e-b)*(2 if mode==2 else 1)//(1 if mode==2 else 4)] for keys,b,e,_ in tasks())
 print(mode,'side',len(side),'xz',len(lzma.compress(side)))
for typ in ['proj','embed']:
 r=cost[[typ in v[0] for v in lines]]
 print(typ,'packet counts 0,1,2,3,4',np.bincount(r.argmin(1),minlength=5),'packet difference vs QPR3',r.min(1).sum()-r[:,0].sum())
