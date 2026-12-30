lines=open('control.txt').read().splitlines()[1:]
assert len(lines)==216
r=[x.split() for x in lines[:-1]]
data=[x.split() for x in open('measurements.txt').read().splitlines()[1:]]
assert len(data)==215 and {(x[0],x[1]) for x in r}=={(x[0],x[1]) for x in data}
a,b,c=map(sum,zip(*[list(map(int,x[2:])) for x in r]))
d=sum(int(x[10])+int(x[11]) for x in data)
m=int(lines[-1].split()[1])
print('Payload QPR6, first Q6 only, first Q6 plus prefix128, automatic128:',a,b,c,d)
print('Delta',b-a,c-b,d-c)
print('Control XZ bytes incl indices',m)
print('Control size estimates',769449722+b-a-106789-215+m-2898632,769449722+c-a-106789+3*215+m-2898632)
