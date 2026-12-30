from pathlib import Path
lines=open('measurements.txt').read().splitlines()
_,old,new=lines[0].split()
rows=[x.split() for x in lines[1:]]
for typ in ['total','proj','embed','mlp','self_attn','gate_proj','up_proj','down_proj','k_proj','q_proj','o_proj','v_proj']:
 r=[x for x in rows if typ=='total' or typ in x[0]]
 if not r:continue
 n,refs,base,sign,*vals=map(sum,zip(*[list(map(int,x[2:])) for x in r]))
 for j,p in enumerate([64,128]):
  a,b,num,hits=vals[j*4:j*4+4]
  print(typ,p,len(r),'rows',n,'Q6 refs',refs,'automatic',num,'hits',hits,'extra payload',a+b-base,'prefix',a)
  if typ=='total' and len(r)==215:
   size=Path(f'p{p}.qpr7').stat().st_size
   assert size==769449722+int(new)-int(old)-sign+3*len(r)+a+b-base
   print('archive',size,size*8/596049920,'delta',size-769449722,'signs',sign)
