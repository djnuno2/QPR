import io,struct,lzma,ctypes as ct,numpy as np
from pathlib import Path
from read import frame,read
run=ct.CDLL('./rank.so').run
run.argtypes=[ct.c_int,ct.c_int]+[ct.c_void_p]*4
def process(mode,cnt,refs=None,stream=None):
 dec=stream is not None
 counts=np.frombuffer(cnt,'B')
 assert counts.size==582016 and counts.sum()==1498375
 buf=np.zeros(9000000,'B')
 if dec:
  buf[:len(stream)]=np.frombuffer(stream,'B')
  refs=np.zeros(1498375,'<u2')
 else:
  assert refs.min()>0 and refs.max()<32768
  refs=refs.copy()
 stats=np.zeros((8,256),'i8')
 length=run(dec,mode,counts.ctypes.data,refs.ctypes.data,buf.ctypes.data,stats.ctypes.data)
 if dec:return refs
 return buf[:length].tobytes(),stats
