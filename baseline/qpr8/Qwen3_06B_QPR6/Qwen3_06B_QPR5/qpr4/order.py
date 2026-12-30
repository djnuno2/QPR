from common import *
from fit import *
from pathlib import Path
import time
plan=ct.CDLL('./order.so').plan
plan.argtypes=[ct.c_int]*2+[ct.c_void_p]*4
plan.restype=None
op=ct.CDLL('./omp.so').selectrows
op.argtypes=[ct.c_int]+[ct.c_void_p]*3
op.restype=None
root=Path('variants');root.mkdir(exist_ok=True)
def variant(raw,c,pool,n):
 x=(raw.astype('u4')<<16).view('f4')/np.exp2(c.astype('f')/16)
 start=len(x)-n
 norms=np.sqrt((x*x).sum(1)+1e-30)
 x/=norms[:,None]
 ids=np.zeros((n,16),'u2')
 op(n,x[start:].ctypes.data,pool.ctypes.data,ids.ctypes.data)
 cnt=(ids>0).sum(1)
 assert np.all((ids>0)==(np.arange(16)<cnt[:,None])) and np.all(ids<=start+np.arange(n)[:,None])
 refs=np.zeros((n,16),dt);refs['i']=ids
 for limit in (16,):
  residual=x[start:].copy()
  for l in range(1,limit+1):
   rows=np.where(np.minimum(cnt,limit)==l)[0]
   for off in range(0,len(rows),256):
    r=rows[off:off+256];ii=start+r
    ix=ii[:,None]-ids[r,:l]
    z=x[ix]
    G=z@z.transpose(0,2,1)
    G[:,np.arange(l),np.arange(l)]+=.0002
    w=np.linalg.solve(G,z@x[ii,:,None])[:,:,0]
    ratio=norms[ii,None]/norms[ix]
    w*=ratio
    q=np.clip(np.rint(64+16*np.log2(abs(w)+1e-30)),1,127)*np.sign(w)
    refs['w'][r,:l]=q
    residual[r]-=((np.sign(q)*np.exp2((abs(q)-64)/16)/ratio)[:,None,:]@z)[:,0,:]
  residual*=norms[start:,None]
  rms=np.sqrt((residual**2).mean(1)+1e-30)
  delta=np.rint(8*np.log2(((residual/rms[:,None])**2).mean(0)+1e-30)).clip(-12,12).astype('b')
  cc=np.clip(c.astype(int)+delta,-100,100).astype('b')
  scale=np.clip(np.rint(8*np.log2(np.mean((residual/np.exp2((cc-c).astype('f')/16))**2,1)+1e-30)),-152,120).astype('<i2')
  count=np.minimum(cnt,limit).astype('B')
  mask=np.arange(16)<count[:,None]
  meta=zlib.compress(cc.tobytes()+scale.tobytes()+count.tobytes()+refs[mask].tobytes())
  m=struct.pack('<I',len(meta))+meta
  ch=code(m,raw,start,n,2).argmin(1).astype('B')
  return ch.tobytes()+code(m,raw,start,n,0,ch)
def trial(task):
 keys,b,e,_=task;k=keys[-1];tag=k+str(b);n=e-b
 p=Path('cand/'+tag+'.npz')
 while not p.exists():time.sleep(1)
 a=np.load(p);c=a['c'];ids=a['ids'];v=a['v']
 raw=src(keys,b,e);start=len(raw)-n
 order=np.empty(n,'i');levels=np.empty(n,'B')
 plan(n,start,ids.ctypes.data,v.ctypes.data,order.ctypes.data,levels.ctypes.data)
 assert np.array_equal(np.sort(order),np.arange(n))
 lev=np.packbits(np.column_stack([levels>>1,levels&1]).ravel()).tobytes()
 sizes=[]
 for mode,perm,side in [(1,np.arange(n)[::-1],b''),(2,order,order.astype('<u2').tobytes()),(3,np.argsort(levels,kind='stable'),lev)]:
  idx=np.arange(len(raw));idx[start:]=start+perm
  rank=np.argsort(idx)
  dist=start+np.arange(n)[:,None]-rank[ids[perm]]
  quality=np.where(dist>0,v[perm],0)
  top=np.argpartition(quality,-32,axis=1)[:,-32:]
  pool=np.take_along_axis(np.where(quality>=.06,dist,0),top,axis=1).astype('u2')
  pkt=variant(raw[idx],c,pool,n)
  (root/(str(mode)+'_'+tag)).write_bytes(side+pkt)
  sizes.append(len(side)+len(pkt))
 print(k,b,n,*sizes,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as t:list(t.map(trial,tasks()))
