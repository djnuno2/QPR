from pathlib import Path
lines=open('measures.txt').read().splitlines()
_,old,new,refs=lines[0].split()
rows=[line.split() for line in lines[1:]]
assert len(rows)==215
print('Coefficient bytes raw, XZ metadata before and after',refs,old,new)
for key in ['total','embed','mlp','self_attn','gate_proj','up_proj','down_proj','k_proj','q_proj','o_proj','v_proj']:
 r=[x for x in rows if key=='total' or key in x[0]]
 n,l,a,b,c,s=map(sum,zip(*[list(map(int,x[2:])) for x in r]))
 print(key,'refs',l,'extra payload',b-a,c-a-s,'sign bytes',s)
 if key=='total':
  for path,extra in [('zero',b-a),('sign',c-a)]:
   size=Path(path+'.qps6').stat().st_size
   assert size==769888989+extra+1+int(new)-int(old)
   print(path,size,8*size/596049920,769888989-size)
