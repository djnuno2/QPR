from fit import *
def graph(task):
 keys,b,e,_=task;k=keys[-1]
 x=(src(keys,b,e).astype('u4')<<16).view('f4')
 x/=np.sqrt((x*x).mean(1,keepdims=True)+1e-30)
 c=np.clip(np.rint(8*np.log2((x[b-e:]**2).mean(0)+1e-30)),-100,100).astype('b')
 x/=np.exp2(c.astype('f')/16)
 x/=np.sqrt((x*x).sum(1,keepdims=True)+1e-30)
 n=e-b;start=len(x)-n;ids=[];vals=[]
 for t in range(start,len(x),256):
  stop=min(t+256,len(x))
  a=abs(x[t:stop]@x.T)
  a[np.arange(stop-t),np.arange(t,stop)]=0
  top=np.argpartition(a,-64,axis=1)[:,-64:]
  ids.append(top.astype('u2'));vals.append(np.take_along_axis(a,top,axis=1))
 np.savez('cand/'+k+str(b),c=c,ids=np.vstack(ids),v=np.vstack(vals))
 print(k,b,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as t:list(t.map(graph,tasks()))
