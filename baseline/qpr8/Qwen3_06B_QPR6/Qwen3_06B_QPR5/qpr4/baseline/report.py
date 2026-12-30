import numpy as np
rows=list(map(str.split,open('measurements.txt')))
for typ in ['total','proj','embed','mlp','self_attn','gate_proj','up_proj','down_proj','k_proj','q_proj','o_proj','v_proj']:
 r=[x for x in rows if typ=='total' or typ in x[0]]
 if not r:continue
 n,a,b,c,d=np.array([x[2:7] for x in r],dtype='i8').sum(0)
 print(typ,len(r),n,a,b,c,d,'delta',a-b,b-c,c-d,a-d,'bpw',*[round(8*x/n,9) for x in [a,b,c,d]])
