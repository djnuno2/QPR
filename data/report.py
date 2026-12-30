from pathlib import Path
import numpy as np,csv
N=596049920
base=769332832
with open('results.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['format','bytes','bits_per_weight','saved_bytes_vs_QPR8','percent_saved_vs_QPR8'])
 for name in ['QPR8','without.qpr9','model.qpr9','model.qpr10','model.qpr11']:
  n=base if name=='QPR8' else Path(name).stat().st_size
  w.writerow([name,n,8*n/N,base-n,(base-n)*100/base])
print(Path('results.csv').read_text())
def packets(name):
 rows={int(r[0]):r for r in map(str.split,open(name)) if r and r[0].isdigit()}
 assert len(rows)==215
 return rows
a,b=packets('run.log'),packets('without.log')
with open('contexts.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['range','payload_saved_vs_QPR8','payload_saved_without_history','history_extra_bytes','history_extra_test_bits'])
 for tag,l,h in [('layers',0,196),('embedding_first_15',196,211),('embedding_last_4',211,215)]:
  def measure(r):
   return sum(int(r[i][3]) for i in range(l,h)),sum(sum(map(float,r[i][11:])) for i in range(l,h))
  x,u=measure(a);y,v=measure(b)
  w.writerow([tag,x,y,x-y,u-v])
print(Path('contexts.csv').read_text())
for name in ["decoded_control.txt","decoded.txt",'decoded10.txt','decoded11.txt']:assert Path(name).read_bytes()==Path('original.sha256').read_bytes()
