from bridge import *
from collections import Counter
def match(t,g):
    candidates=[]
    for i,x in enumerate(t):
        for k in np.flatnonzero(abs(g[:,0]-x)<.02):
            candidates.append((abs(g[k,0]-x),i,int(k)))
    out={}; used=set()
    for _,i,k in sorted(candidates):
        if i not in out and k not in used:
            out[i]=mat(g[k,1:8]); used.add(k)
    return out

