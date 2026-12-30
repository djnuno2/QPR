import sys,os,collections
rows=[x.split() for x in open(sys.argv[1])]
for kind in ['total','embed','gate_proj','up_proj','down_proj','k_proj','q_proj','o_proj','v_proj']:
 r=[x for x in rows if kind=='total' or kind in x[0]]
 print(kind,len(r),sum(int(x[5])!=0 for x in r),sum(int(x[3])-int(x[4]) for x in r))
print('ranks',collections.Counter(int(x[5]) for x in rows))
for f in sys.argv[2:]:
 b=os.stat(f).st_size;print(f,b,8*b/596049920,770051527-b)
