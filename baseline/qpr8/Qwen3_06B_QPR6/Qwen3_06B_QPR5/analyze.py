import os,collections
first={(k,b):int(r) for k,b,n,a,d,r,*_ in map(str.split,open('results.txt'))}
rows=list(map(str.split,open('sparse.txt')))
assert len(rows)==len(first)==215
for typ in ['total','embed','gate_proj','up_proj','down_proj','k_proj','q_proj','o_proj','v_proj']:
 r=[x for x in rows if typ=='total' or typ in x[0]]
 print(typ,len(r),'gain',sum(int(x[3])-int(x[4]) for x in r),'binary',sum(int(x[3])-int(x[6]) for x in r),'selected sparse',sum(int(x[5])>=128 for x in r),'side',sum(int(x[8])+4 for x in r))
print('ranks',collections.Counter(int(x[5])%128 for x in rows))
for x in [3,4,6,7]:
 size=770051527+sum(int(r[x])-int(r[3]) for r in rows)+(4*len(rows) if x==7 else 0)
 print(x,size,size*8/596049920,770051527-size)
