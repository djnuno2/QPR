from common import *
from fit import *
import time
op=ct.CDLL('./omp.so').selectrows
op.argtypes=[ct.c_int]+[ct.c_void_p]*3
op.restype=None
os.makedirs('packets',exist_ok=True)
def pack(task):
 keys,b,e,old=task;k=keys[-1];n=e-b
 path='fit/'+k+str(b)+'.npz'
 while not os.path.exists(path):time.sleep(1)
 a=np.load(path);c=a['c'];pool=a['ids']
 raw=src(keys,b,e)
 x=(raw.astype('u4')<<16).view('f4')/np.exp2(c.astype('f')/16)
 start=len(x)-n
 norms=np.sqrt((x*x).sum(1)+1e-30)
 x/=norms[:,None]
 ids=np.zeros((n,16),'u2')
 op(n,x[start:].ctypes.data,pool.ctypes.data,ids.ctypes.data)
 cnt=(ids>0).sum(1)
 assert np.all((ids>0)==(np.arange(16)<cnt[:,None])) and np.all(ids<=start+np.arange(n)[:,None])
 refs=np.zeros((n,16),dt);refs['i']=ids
 sizes=[];best=10**10
 for limit in (4,8,16):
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
  packet=code(struct.pack('<I',len(meta))+meta,raw,start,n,0)
  sizes.append(len(packet)+4)
  if sizes[-1]<best:
   best=sizes[-1];winner=packet;info=(limit,len(meta)+8,int(count.sum()),int((mask & (ids>start-old+np.arange(n)[:,None])).sum()))
 open('packets/'+k+str(b),'wb').write(struct.pack('<I',len(winner))+winner)
 print(k,b,n*1024,*sizes,best,*info,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as t:list(t.map(pack,tasks()))
 raw=b''.join(a.tobytes() for a in D.values() if a.ndim==1)
 extra=b'QPR2'+struct.pack('<I',len(raw))+zlib.compress(b''.join(H)+raw)
 with open('packets/model.qpr','wb') as f:
  f.write(extra)
  for keys,b,e,_ in tasks():f.write(open('packets/'+keys[-1]+str(b),'rb').read())
 print('extra',0,len(raw)//2,*([len(extra)]*4),0,len(extra),0,0)
