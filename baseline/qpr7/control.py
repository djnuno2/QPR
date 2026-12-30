from experiment import *
def test(t):
 keys,b,e,perm,pkt,off,ch,c,scales,count,refs,signs=t;n=e-b
 raw=src(keys,b,e);start=len(raw)-n;raw[start:]=raw[start:][perm]
 adj=expand(pkt[4:4+int.from_bytes(pkt[:4],'little')],n)
 cnt=np.frombuffer(count,'B')
 idx=np.zeros(n,'u2');idx[cnt>0]=refs[(cnt.cumsum()-cnt)[cnt>0]]
 # kind=0 uses the same zero-mean RLS prior with no separate prefix
 full=runpart(raw,start,n,c,scales,ch,adj,0,idx)
 pre=runpart(raw,start,n,c,scales,ch,adj,-128,np.zeros(n,'u2'))
 post=runpart(raw,start,n,c,scales,ch,adj,128,idx)
 print(keys[-1],b,len(pkt)-off,len(full),len(pre)+len(post),flush=True)
 return idx
with open(sys.argv[1],'rb') as f,ThreadPoolExecutor(4) as pool:
 it=items(f);header,tail=next(it)
 idx=np.concatenate(list(pool.map(test,it)))
 data=lzma.decompress(header[8:])+frame(idx.astype('B').tobytes())+frame((idx>>8).astype('B').tobytes())
 print('meta',len(lzma.compress(data,preset=6)))
