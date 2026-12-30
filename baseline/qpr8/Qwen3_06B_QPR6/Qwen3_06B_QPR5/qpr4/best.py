from combine import measure
import numpy as np
rows=[line.split() for line in open('packet_sizes.tsv')]
cost=np.array([r[4:8] for r in rows],int)
modes=(cost.argmin(1)+1).tolist()
print(np.bincount(modes),measure(modes,True))
