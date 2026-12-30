from scan import *
from concurrent.futures import ThreadPoolExecutor
import os
os.makedirs('fit',exist_ok=True)
def blocks():
 yield ['model.embed_tokens.weight']
 for i in range(28):
  for names in [['mlp.up','mlp.down','mlp.gate'],['self_attn.k','self_attn.q'],['self_attn.v','self_attn.o']]:
   yield [f'model.layers.{i}.{n}_proj.weight' for n in names]
def matrix(k):
 a=D[k]
 return a.T if 'down_proj' in k or 'o_proj' in k else a
def tasks():
 groups=list(blocks())
 for j,g in enumerate(groups[1:]):
  old=groups[j-2] if j>=3 else []
  for l,k in enumerate(g):yield old+g[:l+1],0,len(matrix(k)),sum(len(matrix(t)) for t in old)
 for b in range(0,151936,8192):yield groups[0],b,min(151936,b+8192),0
def src(keys,b,e):
 return np.vstack([matrix(t) for t in keys[:-1]]+[matrix(keys[-1])[max(0,b-16384):e]])
def search(task):
 keys,b,e,_=task;k=keys[-1]
 x=(src(keys,b,e).astype('u4')<<16).view('f4')
 x/=np.sqrt((x*x).mean(1,keepdims=True)+1e-30)
 c=np.clip(np.rint(8*np.log2((x[b-e:]**2).mean(0)+1e-30)),-100,100).astype('b')
 x/=np.exp2(c.astype('f')/16)
 x/=np.sqrt((x*x).sum(1,keepdims=True)+1e-30)
 ids=[]
 for t in range(len(x)-(e-b),len(x),256):
  stop=min(t+256,len(x))
  a=abs(x[t:stop]@x[:stop].T)
  a[:,t:]=np.tril(a[:,t:],-1)
  top=np.argpartition(a,-32,axis=1)[:,-32:]
  dist=np.arange(t,stop)[:,None]-top
  dist[np.take_along_axis(a,top,axis=1)<.06]=0
  ids.append(np.maximum(0,dist))
 np.savez('fit/'+k+str(b),c=c,ids=np.vstack(ids).astype('u2'))
 print(k,b,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as t:list(t.map(search,tasks()))
